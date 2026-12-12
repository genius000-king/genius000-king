"""يبني الشخصية من صورة الدوران نفسها: الشكل من ظلّ الصورة شريحة شريحة، واللون من الرسمة
ملفوفة على المجسم (الأمام من صورة الأمام، والخلف من صورة الخلف)، ثم هيكل وحركات.

  python3 analyze_ref.py ref.png /tmp/ref --height 1.8      (يجهّز المقاييس والنسيج)
  blender -b -P build_char_ref.py -- /tmp/ref out.glb

الذراعان في الصورة مفتوحتان (وضعية A): نبني عليها كي يطابق النسيج تماماً،
ثم ننزلهما بالهيكل ونعتمد ذلك وضعية الراحة.
"""
import json
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index("--") + 1:]
REF, DST = argv[0], argv[1]
sp = json.load(open(REF + ".json"))
H, S = sp["H"], sp["scale"]
ROBE = sp["robe"]
TW, TH = sp["tex_w"], sp["tex_h"]

bpy.ops.wm.read_factory_settings(use_empty=True)
bm = bmesh.new()
uvl = bm.loops.layers.uv.new("UVMap")
dl = bm.verts.layers.deform.verify()
part_of = {}  # vert -> (part, param)


def depth_ratio(z):
    """عمق المقطع نسبةً لعرضه: الرأس شبه كروي، والجذع أنحف من الأمام للخلف."""
    nz = sp["neck_z"]
    torso_r = 0.74 if ROBE else 0.6
    def sm(a, b, x):
        t = max(0.0, min(1.0, (x - a) / (b - a)))
        return t * t * (3 - 2 * t)
    head = sm(nz - 0.01 * H, nz + 0.03 * H, z)
    r = torso_r + (1.05 - torso_r) * head
    if not ROBE and z < sp["armpit_z"] - 0.12 * H:  # الحوض أعمق قليلاً
        r += 0.08 * sm(sp["armpit_z"] - 0.12 * H, sp["crotch_z"], z)
    return r


def loft(rings, seg, part, cap_top=True, cap_bot=True):
    """rings: [(center Vector, axis_u Vector, axis_v Vector, a, b, param)] من الأعلى للأسفل."""
    prev = None
    first = last = None
    for (c, u, v, ra, rb, prm) in rings:
        ring = []
        for k in range(seg):
            t = 2 * math.pi * k / seg
            p = c + u * (ra * math.cos(t)) + v * (rb * math.sin(t))
            vv = bm.verts.new(p)
            part_of[vv] = (part, prm, p.copy())
            ring.append(vv)
        if prev:
            for k in range(seg):
                bm.faces.new((prev[k], prev[(k + 1) % seg], ring[(k + 1) % seg], ring[k]))
        else:
            first = ring
        prev = ring
        last = ring
    if cap_top:
        bm.faces.new(list(reversed(first)))
    if cap_bot:
        bm.faces.new(last)


X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))

# ---- الجذع: حلقات أفقية بعرض الصورة، وعمق محسوب ----
rings = []
for i, (z, l, r) in enumerate(sp["torso"]):
    if i % 2 and i != len(sp["torso"]) - 1:
        continue
    a = max(0.004, (r - l) / 2)
    cx = (l + r) / 2
    rings.append((Vector((cx, -0.004 * H * (z > sp["neck_z"]), z)), X, -Y, a, a * depth_ratio(z), z))
loft(rings, 18, "torso")

# ---- الساقان ----
for side in ("R", "L"):
    rows = sp["legs"][side]
    rings = []
    for i, (z, l, r) in enumerate(rows):
        if i % 3 and i != len(rows) - 1:
            continue
        a = max(0.01, (r - l) / 2)
        cx = (l + r) / 2
        foot = max(0.0, 1.0 - z / (0.075 * H))  # مقدمة القدم/الجزمة تبرز للأمام
        rings.append((Vector((cx, -0.05 * H * foot * 0.6, z)), X, -Y, a, a * (1.05 + 1.3 * foot), z))
    if rings:
        loft(rings, 10, "leg." + side)

# ---- الذراعان: حلقات عمودية على خط الذراع ----
for side in ("R", "L"):
    smp = sp["arms"][side]["samples"]
    rings = []
    pts = [Vector((x, 0, z)) for (x, z, r) in smp]
    for i, (x, z, r) in enumerate(smp):
        p = pts[i]
        tng = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        u = tng.cross(Y).normalized()
        rings.append((p, u, Y, max(0.01, r), max(0.01, r) * 0.95, i / (len(smp) - 1)))
    loft(rings, 10, "arm." + side)

