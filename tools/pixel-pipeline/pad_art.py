"""أزرار اللمس بكسل آرت: أقراص لازورد بإطار ذهب ورموز محفورة (نفس روح عصا التحكم القديمة).
يُرسم كل بكسل هنا، ويُعرض في اللعبة ×2 بلا تنعيم.  تشغيل: python3 tools/pixel-pipeline/pad_art.py
"""
from PIL import Image
import math, os, random

OUT = os.path.join(os.path.dirname(__file__), "../../game/assets/ui3")
os.makedirs(OUT, exist_ok=True)

INK = (20, 14, 12, 255)
GOLD_HI = (246, 214, 120, 255)
GOLD = (214, 160, 58, 255)
GOLD_LO = (140, 90, 34, 255)
CREAM = (248, 228, 168, 255)
CREAM_LO = (200, 160, 92, 255)
FACES = {
    "lapis": [(52, 78, 150), (38, 58, 118), (26, 40, 86)],
    "terra": [(176, 82, 44), (142, 60, 34), (102, 40, 24)],
    "faience": [(44, 140, 128), (30, 108, 100), (20, 76, 72)],
    "basalt": [(70, 62, 74), (52, 46, 58), (36, 32, 42)],
}

ICONS = {
    "jump": """
......X......
.....XXX.....
....XXXXX....
...XXXXXXX...
..XXXXXXXXX..
.....XXX.....
.....XXX.....
.....XXX.....
.............
.XXXXXXXXXXX.
.XXXXXXXXXXX.
""",
    "run": """
.XX....XX....
..XX....XX...
...XX....XX..
....XX....XX.
.....XX....XX
....XX....XX.
...XX....XX..
..XX....XX...
.XX....XX....
""",
    "swap": """
........X....
........XX...
.XXXXXXXXXX..
.XXXXXXXXXXX.
........XX...
........X....
....X........
...XX........
.XXXXXXXXXXX.
..XXXXXXXXXX.
...XX........
....X........
""",
    "grab": """
.....X.X.....
...X.X.X.X...
...X.X.X.X...
...X.X.X.X...
...XXXXXXX...
.X.XXXXXXX...
.XXXXXXXXX...
..XXXXXXXX...
..XXXXXXXX...
...XXXXXX....
....XXXXX....
....XXXXX....
""",
    "throw": """
........XXXX.
.......o..XXX
......o....XX
.....o....X.X
....o........
...o.........
.XXX.........
XXXXX........
XXXXX........
XXXXX........
.XXX.........
""",
    "map": """
.XXXXXXXXXXX.
XXXXXXXXXXXXX
XXoXoXXXXXXXX
XXXoXXXXXXXXX
XXoXoXXoXXXXX
XXXXXXXoXXXXX
XXXXXooXXXXXX
XXXXoXXXXoXoX
XXXoXXXXXXoXX
XXXXXXXXXoXoX
.XXXXXXXXXXX.
""",
    "pause": """
..XXX.XXX..
..XXX.XXX..
..XXX.XXX..
..XXX.XXX..
..XXX.XXX..
..XXX.XXX..
..XXX.XXX..
""",
    "ankh": """
....XXXXX....
...XX...XX...
...X.....X...
...XX...XX...
....XX.XX....
XXXXXXXXXXXXX
XXXXXXXXXXXXX
.....XXX.....
.....XXX.....
.....XXX.....
.....XXX.....
.....XXX.....
""",
}


def disc(size, face, pressed=False, double=False):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    px = im.load()
    c = (size - 1) / 2.0
    R = size / 2.0 - 0.6
    rnd = random.Random(size * 7 + len(face))
    f = FACES[face]
    for y in range(size):
        for x in range(size):
            dx, dy = x - c, y - c
            d = math.hypot(dx, dy)
            if d > R:
                continue
            a = math.atan2(dy, dx)  # الضوء من أعلى اليسار
            lit = -math.cos(a + math.pi * 0.75)  # 1 أعلى يسار، -1 أسفل يمين
            if d > R - 1.0:
                px[x, y] = INK
            elif d > R - 3.0 or (double and R - 6.0 < d <= R - 5.0):
                if pressed:
                    lit = -lit
                px[x, y] = GOLD_HI if lit > 0.45 else (GOLD_LO if lit < -0.35 else GOLD)
            elif d > R - 4.0 or (double and R - 5.0 < d <= R - 4.0):
                px[x, y] = INK
            else:
                # وجه الحجر: تدرج ثلاث درجات + نقش حبيبي (dither) خفيف
                t = (dy / R) * (1 if not pressed else -1) + rnd.uniform(-0.18, 0.18)
                k = 0 if t < -0.35 else (1 if t < 0.35 else 2)
                if pressed:
                    k = min(2, k + 1)
                col = f[k]
                px[x, y] = col + (255,)
    return im


