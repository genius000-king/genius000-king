"""تركيب هيكل عظمي + حركات (وقوف / مشي / جري) لشخصية 3D واقفة بوضعية A، ثم تصديرها GLB لـ Godot.

  blender -b -P rig_char.py -- in.glb out.glb [height_m] [--flip]

- يطبّع المجسم: القدمان على الأرض، الوجه نحو -Y في بلندر (= +Z في Godot... انظر flip)، الطول height_m.
- يستنتج المفاصل من شكل المجسم نفسه (طرف اليد، عرض الكتف) ثم أوزان تلقائية (heat).
- الحركات مولّدة بالمعادلات، لذا تعديل الإيقاع = تعديل رقم.
"""
import math
import sys

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
src, dst = argv[0], argv[1]
H = float(argv[2]) if len(argv) > 2 and not argv[2].startswith("--") else 1.75
FLIP = "--flip" in argv

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
for o in bpy.context.scene.objects:
    o.select_set(o in meshes)
bpy.context.view_layer.objects.active = meshes[0]
if len(meshes) > 1:
    bpy.ops.object.join()
ob = bpy.context.view_layer.objects.active
# فك أي أب (عقد فارغة من glTF)
mw = ob.matrix_world.copy(); ob.parent = None; ob.matrix_world = mw
if FLIP:
    ob.rotation_euler[2] += math.pi
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

vs = [v.co.copy() for v in ob.data.vertices]
zmin = min(v.z for v in vs); zmax = max(v.z for v in vs)
cx = (min(v.x for v in vs) + max(v.x for v in vs)) / 2
cy = (min(v.y for v in vs) + max(v.y for v in vs)) / 2
s = H / (zmax - zmin)
for v in ob.data.vertices:
    v.co = Vector(((v.co.x - cx) * s, (v.co.y - cy) * s, (v.co.z - zmin) * s))
ob.data.update()
vs = [v.co.copy() for v in ob.data.vertices]

def band(z0, z1):
    return [v for v in vs if z0 * H <= v.z <= z1 * H]

# اليدان: أبعد نقطة جانبية بين 35% و78% من الطول
arm_band = band(0.33, 0.78)
hand_r = max(arm_band, key=lambda v: v.x)
hand_l = min(arm_band, key=lambda v: v.x)
# عرض الجذع عند الصدر (نتجاهل الذراعين بأخذ الوسيط القريب من المركز)
chest = band(0.70, 0.74)
xs = sorted(abs(v.x) for v in chest)
torso_half = xs[int(len(xs) * 0.6)] if xs else 0.12 * H
sh_x = max(0.08 * H, min(torso_half * 0.95, 0.14 * H))
legs = band(0.05, 0.3)
lx = sorted(abs(v.x) for v in legs)
hip_x = max(0.04 * H, min(lx[int(len(lx) * 0.5)] if lx else 0.06 * H, 0.08 * H))
print("RIG hands", tuple(round(c, 3) for c in hand_r), tuple(round(c, 3) for c in hand_l), "sh_x", round(sh_x, 3), "hip_x", round(hip_x, 3))

# ---- الهيكل ----
arm = bpy.data.armatures.new("Skeleton")
rig = bpy.data.objects.new("Skeleton", arm)
bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
eb = arm.edit_bones

def bone(name, head, tail, parent=None, connect=False, roll=0.0):
    b = eb.new(name)
    b.head = Vector(head); b.tail = Vector(tail); b.roll = roll
    if parent:
        b.parent = eb[parent]; b.use_connect = connect
    return b

bone("hips", (0, 0, 0.50 * H), (0, 0, 0.60 * H))
bone("spine", (0, 0, 0.60 * H), (0, 0, 0.72 * H), "hips", True)
bone("chest", (0, 0, 0.72 * H), (0, 0, 0.82 * H), "spine", True)
bone("neck", (0, 0, 0.82 * H), (0, 0, 0.87 * H), "chest", True)
bone("head", (0, 0, 0.87 * H), (0, 0, 1.0 * H), "neck", True)
for side, hand in (("R", hand_r), ("L", hand_l)):
    sx = sh_x if side == "R" else -sh_x
    sh = Vector((sx, 0, 0.80 * H))
    wr = Vector((hand.x * 0.94, hand.y * 0.5, hand.z + 0.03 * H))
    el = (sh + wr) / 2 + Vector((0, 0.02 * H, 0))
    bone("shoulder." + side, (0, 0, 0.80 * H), sh, "chest")
    bone("upper_arm." + side, sh, el, "shoulder." + side, True)
    bone("forearm." + side, el, wr, "upper_arm." + side, True)
    bone("hand." + side, wr, Vector((hand.x, hand.y, hand.z - 0.03 * H)), "forearm." + side, True)
    hx = hip_x if side == "R" else -hip_x
    bone("thigh." + side, (hx, 0, 0.50 * H), (hx, -0.01 * H, 0.27 * H), "hips")
    bone("shin." + side, (hx, -0.01 * H, 0.27 * H), (hx, 0.0, 0.05 * H), "thigh." + side, True)
    bone("foot." + side, (hx, 0.0, 0.05 * H), (hx, -0.07 * H, 0.0), "shin." + side, True)
bpy.ops.object.mode_set(mode="OBJECT")

# ---- الأوزان ----
for o in bpy.context.scene.objects:
    o.select_set(False)
