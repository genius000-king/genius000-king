"""نمذجة شخصية 3D كاملة يدوياً بالكود في بلندر (بدل مجسمات الذكاء الاصطناعي الضبابية)،
ثم هيكل عظمي وحركات، وتصدير GLB لـ Godot.

  blender -b -P build_char.py -- ghanim|sakhr out.glb

لماذا يدوي؟ الشخصية على الشاشة طولها نحو 100 بكسل. ما يُقرأ في هذا الحجم هو الشكل العام
والكتل اللونية الصريحة (جاكيت بني، قميص كريمي، بنطلون زيتي)، لا تفاصيل صورة مسقطة.
كل قطعة: شكل بسيط + لون واحد صريح (لون رأسي vertex color) + عظمة واحدة تحركها.
المقاييس مأخوذة من صور الدوران في art/concepts/03_*_turnaround.png.

الإحداثيات: Z لأعلى، والوجه نحو -Y (يصير +Z في glTF / Godot).
"R" = جهة +X (يسار الشخصية فعلياً)، بنفس أسماء rig_char.py كي يعمل brother.gd بلا تغيير.
"""
import math
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index("--") + 1:]
WHO, DST = argv[0], argv[1]

bpy.ops.wm.read_factory_settings(use_empty=True)
parts = []  # (bm, color, weights_fn)


def hexc(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)) + (1.0,)


