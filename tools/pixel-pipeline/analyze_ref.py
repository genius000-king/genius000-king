"""يقرأ صورة الدوران (أمام | خلف على خلفية بيضاء) ويستخرج منها مقاييس الجسم شريحة شريحة،
ويجهّز الصورة نفسها كنسيج (texture) يُلفّ على المجسم.

  python3 analyze_ref.py turnaround.png out_prefix --height 1.8 [--robe]

يخرج: out_prefix.json (المقاييس بالمتر) و out_prefix.png (النسيج: الخلفية البيضاء مُعبّأة بلون الحواف
كي لا تظهر حواف بيضاء على المجسم).
"""
import json
import sys

import numpy as np
from PIL import Image

src, out = sys.argv[1], sys.argv[2]
H = float(sys.argv[sys.argv.index("--height") + 1]) if "--height" in sys.argv else 1.8
ROBE = "--robe" in sys.argv

im = Image.open(src).convert("RGB")
a = np.asarray(im).astype(int)
mask = (a.min(2) < 235) | ((a.max(2) - a.min(2)) > 18)
W, Hh = im.size
half = W // 2


def segs(row, x0):
    xs = np.where(row)[0]
    out_, s = [], None
    for i in range(len(xs)):
        if s is None:
            s = xs[i]
        if i == len(xs) - 1 or xs[i + 1] != xs[i] + 1:
            if xs[i] - s > 2:
                out_.append((int(s + x0), int(xs[i] + x0)))
            s = None
    return out_


def view(x0, x1):
    m = mask[:, x0:x1]
    ys, xs = np.where(m)
    top, bot = int(ys.min()), int(ys.max())
    return m, top, bot


mf, top, bot = view(0, half)
mb, topb, botb = view(half, W)
px = bot - top
s = H / px  # متر لكل بكسل


def z_of(y):
    return (bot - y) * s


def rows(m, x0):
    return {y: segs(m[y], x0) for y in range(top, bot + 1)}


R = rows(mf, 0)
# محور التناظر: منتصف الصدر عند 75% من الطول
y75 = int(top + 0.25 * px)
c = R[y75][0]
xc = (c[0] + c[1]) / 2.0
c_b = segs(mb[int(topb + 0.25 * (botb - topb))], half)[0]
xcb = (c_b[0] + c_b[1]) / 2.0


def center_seg(sg):
    for a_, b_ in sg:
        if a_ <= xc <= b_:
            return (a_, b_)
    return None


# الإبط: أول صف (من الأعلى) ينفصل فيه الجذع عن الذراعين
armpit = next(y for y in range(y75, bot) if len(R[y]) >= 3)
# العجان (للبنطلون): أول صف تحت الإبط يصير فيه المركز فارغاً بين ساقين
crotch = next((y for y in range(armpit + 20, bot) if center_seg(R[y]) is None and len(R[y]) >= 2), None)
# الحاشية (للثوب): آخر صف للقطعة الوسطى العريضة
neck_y = min(range(top + int(0.08 * px), top + int(0.2 * px)), key=lambda y: (R[y][0][1] - R[y][0][0]) if R[y] else 9999)

# ---- الجذع (رأس + رقبة + صدر + حوض/ثوب) ----
shoulder_y = int(top + 0.2 * px)
torso = []
pit_seg = center_seg(R[armpit + 2])
pit_half = (pit_seg[1] - pit_seg[0]) / 2.0
end_y = crotch if crotch else bot
if ROBE:
    # الثوب ينتهي حيث يظهر الساقان منفصلين قرب الأسفل
    end_y = next(y for y in range(armpit + 40, bot) if center_seg(R[y]) is None or len(R[y]) >= 2 and all(b_ - a_ < 0.2 * px for a_, b_ in R[y]))
for y in range(top, end_y + 1, 2):
    sg = center_seg(R[y]) or (R[y][0] if R[y] else None)
    if sg is None:
        continue
    l, r = sg
    if shoulder_y < y < armpit:  # بين الكتف والإبط: الذراع ملتصقة، نأخذ عرض الجذع فقط
        hw = pit_half * (1.0 + 0.12 * (armpit - y) / max(1, armpit - shoulder_y))
        l, r = xc - hw, xc + hw
    torso.append([z_of(y), (l - xc) * s, (r - xc) * s])

