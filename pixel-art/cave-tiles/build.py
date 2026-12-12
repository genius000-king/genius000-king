# بلاط وجدران المغارة: 32 بكسل = 1 متر. كل نقش مرسوم هنا، والعشوائية ببذور ثابتة.
import sys, os, random
sys.path.insert(0, "/home/user/genius000-king/.claude/skills/pixel-art-studio/scripts")
from pixelstudio import Sprite
from PIL import Image
OUT = "/home/user/genius000-king/game/assets/tex"; os.makedirs(OUT, exist_ok=True)

# رمل/حجر رملي: ظل بارد بنفسجي، ضوء دافئ (نفس لوحة الصورة المرجعية)
SAND = ["#2a2233", "#463a40", "#6a5848", "#8f7656", "#b39468", "#d2b27e"]
GAP = "#1a1524"

def flagstones(seed):
    """أرضية 64×64 (مترين): حجارة مستطيلة غير متساوية، لكل حجر درجة وحافة مضيئة وحافة ظل."""
    rnd = random.Random(seed)
    s = Sprite(64, 64)
    s.rect(0, 0, 63, 63, GAP)
    rows = [(0, 15), (16, 35), (36, 49), (50, 63)]
    for ri, (y0, y1) in enumerate(rows):
        x = -rnd.randint(4, 14) if ri % 2 else 0
        while x < 64:
            w = rnd.choice([14, 18, 22, 26])
            x0, x1 = x + 1, min(x + w - 1, 64 + 30)
            base = rnd.choice([2, 3, 3, 4])
            for xx in range(x0, x1 + 1):
                for yy in range(y0 + 1, y1):
                    s.px(xx % 64, yy, SAND[base])
            for xx in range(x0, x1 + 1):  # حافة عليا مضيئة، سفلى مظلمة
                s.px(xx % 64, y0 + 1, SAND[base + 1]); s.px(xx % 64, y1 - 1, SAND[base - 1])
            for yy in range(y0 + 1, y1):
                s.px(x0 % 64, yy, SAND[base + 1] if yy < y1 - 1 else SAND[base]); s.px(x1 % 64, yy, SAND[base - 1])
            # تشققات وحُفر صغيرة
            for _ in range(rnd.randint(1, 3)):
                cx, cy = rnd.randint(x0 + 2, x1 - 2), rnd.randint(y0 + 3, y1 - 3)
                s.px(cx % 64, cy, SAND[base - 1]); s.px((cx + 1) % 64, cy, SAND[base - 1]); s.px(cx % 64, cy - 1, SAND[base + 1])
            if rnd.random() < 0.35:
                cx, cy = rnd.randint(x0 + 3, x1 - 6), rnd.randint(y0 + 3, y1 - 3)
                for k in range(rnd.randint(3, 6)):
                    s.px((cx + k) % 64, cy + (k // 2) * rnd.choice([0, 1]), GAP)
            x += w
    s.noise(0, 0, 63, 63, SAND[1], density=0.025, seed=seed, only=SAND[2])
    s.noise(0, 0, 63, 63, SAND[4], density=0.02, seed=seed + 1, only=SAND[3])
    return s

def bricks(seed, glyphs=False):
    """جدار 64×64: كتل حجر رملي كبيرة 32×16 (متر × نصف متر) كالمعابد، مع أعمدة نقوش محفورة."""
    rnd = random.Random(seed)
    s = Sprite(64, 64)
    s.rect(0, 0, 63, 63, GAP)
    for r in range(4):
        y0 = r * 16
        off = rnd.choice([0, 12, 20]) if not glyphs else 0
        widths = [32, 32] if glyphs else rnd.choice([[32, 32], [20, 44], [40, 24]])
        x0 = off
        for w in widths:
            base = rnd.choice([2, 3, 3, 4])
            for xx in range(x0 + 1, x0 + w):
                for yy in range(y0 + 1, y0 + 16):
                    s.px(xx % 64, yy, SAND[base])
                s.px(xx % 64, y0 + 1, SAND[min(base + 1, 5)]); s.px(xx % 64, y0 + 15, SAND[base - 1])
            for yy in range(y0 + 1, y0 + 16):
                s.px((x0 + 1) % 64, yy, SAND[min(base + 1, 5)]); s.px((x0 + w - 1) % 64, yy, SAND[base - 1])
            for _ in range(rnd.randint(2, 4)):  # آثار إزميل
                cx, cy = x0 + rnd.randint(3, w - 4), y0 + rnd.randint(3, 12)
                s.px(cx % 64, cy, SAND[base - 1]); s.px((cx + 1) % 64, cy + 1, SAND[min(base + 1, 5)])
            x0 += w
    s.noise(0, 0, 63, 63, SAND[1], density=0.03, seed=seed, only=SAND[3])
    s.noise(0, 0, 63, 63, SAND[5], density=0.015, seed=seed + 3, only=SAND[4])
    if glyphs:
        G = [
            ["...#...", "..###..", "...#...", ".#####.", "...#...", "..#.#..", ".#...#.", "#.....#"],
            [".###...", "#...#..", "#...#..", ".###...", "..#....", "#####..", "..#....", "..#...."],
            ["..##...", ".#..#..", "#.##.#.", "#....#.", ".####..", "...#...", "..#.#..", ".#...#."],
            ["#######", "#.....#", "#..#..#", "#.###.#", "#..#..#", "#.....#", "#######", "......."],
            ["...##..", "..#..#.", ".#..#..", "#..#...", "#.#....", "##.....", "#......", "......."],
            [".##.##.", "#..#..#", "#.....#", ".#...#.", "..#.#..", "...#...", ".......", "......."],
        ]
        for col in range(2):
            gx = 8 + col * 32
            # إطار العمود المحفور
            for yy in range(1, 63):
                s.px(gx - 3, yy, SAND[1]); s.px(gx + 10, yy, SAND[1]); s.px(gx - 2, yy, SAND[4]) 
            for row in range(3):
                g = G[rnd.randrange(len(G))]
                gy = 4 + row * 20
                for yy, line in enumerate(g):
                    for xx, ch in enumerate(line):
                        if ch == "#":
                            s.px(gx + xx, gy + yy, SAND[1])
                            if yy + 1 < 8 and g[yy + 1][xx] != "#":
                                s.px(gx + xx, gy + yy + 1, SAND[5])
    return s

def rock(seed):
    """صخر المغارة 64×64: أوجه مكسورة (فورونوي متكرر) يضيء كل وجه حسب ميله نحو الضوء."""
    rnd = random.Random(seed)
    R = ["#110d1c", "#1e1829", "#2d2438", "#3e3244", "#55444c", "#6e5850"]
    pts = [(rnd.uniform(0, 64), rnd.uniform(0, 64), rnd.choice([1, 2, 2, 3, 3, 4])) for _ in range(22)]
    s = Sprite(64, 64)
    owner = {}
    for y in range(64):
        for x in range(64):
            best, second, bi = 1e9, 1e9, 0
            for i, (px_, py_, _) in enumerate(pts):
                dx = min(abs(x - px_), 64 - abs(x - px_)); dy = min(abs(y - py_), 64 - abs(y - py_))
                d = dx * dx + dy * dy
                if d < best: second, best, bi = best, d, i
                elif d < second: second = d
            owner[(x, y)] = bi
            shade = pts[bi][2]
            edge = (second ** 0.5 - best ** 0.5) < 1.2
            s.px(x, y, R[0] if edge else R[shade])
    for y in range(64):  # حافة مضيئة أعلى كل وجه، وظل أسفله
        for x in range(64):
            if owner[(x, y)] != owner[(x, (y - 1) % 64)] and s.get(x, y) and s.get(x, y)[:3] != (17, 13, 28):
                s.px(x, y, R[min(5, pts[owner[(x, y)]][2] + 1)])
    return s

out = []
for name, sp in (("floor_a", flagstones(3)), ("floor_b", flagstones(11)), ("wall_bricks", bricks(5)),
                 ("wall_glyphs", bricks(7, glyphs=True)), ("rock", rock(9))):
    sp.save_png(f"{OUT}/{name}.png"); out.append(name)

def plate():
    """بلاطة الضغط 45×45 (1.4 م): برونز محفور بقرص الشمس وأجنحة، تتميّز عن الأرضية فوراً."""
    B = ["#2a160c", "#5a3214", "#8a5a1c", "#c88a2c", "#ecc05a", "#fff0b0"]
    s = Sprite(45, 45)
    s.rect(0, 0, 44, 44, B[0]); s.rect(1, 1, 43, 43, B[2])
    s.line(1, 1, 43, 1, B[4]); s.line(1, 1, 1, 43, B[3]); s.line(1, 43, 43, 43, B[1]); s.line(43, 1, 43, 43, B[1])
    s.rect(4, 4, 40, 40, B[1], fill=False); s.rect(5, 5, 39, 39, B[3], fill=False)
    s.circle(22, 20, 8, B[0], fill=True); s.circle(22, 20, 7, B[3], fill=True); s.circle(21, 19, 5, B[4], fill=True); s.circle(20, 18, 2, B[5], fill=True)
    for side in (-1, 1):  # جناحان
        for k in range(5):
            x0 = 22 + side * (10 + k * 3)
            s.line(x0, 18 + k, x0 + side * 2, 18 + k, B[0]); s.line(x0, 19 + k, x0 + side * 2, 19 + k, B[4])
    s.line(15, 32, 29, 32, B[0]); s.line(15, 33, 29, 33, B[4])  # خط القاعدة
    s.noise(2, 2, 42, 42, B[1], density=0.04, seed=4, only=B[2])
    return s
plate().save_png(f"{OUT}/plate.png")
# معاينة: كل نسيج مكرّر 2×2 ومكبّر ×3
tiles = [Image.open(f"{OUT}/{n}.png") for n in out]
pv = Image.new("RGBA", (len(tiles) * 136, 128), (0, 0, 0, 255))
for i, t in enumerate(tiles):
    for a in range(2):
        for b in range(2):
            pv.paste(t, (i * 136 + a * 64, b * 64))
pv.resize((pv.width * 3, pv.height * 3), Image.NEAREST).save("preview.png")
print("ok")
