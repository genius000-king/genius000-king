"""Environments and effects: SLC-41 pad, engine plumes, exhaust clouds, Mars terrain + sky, entry plasma, dust."""
import math, random
import bpy
from mathutils import Vector, noise
import lib as L
from lib import M, node

PH = L.ASSETS + "/ph"


# ------------------------------------------------------------------ engine plume
def plume_mat(name, core=(1.0, 0.75, 0.35), edge=(1.0, 0.35, 0.08), strength=40.0, length=20.0, flicker=True,
              soot=0.0):
    """Emission along a cone: hottest at the nozzle (local z = 0) fading down the plume (z negative), soft edges
    from the view angle, turbulent 4D noise animated by frame. Strength is keyed per shot via the 'pstr' value."""
    m = bpy.data.materials.new(name); nt = L._p(m); nt.nodes.remove(nt.nodes["Principled BSDF"])
    out = nt.nodes["Material Output"]
    tc = node(nt, "ShaderNodeTexCoord", -1400, 0)
    sep = node(nt, "ShaderNodeSeparateXYZ", -1200, 200); nt.links.new(tc.outputs["Object"], sep.inputs[0])
    ax = node(nt, "ShaderNodeMapRange", -1000, 200)
    ax.inputs["From Min"].default_value = 0.0; ax.inputs["From Max"].default_value = -length
    nt.links.new(sep.outputs["Z"], ax.inputs["Value"])       # 0 at nozzle -> 1 at the tail
    fall = node(nt, "ShaderNodeFloatCurve", -800, 200)
    c = fall.mapping.curves[0]; c.points[0].location = (0, 1); c.points[1].location = (1, 0)
    c.points.new(0.25, 0.55); fall.mapping.update()
    nt.links.new(ax.outputs["Result"], fall.inputs["Value"])
    lw = node(nt, "ShaderNodeLayerWeight", -1000, -100, Blend=0.35)
    inv = node(nt, "ShaderNodeMath", -800, -100, _operation="SUBTRACT"); inv.inputs[0].default_value = 1.0
    nt.links.new(lw.outputs["Facing"], inv.inputs[1])
    pw = node(nt, "ShaderNodeMath", -650, -100, _operation="POWER"); pw.inputs[1].default_value = 1.6
    nt.links.new(inv.outputs[0], pw.inputs[0])
    nz = node(nt, "ShaderNodeTexNoise", -900, -350, Scale=0.9, Detail=5.0, Roughness=0.6, _noise_dimensions="4D")
    mp = node(nt, "ShaderNodeMapping", -1100, -350); mp.inputs["Scale"].default_value = (1.0, 1.0, 0.25)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    if flicker:
        L.frame_driver(nz.inputs["W"], "frame*0.35")
    nr = node(nt, "ShaderNodeMapRange", -700, -350)
    nr.inputs["From Min"].default_value = 0.3; nr.inputs["From Max"].default_value = 0.7
    nr.inputs["To Min"].default_value = 0.45; nr.inputs["To Max"].default_value = 1.25
    nt.links.new(nz.outputs["Fac"], nr.inputs["Value"])
    a = node(nt, "ShaderNodeMath", -450, 100, _operation="MULTIPLY"); nt.links.new(fall.outputs[0], a.inputs[0]); nt.links.new(pw.outputs[0], a.inputs[1])
    b = node(nt, "ShaderNodeMath", -300, 100, _operation="MULTIPLY"); nt.links.new(a.outputs[0], b.inputs[0]); nt.links.new(nr.outputs["Result"], b.inputs[1])
    st = node(nt, "ShaderNodeValue", -450, -550); st.outputs[0].default_value = strength; st.label = "pstr"; st.name = "pstr"
    s2 = node(nt, "ShaderNodeMath", -150, 100, _operation="MULTIPLY"); nt.links.new(b.outputs[0], s2.inputs[0]); nt.links.new(st.outputs[0], s2.inputs[1])
    col = node(nt, "ShaderNodeMix", -300, 400, _data_type="RGBA"); col.inputs[6].default_value = (*core, 1); col.inputs[7].default_value = (*edge, 1)
    nt.links.new(ax.outputs["Result"], col.inputs[0])
    em = node(nt, "ShaderNodeEmission", 50, 200); nt.links.new(col.outputs[2], em.inputs["Color"]); nt.links.new(s2.outputs[0], em.inputs["Strength"])
    tp = node(nt, "ShaderNodeBsdfTransparent", 50, -50)
    add = node(nt, "ShaderNodeAddShader", 250, 100); nt.links.new(em.outputs[0], add.inputs[0]); nt.links.new(tp.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], out.inputs["Surface"])
    return m


