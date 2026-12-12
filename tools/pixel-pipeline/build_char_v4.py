"""الجيل الرابع من الشخصيات: مجسم واحد متصل (لا قطع منفصلة) ينثني عند الكوع والركبة والخصر،
بنِسَب صورة المغارة الأصلية (رأس كبير، جسم ممتلئ)، وعيون واضحة تُقرأ حتى بعد البكسلة.

  blender -b -P build_char_v4.py -- ghanim|sakhr out.glb

الجسم: «هيكل عظمي من نقاط» + Skin modifier = غلاف واحد حول العظام، ثم Subdivision = انحناءات ناعمة.
الألوان: مناطق (جاكيت، قميص، بنطلون، جزمة، جلد، حزام الحقيبة) تُحسب من مكان كل وجه.
الأوزان: كل نقطة تتبع أقرب عظمتين في منطقتها بتدرّج ناعم → ثني بلا تكسّر.
الرأس والشعر والعيون قطع صلبة على عظمة الرأس (الرأس لا ينثني أصلاً).

الإحداثيات: Z لأعلى، الوجه نحو -Y. "R" = جهة +X، بنفس أسماء العظام في char_anims.py.
"""
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index("--") + 1:]
WHO, DST = argv[0], argv[1]
random.seed(7 if WHO == "ghanim" else 11)
bpy.ops.wm.read_factory_settings(use_empty=True)


def hexc(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)) + (1.0,)


parts = []  # (bm, color | fn(center, normal) -> color, bone | fn(co) -> {bone: w}, smooth)

# ------------------------------------------------------------------ المواصفات
if WHO == "ghanim":
    H = 1.8
    J = dict(pelvis=0.9, waist=1.02, chest=1.2, upper=1.32, neck0=1.4, neck1=1.47, head_c=1.6,
             sh=(0.205, 0.0, 1.32), el=(0.265, 0.01, 1.07), wr=(0.29, -0.015, 0.86), tip=(0.3, -0.03, 0.76),
             hip=(0.1, 0.0, 0.82), knee=(0.105, -0.01, 0.47), ankle=(0.105, 0.0, 0.11), toe=(0.105, -0.13, 0.045))
    R = dict(pelvis=(0.17, 0.125), waist=(0.165, 0.118), chest=(0.19, 0.13), upper=(0.185, 0.115),
             neck0=(0.065, 0.065), neck1=(0.058, 0.058), sh=(0.078, 0.078), el=(0.064, 0.064), wr=(0.047, 0.047),
             tip=(0.052, 0.034), hip=(0.098, 0.098), knee=(0.078, 0.078), ankle=(0.07, 0.07), toe=(0.062, 0.047))
    HEAD = (0.165, 0.158, 0.185)
else:
    H = 1.2
    J = dict(pelvis=0.56, waist=0.64, chest=0.74, upper=0.82, neck0=0.87, neck1=0.92, head_c=1.03,
             sh=(0.135, 0.0, 0.82), el=(0.175, 0.01, 0.66), wr=(0.195, -0.015, 0.52), tip=(0.2, -0.025, 0.455),
             hip=(0.065, 0.0, 0.5), knee=(0.068, -0.008, 0.29), ankle=(0.068, 0.0, 0.065), toe=(0.068, -0.085, 0.028))
    R = dict(pelvis=(0.115, 0.09), waist=(0.11, 0.085), chest=(0.12, 0.09), upper=(0.118, 0.08),
             neck0=(0.045, 0.045), neck1=(0.04, 0.04), sh=(0.052, 0.052), el=(0.044, 0.044), wr=(0.034, 0.034),
             tip=(0.037, 0.026), hip=(0.058, 0.058), knee=(0.045, 0.045), ankle=(0.04, 0.04), toe=(0.04, 0.03))
    HEAD = (0.15, 0.142, 0.16)
    # صخر مراهق أصغر من أخيه بقليل (كما في صورة المغارة)، لا طفل صغير: نكبّر الجسم أكثر من الرأس
    KS = 1.25
    for k_, v_ in list(J.items()):
        J[k_] = tuple(c * KS for c in v_) if isinstance(v_, tuple) else v_ * KS
    for k_, v_ in list(R.items()):
        R[k_] = (v_[0] * 1.12, v_[1] * 1.12)
    HEAD = (0.15 * 1.08, 0.142 * 1.08, 0.16 * 1.08)
    H = 1.5

