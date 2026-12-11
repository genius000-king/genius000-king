"""«الهرم الأكبر» — finishing compositor (one pass, piped to ffmpeg).
Blender plate 1280x720 -> Lanczos 1920x1080 -> per-shot grade (warm 'antique' print: gold highlights, cool-neutral
shadows that keep the Egyptian-blue lines clean) -> heat shimmer on aerial plates -> FX (sand gusts on cuts, dust motes,
impact dust bursts, sunset flare) -> Arabic callouts anchored to 3D points (anchors.json) -> Khufu cartouche ->
halation, grain, vignette.
Type: Readex Pro (labels), Alexandria 800 (hero numbers only), Arabic-Indic digits, never per-letter animation.
Usage:
  python3 composite.py --out master.mp4                 full film
  python3 composite.py --stills 60,100,380 --outdir D    preview PNGs (missing plates -> grey placeholder)
"""
import argparse, json, math, os, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
FRAMES = f"{PROJ}/renders/v001/frames"
ANCH = json.load(open(f"{PROJ}/overlay/anchors.json"))
FONT = f"{PROJ}/assets/fonts"
W, H, FPS, N = 1920, 1080, 24, 1320
PREVIEW = False

IVORY = (243, 235, 221)
BLUE = (70, 132, 255)          # Egyptian-blue accent as light on screen (lines match the 3D glow edges)
AMBER = (255, 160, 60)
OCHRE = (178, 62, 40)          # red ochre: the workers' paint in the relieving chambers

_fonts = {}
def font(name, size):
    k = (name, size)
    if k not in _fonts:
        _fonts[k] = ImageFont.truetype(f"{FONT}/{name}.ttf", size, layout_engine=ImageFont.Layout.RAQM)
    return _fonts[k]


# ------------------------------------------------------------------ motion math
def clamp01(x):
    return max(0.0, min(1.0, x))


def bez(t, x1, y1, x2, y2):
    """CSS cubic-bezier easing, t in [0,1]."""
    t = clamp01(t); lo, hi = 0.0, 1.0
    for _ in range(30):
        m = (lo + hi) / 2
        x = 3 * (1 - m) ** 2 * m * x1 + 3 * (1 - m) * m ** 2 * x2 + m ** 3
        lo, hi = (m, hi) if x < t else (lo, m)
    m = (lo + hi) / 2
    return 3 * (1 - m) ** 2 * m * y1 + 3 * (1 - m) * m ** 2 * y2 + m ** 3


_spr = {}
def spring(f, mass=1.0, k=320.0, c=34.0):
    """Normalised spring response 0 -> 1 at frame f (snappy labels: m1 k320 c34)."""
    key = (mass, k, c)
    if key not in _spr:
        x, v, out, dt = 0.0, 0.0, [], 1.0 / FPS / 8
        for i in range(FPS * 4 * 8):
            a = (k * (1 - x) - c * v) / mass; v += a * dt; x += v * dt
            if i % 8 == 7: out.append(x)
        _spr[key] = out
    arr = _spr[key]
    return 0.0 if f < 0 else arr[min(int(f), len(arr) - 1)]


def ar_digits(s):
    return s.translate(str.maketrans("0123456789.,", "٠١٢٣٤٥٦٧٨٩٫٬"))


# ------------------------------------------------------------------ text layer (PIL, RAQM shaping, RTL)
def text_img(lines, align="right"):
    """lines: [(text, fontname, size, color)]. Returns RGBA PIL image with soft shadow, tight box."""
    pad = 40
    sizes = []
    for t, fn, sz, col in lines:
        f = font(fn, sz); b = f.getbbox(t, direction="rtl", language="ar")
        sizes.append((b[2] - b[0], int(sz * 1.32), b))
    w = max(s[0] for s in sizes) + 2 * pad; h = sum(s[1] for s in sizes) + 2 * pad
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    y = pad
    for (t, fn, sz, col), (tw, lh, b) in zip(lines, sizes):
        x = w - pad - tw - b[0] if align == "right" else (pad - b[0] if align == "left" else (w - tw) // 2 - b[0])
        d.text((x, y - b[1] + int(sz * 0.12)), t, font=font(fn, sz), fill=(*col, 255), direction="rtl", language="ar")
        y += lh
    a = im.split()[3]
    sh = Image.new("RGBA", im.size, (12, 8, 4, 0)); sh.putalpha(a.filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * 0.75)))
    out = Image.alpha_composite(sh, im)
    return out