def plume(name, parent, loc, r0, r1, length, mat, rot=(0, 0, 0), segs=32):
    prof = []
    for i in range(11):
        t = i / 10
        r = r0 + (r1 - r0) * math.sqrt(t) if t > 0 else r0
        prof.append((r, -length * t))
    prof = prof[::-1]
    o = L.lathe(name, prof, segs, parent, cap_bottom=False, cap_top=False)
    o.location = loc; o.rotation_euler = rot
    L.set_mat(o, mat)
    o.visible_shadow = False; o.visible_diffuse = True; o.visible_glossy = True
    o["fx"] = True          # gas, not hardware (check_clearance.py ignores it)
    return o


def pstr(m):
    return m.node_tree.nodes["pstr"].outputs[0]


# ------------------------------------------------------------------ billowing exhaust / dust clouds
def cloud_mat(name, color=(0.85, 0.84, 0.82), alpha=1.0, emit=None, estr=0.0):
    """Billowing exhaust/dust: diffuse + soft subsurface so the lobes glow at their edges instead of reading as
    plaster, plus a fine noise bump for the small-scale cauliflower texture."""
    m = L.mat(name, color, rough=1.0, spec=0.05)
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Subsurface Weight"].default_value = 0.35
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.9, 0.8)
    b.inputs["Subsurface Scale"].default_value = 0.6
    b.inputs["Alpha"].default_value = alpha
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = estr
    tc = node(nt, "ShaderNodeTexCoord", -900, -400)
    nz = node(nt, "ShaderNodeTexNoise", -700, -400, Scale=2.5, Detail=8.0, Roughness=0.62)
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    bp = node(nt, "ShaderNodeBump", -450, -400, Strength=0.45, Distance=0.4)
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def puff(name, parent, loc, r, mat, seed=0, detail=4):
    """Cauliflower cloud ball: icosphere + three displacement octaves scaled to the radius (lobes ~ r/2, r/5, r/12),
    so big and small puffs share the same shape language and nothing aliases into facets."""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=detail, radius=r, location=(0, 0, 0))
    o = bpy.context.active_object; o.name = name
    if parent:
        o.parent = parent
    o.location = loc
    for k, (sz, st) in enumerate(((0.42, 0.52), (0.17, 0.2), (0.07, 0.06))):
        if detail < 4 and k == 2:
            break
        t = bpy.data.textures.new(f"{name}_t{k}", "CLOUDS"); t.noise_scale = sz * r; t.noise_depth = 2
        t.noise_basis = "ORIGINAL_PERLIN" if k else "BLENDER_ORIGINAL"
        d = o.modifiers.new(f"d{k}", "DISPLACE"); d.texture = t; d.strength = st * r; d.texture_coords = "LOCAL"
        d.mid_level = 0.5
    o.modifiers.new("smooth", "SMOOTH").factor = 0.4
    o.data.shade_smooth()
    L.set_mat(o, mat)
    o.rotation_euler = (seed * 1.3, seed * 0.7, seed * 2.1)
    o["fx"] = True
    return o


