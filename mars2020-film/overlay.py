"""Explainer overlay (RGBA PNG per frame, 1920x1080): phase strip, data panel with verified figures, mini-maps,
call-outs that follow the 3D parts (screen positions exported by film.py), title + end cards. Arabic is shaped
with Pillow + raqm (RTL); numbers are real values from NASA/JPL and ULA.

  python3 -I overlay.py LABELS_DIR OUT_DIR [--frames a-b]"""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1920, 1080
ASSETS = os.environ.get("M2020_ASSETS", "/tmp/claude-0/s/249633818188/scratchpad/assets")
FONT = f"{ASSETS}/Cairo.ttf"
ORANGE = (255, 138, 40); WHITE = (255, 255, 255); GREY = (170, 175, 185); CYAN = (110, 200, 255)


def font(size, weight="Bold"):
    f = ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM)
    try:
        f.set_variation_by_name(weight)
    except Exception:
        pass
    return f


F = {k: font(*v) for k, v in {"title": (92, "Black"), "sub": (40, "SemiBold"), "phase": (44, "Bold"), "small": (24, "SemiBold"),
                               "row": (28, "SemiBold"), "exp": (25, "Regular"), "call": (26, "Bold"), "tiny": (19, "SemiBold"),
                               "big": (60, "Black"), "en": (20, "SemiBold")}.items()}


