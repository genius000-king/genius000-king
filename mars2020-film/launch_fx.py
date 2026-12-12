"""Launch-phase look: HDRI sky + matched sun, Atlas V materials (SOFI foam, painted composite fairing, SRB cases,
heat-tinted bells), volumetric exhaust clouds and layered rocket flames."""
import math, random
TAU = 2 * math.pi
import bpy
from mathutils import Vector
import lib as L
from lib import node

PH2 = L.ASSETS + "/ph2"


# ------------------------------------------------------------------ sky
def world_hdri(sun_az_deg, sun_el_deg, strength=0.25, path=f"{PH2}/sky18.hdr", clamp=40.0, sun_scale=1.0):
    """Clear morning sky (Poly Haven syferfontein_18d_clear_puresky, CC0; its sun sits at el 18.4 deg, Blender
    atan2(y,-x) = 35.9 deg). The HDRI's own sun is clipped out and replaced by a sun lamp of the same energy
    (13.3 vs 0.58 sky irradiance) and colour, rotated to the requested azimuth (from north=+Y toward east=+X)."""
    w = bpy.data.worlds.new("hdri"); bpy.context.scene.world = w; nt = L._p(w)
    bg = nt.nodes["Background"]
    tc = node(nt, "ShaderNodeTexCoord", -1200, 0)
    mp = node(nt, "ShaderNodeMapping", -1000, 0)
    want = math.degrees(math.atan2(math.cos(math.radians(sun_az_deg)), math.sin(math.radians(sun_az_deg))))  # target atan2(y,x)
    have = 180.0 - 35.9                                                                                    # HDRI sun atan2(y,x)
    mp.inputs["Rotation"].default_value = (0, 0, math.radians(have - want))
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    env = nt.nodes.new("ShaderNodeTexEnvironment"); env.location = (-800, 0)
    env.image = bpy.data.images.load(path, check_existing=True)
    nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
    sep = node(nt, "ShaderNodeSeparateColor", -550, 0); nt.links.new(env.outputs["Color"], sep.inputs[0])
    cmb = node(nt, "ShaderNodeCombineColor", -200, 0)
    for i in range(3):
        mn = node(nt, "ShaderNodeMath", -380, 120 - 80 * i, _operation="MINIMUM"); mn.inputs[1].default_value = clamp
        nt.links.new(sep.outputs[i], mn.inputs[0]); nt.links.new(mn.outputs[0], cmb.inputs[i])
    nt.links.new(cmb.outputs[0], bg.inputs["Color"]); bg.inputs["Strength"].default_value = strength
    el, az = math.radians(sun_el_deg), math.radians(sun_az_deg)
    sd = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))
    sun = L.sun_from(sd, strength=13.3 * strength * sun_scale, color=(1.0, 0.866, 0.536), angle_deg=0.53)
    return w, sd, sun


# ------------------------------------------------------------------ materials
def _tc(nt, x=-1600, y=0):
    return node(nt, "ShaderNodeTexCoord", x, y)


def _bump_chain(nt, b, layers):
    """layers: [(height_socket, strength, distance)] chained into the BSDF normal."""
    prev = None
    for i, (h, st, di) in enumerate(layers):
        bp = node(nt, "ShaderNodeBump", -250, -400 - 160 * i, Strength=st, Distance=di)
        nt.links.new(h, bp.inputs["Height"])
        if prev is not None:
            nt.links.new(prev.outputs["Normal"], bp.inputs["Normal"])
        prev = bp
    nt.links.new(prev.outputs["Normal"], b.inputs["Normal"])