SKIN = hexc("d99f72")
SKIN_D = hexc("b8754e")
SIDES = ((1, "R"), (-1, "L"))


def P(key, sgn=1):
    x, y, z = J[key]
    return Vector((x * sgn, y, z))


# ------------------------------------------------------------------ الجسم المتصل (Skin modifier)
def build_body():
    pts, rad, edges = [], [], []

    def node(p, r):
        pts.append(Vector(p))
        rad.append(r)
        return len(pts) - 1

    pel = node((0, 0, J["pelvis"]), R["pelvis"])
    wai = node((0, 0, J["waist"]), R["waist"])
    che = node((0, 0, J["chest"]), R["chest"])
    upp = node((0, 0, J["upper"]), R["upper"])
    n0 = node((0, 0, J["neck0"]), R["neck0"])
    n1 = node((0, 0, J["neck1"]), R["neck1"])
    edges += [(pel, wai), (wai, che), (che, upp), (upp, n0), (n0, n1)]
    for sgn, _ in SIDES:
        a = node(P("sh", sgn), R["sh"])
        b = node(P("el", sgn), R["el"])
        c = node(P("wr", sgn), R["wr"])
        d = node(P("tip", sgn), R["tip"])
        edges += [(upp, a), (a, b), (b, c), (c, d)]
        h = node(P("hip", sgn), R["hip"])
        k = node(P("knee", sgn), R["knee"])
        an = node(P("ankle", sgn), R["ankle"])
        t = node(P("toe", sgn), R["toe"])
        edges += [(pel, h), (h, k), (k, an), (an, t)]
    me = bpy.data.meshes.new("skel")
    me.from_pydata([tuple(p) for p in pts], edges, [])
    ob = bpy.data.objects.new("skel", me)
    bpy.context.scene.collection.objects.link(ob)
    sk = ob.modifiers.new("Skin", "SKIN")
    sk.branch_smoothing = 0.6
    sk.use_smooth_shade = True
    for i, r in enumerate(rad):
        me.skin_vertices[0].data[i].radius = r
    me.skin_vertices[0].data[pel].use_root = True
    sub = ob.modifiers.new("Sub", "SUBSURF")
    sub.levels = 2
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    bm = bmesh.new()
    bm.from_mesh(ev.to_mesh())
    ev.to_mesh_clear()
    bpy.data.objects.remove(ob)
    return bm


# ------------------------------------------------------------------ أوزان الجسم
def seg_dist(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-9)))
    return (p - (a + ab * t)).length, t


BONES = {}  # name -> (head, tail)


def body_weights(co):
    torso_half = R["upper"][0] + 0.02
    side = "R" if co.x >= 0 else "L"
    sgn = 1 if side == "R" else -1
    shx = J["sh"][0]
    if abs(co.x) > torso_half and co.z > J["hip"][2] - 0.02 and co.z < J["upper"] + 0.1:
        cand = ["chest", "upper_arm." + side, "forearm." + side, "hand." + side]
    elif abs(co.x) > shx * 0.75 and co.z > J["chest"]:
        cand = ["chest", "upper_arm." + side]
    elif co.z < J["pelvis"] - 0.03:
        cand = ["hips", "thigh." + side, "shin." + side, "foot." + side]
    else:
        cand = ["hips", "spine", "chest", "neck", "head"]
    ds = []
    for n in cand:
        a, b = BONES[n]
        d, _ = seg_dist(co, a, b)
        ds.append((d, n))
    ds.sort()
    w = {}
    tot = 0.0
    for d, n in ds[:2]:
        v = 1.0 / (d * d + 0.0004) ** 1.5
        w[n] = v
        tot += v
    w = {k: v / tot for k, v in w.items()}
    # الحوض: أعلى الفخذ يتبع الحوض جزئياً كي لا ينطوي الجلد
    return {k: v for k, v in w.items() if v > 0.02}