_timgs = {}
def timg(key, lines, align="right"):
    if key not in _timgs:
        _timgs[key] = text_img(lines, align)
    return _timgs[key]


def paste(canvas, im, x, y, alpha=1.0):
    """Alpha-over a PIL RGBA image onto a float RGB canvas (0..1) at integer x,y (top-left)."""
    a = np.asarray(im).astype(np.float32) / 255.0
    h, w = a.shape[:2]
    x0, y0 = max(0, x), max(0, y); x1, y1 = min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    sub = a[y0 - y:y1 - y, x0 - x:x1 - x]
    al = sub[..., 3:4] * alpha
    canvas[y0:y1, x0:x1] = canvas[y0:y1, x0:x1] * (1 - al) + sub[..., :3] * al


# ------------------------------------------------------------------ anchors
def pt(f, name):
    fr = ANCH["frames"][min(max(f, 1), N) - 1]["pts"][name]
    return np.array([fr[0] * W, fr[1] * H]), fr[2] > 0


def shot_of(f):
    return ANCH["frames"][min(max(f, 1), N) - 1]["shot"]


# ------------------------------------------------------------------ cues
CUES = [
    # hero numbers and callouts: (kind, f_in, f_out, params)
    ("caption", 8, 44, dict(lines=[("حجرٌ واحد…", "ReadexPro-500", 54, IVORY)], pos=(0.90, 0.80))),
    ("count", 46, 72, dict(to=2_300_000, fmt="{:,}", unit="حجر", pre="≈ ", pos=(0.90, 0.13), size=128, dur=16)),
    ("callout", 100, 177, dict(anchor="block_top", lines=[("≈ ٢٫٥ طن", "Alexandria-800", 112, IVORY),
                                                         ("متوسّط وزن الحجر الواحد", "ReadexPro-500", 40, IVORY)], pos=(0.90, 0.16))),
    ("courses", 196, 336, dict(pos=(0.92, 0.10))),
    ("count", 300, 336, dict(to=6_000_000, fmt="{:,}", unit="طن · الوزن الكلّي", pre="≈ ", pos=(0.90, 0.72), size=104, dur=14)),
    ("dim", 368, 430, dict(a="base_c", b="apex", label=[("١٤٦٫٦ م", "Alexandria-800", 84, IVORY), ("الارتفاع الأصلي", "ReadexPro-500", 36, IVORY)], side=1)),
    ("dim", 388, 430, dict(a="base_se", b="base_ne", label=[("٢٣٠ م", "Alexandria-800", 84, IVORY), ("طول الضلع", "ReadexPro-500", 36, IVORY)], side=0, along=0.25)),
    ("callout", 500, 528, dict(anchor="entrance", lines=[("المدخل الأصلي", "ReadexPro-700", 50, IVORY),
                                                        ("≈ ١٧ م فوق القاعدة", "ReadexPro-500", 36, IVORY)], pos=(0.86, 0.22))),
    ("caption", 572, 600, dict(lines=[("مقطع شمال – جنوب", "ReadexPro-500", 40, IVORY)], pos=(0.94, 0.08))),
    ("callout", 636, 694, dict(anchor="subterranean", lines=[("الحجرة السفلية", "ReadexPro-700", 58, IVORY),
                                                            ("منحوتة في الصخر · ≈ ٣٠ م تحت القاعدة · لم تكتمل", "ReadexPro-500", 36, IVORY)], pos=(0.92, 0.16))),
    ("callout", 708, 742, dict(anchor="queen", lines=[("حجرة الملكة", "ReadexPro-700", 58, IVORY),
                                                     ("على المحور الأوسط للهرم", "ReadexPro-500", 36, IVORY)], pos=(0.92, 0.16))),
    ("callout", 772, 838, dict(anchor="gallery_3", lines=[("البهو الكبير", "ReadexPro-700", 58, IVORY),
                                                         ("٤٧ م طولًا · ٨٫٦ م ارتفاعًا", "ReadexPro-500", 36, IVORY)], pos=(0.92, 0.80))),
    ("callout", 852, 904, dict(anchor="king", lines=[("حجرة الملك", "ReadexPro-700", 58, IVORY),
                                                    ("جرانيت أسوان · كتلٌ حتى ≈ ٨٠ طن", "ReadexPro-500", 36, IVORY)], pos=(0.92, 0.16))),
    ("cartouche", 898, 936, dict(anchor="relieving_4", color=OCHRE, scale=1.0,
                                 note=[("اسم «خوفو» · رسمه العمّال بالمغرة الحمراء", "ReadexPro-500", 34, IVORY)])),
    ("callout", 962, 1006, dict(anchor="big_void", color=AMBER, lines=[("فراغٌ مجهول", "ReadexPro-700", 58, AMBER),
                                                                    ("رُصد عام ٢٠١٧ بالميونات · الموقع تقريبي", "ReadexPro-500", 36, IVORY)], pos=(0.92, 0.14))),
    ("caption", 1040, 1074, dict(lines=[("شبكة الممرّات والحجرات", "ReadexPro-500", 44, IVORY)], pos=(0.94, 0.08))),
    ("title", 1236, 1320, dict(lines=[("وما زال يُخفي أسراره", "ReadexPro-700", 78, IVORY)], pos=(0.5, 0.78))),
    ("cartouche_end", 1258, 1320, dict()),
]
GUSTS = [73, 181, 337, 529, 601, 697, 745, 841, 937, 1009, 1105, 1201]   # cut frames (first frame of the new shot)
BURSTS = [(96, ["block_top"], 0.6), (1134, ["tier0_l", "tier0_r", "tier0_b"], 1.4)] + \
         [(192 + t * 16 + 14, [f"tier{t}_l", f"tier{t}_r", f"tier{t}_b"], 1.6 - 0.15 * t) for t in range(7)]
