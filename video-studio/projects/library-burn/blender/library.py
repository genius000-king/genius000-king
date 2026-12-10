"""«ما تبقّى» / What Remains — the whole film as one deterministic Blender scene.

Set: a library hall 8 x 13 x 6 m. Shelves 4.6 m tall line both long walls; a tall arched window in the back wall
throws moonlight across the desk; an oil lamp on the desk is the only warm source (and, later, the ignition).
Every motion is keyframed from Python (no physics bake), so any frame range renders on its own.

Run (bpy venv):
  python library.py --out DIR [--stills 1,130,200,300,400,500,650] [--frames A-B] [--percent 50] [--samples 32]
"""
import math
import os
import random
import sys

FW = os.environ.get("STUDIO_FW", os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")))
sys.path.insert(0, os.path.join(FW, "tools", "blender"))
sys.path.insert(0, os.path.join(FW, "tools"))

import bpy  # noqa: E402
import bmesh  # noqa: E402  (must come after bpy)
from mathutils import Matrix, Vector  # noqa: E402
import polyhaven as ph  # noqa: E402
import studio_bpy as S  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
def arg(name, default):
    return type(default)(argv[argv.index(name) + 1]) if name in argv else default

OUT = arg("--out", "/tmp/library")
CACHE = os.environ.get("STUDIO_ASSET_CACHE", os.path.expanduser("~/.cache/studio_assets"))
os.makedirs(OUT, exist_ok=True)
FPS = 24
# shot table: (name, first frame, last frame)
SHOTS = [("S1_wide", 1, 96), ("S2_insert", 97, 168), ("S3_shelf", 169, 240), ("S4_burst", 241, 360),
         ("S5_lamp", 361, 432), ("S6_hero", 433, 576), ("S7_ash", 577, 720)]
END = SHOTS[-1][2]
rng = random.Random(7)

S.reset_scene()
S.setup_render("CYCLES", res=(1920, 1080), fps=FPS, samples=arg("--samples", 32), percent=arg("--percent", 50),
               look="AgX - Medium High Contrast", exposure=arg("--exposure", 0.8))
scene = bpy.context.scene
scene.frame_start, scene.frame_end = 1, END
cy = scene.cycles
cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces = 4, 2, 2
cy.transmission_bounces, cy.volume_bounces, cy.transparent_max_bounces = 4, 0, 8
cy.use_light_tree = True
cy.volume_step_rate = 4.0          # coarse volume steps: smoke/haze are soft, 4x faster
scene.render.use_persistent_data = True

# ------------------------------------------------------------------ materials
def box_projected(mat, scale):
    """Swap UV for object-space box projection: long boards get real wood scale instead of a stretched 0-1 UV."""
    nt = mat.node_tree
    coord = next(n for n in nt.nodes if n.type == "TEX_COORD")
    mp = next(n for n in nt.nodes if n.type == "MAPPING")
    nt.links.new(coord.outputs["Object"], mp.inputs["Vector"])
    mp.inputs["Scale"].default_value = (scale, scale, scale)
    for n in nt.nodes:
        if n.type == "TEX_IMAGE":
            n.projection, n.projection_blend = "BOX", 0.25
    return mat

wood = box_projected(S.pbr_from_maps("ShelfWood", ph.get_texture("dark_wood", CACHE, "2k"), rough_range=(0.45, 0.8)), 0.6)
floor_mat = box_projected(S.pbr_from_maps("Floor", ph.get_texture("dark_wooden_planks", CACHE, "2k"),
                                          rough_range=(0.35, 0.7)), 0.35)
plaster = box_projected(S.pbr_from_maps("Plaster", ph.get_texture("beige_wall_001", CACHE, "2k"),
                                        rough_range=(0.75, 0.95), normal_strength=0.4), 0.4)
S.tint(plaster, hue=0.5, saturation=0.8, value=0.55)          # aged, darker plaster: the books carry the colour
panel = box_projected(S.pbr_from_maps("Panel", ph.get_texture("dark_paneled_wood", CACHE, "2k"),
                                      rough_range=(0.4, 0.75)), 0.5)
brass = S.preset("Brass", "gold", base=(0.85, 0.62, 0.3), roughness=0.35)


def book_cover_material():
    """One material for every book. Object Info > Random picks a leather colour from a curated ramp and sets
    the gold bands' height, so 5,000 books share one shader and still differ (no two spines alike)."""
    m = bpy.data.materials.new("BookCover")
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    info = nt.nodes.new("ShaderNodeObjectInfo")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.interpolation = "CONSTANT"
    palette = [(0.20, 0.035, 0.03), (0.05, 0.09, 0.06), (0.04, 0.05, 0.11), (0.16, 0.08, 0.035),
               (0.02, 0.018, 0.016), (0.35, 0.22, 0.11), (0.28, 0.06, 0.04), (0.10, 0.12, 0.10),
               (0.42, 0.33, 0.22), (0.07, 0.035, 0.05)]
    while len(cr.elements) < len(palette):
        cr.elements.new(0.5)
    for i, (el, c) in enumerate(zip(cr.elements, palette)):
        el.position, el.color = i / len(palette), (*c, 1)
    nt.links.new(info.outputs["Random"], ramp.inputs["Fac"])
    # leather grain: noise into value + bump
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value, noise.inputs["Detail"].default_value = 180.0, 8.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.15
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], p.inputs["Normal"])
    # gold bands across the spine: two thin stripes in object Z, offset per book
    coord = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(coord.outputs["Object"], sep.inputs[0])
    off = nt.nodes.new("ShaderNodeMath"); off.operation = "MULTIPLY_ADD"
    off.inputs[1].default_value, off.inputs[2].default_value = 0.04, 0.0
    nt.links.new(info.outputs["Random"], off.inputs[0])
    zz = nt.nodes.new("ShaderNodeMath"); zz.operation = "ADD"
    nt.links.new(sep.outputs["Z"], zz.inputs[0]); nt.links.new(off.outputs[0], zz.inputs[1])
    wave = nt.nodes.new("ShaderNodeMath"); wave.operation = "PINGPONG"
    wave.inputs[1].default_value = 0.035
    nt.links.new(zz.outputs[0], wave.inputs[0])
    band = nt.nodes.new("ShaderNodeMath"); band.operation = "LESS_THAN"
    band.inputs[1].default_value = 0.0035
    nt.links.new(wave.outputs[0], band.inputs[0])
    hi = nt.nodes.new("ShaderNodeMath"); hi.operation = "GREATER_THAN"   # bands only on the upper spine
    hi.inputs[1].default_value = 0.13
    nt.links.new(sep.outputs["Z"], hi.inputs[0])
    gold = nt.nodes.new("ShaderNodeMath"); gold.operation = "MULTIPLY"
    nt.links.new(band.outputs[0], gold.inputs[0]); nt.links.new(hi.outputs[0], gold.inputs[1])
    mixc = nt.nodes.new("ShaderNodeMix"); mixc.data_type = "RGBA"
    nt.links.new(gold.outputs[0], mixc.inputs["Factor"])
    nt.links.new(ramp.outputs["Color"], mixc.inputs[6])
    mixc.inputs[7].default_value = (0.8, 0.55, 0.22, 1)
    nt.links.new(mixc.outputs[2], p.inputs["Base Color"])
    nt.links.new(gold.outputs[0], p.inputs["Metallic"])
    rr = nt.nodes.new("ShaderNodeMapRange")
    rr.inputs["To Min"].default_value, rr.inputs["To Max"].default_value = 0.42, 0.7
    nt.links.new(noise.outputs["Fac"], rr.inputs["Value"])
    nt.links.new(rr.outputs["Result"], p.inputs["Roughness"])
    return m

