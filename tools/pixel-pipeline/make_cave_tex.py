"""نسيج المغارة بكثافة الكاميرا نفسها (64 بكسل = مترين = 32 بكسل/متر) وبألوان صورة المغارة.
بلاط حجري غير منتظم، وشقوق، وحواف مضيئة من جهة واحدة، كله قابل للتكرار بلا خط ظاهر.
التشغيل: python3 tools/pixel-pipeline/make_cave_tex.py game/assets/tex
"""
import random, sys
from PIL import Image

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
N = 64
SEAM = (21, 18, 29)       # 15121d
DARK = (39, 30, 33)       # 271e21

def hexc(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

def slabs(seed, base, rows, jitter=6):
    """بلاط صفوف بعروض عشوائية (مثل أرضية المعبد في الصورة)."""
    rnd = random.Random(seed)
    img = Image.new("RGB", (N, N), SEAM)
    px = img.load()
    y = 0
    for h in rows:
        x = rnd.randint(0, 20)
        start = x
        while x < start + N:
            w = rnd.randint(14, 26)
            col = mix(hexc(rnd.choice(base)), (0, 0, 0), rnd.uniform(0.0, 0.18))
            for yy in range(y + 1, y + h):
                for xx in range(x + 1, x + w):
                    c = col
                    if yy == y + 1 or xx == x + 1:
                        c = mix(col, (230, 200, 150), 0.16)  # حافة يلمسها الضوء
                    elif yy == y + h - 1 or xx == x + w - 1:
                        c = mix(col, (0, 0, 0), 0.28)
                    elif rnd.random() < 0.06:
                        c = mix(col, (0, 0, 0), 0.22)       # نقر الحجر
                    elif rnd.random() < 0.03:
                        c = mix(col, (230, 200, 150), 0.12)
                    px[xx % N, yy % N] = c
            # شق داخل بعض البلاطات
            if rnd.random() < 0.45:
                cx, cy = x + rnd.randint(3, w - 3), y + rnd.randint(2, h - 2)
                for _ in range(rnd.randint(4, 9)):
                    if y < cy < y + h - 1:
                        px[cx % N, cy % N] = DARK
                    cx += 1
                    cy += rnd.choice((-1, 0, 0, 1))
            x += w
        y += h
    return img

def rock(seed, base):
    rnd = random.Random(seed)
    img = Image.new("RGB", (N, N))
    px = img.load()
    cells = [(rnd.randrange(N), rnd.randrange(N), hexc(rnd.choice(base))) for _ in range(18)]
    for y in range(N):
        for x in range(N):
            ds = sorted(((min(abs(x - cx), N - abs(x - cx)) ** 2 + min(abs(y - cy), N - abs(y - cy)) ** 2, c, cy) for cx, cy, c in cells))
            d0, c, cy = ds[0]
            edge = ds[1][0] - d0
            col = c
            if edge < 10:
                col = SEAM
            elif edge < 26 and (y - cy) < 0:
                col = mix(c, (230, 200, 150), 0.14)
            elif (x * 7 + y * 13 + seed) % 11 == 0:
                col = mix(c, (0, 0, 0), 0.2)
            px[x, y] = col
    return img

floor_a = ["5b4b3d", "635243", "57483a", "4e4136", "6a5848"]
floor_b = ["4f4a4a", "5a5250", "48413f", "5e5653"]
wall = ["4a3b30", "554436", "3f332b", "5b4b3d"]
slabs(3, floor_a, [14, 18, 14, 18]).save(f"{OUT}/floor_a.png")
slabs(9, floor_b, [16, 16, 16, 16]).save(f"{OUT}/floor_b.png")
slabs(21, wall, [8, 8, 8, 8, 8, 8, 8, 8]).save(f"{OUT}/wall_bricks.png")
rock(5, ["3f332b", "4a3b30", "554436", "392d26"]).save(f"{OUT}/rock.png")
print("ok")