MOTES = [(1, 180, 1.0), (601, 936, 0.8), (1201, 1320, 0.6)]
COURSES_AT = [(206 + 16 * t, c) for t, c in enumerate((18, 35, 53, 79, 117, 161, 203))]


def fade(f, f0, f1, fin=8, fout=8):
    return clamp01((f - f0) / fin) * clamp01((f1 - f) / fout)


def draw_line(canvas_u8, p0, p1, col, w=2, alpha=1.0):
    ov = canvas_u8.copy()
    cv2.line(ov, tuple(int(v) for v in p0), tuple(int(v) for v in p1), col, w, cv2.LINE_AA)
    return ov


def lineset(layer, segs):
    """segs: [(p0, p1, rgb, width, alpha)] drawn onto an RGBA float layer (premultiplied by alpha)."""
    for p0, p1, col, w, a in segs:
        tmp = np.zeros((H, W), np.uint8)
        cv2.line(tmp, (int(p0[0] * 4), int(p0[1] * 4)), (int(p1[0] * 4), int(p1[1] * 4)), 255, max(1, int(w * 4)), cv2.LINE_AA, shift=2)
        m = tmp.astype(np.float32)[..., None] / 255.0 * a
        layer[..., :3] = layer[..., :3] * (1 - m) + np.array(col, np.float32) / 255.0 * m
        layer[..., 3:4] = layer[..., 3:4] * (1 - m) + m


def ring(layer, p, r, col, a, fill=False):
    tmp = np.zeros((H, W), np.uint8)
    cv2.circle(tmp, (int(p[0] * 4), int(p[1] * 4)), int(r * 4), 255, -1 if fill else 6, cv2.LINE_AA, shift=2)
    m = tmp.astype(np.float32)[..., None] / 255.0 * a
    layer[..., :3] = layer[..., :3] * (1 - m) + np.array(col, np.float32) / 255.0 * m
    layer[..., 3:4] = layer[..., 3:4] * (1 - m) + m


def over(canvas, layer):
    a = layer[..., 3:4]
    canvas[:] = canvas * (1 - a) + layer[..., :3] * a