# ------------------------------------------------------------------ ألوان الجسم
def ghanim_color(c, n):
    z, ax = c.z, abs(c.x)
    JACKET, JACKET_D, SHIRT = hexc("8c4f2a"), hexc("6b391d"), hexc("ece0c4")
    PANTS, PANTS_D, BOOT, SOLE = hexc("66603f"), hexc("4f4a30"), hexc("74462a"), hexc("3a2416")
    STRAP = hexc("4a2b17")
    is_arm = ax > R["upper"][0] + 0.03 and z > J["hip"][2] - 0.05
    if is_arm:
        if z < J["wr"][2] + 0.005:
            return SKIN
        if z < J["wr"][2] + 0.04:
            return JACKET_D  # كُم الجاكيت
        return JACKET
    if z > J["neck0"] - 0.025:
        return SKIN
    if z < 0.035:
        return SOLE
    if z < J["ankle"][2] + 0.1:
        return BOOT
    if z < J["pelvis"] - 0.04:
        return PANTS if z > J["knee"][2] - 0.02 or c.y > -0.05 else PANTS_D
    # الجاكيت مفتوح من الأمام: يظهر القميص الكريمي على شكل V
    open_w = 0.035 + 0.06 * max(0.0, (z - J["waist"]) / (J["neck0"] - J["waist"]))
    if n.y < -0.2 and ax < open_w:
        return SHIRT
    return JACKET


def sakhr_color(c, n):
    z, ax = c.z, abs(c.x)
    ROBE, ROBE_D = hexc("efe9da"), hexc("cfc6b2")
    SANDAL = hexc("7a4b2b")
    is_arm = ax > R["upper"][0] + 0.025 and z > J["hip"][2] - 0.04
    if is_arm:
        if z < J["wr"][2] + 0.004:
            return SKIN
        if z < J["wr"][2] + 0.03:
            return ROBE_D
        return ROBE
    if z > J["neck0"] - 0.02:
        return SKIN
    if z < 0.03:
        return SANDAL
    if z < J["ankle"][2] + 0.05:
        return SKIN
    return ROBE


# ------------------------------------------------------------------ قطع صلبة
def sphere(c, r, color, bone, seg=12, rings=8, smooth=True):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1.0)
    bmesh.ops.scale(bm, vec=r, verts=bm.verts)
    bmesh.ops.translate(bm, vec=c, verts=bm.verts)
    parts.append((bm, color, bone, smooth))
    return bm


FACE = set()  # قطع الوجه: مادة بلا حدّ أسود (وإلا تصير العيون نظارات)


def box(c, s, color, bone, rx=0.0, ry=0.0, rz=0.0, smooth=False):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=s, verts=bm.verts)
    m = Matrix.Rotation(rz, 4, "Z") @ Matrix.Rotation(ry, 4, "Y") @ Matrix.Rotation(rx, 4, "X")
    bmesh.ops.transform(bm, matrix=Matrix.Translation(c) @ m, verts=bm.verts)
    parts.append((bm, color, bone, smooth))
    return bm


def cone(base, tip, r, color, bone, seg=5):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=0.0, depth=1.0)
    bmesh.ops.translate(bm, vec=(0, 0, 0.5), verts=bm.verts)
    d = Vector(tip) - Vector(base)
    bmesh.ops.scale(bm, vec=(1, 1, d.length), verts=bm.verts)
    rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=Matrix.Translation(Vector(base)) @ rot, verts=bm.verts)
    parts.append((bm, color, bone, False))
    return bm


def torus(c, R_, r, color, bone, scale=(1, 1, 1), rot=(0, 0, 0), major=12, minor=5):
    bm = bmesh.new()
    verts = []
    for i in range(major):
        a = 2 * math.pi * i / major
        ring = []
        for j in range(minor):
            b = 2 * math.pi * j / minor
            p = Vector(((R_ + r * math.cos(b)) * math.cos(a), (R_ + r * math.cos(b)) * math.sin(a), r * math.sin(b)))
            ring.append(bm.verts.new(p))
        verts.append(ring)
    for i in range(major):
        for j in range(minor):
            a, b = verts[i][j], verts[(i + 1) % major][j]
            c2, d = verts[(i + 1) % major][(j + 1) % minor], verts[i][(j + 1) % minor]
            bm.faces.new((a, b, c2, d))
    bmesh.ops.scale(bm, vec=scale, verts=bm.verts)
    m = Matrix.Rotation(rot[2], 4, "Z") @ Matrix.Rotation(rot[1], 4, "Y") @ Matrix.Rotation(rot[0], 4, "X")
    bmesh.ops.transform(bm, matrix=Matrix.Translation(Vector(c)) @ m, verts=bm.verts)
    parts.append((bm, color, bone, True))
    return bm