cover_mat = book_cover_material()
pages_mat = S.principled("PageEdges", base=(0.62, 0.55, 0.42), roughness=0.85, rough_variation=0.1, rough_scale=300)

# ------------------------------------------------------------------ room shell
X0, X1, Y0, Y1, H = -4.0, 4.0, -7.0, 6.0, 6.0
S.box("Floor", (X1 - X0, Y1 - Y0, 0.1), (0, (Y0 + Y1) / 2, -0.05), bevel=0.0, mat=floor_mat)
S.box("Ceiling", (X1 - X0, Y1 - Y0, 0.2), (0, (Y0 + Y1) / 2, H + 0.1), bevel=0.0, mat=plaster)
for i in range(7):                                     # ceiling beams: rhythm overhead in the low-angle shots
    S.box(f"Beam{i}", (X1 - X0, 0.28, 0.35), (0, Y0 + 1.0 + i * 1.9, H - 0.17), bevel=0.01, mat=wood)
S.box("WallL", (0.2, Y1 - Y0, H), (X0 - 0.1, (Y0 + Y1) / 2, H / 2), bevel=0.0, mat=plaster)
S.box("WallR", (0.2, Y1 - Y0, H), (X1 + 0.1, (Y0 + Y1) / 2, H / 2), bevel=0.0, mat=plaster)
S.box("WallFront", (X1 - X0, 0.2, H), (0, Y0 - 0.1, H / 2), bevel=0.0, mat=plaster)
back = S.box("WallBack", (X1 - X0, 0.3, H), (0, Y1 + 0.15, H / 2), bevel=0.0, mat=plaster)
S.box("Wainscot", (X1 - X0, 0.05, 1.1), (0, Y1 - 0.02, 0.55), bevel=0.004, mat=panel)

