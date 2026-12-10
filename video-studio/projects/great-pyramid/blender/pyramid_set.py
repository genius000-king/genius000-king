"""Great Pyramid set: plateau, Khufu (203 stepped courses, split E/W into 7 tiers, carved interior), bedrock
diorama, Khafre + Menkaure, scale figures, materials (certainty legend), sky + sun.
Units: metres. x = east, y = north, z = up. Origin = centre of Khufu's base.
Passages are placed ON the meridian plane x = 0 (in reality ~7 m east): standard cutaway simplification."""
import bpy, bmesh, math, sys
from mathutils import Vector, Matrix
sys.path.insert(0, "/home/user/genius000-king/video-studio/tools/blender")
import studio_bpy as sb

BASE_HALF = 115.15          # 230.3 m base
H_ORIG = 146.6
N_COURSES = 203
H_COURSE = 138.5 / N_COURSES  # today's truncated top at 138.5 m
SLOPE = math.atan(H_ORIG / BASE_HALF)          # 51.84 deg
TIER_Z = [0.0, 12.0, 24.0, 36.0, 54.0, 80.0, 110.0, 138.6]
EGYPT_BLUE = (0.010, 0.09, 0.62)   # linear; Egyptian blue (cuprorivaite) leans to a clean cobalt
AMBER = (1.0, 0.42, 0.06)


def half(z):
    return BASE_HALF * (1.0 - z / H_ORIG)


def face_y(z):                      # north face position at height z (casing line)
    return half(z)


# ------------------------------------------------------------------ materials
def node(nt, t, loc=(0, 0), **kw):
    n = nt.nodes.new(t); n.location = loc
    for k, v in kw.items():
        setattr(n, k, v)
    return n



TEX = "/home/user/genius000-king/video-studio/projects/great-pyramid/assets/tex"


def img_box(nt, path, vec, loc, noncolor=False, blend=0.25):
    im = nt.nodes.new("ShaderNodeTexImage"); im.location = loc
    im.image = bpy.data.images.load(path, check_existing=True)
    if noncolor:
        im.image.colorspace_settings.name = "Non-Color"
    im.projection = "BOX"; im.projection_blend = blend
    nt.links.new(vec, im.inputs["Vector"])
    return im


def tex(name, kind):
    return f"{TEX}/{name}/{name}/{name}_{kind}_2k.jpg"


def haze_compositor(color=(0.86, 0.72, 0.56), amount=0.24, start=200.0, depth=5000.0):
    """Atmospheric perspective from the mist pass (cheap: no volume)."""
    s = bpy.context.scene
    bpy.context.view_layer.use_pass_mist = True
    w = s.world; w.mist_settings.start = start; w.mist_settings.depth = depth; w.mist_settings.falloff = "QUADRATIC"
    ng = bpy.data.node_groups.new("Haze", "CompositorNodeTree")
    ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    rl = ng.nodes.new("CompositorNodeRLayers")
    mul = ng.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = amount
    mix = ng.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs[7].default_value = (*color, 1.0)
    out = ng.nodes.new("NodeGroupOutput")
    ng.links.new(rl.outputs["Mist"], mul.inputs[0]); ng.links.new(mul.outputs[0], mix.inputs[0])
    ng.links.new(rl.outputs["Image"], mix.inputs[6]); ng.links.new(mix.outputs[2], out.inputs[0])
    s.compositing_node_group = ng
    return mul