def cloud_bank(name, parent, centers, r_range, mat, grow, seed=1, detail=4):
    """grow: [(frame, scale_factor, outward_offset)] applied to every puff (scale + push away from the origin)."""
    rnd = random.Random(seed); objs = []
    for i, c in enumerate(centers):
        r = rnd.uniform(*r_range)
        o = puff(f"{name}{i}", parent, c, r, mat, seed=i + seed * 13, detail=detail)
        d = Vector(c).normalized() if Vector(c).length > 0 else Vector((0, 0, 1))
        jit = rnd.uniform(0.75, 1.25)
        for f, s, off in grow:
            o.scale = (s * jit,) * 3; o.keyframe_insert("scale", frame=f)
            o.location = Vector(c) + d * off * jit; o.keyframe_insert("location", frame=f)
        objs.append(o)
    return objs


# ------------------------------------------------------------------ SLC-41 launch complex
def lattice_tower(name, parent, base, w, h, mat, levels=None, bay=3.0, rnd_w=0.18):
    """Steel lattice: 4 legs, horizontal girts every `bay`, X-bracing. One mesh via ribbon_lines."""
    x, y, z = base; hw = w / 2
    legs = [(x - hw, y - hw), (x + hw, y - hw), (x + hw, y + hw), (x - hw, y + hw)]
    pairs = []
    n = int(h / bay)
    for i in range(4):
        a = legs[i]; b = legs[(i + 1) % 4]
        pairs.append(((a[0], a[1], z), (a[0], a[1], z + h)))
        for k in range(n + 1):
            zz = z + k * bay
            pairs.append(((a[0], a[1], zz), (b[0], b[1], zz)))
            if k < n:
                pairs.append(((a[0], a[1], zz), (b[0], b[1], zz + bay)))
                pairs.append(((b[0], b[1], zz), (a[0], a[1], zz + bay)))
    o = L.ribbon_lines(name, pairs, rnd_w, parent, mat)
    return o