ob.select_set(True); rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.parent_set(type="ARMATURE_AUTO")
empty_groups = [g.name for g in ob.vertex_groups]
weighted = set()
for v in ob.data.vertices:
    for g in v.groups:
        if g.weight > 0.01:
            weighted.add(v.index); break
cover = len(weighted) / len(ob.data.vertices)
print("RIG heat coverage", round(cover, 3))
if cover < 0.9:
    print("RIG heat failed -> envelope")
    ob.parent = None
    for g in list(ob.vertex_groups):
        ob.vertex_groups.remove(g)
    for m in list(ob.modifiers):
        ob.modifiers.remove(m)
    ob.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active = rig
    bpy.ops.object.parent_set(type="ARMATURE_ENVELOPE")

# ---- إنزال الذراعين من وضعية A إلى جانب الجسم، ثم جعلها وضعية الراحة الجديدة ----
from mathutils import Matrix
ARM_DROP = math.radians(float(next((a.split("=")[1] for a in argv if a.startswith("--drop=")), "14")))
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="POSE")
for side, sgn in (("R", 1), ("L", -1)):
    p = rig.pose.bones["upper_arm." + side]
    h = p.head.copy()
    rot = Matrix.Translation(h) @ Matrix.Rotation(sgn * ARM_DROP, 4, "Y") @ Matrix.Translation(-h)
    p.matrix = rot @ p.matrix
    bpy.context.view_layer.update()
bpy.ops.object.mode_set(mode="OBJECT")
bpy.context.view_layer.objects.active = ob
mod = [m for m in ob.modifiers if m.type == "ARMATURE"][0]
bpy.ops.object.modifier_apply(modifier=mod.name)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="POSE")
bpy.ops.pose.select_all(action="SELECT")
bpy.ops.pose.armature_apply(selected=False)
bpy.ops.object.mode_set(mode="OBJECT")
m = ob.modifiers.new("Armature", "ARMATURE"); m.object = rig

# ---- الحركات ----
FPS = 24
bpy.context.scene.render.fps = FPS
pb = rig.pose.bones
for p in pb:
    p.rotation_mode = "XYZ"
rest_hips = pb["hips"].location.copy()

def clear():
    for p in pb:
        p.rotation_euler = (0, 0, 0); p.location = (0, 0, 0)

def key_all(f):
    for p in pb:
        p.keyframe_insert("rotation_euler", frame=f)
    pb["hips"].keyframe_insert("location", frame=f)

def make_action(name, frames, pose_fn):
    act = bpy.data.actions.new(name)
    rig.animation_data_create()
    rig.animation_data.action = act
    for f in range(frames + 1):
        clear()
        pose_fn(f / frames * 2 * math.pi)
        key_all(f)
    track = rig.animation_data.nla_tracks.new(); track.name = name
    st = track.strips.new(name, 1, act); st.name = name
    rig.animation_data.action = None
    return act

R = math.radians

def gait(t, amp_leg, amp_knee, amp_arm, bob, lean):
    sw = math.sin(t)
    # الفخذ يتأرجح للأمام/الخلف حول محور X. الإشارة: أمام = -Y في بلندر
    pb["thigh.R"].rotation_euler[0] = R(amp_leg) * sw
    pb["thigh.L"].rotation_euler[0] = -R(amp_leg) * sw
    pb["shin.R"].rotation_euler[0] = -R(amp_knee) * max(0.0, math.sin(t + 1.2))
    pb["shin.L"].rotation_euler[0] = -R(amp_knee) * max(0.0, math.sin(t + 1.2 + math.pi))
    pb["upper_arm.R"].rotation_euler[0] = -R(amp_arm) * sw
    pb["upper_arm.L"].rotation_euler[0] = R(amp_arm) * sw
    pb["forearm.R"].rotation_euler[0] = R(amp_arm * 0.6) * (0.5 + 0.5 * -sw)
    pb["forearm.L"].rotation_euler[0] = R(amp_arm * 0.6) * (0.5 + 0.5 * sw)
    pb["hips"].location = (0, abs(math.cos(t)) * bob * H, 0)  # محور Y للعظمة = لأعلى
    pb["spine"].rotation_euler[0] = R(lean)
    pb["chest"].rotation_euler[1] = R(4) * sw
    pb["head"].rotation_euler[0] = -R(lean * 0.6)

def idle(t):
    b = math.sin(t)
    pb["chest"].rotation_euler[0] = R(1.5) * b
    pb["head"].rotation_euler[0] = -R(1.0) * b
    pb["upper_arm.R"].rotation_euler[1] = R(1.5) * b
    pb["upper_arm.L"].rotation_euler[1] = -R(1.5) * b
    pb["hips"].location = (0, -0.004 * H * (0.5 + 0.5 * b), 0)

make_action("idle", 48, idle)
make_action("walk", 24, lambda t: gait(t, 24, 40, 20, 0.018, 3))
make_action("run", 16, lambda t: gait(t, 38, 70, 40, 0.035, 10))

bpy.context.scene.frame_start = 0; bpy.context.scene.frame_end = 48
for o in bpy.context.scene.objects:
    o.select_set(o in (ob, rig))
bpy.ops.export_scene.gltf(filepath=dst, use_selection=True, export_format="GLB",
                          export_animations=True, export_animation_mode="NLA_TRACKS",
                          export_skins=True, export_apply=False)
print("RIG done", dst)