def head_and_face(hair_fn):
    hc = J["head_c"]
    rx, ry, rz = HEAD
    bm = sphere((0, 0, hc), HEAD, SKIN, "head", seg=16, rings=10)
    for v in bm.verts:  # فك أنحف وخدود: الرأس ليس كرة
        t = max(0.0, min(1.0, (hc - v.co.z) / rz))
        k = 1.0 - 0.28 * t * t
        v.co.x *= k
        v.co.y = v.co.y * (1.0 - 0.12 * t * t) - 0.01 * t
    # الأذنان
    for sgn, _ in SIDES:
        sphere((sgn * rx * 0.98, 0.01, hc - 0.02 * H / 1.8), (0.022 * rx / 0.165, 0.035 * rx / 0.165, 0.045 * rz / 0.185),
               SKIN_D, "head", seg=6, rings=4)
    # العينان: بياض + حدقة داكنة + لمعة، غائرة في الوجه (لا تبرز ككرات). بلا حدّ أسود حولها
    s = rx / 0.165
    ey = hc - 0.004 * s
    for sgn, _ in SIDES:
        ex = sgn * 0.066 * s
        fy = -ry * 0.93
        FACE.add(sphere((ex, fy, ey), (0.031 * s, 0.012, 0.03 * s), hexc("fbf3e4"), "head", seg=8, rings=5))
        FACE.add(sphere((ex - sgn * 0.005 * s, fy - 0.008, ey - 0.003), (0.019 * s, 0.01, 0.025 * s), hexc("24150c"), "head", seg=8, rings=5))
        FACE.add(box((ex + sgn * 0.003 * s, fy - 0.017, ey + 0.009 * s), (0.008 * s, 0.004, 0.008 * s), hexc("ffffff"), "head"))
        tilt = (0.2 if WHO == "ghanim" else -0.1) * sgn
        FACE.add(box((ex, fy + 0.004, ey + 0.045 * s), (0.048 * s, 0.012, 0.011 * s), hexc("3b2414"), "head", ry=tilt))
    # الأنف والفم
    box((0, -ry * 0.97, hc - 0.035 * s), (0.02 * s, 0.02, 0.028 * s), SKIN_D, "head", rx=0.3)
    FACE.add(box((0, -ry * 0.87, hc - 0.083 * s), (0.036 * s, 0.01, 0.008 * s), hexc("8a4434"), "head"))
    hair_fn(hc, rx, ry, rz)


def messy_hair(hc, rx, ry, rz):
    """شعر غانم: خصلات منكوشة مدببة (low-poly بأوجه حادة)، الغرة تنزل على الجبين."""
    HAIR, HAIR_L = hexc("3e2415"), hexc("5a3420")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=1.0)
    bmesh.ops.scale(bm, vec=(rx * 1.1, ry * 1.12, rz * 1.06), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(0, 0.008, hc + 0.012), verts=bm.verts)
    bm.faces.ensure_lookup_table()
    kill = []
    for f in bm.faces:
        c = f.calc_center_median()
        thr = hc + 0.005 - 0.11 * (c.y / ry)
        if c.z < thr:
            kill.append(f)
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    for v in bm.verts:
        d = (v.co - Vector((0, 0, hc))).normalized()
        v.co += d * random.uniform(0.0, 0.022)
    parts.append((bm, HAIR, "head", False))
    # خصلات فوق وعلى الجانبين
    for i in range(14):
        a = random.uniform(0, 2 * math.pi)
        el = random.uniform(0.35, 1.2)
        d = Vector((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el) * 0.9 + 0.15, math.sin(el)))
        base = Vector((0, 0, hc + 0.02)) + Vector((d.x * rx, d.y * ry, d.z * rz)) * 0.92
        tip = base + d.normalized() * random.uniform(0.05, 0.085)
        cone(base, tip, random.uniform(0.035, 0.05), HAIR if i % 3 else HAIR_L, "head")
    # الغرة: خصلات تنزل على الجبين وتميل لجهة
    for k, x in enumerate((-0.095, -0.045, 0.005, 0.055, 0.1)):
        base = Vector((x, -ry * 0.8, hc + rz * 0.68))
        tip = base + Vector((0.03 + 0.01 * k, -0.05, -0.075 - 0.012 * (k % 2)))
        cone(base, tip, 0.04, HAIR if k % 2 else HAIR_L, "head")


