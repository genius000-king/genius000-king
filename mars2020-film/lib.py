"""Mars 2020 film — shared bpy helpers: scene setup, materials, lathe geometry, planets, worlds.
Units are metres. Frames are global film frames at 24 fps (frame 1 = 0:00)."""
import math, os, random
import bpy, bmesh, addon_utils
from mathutils import Vector, Matrix, Euler

ASSETS = os.environ.get("M2020_ASSETS", "/tmp/claude-0/s/249633818188/scratchpad/assets")
FPS = 24


# ---------------------------------------------------------------- scene
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    addon_utils.enable("cycles")


def setup_render(res=(1280, 720), spp=24, exposure=0.0, look="AgX - Medium High Contrast", threads=4,
                 mblur=0.5, clip_end=1e9):
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    c = s.cycles
    c.device = "CPU"; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.04
    c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"
    try:
        c.denoising_prefilter = "ACCURATE"; c.denoising_quality = "BALANCED"
    except Exception:
        pass
    c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transmission_bounces = 4
    c.transparent_max_bounces = 16; c.volume_bounces = 0
    c.caustics_reflective = False; c.caustics_refractive = False
    c.sample_clamp_indirect = 8.0
    s.render.threads_mode = "FIXED"; s.render.threads = int(os.environ.get("M2020_THREADS", threads))
    s.render.use_persistent_data = True
    s.render.resolution_x, s.render.resolution_y = res; s.render.resolution_percentage = 100
    s.render.fps = FPS
    s.render.use_motion_blur = mblur > 0; s.render.motion_blur_shutter = max(mblur, 0.01)
    s.render.image_settings.file_format = "PNG"; s.render.image_settings.color_depth = "8"
    s.render.film_transparent = False
    s.view_settings.view_transform = "AgX"; s.view_settings.look = look
    s.view_settings.exposure = exposure
    try:
        s.render.compositor_device = "CPU"
    except Exception:
        pass
    s.render.use_compositing = False; s.render.use_sequencer = False
    return s


def link(o, parent=None):
    bpy.context.scene.collection.objects.link(o)
    if parent is not None:
        o.parent = parent
    return o


def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); e.location = loc
    return link(e, parent)


def hide_render(o, camera=True, shadow=False, glossy=True):
    o.visible_camera = camera; o.visible_shadow = shadow; o.visible_glossy = glossy


def key_vis(o, pairs):
    """[(frame, visible)] -> CONSTANT keys on hide_render (pop parts in and out per shot)."""
    for f, v in pairs:
        o.hide_render = not v; o.keyframe_insert("hide_render", frame=f)


# ---------------------------------------------------------------- materials
def _p(m):
    if m.node_tree is None:
        m.use_nodes = True
    return m.node_tree


def mat(name, color=(0.8, 0.8, 0.8), metal=0.0, rough=0.5, emit=None, estr=0.0, coat=0.0, alpha=1.0,
        spec=0.5, bump=None):
    m = bpy.data.materials.new(name); nt = _p(m)
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = spec
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Alpha"].default_value = alpha
    if emit is not None:
        b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = estr
    if bump:
        add_noise_bump(m, *bump)
    return m


def node(nt, kind, x=0, y=0, **inputs):
    n = nt.nodes.new(kind); n.location = (x, y)
    for k, v in inputs.items():
        if k.startswith("_"):
            setattr(n, k[1:], v)
        else:
            n.inputs[k].default_value = v
    return n


def add_noise_bump(m, scale=40.0, strength=0.15, distance=0.002, detail=6.0, coord="Object"):
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = node(nt, "ShaderNodeTexCoord", -900, -300)
    nz = node(nt, "ShaderNodeTexNoise", -700, -300, Scale=scale, Detail=detail, Roughness=0.6)
    nt.links.new(tc.outputs[coord], nz.inputs["Vector"])
    bp = node(nt, "ShaderNodeBump", -400, -300, Strength=strength, Distance=distance)
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return bp


def img(path, colorspace="sRGB", interp="Linear", extension="REPEAT"):
    i = bpy.data.images.load(path, check_existing=True)
    i.colorspace_settings.name = colorspace
    return i


def tex_node(nt, path, x=-600, y=0, cs="sRGB", interp="Linear", ext="REPEAT", proj="FLAT"):
    n = nt.nodes.new("ShaderNodeTexImage"); n.location = (x, y)
    n.image = img(path, cs); n.interpolation = interp; n.extension = ext; n.projection = proj
    return n