def block_at(im, pos):
    """pos = (x of the text block's RIGHT edge, y of its top) as fractions -> pixel top-left."""
    return int(pos[0] * W) - im.size[0] + 40, int(pos[1] * H) - 40


def draw_cue(canvas, f, kind, f0, f1, P):
    if not (f0 <= f <= f1):
        return
    t = f - f0; vis = fade(f, f0, f1, 6, 7)
    lift = (1 - spring(t)) * 16
    if kind in ("caption", "title"):
        im = timg((kind, f0), P["lines"], align="center" if kind == "title" else "right")
        if kind == "title":
            x, y = int(P["pos"][0] * W - im.size[0] / 2), int(P["pos"][1] * H - im.size[1] / 2)
        else:
            x, y = block_at(im, P["pos"])
        paste(canvas, im, x, int(y + lift), vis)
    elif kind == "count":
        k = bez(t / P["dur"], 0.2, 0.0, 0.0, 1.0)
        val = int(round(P["to"] * k / 10000.0)) * 10000 if k < 1 else P["to"]
        num = ar_digits(P["fmt"].format(val))
        im = text_img([(P["pre"] + num, "Alexandria-800", P["size"], IVORY), (P["unit"], "ReadexPro-500", int(P["size"] * 0.42), IVORY)])
        x, y = block_at(im, P["pos"])
        paste(canvas, im, x, int(y + lift), vis)
    elif kind == "courses":
        n = 0
        for fl, c in COURSES_AT:
            if f >= fl:
                n = c
        if f < COURSES_AT[0][0] - 6:
            return
        im = text_img([(ar_digits(str(n)) if n else "٠", "Alexandria-800", 96, IVORY), ("مدماكًا من الحجر", "ReadexPro-500", 38, IVORY)])
        x, y = block_at(im, P["pos"])
        paste(canvas, im, x, y, fade(f, COURSES_AT[0][0] - 6, f1, 6, 7))
    elif kind == "callout":
        col = P.get("color", BLUE)
        a, ok = pt(f, P["anchor"])
        if not ok:
            return
        im = timg(("callout", f0), P["lines"])
        x, y = block_at(im, P["pos"])
        # leader: from the anchor dot to the near edge of the text block, drawing on in 8 frames
        tx = x + im.size[0] - 40 if a[0] > x + im.size[0] else x + 40
        tgt = np.array([tx, y + 40 + P["lines"][0][2] * 0.66])
        g = bez(t / 8.0, 0.2, 0, 0, 1)
        lay = np.zeros((H, W, 4), np.float32)
        lineset(lay, [(a, a + (tgt - a) * g, col, 2.0, 0.9 * vis)])
        ring(lay, a, 7, col, vis); ring(lay, a, 2.5, IVORY, vis, fill=True)
        over(canvas, lay)
        if t >= 5:
            paste(canvas, im, x, int(y + (1 - spring(t - 5)) * 14), vis * clamp01((t - 5) / 6))
    elif kind == "dim":
        a, ok1 = pt(f, P["a"]); b, ok2 = pt(f, P["b"])
        if not (ok1 and ok2):
            return
        g = bez(t / 12.0, 0.2, 0, 0, 1)
        d = b - a; n = np.array([-d[1], d[0]]); n = n / (np.linalg.norm(n) + 1e-6)
        off = n * (60 if P["side"] else 50) * (1 if P["side"] else -1)
        a2, b2 = a + off, a + off + d * g
        lay = np.zeros((H, W, 4), np.float32)
        segs = [(a2, b2, IVORY, 2.2, 0.95 * vis), (a2 - n * 14, a2 + n * 14, BLUE, 3, vis)]
        if g > 0.98:
            segs.append((b2 - n * 14, b2 + n * 14, BLUE, 3, vis))
        lineset(lay, segs); over(canvas, lay)
        if t >= 8:
            im = timg(("dim", f0), P["label"], align="center")
            # keep the label clear of its own line: push it out along the normal by its projected half-extent
            ns = off / (np.linalg.norm(off) + 1e-6) * P.get("lside", 1)
            ex = abs(ns[0]) * im.size[0] / 2 + abs(ns[1]) * im.size[1] / 2
            mid = a + off + d * P.get("along", 0.5) + ns * (ex + 26)
            paste(canvas, im, int(mid[0] - im.size[0] / 2), int(mid[1] - im.size[1] / 2 + (1 - spring(t - 8)) * 12), vis * clamp01((t - 8) / 6))
    elif kind == "cartouche":
        a, ok = pt(f, P["anchor"])
        if ok:
            im = cartouche(P["color"], 0.9, painted=True)
            reveal = clamp01((t) / 14.0)
            im = wipe(im, reveal)
            paste(canvas, im, int(a[0] + 70), int(a[1] - im.size[1] / 2), vis)
            if t > 12:
                nt = timg(("cnote", f0), P["note"])
                paste(canvas, nt, int(a[0] + 70 + im.size[0] / 2 - nt.size[0] / 2), int(a[1] + im.size[1] / 2 - 10), vis * clamp01((t - 12) / 6))
    elif kind == "cartouche_end":
        im = cartouche((236, 214, 170), 0.42, painted=False)
        im = wipe(im, clamp01(t / 16.0))
        ti = timg(("title", 1236), [("وما زال يُخفي أسراره", "ReadexPro-700", 78, IVORY)], align="center")
        xr = W / 2 + ti.size[0] / 2 + 14                                   # a seal at the start (right) of the line
        paste(canvas, im, int(xr), int(H * 0.78 - im.size[1] / 2), vis * 0.95)