def ar(d, xy, text, f, fill=WHITE, anchor="ra", stroke=0):
    if stroke:   # soft drop shadow instead of a hard outline
        al = fill[3] if len(fill) == 4 else 255
        d.text((xy[0] + 2, xy[1] + 3), text, font=f, fill=(0, 0, 0, int(al * 0.55)), anchor=anchor, direction="rtl",
               language="ar", features=["kern", "liga"], stroke_width=max(1, stroke // 2), stroke_fill=(0, 0, 0, int(al * 0.25)))
    d.text(xy, text, font=f, fill=fill, anchor=anchor, direction="rtl", language="ar", features=["kern", "liga"])


def en(d, xy, text, f, fill=GREY, anchor="la"):
    d.text(xy, text, font=f, fill=fill, anchor=anchor)


def ease(t):
    t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)


def fade(f, f0, f1, k=8):
    return min(ease((f - f0) / k), ease((f1 - f) / k))


# ------------------------------------------------------------------ phases (real data)
PHASES = [
    # (f0, f1, AR title, EN, clock fn, rows, explanation, map) -- listed in story (edit) order
    (1441, 1536, "مجمع الإطلاق 41", "SPACE LAUNCH COMPLEX 41", ("T", 1536, 1.0, -2.08), [], "", ("earth_fl", (-80.6, 28.6))),
    (97, 216, "الإقلاع", "LIFTOFF", ("T", 146, 1.0, 0),
     ["30 يوليو 2020 · 11:50 بتوقيت غرينتش", "الصاروخ: أطلس 5 (541) · ارتفاعه ~60 م", "مجمع الإطلاق 41 · كيب كانافيرال، فلوريدا"],
     "يشتعل محرك RD-180 أولاً، ثم المعززات الصلبة الأربعة لحظة الإقلاع", ("earth_fl", (-80.6, 28.6))),
    (217, 312, "انفصال المعززات", "SRB JETTISON", ("T", 252, 1.0, 109.3),
     ["الوقت الحقيقي: T+ 00:01:49", "4 معززات صلبة AJ-60A", "فوق المحيط الأطلسي"],
     "نفد وقود المعززات بعد ~90 ثانية، فتُفصل لتخفيف الوزن وتسقط في المحيط", ("earth_fl", (-79.0, 28.9))),
    (313, 408, "انفصال غطاء الحمولة", "PAYLOAD FAIRING JETTISON", ("T", 338, 1.0, 207.6),
     ["الوقت الحقيقي: T+ 00:03:28", "قطر الغطاء 5.4 م", "خارج الغلاف الجوي الكثيف"],
     "لم تعد المركبة بحاجة لحماية من احتكاك الهواء، فيُفصل الغطاء وتظهر المركبة", ("earth_fl", (-76.0, 29.2))),
    (409, 504, "فصل المرحلة الأولى", "BECO · STAGING · CENTAUR IGNITION", ("T", 432, 1.0, 262.1),
     ["إطفاء المرحلة الأولى: T+ 00:04:22", "الانفصال: T+ 00:04:28", "تشغيل محرك RL10: ~T+ 00:04:38"],
     "تنفصل المرحلة الأولى، ويدفع محرك سنتور المركبة إلى مدار انتظار حول الأرض", ("earth_fl", (-72.0, 29.5))),
    (1537, 1640, "عبر طبقات الغلاف الجوي", "ASCENT THROUGH THE ATMOSPHERE", ("TMAP",), [], "", None),
    (1641, 1776, "مدار الانتظار ثم الإفلات", "PARKING ORBIT · ESCAPE", ("TMAP",), [], "", None),
    (505, 600, "انفصال المركبة", "SPACECRAFT SEPARATION", ("T", 540, 1.0, 3452.8),
     ["الوقت الحقيقي: T+ 00:57:33", "بعد اشتعال ثانٍ لسنتور (8 دقائق)", "فوق إندونيسيا"],
     "بلغت المركبة سرعة الإفلات من جاذبية الأرض، فانفصلت وبدأت تدور ببطء (2 دورة/دقيقة)", ("world", (112.0, -7.0))),
    (601, 720, "الرحلة إلى المريخ", "INTERPLANETARY CRUISE", ("DAYS", 612, 708, 203),
     ["المدة: 203 أيام", "المسافة المقطوعة: 472 مليون كم", "30 يوليو 2020 ← 18 فبراير 2021", "(أحجام الكواكب مكبَّرة للتوضيح)"],
     "تسلك المركبة مداراً حول الشمس يلتقي بالمريخ، مع مناورات صغيرة لتصحيح المسار", None),
    (721, 816, "الوصول إلى المريخ", "CRUISE STAGE SEPARATION", ("E", 744, 1.0, -600.0),
     ["قبل دخول الغلاف الجوي بـ 10 دقائق", "قذف كتلتي توازن من التنغستن (77 كغ لكل منهما)", "18 فبراير 2021"],
     "تنفصل ألواح الطاقة والخزانات، ويميل مركز ثقل الكبسولة استعداداً للدخول", ("mars", (77.45, 18.44))),
    (817, 936, "دخول الغلاف الجوي", "ATMOSPHERIC ENTRY", ("E", 830, 1.0, 0.0),
     ["السرعة: ~19,500 كم/س", "حرارة الدرع الحراري: ~1,300 °م", "بداية «سبع دقائق من الرعب»"],
     "يحتك الدرع بالهواء فيتوهج، وتوجّه محركات صغيرة الكبسولة نحو فوهة جيزيرو", ("mars", (77.45, 18.44))),
    (937, 1032, "المظلة", "PARACHUTE · HEAT SHIELD SEPARATION", ("E", 954, 1.0, 240.0),
     ["الارتفاع: ~11 كم · السرعة: ~1,512 كم/س", "قطر المظلة: 21.5 م", "فصل الدرع بعد ~20 ثانية"],
     "تُقذف المظلة الأسرع من الصوت، ثم يسقط الدرع فيرى الرادار سطح المريخ لأول مرة", ("jezero", (77.45, 18.44))),
    (1033, 1128, "الهبوط بالمحركات", "POWERED DESCENT", ("E", 1046, 1.0, 360.0),
     ["الارتفاع: ~2.1 كم · السرعة: ~320 كم/س", "8 محركات قابلة للتحكم بالدفع", "ملاحة بمطابقة التضاريس (TRN)"],
     "تنفصل مرحلة الهبوط عن الغطاء الخلفي، وتقارن كاميرتها الأرض بخريطة لتتجنب المخاطر", ("jezero", (77.45, 18.44))),
    (1129, 1272, "الرافعة السماوية", "SKY CRANE", ("E", 1216, 1.0, 410.0),
     ["بدء الإنزال على ارتفاع ~20 م", "3 كابلات نايلون بطول 7.6 م", "سرعة الملامسة: ~2.7 كم/س"],
     "تُنزل مرحلة الهبوط المركبة بالكابلات، ثم تقطعها وتبتعد لتسقط على بعد ~650 م", ("jezero", (77.45, 18.44))),
    (1273, 1335, "على سطح المريخ", "ON THE SURFACE · JEZERO CRATER", None,
     ["فوهة جيزيرو · 18.44° شمالاً · 77.45° شرقاً", "قطرها 45 كم · كانت بحيرة قبل ~3.5 مليار سنة", "إنجينيوتي: 19 أبريل 2021 أول طيران على كوكب آخر"],
     "تبحث المركبة عن آثار حياة مجهرية قديمة، وتجمع عينات صخرية لإعادتها إلى الأرض", ("jezero", (77.45, 18.44))),
    (1777, 1920, "إنزال إنجينيوتي", "INGENUITY DEPLOYMENT", ("S", "سول 43 · 3 أبريل 2021"), [], "", None),
    (1921, 2112, "أول طيران على كوكب آخر", "FIRST POWERED FLIGHT ON ANOTHER WORLD", ("S", "سول 58 · 19 أبريل 2021"), [], "", None),
]

SHOT_OF = {}


TKEYS = [(1537, 0.0), (1545, 0.0), (1558, 47.0), (1572, 109.3), (1590, 207.6), (1602, 262.1), (1608, 278.1),
         (1640, 687.9), (1662, 1000.0), (1684, 2699.5), (1704, 3170.1), (1724, 3452.8), (1776, 7000.0)]


def tmap(f):
    for (fa, ta), (fb, tb) in zip(TKEYS, TKEYS[1:]):
        if fa <= f <= fb:
            return ta + (tb - ta) * (f - fa) / (fb - fa)
    return TKEYS[-1][1]


def clock(spec, f):
    if spec is None:
        return None
    kind = spec[0]
    if kind == "TMAP":
        spec = ("T", f, 1.0, tmap(f)); kind = "T"
    if kind == "T":
        _, fe, rate, te = spec; t = te + (f - fe) / 24.0 * rate
        sgn = "+" if t >= 0 else "−"; t = abs(t)
        return f"T{sgn} {int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{int(t % 60):02d}"
    if kind == "E":
        _, fe, rate, te = spec; t = te + (f - fe) / 24.0 * rate
        sgn = "+" if t >= 0 else "−"; t = abs(t)
        return f"E{sgn} {int(t // 60):02d}:{int(t % 60):02d}"
    if kind == "S":
        return spec[1]
    if kind == "DAYS":
        _, f0, f1, n = spec; u = ease((f - f0) / (f1 - f0)); return f"اليوم {int(round(u * n))} من {n}"


# ------------------------------------------------------------------ maps
_MAPS = {}


def equirect(path, lon0, lon1, lat0, lat1, w, h):
    im = Image.open(path); IW, IH = im.size
    x0 = (lon0 + 180) / 360 * IW; x1 = (lon1 + 180) / 360 * IW
    y0 = (90 - lat1) / 180 * IH; y1 = (90 - lat0) / 180 * IH
    return im.crop((int(x0), int(y0), int(x1), int(y1))).resize((w, h), Image.LANCZOS)


def get_map(kind):
    if kind in _MAPS:
        return _MAPS[kind]
    mw, mh = 380, 214
    if kind == "earth_fl":
        b = (-92.0, -58.0, 18.0, 37.0); src = f"{ASSETS}/8k_earth_daymap.jpg"; title = "الموقع على الأرض"
    elif kind == "world":
        b = (-180.0, 180.0, -60.0, 60.0); src = f"{ASSETS}/8k_earth_daymap.jpg"; title = "المسار التقريبي حول الأرض"
    elif kind == "mars":
        b = (-180.0, 180.0, -60.0, 60.0); src = f"{ASSETS}/8k_mars.jpg"; title = "الهدف على المريخ"
    else:
        b = (62.0, 93.0, 9.5, 27.0); src = f"{ASSETS}/8k_mars.jpg"; title = "فوهة جيزيرو"
    img = equirect(src, *b, mw, mh).convert("RGB")
    from PIL import ImageEnhance
    img = ImageEnhance.Contrast(img).enhance(1.15)
    if "mars" in src:
        img = ImageEnhance.Brightness(img).enhance(1.45)
    _MAPS[kind] = (img, b, title)
    return _MAPS[kind]


WORLD_TRACK = [(-80.6, 28.6), (-60, 20), (-35, 5), (-10, -14), (18, -28), (45, -30), (75, -22), (100, -12), (112, -7)]


def draw_map(base, kind, marker, f, alpha):
    img, (lo0, lo1, la0, la1), title = get_map(kind)
    mw, mh = img.size
    X, Y = W - mw - 48, H - mh - 70
    card = Image.new("RGBA", (mw + 16, mh + 16), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
    d.rounded_rectangle((0, 0, mw + 15, mh + 15), 14, fill=(8, 10, 16, 190), outline=(255, 255, 255, 60), width=2)
    card.paste(img, (8, 8))
    def pxy(lon, lat):
        return (8 + (lon - lo0) / (lo1 - lo0) * mw, 8 + (la1 - lat) / (la1 - la0) * mh)
    if kind == "world":
        pts = [pxy(*p) for p in WORLD_TRACK]
        for i in range(len(pts) - 1):
            d.line([pts[i], pts[i + 1]], fill=(255, 200, 80, 230), width=3)
    if kind == "jezero":
        kmpx = 59.3 * (lo1 - lo0) / mw                          # km per pixel (1 deg ~ 59.3 km on Mars)
        cx, cy = pxy(77.45, 18.44); r = max(22.5 / kmpx, 5.0)    # Jezero: 45 km across
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(255, 255, 255, 230), width=2)
    if marker:
        x, y = pxy(*marker); pulse = 0.5 + 0.5 * math.sin(f * 0.35)
        rr = 9 + 6 * pulse
        d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=ORANGE + (int(200 * (1 - pulse * 0.6)),), width=3)
        d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=ORANGE + (255,))
    a = np.array(card); a[..., 3] = (a[..., 3] * alpha).astype(np.uint8)
    base.alpha_composite(Image.fromarray(a), (X, Y))