def _orient(bm, p0, p1):
    """يحوّل شكلاً مبنياً على محور Z (من 0 إلى 1 طولاً) ليمتد من p0 إلى p1."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=Matrix.Translation(p0) @ rot, verts=bm.verts)


def tube(p0, p1, r0, r1, color, bone, seg=8, sx=1.0, sy=1.0, caps=True):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=caps, cap_tris=False, segments=seg, radius1=r0, radius2=r1, depth=1.0)
    bmesh.ops.translate(bm, vec=(0, 0, 0.5), verts=bm.verts)
    d = (Vector(p1) - Vector(p0)).length
    bmesh.ops.scale(bm, vec=(sx, sy, d), verts=bm.verts)
    _orient(bm, p0, p1)
    parts.append((bm, color, bone))
    return bm


def blob(c, r, color, bone, seg=10, rings=7):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1.0)
    bmesh.ops.scale(bm, vec=r, verts=bm.verts)
    bmesh.ops.translate(bm, vec=c, verts=bm.verts)
    parts.append((bm, color, bone))
    return bm


def box(c, s, color, bone, rot_z=0.0, rot_x=0.0, rot_y=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=s, verts=bm.verts)
    m = Matrix.Rotation(rot_z, 4, "Z") @ Matrix.Rotation(rot_y, 4, "Y") @ Matrix.Rotation(rot_x, 4, "X")
    bmesh.ops.transform(bm, matrix=Matrix.Translation(c) @ m, verts=bm.verts)
    parts.append((bm, color, bone))
    return bm


def mirror(fn):
    """يبني القطعة للجهتين: fn(sign, side)."""
    for sgn, side in ((1, "R"), (-1, "L")):
        fn(sgn, side)


# ------------------------------------------------------------------ غانم
def build_ghanim():
    SKIN, SKIN_D = hexc("d9a882"), hexc("b8845e")
    HAIR = hexc("3b2618")
    JK, JK_D, JK_L = hexc("8c5232"), hexc("62361f"), hexc("a8683f")
    SHIRT = hexc("e6dcc6")
    PANTS, PANTS_D = hexc("5f5b3b"), hexc("4a472e")
    BOOT, SOLE = hexc("7d4a2a"), hexc("2e1d12")
    BAG, STRAP = hexc("7a4526"), hexc("4b2b17")
    EYE, BROW = hexc("1e1410"), hexc("2a1a10")

    def leg(sgn, side):
        x = 0.095 * sgn
        tube((x, 0, 0.93), (x, 0.0, 0.52), 0.085, 0.068, PANTS, "thigh." + side, seg=8)
        blob((x, -0.005, 0.51), (0.07, 0.07, 0.06), PANTS_D, "shin." + side, seg=8, rings=5)
        tube((x, 0.0, 0.52), (x, 0.0, 0.26), 0.066, 0.056, PANTS, "shin." + side, seg=8)
        # جزمة طويلة: ساق الجزمة + مقدمة
        tube((x, 0.0, 0.31), (x, 0.0, 0.05), 0.064, 0.064, BOOT, "shin." + side, seg=8)
        box((x, -0.045, 0.05), (0.12, 0.25, 0.1), BOOT, "foot." + side)
        box((x, -0.05, 0.012), (0.13, 0.27, 0.025), SOLE, "foot." + side)
        box((x, -0.002, 0.30), (0.135, 0.135, 0.02), hexc("5a341c"), "shin." + side)  # حافة الجزمة

    def arm(sgn, side):
        sh = Vector((0.205 * sgn, 0.0, 1.40))
        el = Vector((0.245 * sgn, 0.02, 1.12))
        wr = Vector((0.262 * sgn, -0.005, 0.88))
        blob(sh, (0.066, 0.07, 0.062), JK, "upper_arm." + side, seg=8, rings=6)
        tube(sh, el, 0.068, 0.058, JK, "upper_arm." + side, seg=8)
        blob(el, (0.058, 0.06, 0.058), JK_D, "forearm." + side, seg=8, rings=5)
        tube(el, wr + Vector((0, 0, 0.03)), 0.057, 0.055, JK, "forearm." + side, seg=8)
        tube(wr + Vector((0, 0, 0.06)), wr + Vector((0, 0, 0.02)), 0.06, 0.06, JK_D, "forearm." + side, seg=8)  # كم
        # الكف: قطعة مسطحة + إبهام
        box(wr + Vector((0, -0.005, -0.055)), (0.05, 0.085, 0.11), SKIN, "hand." + side)
        box(wr + Vector((-0.018 * sgn, -0.04, -0.03)), (0.03, 0.03, 0.06), SKIN_D, "hand." + side, rot_x=0.3)

    mirror(leg)
    mirror(arm)
    # الحوض والجذع
    tube((0, 0, 0.86), (0, 0, 1.0), 0.155, 0.16, PANTS, "hips", seg=10, sx=1.0, sy=0.75)
    box((0, 0, 0.99), (0.33, 0.21, 0.035), STRAP, "hips")  # حزام
    tube((0, 0, 0.90), (0, 0, 1.18), 0.185, 0.175, JK, "spine", seg=10, sy=0.72)  # جاكيت أسفل
    tube((0, 0, 1.17), (0, 0, 1.43), 0.175, 0.20, JK, "chest", seg=10, sy=0.72)   # جاكيت أعلى (أكتاف عريضة)
    # القميص الكريمي من فتحة الجاكيت + الياقة
    box((0, -0.122, 1.22), (0.11, 0.03, 0.40), SHIRT, "chest")
    box((0.065, -0.128, 1.33), (0.05, 0.03, 0.17), JK_L, "chest", rot_y=0.25)   # ياقة يمين
    box((-0.065, -0.128, 1.33), (0.05, 0.03, 0.17), JK_L, "chest", rot_y=-0.25)  # ياقة يسار
    box((0, -0.118, 0.98), (0.30, 0.03, 0.10), JK_D, "spine")  # حافة الجاكيت السفلى
    box((0.11, -0.127, 1.05), (0.075, 0.02, 0.06), JK_D, "spine")   # جيب
    box((-0.11, -0.127, 1.05), (0.075, 0.02, 0.06), JK_D, "spine")
    tube((0, 0.01, 1.42), (0, 0.01, 1.50), 0.09, 0.08, SHIRT, "chest", seg=8)  # ياقة قميص
    # الحقيبة على الورك + الحزام المائل
    box((-0.21, -0.02, 0.92), (0.07, 0.17, 0.15), BAG, "hips")
    box((-0.215, -0.06, 0.965), (0.075, 0.11, 0.05), hexc("5e3420"), "hips")  # غطاء الحقيبة
    b = tube((0.15, -0.135, 1.42), (-0.2, -0.125, 0.98), 0.018, 0.018, STRAP, "chest", seg=4, sx=1.6, sy=0.5)
    tube((0.15, 0.13, 1.42), (-0.2, 0.11, 0.98), 0.018, 0.018, STRAP, "chest", seg=4, sx=1.6, sy=0.5)
    # الرقبة والرأس
    tube((0, 0, 1.46), (0, 0, 1.55), 0.055, 0.052, SKIN, "neck", seg=8)
    blob((0, -0.005, 1.645), (0.098, 0.108, 0.125), SKIN, "head", seg=12, rings=9)
    blob((0, -0.03, 1.565), (0.075, 0.07, 0.05), SKIN, "head", seg=8, rings=5)  # فك
    blob((0.098, 0.005, 1.64), (0.018, 0.03, 0.035), SKIN_D, "head", seg=6, rings=4)  # أذن
    blob((-0.098, 0.005, 1.64), (0.018, 0.03, 0.035), SKIN_D, "head", seg=6, rings=4)
    box((0, -0.11, 1.625), (0.025, 0.03, 0.045), SKIN_D, "head")  # أنف
    for sx in (0.038, -0.038):
        box((sx, -0.098, 1.66), (0.026, 0.012, 0.024), EYE, "head")  # عين
        box((sx, -0.1, 1.695), (0.04, 0.012, 0.013), BROW, "head", rot_y=0.15 * (1 if sx > 0 else -1))
    box((0, -0.098, 1.585), (0.04, 0.01, 0.008), hexc("8a4e3a"), "head")  # فم
    # الشعر: قبعة بنية داكنة + خصلات مبعثرة
    blob((0, 0.012, 1.69), (0.108, 0.118, 0.105), HAIR, "head", seg=12, rings=8)
    for (hx, hy, hz, r) in ((0.04, -0.08, 1.745, 0.05), (-0.05, -0.07, 1.74, 0.048), (0.0, -0.09, 1.72, 0.04),
                            (0.08, -0.02, 1.73, 0.045), (-0.085, -0.02, 1.72, 0.045), (0.02, 0.05, 1.77, 0.06),
                            (-0.04, 0.07, 1.74, 0.055)):
        blob((hx * 0.9, hy * 0.9, hz - 0.012), (r * 0.8, r * 0.75, r * 0.5), HAIR, "head", seg=7, rings=5)
    box((0.088, -0.035, 1.645), (0.02, 0.05, 0.08), HAIR, "head")  # سوالف
    box((-0.088, -0.035, 1.645), (0.02, 0.05, 0.08), HAIR, "head")


# ------------------------------------------------------------------ صخر
def build_sakhr():
    SKIN, SKIN_D = hexc("b87b52"), hexc("98603c")
    HAIR = hexc("22150e")
    ROBE, ROBE_D = hexc("d3cbb8"), hexc("ada592")
    SCARF, SCARF_P = hexc("e8dcbf"), hexc("9a7650")
    SANDAL = hexc("5b3a22")
    EYE, BROW = hexc("1a110c"), hexc("22150e")

    def leg(sgn, side):
        x = 0.06 * sgn
        tube((x, 0, 0.5), (x, 0, 0.06), 0.045, 0.036, SKIN, "shin." + side, seg=6)  # تظهر الساق تحت الثوب
        box((x, -0.03, 0.03), (0.075, 0.17, 0.06), SKIN, "foot." + side)
        box((x, -0.03, 0.008), (0.085, 0.18, 0.016), SANDAL, "foot." + side)
        box((x, -0.06, 0.04), (0.09, 0.03, 0.03), SANDAL, "foot." + side)  # سير الصندل

    def arm(sgn, side):
        sh = Vector((0.15 * sgn, 0.0, 0.88))
        el = Vector((0.19 * sgn, 0.015, 0.70))
        wr = Vector((0.21 * sgn, -0.005, 0.54))
        blob(sh, (0.055, 0.058, 0.055), ROBE, "upper_arm." + side, seg=8, rings=6)
        tube(sh, el, 0.05, 0.055, ROBE, "upper_arm." + side, seg=8)
        tube(el, wr + Vector((0, 0, 0.02)), 0.056, 0.07, ROBE, "forearm." + side, seg=8)  # كم واسع
        tube(wr + Vector((0, 0, 0.03)), wr + Vector((0, 0, 0.015)), 0.072, 0.072, ROBE_D, "forearm." + side, seg=8)
        box(wr + Vector((0, -0.005, -0.04)), (0.04, 0.065, 0.08), SKIN, "hand." + side)

    mirror(leg)
    mirror(arm)
    # الثوب: جذع + تنورة متسعة. التنورة تُقسَّم بين الفخذين (أوزان مخلوطة) كي تتحرك مع الساقين
    tube((0, 0, 0.62), (0, 0, 0.92), 0.13, 0.135, ROBE, "chest", seg=10, sy=0.72)
    tube((0, 0, 0.18), (0, 0, 0.64), 0.2, 0.13, ROBE, "SKIRT", seg=12, sy=0.8)
    tube((0, 0, 0.16), (0, 0, 0.2), 0.205, 0.2, ROBE_D, "SKIRT", seg=12, sy=0.8)  # الحاشية
    box((0, -0.098, 0.82), (0.012, 0.01, 0.1), ROBE_D, "chest")  # فتحة الصدر
    # الشال: لفة حول الرقبة + طرف متدلٍّ بخطوط
    tube((0, 0, 0.88), (0, 0, 0.95), 0.12, 0.1, SCARF, "chest", seg=10, sy=0.85)
    box((-0.06, -0.1, 0.75), (0.07, 0.03, 0.2), SCARF, "chest", rot_y=-0.08)
    for k in range(4):
        box((-0.06, -0.117, 0.69 + k * 0.04), (0.072, 0.008, 0.012), SCARF_P, "chest")
    box((0, -0.1, 0.915), (0.2, 0.02, 0.012), SCARF_P, "chest")
    # الرأس أكبر نسبياً (طفل)
    tube((0, 0, 0.93), (0, 0, 0.98), 0.042, 0.04, SKIN, "neck", seg=8)
    blob((0, -0.005, 1.06), (0.095, 0.1, 0.11), SKIN, "head", seg=12, rings=9)
    blob((0.093, 0.0, 1.055), (0.02, 0.028, 0.034), SKIN_D, "head", seg=6, rings=4)
    blob((-0.093, 0.0, 1.055), (0.02, 0.028, 0.034), SKIN_D, "head", seg=6, rings=4)
    box((0, -0.102, 1.04), (0.022, 0.025, 0.035), SKIN_D, "head")
    for sx in (0.036, -0.036):
        box((sx, -0.093, 1.075), (0.03, 0.012, 0.03), EYE, "head")  # عيون أكبر
        box((sx, -0.096, 1.108), (0.036, 0.012, 0.012), BROW, "head")
    box((0, -0.094, 1.003), (0.032, 0.01, 0.008), hexc("7a4430"), "head")
    # شعر مجعد: كتل كروية كثيرة
    blob((0, 0.015, 1.1), (0.104, 0.108, 0.095), HAIR, "head", seg=10, rings=7)
    for (hx, hy, hz, r) in ((0.05, -0.08, 1.15, 0.045), (-0.04, -0.085, 1.155, 0.045), (0.0, -0.075, 1.17, 0.04),
                            (0.09, -0.03, 1.13, 0.045), (-0.09, -0.035, 1.13, 0.045), (0.07, 0.05, 1.16, 0.05),
                            (-0.06, 0.06, 1.165, 0.05), (0.0, 0.04, 1.19, 0.055), (0.1, 0.03, 1.08, 0.04),
                            (-0.1, 0.03, 1.08, 0.04), (0.0, 0.09, 1.11, 0.05)):
        blob((hx, hy, hz), (r, r, r * 0.85), HAIR, "head", seg=7, rings=5)


SPEC = {
    "ghanim": dict(build=build_ghanim, H=1.78, hips=0.95, chest=1.17, neck=1.45, head_top=1.80, sh=1.40, sh_x=0.205,
                   el=(0.245, 0.02, 1.12), wr=(0.262, -0.005, 0.88), hip_x=0.095, knee=0.52, ankle=0.08),
    "sakhr": dict(build=build_sakhr, H=1.2, hips=0.62, chest=0.74, neck=0.93, head_top=1.2, sh=0.88, sh_x=0.15,
                  el=(0.19, 0.015, 0.70), wr=(0.21, -0.005, 0.54), hip_x=0.06, knee=0.32, ankle=0.05),
}
S = SPEC[WHO]
S["build"]()
H = S["H"]

# ---- الهيكل ----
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
    # محاور ثابتة: في الأطراف الدوران السالب حول X = للأمام، وفي الجذع الموجب = انحناء للأمام.
    # والدوران حول Z في الذراع = فتحها للجانب.
    trunk = name in ("hips", "spine", "chest", "neck", "head") or name.startswith("shoulder")
    b.align_roll(Vector((0, -1, 0)) if trunk else Vector((0, 1, 0)))
    return b


hz, cz, nz, top = S["hips"], S["chest"], S["neck"], S["head_top"]
bone("hips", (0, 0, hz - 0.05), (0, 0, hz + 0.05))
bone("spine", (0, 0, hz + 0.05), (0, 0, cz), "hips", True)
bone("chest", (0, 0, cz), (0, 0, nz - 0.02), "spine", True)
bone("neck", (0, 0, nz - 0.02), (0, 0, nz + 0.07), "chest", True)
bone("head", (0, 0, nz + 0.07), (0, 0, top), "neck", True)
for sgn, side in ((1, "R"), (-1, "L")):
    sh = Vector((S["sh_x"] * sgn, 0, S["sh"]))
    el = Vector((S["el"][0] * sgn, S["el"][1], S["el"][2]))
    wr = Vector((S["wr"][0] * sgn, S["wr"][1], S["wr"][2]))
    bone("shoulder." + side, (0, 0, S["sh"]), sh, "chest")
    bone("upper_arm." + side, sh, el, "shoulder." + side, True)
    bone("forearm." + side, el, wr, "upper_arm." + side, True)
    bone("hand." + side, wr, wr + Vector((0, 0, -0.1 * H / 1.78)), "forearm." + side, True)
    hx = S["hip_x"] * sgn
    bone("thigh." + side, (hx, 0, hz - 0.05), (hx, -0.005, S["knee"]), "hips")
    bone("shin." + side, (hx, -0.005, S["knee"]), (hx, 0.0, S["ankle"]), "thigh." + side, True)
    bone("foot." + side, (hx, 0.0, S["ankle"]), (hx, -0.1 * H / 1.78, 0.0), "shin." + side, True)
bpy.ops.object.mode_set(mode="OBJECT")

# ---- دمج القطع في مجسم واحد بألوان وأوزان ----
me = bpy.data.meshes.new(WHO)
bm_all = bmesh.new()
col_layer = bm_all.loops.layers.float_color.new("Color")
dl = bm_all.verts.layers.deform.verify()
names = [b.name for b in arm.bones]
idx = {n: i for i, n in enumerate(names)}
for bm, color, bn in parts:
    tmp = bpy.data.meshes.new("tmp")
    bm.to_mesh(tmp)
    bm.free()
    vmap = {}
    for v in tmp.vertices:
        nv = bm_all.verts.new(v.co)
        vmap[v.index] = nv
        if bn == "SKIRT":
            # التنورة: الأعلى للحوض، والأسفل نصفه للفخذ في جهته
            t = max(0.0, min(1.0, (S["hips"] - v.co.z) / (S["hips"] - 0.16)))
            side = "R" if v.co.x >= 0 else "L"
            k = 0.65 * t * min(1.0, abs(v.co.x) / 0.06)
            nv[dl][idx["hips"]] = 1.0 - k
            if k > 0:
                nv[dl][idx["thigh." + side]] = k
        else:
            nv[dl][idx[bn]] = 1.0
    for p in tmp.polygons:
        try:
            f = bm_all.faces.new([vmap[i] for i in p.vertices])
        except ValueError:
            continue
        for lp in f.loops:
            lp[col_layer] = color
    bpy.data.meshes.remove(tmp)
bm_all.normal_update()
bm_all.to_mesh(me)
bm_all.free()
ob = bpy.data.objects.new(WHO, me)
bpy.context.scene.collection.objects.link(ob)
for n in names:
    ob.vertex_groups.new(name=n)
# bmesh deform layer -> vertex groups: indexes map to group order, which matches names
for p in me.polygons:
    p.use_smooth = False
for a in list(me.color_attributes):
    if a.name != "Color":
        me.color_attributes.remove(a)
ci = list(me.color_attributes).index(me.color_attributes["Color"])
me.color_attributes.active_color_index = ci
me.color_attributes.render_color_index = ci
print("CHAR colors", [a.name for a in me.color_attributes])
mat = bpy.data.materials.new(WHO + "_mat")
mat.use_nodes = True
nt = mat.node_tree
bsdf = nt.nodes.get("Principled BSDF")
ca = nt.nodes.new("ShaderNodeVertexColor")
ca.layer_name = "Color"
nt.links.new(ca.outputs["Color"], bsdf.inputs["Base Color"])
me.materials.append(mat)
ob.parent = rig
m = ob.modifiers.new("Armature", "ARMATURE")
m.object = rig
print("CHAR verts", len(me.vertices), "tris", sum(len(p.vertices) - 2 for p in me.polygons))

# ---- الحركات ----
sys.path.insert(0, __import__("os").path.dirname(__file__))
import char_anims  # noqa: E402

char_anims.add_actions(rig, H)

bpy.context.scene.frame_start = 0
bpy.context.scene.frame_end = 48
for o in bpy.context.scene.objects:
    o.select_set(o in (ob, rig))
kw = dict(filepath=DST, use_selection=True, export_format="GLB", export_animations=True,
          export_animation_mode="NLA_TRACKS", export_skins=True, export_apply=False)
try:
    bpy.ops.export_scene.gltf(**kw, export_vertex_color="ACTIVE", export_all_vertex_colors=False)
except TypeError:
    bpy.ops.export_scene.gltf(**kw)
print("CHAR done", DST)
