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
    (1273, 1392, "على سطح المريخ", "ON THE SURFACE · JEZERO CRATER", None,
     ["فوهة جيزيرو · 18.44° شمالاً · 77.45° شرقاً", "قطرها 45 كم · كانت بحيرة قبل ~3.5 مليار سنة", "إنجينيوتي: 19 أبريل 2021 أول طيران على كوكب آخر"],
     "تبحث المركبة عن آثار حياة مجهرية قديمة، وتجمع عينات صخرية لإعادتها إلى الأرض", ("jezero", (77.45, 18.44))),
]

CALLOUTS = {   # shot -> [(label key, AR text, EN, f_in, f_out[, side, dy])]
    "s01b_slc41": [("atlas", "أطلس 5 + بيرسيفيرانس", "Atlas V", 1446, 1500, 1, -90), ("tower", "برج مانع للصواعق", "Lightning tower", 1470, 1532, -1, -60),
                   ("lh2", "خزان الهيدروجين السائل", "LH2 sphere", 1480, 1532, 1, 80), ("pad", "منصة الإطلاق", "Pad", 1500, 1536, -1, 70)],
    "s05x_layers": [("ev_srb", "انفصال المعززات · نحو 45 كم", "", 1572, 1634, 1, 70), ("ev_plf", "فصل الغطاء · نحو 115 كم", "", 1590, 1634, 1, 70),
                    ("ev_sep1", "فصل المرحلة الأولى · نحو 150 كم", "", 1602, 1634, 1, 70),
                    ("craft", "مدار الانتظار · نحو 200 كم", "", 1648, 1682, 1, 70),
                    ("ev_mes2", "الاشتعال الثاني لسنتور", "", 1684, 1706, 1, -90), ("ev_meco2", "سرعة الإفلات 11.6 كم/ث", "", 1706, 1726, 1, -90),
                    ("ev_sep", "انفصال المركبة · فوق إندونيسيا", "", 1726, 1776, 1, -90), ("to_mars", "نحو المريخ", "", 1744, 1776, 1, 60)],
    "s02_pad": [("atlas", "أطلس 5 (541)", "Atlas V 541", 100, 160)],
    "s03_srb": [("srb", "معزز صلب AJ-60A", "Solid rocket booster", 254, 300)],
    "s04_fairing": [("fairing", "غطاء الحمولة", "Payload fairing", 318, 352), ("spacecraft", "المركبة داخل الغطاء", "Mars 2020 spacecraft", 362, 404)],
    "s05_centaur": [("core", "المرحلة الأولى", "Atlas booster", 440, 476), ("centaur", "مرحلة سنتور", "Centaur upper stage", 474, 500)],
    "s06_sep": [("spacecraft", "مركبة مارس 2020", "Mars 2020 spacecraft", 548, 596)],
    "s07_cruise": [("earth", "الأرض", "Earth", 606, 716), ("mars", "المريخ", "Mars", 606, 716), ("sun", "الشمس", "Sun", 606, 650),
                   ("craft", "المركبة", "Spacecraft", 640, 712)],
    "s08_approach": [("cruise", "مرحلة الرحلة", "Cruise stage", 748, 790), ("cbm", "كتلة توازن", "Balance mass", 772, 806)],
    "s09_entry": [("heatshield", "الدرع الحراري · نحو 1,300 °م", "Heat shield", 860, 930)],
    "s10_chute": [("chute", "المظلة 21.5 م", "Supersonic parachute", 972, 998), ("heatshield", "الدرع الحراري", "Heat shield", 1004, 1030)],
    "s11_powered": [("backshell", "الغطاء الخلفي + المظلة", "Backshell", 1050, 1090), ("descent", "مرحلة الهبوط + المركبة", "Descent stage", 1072, 1124)],
    "s12_skycrane": [("descent", "مرحلة الهبوط", "Descent stage", 1140, 1200), ("rover", "بيرسيفيرانس", "Perseverance", 1150, 1214)],
    "s13_surface": [("rover", "بيرسيفيرانس", "Perseverance", 1280, 1330), ("ingenuity", "إنجينيوتي 1.8 كغ", "Ingenuity helicopter", 1342, 1390)],
}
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
    card = Image.new("RGBA", (mw + 16, mh + 54), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
    d.rounded_rectangle((0, 0, mw + 15, mh + 53), 14, fill=(8, 10, 16, 190), outline=(255, 255, 255, 60), width=2)
    card.paste(img, (8, 46))
    ar(d, (mw + 4, 8), title, F["small"], fill=WHITE)
    en(d, (12, 14), kind.upper().replace("_FL", " · FLORIDA"), F["tiny"], fill=GREY)
    def pxy(lon, lat):
        return (8 + (lon - lo0) / (lo1 - lo0) * mw, 46 + (la1 - lat) / (la1 - la0) * mh)
    if kind == "world":
        pts = [pxy(*p) for p in WORLD_TRACK]
        for i in range(len(pts) - 1):
            d.line([pts[i], pts[i + 1]], fill=(255, 200, 80, 230), width=3)
    if kind == "jezero":
        kmpx = 59.3 * (lo1 - lo0) / mw                          # km per pixel (1 deg ~ 59.3 km on Mars)
        cx, cy = pxy(77.45, 18.44); r = max(22.5 / kmpx, 5.0)    # Jezero: 45 km across
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(255, 255, 255, 230), width=2)
        ar(d, (cx - 18, cy - 34), "جيزيرو (45 كم)", F["tiny"], fill=WHITE, anchor="ra")
        ix, iy = pxy(85.0, 12.5)
        ar(d, (ix, iy), "حوض إيسيديس", F["tiny"], fill=(255, 225, 190, 220), anchor="mm")
        L100 = 100.0 / kmpx; bx, by = 22, 46 + mh - 16
        d.line([(bx, by), (bx + L100, by)], fill=WHITE, width=3)
        d.line([(bx, by - 5), (bx, by + 5)], fill=WHITE, width=2); d.line([(bx + L100, by - 5), (bx + L100, by + 5)], fill=WHITE, width=2)
        ar(d, (bx + L100 + 8, by), "100 كم", F["tiny"], fill=WHITE, anchor="lm")
    if marker:
        x, y = pxy(*marker); pulse = 0.5 + 0.5 * math.sin(f * 0.35)
        rr = 9 + 6 * pulse
        d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=ORANGE + (int(200 * (1 - pulse * 0.6)),), width=3)
        d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=ORANGE + (255,))
    a = np.array(card); a[..., 3] = (a[..., 3] * alpha).astype(np.uint8)
    base.alpha_composite(Image.fromarray(a), (X, Y))