# ------------------------------------------------------------------ panels
SUB = [(1441, 1536, "كيب كانافيرال · فلوريدا"), (217, 312, "نحو 45 كم · الستراتوسفير"),
       (313, 408, "نحو 115 كم · الثرموسفير"), (409, 504, "نحو 150 كم · الثرموسفير"),
       (505, 600, "فوق إندونيسيا · 11.6 كم/ث"),
       (817, 936, "الإشارة تصل الأرض بعد 11 دقيقة · الهبوط آلي بالكامل"),
       (1033, 1128, "ملاحة بمطابقة التضاريس · أول مرة على كوكب آخر"),
       (1777, 1920, "كانت مطويّة تحت بطن المركبة · 6 أيام لإنزالها"),
       (1921, 2064, "هواء أرقّ 100 مرة من الأرض · 2,537 دورة/دقيقة"),
       (2065, 2112, "أول صورة: ظلّها من كاميرا المركبة")]
ASC_H = [(0, 0.0), (47, 12.0), (109.3, 45.0), (207.6, 115.0), (262.1, 150.0), (278.1, 155.0), (450, 185.0), (687.9, 200.0)]
LAYER_OF = [(12, "التروبوسفير"), (50, "الستراتوسفير"), (85, "الميزوسفير"), (100, "الثرموسفير"), (1e9, "الفضاء · الثرموسفير")]
S05X_TITLES = [(1537, "عبر طبقات الغلاف الجوي"), (1641, "مدار الانتظار · 200 كم"), (1684, "الاشتعال الثاني لسنتور"),
               (1724, "الإفلات نحو المريخ")]