def curly_hair(hc, rx, ry, rz):
    """شعر صخر: مجعد كتل دائرية، يغطي الجبين أكثر (طفل)."""
    HAIR, HAIR_L = hexc("2f1c12"), hexc("4a2c1a")
    bm = sphere((0, 0.012, hc + 0.015), (rx * 1.08, ry * 1.1, rz * 1.02), HAIR, "head", seg=12, rings=8, smooth=False)
    kill = [f for f in bm.faces if f.calc_center_median().z < hc - 0.015 - 0.1 * (f.calc_center_median().y / ry)]
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    for i in range(22):
        a = random.uniform(0, 2 * math.pi)
        el = random.uniform(0.05, 1.3)
        d = Vector((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)))
        if d.y < -0.55 and d.z < 0.35:
            continue  # لا كتل على الوجه
        c = Vector((0, 0.01, hc + 0.015)) + Vector((d.x * rx, d.y * ry, d.z * rz)) * 1.02
        r = random.uniform(0.032, 0.046)
        sphere(c, (r, r, r * 0.9), HAIR if i % 3 else HAIR_L, "head", seg=6, rings=4, smooth=False)
    for x in (-0.07, -0.02, 0.035, 0.08):
        sphere((x, -ry * 0.78, hc + rz * 0.62), (0.04, 0.035, 0.034), HAIR, "head", seg=6, rings=4, smooth=False)


# ------------------------------------------------------------------ الإكسسوارات
def ghanim_extras():
    # الياقة: طيتان بنيتان تفتحان على القميص
    for sgn, _ in SIDES:
        box((sgn * 0.065, -0.1, J["neck0"] - 0.035), (0.07, 0.03, 0.1), hexc("7a4222"), "chest", ry=sgn * 0.5, rx=-0.25)
        box((sgn * 0.04, -0.075, J["neck0"] - 0.005), (0.045, 0.02, 0.05), hexc("ece0c4"), "chest", ry=sgn * 0.6)
    # حزام الحقيبة: شريط حقيقي مائل من الكتف الأيمن (-X) إلى الورك الأيسر (+X)، أمام وخلف
    c0 = Vector((0.025, 0, 1.15))
    d = Vector((0.36, 0, -0.44)).normalized()
    nrm = d.cross(Vector((0, 1, 0))).normalized()
    bm = bmesh.new()
    ringv = []
    N = 28
    for i in range(N):
        t = 2 * math.pi * i / N
        rad = d * (0.285 * math.cos(t)) + Vector((0, 0.148 * math.sin(t), 0))
        out_ = rad.normalized()
        p = c0 + rad
        ringv.append([bm.verts.new(p + nrm * sg * 0.02 + out_ * th) for sg, th in ((-1, 0), (1, 0), (1, 0.012), (-1, 0.012))])
    for i in range(N):
        a, b = ringv[i], ringv[(i + 1) % N]
        for k in range(4):
            bm.faces.new((a[k], b[k], b[(k + 1) % 4], a[(k + 1) % 4]))
    parts.append((bm, hexc("4a2b17"), lambda co: {"chest": 1.0} if co.z > 1.12 else {"spine": 1.0}, False))
    # الحقيبة على الورك الأيسر (+X) مع غطاء
    bx, bz = 0.215, J["pelvis"] - 0.02
    box((bx, -0.02, bz), (0.08, 0.17, 0.15), hexc("7d4a28"), "hips")
    box((bx + 0.003, -0.02, bz + 0.05), (0.086, 0.176, 0.06), hexc("5e3519"), "hips")
    box((bx + 0.044, -0.02, bz + 0.005), (0.008, 0.03, 0.03), hexc("c8a05a"), "hips")  # إبزيم