def launch_pad(seed=4):
    """Concrete pad, Atlas V mobile launch platform with umbilical mast, 4 lightning towers with catenary wires,
    the crew-access tower, scrub land and the Atlantic on the horizon (east = +X)."""
    P = {}
    root = L.empty("pad_root"); P["root"] = root
    conc = L.mat("concrete", (0.42, 0.41, 0.39), rough=0.85, bump=(2.0, 0.25, 0.02))
    L.add_noise_bump  # noqa
    ground = L.lathe("ground", [(0.0, 0.0), (6000.0, 0.0)], 96, root, cap_bottom=False, cap_top=False, smooth=False)
    gm = bpy.data.materials.new("scrub"); nt = L._p(gm); b = nt.nodes["Principled BSDF"]
    tc = node(nt, "ShaderNodeTexCoord", -1200, 0)
    nz = node(nt, "ShaderNodeTexNoise", -1000, 0, Scale=0.02, Detail=10.0, Roughness=0.65)
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    rp = node(nt, "ShaderNodeValToRGB", -700, 0)
    rp.color_ramp.elements[0].color = (0.05, 0.075, 0.03, 1); rp.color_ramp.elements[1].color = (0.20, 0.19, 0.11, 1)
    e = rp.color_ramp.elements.new(0.5); e.color = (0.11, 0.13, 0.06, 1)
    nt.links.new(nz.outputs["Fac"], rp.inputs[0]); nt.links.new(rp.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.95
    L.set_mat(ground, gm)
    # ocean to the east (beyond x = 900 m)
    sea = L.box("sea", (8000, 16000, 0.2), (4900, 0, 0.05), root, bev=0)
    L.set_mat(sea, L.mat("sea", (0.02, 0.06, 0.09), rough=0.08, spec=0.6, bump=(0.05, 0.15, 0.5)))
    beach = L.box("beach", (60, 16000, 0.2), (880, 0, 0.08), root, bev=0); L.set_mat(beach, L.mat("sand", (0.62, 0.56, 0.44), rough=0.9))
    pad = L.box("pad", (180, 140, 1.0), (0, 0, 0.5), root, bev=0.2); L.set_mat(pad, conc)
    # flame trench opening (dark)
    tr = L.box("trench", (18, 12, 0.2), (0, 0, 1.02), root, bev=0); L.set_mat(tr, M("black"))
    # mobile launch platform (MLP): steel deck on bogies, umbilical mast
    mlp = L.box("mlp", (21, 15, 6.5), (0, 0, 1.0 + 3.25), root, 0.15)
    steel = L.mat("mlp_steel", (0.30, 0.31, 0.32), metal=0.6, rough=0.55, bump=(1.5, 0.2, 0.01))
    L.set_mat(mlp, steel)
    hole = L.box("mlp_hole", (7, 7, 0.3), (0, 0, 7.55), root, 0); L.set_mat(hole, M("black"))
    for x in (-8, 8):
        for y in (-5.5, 5.5):
            L.set_mat(L.box(f"bogie{x}{y}", (3, 2.5, 1.6), (x, y, 1.8), root, 0.1), M("dark_metal"))
    mast = lattice_tower("umb_mast", root, (0, -11.5, 7.5), 3.2, 56, steel, bay=3.5, rnd_w=0.12)
    for k, z in enumerate((22, 34, 48)):  # umbilical arms
        arm = L.box(f"umb_arm{k}", (1.2, 6.0, 0.8), (0, -7.0, 7.5 + z), root, 0.05); L.set_mat(arm, steel)
    # crew access tower (fixed, 52 m) at a distance
    cat = lattice_tower("cat", root, (-30, -60, 1.0), 10, 52, steel, bay=4.0, rnd_w=0.25)
    L.set_mat(L.box("cat_top", (12, 12, 3), (-30, -60, 54.5), root, 0.1), L.mat("cat_white", (0.7, 0.7, 0.7), rough=0.6))
    # 4 lightning towers + catenary wires
    towers = [(-70, -60), (70, -60), (70, 60), (-70, 60)]
    for i, (x, y) in enumerate(towers):
        t = lattice_tower(f"lt{i}", root, (x, y, 1.0), 3.0, 88, steel, bay=4.0, rnd_w=0.1)
        L.set_mat(L.cyl(f"lt_rod{i}", 0.15, 12, (x, y, 95), root, 8), M("steel"))
    wires = []
    for i in range(4):
        a = towers[i]; b = towers[(i + 1) % 4]
        for k in range(16):
            t0, t1 = k / 16, (k + 1) / 16
            sag = lambda t: 98 - 18 * 4 * t * (1 - t)
            wires.append(((a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0, sag(t0)),
                          (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1, sag(t1))))
    L.ribbon_lines("catenary", wires, 0.05, root, M("dark_metal"))
    # distant service buildings (the VIF far to the west)
    vif = L.box("vif", (40, 45, 90), (-480, 20, 45), root, 0.5); L.set_mat(vif, L.mat("vif", (0.55, 0.56, 0.58), rough=0.7))
    rnd = random.Random(seed)
    for i in range(14):
        x = rnd.uniform(-900, 700); y = rnd.uniform(-900, 900)
        if abs(x) < 200 and abs(y) < 200:
            continue
        b = L.box(f"bld{i}", (rnd.uniform(10, 40), rnd.uniform(10, 40), rnd.uniform(5, 18)), (x, y, 4), root, 0.2)
        L.set_mat(b, L.mat(f"bld{i}", (0.5, 0.5, 0.48), rough=0.8))
    return P


from mars_env import *  # noqa: Mars terrain, rocks, sky (see mars_env.py)


# ------------------------------------------------------------------ entry plasma
def plasma_mat(name, color=(1.0, 0.45, 0.2), strength=8.0, length=8.0):
    return plume_mat(name, core=(1.0, 0.85, 0.6), edge=color, strength=strength, length=length)
