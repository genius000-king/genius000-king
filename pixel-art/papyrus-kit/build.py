# طقم «بردي وسخام ومغرة»: كل شيء فيه اهتزاز يد مقصود. لا ذهب لامع ولا دوائر مثالية.
import sys, os, random, math
sys.path.insert(0, "/home/user/genius000-king/.claude/skills/pixel-art-studio/scripts")
from pixelstudio import Sprite
from PIL import Image, ImageOps, ImageFilter, ImageEnhance

OUT = "/home/user/genius000-king/game/assets/ui2"; os.makedirs(OUT, exist_ok=True)
PAP = ["#4a3520", "#7a5c36", "#a8865a", "#c9a978", "#dcc394", "#ead6ac"]
INK = "#1d1512"; INK2 = "#3b2c22"
OCH = ["#4e160e", "#7e2414", "#a83a22", "#cc5a36", "#e07c52"]
CHALK = (226, 216, 196)
made = []

def done(s, n):
    s.save_png(f"{OUT}/{n}.png"); made.append(n)

def torn_rect(s, x0, y0, x1, y1, rnd, fill, edge, depth=2):
    """مستطيل بحواف ممزقة: كل عمود/صف يبدأ بعمق عشوائي صغير."""
    for x in range(x0, x1 + 1):
        t = rnd.randint(0, depth); b = rnd.randint(0, depth)
        for y in range(y0 + t, y1 - b + 1):
            s.px(x, y, fill)
        s.px(x, y0 + t, edge); s.px(x, y1 - b, edge)
    for y in range(y0, y1 + 1):
        l = rnd.randint(0, depth); r = rnd.randint(0, depth)
        for x in range(x0, x0 + l): s.px(x, y, None)
        for x in range(x1 - r + 1, x1 + 1): s.px(x, y, None)
        if s.get(x0 + l, y): s.px(x0 + l, y, edge)
        if s.get(x1 - r, y): s.px(x1 - r, y, edge)

def fibers(s, x0, y0, x1, y1, rnd, dens=0.5):
    """ألياف البردي: شرائط أفقية طويلة متقطعة + عمودية خفيفة (البردي طبقتان متعامدتان)."""
    for y in range(y0, y1 + 1, 2):
        if rnd.random() < dens:
            x = rnd.randint(x0, x1); L = rnd.randint(6, 22)
            s.line(x, y, min(x1, x + L), y, PAP[3], only=PAP[4])
    for x in range(x0, x1 + 1, 5):
        if rnd.random() < 0.35:
            y = rnd.randint(y0, y1); L = rnd.randint(3, 8)
            s.line(x, y, x, min(y1, y + L), PAP[5], only=PAP[4])
    s.noise(x0, y0, x1, y1, PAP[2], density=0.03, seed=rnd.randint(0, 999), only=PAP[4])

# 1) شريط البردي للحوار: 96×48، هوامش 16 (الوسط يتكرر)
rnd = random.Random(2)
s = Sprite(96, 48)
torn_rect(s, 0, 0, 95, 47, rnd, PAP[4], PAP[1], depth=3)
fibers(s, 3, 3, 92, 44, rnd)
for (x0, y0) in ((0, 0), (80, 0), (0, 34), (80, 34)):  # بقع رطوبة داكنة عند الأطراف
    s.noise(x0, y0, x0 + 15, y0 + 13, PAP[2], density=0.18, seed=x0 + y0, only=PAP[4])
    s.noise(x0, y0, x0 + 15, y0 + 13, PAP[1], density=0.06, seed=x0 + y0 + 5, only=PAP[2])
done(s, "papyrus")

# 2) قصاصة صغيرة (للأسماء والتلميحات): 32×20 هوامش 8
rnd = random.Random(7)
s = Sprite(32, 20)
torn_rect(s, 0, 0, 31, 19, rnd, PAP[4], PAP[1], depth=2)
fibers(s, 2, 2, 29, 17, rnd, 0.4)
done(s, "scrap")

# 3) فقاعة حبر (كلام عابر): 30×22 هوامش 9، إطار حبر يرتجف سُمكه
rnd = random.Random(4)
s = Sprite(30, 22)
s.ellipse(0, 0, 29, 21, INK)
s.ellipse(2, 2, 27, 19, PAP[5])
s.ellipse(1, 3, 28, 18, PAP[5])
s.ellipse(3, 1, 26, 20, PAP[5])
for _ in range(10):  # ارتجاف سُمك الخط
    x, y = rnd.randint(4, 25), rnd.choice([1, 20])
    s.px(x, y, INK)
done(s, "bubble")
s = Sprite(9, 7)  # ذيل الفقاعة
s.polygon([(0, 0), (8, 0), (2, 6)], INK); s.polygon([(2, 0), (6, 0), (3, 3)], PAP[5])
done(s, "bubble_tail")