def sakhr_extras():
    # الثوب: مخروط متسع يغطي الجسم من الكتف إلى فوق الكعب، يتحرك مع الفخذين من الأسفل
    ROBE = hexc("efe9da")
    q = 1.12
    prof = [(J["upper"] + 0.01, 0.12 * q, 0.085 * q), (J["chest"], 0.128 * q, 0.095 * q), (J["waist"], 0.132 * q, 0.1 * q),
            (J["pelvis"], 0.145 * q, 0.11 * q), (0.45, 0.165 * q, 0.13 * q), (0.25, 0.18 * q, 0.145 * q), (0.135, 0.185 * q, 0.15 * q)]
    seg = 16
    bm = bmesh.new()
    rings = []
    for z, ax, ay in prof:
        ring = []
        for k in range(seg):
            t = 2 * math.pi * k / seg
            ring.append(bm.verts.new((ax * math.cos(t), ay * math.sin(t), z)))
        rings.append(ring)
    for i in range(len(rings) - 1):
        for k in range(seg):
            bm.faces.new((rings[i][k], rings[i + 1][k], rings[i + 1][(k + 1) % seg], rings[i][(k + 1) % seg]))
    # سماكة الحاشية: حلقة داخلية تمنع رؤية الفراغ
    inner = [bm.verts.new((v.co.x * 0.9, v.co.y * 0.9, v.co.z + 0.02)) for v in rings[-1]]
    for k in range(seg):
        bm.faces.new((rings[-1][k], inner[k], inner[(k + 1) % seg], rings[-1][(k + 1) % seg]))

    def robe_w(co):
        hz = J["pelvis"]
        if co.z > J["chest"]:
            return {"chest": 1.0}
        if co.z > hz:
            t = (co.z - hz) / (J["chest"] - hz)
            return {"spine": 1.0 - 0.5 * t, "chest": 0.5 * t} if t > 0.02 else {"spine": 1.0}
        t = max(0.0, min(1.0, (hz - co.z) / (hz - 0.135)))
        side = "R" if co.x >= 0 else "L"
        k = 0.7 * t * min(1.0, abs(co.x) / 0.05)
        w = {"hips": 1.0 - k}
        if k > 0.01:
            w["thigh." + side] = k
        return w

    def robe_c(c, n):
        if c.z < 0.18:
            return hexc("d8cfbb")  # الحاشية متسخة قليلاً
        return ROBE
    parts.append((bm, robe_c, robe_w, True))
    # الشال: حلقة حول الرقبة وطرفان يتدليان
    SCARF, SCARF_D = hexc("e9d9b4"), hexc("c9b48a")
    torus((0, -0.005, J["neck0"] - 0.01), 0.08, 0.034, SCARF, "chest", scale=(1.15, 1.0, 1.0), major=12, minor=6)
    torus((0, -0.01, J["neck0"] - 0.05), 0.097, 0.029, SCARF_D, "chest", scale=(1.15, 1.0, 1.0), major=12, minor=6)


# ------------------------------------------------------------------ البناء
body = build_body()
if WHO == "ghanim":
    parts.append((body, ghanim_color, body_weights, True))
    head_and_face(messy_hair)
    ghanim_extras()
else:
    parts.append((body, sakhr_color, body_weights, True))
    head_and_face(curly_hair)
    sakhr_extras()

# ---- الهيكل (بنفس أسماء char_anims) ----
arm = bpy.data.armatures.new("Skeleton")
rig = bpy.data.objects.new("Skeleton", arm)
bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
eb = arm.edit_bones


def bone(name, head, tail, parent=None, connect=False):
    b = eb.new(name)
    b.head = Vector(head)
    b.tail = Vector(tail)
    if parent:
        b.parent = eb[parent]
        b.use_connect = connect
    trunk = name in ("hips", "spine", "chest", "neck", "head") or name.startswith("shoulder")
    b.align_roll(Vector((0, -1, 0)) if trunk else Vector((0, 1, 0)))
    BONES[name] = (Vector(head), Vector(tail))
    return b