def emission_mat(name, color, strength, alpha_facing=None):
    m = bpy.data.materials.new(name); nt = _p(m)
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    out = nt.nodes["Material Output"]
    e = node(nt, "ShaderNodeEmission", 0, 0, Color=(*color, 1), Strength=strength)
    nt.links.new(e.outputs[0], out.inputs[0])
    return m


def set_mat(o, m, slot=None):
    if slot is None:
        o.data.materials.clear(); o.data.materials.append(m)
    else:
        o.data.materials.append(m)
    return o


# ---------------------------------------------------------------- geometry
def mesh_obj(name, verts, faces, parent=None, smooth=True, uvs=None):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    if uvs is not None:
        uv = me.uv_layers.new(name="UVMap")
        for poly in me.polygons:
            for li, vi in zip(poly.loop_indices, poly.vertices):
                uv.data[li].uv = uvs[vi]
    if smooth:
        me.shade_smooth()
    o = bpy.data.objects.new(name, me)
    return link(o, parent)


def lathe(name, prof, segs=64, parent=None, cap_bottom=True, cap_top=True, a0=0.0, a1=2 * math.pi, smooth=True,
          seam_split=False):
    """prof: [(r, z), ...] bottom->top. Full revolution (a0..a1 = 2pi) or a partial shell (fairing halves).
    UV: u = angle fraction, v = profile fraction (by arc length)."""
    full = abs((a1 - a0) - 2 * math.pi) < 1e-6
    n = segs if full else segs + 1
    verts, uvs, faces = [], [], []
    L = [0.0]
    for i in range(1, len(prof)):
        L.append(L[-1] + math.hypot(prof[i][0] - prof[i - 1][0], prof[i][1] - prof[i - 1][1]))
    tot = L[-1] or 1
    for j, (r, z) in enumerate(prof):
        for i in range(n):
            a = a0 + (a1 - a0) * i / segs
            verts.append((r * math.cos(a), r * math.sin(a), z)); uvs.append((i / segs, L[j] / tot))
    for j in range(len(prof) - 1):
        for i in range(segs):
            i2 = (i + 1) % n if full else i + 1
            faces.append((j * n + i, j * n + i2, (j + 1) * n + i2, (j + 1) * n + i))
    if full:
        if cap_bottom and prof[0][0] > 1e-6:
            c = len(verts); verts.append((0, 0, prof[0][1])); uvs.append((0.5, 0))
            for i in range(segs):
                faces.append((c, (i + 1) % n, i))
        if cap_top and prof[-1][0] > 1e-6:
            c = len(verts); verts.append((0, 0, prof[-1][1])); uvs.append((0.5, 1))
            base = (len(prof) - 1) * n
            for i in range(segs):
                faces.append((c, base + i, base + (i + 1) % n))
    return mesh_obj(name, verts, faces, parent, smooth, uvs)


def bevel(o, width=0.01, segs=2, angle=40):
    m = o.modifiers.new("bevel", "BEVEL"); m.width = width; m.segments = segs
    m.limit_method = "ANGLE"; m.angle_limit = math.radians(angle)
    return m


