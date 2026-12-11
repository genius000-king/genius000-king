"""معاينة شخصية 3D بأسلوب بكسل: إضاءة مشعل دافئة وظل بارد، وحدود داكنة، ودقة منخفضة.

  blender -b -P render_char.py -- model.glb out_prefix [height_px]

يصوّر 4 اتجاهات بكاميرا مائلة من فوق (نفس زاوية الصورة المرجعية تقريباً)،
ثم يكبّر بالجار الأقرب كي تبقى البكسلات حادة.
"""
import math
import sys

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
src, out = argv[0], argv[1]
height_px = int(argv[2]) if len(argv) > 2 else 150

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
objs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
ob = objs[0]
bpy.context.view_layer.objects.active = ob

# تطبيع: القدمان على الأرض، الطول 1.75 م
bb = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
zmin = min(v.z for v in bb); zmax = max(v.z for v in bb)
cx = sum(v.x for v in bb) / 8; cy = sum(v.y for v in bb) / 8
s = 1.75 / (zmax - zmin)
ob.scale = [x * s for x in ob.scale]
ob.location = (ob.location.x - cx) * s, (ob.location.y - cy) * s, (ob.location.z - zmin) * s
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

# مادة: لون الرؤوس ← تظليل متدرج بخطوات (toon)
mat = bpy.data.materials.new("toon"); mat.use_nodes = True
nt = mat.node_tree; nt.nodes.clear()
attr = nt.nodes.new("ShaderNodeVertexColor")
bsdf = nt.nodes.new("ShaderNodeBsdfDiffuse")
s2r = nt.nodes.new("ShaderNodeShaderToRGB")
ramp = nt.nodes.new("ShaderNodeValToRGB")
ramp.color_ramp.interpolation = "CONSTANT"
ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (0.45, 0.42, 0.6, 1)
e = ramp.color_ramp.elements.new(0.12); e.color = (0.8, 0.75, 0.85, 1)
ramp.color_ramp.elements[1].position = 0.45; ramp.color_ramp.elements[1].color = (1.15, 1.0, 0.85, 1)
mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"
mul.inputs["Factor"].default_value = 1.0
emit = nt.nodes.new("ShaderNodeEmission")
outn = nt.nodes.new("ShaderNodeOutputMaterial")
nt.links.new(bsdf.outputs[0], s2r.inputs[0])
nt.links.new(s2r.outputs["Color"], ramp.inputs["Fac"])
nt.links.new(attr.outputs["Color"], mul.inputs["A"])
nt.links.new(ramp.outputs["Color"], mul.inputs["B"])
nt.links.new(mul.outputs["Result"], emit.inputs["Color"])
nt.links.new(emit.outputs[0], outn.inputs[0])
ob.data.materials.clear(); ob.data.materials.append(mat)

# حدود داكنة (قشرة مقلوبة)
outline = bpy.data.materials.new("outline"); outline.use_nodes = True
outline.use_backface_culling = True
on = outline.node_tree; on.nodes.clear()
oe = on.nodes.new("ShaderNodeEmission"); oe.inputs[0].default_value = (0.05, 0.03, 0.06, 1)
oo = on.nodes.new("ShaderNodeOutputMaterial"); on.links.new(oe.outputs[0], oo.inputs[0])
ob.data.materials.append(outline)
sol = ob.modifiers.new("outline", "SOLIDIFY")
sol.thickness = -0.012; sol.use_flip_normals = True; sol.material_offset = 1

# ضوء: مشعل دافئ من الأمام-اليمين، وسماء باردة
key = bpy.data.objects.new("key", bpy.data.lights.new("key", "POINT"))
key.data.energy = 900; key.data.color = (1.0, 0.68, 0.38); key.location = (1.2, -1.6, 2.0)
bpy.context.scene.collection.objects.link(key)
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.energy = 1.2; sun.data.color = (0.55, 0.6, 1.0); sun.rotation_euler = (math.radians(40), 0, math.radians(200))
bpy.context.scene.collection.objects.link(sun)

sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
sc.render.film_transparent = True
sc.view_settings.view_transform = "Standard"
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.type = "ORTHO"; cam.data.ortho_scale = 2.3
sc.collection.objects.link(cam); sc.camera = cam
px = int(height_px * 2.3 / 1.75 / 1.15)
sc.render.resolution_x = sc.render.resolution_y = px
sc.render.filter_size = 0.0

elev = math.radians(38)
for i, yaw in enumerate([0, 45, 90, 180]):
    a = math.radians(yaw)
    d = 6.0
    cam.location = (d * math.sin(a) * math.cos(elev), -d * math.cos(a) * math.cos(elev), 0.9 + d * math.sin(elev))
    direction = Vector((0, 0, 0.9)) - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = f"{out}_{i}.png"
    bpy.ops.render.render(write_still=True)
print("RENDER_OK", px)