def ccb_foam():
    """Atlas V Common Core Booster: orange spray-on foam insulation. Large mottling, vertical cure runs, ring
    frames every ~2.4 m, fine foam grain, soot and scorching rising from the engine section."""
    m = bpy.data.materials.new("ccb_foam"); nt = L._p(m); b = nt.nodes["Principled BSDF"]
    tc = _tc(nt)
    o = tc.outputs["Object"]
    sz = node(nt, "ShaderNodeSeparateXYZ", -1400, 400); nt.links.new(o, sz.inputs[0])
    # mottling (large) + vertical runs (stretched noise)
    n1 = node(nt, "ShaderNodeTexNoise", -1200, 300, Scale=0.45, Detail=6.0, Roughness=0.55); nt.links.new(o, n1.inputs["Vector"])
    mpv = node(nt, "ShaderNodeMapping", -1400, 100); mpv.inputs["Scale"].default_value = (5.0, 5.0, 0.12); nt.links.new(o, mpv.inputs["Vector"])
    n2 = node(nt, "ShaderNodeTexNoise", -1200, 100, Scale=3.0, Detail=4.0, Roughness=0.5); nt.links.new(mpv.outputs[0], n2.inputs["Vector"])
    mix = node(nt, "ShaderNodeMix", -950, 250, _data_type="FLOAT", Factor=0.45)
    nt.links.new(n1.outputs["Fac"], mix.inputs[2]); nt.links.new(n2.outputs["Fac"], mix.inputs[3])
    ramp = node(nt, "ShaderNodeValToRGB", -750, 250); cr = ramp.color_ramp
    cr.elements[0].position = 0.3; cr.elements[0].color = (0.40, 0.105, 0.025, 1)
    cr.elements[1].position = 0.72; cr.elements[1].color = (0.70, 0.235, 0.065, 1)
    e = cr.elements.new(0.52); e.color = (0.56, 0.165, 0.042, 1)
    nt.links.new(mix.outputs[0], ramp.inputs[0])
    # soot / scorch: dark from the base up to ~3.5 m, broken by noise
    gz = node(nt, "ShaderNodeMapRange", -1000, 600); gz.inputs["From Min"].default_value = 0.2; gz.inputs["From Max"].default_value = 4.2
    gz.inputs["To Min"].default_value = 1.0; gz.inputs["To Max"].default_value = 0.0
    nt.links.new(sz.outputs["Z"], gz.inputs["Value"])
    n3 = node(nt, "ShaderNodeTexNoise", -1200, 650, Scale=2.2, Detail=6.0); nt.links.new(o, n3.inputs["Vector"])
    soot = node(nt, "ShaderNodeMath", -800, 600, _operation="MULTIPLY"); nt.links.new(gz.outputs[0], soot.inputs[0]); nt.links.new(n3.outputs["Fac"], soot.inputs[1])
    soot2 = node(nt, "ShaderNodeMapRange", -650, 600); soot2.inputs["From Min"].default_value = 0.15; soot2.inputs["From Max"].default_value = 0.55
    nt.links.new(soot.outputs[0], soot2.inputs["Value"])
    sm = node(nt, "ShaderNodeMix", -450, 300, _data_type="RGBA"); sm.inputs[7].default_value = (0.045, 0.03, 0.022, 1)
    nt.links.new(soot2.outputs[0], sm.inputs[0]); nt.links.new(ramp.outputs[0], sm.inputs[6])
    # ring frames (thin dark grooves) every 2.4 m
    wv = node(nt, "ShaderNodeTexWave", -1200, -150, _wave_type="BANDS", _bands_direction="Z", Scale=1.0 / 2.4 * 0.5, Distortion=0.0)
    wv.inputs["Scale"].default_value = 0.208
    nt.links.new(o, wv.inputs["Vector"])
    gr = node(nt, "ShaderNodeMapRange", -1000, -150); gr.inputs["From Min"].default_value = 0.985; gr.inputs["From Max"].default_value = 1.0
    nt.links.new(wv.outputs["Fac"], gr.inputs["Value"])
    dk = node(nt, "ShaderNodeMix", -250, 300, _data_type="RGBA", Factor=0.0); dk.inputs[7].default_value = (0.16, 0.05, 0.015, 1)
    fm = node(nt, "ShaderNodeMath", -450, 0, _operation="MULTIPLY"); fm.inputs[1].default_value = 0.22
    nt.links.new(gr.outputs[0], fm.inputs[0]); nt.links.new(fm.outputs[0], dk.inputs[0]); nt.links.new(sm.outputs[2], dk.inputs[6])
    nt.links.new(dk.outputs[2], b.inputs["Base Color"])
    # roughness: satin foam, a bit shinier in the runs
    rr = node(nt, "ShaderNodeMapRange", -650, -50); rr.inputs["To Min"].default_value = 0.62; rr.inputs["To Max"].default_value = 0.86
    nt.links.new(n2.outputs["Fac"], rr.inputs["Value"]); nt.links.new(rr.outputs[0], b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.4
    grain = node(nt, "ShaderNodeTexNoise", -1200, -400, Scale=55.0, Detail=8.0, Roughness=0.7); nt.links.new(o, grain.inputs["Vector"])
    _bump_chain(nt, b, [(n1.outputs["Fac"], 0.25, 0.02), (grain.outputs["Fac"], 0.32, 0.003), (gr.outputs[0], 0.25, 0.002)])
    return m


def painted_composite(name="fairing_paint", base=(0.80, 0.80, 0.78), panel=2.6, seams=True):
    """White painted composite (fairing / boattail / SRB cases): slightly orange-peel paint, panel joints,
    faint handling smudges and vertical dust runs."""
    m = bpy.data.materials.new(name); nt = L._p(m); b = nt.nodes["Principled BSDF"]
    tc = _tc(nt); o = tc.outputs["Object"]
    n1 = node(nt, "ShaderNodeTexNoise", -1200, 300, Scale=0.8, Detail=5.0); nt.links.new(o, n1.inputs["Vector"])
    mpv = node(nt, "ShaderNodeMapping", -1400, 100); mpv.inputs["Scale"].default_value = (6.0, 6.0, 0.15); nt.links.new(o, mpv.inputs["Vector"])
    n2 = node(nt, "ShaderNodeTexNoise", -1200, 100, Scale=2.5, Detail=3.0); nt.links.new(mpv.outputs[0], n2.inputs["Vector"])
    ramp = node(nt, "ShaderNodeValToRGB", -900, 300); cr = ramp.color_ramp
    cr.elements[0].position = 0.35; cr.elements[0].color = (base[0] * 0.86, base[1] * 0.86, base[2] * 0.84, 1)
    cr.elements[1].position = 0.7; cr.elements[1].color = (*base, 1)
    mix = node(nt, "ShaderNodeMix", -1000, 250, _data_type="FLOAT", Factor=0.5)
    nt.links.new(n1.outputs["Fac"], mix.inputs[2]); nt.links.new(n2.outputs["Fac"], mix.inputs[3]); nt.links.new(mix.outputs[0], ramp.inputs[0])
    col = ramp.outputs[0]
    layers = []
    if seams:
        wv = node(nt, "ShaderNodeTexWave", -1200, -150, _wave_type="BANDS", _bands_direction="Z", Distortion=0.0)
        wv.inputs["Scale"].default_value = 0.5 / panel; nt.links.new(o, wv.inputs["Vector"])
        gr = node(nt, "ShaderNodeMapRange", -1000, -150); gr.inputs["From Min"].default_value = 0.992; gr.inputs["From Max"].default_value = 1.0
        nt.links.new(wv.outputs["Fac"], gr.inputs["Value"])
        dk = node(nt, "ShaderNodeMix", -500, 300, _data_type="RGBA"); dk.inputs[7].default_value = (0.25, 0.25, 0.25, 1)
        fm = node(nt, "ShaderNodeMath", -700, 0, _operation="MULTIPLY"); fm.inputs[1].default_value = 0.55
        nt.links.new(gr.outputs[0], fm.inputs[0]); nt.links.new(fm.outputs[0], dk.inputs[0]); nt.links.new(col, dk.inputs[6])
        col = dk.outputs[2]; layers.append((gr.outputs[0], 0.6, 0.004))
    nt.links.new(col, b.inputs["Base Color"])
    rr = node(nt, "ShaderNodeMapRange", -650, -50); rr.inputs["To Min"].default_value = 0.28; rr.inputs["To Max"].default_value = 0.5
    nt.links.new(n2.outputs["Fac"], rr.inputs["Value"]); nt.links.new(rr.outputs[0], b.inputs["Roughness"])
    peel = node(nt, "ShaderNodeTexNoise", -1200, -400, Scale=90.0, Detail=4.0); nt.links.new(o, peel.inputs["Vector"])
    layers.append((peel.outputs["Fac"], 0.08, 0.002))
    _bump_chain(nt, b, layers)
    b.inputs["Coat Weight"].default_value = 0.12; b.inputs["Coat Roughness"].default_value = 0.2
    return m


def hot_bell(name="hot_bell", base=(0.20, 0.17, 0.15)):
    """Engine bell: dark metal with heat-tint bands (straw / bronze / blue) and soot toward the exit."""
    m = bpy.data.materials.new(name); nt = L._p(m); b = nt.nodes["Principled BSDF"]
    tc = _tc(nt); sz = node(nt, "ShaderNodeSeparateXYZ", -1400, 300); nt.links.new(tc.outputs["Object"], sz.inputs[0])
    n = node(nt, "ShaderNodeTexNoise", -1200, 100, Scale=6.0, Detail=5.0); nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
    ad = node(nt, "ShaderNodeMath", -1000, 300, _operation="MULTIPLY_ADD"); ad.inputs[1].default_value = 0.35
    nt.links.new(n.outputs["Fac"], ad.inputs[0]); nt.links.new(sz.outputs["Z"], ad.inputs[2])
    ramp = node(nt, "ShaderNodeValToRGB", -800, 300); cr = ramp.color_ramp
    cr.elements[0].position = 0.0; cr.elements[0].color = (0.05, 0.045, 0.045, 1)
    cr.elements[1].position = 1.0; cr.elements[1].color = (0.42, 0.30, 0.17, 1)
    for p, c in ((0.3, (0.12, 0.12, 0.2)), (0.55, (0.32, 0.2, 0.1)), (0.8, (0.45, 0.36, 0.2))):
        e = cr.elements.new(p); e.color = (*c, 1)
    mr = node(nt, "ShaderNodeMapRange", -1000, 500); mr.inputs["From Min"].default_value = -2.6; mr.inputs["From Max"].default_value = 0.4
    nt.links.new(ad.outputs[0], mr.inputs["Value"]); nt.links.new(mr.outputs[0], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 0.85; b.inputs["Roughness"].default_value = 0.42
    return m


def apply_atlas_look(A):
    """Swap the Atlas V's flat materials for the physical ones, by object name."""
    foam = ccb_foam(); fair = painted_composite("plf_paint", (0.80, 0.80, 0.78), panel=2.9)
    boat = painted_composite("boattail_paint", (0.78, 0.78, 0.76), panel=1.7)
    srb = painted_composite("srb_paint", (0.76, 0.76, 0.75), panel=3.2, seams=False)
    bell = hot_bell()
    for o in bpy.data.objects:
        if o.type != "MESH":
            continue
        n = o.name
        if n in ("ccb", "isa") or n.startswith(("srb_body", "plf", "centaur_body", "rd180_")):
            o.data.shade_smooth()
            if hasattr(o.data, "set_sharp_from_angle"):
                o.data.set_sharp_from_angle(angle=math.radians(35))
        if n in ("ccb", "raceway", "feedline") or n.startswith("ccb_detail"):
            o.data.materials.clear(); o.data.materials.append(foam)
        elif n.startswith("plf"):
            if not n.startswith("plf_seam"):
                o.data.materials.clear(); o.data.materials.append(fair)
        elif n == "isa":
            o.data.materials.clear(); o.data.materials.append(boat)
        elif n.startswith("srb_body"):
            o.data.materials.clear(); o.data.materials.append(srb)
        elif n.startswith("rd180_") and "pump" not in n:
            o.data.materials.clear(); o.data.materials.append(bell)


def add_atlas_detail(A):
    """Extra hardware visible in launch photos: RD-180 nozzle stiffener hoops, CCB conduits and umbilical
    panels, the forward ring of the core, SRB raceways and aft skirts."""
    core = A["core"]
    blk = L.M("dark_metal")
    for i in range(2):
        nz = bpy.data.objects.get(f"rd180_{i}")
        if nz is None:
            continue
        x = nz.location.x
        for k, (z, r) in enumerate(((-0.55, 0.41), (-1.15, 0.53), (-1.8, 0.63), (-2.45, 0.705))):
            h = L.lathe(f"rd180_hoop{i}_{k}", [(r + 0.012, z - 0.03), (r + 0.03, z), (r + 0.012, z + 0.03)], 48, core,
                        cap_bottom=False, cap_top=False)
            h.location = (x, 0, -0.25); L.set_mat(h, blk)
    for k, a in enumerate((math.radians(70), math.radians(110))):        # two small conduits beside the raceway
        c = L.cyl(f"ccb_detail_conduit{k}", 0.045, 30.5, (1.95 * math.cos(a), 1.95 * math.sin(a), 16.8), core, 12)
    for k, z in enumerate((8.5, 27.0, 30.5)):                            # umbilical / access panels
        p = L.box(f"ccb_panel{k}", (0.6, 0.03, 0.45), (0, -1.92, z), core, 0.015); L.set_mat(p, L.mat("ccb_panel_m", (0.42, 0.13, 0.04), rough=0.7))
    for k in range(4):
        srb = A["srbs"][k]
        rw = L.cyl(f"srb_raceway{k}", 0.06, 15.0, (0.0, 0.8, 9.5), srb, 10); L.set_mat(rw, L.M("white_paint"))
        sk = L.lathe(f"srb_skirt{k}", [(0.72, 1.05), (0.8, 1.35), (0.8, 1.75)], 48, srb); L.set_mat(sk, L.M("dark_metal"))


# ------------------------------------------------------------------ volumetric exhaust
def smoke_vol(name, color=(0.86, 0.85, 0.83), density=6.0, glow=None, aniso=0.35, core=(0.08, 0.4)):
    """Billowing exhaust as a real volume: density = soft radial falloff (object space, the mesh radius is read
    from the object's 'r' property) x two octaves of noise, so puffs merge into one cloud instead of reading as
    solid balls. glow = (colour, strength) for flame-lit undersides (keyed via the 'glow' value node)."""
    m = bpy.data.materials.new(name); nt = L._p(m); nt.nodes.remove(nt.nodes["Principled BSDF"])
    out = nt.nodes["Material Output"]
    tc = node(nt, "ShaderNodeTexCoord", -1600, 0)
    at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_type = "OBJECT"; at.attribute_name = "r"; at.location = (-1600, -300)
    ln = node(nt, "ShaderNodeVectorMath", -1400, 0, _operation="LENGTH"); nt.links.new(tc.outputs["Object"], ln.inputs[0])
    dv = node(nt, "ShaderNodeMath", -1200, 0, _operation="DIVIDE"); nt.links.new(ln.outputs["Value"], dv.inputs[0]); nt.links.new(at.outputs["Fac"], dv.inputs[1])
    fo = node(nt, "ShaderNodeMapRange", -1000, 0); fo.interpolation_type = "SMOOTHSTEP"
    fo.inputs["From Min"].default_value = 1.0; fo.inputs["From Max"].default_value = 0.35
    nt.links.new(dv.outputs[0], fo.inputs["Value"])
    n1 = node(nt, "ShaderNodeTexNoise", -1200, 300, Scale=0.35, Detail=6.0, Roughness=0.62, _noise_dimensions="4D")
    L.frame_driver(n1.inputs["W"], "frame*0.012")
    nt.links.new(tc.outputs["Object"], n1.inputs["Vector"])
    # noise scale relative to the puff: divide coords by r
    sc = node(nt, "ShaderNodeVectorMath", -1400, 300, _operation="DIVIDE"); nt.links.new(tc.outputs["Object"], sc.inputs[0])
    cv = node(nt, "ShaderNodeCombineXYZ", -1600, 300); nt.links.new(at.outputs["Fac"], cv.inputs[0]); nt.links.new(at.outputs["Fac"], cv.inputs[1]); nt.links.new(at.outputs["Fac"], cv.inputs[2])
    nt.links.new(cv.outputs[0], sc.inputs[1]); nt.links.new(sc.outputs[0], n1.inputs["Vector"])
    n1.inputs["Scale"].default_value = 1.6
    nr = node(nt, "ShaderNodeMapRange", -1000, 300); nr.inputs["From Min"].default_value = 0.38; nr.inputs["From Max"].default_value = 0.68
    nt.links.new(n1.outputs["Fac"], nr.inputs["Value"])
    # combine: falloff minus erosion by noise (cauliflower edges), clamped
    sub = node(nt, "ShaderNodeMath", -800, 100, _operation="MULTIPLY"); nt.links.new(fo.outputs[0], sub.inputs[0]); nt.links.new(nr.outputs[0], sub.inputs[1])
    sh = node(nt, "ShaderNodeMapRange", -650, 100); sh.inputs["From Min"].default_value = core[0]; sh.inputs["From Max"].default_value = core[1]
    nt.links.new(sub.outputs[0], sh.inputs["Value"])
    dn = node(nt, "ShaderNodeValue", -650, -100); dn.outputs[0].default_value = density; dn.name = "dens"; dn.label = "dens"
    dm = node(nt, "ShaderNodeMath", -450, 100, _operation="MULTIPLY"); nt.links.new(sh.outputs[0], dm.inputs[0]); nt.links.new(dn.outputs[0], dm.inputs[1])
    pv = nt.nodes.new("ShaderNodeVolumePrincipled"); pv.location = (-200, 100)
    pv.inputs["Color"].default_value = (*color, 1); pv.inputs["Anisotropy"].default_value = aniso
    nt.links.new(dm.outputs[0], pv.inputs["Density"])
    if glow:
        gv = node(nt, "ShaderNodeValue", -650, -250); gv.outputs[0].default_value = glow[1]; gv.name = "glow"; gv.label = "glow"
        # glow strongest low in each puff (flame light from below)
        sz = node(nt, "ShaderNodeSeparateXYZ", -1400, -500); nt.links.new(tc.outputs["Object"], sz.inputs[0])
        lw = node(nt, "ShaderNodeMapRange", -1200, -500); lw.inputs["From Min"].default_value = 0.0; lw.inputs["From Max"].default_value = -1.0
        nt.links.new(sz.outputs["Z"], lw.inputs["Value"])
        gl2 = node(nt, "ShaderNodeMath", -600, -400, _operation="MULTIPLY"); nt.links.new(gv.outputs[0], gl2.inputs[0]); nt.links.new(lw.outputs[0], gl2.inputs[1])
        gm = node(nt, "ShaderNodeMath", -450, -250, _operation="MULTIPLY"); nt.links.new(gl2.outputs[0], gm.inputs[0]); nt.links.new(sh.outputs[0], gm.inputs[1])
        pv.inputs["Emission Color"].default_value = (*glow[0], 1)
        nt.links.new(gm.outputs[0], pv.inputs["Emission Strength"])
    nt.links.new(pv.outputs[0], out.inputs["Volume"])
    if hasattr(m.cycles, "homogeneous_volume"):
        m.cycles.homogeneous_volume = False
    return m


def vpuff(name, loc, r, mat, parent=None, seed=0):
    """Bounding icosphere for a volume puff; radius stored in o['r'] for the shader."""
    me = bpy.data.meshes.new(name)
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); L.link(o, parent)
    o.location = loc; o["r"] = float(r)
    o.rotation_euler = (seed * 1.3, seed * 0.7, seed * 2.1)
    o.data.materials.append(mat)
    o.visible_shadow = True
    return o


def volume_settings(step_rate=2.0, max_steps=96, bounces=0):
    c = bpy.context.scene.cycles
    c.volume_step_rate = step_rate; c.volume_max_steps = max_steps; c.volume_bounces = bounces
    if hasattr(c, "volume_biased"):
        c.volume_biased = True      # classic ray marching: no per-frame majorant octree build over procedural volumes


# ------------------------------------------------------------------ pad surfaces (Poly Haven scans, CC0)
def scan_mat(name, base, tile_m, tint=(1, 1, 1), rough_mul=1.0, nrm=1.0, two_scale=True):
    """Tiled PBR scan on a flat surface (object XY / tile size). Two rotated scales are blended by a large noise so
    the repeat never reads; tint multiplies the albedo."""
    m = bpy.data.materials.new(name); nt = L._p(m); b = nt.nodes["Principled BSDF"]
    tc = node(nt, "ShaderNodeTexCoord", -1600, 0)
    def layer(scale, rot, y):
        mp = node(nt, "ShaderNodeMapping", -1400, y); mp.inputs["Scale"].default_value = (1 / scale, 1 / scale, 1)
        mp.inputs["Rotation"].default_value = (0, 0, rot); nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        d = L.tex_node(nt, f"{PH2}/{base}_diff.jpg", -1150, y); r = L.tex_node(nt, f"{PH2}/{base}_rough.jpg", -1150, y - 280, cs="Non-Color")
        n = L.tex_node(nt, f"{PH2}/{base}_nor_gl.jpg", -1150, y - 560, cs="Non-Color")
        for t in (d, r, n):
            nt.links.new(mp.outputs[0], t.inputs["Vector"])
        return d, r, n
    A = layer(tile_m, 0.0, 600)
    if two_scale:
        B = layer(tile_m * 2.7, 0.9, -400)
        nz = node(nt, "ShaderNodeTexNoise", -1150, 1000, Scale=1.0 / (tile_m * 6), Detail=3.0); nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        fk = node(nt, "ShaderNodeMapRange", -950, 1000); fk.inputs["From Min"].default_value = 0.42; fk.inputs["From Max"].default_value = 0.58
        nt.links.new(nz.outputs["Fac"], fk.inputs["Value"])
        outs = []
        for i, dt in enumerate(("RGBA", "FLOAT", "RGBA")):
            mx = node(nt, "ShaderNodeMix", -800, 600 - 300 * i, _data_type=dt)
            nt.links.new(fk.outputs[0], mx.inputs[0])
            if dt == "RGBA":
                nt.links.new(A[i].outputs["Color"], mx.inputs[6]); nt.links.new(B[i].outputs["Color"], mx.inputs[7]); outs.append(mx.outputs[2])
            else:
                nt.links.new(A[i].outputs["Color"], mx.inputs[2]); nt.links.new(B[i].outputs["Color"], mx.inputs[3]); outs.append(mx.outputs[0])
    else:
        outs = [A[0].outputs["Color"], A[1].outputs["Color"], A[2].outputs["Color"]]
    tn = node(nt, "ShaderNodeMix", -550, 600, _data_type="RGBA", _blend_type="MULTIPLY", Factor=1.0)
    tn.inputs[7].default_value = (*tint, 1); nt.links.new(outs[0], tn.inputs[6]); nt.links.new(tn.outputs[2], b.inputs["Base Color"])
    rm = node(nt, "ShaderNodeMath", -550, 300, _operation="MULTIPLY"); rm.inputs[1].default_value = rough_mul
    nt.links.new(outs[1], rm.inputs[0]); nt.links.new(rm.outputs[0], b.inputs["Roughness"])
    nm = node(nt, "ShaderNodeNormalMap", -550, 0, Strength=nrm); nt.links.new(outs[2], nm.inputs["Color"]); nt.links.new(nm.outputs[0], b.inputs["Normal"])
    return m


def apply_pad_look(conc_tint=(0.95, 0.94, 0.92), ground_tint=(0.95, 1.0, 0.85)):
    """Scrub + sand ground, worn concrete pad, white VIF with panel lines, galvanised steel."""
    ground = scan_mat("scrub_scan", "aerial_grass_rock", 30.0, tint=ground_tint)
    conc = scan_mat("pad_concrete", "concrete_floor_worn_001", 4.0, tint=conc_tint)
    sand = scan_mat("beach_scan", "aerial_beach_01", 25.0, two_scale=False)
    vifm = painted_composite("vif_paint", (0.74, 0.74, 0.72), panel=6.0)
    for m in (ground, sand, vifm):
        add_haze(m)
    for o in bpy.data.objects:
        n = o.name
        if n == "ground":
            o.data.materials.clear(); o.data.materials.append(ground)
        elif n in ("pad",):
            o.data.materials.clear(); o.data.materials.append(conc)
        elif n == "beach":
            o.data.materials.clear(); o.data.materials.append(sand)
        elif n == "vif" or n.startswith("cat_top"):
            o.data.materials.clear(); o.data.materials.append(vifm)


def weathered_steel(name="weathered_steel", base=(0.24, 0.25, 0.26)):
    """Painted structural steel, sun-faded with rust runs and exhaust soot."""
    m = bpy.data.materials.new(name); nt = L._p(m); b = nt.nodes["Principled BSDF"]
    tc = node(nt, "ShaderNodeTexCoord", -1400, 0); o = tc.outputs["Object"]
    mpv = node(nt, "ShaderNodeMapping", -1200, 200); mpv.inputs["Scale"].default_value = (3.0, 3.0, 0.25); nt.links.new(o, mpv.inputs["Vector"])
    n1 = node(nt, "ShaderNodeTexNoise", -1000, 200, Scale=2.0, Detail=6.0); nt.links.new(mpv.outputs[0], n1.inputs["Vector"])
    n2 = node(nt, "ShaderNodeTexNoise", -1000, -100, Scale=0.6, Detail=4.0); nt.links.new(o, n2.inputs["Vector"])
    ramp = node(nt, "ShaderNodeValToRGB", -750, 200); cr = ramp.color_ramp
    cr.elements[0].position = 0.35; cr.elements[0].color = (base[0] * 0.55, base[1] * 0.5, base[2] * 0.45, 1)
    cr.elements[1].position = 0.75; cr.elements[1].color = (*base, 1)
    e = cr.elements.new(0.5); e.color = (0.19, 0.17, 0.15, 1)     # faint rust run
    mx = node(nt, "ShaderNodeMix", -900, 100, _data_type="FLOAT", Factor=0.5)
    nt.links.new(n1.outputs["Fac"], mx.inputs[2]); nt.links.new(n2.outputs["Fac"], mx.inputs[3]); nt.links.new(mx.outputs[0], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], b.inputs["Base Color"])
    rr = node(nt, "ShaderNodeMapRange", -600, -100); rr.inputs["To Min"].default_value = 0.45; rr.inputs["To Max"].default_value = 0.8
    nt.links.new(n1.outputs["Fac"], rr.inputs["Value"]); nt.links.new(rr.outputs[0], b.inputs["Roughness"])
    b.inputs["Metallic"].default_value = 0.35
    gn = node(nt, "ShaderNodeTexNoise", -1000, -400, Scale=40.0, Detail=5.0); nt.links.new(o, gn.inputs["Vector"])
    _bump_chain(nt, b, [(gn.outputs["Fac"], 0.15, 0.004)])
    return m