bm.normal_update()

# ---- النسيج: الأمام من صورة الأمام، والخلف معكوساً من صورة الخلف ----
for f in bm.faces:
    front = f.normal.y <= 0.0
    for lp in f.loops:
        p = lp.vert.co
        py = sp["bot"] - p.z / S
        px = sp["xc"] + p.x / S if front else sp["xcb"] - p.x / S
        lp[uvl].uv = (px / TW, 1.0 - py / TH)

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
    trunk = name in ("hips", "spine", "chest", "neck", "head") or name.startswith("shoulder")
    b.align_roll(Vector((0, -1, 0)) if trunk else Vector((0, 1, 0)))
    return b


neck = sp["neck_z"]
pit = sp["armpit_z"]
hip = 0.47 * H if ROBE else sp["crotch_z"] + 0.05 * H
chest = pit - 0.06 * H
knee = 0.27 * H
ankle = 0.055 * H
J = {"hips": hip, "spine": hip + 0.07 * H, "chest": chest, "neck": neck - 0.025 * H, "head": neck + 0.03 * H}
bone("hips", (0, 0, hip - 0.03 * H), (0, 0, J["spine"]))
bone("spine", (0, 0, J["spine"]), (0, 0, chest), "hips", True)
bone("chest", (0, 0, chest), (0, 0, J["neck"]), "spine", True)
bone("neck", (0, 0, J["neck"]), (0, 0, J["head"]), "chest", True)
bone("head", (0, 0, J["head"]), (0, 0, H), "neck", True)
arm_j = {}
for side in ("R", "L"):
    a_ = sp["arms"][side]
    sh = Vector((a_["shoulder"][0], 0, a_["shoulder"][1]))
    tip = Vector((a_["tip"][0], 0, a_["tip"][1]))
    ax = (tip - sh)
    L = ax.length
    wr = sh + ax * (1.0 - 0.11 * H / L * 0.9)
    el = sh + (wr - sh) * 0.5 + Vector((0, 0.01 * H, 0))
    arm_j[side] = (sh, el, wr, tip)
    bone("shoulder." + side, (0, 0, sh.z), sh, "chest")
    bone("upper_arm." + side, sh, el, "shoulder." + side, True)
    bone("forearm." + side, el, wr, "upper_arm." + side, True)
    bone("hand." + side, wr, tip, "forearm." + side, True)