def sub_line(f):
    if 1537 <= f <= 1640:
        t = tmap(f)
        h = next((ha + (hb - ha) * (t - ta) / (tb - ta) for (ta, ha), (tb, hb) in zip(ASC_H, ASC_H[1:]) if ta <= t <= tb), 200.0)
        return f"{next(n for lim, n in LAYER_OF if h < lim)} · {int(round(h))} كم"
    return next((t for a, b, t in SUB if a <= f <= b), None)


def simple_title(base, ph, f, a):
    """Minimal lower-left title: the stage name and the real mission clock. Nothing to read."""
    if a <= 0:
        return
    f0, f1, title, eng, ck, rows, exp, _ = ph
    if 1537 <= f <= 1776:
        title = [t for f_, t in S05X_TITLES if f_ <= f][-1]
    al = int(255 * a)
    x, y = 64, H - 190
    # soft dark scrim so the white title survives over smoke / bright sky
    sc = Image.new("L", (W, H), 0); ImageDraw.Draw(sc).ellipse((x - 220, y - 120, x + 760, y + 260), fill=int(120 * a))
    sc = sc.filter(ImageFilter.GaussianBlur(70))
    base.alpha_composite(Image.merge("RGBA", (sc.point(lambda v: 0),) * 3 + (sc,)))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rectangle((x, y - 18, x + 6, y + 118), fill=ORANGE + (al,))
    ar(d, (x + 26, y + 22), title, F["big"], fill=(255, 255, 255, al), anchor="lm", stroke=3)
    c = clock(ck, f)
    if c:
        if c.startswith(("T", "E")):
            d.text((x + 28, y + 96), c, font=F["row"], fill=CYAN + (al,), anchor="lm", stroke_width=2, stroke_fill=(0, 0, 0, 140))
        else:
            ar(d, (x + 28, y + 98), c, F["row"], fill=CYAN + (al,), anchor="lm", stroke=2)
    sl = sub_line(f)
    if sl:
        ar(d, (x + 28, y + 140), sl, F["call"], fill=(235, 235, 240, al), anchor="lm", stroke=2)
    base.alpha_composite(lay)