def add_mlp_detail():
    """Turn the mobile launch platform block into a structure: column flanges, girder bands, deck railings,
    equipment houses, piping and cable trays up the umbilical mast."""
    root = bpy.data.objects.get("pad_root")
    st = weathered_steel(); dk = weathered_steel("deck_steel", (0.17, 0.17, 0.18))
    mlp = bpy.data.objects.get("mlp")
    if mlp:
        mlp.data.materials.clear(); mlp.data.materials.append(dk)
    rnd = random.Random(8)
    # columns + girders on the four faces
    for sx in (-1, 1):
        for i in range(9):
            y = -7.5 + i * 15 / 8
            L.set_mat(L.box(f"mlp_col_x{sx}_{i}", (0.35, 0.45, 6.6), (sx * 10.62, y, 4.25), root, 0.02), st)
    for sy in (-1, 1):
        for i in range(11):
            x = -10.5 + i * 21 / 10
            L.set_mat(L.box(f"mlp_col_y{sy}_{i}", (0.45, 0.35, 6.6), (x, sy * 7.62, 4.25), root, 0.02), st)
    for z in (2.0, 4.6, 7.35):
        L.set_mat(L.box(f"mlp_gx{z}", (21.8, 0.25, 0.45), (0, -7.75, z), root, 0.02), st)
        L.set_mat(L.box(f"mlp_gx2{z}", (21.8, 0.25, 0.45), (0, 7.75, z), root, 0.02), st)
        L.set_mat(L.box(f"mlp_gy{z}", (0.25, 15.8, 0.45), (10.75, 0, z), root, 0.02), st)
        L.set_mat(L.box(f"mlp_gy2{z}", (0.25, 15.8, 0.45), (-10.75, 0, z), root, 0.02), st)
    # deck railings (posts + two rails), one mesh
    pairs = []
    for (x0, y0), (x1, y1) in (((-10.4, -7.4), (10.4, -7.4)), ((10.4, -7.4), (10.4, 7.4)), ((10.4, 7.4), (-10.4, 7.4)), ((-10.4, 7.4), (-10.4, -7.4))):
        n = int(max(abs(x1 - x0), abs(y1 - y0)) / 1.5)
        for k in range(n + 1):
            x = x0 + (x1 - x0) * k / n; y = y0 + (y1 - y0) * k / n
            pairs.append(((x, y, 7.5), (x, y, 8.6)))
        for h in (8.05, 8.6):
            pairs.append(((x0, y0, h), (x1, y1, h)))
    L.ribbon_lines("mlp_rail", pairs, 0.03, root, L.M("steel"))
    # equipment houses + tanks on the deck
    for k in range(5):
        x = rnd.choice((-1, 1)) * rnd.uniform(5.5, 9.0); y = rnd.uniform(-6.0, 6.0)
        L.set_mat(L.box(f"mlp_house{k}", (rnd.uniform(1.4, 2.6), rnd.uniform(1.2, 2.2), rnd.uniform(1.2, 2.4)), (x, y, 8.3), root, 0.05),
                  weathered_steel(f"house{k}", (0.55, 0.56, 0.55)))
    # piping + cable trays up the umbilical mast (mast at y = -11.5)
    for k, (x, r) in enumerate(((-1.0, 0.18), (-0.55, 0.12), (0.6, 0.22), (1.05, 0.1))):
        L.set_mat(L.cyl(f"mast_pipe{k}", r, 50.0, (x, -9.7, 7.5 + 25.0), root, 12), L.M("steel") if k % 2 else st)
    for k in range(3):
        L.set_mat(L.box(f"mlp_tray{k}", (0.5, 4.0, 0.15), (-2 + 2 * k, -9.0, 7.62), root, 0.01), st)