# ---- الساقان ----
legs = {"R": [], "L": []}
leg_top = crotch if crotch else end_y
for y in range(leg_top, bot + 1, 2):
    sg = [g for g in R[y] if (g[1] - g[0]) < 0.25 * px]
    sg = [g for g in sg if abs((g[0] + g[1]) / 2 - xc) < 0.22 * px]
    for g in sg:
        side = "R" if (g[0] + g[1]) / 2 > xc else "L"  # يمين الصورة = +X
        legs[side].append([z_of(y), (g[0] - xc) * s, (g[1] - xc) * s])

# ---- الذراعان: خط مركزي من الصفوف المنفصلة، ثم يُمد للكتف ----
arms = {}
for side, sgn in (("R", 1), ("L", -1)):
    pts = []
    for y in range(armpit, bot):
        cand = [g for g in R[y] if ((g[0] + g[1]) / 2 - xc) * sgn > pit_half * 0.9]
        if not cand:
            if pts and y - pts[-1][0] > 6:
                break
            continue
        g = max(cand, key=lambda g: abs((g[0] + g[1]) / 2 - xc))
        pts.append((y, (g[0] + g[1]) / 2.0, (g[1] - g[0]) / 2.0))
    ys_ = np.array([p[0] for p in pts], float)
    xs_ = np.array([p[1] for p in pts], float)
    k, b0 = np.polyfit(ys_[: max(4, len(ys_) // 2)], xs_[: max(4, len(xs_) // 2)], 1)
    ang = float(np.arctan(abs(k)))  # زاوية الذراع عن العمودي
    sh_y = shoulder_y + 0.02 * px
    sh_x = k * sh_y + b0
    tip_y = pts[-1][0]
    samples = []
    # من الكتف إلى أول صف منفصل: نصف القطر من أول عينة
    r0 = pts[0][2] * np.cos(ang)
    for t in np.linspace(0, 1, 6, endpoint=False):
        y = sh_y + t * (pts[0][0] - sh_y)
        samples.append([(k * y + b0 - xc) * s, z_of(y), r0 * s * (1.05 + 0.1 * (1 - t))])
    for (y, x, hw) in pts[::2]:
        samples.append([(x - xc) * s, z_of(y), hw * np.cos(ang) * s])
    arms[side] = {"angle_deg": float(np.degrees(ang)), "shoulder": [(sh_x - xc) * s, z_of(sh_y)],
                  "tip": [(k * tip_y + b0 - xc) * s, z_of(tip_y)], "samples": samples}

spec = {
    "H": H, "scale": s, "top": top, "bot": bot, "xc": xc, "xcb": xcb, "tex_w": W, "tex_h": Hh,
    "neck_z": z_of(neck_y), "armpit_z": z_of(armpit), "crotch_z": z_of(leg_top),
    "torso": torso, "legs": legs, "arms": arms, "robe": ROBE,
}
json.dump(spec, open(out + ".json", "w"), indent=1)

# ---- النسيج: تعبئة الخلفية بلون الحواف (لا حواف بيضاء) ----
col = a.astype(float)
known = mask.copy()
for _ in range(24):
    acc = np.zeros_like(col)
    cnt = np.zeros(known.shape)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        sk = np.roll(known, (dy, dx), (0, 1))
        acc += np.roll(col, (dy, dx), (0, 1)) * sk[..., None]
        cnt += sk
    grow = (~known) & (cnt > 0)
    col[grow] = acc[grow] / cnt[grow][:, None]
    known |= grow
tex = Image.fromarray(col.clip(0, 255).astype(np.uint8))
tex.save(out + ".png")
print("REF", out, "H", H, "px", px, "armpit z", round(z_of(armpit), 3), "crotch z", round(z_of(leg_top), 3),
      "arm angle", round(arms["R"]["angle_deg"], 1), "torso rows", len(torso), "legs", len(legs["R"]), len(legs["L"]))