# tall arched window behind the desk (boolean: box + cylinder top), mullions and a deep sill
WIN_W, WIN_Z0, WIN_Z1 = 2.0, 1.4, 4.6
bpy.ops.mesh.primitive_cube_add(location=(0, Y1 + 0.15, (WIN_Z0 + WIN_Z1 - WIN_W / 2) / 2))
cut = bpy.context.active_object
cut.scale = (WIN_W / 2, 0.4, (WIN_Z1 - WIN_W / 2 - WIN_Z0) / 2)
bpy.ops.mesh.primitive_cylinder_add(radius=WIN_W / 2, depth=0.8, location=(0, Y1 + 0.15, WIN_Z1 - WIN_W / 2),
                                    rotation=(math.pi / 2, 0, 0), vertices=48)
arch = bpy.context.active_object
for c in (cut, arch):
    m = back.modifiers.new("Win", "BOOLEAN")
    m.object, m.operation = c, "DIFFERENCE"
    c.hide_render = c.hide_viewport = True
iron = S.principled("Iron", base=(0.03, 0.03, 0.03), roughness=0.45, metallic=0.8)
for x in (-0.5, 0.0, 0.5):
    S.box("Mullion", (0.04, 0.06, WIN_Z1 - WIN_Z0), (x, Y1 + 0.1, (WIN_Z0 + WIN_Z1) / 2), bevel=0.005, mat=iron)
for z in (2.2, 3.0, 3.8):
    S.box("Transom", (WIN_W, 0.06, 0.04), (0, Y1 + 0.1, z), bevel=0.005, mat=iron)
S.box("Sill", (WIN_W + 0.3, 0.45, 0.08), (0, Y1 - 0.05, WIN_Z0 - 0.04), bevel=0.01, mat=wood)

# ------------------------------------------------------------------ shelves + books
SHELF_Y0, SHELF_Y1, SHELF_D, ROWS, ROW_H, BASE_Z = -6.6, 4.4, 0.36, 8, 0.56, 0.18
book_meshes = []

