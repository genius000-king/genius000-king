import bpy, math, sys
out = sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
def mat(name, rgb, metal=0.0, rough=0.5):
    m = bpy.data.materials.new(name); m.diffuse_color = (*rgb, 1); m.metallic = metal; m.roughness = rough
    return m
wood = mat('wood', (0.09, 0.045, 0.025)); gold = mat('gold', (1.0, 0.72, 0.18), 0.15, 0.35)
blue = mat('lapis', (0.06, 0.14, 0.45)); stone = mat('stone', (0.35, 0.28, 0.2))
def box(loc, size, m, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(location=loc); o = bpy.context.object
    o.scale = (size[0]/2, size[1]/2, size[2]/2); bpy.ops.object.transform_apply(scale=True)
    if bevel:
        b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 2
    o.data.materials.append(m); return o
# floor slab
# chest body + lid
box((0,0,0.45),(1.6,1.0,0.8),wood,0.03)
box((0,0,0.92),(1.7,1.1,0.16),gold,0.03)
lid=box((0,0,1.12),(1.5,0.9,0.24),wood,0.02)
import bmesh
bm=bmesh.new(); bm.from_mesh(lid.data)
for v in bm.verts:
    if v.co.z>1.12+0.05: v.co.y*=0.35
bm.to_mesh(lid.data); bm.free()
box((0,0,1.25),(1.52,0.12,0.05),gold)
for i in range(9):
    x=-0.72+i*0.18
    box((x,-0.51,0.78),(0.12,0.03,0.1),blue if i%2 else gold)
# gold bands and corner feet
for x in (-0.55,0.0,0.55):
    box((x,0,0.45),(0.08,1.04,0.82),gold)
for x in (-0.75,0.75):
    for y in (-0.45,0.45):
        box((x,y,0.06),(0.18,0.18,0.12),gold)
# lapis panel with gold "eye" disc on front
box((0,-0.505,0.45),(0.9,0.02,0.45),blue)
bpy.ops.mesh.primitive_cylinder_add(radius=0.12, depth=0.03, location=(0,-0.53,0.45), rotation=(math.pi/2,0,0))
bpy.context.object.data.materials.append(gold)
# camera: orthographic 3/4 top-down
cam = bpy.data.cameras.new('cam'); cam.type = 'ORTHO'; cam.ortho_scale = 3.0
co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
co.location = (0, -6, 6.2); co.rotation_euler = (math.radians(46), 0, 0)
# warm key light (torch) for shading
ld = bpy.data.lights.new('torch','POINT'); ld.energy = 1400; ld.color = (1.0,0.7,0.4)
lo = bpy.data.objects.new('torch', ld); lo.location = (-2.2,-1.6,2.4); sc.collection.objects.link(lo)
fd = bpy.data.lights.new('fill','SUN'); fd.energy = 0.25; fd.color=(0.4,0.5,1.0)
fo = bpy.data.objects.new('fill', fd); fo.rotation_euler=(math.radians(50),0,math.radians(140)); sc.collection.objects.link(fo)
world = bpy.data.worlds.new('w'); world.color = (0.01,0.01,0.02); sc.world = world
sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.cycles.device='CPU'
sc.render.film_transparent = True
sc.render.resolution_x = sc.render.resolution_y = 768
# use material colors in cycles: build simple principled nodes
for m in bpy.data.materials:
    m.use_nodes = True; p = m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value = m.diffuse_color; p.inputs['Metallic'].default_value = m.metallic; p.inputs['Roughness'].default_value = m.roughness
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