pz, cz, n0 = J["pelvis"], J["chest"], J["neck0"]
bone("hips", (0, 0, pz - 0.06 * H / 1.8), (0, 0, pz + 0.04 * H / 1.8))
bone("spine", (0, 0, pz + 0.04 * H / 1.8), (0, 0, cz), "hips", True)
bone("chest", (0, 0, cz), (0, 0, n0), "spine", True)
bone("neck", (0, 0, n0), (0, 0, J["neck1"]), "chest", True)
bone("head", (0, 0, J["neck1"]), (0, 0, H), "neck", True)
for sgn, side in SIDES:
    bone("shoulder." + side, (0, 0, J["sh"][2]), P("sh", sgn), "chest")
    bone("upper_arm." + side, P("sh", sgn), P("el", sgn), "shoulder." + side, True)
    bone("forearm." + side, P("el", sgn), P("wr", sgn), "upper_arm." + side, True)
    bone("hand." + side, P("wr", sgn), P("tip", sgn), "forearm." + side, True)
    bone("thigh." + side, P("hip", sgn), P("knee", sgn), "hips")
    bone("shin." + side, P("knee", sgn), P("ankle", sgn), "thigh." + side, True)
    bone("foot." + side, P("ankle", sgn), P("toe", sgn), "shin." + side, True)
bpy.ops.object.mode_set(mode="OBJECT")
names = [b.name for b in arm.bones]
idx = {n: i for i, n in enumerate(names)}

# ---- دمج كل شيء في مجسم واحد: لون لكل زاوية وجه، ووزن لكل نقطة ----
me = bpy.data.meshes.new(WHO)
out = bmesh.new()
col = out.loops.layers.float_color.new("Color")
dl = out.verts.layers.deform.verify()
smooth_faces = []
for bm, color, wspec, smooth in parts:
    bm.normal_update()
    vmap = {}
    for v in bm.verts:
        nv = out.verts.new(v.co)
        vmap[v] = nv
        w = wspec(v.co) if callable(wspec) else {wspec: 1.0}
        for k, val in w.items():
            nv[dl][idx[k]] = val
    for f in bm.faces:
        try:
            nf = out.faces.new([vmap[v] for v in f.verts])
        except ValueError:
            continue
        c = color(f.calc_center_median(), f.normal) if callable(color) else color
        for lp in nf.loops:
            lp[col] = c
        nf.smooth = smooth
        nf.material_index = 1 if bm in FACE else 0
    bm.free()
out.normal_update()
out.to_mesh(me)
out.free()
ob = bpy.data.objects.new(WHO, me)
bpy.context.scene.collection.objects.link(ob)
for n in names:
    ob.vertex_groups.new(name=n)
for a in list(me.color_attributes):
    if a.name != "Color":
        me.color_attributes.remove(a)
ci = list(me.color_attributes).index(me.color_attributes["Color"])
me.color_attributes.active_color_index = ci
me.color_attributes.render_color_index = ci
mat = bpy.data.materials.new(WHO + "_mat")
mat.use_nodes = True
nt = mat.node_tree
bsdf = nt.nodes.get("Principled BSDF")
ca = nt.nodes.new("ShaderNodeVertexColor")
ca.layer_name = "Color"
nt.links.new(ca.outputs["Color"], bsdf.inputs["Base Color"])
bsdf.inputs["Roughness"].default_value = 1.0
me.materials.append(mat)
fm = mat.copy()
fm.name = WHO + "_face_noline"
me.materials.append(fm)
ob.parent = rig
m = ob.modifiers.new("Armature", "ARMATURE")
m.object = rig
print("V4 verts", len(me.vertices), "tris", sum(len(p.vertices) - 2 for p in me.polygons))

sys.path.insert(0, os.path.dirname(__file__))
import char_anims  # noqa: E402

char_anims.add_actions(rig, H)
bpy.context.scene.frame_start = 0
bpy.context.scene.frame_end = 48
for o in bpy.context.scene.objects:
    o.select_set(o in (ob, rig))
bpy.ops.export_scene.gltf(filepath=DST, use_selection=True, export_format="GLB", export_animations=True,
                          export_animation_mode="NLA_TRACKS", export_skins=True, export_apply=False,
                          export_vertex_color="ACTIVE", export_all_vertex_colors=False)
print("V4 done", DST)
# نسخة .blend بجانب glb لفتحها في واجهة بلندر وفحصها بالعين
bpy.ops.wm.save_as_mainfile(filepath=DST.replace(".glb", ".blend"))