def corner_block(base, title, sub, a, tf=None):
    """The only text style in the film: a lower-left title with one small line under it."""
    if a <= 0:
        return
    al = int(255 * a); x, y = 64, H - 190
    sc = Image.new("L", (W, H), 0); ImageDraw.Draw(sc).ellipse((x - 220, y - 120, x + 760, y + 260), fill=int(120 * a))
    sc = sc.filter(ImageFilter.GaussianBlur(70))
    base.alpha_composite(Image.merge("RGBA", (sc.point(lambda v: 0),) * 3 + (sc,)))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rectangle((x, y - 18, x + 6, y + 118), fill=ORANGE + (al,))
    ar(d, (x + 26, y + 22), title, tf or F["big"], fill=(255, 255, 255, al), anchor="lm", stroke=3)
    if sub:
        ar(d, (x + 28, y + 96), sub, F["call"], fill=(255, 220, 190, al), anchor="lm", stroke=2)
    base.alpha_composite(lay)


def title_card(base, f):
    corner_block(base, "رحلة بيرسيفيرانس", "من الأرض إلى فوهة جيزيرو على المريخ", fade(f, 14, 92, 12))


def end_card(base, f):
    a = min(ease((f - 1395) / 10.0), 1.0)
    corner_block(base, "بيرسيفيرانس", "203 أيام · 472 مليون كم · سبع دقائق للهبوط", a)
    if a > 0:
        d = ImageDraw.Draw(base)
        d.text((W - 40, H - 28), "3D: NASA/JPL-Caltech · Maps: Solar System Scope (CC BY 4.0) · Data: NASA/JPL, ULA",
               font=F["tiny"], fill=(190, 195, 205, int(170 * a)), anchor="rs")


ORDER = (list(range(1, 97)) + list(range(1441, 1537)) + list(range(97, 505)) + list(range(1537, 1777))
         + list(range(505, 1336)) + list(range(1777, 2113)) + list(range(1393, 1441)))
POS = {f: i for i, f in enumerate(ORDER)}


def shot_of(f):
    for name, (a, b) in SHOTS.items():
        if a <= f <= b:
            return name


SHOTS = {"s01_earth": (1, 96), "s02_pad": (97, 216), "s03_srb": (217, 312), "s04_fairing": (313, 408),
         "s05_centaur": (409, 504), "s06_sep": (505, 600), "s07_cruise": (601, 720), "s08_approach": (721, 816),
         "s09_entry": (817, 936), "s10_chute": (937, 1032), "s11_powered": (1033, 1128), "s12_skycrane": (1129, 1272),
         "s13_surface": (1273, 1392), "s14_end": (1393, 1440), "s01b_slc41": (1441, 1536), "s05x_layers": (1537, 1776),
         "s15a_deploy": (1777, 1920), "s15b_flight": (1921, 2064), "s15c_shadow": (2065, 2112)}


S05X_CUTS = [1537, 1641, 1684, 1724, 1777]


def render_frame(f, labels):
    """Minimal text: one lower-left block per stage, plus a small location map on a few stages."""
    base = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if f <= 96:
        title_card(base, f)
        return base
    if 1393 <= f <= 1440:
        end_card(base, f)
        return base
    ph = next(p for p in PHASES if p[0] <= f <= p[1])
    s0, s1 = ph[0], ph[1] + 1
    if 1537 <= f <= 1776:
        s0 = max(c for c in S05X_CUTS if c <= f); s1 = min(c for c in S05X_CUTS if c > f)
    a = min(ease((f - s0) / 8.0), ease((s1 - f) / 6.0))
    simple_title(base, ph, f, a)
    if ph[7]:
        draw_map(base, ph[7][0], ph[7][1], f, a)
    return base


def main():
    a = sys.argv[1:]
    ldir, out = a[0], a[1]
    os.makedirs(out, exist_ok=True)
    labels = {}
    for name in SHOTS:
        p = os.path.join(ldir, f"labels_{name}.json")
        if os.path.exists(p):
            labels[name] = json.load(open(p))
    r = a[a.index("--frames") + 1].split("-") if "--frames" in a else ("1", "2112")
    for f in range(int(r[0]), int(r[1]) + 1):
        render_frame(f, labels).save(os.path.join(out, f"f{f:04d}.png"), compress_level=1)
    print("overlay done", r)


if __name__ == "__main__":
    main()
