# طقم واجهة «الليل والذهب» — كل بكسل مرسوم هنا. المقياس: 1 بكسل = 1 وحدة في شاشة 640×360.
import sys, os
sys.path.insert(0, "/home/user/genius000-king/.claude/skills/pixel-art-studio/scripts")
from pixelstudio import Sprite
from PIL import Image

OUT = "/home/user/genius000-king/game/assets/ui"
os.makedirs(OUT, exist_ok=True)

INK = "#0b0a1e"
NIGHT = ["#141228", "#1e1a3a", "#2a2550"]
STONE = ["#2b2433", "#463b44", "#62554f", "#857258", "#a89070"]
GOLD = ["#4a2a10", "#8a5a1c", "#c88a2c", "#ecc05a", "#fff0b0"]
FIRE = "#ff8a30"
CREAM = "#f2e6c8"
FILL = (20, 18, 40, 236)

sheets = []

def done(s, name):
    s.save_png(f"{OUT}/{name}.png")
    sheets.append((name, s))

# ---------- 1) إطار الحوار (9-slice: هوامش 12) ----------
def frame9(w=48, h=48, fill=FILL):
    s = Sprite(w, h)
    s.rect(0, 0, w - 1, h - 1, INK)
    s.rect(1, 1, w - 2, h - 2, STONE[2])
    # حافة حجرية مشطوفة: الضوء من أعلى اليسار
    s.line(1, 1, w - 2, 1, STONE[4]); s.line(1, 1, 1, h - 2, STONE[3])
    s.line(1, h - 2, w - 2, h - 2, STONE[0]); s.line(w - 2, 1, w - 2, h - 2, STONE[1])
    s.rect(2, 2, w - 3, 2, STONE[3]); s.rect(2, h - 3, w - 3, h - 3, STONE[1])
    # نقش صغير متكرر كل 4 بكسل على الحافة العليا والسفلى (يتكرر عند التمديد)
    for x in range(4, w - 4, 4):
        s.px(x, 2, STONE[1]); s.px(x, h - 3, STONE[0])
    for y in range(4, h - 4, 4):
        s.px(2, y, STONE[1]); s.px(w - 3, y, STONE[0])
    # خيط ذهبي داخلي
    s.rect(4, 4, w - 5, h - 5, GOLD[2], fill=False)
    s.line(4, 4, w - 5, 4, GOLD[3]); s.line(4, 4, 4, h - 5, GOLD[3])
    s.rect(3, 3, w - 4, h - 4, INK, fill=False)
    s.rect(5, 5, w - 6, h - 6, INK, fill=False)
    s.rect(6, 6, w - 7, h - 7, fill)
    # زخارف الزوايا: معيّن ذهبي فيه جوهرة نار
    for cx, cy in ((4, 4), (w - 5, 4), (4, h - 5), (w - 5, h - 5)):
        s.polygon([(cx, cy - 4), (cx + 4, cy), (cx, cy + 4), (cx - 4, cy)], INK)
        s.polygon([(cx, cy - 3), (cx + 3, cy), (cx, cy + 3), (cx - 3, cy)], GOLD[2])
        s.px(cx, cy - 2, GOLD[4]); s.px(cx - 1, cy - 1, GOLD[3]); s.px(cx - 2, cy, GOLD[3])
        s.px(cx + 1, cy + 1, GOLD[1]); s.px(cx + 2, cy, GOLD[1]); s.px(cx, cy + 2, GOLD[0])
        s.px(cx, cy, FIRE)
    return s
done(frame9(), "frame_dialog")

# ---------- 2) لافتة الاسم (9-slice: هوامش 6) ----------
s = Sprite(24, 16)
s.rect(0, 1, 23, 14, INK); s.rect(1, 0, 22, 15, INK)
s.rect(1, 1, 22, 14, GOLD[2])
s.line(2, 1, 21, 1, GOLD[4]); s.line(1, 2, 1, 13, GOLD[3]); s.line(2, 2, 21, 2, GOLD[3])
s.line(2, 14, 21, 14, GOLD[0]); s.line(22, 2, 22, 13, GOLD[1]); s.line(2, 13, 21, 13, GOLD[1])
s.rect(4, 4, 19, 11, "#3a1e0c"); s.rect(4, 4, 19, 4, "#22100a")
for y in (4, 11): s.px(3, y, GOLD[1]); s.px(20, y, GOLD[1])
done(s, "frame_name")