leg_x = {}
for side in ("R", "L"):
    rows = sp["legs"][side]
    top_rows = rows[: max(1, len(rows) // 6)] if not ROBE else rows
    hx = sum((l + r) / 2 for (z, l, r) in top_rows) / len(top_rows)
    if ROBE:
        hx *= 0.9
    leg_x[side] = hx
    bone("thigh." + side, (hx, 0, hip - 0.03 * H), (hx, -0.005 * H, knee), "hips")
    bone("shin." + side, (hx, -0.005 * H, knee), (hx, 0.0, ankle), "thigh." + side, True)
    bone("foot." + side, (hx, 0.0, ankle), (hx, -0.07 * H, 0.0), "shin." + side, True)
bpy.ops.object.mode_set(mode="OBJECT")
names = [b.name for b in arm.bones]
idx = {n: i for i, n in enumerate(names)}


def ramp(x, a, b):
    return max(0.0, min(1.0, (x - a) / (b - a)))


# ---- الأوزان: تتدرج عند المفاصل (لا تكسّر عند الكوع والركبة) ----
for v, (part, prm, p) in part_of.items():
    w = {}
    if part == "torso":
        z = p.z
        bw = 0.03 * H
        seq = [("hips", -1e9), ("spine", J["spine"]), ("chest", J["chest"]), ("neck", J["neck"] + 0.01 * H), ("head", J["head"])]
        cur = {"hips": 1.0}
        for i in range(1, len(seq)):
            t = ramp(z, seq[i][1] - bw, seq[i][1] + bw)
            if t > 0:
                for k in list(cur):
                    cur[k] *= (1 - t)
                cur[seq[i][0]] = t
        w = cur
        if ROBE and z < hip:  # التنورة تتبع الفخذ في جهتها
            side = "R" if p.x >= 0 else "L"
            k = 0.7 * ramp(hip - z, 0, hip - 0.12 * H) * min(1.0, abs(p.x) / (0.05 * H))
            w = {kk: vv * (1 - k) for kk, vv in w.items()}
            w["thigh." + side] = w.get("thigh." + side, 0) + k
    elif part.startswith("leg"):
        side = part[-1]
        z = p.z
        bw = 0.03 * H
        if z > knee + bw:
            w = {"thigh." + side: 1.0}
            t = ramp(z, hip - 0.12 * H, hip)
            if t > 0 and not ROBE:
                w = {"thigh." + side: 1 - 0.5 * t, "hips": 0.5 * t}
        elif z > knee - bw:
            t = ramp(z, knee - bw, knee + bw)
            w = {"thigh." + side: t, "shin." + side: 1 - t}
        elif z > ankle + 0.015 * H:
            w = {"shin." + side: 1.0}
        else:
            t = ramp(z, ankle - 0.02 * H, ankle + 0.015 * H)
            w = {"shin." + side: t, "foot." + side: 1 - t}
    else:
        side = part[-1]
        sh, el, wr, tip = arm_j[side]
        L = (tip - sh).length
        d = (p - sh).dot((tip - sh).normalized())
        de, dw = (el - sh).length, (wr - sh).length
        bw = 0.03 * H
        if d < 0.04 * H:
            t = ramp(d, -0.02 * H, 0.04 * H)
            w = {"chest": 1 - t, "upper_arm." + side: t}
        elif d < de - bw:
            w = {"upper_arm." + side: 1.0}
        elif d < de + bw:
            t = ramp(d, de - bw, de + bw)
            w = {"upper_arm." + side: 1 - t, "forearm." + side: t}
        elif d < dw - 0.01 * H:
            w = {"forearm." + side: 1.0}
        else:
            t = ramp(d, dw - 0.01 * H, dw + 0.02 * H)
            w = {"forearm." + side: 1 - t, "hand." + side: t}
    for k, val in w.items():
        if val > 0.001:
            v[dl][idx[k]] = val

me = bpy.data.meshes.new("body")
bm.to_mesh(me)
bm.free()
for p in me.polygons:
    p.use_smooth = True
ob = bpy.data.objects.new("body", me)
bpy.context.scene.collection.objects.link(ob)
for n in names:
    ob.vertex_groups.new(name=n)
img = bpy.data.images.load(REF + "_tex.png")
mat = bpy.data.materials.new("body_mat")
mat.use_nodes = True
nt = mat.node_tree
bsdf = nt.nodes.get("Principled BSDF")
tx = nt.nodes.new("ShaderNodeTexImage")
tx.image = img
tx.interpolation = "Closest"
nt.links.new(tx.outputs["Color"], bsdf.inputs["Base Color"])
bsdf.inputs["Roughness"].default_value = 1.0
me.materials.append(mat)
ob.parent = rig
mod = ob.modifiers.new("Armature", "ARMATURE")
mod.object = rig
print("REFCHAR verts", len(me.vertices), "faces", len(me.polygons))

# ---- إنزال الذراعين من وضعية A إلى جانب الجسم، ثم اعتمادها وضعية الراحة ----
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="POSE")
for side, sgn in (("R", 1), ("L", -1)):
    drop = math.radians(max(0.0, sp["arms"][side]["angle_deg"] - 7.0))
    p = rig.pose.bones["upper_arm." + side]
    h = p.head.copy()
    p.matrix = Matrix.Translation(h) @ Matrix.Rotation(sgn * drop, 4, "Y") @ Matrix.Translation(-h) @ p.matrix
    bpy.context.view_layer.update()
bpy.ops.object.mode_set(mode="OBJECT")
bpy.context.view_layer.objects.active = ob
bpy.ops.object.modifier_apply(modifier=mod.name)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="POSE")
bpy.ops.pose.select_all(action="SELECT")
bpy.ops.pose.armature_apply(selected=False)
bpy.ops.object.mode_set(mode="OBJECT")
m2 = ob.modifiers.new("Armature", "ARMATURE")
m2.object = rig

# ---- الحركات (نفس مكتبة build_char.py) ----
sys.path.insert(0, os.path.dirname(__file__))
import char_anims  # noqa: E402

char_anims.add_actions(rig, H)

bpy.context.scene.frame_start = 0
bpy.context.scene.frame_end = 48
for o in bpy.context.scene.objects:
    o.select_set(o in (ob, rig))
bpy.ops.export_scene.gltf(filepath=DST, use_selection=True, export_format="GLB", export_animations=True,
                          export_animation_mode="NLA_TRACKS", export_skins=True, export_apply=False,
                          export_image_format="AUTO")
print("REFCHAR done", DST)