def stamp(im, name, cx, cy, dim=False):
    rows = [r for r in ICONS[name].strip("\n").split("\n")]
    h = len(rows)
    w = max(len(r) for r in rows)
    ox, oy = int(round(cx - w / 2)), int(round(cy - h / 2))
    px = im.load()
    cells = {}
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch in "Xo":
                cells[(i, j)] = ch
    # ظل محفور (أسفل يمين) ثم الرمز
    for (i, j), ch in cells.items():
        for di, dj in ((1, 1), (1, 0), (0, 1)):
            if (i + di, j + dj) not in cells:
                p = (ox + i + di, oy + j + dj)
                if 0 <= p[0] < im.size[0] and 0 <= p[1] < im.size[1] and px[p][3] > 0:
                    px[p] = INK
    for (i, j), ch in cells.items():
        col = CREAM if ch == "X" else INK
        if ch == "X" and (i, j - 1) not in cells:
            col = (255, 246, 212, 255)  # حافة علوية مضيئة
        elif ch == "X" and (i, j + 1) not in cells:
            col = CREAM_LO
        px[ox + i, oy + j] = col


def save(im, name):
    im.save(os.path.join(OUT, name + ".png"))


SPEC = {  # الاسم: (القطر، لون الوجه، الرمز، إطار مزدوج)
    "action": (38, "terra", "ankh", True),
    "jump": (30, "lapis", "jump", False),
    "run": (26, "lapis", "run", False),
    "grab": (30, "faience", "grab", False),
    "throw": (30, "faience", "throw", False),
    "swap": (28, "basalt", None, False),
    "map": (28, "lapis", "map", False),
    "pause": (22, "basalt", "pause", False),
}

for n, (s, face, icon, dbl) in SPEC.items():
    for pressed in (False, True):
        im = disc(s, face, pressed, dbl)
        if icon:
            stamp(im, icon, s / 2.0 - 0.5 + (1 if pressed else 0), s / 2.0 - 0.5 + (1 if pressed else 0))
        save(im, "btn_%s%s" % (n, "_on" if pressed else ""))

# قاعدة العصا: حلقة حجر داكنة بإطار ذهب منقّط و4 مثلثات محفورة
S = 52
im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
px = im.load()
c = (S - 1) / 2.0
R = S / 2.0 - 0.6
for y in range(S):
    for x in range(S):
        d = math.hypot(x - c, y - c)
        a = math.atan2(y - c, x - c)
        if d > R:
            continue
        if d > R - 1:
            px[x, y] = INK
        elif d > R - 3:
            seg = int((a + math.pi) / (math.pi * 2) * 32) % 2
            px[x, y] = GOLD if seg else GOLD_LO
        elif d > R - 4:
            px[x, y] = INK
        else:
            k = (x + y) % 2 == 0 and d > R - 8
            px[x, y] = (30, 26, 40, 150 if not k else 175)
from PIL import ImageDraw
dr = ImageDraw.Draw(im)
m = S // 2
for (ux, uy) in ((0, -1), (1, 0), (0, 1), (-1, 0)):  # مثلث محفور يشير للخارج
    tip = (m + ux * 20, m + uy * 20)
    b1 = (m + ux * 16 - uy * 4, m + uy * 16 + ux * 4)
    b2 = (m + ux * 16 + uy * 4, m + uy * 16 - ux * 4)
    dr.polygon([tip, b1, b2], fill=GOLD, outline=INK)
save(im, "stick_base")

# المقبض: قرص ذهبي صغير مع عين حورس مبسطة؟ لا، بسيط: قرص ذهب مقبّب
S = 22
im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
px = im.load()
c = (S - 1) / 2.0
R = S / 2.0 - 0.6
for y in range(S):
    for x in range(S):
        dx, dy = x - c, y - c
        d = math.hypot(dx, dy)
        if d > R:
            continue
        if d > R - 1:
            px[x, y] = INK
            continue
        l = -(dx + dy) / (R * 1.4) + 0.15
        if math.hypot(dx + 3.5, dy + 3.5) < 2.2:
            px[x, y] = (255, 246, 212, 255)
        elif l > 0.35:
            px[x, y] = GOLD_HI
        elif l > -0.35:
            px[x, y] = GOLD
        else:
            px[x, y] = GOLD_LO
save(im, "stick_knob")
print("ok", sorted(os.listdir(OUT)))