# ---------- 3) إطار الصورة الشخصية 64×64 بنافذة 56×56 ----------
N = 64
s = Sprite(N, N)
s.rect(0, 0, N - 1, N - 1, INK)
s.rect(1, 1, N - 2, N - 2, GOLD[2])
s.line(1, 1, N - 2, 1, GOLD[4]); s.line(1, 1, 1, N - 2, GOLD[3])
s.line(1, N - 2, N - 2, N - 2, GOLD[0]); s.line(N - 2, 1, N - 2, N - 2, GOLD[0])
s.line(2, 2, N - 3, 2, GOLD[3]); s.line(2, N - 3, N - 3, N - 3, GOLD[1]); s.line(N - 3, 2, N - 3, N - 3, GOLD[1])
s.rect(3, 3, N - 4, N - 4, INK, fill=False)
s.rect(4, 4, N - 5, N - 5, None)
for cx, cy in ((2, 2), (N - 3, 2), (2, N - 3), (N - 3, N - 3)):
    s.circle(cx, cy, 2, INK, fill=True); s.circle(cx, cy, 1, GOLD[3], fill=True); s.px(cx, cy, FIRE)
done(s, "frame_portrait")

# ---------- 4) زر دائري 34×34 (عادي + مضغوط) ----------
def round_btn(pressed=False):
    s = Sprite(34, 34)
    c = 16
    s.circle(c, c + 1, 16, INK, fill=True)
    s.circle(c, c, 16, INK, fill=True)
    s.circle(c, c, 15, GOLD[1], fill=True)
    s.circle(c - 1, c - 1, 14, GOLD[3] if not pressed else GOLD[2], fill=True, only=GOLD[1])
    s.circle(c, c, 13, GOLD[2], fill=True)
    s.circle(c, c, 12, INK, fill=True)
    base = (STONE[1], STONE[2], STONE[3]) if not pressed else (STONE[0], STONE[1], STONE[2])
    s.circle(c, c, 11, (*_rgb(base[0]), 225), fill=True)
    s.circle(c - 1, c - 1 if not pressed else c + 1, 9, (*_rgb(base[1]), 225), fill=True, only="opaque")
    if not pressed:
        s.circle(c - 3, c - 3, 5, (*_rgb(base[2]), 225), fill=True, only=(*_rgb(base[1]), 225))
    return s