_cart = {}
def cartouche(col, s, painted):
    """Khufu: ḫ-w-f-w (Aa1, G43, I9, G43) stacked in a vertical cartouche (ring + tie bar)."""
    k = (col, s, painted)
    if k in _cart:
        return _cart[k]
    gs = int(96 * s); hf = font("NotoSansEgyptianHieroglyphs", gs)
    glyphs = ["\U0001340D", "\U00013171", "\U00013191", "\U00013171"]
    wd, ht = int(185 * s), int(gs * 1.05 * len(glyphs) + 80 * s)
    im = Image.new("RGBA", (wd + 40, ht + 70), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    lw = max(3, int(7 * s))
    d.rounded_rectangle((20, 20, 20 + wd, 20 + ht), radius=int(wd / 2), outline=(*col, 255), width=lw)
    d.line((20 + wd * 0.12, 20 + ht + lw * 1.6, 20 + wd * 0.88, 20 + ht + lw * 1.6), fill=(*col, 255), width=int(lw * 1.4))
    y = 20 + int(40 * s)
    for g in glyphs:
        b = hf.getbbox(g); gw = b[2] - b[0]
        d.text((20 + wd / 2 - gw / 2 - b[0], y - b[1]), g, font=hf, fill=(*col, 255), stroke_width=max(1, int(2 * s)), stroke_fill=(*col, 255))
        y += int(gs * 1.05)
    if painted:   # dry-brush: break the paint with noise
        rng = np.random.default_rng(7); a = np.asarray(im).copy()
        nz = cv2.GaussianBlur(rng.random(a.shape[:2]).astype(np.float32), (0, 0), 1.6)
        a[..., 3] = (a[..., 3].astype(np.float32) * np.clip((nz - 0.36) * 4.0, 0.25, 1.0)).astype(np.uint8)
        im = Image.fromarray(a)
    _cart[k] = im
    return im


def wipe(im, r):
    """Top-to-bottom brush reveal with a soft edge."""
    if r >= 1:
        return im
    a = np.asarray(im).copy(); h = a.shape[0]
    yy = np.arange(h, dtype=np.float32)[:, None]
    m = np.clip((r * (h + 40) - yy) / 40.0, 0, 1)
    a[..., 3] = (a[..., 3] * m).astype(np.uint8)
    return Image.fromarray(a)


# ------------------------------------------------------------------ FX: gusts, motes, bursts, flare
RNG = np.random.default_rng(1234)


def _fbm(n=1024, seed=3):
    r = np.random.default_rng(seed); acc = np.zeros((n, n), np.float32); amp = 1.0; tot = 0
    for o in range(6):
        k = 4 * 2 ** o
        acc += amp * cv2.resize(r.random((k, k)).astype(np.float32), (n, n), interpolation=cv2.INTER_CUBIC); tot += amp; amp *= 0.55
    acc /= tot
    return np.clip((acc - acc.min()) / (acc.max() - acc.min()), 0, 1)


FBM = _fbm()
FBM = np.concatenate([FBM, FBM[:, ::-1]], 1); FBM = np.concatenate([FBM, FBM[::-1]], 0)   # mirror -> seamless wrap


def fbm_tile(x0, y0, w, h, scale=1.0):
    """Sample the fbm texture (wrapping) for a w x h window starting at (x0, y0), scaled."""
    ys = ((np.arange(h) * scale + y0) % FBM.shape[0]).astype(np.int32)
    xs = ((np.arange(w) * scale + x0) % FBM.shape[1]).astype(np.int32)
    return FBM[np.ix_(ys, xs)]
GUST_P = RNG.random((420, 4))           # y, speed, length, size
MOTE_P = RNG.random((140, 5))
BURST_P = RNG.random((90, 3))


def sand_gust(canvas, f):
    """A gust of blown sand crossing the cut, right -> left: textured haze front + fast grains."""
    for c in GUSTS:
        t = f - c
        if not (-8 <= t <= 9):
            continue
        k = math.exp(-(t / 4.0) ** 2)
        inside = shot_of(f).startswith(("S07", "S08", "S09", "S10", "S11"))
        tone = np.array((0.40, 0.28, 0.17) if inside else (0.90, 0.76, 0.55), np.float32)
        prog = (t + 8) / 17.0
        xs = np.linspace(0, 1, W, dtype=np.float32)[None, :]
        ys = np.linspace(0, 1, H, dtype=np.float32)[:, None]
        front = 1.3 - 1.6 * prog + 0.10 * np.sin(ys * 7 + c * 0.3)
        band = np.exp(-((xs - front) / 0.36) ** 2)
        tex = fbm_tile(int(-f * 38 + c * 97), int(c * 31), W, H, 0.5)
        dens = np.clip(band * (0.35 + 1.1 * tex) * k, 0, 0.92)[..., None]
        canvas[:] = canvas * (1 - dens) + tone * dens
        lay = np.zeros((H, W), np.float32)
        for y, sp, ln, sz in GUST_P[:240]:
            x = (front[int(y * (H - 1)), 0] + (sp - 0.5) * 0.5) * W
            yy = int((0.05 + 0.9 * y) * H)
            L = int(6 + 26 * ln)
            cv2.line(lay, (int(x), yy), (int(x + L), yy + int((sz - 0.5) * 3)), 0.6 + 0.4 * sz, 1, cv2.LINE_AA)
        canvas[:] = canvas + (cv2.GaussianBlur(lay, (0, 0), 0.8) * k * 0.5)[..., None] * (tone * 1.1)


def motes(canvas, f):
    for f0, f1, amt in MOTES:
        if not (f0 <= f <= f1):
            continue
        inside = shot_of(f).startswith(("S07", "S08", "S09", "S10"))
        col = np.array((1.0, 0.72, 0.42) if inside else (1.0, 0.93, 0.80), np.float32)
        lay = np.zeros((H, W), np.float32)
        for x0, y0, sp, ph, sz in MOTE_P:
            x = (x0 * W + 22 * math.sin(f * 0.031 * (0.5 + sp) + ph * 6) - f * (0.25 + sp * 0.6)) % W
            y = (y0 * H + 16 * math.cos(f * 0.027 * (0.5 + ph) + sp * 5) + f * 0.12 * (sp - 0.4)) % H
            tw = 0.5 + 0.5 * math.sin(f * 0.21 * (0.4 + sp) + ph * 9)
            cv2.circle(lay, (int(x), int(y)), int(1 + 3 * sz), 0.25 + 0.75 * tw, -1, cv2.LINE_AA)
        lay = cv2.GaussianBlur(lay, (0, 0), 1.8) * 0.33 * amt * fade(f, f0, f1, 10, 10)
        canvas[:] = canvas + lay[..., None] * col


def bursts(canvas, f):
    """Impact dust: a low, wide, textured cloud that rolls outward along the ground and thins out."""
    for fb, names, size in BURSTS:
        t = f - fb
        if not (0 <= t <= 34):
            continue
        g = 1 - (1 - t / 34.0) ** 3
        life = (1 - t / 34.0) ** 1.3
        tone = np.array((0.84, 0.72, 0.56), np.float32)
        for nm in names:
            p, ok = pt(f, nm)
            if not ok:
                continue
            rx = (40 + 300 * g) * size; ry = rx * 0.38
            x0, x1 = int(max(0, p[0] - rx * 1.3)), int(min(W, p[0] + rx * 1.3))
            y0, y1 = int(max(0, p[1] - ry * 2.2)), int(min(H, p[1] + ry * 0.6))
            if x1 <= x0 or y1 <= y0:
                continue
            yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
            e = ((xx - p[0]) / rx) ** 2 + ((yy - (p[1] - ry * 0.6)) / ry) ** 2
            shape = np.clip(1 - e, 0, 1) ** 0.8
            tex = fbm_tile(x0 + int(t * 3 + fb), y0 - int(t * 2), x1 - x0, y1 - y0, 0.7)
            a = np.clip(shape * (tex * 2.2 - 0.55), 0, 1) * 0.7 * life
            canvas[y0:y1, x0:x1] = canvas[y0:y1, x0:x1] * (1 - a[..., None]) + tone * a[..., None]


def flare(canvas, f):
    if not shot_of(f).startswith("S14"):
        return
    p, ok = pt(f, "sun")
    if not ok:
        return
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.hypot(xx - p[0], (yy - p[1]) * 1.0)
    glow = np.exp(-d / 220.0) * 0.55 + np.exp(-d / 40.0) * 0.6
    streak = np.exp(-np.abs(yy - p[1]) / 6.0) * np.exp(-np.abs(xx - p[0]) / 700.0) * 0.25
    k = fade(f, 1201, 1320, 24, 1)
    canvas[:] = canvas + ((glow + streak) * k)[..., None] * np.array((1.0, 0.62, 0.30), np.float32)


# ------------------------------------------------------------------ grade + finishing
GRADE = {   # shot prefix: (exposure stops, saturation, warmth)
    "S01": (0.0, 0.95, 0.04), "S02": (0.05, 0.95, 0.04), "S03": (0.0, 0.92, 0.03), "S04": (0.0, 0.92, 0.03),
    "S05": (0.05, 0.95, 0.04), "S06": (0.0, 0.92, 0.02), "S07": (0.25, 1.0, 0.0), "S08": (0.25, 1.0, 0.0),
    "S09": (0.25, 1.0, 0.0), "S10": (0.25, 1.0, 0.0), "S11": (0.15, 1.0, 0.0), "S12": (0.0, 0.92, 0.02),
    "S13": (0.0, 0.92, 0.03), "S14": (-0.1, 0.9, 0.10),
}
_sh = None


def shimmer(img, f):
    global _sh
    if _sh is None:
        r = np.random.default_rng(5)
        _sh = [cv2.resize(r.standard_normal((H // 24, W // 24)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) for _ in range(4)]
    ph = f * 0.18
    dx = (_sh[0] * math.cos(ph) + _sh[1] * math.sin(ph)) * 1.1
    dy = (_sh[2] * math.cos(ph * 1.3) + _sh[3] * math.sin(ph * 1.3)) * 0.7
    ramp = np.clip((np.linspace(0, 1, H, dtype=np.float32)[:, None] - 0.45) / 0.2, 0, 1)
    xx, yy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    return cv2.remap(img, xx + dx * ramp, yy + dy * ramp, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def grade(img, f):
    sh = shot_of(f)[:3]
    ex, sat, warm = GRADE.get(sh, (0, 1, 0))
    img = img * (2 ** ex)
    lum = img @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    img = lum[..., None] + (img - lum[..., None]) * sat
    # split tone: highlights gold, shadows a touch cool (keeps the blue lines clean)
    hl = np.clip((lum - 0.35) / 0.6, 0, 1)[..., None]; sd = np.clip((0.35 - lum) / 0.35, 0, 1)[..., None]
    img = img * (1 + hl * np.array((warm, warm * 0.35, -warm * 0.6), np.float32)) + sd * np.array((-0.006, 0.0, 0.012), np.float32)
    # gentle print S-curve
    img = np.clip(img, 0, 1.5)
    img = img + 0.10 * (img - img ** 2) * (1 - img) * 3.0 - 0.012
    if sh == "S14":   # sunset sky: warm gradient from the top
        g = np.linspace(1, 0, H, dtype=np.float32)[:, None, None] ** 1.5
        img = img * (1 + g * np.array((0.22, 0.02, -0.18), np.float32))
    return img


def finish(img, f):
    # halation: bright areas bleed warm
    br = np.clip(img - 0.78, 0, None)
    hal = cv2.GaussianBlur(br, (0, 0), 9)
    img = img + hal * np.array((0.55, 0.28, 0.10), np.float32)
    # vignette
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.hypot((xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2))
    img = img * (1 - 0.28 * np.clip(r - 0.45, 0, None) ** 1.6)[..., None]
    # film grain (luma, slightly soft, changes every frame)
    g = np.random.default_rng(f).standard_normal((H, W)).astype(np.float32)
    g = cv2.GaussianBlur(g, (0, 0), 0.7) * 0.022
    img = img + g[..., None] * (0.6 + 0.4 * np.clip(1 - img, 0, 1))
    return np.clip(img, 0, 1)


def plate(f):
    p = f"{FRAMES}/f{f:04d}.png"
    if os.path.exists(p) and os.path.getsize(p) > 0:
        im = cv2.imread(p, cv2.IMREAD_COLOR)[..., ::-1].astype(np.float32) / 255.0
        im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4)
        bl = cv2.GaussianBlur(im, (0, 0), 1.0)
        return np.clip(im + (im - bl) * 0.35, 0, 1), True
    for d in ("flip_v4", "flip_v3", "flip_v2", "flip_v1"):          # preview only: earlier framing flipbooks
        q = f"{PROJ}/renders/{d}/f{f:04d}.png"
        if PREVIEW and os.path.exists(q):
            im = cv2.imread(q, cv2.IMREAD_COLOR)[..., ::-1].astype(np.float32) / 255.0
            return cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC), False
    return np.full((H, W, 3), 0.35, np.float32), False


def frame(f):
    img, ok = plate(f)
    img = grade(img, f)
    if shot_of(f)[:3] in ("S03", "S04", "S14"):
        img = shimmer(img, f)
    bursts(img, f)
    motes(img, f)
    flare(img, f)
    for kind, f0, f1, P in CUES:
        draw_cue(img, f, kind, f0, f1, P)
    sand_gust(img, f)
    img = finish(img, f)
    if f >= N - 11:                       # last half second: fade to black
        img = img * ((N - f) / 11.0)
    return (img * 255 + 0.5).astype(np.uint8), ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out"); ap.add_argument("--stills"); ap.add_argument("--outdir", default="/tmp")
    ap.add_argument("--from", dest="a", type=int, default=1); ap.add_argument("--to", dest="b", type=int, default=N)
    A = ap.parse_args()
    if A.stills:
        global PREVIEW; PREVIEW = True
        os.makedirs(A.outdir, exist_ok=True)
        for f in [int(x) for x in A.stills.split(",")]:
            im, ok = frame(f)
            Image.fromarray(im).save(f"{A.outdir}/c{f:04d}.png")
            print("still", f, "plate" if ok else "placeholder", flush=True)
        return
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-pix_fmt", "yuv420p",
           "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-movflags", "+faststart", A.out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    missing = 0
    for f in range(A.a, A.b + 1):
        im, ok = frame(f); missing += 0 if ok else 1
        p.stdin.write(im.tobytes())
        if f % 60 == 0:
            print("comp", f, flush=True)
    p.stdin.close(); p.wait()
    print("done", A.out, "missing plates:", missing)


if __name__ == "__main__":
    main()