# 4) بصمة يد بالمغرة (زر الفعل): 40×46 — مرشوشة الحواف كبصمات الكهوف
def hand(pressed=False):
    rnd = random.Random(11)
    s = Sprite(40, 46)
    C = OCH[1] if pressed else OCH[2]
    D = OCH[0] if pressed else OCH[1]
    # هالة رذاذ خفيف
    for _ in range(260):
        a = rnd.uniform(0, 6.283); r = rnd.uniform(15, 21)
        x, y = int(20 + math.cos(a) * r * 0.9), int(24 + math.sin(a) * r)
        if 0 <= x < 40 and 0 <= y < 46: s.px(x, y, (*Image.new("RGB", (1, 1), C).getpixel((0, 0)), 70))
    s.ellipse(9, 20, 30, 41, C)  # الكف
    fingers = [(10, 9, 13, 24), (15, 4, 18, 22), (20, 3, 23, 22), (25, 6, 28, 23)]
    for (a, b, c, d) in fingers:
        s.rect(a, b + 2, c, d, C); s.ellipse(a, b, c, b + 4, C)
    s.polygon([(28, 26), (35, 19), (37, 21), (31, 31)], C)  # الإبهام
    # ملمس المغرة: بقع أفتح وأغمق
    s.noise(8, 2, 38, 42, D, density=0.18, seed=3, only=C)
    s.noise(8, 2, 38, 42, OCH[3], density=0.10, seed=5, only=C)
    # حواف متآكلة
    for _ in range(60):
        x, y = rnd.randint(8, 38), rnd.randint(2, 42)
        if s.get(x, y) and (not s.get(x + 1, y) or not s.get(x, y + 1) or not s.get(x - 1, y)):
            s.px(x, y, None)
    return s
done(hand(), "hand")
done(hand(True), "hand_pressed")

# 5) دائرة طباشير (العصا): 60×60 مرسومة بيد: سُمك متغير وفجوات وبداية/نهاية متداخلة
rnd = random.Random(9)
s = Sprite(60, 60)
for i in range(420):
    a = i / 420 * 6.283 * 1.06 - 0.2
    r = 26 + 1.4 * math.sin(a * 3 + 1) + rnd.uniform(-0.6, 0.6)
    x, y = 30 + math.cos(a) * r, 30 + math.sin(a) * r
    if rnd.random() < 0.9:
        s.px(int(x), int(y), (*CHALK, rnd.choice([150, 190, 230])))
    if rnd.random() < 0.45:
        s.px(int(x) + 1, int(y), (*CHALK, 120))
done(s, "chalk_ring")
s = Sprite(22, 22)  # المقبض: لطخة طباشير
for _ in range(500):
    a = rnd.uniform(0, 6.283); r = abs(rnd.gauss(0, 5.2))
    x, y = int(11 + math.cos(a) * r), int(11 + math.sin(a) * r)
    if 0 <= x < 22 and 0 <= y < 22 and r < 9.5:
        s.px(x, y, (*CHALK, 235 if r < 6 else 140))
done(s, "chalk_knob")

# 6) صور الأخوين بالحبر على قصاصة بردي (40×44): من الصور المرجعية → حبر مُبسّط بثلاث درجات
def ink_portrait(src, seed):
    """طباعة «سخام على بردي»: نقصّ الوجه، نمدّ التباين، ونحوّل لأربع درجات حبر/بردي."""
    im = Image.open(src).convert("L")
    w, h = im.size
    im = im.crop((int(w * 0.16), int(h * 0.06), int(w * 0.84), int(h * 0.74))).resize((34, 34), Image.LANCZOS)
    im = ImageOps.autocontrast(im, cutoff=4)
    rnd = random.Random(seed)
    s = Sprite(40, 44)
    torn_rect(s, 0, 0, 39, 43, rnd, PAP[4], PAP[1], depth=2)
    fibers(s, 2, 2, 37, 41, rnd, 0.35)
    for y in range(34):
        for x in range(34):
            v = im.getpixel((x, y))
            px_, py_ = x + 3, y + 4
            if v < 55: s.px(px_, py_, INK)
            elif v < 105: s.px(px_, py_, INK2)
            elif v < 150: s.px(px_, py_, PAP[1])
            elif v < 200: s.px(px_, py_, PAP[3])
    return s
done(ink_portrait("/home/user/genius000-king/game/assets/portrait_ghanim.png", 1), "face_ghanim")
done(ink_portrait("/home/user/genius000-king/game/assets/portrait_sakhr.png", 2), "face_sakhr")

# 7) ضربة فرشاة بالمغرة تحت الخيار المختار في القائمة: 80×8
rnd = random.Random(5)
s = Sprite(80, 8)
for x in range(80):
    w = 2 + (1 if 6 < x < 74 else 0) + rnd.choice([0, 0, 1])
    y0 = 3 + int(1.2 * math.sin(x / 9))
    for y in range(y0, min(8, y0 + w)):
        if rnd.random() < 0.93: s.px(x, y, OCH[2] if rnd.random() < 0.8 else OCH[1])
done(s, "brush")

# 8) عنخ صغير بالمغرة (مؤشر القائمة) 9×13
s = Sprite(9, 13)
s.ellipse(2, 0, 6, 5, OCH[2]); s.ellipse(3, 1, 5, 4, None)
s.rect(0, 6, 8, 7, OCH[2]); s.rect(3, 6, 5, 12, OCH[2]); s.px(4, 12, OCH[1]); s.px(0, 7, OCH[1])
done(s, "ankh")

# معاينة على خلفية مغارة داكنة
tiles = [Image.open(f"{OUT}/{n}.png") for n in made]
W = sum(t.width for t in tiles) + 6 * (len(tiles) + 1); H = max(t.height for t in tiles) + 12
pv = Image.new("RGBA", (W, H), (30, 22, 30, 255)); x = 6
for t in tiles: pv.alpha_composite(t, (x, 6)); x += t.width + 6
pv = pv.resize((W * 3, H * 3), Image.NEAREST)
half = pv.width // 2
o = Image.new("RGBA", (half + 20, pv.height * 2), (30, 22, 30, 255))
o.paste(pv.crop((0, 0, half, pv.height)), (0, 0)); o.paste(pv.crop((half, 0, pv.width, pv.height)), (0, pv.height))
o.save("preview.png"); print("ok", made)