def mat_limestone(name="Limestone", tint=(1.0, 1.0, 1.0), row=None, brick_w=1.45, joints=True, scale=0.45):
    """Giza core masonry: eroded sandstone-like surface (CC0 scan), irregular joints by course, per-block tone."""
    row = row or H_COURSE
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; L = nt.links; bsdf = nt.nodes["Principled BSDF"]
    tc = node(nt, "ShaderNodeTexCoord", (-1600, 0))
    mp = node(nt, "ShaderNodeMapping", (-1400, 300)); mp.inputs["Scale"].default_value = (scale, scale, scale)
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    dif = img_box(nt, tex("old_sandstone_02", "diff"), mp.outputs[0], (-1100, 400))
    if not joints:
        mp.inputs["Location"].default_value = (0.37, 0.61, 0.0)
    nor = img_box(nt, tex("old_sandstone_02", "nor_gl"), mp.outputs[0], (-1100, 100), noncolor=True)
    nmap = node(nt, "ShaderNodeNormalMap", (-800, 100)); nmap.inputs["Strength"].default_value = 1.4
    L.new(nor.outputs["Color"], nmap.inputs["Color"])
    col = dif.outputs["Color"]; nrm = nmap.outputs["Normal"]
    if joints:
        sep = node(nt, "ShaderNodeSeparateXYZ", (-1400, -300)); L.new(tc.outputs["Object"], sep.inputs[0])
        add = node(nt, "ShaderNodeMath", (-1250, -300), operation="ADD"); L.new(sep.outputs[0], add.inputs[0]); L.new(sep.outputs[1], add.inputs[1])
        wob = node(nt, "ShaderNodeTexNoise", (-1250, -550)); wob.inputs["Scale"].default_value = 0.9; wob.inputs["Detail"].default_value = 3
        L.new(tc.outputs["Object"], wob.inputs["Vector"])
        wsub = node(nt, "ShaderNodeMath", (-1050, -550), operation="MULTIPLY_ADD"); wsub.inputs[1].default_value = 0.35; wsub.inputs[2].default_value = -0.175
        L.new(wob.outputs["Fac"], wsub.inputs[0])
        addw = node(nt, "ShaderNodeMath", (-900, -400), operation="ADD"); L.new(add.outputs[0], addw.inputs[0]); L.new(wsub.outputs[0], addw.inputs[1])
        comb = node(nt, "ShaderNodeCombineXYZ", (-750, -300)); L.new(addw.outputs[0], comb.inputs[0]); L.new(sep.outputs[2], comb.inputs[1])
        br = node(nt, "ShaderNodeTexBrick", (-550, -300), offset=0.5, offset_frequency=1, squash=1.0, squash_frequency=1)
        for k, v in (("Scale", 1.0), ("Mortar Size", 0.05), ("Mortar Smooth", 0.85), ("Bias", 0.0), ("Brick Width", brick_w), ("Row Height", row)):
            br.inputs[k].default_value = v
        br.inputs["Color1"].default_value = (0.80, 0.74, 0.66, 1); br.inputs["Color2"].default_value = (1.05, 0.98, 0.90, 1)
        br.inputs["Mortar"].default_value = (0.42, 0.35, 0.27, 1)
        L.new(comb.outputs[0], br.inputs["Vector"])
        mul = node(nt, "ShaderNodeMix", (-300, 300), data_type="RGBA", blend_type="MULTIPLY"); mul.inputs[0].default_value = 1.0
        L.new(col, mul.inputs[6]); L.new(br.outputs["Color"], mul.inputs[7]); col = mul.outputs[2]
        inv = node(nt, "ShaderNodeMath", (-300, -300), operation="SUBTRACT"); inv.inputs[0].default_value = 1.0
        L.new(br.outputs["Fac"], inv.inputs[1])
        bp = node(nt, "ShaderNodeBump", (-100, -100)); bp.inputs["Strength"].default_value = 0.8; bp.inputs["Distance"].default_value = 0.08
        L.new(inv.outputs[0], bp.inputs["Height"]); L.new(nrm, bp.inputs["Normal"]); nrm = bp.outputs["Normal"]
    big = node(nt, "ShaderNodeTexNoise", (-800, 600)); big.inputs["Scale"].default_value = 0.05; big.inputs["Detail"].default_value = 4
    L.new(tc.outputs["Object"], big.inputs["Vector"])
    ramp = node(nt, "ShaderNodeValToRGB", (-550, 600))
    ramp.color_ramp.elements[0].color = (0.78 * tint[0], 0.72 * tint[1], 0.64 * tint[2], 1)
    ramp.color_ramp.elements[1].color = (1.10 * tint[0], 1.03 * tint[1], 0.94 * tint[2], 1)
    L.new(big.outputs["Fac"], ramp.inputs[0])
    m2 = node(nt, "ShaderNodeMix", (-100, 400), data_type="RGBA", blend_type="MULTIPLY"); m2.inputs[0].default_value = 1.0
    L.new(col, m2.inputs[6]); L.new(ramp.outputs[0], m2.inputs[7])
    hs = node(nt, "ShaderNodeHueSaturation", (100, 400)); hs.inputs["Saturation"].default_value = 0.58; hs.inputs["Value"].default_value = 1.32
    L.new(m2.outputs[2], hs.inputs["Color"])
    L.new(hs.outputs["Color"], bsdf.inputs["Base Color"]); L.new(nrm, bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.92
    return m


def mat_bedrock():
    m = bpy.data.materials.new("Bedrock"); m.use_nodes = True
    nt = m.node_tree; L = nt.links; bsdf = nt.nodes["Principled BSDF"]
    tc = node(nt, "ShaderNodeTexCoord", (-1200, 0))
    mp = node(nt, "ShaderNodeMapping", (-1000, 0)); mp.inputs["Scale"].default_value = (0.035, 0.035, 0.05)
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    dif = img_box(nt, tex("cliff_side", "diff"), mp.outputs[0], (-700, 200))
    nor = img_box(nt, tex("cliff_side", "nor_gl"), mp.outputs[0], (-700, -100), noncolor=True)
    nm = node(nt, "ShaderNodeNormalMap", (-400, -100)); nm.inputs["Strength"].default_value = 1.2
    L.new(nor.outputs["Color"], nm.inputs["Color"]); L.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    hs = node(nt, "ShaderNodeHueSaturation", (-400, 200)); hs.inputs["Saturation"].default_value = 0.55; hs.inputs["Value"].default_value = 0.62
    L.new(dif.outputs["Color"], hs.inputs["Color"]); L.new(hs.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.95
    return m


def mat_sand():
    m = bpy.data.materials.new("Sand"); m.use_nodes = True
    nt = m.node_tree; L = nt.links; bsdf = nt.nodes["Principled BSDF"]
    tc = node(nt, "ShaderNodeTexCoord", (-1200, 0))
    mp = node(nt, "ShaderNodeMapping", (-1000, 0)); mp.inputs["Scale"].default_value = (0.25, 0.25, 0.25)
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    dif = img_box(nt, tex("sandy_gravel_02", "diff"), mp.outputs[0], (-700, 200))
    nor = img_box(nt, tex("sandy_gravel_02", "nor_gl"), mp.outputs[0], (-700, -100), noncolor=True)
    nm = node(nt, "ShaderNodeNormalMap", (-400, -100)); nm.inputs["Strength"].default_value = 0.8
    L.new(nor.outputs["Color"], nm.inputs["Color"]); L.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    big = node(nt, "ShaderNodeTexNoise", (-700, 500)); big.inputs["Scale"].default_value = 0.0025; big.inputs["Detail"].default_value = 5
    L.new(tc.outputs["Object"], big.inputs["Vector"])
    ramp = node(nt, "ShaderNodeValToRGB", (-450, 500))
    ramp.color_ramp.elements[0].color = (1.05, 0.92, 0.76, 1); ramp.color_ramp.elements[1].color = (1.35, 1.20, 1.00, 1)
    L.new(big.outputs["Fac"], ramp.inputs[0])
    mx = node(nt, "ShaderNodeMix", (-200, 300), data_type="RGBA", blend_type="MULTIPLY"); mx.inputs[0].default_value = 1.0
    L.new(dif.outputs["Color"], mx.inputs[6]); L.new(ramp.outputs[0], mx.inputs[7])
    hs = node(nt, "ShaderNodeHueSaturation", (0, 300)); hs.inputs["Hue"].default_value = 0.53
    hs.inputs["Saturation"].default_value = 0.95; hs.inputs["Value"].default_value = 1.05
    L.new(mx.outputs[2], hs.inputs["Color"]); L.new(hs.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.97
    return m


def mat_granite():
    m = bpy.data.materials.new("Granite"); m.use_nodes = True
    nt = m.node_tree; L = nt.links; bsdf = nt.nodes["Principled BSDF"]
    tc = node(nt, "ShaderNodeTexCoord", (-900, 0))
    vo = node(nt, "ShaderNodeTexVoronoi", (-600, 0)); vo.inputs["Scale"].default_value = 18
    L.new(tc.outputs["Object"], vo.inputs["Vector"])
    ramp = node(nt, "ShaderNodeValToRGB", (-350, 0))
    e = ramp.color_ramp.elements
    e[0].color = (0.10, 0.07, 0.07, 1); e[1].color = (0.52, 0.30, 0.26, 1); e[1].position = 0.55
    e.new(0.8).color = (0.70, 0.55, 0.50, 1)
    L.new(vo.outputs["Distance"], ramp.inputs[0]); L.new(ramp.outputs[0], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.6
    return m


def mat_glow(name, color, strength_prop="glow", alpha=1.0, mult=2.2, dashed=False):
    """Emission driven by the object custom property (0..1) via an Attribute OBJECT node.
    visibility = clamp(glow * alpha); dashed=True cuts the surface into ~0.7 m dashes (hypothesis legend)."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; L = nt.links; nt.nodes.clear()
    out = node(nt, "ShaderNodeOutputMaterial", (600, 0))
    attr = node(nt, "ShaderNodeAttribute", (-600, 0), attribute_type="OBJECT", attribute_name=strength_prop)
    em = node(nt, "ShaderNodeEmission", (0, 100)); em.inputs["Color"].default_value = (*color, 1)
    mul = node(nt, "ShaderNodeMath", (-300, 100), operation="MULTIPLY"); mul.inputs[1].default_value = mult
    L.new(attr.outputs["Fac"], mul.inputs[0]); L.new(mul.outputs[0], em.inputs["Strength"])
    tr = node(nt, "ShaderNodeBsdfTransparent", (0, -100))
    mix = node(nt, "ShaderNodeMixShader", (300, 0))
    vis = node(nt, "ShaderNodeMath", (-300, -100), operation="MULTIPLY"); vis.inputs[1].default_value = alpha
    L.new(attr.outputs["Fac"], vis.inputs[0])
    v = vis.outputs[0]
    if dashed:
        geo = node(nt, "ShaderNodeNewGeometry", (-900, -300))
        sep = node(nt, "ShaderNodeSeparateXYZ", (-750, -300)); L.new(geo.outputs["Position"], sep.inputs[0])
        a1 = node(nt, "ShaderNodeMath", (-600, -300), operation="ADD"); L.new(sep.outputs[0], a1.inputs[0]); L.new(sep.outputs[1], a1.inputs[1])
        a2 = node(nt, "ShaderNodeMath", (-450, -300), operation="ADD"); L.new(a1.outputs[0], a2.inputs[0]); L.new(sep.outputs[2], a2.inputs[1])
        sn = node(nt, "ShaderNodeMath", (-300, -300), operation="SINE"); 
        sc = node(nt, "ShaderNodeMath", (-450, -450), operation="MULTIPLY"); sc.inputs[1].default_value = 4.5
        L.new(a2.outputs[0], sc.inputs[0]); L.new(sc.outputs[0], sn.inputs[0])
        gt = node(nt, "ShaderNodeMath", (-150, -300), operation="GREATER_THAN"); gt.inputs[1].default_value = -0.2
        L.new(sn.outputs[0], gt.inputs[0])
        dm = node(nt, "ShaderNodeMath", (-50, -200), operation="MULTIPLY"); L.new(v, dm.inputs[0]); L.new(gt.outputs[0], dm.inputs[1])
        v = dm.outputs[0]
    clamp = node(nt, "ShaderNodeClamp", (100, -100)); L.new(v, clamp.inputs[0])
    L.new(clamp.outputs[0], mix.inputs[0]); L.new(tr.outputs[0], mix.inputs[1]); L.new(em.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], out.inputs["Surface"])
    return m


def mat_clay(name="Clay", c=(0.86, 0.84, 0.80)):
    return sb.principled(name, base=c, roughness=0.6)


# ------------------------------------------------------------------ geometry
def link(o, coll=None):
    (coll or bpy.context.scene.collection).objects.link(o)
    return o


def stepped_half(name, k0, k1, side, inset=0.6, mat=None):
    """Stepped solid for courses k0..k1-1, one half: side=-1 -> x in [-a, 0], side=+1 -> x in [0, a].
    Outer skin = 3 open sides per loop; the cut (x = 0) is ONE planar ngon (no degenerate ledge quads)."""
    prof = []
    for k in range(k0, k1):
        a = half(k * H_COURSE) - inset - 0.25 * H_COURSE   # core step line sits inside the lost casing
        z0, z1 = k * H_COURSE, (k + 1) * H_COURSE
        if not prof or prof[-1][0] != a:
            prof.append((a, z0))
        prof.append((a, z1))
    bm = bmesh.new(); sx = float(side)
    loops = []
    for a, z in prof:
        pts = [(0.0, -a), (sx * a, -a), (sx * a, a), (0.0, a)]
        loops.append([bm.verts.new((x, y, z)) for x, y in pts])
    for i in range(len(loops) - 1):
        A, B = loops[i], loops[i + 1]
        for j in range(3):
            bm.faces.new((A[j], A[j + 1], B[j + 1], B[j]))
    bm.faces.new(loops[0]); bm.faces.new(loops[-1])
    section = [L[3] for L in loops] + [L[0] for L in reversed(loops)]
    bm.faces.new(section)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); link(o)
    if mat: me.materials.append(mat)
    return o


def oriented_box(name, center, size, pitch_deg=0.0, mat=None, coll=None):
    """Box size=(sx, sy_len, sz); pitch rotates about X (positive = tilts +Y end upward)."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); link(o, coll)
    o.scale = size; o.rotation_euler = (math.radians(pitch_deg), 0, 0); o.location = center
    if mat: me.materials.append(mat)
    return o


def passage(p0, p1, w, h):
    """Box whose floor centreline runs p0 -> p1 (N-S plane), cross-section w x h (h perpendicular).
    Returns (centre, size, pitch_deg) for oriented_box."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0; L = d.length
    dy, dz = (d.y, d.z) if d.y >= 0 else (-d.y, -d.z)
    th = math.atan2(dz, dy)
    up = Vector((0, -math.sin(th), math.cos(th)))
    return (p0 + p1) / 2 + up * (h / 2), (w, L, h), math.degrees(th)


def floor_frame(p0, p1):
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
    dy, dz = (d.y, d.z) if d.y >= 0 else (-d.y, -d.z)
    th = math.atan2(dz, dy)
    return (p0 + p1) / 2, Vector((0, -math.sin(th), math.cos(th))), math.degrees(th), d.length


# interior spaces: (name, kind, center, size, pitch, material-key, certainty)
def interior_spec():
    S = []
    sl = math.radians(26.52)
    ent = Vector((0, face_y(16.9) + 4.0, 16.9 + 4.0 * math.tan(sl)))
    d_end = Vector((0, 7.9, -29.95))
    S.append(("descending", "passage", ent, d_end, 1.05, 1.2))
    branch = Vector((0, 76.66, 4.32))
    asc_end = Vector((0, 41.34, 21.55))
    S.append(("ascending", "passage", branch, asc_end, 1.05, 1.2))
    S.append(("lower_horizontal", "passage", Vector((0, 7.9, -30.5)), Vector((0, -0.85, -30.5)), 0.9, 0.95))
    S.append(("queen_passage", "passage", Vector((0, 41.34, 21.5)), Vector((0, 2.6, 21.5)), 1.05, 1.17))
    S.append(("king_passage", "passage", Vector((0, -0.6, 42.1)), Vector((0, -8.4, 42.6)), 1.05, 1.12))
    return S


def build():
    scene = bpy.context.scene
    G = {"tiers_w": [], "tiers_e": [], "glows": {}, "ghosts": {}, "voids": [], "figures": []}
    M = G["mats"] = {"lime": mat_limestone(), "bed": mat_bedrock(), "sand": mat_sand(), "granite": mat_granite(),
                     "glow": mat_glow("GlowBlue", EGYPT_BLUE, alpha=0.2, mult=1.3), "glow_edge": mat_glow("GlowEdge", (0.05, 0.28, 1.0), mult=5.0),
                     "ghost": mat_glow("GhostAmber", AMBER, alpha=0.16, mult=1.0), "ghost_edge": mat_glow("GhostEdge", AMBER, mult=4.0, dashed=True),
                     "clay": mat_clay(c=(0.42, 0.24, 0.14)), "lime_other": mat_limestone("LimestoneOther", tint=(1.02, 0.98, 0.92), brick_w=1.6),
                     "block": mat_limestone("HeroStone", joints=False, scale=0.8),
                     "cut": mat_limestone("CutStone", tint=(1.06, 1.0, 0.92), joints=False, scale=0.3)}

    # ---------------- voids (carving cutters) in a hidden collection
    vc = bpy.data.collections.new("Voids"); scene.collection.children.link(vc)
    vc.hide_render = True
    gl = bpy.data.collections.new("Glows"); scene.collection.children.link(gl)
    spaces = []           # (name, center, size, pitch, certainty)
    for nm, kind, p0, p1, w, h in interior_spec():
        c, s, p = passage(p0, p1, w, h)
        spaces.append((nm, c, s, p, "known"))
    # Grand Gallery: 46.7 m rising 26 deg, height 8.6 m, corbelled (7 steps narrowing 2.06 -> 1.04 m)
    g0, g1 = Vector((0, 41.34, 21.55)), Vector((0, -0.63, 42.02))
    mid, up, th, glen = floor_frame(g0, g1)
    for i in range(7):
        w = 2.06 - i * (2.06 - 1.04) / 6.0
        hh = 8.6 / 7.0
        spaces.append((f"gallery_{i}", mid + up * (hh * (i + 0.5)), (w, glen, hh * 1.02), th, "known"))
    # chambers
    spaces.append(("subterranean", Vector((0, -5.0, -28.75)), (14.0, 8.3, 3.5), 0.0, "known"))
    spaces.append(("subterranean_pit", Vector((0.0, -6.5, -32.0)), (2.0, 2.0, 3.5), 0.0, "known"))
    spaces.append(("queen", Vector((0, 0.0, 23.9)), (5.75, 5.23, 4.7), 0.0, "known"))
    spaces.append(("antechamber", Vector((0, -5.8, 43.9)), (1.2, 2.9, 3.8), 0.0, "known"))
    spaces.append(("king", Vector((0, -11.0, 45.92)), (10.47, 5.23, 5.84), 0.0, "known"))
    zc = 48.84 + 1.3
    for i in range(5):                       # relieving compartments (5), separated by granite slabs
        hgt = 1.0 if i < 4 else 2.2
        spaces.append((f"relieving_{i}", Vector((0, -11.0, zc + hgt / 2)), (10.47, 5.23, hgt), 0.0, "known"))
        zc += hgt + 1.3
    # shafts (King's: north 32.6 deg, south 45 deg) as thin passages to the faces
    spaces.append(("shaft_kn", *passage((0, -8.4, 44.0), (0, 50.0, 44.0 + 58.4 * math.tan(math.radians(32.6))), 0.21, 0.21), "known"))
    spaces.append(("shaft_ks", *passage((0, -13.6, 44.0), (0, -50.5, 44.0 + 36.9), 0.21, 0.21), "known"))
    # detected-but-unexplored (ghost): Big Void (>=30 m, above the gallery), North Face Corridor (9 m)
    gv0, gv1 = g0 + Vector((0, -4.0, 18.0)), g1 + Vector((0, 4.0, 18.0))
    c, s, p = passage(gv0, gv1, 2.0, 6.0)
    spaces.append(("big_void", c, (2.0, 30.0, 6.0), p, "ghost"))
    spaces.append(("nfc", Vector((0, 90.0, 24.5)), (2.0, 9.0, 2.0), 0.0, "ghost"))

    for nm, c, s, p, cert in spaces:
        if not isinstance(s, tuple):
            s = tuple(s)
        if cert == "known":
            v = oriented_box("V_" + nm, c, s, p, coll=vc); G["voids"].append(v)
        # glow fill on the west half only (visible on the section face)
        gs = (max(0.06, s[0] / 2 - 0.06), s[1] - 0.08, s[2] - 0.08)
        gc = Vector(c) + Vector((-s[0] / 4 - 0.03, 0, 0))
        mat = M["glow"] if cert == "known" else M["ghost"]
        go = oriented_box(("G_" if cert == "known" else "H_") + nm, gc, gs, p, mat=mat, coll=gl)
        go.data.transform(Matrix.Diagonal((*gs, 1.0))); go.scale = (1, 1, 1)   # true-size mesh: even edge widths
        go["glow"] = 0.0
        go.visible_shadow = False
        go.data.materials.append(M["glow_edge"] if cert == "known" else M["ghost_edge"])
        (G["glows"] if cert == "known" else G["ghosts"])[nm] = go
        # light-line edges (slot 1) over a faint fill (slot 0); thickness in object space -> divide by scale
        if nm.startswith("gallery_") and nm not in ("gallery_0", "gallery_6"):
            continue                          # corbel steps: fill only, outline on the outer/top course (less stripe noise)
        wf = go.modifiers.new("edges", "WIREFRAME"); wf.use_replace = False; wf.material_offset = 1
        wf.thickness = 0.04 if min(gs) < 1.5 else 0.08

    # ---------------- Khufu tiers, carved
    def mark_cut(o, mat):
        """Faces on the section plane x = 0 get a joint-less 'sawn' stone: a cutaway reads as solid, not as graph paper."""
        o.data.materials.append(mat); idx = len(o.data.materials) - 1
        for poly in o.data.polygons:
            if abs(poly.normal.x) > 0.99 and abs(poly.center.x) < 0.02:
                poly.material_index = idx

    def carve(o):
        mod = o.modifiers.new("carve", "BOOLEAN"); mod.operation = "DIFFERENCE"
        mod.operand_type = "COLLECTION"; mod.collection = vc; mod.solver = "EXACT"
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.modifier_apply(modifier=mod.name)

    for t in range(len(TIER_Z) - 1):
        k0 = int(round(TIER_Z[t] / H_COURSE)); k1 = min(N_COURSES, int(round(TIER_Z[t + 1] / H_COURSE)))
        for side, lst in ((-1, G["tiers_w"]), (1, G["tiers_e"])):
            o = stepped_half(f"Khufu_{'W' if side < 0 else 'E'}{t}", k0, k1, side, mat=M["lime"])
            carve(o); mark_cut(o, M["cut"]); lst.append(o)
    # granite chamber lining: granite blocks in the section around the King's chamber (visible on the cut)
    gr = oriented_box("KingGranite", Vector((-2.7975, -11.0, 53.0)), (5.605, 7.6, 21.0), 0.0, mat=M["granite"])
    m = gr.modifiers.new("carve", "BOOLEAN"); m.operation = "DIFFERENCE"; m.operand_type = "COLLECTION"; m.collection = vc; m.solver = "EXACT"
    bpy.context.view_layer.objects.active = gr; bpy.ops.object.modifier_apply(modifier=m.name)
    # keep granite flush inside the west half (it replaces limestone there)
    G["granite"] = gr
    # ghost cap (lost top 138.5 -> 146.6 m): wireframe pyramidion
    bm = bmesh.new(); a = half(138.5)
    vs = [bm.verts.new((x, y, 138.5)) for x, y in ((-a, -a), (a, -a), (a, a), (-a, a))]
    top = bm.verts.new((0, 0, H_ORIG))
    bm.faces.new(vs)
    for i in range(4):
        bm.faces.new((vs[i], vs[(i + 1) % 4], top))
    me = bpy.data.meshes.new("Cap"); bm.to_mesh(me); bm.free()
    cap = bpy.data.objects.new("GhostCap", me); link(cap); me.materials.append(M["ghost_edge"]); cap["glow"] = 0.0
    wf = cap.modifiers.new("edges", "WIREFRAME"); wf.thickness = 0.35; wf.use_replace = True
    G["cap"] = cap
    # entrance chevrons (two leaning slabs above the descending passage)
    for sx in (-1, 1):
        ch = oriented_box(f"Chevron{sx}", Vector((sx * 1.2, face_y(22.0) - 2.5, 22.0)), (2.6, 3.0, 0.9), 0.0, mat=M["lime"])
        ch.rotation_euler = (math.radians(-38), math.radians(sx * 40), 0)
        ch.parent = G["tiers_w" if sx < 0 else "tiers_e"][1]

    # ---------------- bedrock diorama under Khufu (two halves) + plateau with a hole
    R = 230.0
    for side in (-1, 1):
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
        me = bpy.data.meshes.new("bed"); bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new(f"Bedrock_{'W' if side < 0 else 'E'}", me); link(o)
        o.scale = (R, 2 * R, 45.0); o.location = (side * R / 2, 0, -22.5)
        bpy.context.view_layer.objects.active = o; o.select_set(True)
        bpy.ops.object.transform_apply(location=True, scale=True); o.select_set(False)
        me.materials.append(M["bed"]); me.materials.append(M["sand"])
        # top face gets sand
        for poly in me.polygons:
            if poly.normal.z > 0.9:
                poly.material_index = 1
        carve(o)
        G["bed_w" if side < 0 else "bed_e"] = o
    # plateau: large plane with a square hole matching the diorama
    bm = bmesh.new(); F = 6000.0
    outer = [bm.verts.new((x, y, 0)) for x, y in ((-F, -F), (F, -F), (F, F), (-F, F))]
    inner = [bm.verts.new((x, y, 0)) for x, y in ((-R, -R), (R, -R), (R, R), (-R, R))]
    for i in range(4):
        bm.faces.new((outer[i], outer[(i + 1) % 4], inner[(i + 1) % 4], inner[i]))
    me = bpy.data.meshes.new("Plateau"); bm.to_mesh(me); bm.free()
    pl = bpy.data.objects.new("Plateau", me); link(pl); me.materials.append(M["sand"])
    G["plateau"] = pl
    pit = oriented_box("PitFloor", Vector((0, 0, -46.0)), (2 * R + 2, 2 * R + 2, 1.0), 0.0, mat=M["bed"])

    # ---------------- Khafre + Menkaure (simplified stepped solids; Khafre keeps its top casing)
    def other(name, cx, cy, base_half, height, courses, cased_top=0.0):
        bm = bmesh.new(); hc = height / courses; loops = []
        for k in range(courses):
            a = base_half * (1 - k * hc / height) - 0.5
            for z in (k * hc, (k + 1) * hc):
                loops.append([bm.verts.new((cx + x, cy + y, z)) for x, y in ((-a, -a), (a, -a), (a, a), (-a, a))])
        for i in range(len(loops) - 1):
            A, B = loops[i], loops[i + 1]
            for j in range(4):
                bm.faces.new((A[j], A[(j + 1) % 4], B[(j + 1) % 4], B[j]))
        top = bm.verts.new((cx, cy, height + 2.0)); A = loops[-1]
        for j in range(4):
            bm.faces.new((A[j], A[(j + 1) % 4], top))
        bm.faces.new(list(reversed(loops[0])))
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new(name, me); link(o); me.materials.append(M["lime_other"])
        if cased_top:
            bm = bmesh.new(); z0 = height - cased_top; a = base_half * (1 - z0 / height) + 0.3
            vs = [bm.verts.new((cx + x, cy + y, z0)) for x, y in ((-a, -a), (a, -a), (a, a), (-a, a))]
            t = bm.verts.new((cx, cy, height + 2.0))
            for i in range(4):
                bm.faces.new((vs[i], vs[(i + 1) % 4], t))
            me2 = bpy.data.meshes.new(name + "_cap"); bm.to_mesh(me2); bm.free()
            c = bpy.data.objects.new(name + "_cap", me2); link(c)
            c.data.materials.append(sb.principled("Casing", base=(0.78, 0.70, 0.56), roughness=0.75))
        return o
    G["khafre"] = other("Khafre", -330.0, -400.0, 107.65, 136.4, 120, cased_top=24.0)
    G["menkaure"] = other("Menkaure", -560.0, -830.0, 51.7, 65.0, 60)

    # ---------------- scale figures (architectural clay mannequins, 1.75 m)
    def figure(name, loc, rot=0.0):
        """Architectural scale figure, 1.75 m: smooth clay mannequin (no faces, no clothes)."""
        body = bpy.data.objects.new(name, None); link(body); body.location = loc; body.rotation_euler = (0, 0, math.radians(rot))
        def part(nm, kind, size, z, x=0.0, tilt=0.0):
            bm = bmesh.new()
            if kind == "sphere":
                bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=0.5)
            else:
                bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=0.5, radius2=0.5, depth=1.0)
            me = bpy.data.meshes.new(nm); bm.to_mesh(me); bm.free()
            for poly in me.polygons: poly.use_smooth = True
            o = bpy.data.objects.new(f"{name}_{nm}", me); link(o); me.materials.append(M["clay"])
            o.scale = size; o.location = (x, 0, z); o.rotation_euler = (0, math.radians(tilt), 0); o.parent = body
            if kind != "sphere":
                bev = o.modifiers.new("b", "BEVEL"); bev.width = 0.08; bev.segments = 2; bev.limit_method = "ANGLE"
                sd = o.modifiers.new("s", "SUBSURF"); sd.levels = sd.render_levels = 2
            return o
        part("legL", "cyl", (0.13, 0.15, 0.86), 0.45, x=-0.08)
        part("legR", "cyl", (0.13, 0.15, 0.86), 0.45, x=0.08)
        part("torso", "cyl", (0.36, 0.22, 0.58), 1.16)
        part("armL", "cyl", (0.09, 0.09, 0.62), 1.12, x=-0.23, tilt=4)
        part("armR", "cyl", (0.09, 0.09, 0.62), 1.12, x=0.23, tilt=-4)
        part("neck", "cyl", (0.09, 0.09, 0.12), 1.49)
        part("head", "sphere", (0.2, 0.22, 0.24), 1.62)
        G["figures"].append(body)
        return body
    G["hero_figure"] = figure("HeroFigure", (163.0, 152.0, 0.0), rot=200)
    for i, (x, y) in enumerate(((20, 128), (26, 131), (-40, 125), (-44, 127.5), (90, 124))):
        figure(f"Fig{i}", (x, y, 0.0), rot=30 * i)

    # ---------------- hero block (S2) + dust
    hb = oriented_box("HeroBlock", Vector((160.6, 150.3, 0.5)), (1.25, 1.05, 1.0), 0.0, mat=M["block"])
    bev = hb.modifiers.new("b", "BEVEL"); bev.width = 0.04; bev.segments = 3
    G["hero_block"] = hb

    for f in G["figures"][1:]:                # east-side figures ride the east bedrock drawer
        if f.location.x > 0:
            f.parent = G["bed_e"]
    for o in vc.objects:
        o.hide_viewport = True
    # ---------------- light
    sky, sun = sb.world_sky(sun_elevation=14.0, sun_rotation=-28.0, strength=0.14, sun_lamp_strength=4.8, sun_angle=0.55)
    sun.data.color = sb.kelvin_rgb(4300)
    G["sun"], G["sky"] = sun, sky
    G["haze"] = haze_compositor()
    return G