def add_haze(m, color=(0.52, 0.62, 0.78), near=300.0, far=9000.0, maxf=0.85):
    """Aerial perspective on a surface material: blend toward the horizon sky colour with view distance."""
    nt = m.node_tree; out = nt.nodes["Material Output"]; b = nt.nodes["Principled BSDF"]
    cd = node(nt, "ShaderNodeCameraData", -500, -900)
    hz = node(nt, "ShaderNodeMapRange", -300, -900); hz.interpolation_type = "SMOOTHSTEP"
    hz.inputs["From Min"].default_value = near; hz.inputs["From Max"].default_value = far; hz.inputs["To Max"].default_value = maxf
    nt.links.new(cd.outputs["View Distance"], hz.inputs["Value"])
    em = node(nt, "ShaderNodeEmission", 0, -700, Color=(*color, 1), Strength=1.0); em.name = "haze_emit"
    mx = node(nt, "ShaderNodeMixShader", 250, 0); nt.links.new(hz.outputs[0], mx.inputs[0])
    nt.links.new(b.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs["Surface"])


def scrub_vegetation(n=9000, r0=140.0, r1=2600.0, seed=4, keep_out=()):
    """Florida coastal scrub (saw palmetto, scrub oak) as instanced low bushes, plus a few pine/palm clumps,
    scattered on a ring around the pad and kept off the sea (east of x = 850 m)."""
    import bmesh
    rnd = random.Random(seed)
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    for v in bm.verts:
        v.co.z *= 0.55; v.co *= 1.0 + 0.25 * rnd.uniform(-1, 1)
    me = bpy.data.meshes.new("bush"); bm.to_mesh(me); bm.free()
    bush = bpy.data.objects.new("bush", me); bpy.context.scene.collection.objects.link(bush)
    bm_mat = bpy.data.materials.new("bush_mat"); nt = L._p(bm_mat); b = nt.nodes["Principled BSDF"]
    oi = nt.nodes.new("ShaderNodeObjectInfo"); oi.location = (-900, 0)
    rp = node(nt, "ShaderNodeValToRGB", -650, 0)
    rp.color_ramp.elements[0].color = (0.035, 0.055, 0.02, 1); rp.color_ramp.elements[1].color = (0.11, 0.12, 0.05, 1)
    nt.links.new(oi.outputs["Random"], rp.inputs[0]); nt.links.new(rp.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.85
    nz = node(nt, "ShaderNodeTexNoise", -900, -300, Scale=6.0, Detail=4.0)
    bp = node(nt, "ShaderNodeBump", -400, -300, Strength=0.8, Distance=0.2); nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"])
    me.materials.append(bm_mat)
    add_haze(bm_mat, near=200.0, far=7000.0)
    # instance points (one mesh of vertices + instancing by vertices with per-instance scale via a GN-free trick:
    # use several scaled copies of the bush as separate instancers)
    coll = bpy.data.collections.new("scrub"); bpy.context.scene.collection.children.link(coll)
    for kk, (sc, frac) in enumerate(((1.2, 0.45), (2.2, 0.35), (3.6, 0.17), (6.0, 0.03))):
        pts = []
        for _ in range(int(n * frac)):
            r = r0 + (r1 - r0) * rnd.random() ** 1.6; a = rnd.uniform(0, 2 * math.pi)
            x, y = r * math.cos(a), r * math.sin(a)
            if x > 840 or (abs(x) < 110 and abs(y) < 90) or any(a <= x <= b and c <= y <= d for a, b, c, d in keep_out):
                continue
            pts.append((x, y, 0.15))
        pm = bpy.data.meshes.new(f"scrub_pts{kk}"); pm.from_pydata(pts, [], []); pm.update()
        po = bpy.data.objects.new(f"scrub_pts{kk}", pm); coll.objects.link(po)
        inst = bush.copy(); inst.data = bush.data; inst.scale = (sc, sc, sc * rnd.uniform(0.8, 1.2)); coll.objects.link(inst)
        inst.parent = po; po.instance_type = "VERTS"; po.show_instancer_for_render = False
        inst.rotation_euler = (0, 0, kk * 1.7)
    bush.hide_render = True; bush.hide_viewport = True


# keep-out rectangles (x0, x1, y0, y1) for the scrub: rail corridor, propellant farm, roads
SLC41_KEEP_OUT = [(-500, -5, -14, 36), (-215, -85, -200, -95), (-215, -85, 95, 205), (-520, -440, -30, 70)]


def add_slc41_site():
    """What makes SLC-41 recognisable from the air (Atlas V 'clean pad' concept): the rocket is stacked in the
    Vertical Integration Facility and rolled ~550 m to the pad on twin rail tracks; liquid-oxygen and liquid-hydrogen
    storage spheres and RP-1 tanks sit beside the pad; a perimeter road rings it. (Layout simplified.)"""
    root = bpy.data.objects.get("pad_root")
    gravel = scan_mat("rail_gravel", "concrete_floor_worn_001", 3.0, tint=(0.62, 0.6, 0.56), rough_mul=1.1)
    asphalt = L.mat("asphalt", (0.07, 0.07, 0.075), rough=0.9, bump=(3.0, 0.2, 0.01))
    rail_m = L.mat("rail_steel", (0.34, 0.3, 0.27), metal=0.8, rough=0.45)
    tie_m = L.mat("rail_tie", (0.25, 0.24, 0.22), rough=0.9)
    conc = scan_mat("site_conc", "concrete_floor_worn_001", 4.0); add_haze(conc)
    p0, p1 = Vector((-458.0, 20.0)), Vector((-11.0, 0.0))
    d = p1 - p0; ln = d.length; ang = math.atan2(d.y, d.x); mid = (p0 + p1) / 2
    nrm = Vector((-d.y, d.x)).normalized()
    bed = L.box("rail_bed", (ln, 16.0, 0.3), (mid.x, mid.y, 0.12), root, 0, rot=(0, 0, ang)); L.set_mat(bed, gravel)
    for tk in (-4.0, 4.0):                       # two standard-gauge tracks under the MLP bogies
        for rl in (-0.72, 0.72):
            c = mid + nrm * (tk + rl)
            L.set_mat(L.box(f"rail{tk}{rl}", (ln, 0.08, 0.16), (c.x, c.y, 0.36), root, 0, rot=(0, 0, ang)), rail_m)
        n_t = int(ln / 2.4)
        verts, faces = [], []
        for i in range(n_t):
            c = p0 + d * (i / n_t) + nrm * tk
            ux, uy = d.normalized().x * 0.13, d.normalized().y * 0.13
            nx, ny = nrm.x * 1.3, nrm.y * 1.3
            b = len(verts)
            verts += [(c.x - ux - nx, c.y - uy - ny, 0.29), (c.x + ux - nx, c.y + uy - ny, 0.29),
                      (c.x + ux + nx, c.y + uy + ny, 0.29), (c.x - ux + nx, c.y - uy + ny, 0.29)]
            faces.append((b, b + 1, b + 2, b + 3))
        me = bpy.data.meshes.new(f"ties{tk}"); me.from_pydata(verts, [], faces); me.update()
        o = L.link(bpy.data.objects.new(f"ties{tk}", me)); o.parent = root; L.set_mat(o, tie_m)
    # propellant farm: LO2 sphere (south-west), LH2 sphere (north-west, for the Centaur), RP-1 tanks
    white = painted_composite("tank_paint", (0.78, 0.78, 0.76), panel=4.0, seams=True)
    add_haze(white)
    for nm, (x, y), r in (("lo2", (-150, -150), 9.5), ("lh2", (-150, 150), 11.0)):
        o = L.sphere(f"{nm}_sphere", r, (x, y, r + 4.5), root, 64, 32); L.set_mat(o, white)
        o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
        for k in range(8):
            a = TAU * k / 8
            L.set_mat(L.cyl(f"{nm}_leg{k}", 0.35, r + 4.5, (x + r * 0.8 * math.cos(a), y + r * 0.8 * math.sin(a), (r + 4.5) / 2), root, 10), L.M("steel"))
        L.set_mat(L.box(f"{nm}_slab", (r * 2.8, r * 2.8, 0.5), (x, y, 0.25), root, 0.05), conc)
        pipe = L.box(f"{nm}_pipe", (abs(x) - 95, 0.7, 0.7), ((x - 95) / 2 - 5, y * 0.55, 1.2), root, 0.05,
                     rot=(0, 0, math.atan2(-y * 0.55, -x)))
        L.set_mat(pipe, L.M("steel"))
    for k in range(3):
        o = L.cyl(f"rp1_tank{k}", 3.2, 22.0, (-190 + k * 9.0, -110, 4.0), root, 32, rot=(math.pi / 2, 0, 0)); L.set_mat(o, white)
    # exhaust scorch on the deck along the east-west flame trench (decades of launches), noise-masked
    sc = bpy.data.materials.new("scorch"); nt = L._p(sc); b = nt.nodes["Principled BSDF"]
    tc = node(nt, "ShaderNodeTexCoord", -1100, 0)
    nz = node(nt, "ShaderNodeTexNoise", -900, 0, Scale=3.0, Detail=8.0, Roughness=0.6); nt.links.new(tc.outputs["Generated"], nz.inputs["Vector"])
    gx = node(nt, "ShaderNodeSeparateXYZ", -900, -250); nt.links.new(tc.outputs["Generated"], gx.inputs[0])
    edge = node(nt, "ShaderNodeMapRange", -700, -250, _interpolation_type="SMOOTHERSTEP")
    edge.inputs["From Min"].default_value = 0.0; edge.inputs["From Max"].default_value = 0.5
    nt.links.new(gx.outputs["Y"], edge.inputs["Value"])
    pg = node(nt, "ShaderNodeMath", -700, -450, _operation="PINGPONG"); pg.inputs[1].default_value = 0.5
    nt.links.new(gx.outputs["Y"], pg.inputs[0]); nt.links.new(pg.outputs[0], edge.inputs["Value"])
    mr = node(nt, "ShaderNodeMapRange", -650, 0); mr.inputs["From Min"].default_value = 0.35; mr.inputs["From Max"].default_value = 0.7
    nt.links.new(nz.outputs["Fac"], mr.inputs["Value"])
    mul = node(nt, "ShaderNodeMath", -450, -100, _operation="MULTIPLY"); nt.links.new(mr.outputs[0], mul.inputs[0]); nt.links.new(edge.outputs[0], mul.inputs[1])
    m2 = node(nt, "ShaderNodeMath", -300, -100, _operation="MULTIPLY"); m2.inputs[1].default_value = 0.85; nt.links.new(mul.outputs[0], m2.inputs[0])
    b.inputs["Base Color"].default_value = (0.03, 0.028, 0.025, 1); b.inputs["Roughness"].default_value = 0.9
    nt.links.new(m2.outputs[0], b.inputs["Alpha"])
    for side in (-1, 1):
        o = L.box(f"scorch{side}", (72.0, 26.0, 0.02), (side * 48.0, 0.0, 1.015), root, 0); L.set_mat(o, sc)
        o.visible_shadow = False
    # perimeter road around the pad, access road to the VIF
    ring = L.lathe("pad_road", [(132.0, 0.06), (141.0, 0.06)], 128, root, cap_bottom=False, cap_top=False, smooth=False)
    L.set_mat(ring, asphalt)
    L.set_mat(L.box("vif_road", (330, 8, 0.12), (-300, 52, 0.08), root, 0), asphalt)
    L.set_mat(L.box("vif_apron", (90, 90, 0.2), (-480, 20, 0.1), root, 0.02), conc)