def box(name, size, loc=(0, 0, 0), parent=None, bev=0.01, rot=(0, 0, 0)):
    sx, sy, sz = [v / 2 for v in size]
    v = [(-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz),
         (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    o = mesh_obj(name, v, f, parent, smooth=False)
    o.location = loc; o.rotation_euler = rot
    if bev:
        bevel(o, bev, 2)
        o.data.shade_smooth()
        o.modifiers.new("wn", "WEIGHTED_NORMAL").keep_sharp = True
    return o


def cyl(name, r, h, loc=(0, 0, 0), parent=None, segs=32, rot=(0, 0, 0), r2=None, bev=0.0):
    r2 = r if r2 is None else r2
    o = lathe(name, [(r, -h / 2), (r2, h / 2)], segs, parent, smooth=False)
    o.location = loc; o.rotation_euler = rot
    o.data.shade_smooth()
    m = o.modifiers.new("ess", "WEIGHTED_NORMAL"); m.keep_sharp = True
    if bev:
        bevel(o, bev, 2)
    # mark caps flat via auto-smooth substitute: sharp edges by angle
    o.modifiers.new("sharp", "EDGE_SPLIT").split_angle = math.radians(35)
    return o


def sphere(name, r, loc=(0, 0, 0), parent=None, segs=64, rings=32):
    verts, faces, uvs = [], [], []
    for j in range(rings + 1):
        th = math.pi * j / rings
        for i in range(segs + 1):
            ph = 2 * math.pi * i / segs
            verts.append((r * math.sin(th) * math.cos(ph), r * math.sin(th) * math.sin(ph), r * math.cos(th)))
            uvs.append((i / segs, 1 - j / rings))
    W = segs + 1
    for j in range(rings):
        for i in range(segs):
            faces.append((j * W + i, (j + 1) * W + i, (j + 1) * W + i + 1, j * W + i + 1))
    o = mesh_obj(name, verts, faces, parent, True, uvs)
    o.location = loc
    m = o.modifiers.new("weld", "WELD"); m.merge_threshold = r * 1e-5
    return o


def tube_between(name, p0, p1, r, parent=None, segs=8, mat_=None):
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0; L = d.length
    o = lathe(name, [(r, 0), (r, L)], segs, parent, smooth=True)
    o.location = p0
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    if mat_:
        set_mat(o, mat_)
    return o


def ribbon_lines(name, pairs, r, parent=None, m=None):
    """Many thin triangular-prism lines in ONE mesh (parachute suspension lines, cables)."""
    verts, faces = [], []
    for p0, p1 in pairs:
        p0, p1 = Vector(p0), Vector(p1); d = (p1 - p0).normalized()
        a = d.orthogonal().normalized(); b = d.cross(a)
        base = len(verts)
        for k in range(3):
            ang = 2 * math.pi * k / 3; off = (a * math.cos(ang) + b * math.sin(ang)) * r
            verts += [tuple(p0 + off), tuple(p1 + off)]
        for k in range(3):
            k2 = (k + 1) % 3
            faces.append((base + 2 * k, base + 2 * k2, base + 2 * k2 + 1, base + 2 * k + 1))
    o = mesh_obj(name, verts, faces, parent, smooth=True)
    if m:
        set_mat(o, m)
    return o


# ---------------------------------------------------------------- shared materials
_M = {}


def M(name):
    """Library of physically plausible spacecraft / launcher materials (built once per scene)."""
    if name in _M and _M[name].name in bpy.data.materials:
        return _M[name]
    if name == "white_paint":
        m = mat(name, (0.80, 0.80, 0.78), rough=0.42, bump=(120, 0.05, 0.001))
    elif name == "atlas_orange":   # Atlas V CCB: bronze-orange spray-on foam insulation
        m = mat(name, (0.50, 0.17, 0.045), rough=0.78)
        nt = m.node_tree; b = nt.nodes["Principled BSDF"]
        tc = node(nt, "ShaderNodeTexCoord", -1100, 0)
        nz = node(nt, "ShaderNodeTexNoise", -900, 0, Scale=1.2, Detail=8.0, Roughness=0.65)
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        ramp = node(nt, "ShaderNodeValToRGB", -650, 0)
        ramp.color_ramp.elements[0].color = (0.36, 0.115, 0.03, 1); ramp.color_ramp.elements[1].color = (0.58, 0.21, 0.06, 1)
        nt.links.new(nz.outputs["Fac"], ramp.inputs[0]); nt.links.new(ramp.outputs[0], b.inputs["Base Color"])
        add_noise_bump(m, 25, 0.35, 0.004)
    elif name == "fairing":
        m = mat(name, (0.82, 0.82, 0.80), rough=0.35, coat=0.15, bump=(60, 0.04, 0.001))
    elif name == "black":
        m = mat(name, (0.02, 0.02, 0.022), rough=0.55)
    elif name == "dark_metal":
        m = mat(name, (0.12, 0.12, 0.13), metal=1.0, rough=0.42, bump=(300, 0.1, 0.0005))
    elif name == "steel":
        m = mat(name, (0.55, 0.55, 0.56), metal=1.0, rough=0.33, bump=(200, 0.08, 0.0005))
    elif name == "alu":
        m = mat(name, (0.80, 0.80, 0.82), metal=1.0, rough=0.28, bump=(300, 0.08, 0.0004))
    elif name == "titanium":
        m = mat(name, (0.45, 0.42, 0.40), metal=1.0, rough=0.30)
    elif name == "nozzle":    # niobium / regen-cooled bell, heat tinted
        m = mat(name, (0.22, 0.19, 0.17), metal=1.0, rough=0.38, bump=(80, 0.12, 0.002))
    elif name == "gold_mli":  # crinkled gold multilayer insulation
        m = mat(name, (0.95, 0.66, 0.24), metal=1.0, rough=0.22)
        add_noise_bump(m, 9.0, 0.55, 0.01, 4.0)
    elif name == "silver_mli":
        m = mat(name, (0.78, 0.78, 0.80), metal=0.55, rough=0.48)   # crinkled MLI scatters light: never a mirror-black
        add_noise_bump(m, 8.0, 0.6, 0.012, 4.0)
    elif name == "solar":
        m = mat(name, (0.02, 0.05, 0.20), metal=0.3, rough=0.22, coat=0.7, spec=0.6)
        nt = m.node_tree; b = nt.nodes["Principled BSDF"]
        tc = node(nt, "ShaderNodeTexCoord", -1100, 0)
        br = node(nt, "ShaderNodeTexBrick", -800, 0, Scale=14.0, **{"Mortar Size": 0.035})
        br.inputs["Color1"].default_value = (0.025, 0.06, 0.24, 1); br.inputs["Color2"].default_value = (0.018, 0.045, 0.20, 1)
        br.inputs["Mortar"].default_value = (0.45, 0.45, 0.47, 1)
        br.offset = 0.0
        nt.links.new(tc.outputs["UV"], br.inputs["Vector"]); nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    elif name == "pica":      # heat shield tiles: dark brown carbon phenolic, grid of tile gaps
        m = mat(name, (0.30, 0.20, 0.12), rough=0.85)
        nt = m.node_tree; b = nt.nodes["Principled BSDF"]
        tc = node(nt, "ShaderNodeTexCoord", -1200, 0)
        br = node(nt, "ShaderNodeTexBrick", -900, 0, Scale=7.0, **{"Mortar Size": 0.008})
        br.inputs["Color1"].default_value = (0.32, 0.215, 0.13, 1); br.inputs["Color2"].default_value = (0.27, 0.18, 0.11, 1)
        br.inputs["Mortar"].default_value = (0.16, 0.11, 0.07, 1)
        nt.links.new(tc.outputs["Object"], br.inputs["Vector"]); nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
        bp = node(nt, "ShaderNodeBump", -400, -300, Strength=0.4, Distance=0.004)
        nt.links.new(br.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    elif name == "backshell":  # SLA-561V-coated backshell, off-white with panel seams
        m = mat(name, (0.78, 0.77, 0.74), rough=0.55)
        nt = m.node_tree; b = nt.nodes["Principled BSDF"]
        tc = node(nt, "ShaderNodeTexCoord", -1200, 0)
        br = node(nt, "ShaderNodeTexBrick", -900, 0, Scale=1.0, **{"Mortar Size": 0.004})
        br.inputs["Color1"].default_value = (0.80, 0.79, 0.76, 1); br.inputs["Color2"].default_value = (0.79, 0.78, 0.75, 1)
        br.inputs["Mortar"].default_value = (0.62, 0.61, 0.58, 1)
        nt.links.new(tc.outputs["UV"], br.inputs["Vector"]); nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
        add_noise_bump(m, 70, 0.12, 0.001)
    elif name == "rubber":
        m = mat(name, (0.03, 0.03, 0.03), rough=0.8)
    elif name == "carbon":
        m = mat(name, (0.035, 0.035, 0.04), metal=0.2, rough=0.35, coat=0.3)
    elif name == "cable":
        m = mat(name, (0.75, 0.72, 0.65), rough=0.7)
    else:
        raise KeyError(name)
    _M[name] = m
    return m


# ---------------------------------------------------------------- worlds
def world_space(stars=0.35, rot_z=0.0, tint=(1, 1, 1)):
    """Deep space: Milky Way panorama at low strength (exposure is set for sunlit hardware, so stars stay subtle)."""
    w = bpy.data.worlds.new("space"); bpy.context.scene.world = w; nt = _p(w)
    bg = nt.nodes["Background"]
    tc = node(nt, "ShaderNodeTexCoord", -1000, 0)
    mp = node(nt, "ShaderNodeMapping", -800, 0); mp.inputs["Rotation"].default_value = (0.4, 0, rot_z)
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    t = nt.nodes.new("ShaderNodeTexEnvironment"); t.location = (-550, 0)
    t.image = img(f"{ASSETS}/8k_stars_milky_way.jpg")
    nt.links.new(mp.outputs["Vector"], t.inputs["Vector"])
    g = node(nt, "ShaderNodeGamma", -300, 0, Gamma=1.6)
    nt.links.new(t.outputs["Color"], g.inputs["Color"])
    mix = node(nt, "ShaderNodeMix", -150, 0, _data_type="RGBA", _blend_type="MULTIPLY")
    mix.inputs[0].default_value = 1.0; mix.inputs[7].default_value = (*tint, 1)
    nt.links.new(g.outputs[0], mix.inputs[6]); nt.links.new(mix.outputs[2], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = stars
    # stars must not light the hardware: camera rays see them, everything else sees near-black
    lp = node(nt, "ShaderNodeLightPath", -300, 300)
    mixs = node(nt, "ShaderNodeMixShader", 200, 0)
    dark = node(nt, "ShaderNodeBackground", 0, -200, Color=(0.004, 0.005, 0.008, 1), Strength=1.0)
    out = nt.nodes["World Output"]
    nt.links.new(lp.outputs["Is Camera Ray"], mixs.inputs[0])
    nt.links.new(dark.outputs[0], mixs.inputs[1]); nt.links.new(bg.outputs[0], mixs.inputs[2])
    nt.links.new(mixs.outputs[0], out.inputs["Surface"])
    return w, bg, dark


def world_sky_earth(sun_elev_deg=25, sun_rot_deg=120, altitude=0.0, strength=1.0, air=1.0, aerosol=1.0):
    w = bpy.data.worlds.new("earth_sky"); bpy.context.scene.world = w; nt = _p(w)
    bg = nt.nodes["Background"]
    sk = nt.nodes.new("ShaderNodeTexSky"); sk.location = (-400, 0)
    sk.sky_type = "MULTIPLE_SCATTERING"; sk.sun_disc = True
    sk.sun_elevation = math.radians(sun_elev_deg); sk.sun_rotation = math.radians(sun_rot_deg)
    sk.altitude = altitude; sk.air_density = air; sk.aerosol_density = aerosol
    nt.links.new(sk.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = strength
    return w, sk, bg


def sun(name="sun", strength=5.0, color=(1, 0.97, 0.92), angle_deg=0.53, rot=(0.6, 0.0, 0.8)):
    d = bpy.data.lights.new(name, "SUN"); d.energy = strength; d.color = color; d.angle = math.radians(angle_deg)
    o = bpy.data.objects.new(name, d); o.rotation_euler = rot
    return link(o)


def aim_dir(o, direction):
    """Point an object's -Z (lights/cameras) along `direction`."""
    o.rotation_euler = Vector(direction).normalized().to_track_quat("-Z", "Y").to_euler()


def sun_from(direction_to_sun, **kw):
    s = sun(**kw); aim_dir(s, -Vector(direction_to_sun)); return s


# ---------------------------------------------------------------- planets
def _sun_term(nt, sun_dir, x=-900, y=400, soft=0.08):
    """Factor 0..1: how lit a point on a sphere is by the sun (day/night terminator), from the true normal."""
    geo = node(nt, "ShaderNodeNewGeometry", x - 300, y)
    dv = node(nt, "ShaderNodeVectorMath", x, y, _operation="DOT_PRODUCT")
    dv.inputs[1].default_value = tuple(Vector(sun_dir).normalized())
    nt.links.new(geo.outputs["Normal"], dv.inputs[0])
    mr = node(nt, "ShaderNodeMapRange", x + 200, y)
    mr.inputs["From Min"].default_value = -soft; mr.inputs["From Max"].default_value = soft * 2
    nt.links.new(dv.outputs["Value"], mr.inputs["Value"])
    return mr.outputs["Result"], dv.outputs["Value"]


def earth(R, loc=(0, 0, 0), sun_dir=(1, 0, 0), rot=(0, 0, 0), segs=256, clouds=True, atmo=True, night=True):
    """Textured Earth (Solar System Scope 8k, CC BY 4.0): day albedo, ocean gloss, city lights on the night side,
    a cloud shell that shadows nothing, and an additive limb-glow atmosphere shell."""
    root = empty("earth_root", loc); root.rotation_euler = rot
    e = sphere("earth", R, parent=root, segs=segs, rings=segs // 2)
    m = bpy.data.materials.new("earth"); nt = _p(m); b = nt.nodes["Principled BSDF"]
    day = tex_node(nt, f"{ASSETS}/8k_earth_daymap.jpg", -900, 200)
    spec = tex_node(nt, f"{ASSETS}/2k_earth_specular_map.tif", -900, -100, cs="Non-Color")
    nm = tex_node(nt, f"{ASSETS}/2k_earth_normal_map.tif", -900, -400, cs="Non-Color")
    hsv = node(nt, "ShaderNodeHueSaturation", -600, 200, Saturation=1.15, Value=0.95)
    nt.links.new(day.outputs["Color"], hsv.inputs["Color"]); nt.links.new(hsv.outputs["Color"], b.inputs["Base Color"])
    rr = node(nt, "ShaderNodeMapRange", -600, -100); rr.inputs["To Min"].default_value = 0.75; rr.inputs["To Max"].default_value = 0.22
    nt.links.new(spec.outputs["Color"], rr.inputs["Value"]); nt.links.new(rr.outputs["Result"], b.inputs["Roughness"])
    nmap = node(nt, "ShaderNodeNormalMap", -600, -400, Strength=0.6)
    nt.links.new(nm.outputs["Color"], nmap.inputs["Color"]); nt.links.new(nmap.outputs["Normal"], b.inputs["Normal"])
    if night:
        lit, _ = _sun_term(nt, sun_dir, -900, 600, soft=0.06)
        nl = tex_node(nt, f"{ASSETS}/8k_earth_nightmap.jpg", -900, 900)
        inv = node(nt, "ShaderNodeMath", -500, 600, _operation="SUBTRACT"); inv.inputs[0].default_value = 1.0
        nt.links.new(lit, inv.inputs[1])
        gm = node(nt, "ShaderNodeGamma", -600, 900, Gamma=2.2)
        nt.links.new(nl.outputs["Color"], gm.inputs["Color"])
        mul = node(nt, "ShaderNodeVectorMath", -300, 800, _operation="SCALE")
        nt.links.new(gm.outputs[0], mul.inputs[0]); nt.links.new(inv.outputs[0], mul.inputs["Scale"])
        tint = node(nt, "ShaderNodeMix", -150, 800, _data_type="RGBA", _blend_type="MULTIPLY")
        tint.inputs[0].default_value = 1.0; tint.inputs[7].default_value = (1.0, 0.62, 0.28, 1)
        nt.links.new(mul.outputs[0], tint.inputs[6])
        nt.links.new(tint.outputs[2], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.2
    b.inputs["Specular IOR Level"].default_value = 0.6
    if clouds == "inline":   # clouds painted onto the surface (no parallax, no extra transparent layer)
        ct = tex_node(nt, f"{ASSETS}/8k_earth_clouds.jpg", -900, -700, cs="Non-Color")
        cr = node(nt, "ShaderNodeMapRange", -600, -700); cr.inputs["From Min"].default_value = 0.2; cr.inputs["From Max"].default_value = 1.0
        nt.links.new(ct.outputs["Color"], cr.inputs["Value"])
        mx = node(nt, "ShaderNodeMix", -300, 200, _data_type="RGBA"); mx.inputs[7].default_value = (0.74, 0.75, 0.77, 1)
        nt.links.new(cr.outputs["Result"], mx.inputs[0]); nt.links.new(hsv.outputs["Color"], mx.inputs[6])
        nt.links.new(mx.outputs[2], b.inputs["Base Color"])
        mr = node(nt, "ShaderNodeMix", -300, -100); mr.inputs[3].default_value = 0.9
        nt.links.new(cr.outputs["Result"], mr.inputs[0]); nt.links.new(rr.outputs["Result"], mr.inputs[2])
        nt.links.new(mr.outputs[0], b.inputs["Roughness"])
    set_mat(e, m)
    parts = {"root": root, "earth": e}
    if clouds is True:
        c = sphere("clouds", R * 1.004, parent=root, segs=segs, rings=segs // 2)
        cm = bpy.data.materials.new("clouds"); nt = _p(cm); b = nt.nodes["Principled BSDF"]
        ct = tex_node(nt, f"{ASSETS}/8k_earth_clouds.jpg", -900, 0, cs="Non-Color")
        cr = node(nt, "ShaderNodeMapRange", -600, 0); cr.inputs["From Min"].default_value = 0.22; cr.inputs["From Max"].default_value = 1.0
        nt.links.new(ct.outputs["Color"], cr.inputs["Value"])
        b.inputs["Base Color"].default_value = (0.78, 0.79, 0.81, 1); b.inputs["Roughness"].default_value = 0.9
        nt.links.new(cr.outputs["Result"], b.inputs["Alpha"])
        set_mat(c, cm); c.visible_shadow = False
        parts["clouds"] = c
    if atmo:
        parts["atmo"] = atmosphere_shell("atmo", R * 1.018, root, sun_dir, (0.22, 0.48, 1.0), 1.6, 3.2, R)
    return parts


def atmosphere_shell(name, R, parent, sun_dir, color, strength, power, R0, sunset=(1.0, 0.45, 0.15)):
    """Additive limb glow: transparent + emission, shaped by c = |N.I| on the shell (0 at the shell's silhouette,
    ~sqrt(1-(R0/R)^2) where the line of sight grazes the planet's limb), weighted by daylight and tinted warm at the
    terminator. A cheap stand-in for a scattering volume that reads correctly from orbit."""
    a = sphere(name, R, parent=parent, segs=192, rings=96)
    m = bpy.data.materials.new(name); nt = _p(m); nt.nodes.remove(nt.nodes["Principled BSDF"])
    out = nt.nodes["Material Output"]
    geo = node(nt, "ShaderNodeNewGeometry", -1200, 0)
    dt = node(nt, "ShaderNodeVectorMath", -1000, 0, _operation="DOT_PRODUCT")
    nt.links.new(geo.outputs["Normal"], dt.inputs[0]); nt.links.new(geo.outputs["Incoming"], dt.inputs[1])
    ab = node(nt, "ShaderNodeMath", -850, 0, _operation="ABSOLUTE"); nt.links.new(dt.outputs["Value"], ab.inputs[0])
    cl = math.sqrt(max(1 - (R0 / R) ** 2, 1e-4))
    ramp = node(nt, "ShaderNodeValToRGB", -650, 0); cr = ramp.color_ramp; cr.interpolation = "B_SPLINE"
    cr.elements[0].position = 0.0; cr.elements[0].color = (0, 0, 0, 1)
    cr.elements[1].position = 1.0; cr.elements[1].color = (0.008, 0.008, 0.008, 1)
    for pos, v in [(cl * 0.3, 1.0), (cl * 0.85, 0.4), (cl * 1.6, 0.07), (0.55, 0.012)]:
        e = cr.elements.new(min(pos, 0.95)); e.color = (v, v, v, 1)
    nt.links.new(ab.outputs[0], ramp.inputs[0])
    lit, dotv = _sun_term(nt, sun_dir, -900, 400, soft=0.22)
    m1 = node(nt, "ShaderNodeMath", -350, 0, _operation="MULTIPLY")
    nt.links.new(ramp.outputs["Color"], m1.inputs[0]); nt.links.new(lit, m1.inputs[1])
    tr = node(nt, "ShaderNodeMapRange", -600, 300); tr.inputs["From Min"].default_value = -0.16; tr.inputs["From Max"].default_value = 0.07
    nt.links.new(dotv, tr.inputs["Value"])
    cm = node(nt, "ShaderNodeMix", -350, 300, _data_type="RGBA")
    cm.inputs[6].default_value = (*sunset, 1); cm.inputs[7].default_value = (*color, 1)
    nt.links.new(tr.outputs["Result"], cm.inputs[0])
    sm = node(nt, "ShaderNodeMath", -200, -100, _operation="MULTIPLY"); sm.inputs[1].default_value = strength
    nt.links.new(m1.outputs[0], sm.inputs[0])
    em = node(nt, "ShaderNodeEmission", -50, 100)
    nt.links.new(cm.outputs[2], em.inputs["Color"]); nt.links.new(sm.outputs[0], em.inputs["Strength"])
    tp = node(nt, "ShaderNodeBsdfTransparent", -50, -250)
    add = node(nt, "ShaderNodeAddShader", 150, 0)
    nt.links.new(em.outputs[0], add.inputs[0]); nt.links.new(tp.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], out.inputs["Surface"])
    set_mat(a, m); a.visible_shadow = False; a.visible_diffuse = False; a.visible_glossy = False
    a.visible_transmission = False
    return a


def mars(R, loc=(0, 0, 0), sun_dir=(1, 0, 0), rot=(0, 0, 0), segs=256, atmo=True, bump=0.6):
    root = empty("mars_root", loc); root.rotation_euler = rot
    p = sphere("mars", R, parent=root, segs=segs, rings=segs // 2)
    m = bpy.data.materials.new("mars"); nt = _p(m); b = nt.nodes["Principled BSDF"]
    t = tex_node(nt, f"{ASSETS}/8k_mars.jpg", -900, 0)
    hsv = node(nt, "ShaderNodeHueSaturation", -600, 0, Saturation=1.05, Value=0.9)
    nt.links.new(t.outputs["Color"], hsv.inputs["Color"]); nt.links.new(hsv.outputs["Color"], b.inputs["Base Color"])
    bw = node(nt, "ShaderNodeRGBToBW", -600, -300); nt.links.new(t.outputs["Color"], bw.inputs[0])
    bp = node(nt, "ShaderNodeBump", -400, -300, Strength=bump, Distance=R * 0.002)
    nt.links.new(bw.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = 0.92; b.inputs["Specular IOR Level"].default_value = 0.3
    set_mat(p, m)
    parts = {"root": root, "mars": p, "mat": m}
    if atmo:
        parts["atmo"] = atmosphere_shell("mars_atmo", R * 1.012, root, sun_dir, (0.95, 0.68, 0.45), 1.1, 4.0, R,
                                         sunset=(0.4, 0.55, 0.95))
    return parts


# ---------------------------------------------------------------- animation helpers
def kloc(o, pairs, interp="BEZIER"):
    for f, v in pairs:
        o.location = v; o.keyframe_insert("location", frame=f)
    _interp(o, interp)


def krot(o, pairs, interp="BEZIER", deg=True):
    for f, v in pairs:
        o.rotation_euler = [math.radians(x) for x in v] if deg else v; o.keyframe_insert("rotation_euler", frame=f)
    _interp(o, interp)


def kscale(o, pairs, interp="BEZIER"):
    for f, v in pairs:
        o.scale = v if hasattr(v, "__len__") else (v, v, v); o.keyframe_insert("scale", frame=f)
    _interp(o, interp)


def kprop(owner, path, pairs, interp="BEZIER", index=-1):
    for f, v in pairs:
        if index >= 0:
            getattr(owner, path)[index] = v; owner.keyframe_insert(path, index=index, frame=f)
        else:
            setattr(owner, path, v); owner.keyframe_insert(path, frame=f)
    _interp(owner, interp)


def kinput(sock, pairs, interp="BEZIER"):
    """Key a node socket default_value."""
    for f, v in pairs:
        sock.default_value = v; sock.keyframe_insert("default_value", frame=f)
    idd = sock.id_data
    _interp(idd, interp)


def fcurves(id_data):
    ad = id_data.animation_data; out = []
    if not ad or not ad.action:
        return out
    for layer in ad.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                out += list(bag.fcurves)
    return out


def _interp(idd, interp):
    for fc in fcurves(idd):
        for kp in fc.keyframe_points:
            if kp.interpolation != "CONSTANT" or interp == "CONSTANT":
                pass
    # set only keys that were just added with default interpolation
    for fc in fcurves(idd):
        for kp in fc.keyframe_points:
            if interp == "LINEAR":
                kp.interpolation = "LINEAR"
            elif interp == "CONSTANT":
                kp.interpolation = "CONSTANT"
            else:
                if kp.interpolation not in ("LINEAR", "CONSTANT"):
                    kp.interpolation = "BEZIER"; kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"


def linear_all(idd):
    for fc in fcurves(idd):
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"


def noise_on(idd, path_prefix="rotation_euler", strength=0.003, scale=8.0, seed=0, f0=None, f1=None):
    for i, fc in enumerate(fcurves(idd)):
        if fc.data_path.startswith(path_prefix):
            m = fc.modifiers.new("NOISE"); m.strength = strength; m.scale = scale; m.phase = 17.0 * (i + 1) + seed * 3.1
            if f0 is not None:
                m.use_restricted_range = True; m.frame_start = f0; m.frame_end = f1
                m.blend_in = 3; m.blend_out = 3


def frame_driver(sock, expr="frame/24"):
    """Drive a socket by time (flicker/turbulence): e.g. W of a 4D noise."""
    d = sock.driver_add("default_value").driver; d.expression = expr
    return d