def _rgb(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
done(round_btn(), "btn_round")
done(round_btn(True), "btn_round_pressed")

# ---------- 5) أيقونات 16×16 (ذهب فاتح بحد داكن) ----------
def icon(draw):
    s = Sprite(16, 16)
    draw(s)
    s.outline(INK, where="outside")
    return s
def hand(s):   # يد مفتوحة = «فعل»
    for x, top in ((4, 4), (6, 2), (8, 2), (10, 3)):
        s.rect(x, top, x + 1, 9, CREAM)
    s.rect(4, 8, 11, 13, CREAM); s.rect(12, 7, 13, 9, CREAM); s.px(12, 10, CREAM)
    s.rect(5, 14, 10, 14, CREAM)
    for x in (5, 7, 9): s.line(x + 1, 5, x + 1, 8, GOLD[2])
    s.line(5, 13, 10, 13, GOLD[2])
def swap(s):   # سهمان متعاكسان = «بدّل»
    s.rect(3, 4, 10, 5, CREAM); s.polygon([(10, 1), (14, 4), (10, 8)], CREAM); s.px(13, 4, CREAM)
    s.rect(5, 10, 12, 11, GOLD[3]); s.polygon([(5, 7), (1, 10), (5, 14)], GOLD[3]); s.px(2, 11, GOLD[3])
def run(s):    # شيفرون مزدوج + خطوط سرعة = «جري»
    for ox in (5, 10):
        s.polygon([(ox - 3, 2), (ox, 2), (ox + 4, 7), (ox + 4, 8), (ox, 13), (ox - 3, 13), (ox + 1, 8), (ox + 1, 7)], CREAM if ox == 10 else GOLD[3])
    s.line(0, 7, 1, 7, GOLD[2])
def call(s):   # رأس وجسد صغير وسهم نحوه = «تعال»
    s.circle(11, 4, 2, CREAM, fill=True); s.rect(9, 7, 13, 13, CREAM); s.rect(10, 14, 12, 14, CREAM)
    s.rect(1, 8, 5, 9, GOLD[3]); s.polygon([(5, 5), (8, 8), (8, 9), (5, 12)], GOLD[3])
def torch(s):  # مشعل
    s.rect(7, 8, 8, 14, STONE[3]); s.line(7, 8, 7, 14, STONE[4])
    s.polygon([(5, 6), (10, 6), (9, 8), (6, 8)], GOLD[2])
    s.polygon([(7, 0), (10, 3), (10, 5), (5, 5), (5, 3)], FIRE); s.rect(7, 2, 8, 4, GOLD[4])
for n, f in (("hand", hand), ("swap", swap), ("run", run), ("call", call), ("torch", torch)):
    done(icon(f), "icon_" + n)

# ---------- 6) عصا التحكم: قاعدة 64 ومقبض 26 ----------
s = Sprite(64, 64)
s.circle(32, 32, 30, (11, 10, 30, 150), fill=True)
s.circle(32, 32, 30, INK); s.circle(32, 32, 29, (168, 144, 112, 200)); s.circle(32, 32, 28, (70, 59, 68, 200))
for (x, y) in ((32, 6), (32, 58), (6, 32), (58, 32)):
    s.polygon([(x, y - 2), (x + 2, y), (x, y + 2), (x - 2, y)], GOLD[3]); s.px(x, y, FIRE)
s.circle(32, 32, 12, (30, 26, 58, 120), fill=True)
done(s, "stick_base")
s = Sprite(26, 26)
s.circle(13, 13, 12, INK, fill=True); s.circle(13, 13, 11, GOLD[1], fill=True)
s.circle(12, 12, 9, GOLD[2], fill=True, only="opaque"); s.circle(10, 10, 5, GOLD[3], fill=True, only="opaque")
s.rect(8, 7, 9, 8, GOLD[4])
done(s, "stick_knob")

# ---------- 7) مؤشر القائمة: عين حورس 21×14 (مرسومة بكسل بكسل) ----------
EYE = [
    "...gggggggggggggg....",
    "..gGGGGGGGGGGGGGGg...",
    "......ggggggg........",
    "....ggwwwwwwwgg......",
    "..ggwwwwkkkwwwwgg....",
    ".gwwwwwkkkkkwwwwwgggg",
    "..ggwwwwkkkwwwwgg....",
    "....ggwwwwwwwgg......",
    "......gg.gggg........",
    ".......g..g..g.......",
    ".......g...g..g......",
    "......gg....gg.g.....",
    ".....gg.......ggg....",
    "....................."]
s = Sprite(21, 14)
cm = {"g": GOLD[2], "G": GOLD[3], "w": CREAM, "k": INK}
for y, row in enumerate(EYE):
    for x, ch in enumerate(row):
        if ch in cm: s.px(x, y, cm[ch])
s.px(9, 4, GOLD[4])
s.outline(INK, where="outside")
done(s, "cursor_eye")

# ---------- 8) خرطوشة القائمة (9-slice أفقي: هوامش 10×10) ----------
def cartouche(lit):
    s = Sprite(40, 24)
    g = GOLD if lit else STONE
    s.ellipse(0, 0, 19, 23, INK); s.ellipse(20, 0, 39, 23, INK); s.rect(10, 0, 29, 23, INK)
    s.ellipse(1, 1, 18, 22, g[2]); s.ellipse(21, 1, 38, 22, g[2]); s.rect(10, 1, 29, 22, g[2])
    s.line(8, 1, 31, 1, g[4]); s.line(8, 22, 31, 22, g[0])
    s.ellipse(3, 3, 16, 20, INK); s.ellipse(23, 3, 36, 20, INK); s.rect(10, 3, 29, 20, INK)
    inner = (58, 30, 12, 240) if lit else (20, 18, 40, 220)
    s.ellipse(4, 4, 15, 19, inner); s.ellipse(24, 4, 35, 19, inner); s.rect(10, 4, 29, 19, inner)
    s.rect(38, 9, 39, 14, g[2]); s.rect(37, 8, 37, 15, INK)  # عقدة الخرطوشة
    return s
done(cartouche(True), "cartouche_on")
done(cartouche(False), "cartouche_off")

# ---------- 9) مؤشر «تابع» 7×5 ----------
s = Sprite(9, 6)
s.polygon([(0, 0), (8, 0), (4, 4)], INK); s.polygon([(1, 0), (7, 0), (4, 3)], GOLD[3]); s.line(2, 0, 6, 0, GOLD[4])
done(s, "next_arrow")

# ---------- لوحة معاينة ----------
pad, sc = 6, 6
W = sum(sp.w for _, sp in sheets) + pad * (len(sheets) + 1)
H = max(sp.h for _, sp in sheets) + pad * 2
board = Image.new("RGBA", (W, H), (40, 34, 52, 255))
x = pad
for n, sp in sheets:
    im = Image.open(f"{OUT}/{n}.png")
    board.alpha_composite(im, (x, pad)); x += sp.w + pad
board = board.resize((W * sc // 2, H * sc // 2), Image.NEAREST)
board.save("preview.png")
print("ok", len(sheets), board.size)