def make_book_mesh(t, h, d, name):
    """Real book build (not a box): page block inset 4 mm from the fore-edge/top/bottom, covers 3 mm thick
    overhanging it, rounded spine. Local frame: X = thickness, Y = depth (spine at +Y), Z = height, origin bottom."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    def slab(cx, cy, cz, sx, sy, sz, mat_index):
        r = bmesh.ops.create_cube(bm, size=1.0)
        vs = r["verts"]
        bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=vs)
        bmesh.ops.translate(bm, vec=(cx, cy, cz), verts=vs)
        for f in {f for v in vs for f in v.link_faces}:
            f.material_index = mat_index
        return vs
    c, inset = 0.003, 0.004
    slab(-t / 2 + c / 2, 0, h / 2, c, d, h, 0)                         # back cover
    slab(t / 2 - c / 2, 0, h / 2, c, d, h, 0)                          # front cover
    slab(0, d / 2 - c / 2, h / 2, t, c, h, 0)                          # spine
    slab(0, -inset / 2, h / 2, t - 2 * c, d - c - inset, h - 2 * inset, 1)   # page block
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.bevel(bm, geom=[e for e in bm.edges], offset=0.0012, segments=2, affect="EDGES", clamp_overlap=True)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = False
    me.materials.append(cover_mat)
    me.materials.append(pages_mat)
    return me

for i in range(16):
    t = rng.choice([0.022, 0.028, 0.034, 0.04, 0.05, 0.062])
    h = rng.uniform(0.2, 0.34) if i % 4 else rng.uniform(0.36, 0.44)     # a few folios
    d = h * rng.uniform(0.62, 0.74)
    book_meshes.append((make_book_mesh(t, h, d, f"BookMesh{i}"), t, h, d))

books_coll = bpy.data.collections.new("ShelfBooks")
scene.collection.children.link(books_coll)
shelf_books = []   # dicts: obj, side, row, base matrix

def shelf_run(name, origin, yaw, length, n_bays, rows=ROWS):
    """A run of shelving built in LOCAL space (back panel at x=0, books face +X, run along +Y from 0 to length),
    then placed by a root empty at `origin` rotated by `yaw`. One function for every wall."""
    root = bpy.data.objects.new(name, None)
    scene.collection.objects.link(root)
    root.location, root.rotation_euler = origin, (0, 0, yaw)
    def part(o):
        o.parent = root
        return o
    xf, xc = SHELF_D, SHELF_D / 2
    top = BASE_Z + rows * ROW_H
    part(S.box(name + "Back", (0.03, length, top + 0.3), (0.015, length / 2, (top + 0.3) / 2), 0.0, wood))
    part(S.box(name + "Plinth", (SHELF_D + 0.04, length, BASE_Z), (xc, length / 2, BASE_Z / 2), 0.006, wood))
    part(S.box(name + "Crown", (SHELF_D + 0.12, length + 0.1, 0.16), (xc + 0.04, length / 2, top + 0.22), 0.02, wood))
    bay = length / n_bays
    for b in range(n_bays + 1):
        part(S.box(name + f"Up{b}", (SHELF_D + 0.03, 0.05, top + 0.12), (xc, b * bay, (top + 0.12) / 2), 0.008, wood))
    for r in range(rows + 1):
        z = BASE_Z + r * ROW_H
        part(S.box(name + f"Board{r}", (SHELF_D, length, 0.028), (xc, length / 2, z), 0.005, wood))
        part(S.box(name + f"Lip{r}", (0.02, length, 0.05), (xf - 0.01, length / 2, z + 0.01), 0.004, wood))
    out_dir = Vector((math.cos(yaw), math.sin(yaw), 0))          # world direction the spines face
    for r in range(rows):
        z = BASE_Z + r * ROW_H + 0.014
        for b in range(n_bays):
            y, y_end = b * bay + 0.035, (b + 1) * bay - 0.035
            while True:
                me, t, h, d = rng.choice(book_meshes)
                if h > ROW_H - 0.06:
                    continue
                if y + t > y_end:
                    break
                if rng.random() < 0.035:                         # gaps: shelves are used, not stocked
                    y += rng.uniform(0.04, 0.12)
                    continue
                o = bpy.data.objects.new("Book", me)
                books_coll.objects.link(o)
                o.parent = root
                lean = rng.uniform(0.12, 0.3) if (rng.random() < 0.04 and y + t + 0.05 < y_end) else 0.0
                x = xf - d / 2 - rng.uniform(0.0, 0.025)          # spine near the front edge, a little irregular
                # book local +Y (spine) -> run local +X : rotate -90 deg about Z; lean about the run's X axis
                o.matrix_parent_inverse = Matrix.Identity(4)
                o.matrix_basis = (Matrix.Translation((x, y + t / 2, z)) @ Matrix.Rotation(-lean, 4, "X")
                                  @ Matrix.Rotation(-math.pi / 2, 4, "Z"))
                shelf_books.append({"obj": o, "row": r, "t": t, "h": h, "d": d, "out": out_dir, "run": name})
                y += t + (lean * h * 0.9 if lean else rng.uniform(0.0, 0.004))
    return root

L_RUN = SHELF_Y1 - SHELF_Y0
shelf_run("RunL", (X0 + 0.02, SHELF_Y0, 0), 0.0, L_RUN, 6)                      # left wall, faces +X
shelf_run("RunR", (X1 - 0.02, SHELF_Y1, 0), math.pi, L_RUN, 6)                  # right wall, faces -X
side_w = (X1 - X0) / 2 - WIN_W / 2 - 0.35 - SHELF_D                             # back wall, either side of the window
shelf_run("RunBL", (X0 + SHELF_D + 0.02, Y1 - 0.02, 0), -math.pi / 2, side_w, 3)
shelf_run("RunBR", (WIN_W / 2 + 0.35, Y1 - 0.02, 0), -math.pi / 2, side_w, 3)
bpy.context.view_layer.update()
for sb in shelf_books:
    sb["m0"] = sb["obj"].matrix_world.copy()

# ------------------------------------------------------------------ desk, lamp, chair, ladder
def asset(aid, loc, rot=0.0, scale=1.0, res="1k"):
    root, objs = S.import_gltf(ph.get_model(aid, CACHE, res, "gltf"), loc, rot, scale, name=aid)
    S.drop_to_floor(root, objs, 0.0)
    return root

DESK = Vector((0.0, 4.3, 0.0))
desk = asset("wooden_table_02", tuple(DESK), rot=0)            # 1.13 x 0.71 x 0.80 m: a real desk
for o in S.group_objects(desk):
    if o.type == "MESH":
        for m in o.data.materials:
            S.tint(m, hue=0.5, saturation=0.7, value=0.75)   # the varnish read orange-new; age it
desk_meshes = [o for o in S.group_objects(desk) if o.type == "MESH"]
dmn, dmx = S.world_bbox(desk_meshes)
DESK_TOP = dmx.z
asset("gallinera_chair", (-0.85, 3.75, 0.0), rot=180 + 38)     # pushed aside: someone just got up
lamp = S.import_gltf(ph.get_model("vintage_oil_lamp", CACHE, "1k", "gltf"), name="lamp")[0]
lamp.scale = (0.48, 0.48, 0.48)                                 # asset is 0.80 m (floor lamp): desk lamp ~0.38 m
S.place_on_surface(lamp, desk_meshes, offset=(0.36, 0.14))
lamp_objs = [o for o in S.group_objects(lamp) if o.type == "MESH"]
# the glTF glass/flame use alpha blending (read as black in Cycles): real glass + an emissive flame instead
lamp_glass = S.principled("LampGlass", base=(0.95, 0.92, 0.85), roughness=0.04, transmission=1.0, ior=1.47,
                          rough_variation=0.0)
lamp_flame = S.principled("LampFlameMat", base=(0, 0, 0), emission=(1.0, 0.5, 0.14), emission_strength=60.0,
                          rough_variation=0.0)
flame_obj = None
for o in lamp_objs:
    if o.name.endswith("_glass"):
        S.assign(o, lamp_glass)
    elif o.name.endswith("_flame"):
        S.assign(o, lamp_flame)
        flame_obj = o
fmn, fmx = S.world_bbox([flame_obj])
LAMP = (fmn + fmx) / 2                                   # the light lives in the flame, not inside the ceramic
asset("wooden_ladder", (2.75, -1.0, 0.0), rot=90 + 12)

# open book on the desk: two curved page stacks + cover; one loose page that will turn (shot 2)
def printed_paper(name, width=0.16, height=0.23):
    """Aged paper with a printed text block: lines of 'words' (noise-gated bands) inside margins.
    Object coords: X across the page (0..width, either sign), Y down the page (-height/2..height/2)."""
    m = S.principled(name, base=(0.78, 0.72, 0.6), roughness=0.75, sss=0.05, rough_variation=0.05)
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    co = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(co.outputs["Object"], sep.inputs[0])
    ax = nt.nodes.new("ShaderNodeMath"); ax.operation = "ABSOLUTE"; nt.links.new(sep.outputs["X"], ax.inputs[0])
    def mathn(op, a, b=None, v=None):
        n = nt.nodes.new("ShaderNodeMath"); n.operation = op
        nt.links.new(a, n.inputs[0]) if not isinstance(a, (int, float)) else n.inputs[0].__setattr__("default_value", a)
        if b is not None:
            nt.links.new(b, n.inputs[1]) if not isinstance(b, (int, float)) else n.inputs[1].__setattr__("default_value", b)
        return n.outputs[0]
    inx = mathn("MULTIPLY", mathn("GREATER_THAN", ax.outputs[0], width * 0.13), mathn("LESS_THAN", ax.outputs[0], width * 0.88))
    iny = mathn("MULTIPLY", mathn("GREATER_THAN", sep.outputs["Y"], -height * 0.4), mathn("LESS_THAN", sep.outputs["Y"], height * 0.4))
    line = mathn("LESS_THAN", mathn("FRACT", mathn("MULTIPLY", sep.outputs["Y"], 1 / 0.0062)), 0.42)
    wn = nt.nodes.new("ShaderNodeTexNoise"); wn.inputs["Scale"].default_value = 1.0
    cmb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(mathn("MULTIPLY", ax.outputs[0], 260.0), cmb.inputs["X"])
    nt.links.new(mathn("FLOOR", mathn("MULTIPLY", sep.outputs["Y"], 1 / 0.0062)), cmb.inputs["Y"])
    nt.links.new(cmb.outputs[0], wn.inputs["Vector"])
    word = mathn("GREATER_THAN", wn.outputs["Fac"], 0.43)
    ink = mathn("MULTIPLY", mathn("MULTIPLY", mathn("MULTIPLY", inx, iny), line), word)
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    nt.links.new(mathn("MULTIPLY", ink, 0.82), mix.inputs["Factor"])
    mix.inputs[6].default_value = (0.78, 0.72, 0.6, 1)
    mix.inputs[7].default_value = (0.05, 0.035, 0.025, 1)
    nt.links.new(mix.outputs[2], p.inputs["Base Color"])
    return m

paper = printed_paper("Paper")
def page_stack(name, side):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    W, Dp, N = 0.16, 0.23, 24
    verts_top = []
    for i in range(N + 1):
        u = i / N
        x = side * u * W
        z = 0.018 * math.sin(u * math.pi * 0.9) + 0.012 * (1 - u) ** 3      # the gutter dips, pages rise
        verts_top.append((x, z))
    rows = []
    for yy in (-Dp / 2, Dp / 2):
        rows.append([bm.verts.new((x, yy, z)) for x, z in verts_top])
    for i in range(N):
        bm.faces.new((rows[0][i], rows[0][i + 1], rows[1][i + 1], rows[1][i]) if side > 0 else
                     (rows[0][i + 1], rows[0][i], rows[1][i], rows[1][i + 1]))
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    o.modifiers.new("Thick", "SOLIDIFY").thickness = 0.012
    me.materials.append(paper)
    return o

BOOK_C = Vector((-0.12, DESK.y - 0.05, DESK_TOP + 0.004))
for side in (-1, 1):
    ps = page_stack(f"OpenPages{side}", side)
    ps.location = BOOK_C + Vector((0, 0, 0.004))
    ps.rotation_euler[2] = math.radians(-8)
oxblood = S.principled("Oxblood", base=(0.16, 0.025, 0.02), roughness=0.55, rough_variation=0.15, rough_scale=200)
cover_o = S.box("OpenCover", (0.345, 0.25, 0.008), (0, 0, 0), bevel=0.003, mat=oxblood)
cover_o.location = BOOK_C + Vector((0, 0, -0.002))     # set explicitly: the op-time location came out offset
cover_o.rotation_euler = (0, 0, math.radians(-8))
print("COVER_AT", tuple(round(v, 3) for v in cover_o.location), "BOOK_C", tuple(round(v, 3) for v in BOOK_C))

# ------------------------------------------------------------------ light
world = scene.world or bpy.data.worlds.new("World")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.03, 0.045, 0.09, 1)
bg.inputs["Strength"].default_value = 1.0
moon = bpy.data.lights.new("Moon", "SUN")
moon.energy, moon.angle = arg("--moon", 4.0), math.radians(1.2)
moon.color = S.kelvin_rgb(9500)
moon_o = bpy.data.objects.new("Moon", moon)
scene.collection.objects.link(moon_o)
moon_o.rotation_euler = (Vector((0.25, -1.0, -0.62)).normalized()).to_track_quat("-Z", "Y").to_euler()
# sky outside the window: a dim blue card so the panes read as night sky, not black
sky = S.principled("NightSky", base=(0, 0, 0), roughness=1.0, emission=(0.05, 0.09, 0.2), emission_strength=1.5,
                   rough_variation=0.0)
S.plane("SkyCard", (8, 8), (0, Y1 + 2.5, 3.0), sky).rotation_euler[0] = math.pi / 2
lamp_light = S.point_light("LampFlame", tuple(LAMP), energy=arg("--lamp", 18.0), radius=0.012, kelvin=1850)
S.point_light("LampBounce", tuple(LAMP + Vector((0, 0, 0.5))), energy=6.0, radius=0.4, kelvin=2200)
# moon bounce: a big soft cool source over the hall so the shelves read in the dark (motivated by the window)
S.area_light("MoonFill", (0, 0.0, H - 0.3), target=(0, 0.0, 0), energy=arg("--fill", 260.0), size=6.0, size_y=10.0,
             kelvin=8500)
# candle sconces on the shelf uprights: warm pools along the books. Wind blows them out in shot 4.
candle_wax = S.principled("Wax", base=(0.85, 0.8, 0.68), roughness=0.5, sss=0.4, sss_radius=(1, 0.6, 0.3))
flame_mat = S.principled("CandleFlame", base=(0, 0, 0), emission=(1.0, 0.55, 0.18), emission_strength=40.0,
                         rough_variation=0.0)
sconces = []
for side in (-1, 1):
    xf = side * (X1 - 0.02 - SHELF_D) - side * 0.04
    for b in (1, 3, 5):
        y = SHELF_Y0 + b * (SHELF_Y1 - SHELF_Y0) / 6
        z = BASE_Z + 3 * ROW_H + 0.28
        S.box("SconceArm", (0.12, 0.025, 0.025), (xf - side * 0.04, y, z - 0.03), 0.004, brass)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.035, depth=0.012, location=(xf - side * 0.1, y, z - 0.012))
        S.assign(bpy.context.active_object, brass)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.012, depth=0.11, location=(xf - side * 0.1, y, z + 0.05))
        S.assign(bpy.context.active_object, candle_wax)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.006, location=(xf - side * 0.1, y, z + 0.118))
        fl = bpy.context.active_object
        fl.scale = (1, 1, 2.2)
        S.assign(fl, flame_mat)
        lt = S.point_light("Sconce", (xf - side * 0.12, y, z + 0.13), energy=arg("--sconce", 9.0), radius=0.02,
                           kelvin=1900)
        sconces.append((lt, fl))
if "--haze" in argv:
    S.volume_box(location=(0, (Y0 + Y1) / 2, H / 2), size=(7.9, 12.9, 5.9), density=arg("--haze", 0.008),
                 anisotropy=0.6)

# ------------------------------------------------------------------ cameras (one per shot, bound by markers)
def shot_camera(name, lens, loc, target, fstop=None, focus=None):
    cam = S.camera(name, lens=lens, location=loc, target=target, fstop=fstop,
                   focus=focus if focus is not None else (Vector(target) - Vector(loc)).length)
    return cam

cams = {
    "S1_wide": shot_camera("S1_wide", 24, (0.0, -6.2, 1.5), (0.0, 4.5, 1.9), fstop=8.0),
    "S2_insert": shot_camera("S2_insert", 50, tuple(BOOK_C + Vector((0.45, -0.55, 0.45))), tuple(BOOK_C + Vector((0, 0.02, 0.03))), fstop=2.8),
    "S3_shelf": shot_camera("S3_shelf", 85, (-1.2, -0.6, 1.55), (-3.7, 0.4, 1.45), fstop=2.0),
    "S4_burst": shot_camera("S4_burst", 20, (0.6, -4.8, 0.4), (0.0, 1.0, 2.8), fstop=8.0),
    "S5_lamp": shot_camera("S5_lamp", 65, tuple(LAMP + Vector((-0.7, -1.0, 0.15))), tuple(LAMP), fstop=2.2),
    "S6_hero": shot_camera("S6_hero", 28, (2.6, -3.6, 1.2), (0.0, 1.2, 2.4), fstop=5.6),
    "S7_ash": shot_camera("S7_ash", 40, tuple(BOOK_C + Vector((0.55, -1.6, 0.55))), tuple(BOOK_C + Vector((0.15, 0, 0.1))), fstop=2.8),
}
for name, f0, f1 in SHOTS:
    mk = scene.timeline_markers.new(name, frame=f0)
    mk.camera = cams[name]
scene.camera = cams["S1_wide"]

print("SET_REPORT", {"shelf_books": len(shelf_books), "desk_top": round(DESK_TOP, 3), "lamp": tuple(round(v, 2) for v in LAMP)},
      S.scene_report(), flush=True)

# ------------------------------------------------------------------ animation + fire (separate module)
if "--no-anim" not in argv:
    import importlib.util
    spec = importlib.util.spec_from_file_location("library_anim", os.path.join(os.path.dirname(__file__), "library_anim.py"))
    anim = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(anim)
    anim.build(globals())

# ------------------------------------------------------------------ render
def cam_for(frame):
    for name, f0, f1 in SHOTS:
        if f0 <= frame <= f1:
            return cams[name]

if "--probe" in argv:                      # render-cost experiment on one frame
    import time
    f = arg("--probe", 520)
    scene.camera = cam_for(f)
    for label, spp, mb, pct in (("1spp_mb", 1, True, 50), ("20spp_mb", 20, True, 50), ("20spp_nomb", 20, False, 50),
                                ("12spp_mb", 12, True, 50), ("20spp_mb_67", 20, True, 67)):
        cy.samples, scene.render.use_motion_blur, scene.render.resolution_percentage = spp, mb, pct
        t0 = time.time()
        S.render_still(os.path.join(OUT, f"probe_{label}.png"), frame=f)
        print("PROBE", label, round(time.time() - t0, 1), flush=True)
elif "--stills" in argv:
    import time
    for f in [int(v) for v in arg("--stills", "1").split(",")]:
        scene.camera = cam_for(f)
        t0 = time.time()
        S.render_still(os.path.join(OUT, f"still_{f:04d}.png"), frame=f)
        print("RENDER_TIME", f, round(time.time() - t0, 1), flush=True)
elif "--render-shots" in argv:              # final: per-shot samples, resumable, parallel-safe (placeholders)
    SPP = {"S1_wide": 16, "S2_insert": 16, "S3_shelf": 16, "S4_burst": 12, "S5_lamp": 12, "S6_hero": 10, "S7_ash": 14}
    want = arg("--render-shots", "all")
    scene.render.use_overwrite, scene.render.use_placeholder = False, True
    if "--threads" in argv:
        scene.render.threads_mode, scene.render.threads = "FIXED", arg("--threads", 2)
    order = SHOTS if "--reverse" not in argv else list(reversed(SHOTS))
    for name, f0, f1 in order:
        if want != "all" and name not in want.split(","):
            continue
        cy.samples = SPP[name]
        scene.camera = cams[name]
        S.render_frames(os.path.join(OUT, "frames"), f0, f1)
        print("SHOT_DONE", name, flush=True)
elif "--frames" in argv:
    a, b = [int(v) for v in arg("--frames", "1-720").split("-")]
    S.render_frames(os.path.join(OUT, "frames"), a, b)
if "--save" in argv:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "library.blend"))
print("DONE", flush=True)