# ------------------------------------------------------------------ panels
def phase_strip(d, idx, a):
    n = len(PHASES); x0, x1, y = 560, 1360, 44
    d.line([(x0, y), (x1, y)], fill=(255, 255, 255, int(70 * a)), width=2)
    for i in range(n):
        x = x1 - (x1 - x0) * i / (n - 1)        # RTL: phase 1 on the right
        if i < idx:
            d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(255, 255, 255, int(220 * a)))
        elif i == idx:
            d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=ORANGE + (int(255 * a),))
        else:
            d.ellipse((x - 6, y - 6, x + 6, y + 6), outline=(255, 255, 255, int(120 * a)), width=2)
    ar(d, (x1 + 34, y), f"المرحلة {idx + 1} من {n}", F["small"], fill=(255, 255, 255, int(230 * a)), anchor="lm")


def wrap_ar(d, text, f, width):
    """Greedy word wrap measured with the shaped (RTL) text width."""
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if cur and d.textlength(t, font=f, direction="rtl", language="ar") > width:
            lines.append(cur); cur = w
        else:
            cur = t
    return lines + ([cur] if cur else [])


TITLE_FONTS = [font(44, "Bold"), font(38, "Bold"), font(33, "Bold")]


def data_panel(base, ph, f, a):
    f0, f1, title, eng, ck, rows, exp, _ = ph
    pw = 760
    probe = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    exl = wrap_ar(probe, exp, F["exp"], pw - 70)
    phh = 112 + 42 * len(rows) + 14 + 34 * len(exl) + 10
    card = Image.new("RGBA", (pw, phh), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
    d.rounded_rectangle((0, 0, pw - 1, phh - 1), 18, fill=(8, 10, 16, 175))
    d.rectangle((pw - 8, 18, pw - 1, phh - 18), fill=ORANGE + (255,))
    room = pw - 30 - (26 + d.textlength(eng, font=F["en"]) + 28)
    tf = next((t for t in TITLE_FONTS if d.textlength(title, font=t, direction="rtl", language="ar") < room), None)
    if tf is None:                       # still too long: English line drops below the clock instead
        tf = TITLE_FONTS[1]
        en(d, (26, 82), eng, F["en"], fill=ORANGE); eng = ""
    ar(d, (pw - 30, 10 + (44 - tf.size) // 2), title, tf, fill=WHITE)
    if eng:
        en(d, (26, 24), eng, F["en"], fill=ORANGE)
    c = clock(ck, f)
    if c:
        if c.startswith(("T", "E")):
            d.text((26, 52), c, font=F["row"], fill=CYAN)
        else:
            ar(d, (pw - 30, 70), c, F["row"], fill=CYAN)
    y = 112
    for i, r in enumerate(rows):
        ra = ease((f - f0 - 6 - 5 * i) / 8.0)
        if ra <= 0:
            continue
        ar(d, (pw - 52, y), r, F["row"], fill=(255, 255, 255, int(255 * ra)))
        d.ellipse((pw - 40, y + 18, pw - 32, y + 26), fill=ORANGE + (int(255 * ra),))
        y += 42
    ea = ease((f - f0 - 22) / 10.0)
    if ea > 0:
        for k, ln in enumerate(exl):
            ar(d, (pw - 30, y + 8 + 34 * k), ln, F["exp"], fill=(210, 215, 225, int(255 * ea)))
    arr = np.array(card); arr[..., 3] = (arr[..., 3] * a).astype(np.uint8)
    base.alpha_composite(Image.fromarray(arr), (48, H - phh - 70))


ALT = {1441: "كيب كانافيرال · فلوريدا", 217: "الارتفاع نحو 45 كم · الستراتوسفير", 313: "الارتفاع نحو 115 كم · الثرموسفير",
       409: "الارتفاع نحو 150 كم · الثرموسفير", 505: "الارتفاع نحو 1,000 كم · فوق إندونيسيا"}


def simple_title(base, ph, f, a):
    """Minimal lower-left title: the stage name and the real mission clock. Nothing to read."""
    if a <= 0:
        return
    f0, f1, title, eng, ck, rows, exp, _ = ph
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
    if f0 in ALT:
        ar(d, (x + 28, y + 140), ALT[f0], F["call"], fill=(235, 235, 240, al), anchor="lm", stroke=2)
    base.alpha_composite(lay)


def callout(d, pos, text, eng, a, side=1, dy=-90):
    x, y, z = pos
    if z <= 0 or not (0.02 < x < 0.98 and 0.05 < y < 0.95):
        return
    px, py = x * W, y * H
    ex, ey = px + side * 110, py + dy
    al = int(255 * a)
    d.line([(px, py), (ex, ey), (ex + side * 200, ey)], fill=(255, 255, 255, al), width=2)
    d.ellipse((px - 6, py - 6, px + 6, py + 6), outline=(255, 255, 255, al), width=2)
    d.ellipse((px - 2.5, py - 2.5, px + 2.5, py + 2.5), fill=ORANGE + (al,))
    tx = ex + side * 200
    if side > 0:
        ar(d, (tx, ey - 40), text, F["call"], fill=(255, 255, 255, al), stroke=2)
    else:
        ar(d, (tx + d.textlength(text, font=F["call"], direction="rtl", language="ar"), ey - 40), text, F["call"], fill=(255, 255, 255, al), stroke=2)


LAYER_NAMES = [("L_thermo", "الثرموسفير  85–600 كم", (215, 170, 255)), ("L_karman", "خط كارمان 100 كم · بداية الفضاء", (255, 255, 255)),
               ("L_meso", "الميزوسفير  50–85 كم", (170, 170, 255)), ("L_strato", "الستراتوسفير  12–50 كم", (140, 190, 255)),
               ("L_tropo", "التروبوسفير  0–12 كم", (150, 215, 255))]


def layer_labels(base, lab, f):
    a = fade(f, 1541, 1632, 8)
    if a <= 0:
        return
    d = ImageDraw.Draw(base); al = int(255 * a)
    for key, text, col in LAYER_NAMES:
        if key not in lab:
            continue
        y = lab[key][1] * H
        if not 90 < y < H - 270:
            continue
        ar(d, (40, y), text, F["call"], fill=col + (al,), anchor="lm", stroke=2)
    ar(d, (40, 64), "(سماكة الطبقات مكبَّرة للتوضيح)", F["tiny"], fill=(200, 200, 210, int(200 * a)), anchor="lm", stroke=1)


def title_card(base, f):
    d = ImageDraw.Draw(base)
    a = fade(f, 14, 92, 12)
    if a <= 0:
        return
    al = int(255 * a)
    ar(d, (W // 2, 400), "رحلة بيرسيفيرانس", F["title"], fill=(255, 255, 255, al), anchor="mm", stroke=3)
    ar(d, (W // 2, 500), "من الأرض إلى فوهة جيزيرو على المريخ", F["sub"], fill=(255, 220, 190, al), anchor="mm", stroke=2)
    d.text((W // 2, 560), "MARS 2020 · PERSEVERANCE", font=F["small"], fill=(200, 205, 215, al), anchor="mm")


def touchdown_banner(base, f):
    a = fade(f, 1216, 1262, 6)
    if a <= 0:
        return
    d = ImageDraw.Draw(base); al = int(255 * a)
    d.rounded_rectangle((W // 2 - 420, 120, W // 2 + 420, 250), 20, fill=(8, 10, 16, int(180 * a)), outline=ORANGE + (al,), width=3)
    ar(d, (W // 2, 160), "هبوط آمن على المريخ!", F["big"], fill=(255, 255, 255, al), anchor="mm")
    d.text((W // 2, 222), "18 FEB 2021 · 20:55 UTC · JEZERO CRATER", font=F["small"], fill=(255, 200, 150, al), anchor="mm")


def ingenuity_banner(base, f):
    for (f0, f1, t1, t2) in [(1334, 1366, "بعد 44 يوماً: إنزال إنجينيوتي", "3 أبريل 2021"),
                             (1368, 1392, "أول طيران على كوكب آخر", "19 أبريل 2021")]:
        a = fade(f, f0, f1, 5)
        if a <= 0:
            continue
        d = ImageDraw.Draw(base); al = int(255 * a)
        d.rounded_rectangle((W // 2 - 520, 110, W // 2 + 520, 220), 18, fill=(8, 10, 16, int(170 * a)))
        ar(d, (W // 2, 148), t1, F["phase"], fill=(255, 255, 255, al), anchor="mm")
        ar(d, (W // 2, 196), t2, F["small"], fill=(255, 205, 160, al), anchor="mm")


_HIRISE = None


def end_card(base, f):
    global _HIRISE
    a = ease((f - 1395) / 10.0)
    if a <= 0:
        return
    d = ImageDraw.Draw(base); al = int(255 * a)
    ar(d, (W - 90, 120), "بيرسيفيرانس", F["title"], fill=(255, 255, 255, al), stroke=3)
    ar(d, (W - 90, 225), "203 أيام · 472 مليون كم · هبوط في سبع دقائق", F["sub"], fill=(255, 215, 180, al), stroke=2)
    if _HIRISE is None:
        p = f"{ASSETS}/refs/r12.jpg"
        _HIRISE = Image.open(p).convert("RGB").resize((800, 450), Image.LANCZOS) if os.path.exists(p) else None
    if _HIRISE is not None:
        card = Image.new("RGBA", (832, 540), (0, 0, 0, 0)); cd = ImageDraw.Draw(card)
        cd.rounded_rectangle((0, 0, 831, 539), 16, fill=(8, 10, 16, 200), outline=(255, 255, 255, 70), width=2)
        card.paste(_HIRISE, (16, 70))
        ar(cd, (812, 14), "أين استقرت كل قطعة؟ (صورة HiRISE من المدار)", F["row"], fill=WHITE)
        cd.text((16, 525), "NASA/JPL-Caltech/University of Arizona", font=F["tiny"], fill=GREY, anchor="ls")
        arr = np.array(card); arr[..., 3] = (arr[..., 3] * a).astype(np.uint8)
        base.alpha_composite(Image.fromarray(arr), (W - 832 - 70, 300))
    d.text((60, H - 40), "3D: NASA/JPL-Caltech (Perseverance, Ingenuity) · Maps: Solar System Scope (CC BY 4.0) · Data: NASA/JPL, ULA",
           font=F["tiny"], fill=(190, 195, 205, int(200 * a)), anchor="ls")


ORDER = (list(range(1, 97)) + list(range(1441, 1537)) + list(range(97, 505)) + list(range(1537, 1777))
         + list(range(505, 1441)))
POS = {f: i for i, f in enumerate(ORDER)}


def shot_of(f):
    for name, (a, b) in SHOTS.items():
        if a <= f <= b:
            return name


SHOTS = {"s01_earth": (1, 96), "s02_pad": (97, 216), "s03_srb": (217, 312), "s04_fairing": (313, 408),
         "s05_centaur": (409, 504), "s06_sep": (505, 600), "s07_cruise": (601, 720), "s08_approach": (721, 816),
         "s09_entry": (817, 936), "s10_chute": (937, 1032), "s11_powered": (1033, 1128), "s12_skycrane": (1129, 1272),
         "s13_surface": (1273, 1392), "s14_end": (1393, 1440), "s01b_slc41": (1441, 1536), "s05x_layers": (1537, 1776)}


def render_frame(f, labels):
    base = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if f <= 96:
        title_card(base, f)
        return base
    if 1393 <= f <= 1440:
        end_card(base, f)
        return base
    d = ImageDraw.Draw(base)
    idx = next(i for i, p in enumerate(PHASES) if p[0] <= f <= p[1])
    ph = PHASES[idx]
    a = min(ease((f - ph[0]) / 8.0), ease((ph[1] + 1 - f) / 6.0))
    sa = min(ease((POS[f] - POS[1441]) / 12.0), ease((POS[1392] - POS[f]) / 10.0))
    phase_strip(d, idx, sa)
    simple_title(base, ph, f, a)
    if ph[7]:
        draw_map(base, ph[7][0], ph[7][1], f, a)
    sh = shot_of(f)
    lab = labels.get(sh, {}).get(str(f), {})
    d = ImageDraw.Draw(base)
    for i, c in enumerate(CALLOUTS.get(sh, [])):
        key, t, e, f0, f1 = c[:5]
        ca = fade(f, f0, f1, 6)
        if ca > 0 and key in lab:
            side = c[5] if len(c) > 5 else (1 if lab[key][0] < 0.62 else -1)
            callout(d, lab[key], t, e, ca, side, c[6] if len(c) > 6 else -90)
    if sh == "s05x_layers":
        layer_labels(base, lab, f)
    touchdown_banner(base, f)
    ingenuity_banner(base, f)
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
    r = a[a.index("--frames") + 1].split("-") if "--frames" in a else ("1", "1776")
    for f in range(int(r[0]), int(r[1]) + 1):
        render_frame(f, labels).save(os.path.join(out, f"f{f:04d}.png"), compress_level=1)
    print("overlay done", r)


if __name__ == "__main__":
    main()
