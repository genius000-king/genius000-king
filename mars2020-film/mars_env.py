"""Jezero Crater environment: multi-scale terrain (sand ripples, layered outcrop slabs, small craters, the crater
rim on the horizon), three populations of scanned-texture rocks instanced by particle systems, regolith shading
with masks baked into the mesh, a dust-haze that matches the sky, and a calibrated Martian sky + sun."""
import math, random
import numpy as np
import bpy
from mathutils import Vector
import lib as L
from lib import node

PH = L.ASSETS + "/ph"

# Jezero horizon/haze colour (linear). Sky, terrain haze and dust all derive from these.
HAZE = (0.60, 0.39, 0.235)
ZENITH = (0.20, 0.115, 0.065)


# ------------------------------------------------------------------ numpy gradient noise
def _perlin(x, y, seed=0):
    rng = np.random.default_rng(seed)
    perm = rng.permutation(256); perm = np.concatenate([perm, perm])
    ang = rng.uniform(0, 2 * np.pi, 256); gx, gy = np.cos(ang), np.sin(ang)
    xi = np.floor(x).astype(np.int64); yi = np.floor(y).astype(np.int64)
    xf = x - xi; yf = y - yi
    xi &= 255; yi &= 255
    def g(ix, iy, dx, dy):
        h = perm[perm[ix] + iy]
        return gx[h] * dx + gy[h] * dy
    u = xf * xf * xf * (xf * (xf * 6 - 15) + 10); v = yf * yf * yf * (yf * (yf * 6 - 15) + 10)
    n00 = g(xi, yi, xf, yf); n10 = g(xi + 1, yi, xf - 1, yf)
    n01 = g(xi, yi + 1, xf, yf - 1); n11 = g(xi + 1, yi + 1, xf - 1, yf - 1)
    return (n00 * (1 - u) + n10 * u) * (1 - v) + (n01 * (1 - u) + n11 * u) * v   # ~[-0.7, 0.7]


def fbm(x, y, oct=5, lac=2.0, gain=0.5, seed=0):
    a, f, s = 1.0, 1.0, 0.0
    for o in range(oct):
        s += a * _perlin(x * f, y * f, seed + o * 17); a *= gain; f *= lac
    return s


def ridged(x, y, oct=5, seed=0):
    a, f, s = 1.0, 1.0, 0.0
    for o in range(oct):
        n = 1 - np.abs(_perlin(x * f, y * f, seed + o * 31) * 1.4); s += a * n * n; a *= 0.5; f *= 2.0
    return s


# ------------------------------------------------------------------ height field
CRATERS = None


def _craters(seed=7):
    rnd = random.Random(seed); out = []
    for _ in range(140):
        r = 10 ** rnd.uniform(1.0, 2.7)        # 10 m .. 500 m, power-law-ish
        out.append((rnd.uniform(-14000, 14000), rnd.uniform(-14000, 14000), r))
    # a few near the landing site, kept clear of the origin
    out += [(38.0, 61.0, 7.0), (-46.0, -28.0, 4.0), (95.0, -36.0, 12.0), (-120, 90, 18.0), (210, 160, 35.0)]
    return out


def height(x, y, fine=1.0):
    """x, y numpy arrays (m). fine scales the near-field detail (0 for far terrain)."""
    global CRATERS
    if CRATERS is None:
        CRATERS = _craters()
    h = 40.0 * fbm(x * 0.00018, y * 0.00018, 5, seed=1)                      # plains undulation
    h += 6.0 * fbm(x * 0.002, y * 0.002, 4, seed=2)                          # hummocks
    # Jezero rim: ring ~17-30 km away (landing site sits ~west of centre); jagged ridged noise on top
    r = np.hypot(x - 6000.0, y + 2500.0)
    ring = np.exp(-((r - 24000.0) / 3200.0) ** 2)
    h += ring * (650.0 + 450.0 * ridged(x * 0.00025, y * 0.00025, 5, seed=3))
    # western delta scarp (a 40-60 m step a few km away)
    dlt = (x * 0.8 + y * 0.6 + 3200.0) / 420.0
    h += 45.0 / (1 + np.exp(-dlt)) * (0.7 + 0.3 * fbm(x * 0.001, y * 0.001, 3, seed=4))
    for cx, cy, cr in CRATERS:
        d = np.hypot(x - cx, y - cy) / cr
        m = d < 2.2
        if not m.any():
            continue
        dd = d[m]
        h[m] += cr * (0.10 * np.exp(-((dd - 1.0) / 0.22) ** 2) - 0.22 * np.exp(-(dd / 0.72) ** 2.2))
    if fine:
        # sand ripples: crests ~0.06 m high, ~0.9 m apart, direction warped; only in sandy lows
        warp = fbm(x * 0.03, y * 0.03, 3, seed=5) * 4.0
        rip = np.abs(np.sin((x * 0.86 + y * 0.5) * (2 * np.pi / 0.9) + warp)) ** 1.5
        sand = mask_sand(x, y)
        h += fine * sand * 0.06 * rip
        # layered outcrop slabs ("paver stones"): terraced fbm, only where rocky
        rock = mask_rock(x, y)
        t = fbm(x * 0.06, y * 0.06, 4, seed=6) * 6.0
        terr = (np.floor(t) + np.clip((t - np.floor(t) - 0.75) * 4, 0, 1)) * 0.07
        h += fine * rock * (terr + 0.12)
        h += fine * 0.18 * fbm(x * 0.12, y * 0.12, 5, seed=7) + fine * 0.025 * fbm(x * 1.6, y * 1.6, 3, seed=8)
    return h


def mask_sand(x, y):
    return np.clip((fbm(x * 0.025, y * 0.025, 4, seed=11) + 0.05) * 3.0 + 0.5, 0, 1)


def mask_rock(x, y):
    return np.clip((fbm(x * 0.02, y * 0.02, 4, seed=12) - 0.08) * 4.0, 0, 1) * (1 - mask_sand(x, y) * 0.7)


# ------------------------------------------------------------------ meshes
def _grid_mesh(name, X, Y, Z, cols=None):
    N1, N2 = X.shape
    verts = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)
    idx = np.arange(N1 * N2).reshape(N1, N2)
    a = idx[:-1, :-1].ravel(); b = idx[:-1, 1:].ravel(); c = idx[1:, 1:].ravel(); d = idx[1:, :-1].ravel()
    faces = np.stack([a, b, c, d], 1)
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(verts)); me.vertices.foreach_set("co", verts.astype(np.float32).ravel())
    me.loops.add(len(faces) * 4); me.loops.foreach_set("vertex_index", faces.astype(np.int32).ravel())
    me.polygons.add(len(faces)); me.polygons.foreach_set("loop_start", np.arange(0, len(faces) * 4, 4, dtype=np.int32))
    me.update(calc_edges=True)
    if cols is not None:
        for nm, arr in cols.items():
            at = me.attributes.new(nm, "FLOAT", "POINT"); at.data.foreach_set("value", arr.astype(np.float32).ravel())
    me.shade_smooth()
    o = bpy.data.objects.new(name, me); L.link(o)
    return o


def mars_surface(near=80.0, near_res=560, far=60000.0, far_res=420, clear=(0.0, 0.0, 3.0), rocks=True, seed=21):
    """near patch (fine detail, masks as attributes, rocks) + a centre-dense far grid out to the horizon."""
    P = {}
    # ---- far grid: quadratic spacing, dense in the middle; sunk under the near patch
    u = np.linspace(-1, 1, far_res + 1)
    s = np.sign(u) * (np.abs(u) ** 2.2) * far / 2
    X, Y = np.meshgrid(s, s)
    Z = height(X, Y, fine=0.0)
    inside = np.clip((near / 2 - 2 - np.maximum(np.abs(X), np.abs(Y))) / 4.0, 0, 1)
    Z -= inside * 1.5
    P["far"] = _grid_mesh("terrain_far", X, Y, Z, {"sand": mask_sand(X, Y), "rock": mask_rock(X, Y)})
    # ---- near patch: detail fades out toward the edges so it meets the far grid
    g = np.linspace(-near / 2, near / 2, near_res + 1)
    X, Y = np.meshgrid(g, g)
    edge = np.clip((near / 2 - np.maximum(np.abs(X), np.abs(Y))) / 6.0, 0, 1)
    Z = height(X, Y, fine=1.0) * 1.0
    Zc = height(X, Y, fine=0.0)
    Z = Zc + (Z - Zc) * edge
    # flatten slightly where the rover lands (it landed on a fairly flat spot)
    cx, cy, cr = clear
    fl = np.exp(-((np.hypot(X - cx, Y - cy)) / (cr * 1.4)) ** 2)
    Z = Z * (1 - 0.6 * fl) + height(np.array([[cx]]), np.array([[cy]]), 0.0)[0, 0] * 0.6 * fl
    sand = mask_sand(X, Y); rock = mask_rock(X, Y)
    P["near"] = _grid_mesh("terrain_near", X, Y, Z, {"sand": sand, "rock": rock,
                                                     "clear": 1 - np.exp(-((np.hypot(X - cx, Y - cy)) / cr) ** 4)})
    mat_near = ground_mat("ground_near", tile=2.4)
    mat_far = ground_mat("ground_far", tile=9.0, far=True)
    L.set_mat(P["near"], mat_near); L.set_mat(P["far"], mat_far)
    P["mat_near"] = mat_near; P["mat_far"] = mat_far

    def hfn(x, y):
        x = np.atleast_1d(np.asarray(x, float)); y = np.atleast_1d(np.asarray(y, float))
        z = height(x, y, 1.0); zc = height(x, y, 0.0)
        e = np.clip((near / 2 - np.maximum(np.abs(x), np.abs(y))) / 6.0, 0, 1)
        z = zc + (z - zc) * e
        f = np.exp(-((np.hypot(x - cx, y - cy)) / (cr * 1.4)) ** 2)
        z = z * (1 - 0.6 * f) + height(np.array([cx]), np.array([cy]), 0.0)[0] * 0.6 * f
        return float(z[0]) if z.size == 1 else z
    P["h"] = hfn
    if rocks:
        P["rocks"] = scatter_rocks(P["near"], seed)
    return P


# ------------------------------------------------------------------ rocks
def rock_mat():
    if "rock_scan" in bpy.data.materials:
        return bpy.data.materials["rock_scan"]
    m = bpy.data.materials.new("rock_scan"); nt = L._p(m); b = nt.nodes["Principled BSDF"]
    tc = node(nt, "ShaderNodeTexCoord", -1400, 0)
    mp = node(nt, "ShaderNodeMapping", -1200, 0); mp.inputs["Scale"].default_value = (1.2, 1.2, 1.2)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    d = L.tex_node(nt, f"{PH}/rock_boulder_dry_diff.jpg", -950, 200, proj="BOX")
    n = L.tex_node(nt, f"{PH}/rock_boulder_dry_nor.jpg", -950, -150, cs="Non-Color", proj="BOX")
    r = L.tex_node(nt, f"{PH}/rock_boulder_dry_rough.jpg", -950, -450, cs="Non-Color", proj="BOX")
    for t in (d, n, r):
        t.projection_blend = 0.3; nt.links.new(mp.outputs["Vector"], t.inputs["Vector"])
    # basalt grey under a red dust coat; dust settles on the upward faces
    bw = node(nt, "ShaderNodeRGBToBW", -700, 200); nt.links.new(d.outputs["Color"], bw.inputs[0])
    rock_c = node(nt, "ShaderNodeMix", -500, 300, _data_type="RGBA", _blend_type="MULTIPLY"); rock_c.inputs[0].default_value = 1.0
    nt.links.new(bw.outputs[0], rock_c.inputs[6]); rock_c.inputs[7].default_value = (0.42, 0.30, 0.24, 1)
    geo = node(nt, "ShaderNodeNewGeometry", -900, 600)
    sz = node(nt, "ShaderNodeSeparateXYZ", -700, 600); nt.links.new(geo.outputs["Normal"], sz.inputs[0])
    nz = node(nt, "ShaderNodeTexNoise", -900, 800, Scale=6.0, Detail=4.0); nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    ad = node(nt, "ShaderNodeMath", -500, 650, _operation="ADD"); nt.links.new(sz.outputs["Z"], ad.inputs[0]); nt.links.new(nz.outputs["Fac"], ad.inputs[1])
    dm = node(nt, "ShaderNodeMapRange", -350, 650); dm.inputs["From Min"].default_value = 0.85; dm.inputs["From Max"].default_value = 1.35
    nt.links.new(ad.outputs[0], dm.inputs["Value"])
    dust = node(nt, "ShaderNodeMix", -200, 300, _data_type="RGBA"); nt.links.new(dm.outputs["Result"], dust.inputs[0])
    nt.links.new(rock_c.outputs[2], dust.inputs[6]); dust.inputs[7].default_value = (0.50, 0.27, 0.14, 1)
    nt.links.new(dust.outputs[2], b.inputs["Base Color"])
    nm = node(nt, "ShaderNodeNormalMap", -500, -150, Strength=1.5); nt.links.new(n.outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    rr = node(nt, "ShaderNodeMapRange", -500, -450); rr.inputs["To Min"].default_value = 0.7; rr.inputs["To Max"].default_value = 0.95
    nt.links.new(r.outputs["Color"], rr.inputs["Value"]); nt.links.new(rr.outputs["Result"], b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.35
    return m


def rock_protos(n=8, seed=5, coll_name="rock_protos"):
    coll = bpy.data.collections.new(coll_name)
    bpy.context.scene.collection.children.link(coll)
    rnd = random.Random(seed); m = rock_mat(); out = []
    for k in range(n):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.0)
        o = bpy.context.active_object; o.name = f"{coll_name}{k}"
        for c in list(o.users_collection):
            c.objects.unlink(o)
        coll.objects.link(o)
        t1 = bpy.data.textures.new(f"rt_v{k}", "VORONOI"); t1.noise_scale = rnd.uniform(0.6, 1.1); t1.distance_metric = "DISTANCE"
        d1 = o.modifiers.new("d1", "DISPLACE"); d1.texture = t1; d1.strength = rnd.uniform(0.35, 0.6); d1.texture_coords = "LOCAL"
        t2 = bpy.data.textures.new(f"rt_c{k}", "CLOUDS"); t2.noise_scale = 0.35; t2.noise_depth = 3
        d2 = o.modifiers.new("d2", "DISPLACE"); d2.texture = t2; d2.strength = 0.12; d2.texture_coords = "LOCAL"
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.modifier_apply(modifier="d1"); bpy.ops.object.modifier_apply(modifier="d2")
        # flatten the base (rocks sit partly buried) and squash: slabby or blocky
        me = o.data
        sx, sy, sz = 1.0, rnd.uniform(0.55, 0.95), rnd.uniform(0.35, 0.75)
        for v in me.vertices:
            v.co.x *= sx; v.co.y *= sy; v.co.z *= sz
            if v.co.z < -0.15 * sz:
                v.co.z = -0.15 * sz + (v.co.z + 0.15 * sz) * 0.2
        me.update(); me.shade_smooth()
        L.set_mat(o, m)
        o.location = (0, 0, 0)
        out.append(o)
    coll.hide_render = False
    # keep prototypes out of the shot: move the collection off-scene via an exclusion on the view layer
    lc = bpy.context.view_layer.layer_collection.children[coll.name]; lc.exclude = True
    return coll


def _particles(obj, name, coll, count, size, rand, seed, vgroup=None, min_frac=0.0):
    mod = obj.modifiers.new(name, "PARTICLE_SYSTEM")
    ps = obj.particle_systems[-1]; ps.seed = seed
    st = ps.settings; st.name = name
    st.type = "HAIR"; st.use_advanced_hair = True; st.count = count; st.hair_length = 1.0
    st.emit_from = "FACE"; st.use_emit_random = True; st.use_even_distribution = True
    st.render_type = "COLLECTION"; st.instance_collection = coll; st.use_collection_pick_random = True
    st.particle_size = size; st.size_random = rand
    st.use_rotations = True; st.rotation_mode = "NOR"; st.rotation_factor_random = 0.12
    st.phase_factor_random = 2.0
    st.use_rotation_instance = False
    if vgroup:
        ps.vertex_group_density = vgroup
    return ps


def scatter_rocks(near, seed=21):
    coll = rock_protos(8, seed)
    me = near.data
    # density vertex groups from the baked masks (rocks gather on outcrops, avoid the landing spot)
    rock = np.zeros(len(me.vertices), np.float32); me.attributes["rock"].data.foreach_get("value", rock)
    clear = np.zeros(len(me.vertices), np.float32); me.attributes["clear"].data.foreach_get("value", clear)
    sand = np.zeros(len(me.vertices), np.float32); me.attributes["sand"].data.foreach_get("value", sand)
    def vg(name, w):
        g = near.vertex_groups.new(name=name)
        w = np.clip(w, 0, 1)
        for lvl in np.linspace(0.05, 1.0, 20):    # bucket assignment (fast enough, avoids 300k python calls)
            sel = np.nonzero((w > lvl - 0.05) & (w <= lvl))[0].tolist()
            if sel:
                g.add(sel, float(lvl), "REPLACE")
        return name
    vg("vg_boulder", (0.25 + rock) * clear)
    vg("vg_cobble", (0.35 + 0.65 * rock) * clear * (1 - 0.6 * sand))
    vg("vg_pebble", (0.6 + 0.4 * (1 - sand)) * np.clip(clear + 0.4, 0, 1))
    _particles(near, "boulders", coll, 260, 0.32, 0.8, seed, "vg_boulder")
    _particles(near, "cobbles", coll, 6000, 0.085, 0.75, seed + 1, "vg_cobble")
    _particles(near, "pebbles", coll, 25000, 0.024, 0.7, seed + 2, "vg_pebble")
    return coll


# ------------------------------------------------------------------ regolith material
def ground_mat(name, tile=2.4, far=False):
    m = bpy.data.materials.new(name); nt = L._p(m); b = nt.nodes["Principled BSDF"]
    out = nt.nodes["Material Output"]
    tc = node(nt, "ShaderNodeTexCoord", -2000, 0)
    def tiled(tex, scale, y, rot=0.0):
        mp = node(nt, "ShaderNodeMapping", -1700, y); mp.inputs["Scale"].default_value = (1 / scale,) * 3
        mp.inputs["Rotation"].default_value = (0, 0, rot)
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        d = L.tex_node(nt, f"{PH}/{tex}_diff.jpg", -1450, y)
        n = L.tex_node(nt, f"{PH}/{tex}_nor.jpg", -1450, y - 280, cs="Non-Color")
        for t in (d, n):
            nt.links.new(mp.outputs["Vector"], t.inputs["Vector"])
        return d, n
    sand_d, sand_n = tiled("gravelly_sand", tile, 900)
    rock_d, rock_n = tiled("rocks_ground_02", tile * 1.3, 300, 0.7)
    slab_d, slab_n = tiled("dry_riverbed_rock", tile * 2.2, -300, 1.9)
    a_s = node(nt, "ShaderNodeAttribute", -1450, 1300, _attribute_name="sand")
    a_r = node(nt, "ShaderNodeAttribute", -1450, 1150, _attribute_name="rock")
    # break up the masks with noise so transitions are organic
    bn = node(nt, "ShaderNodeTexNoise", -1450, 1500, Scale=0.6, Detail=6.0); nt.links.new(tc.outputs["Object"], bn.inputs["Vector"])
    def sharpen(sock, y):
        ad = node(nt, "ShaderNodeMath", -1200, y, _operation="ADD"); nt.links.new(sock, ad.inputs[0]); nt.links.new(bn.outputs["Fac"], ad.inputs[1])
        mr = node(nt, "ShaderNodeMapRange", -1050, y); mr.inputs["From Min"].default_value = 0.85; mr.inputs["From Max"].default_value = 1.25
        nt.links.new(ad.outputs[0], mr.inputs["Value"]); return mr.outputs["Result"]
    ks = sharpen(a_s.outputs["Fac"], 1300); kr = sharpen(a_r.outputs["Fac"], 1150)
    def mix3(base, top1, k1, top2, k2, y, dt="RGBA"):
        m1 = node(nt, "ShaderNodeMix", -850, y, _data_type="RGBA"); nt.links.new(k1, m1.inputs[0])
        nt.links.new(base, m1.inputs[6]); nt.links.new(top1, m1.inputs[7])
        m2 = node(nt, "ShaderNodeMix", -700, y, _data_type="RGBA"); nt.links.new(k2, m2.inputs[0])
        nt.links.new(m1.outputs[2], m2.inputs[6]); nt.links.new(top2, m2.inputs[7]); return m2.outputs[2]
    col = mix3(rock_d.outputs["Color"], sand_d.outputs["Color"], ks, slab_d.outputs["Color"], kr, 600)
    nrm = mix3(rock_n.outputs["Color"], sand_n.outputs["Color"], ks, slab_n.outputs["Color"], kr, 0)
    # regolith colour: luminance -> Martian palette (keeps the scan's light/dark structure)
    bw = node(nt, "ShaderNodeRGBToBW", -550, 600); nt.links.new(col, bw.inputs[0])
    rp = node(nt, "ShaderNodeValToRGB", -400, 600); cr = rp.color_ramp
    cr.elements[0].position = 0.02; cr.elements[0].color = (0.055, 0.030, 0.020, 1)
    cr.elements[1].position = 0.75; cr.elements[1].color = (0.70, 0.36, 0.17, 1)
    e = cr.elements.new(0.30); e.color = (0.30, 0.14, 0.065, 1)
    nt.links.new(bw.outputs[0], rp.inputs[0])
    # large-scale albedo: dark basaltic sand streaks vs bright dust
    lb = node(nt, "ShaderNodeTexNoise", -700, 900, Scale=0.012 if far else 0.05, Detail=6.0, Roughness=0.6)
    nt.links.new(tc.outputs["Object"], lb.inputs["Vector"])
    lr = node(nt, "ShaderNodeMapRange", -550, 900); lr.inputs["To Min"].default_value = 0.72; lr.inputs["To Max"].default_value = 1.2
    nt.links.new(lb.outputs["Fac"], lr.inputs["Value"])
    sc = node(nt, "ShaderNodeVectorMath", -250, 600, _operation="SCALE"); nt.links.new(rp.outputs["Color"], sc.inputs[0])
    nt.links.new(lr.outputs["Result"], sc.inputs["Scale"])
    nt.links.new(sc.outputs[0], b.inputs["Base Color"])
    nm = node(nt, "ShaderNodeNormalMap", -500, 0, Strength=1.4 if not far else 0.8); nt.links.new(nrm, nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = 0.93; b.inputs["Specular IOR Level"].default_value = 0.3
    # aerial perspective: blend toward the sky's horizon colour with distance (matches world exactly)
    cd = node(nt, "ShaderNodeCameraData", -500, -500)
    hz = node(nt, "ShaderNodeMapRange", -300, -500); hz.inputs["From Min"].default_value = 150.0
    hz.inputs["From Max"].default_value = 26000.0; hz.inputs["To Max"].default_value = 0.92
    hz.interpolation_type = "SMOOTHSTEP"; hz.name = "haze_range"
    nt.links.new(cd.outputs["View Distance"], hz.inputs["Value"])
    pw = node(nt, "ShaderNodeMath", -150, -500, _operation="POWER"); pw.inputs[1].default_value = 0.7
    nt.links.new(hz.outputs["Result"], pw.inputs[0])
    em = node(nt, "ShaderNodeEmission", 0, -300, Color=(*HAZE, 1), Strength=1.0); em.name = "haze_emit"
    mx = node(nt, "ShaderNodeMixShader", 250, 0); nt.links.new(pw.outputs[0], mx.inputs[0])
    nt.links.new(b.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return m


def set_haze(strength, far=None):
    """Keep terrain haze equal to the sky's brightness (call with the world strength). far = distance (m) of full
    haze; looking down from altitude the dust column is thinner, so EDL shots push it out."""
    for m in bpy.data.materials:
        if m.node_tree and "haze_emit" in m.node_tree.nodes:
            m.node_tree.nodes["haze_emit"].inputs["Strength"].default_value = strength
            if far:
                m.node_tree.nodes["haze_range"].inputs["From Max"].default_value = far


# ------------------------------------------------------------------ sky
def world_mars_sky(sun_dir, strength=1.0):
    """Daytime Martian sky: butterscotch at the horizon, darker brown overhead, a pale blue-white aureole around
    the Sun (forward scattering by fine dust), camera-only stars invisible. Lights the scene with the same colour."""
    w = bpy.data.worlds.new("mars_sky"); bpy.context.scene.world = w; nt = L._p(w)
    bg = nt.nodes["Background"]
    tc = node(nt, "ShaderNodeTexCoord", -1300, 0)
    nrm = node(nt, "ShaderNodeVectorMath", -1100, 0, _operation="NORMALIZE"); nt.links.new(tc.outputs["Generated"], nrm.inputs[0])
    sep = node(nt, "ShaderNodeSeparateXYZ", -900, 0); nt.links.new(nrm.outputs[0], sep.inputs[0])
    el = node(nt, "ShaderNodeMapRange", -700, 0); el.inputs["From Min"].default_value = -0.02; el.inputs["From Max"].default_value = 1.0
    nt.links.new(sep.outputs["Z"], el.inputs["Value"])
    rp = node(nt, "ShaderNodeValToRGB", -500, 0); cr = rp.color_ramp; cr.interpolation = "EASE"
    cr.elements[0].color = (*HAZE, 1); cr.elements[1].color = (*ZENITH, 1)
    e = cr.elements.new(0.08); e.color = (HAZE[0] * 0.93, HAZE[1] * 0.9, HAZE[2] * 0.88, 1)
    e = cr.elements.new(0.35); e.color = (0.36, 0.22, 0.13, 1)
    nt.links.new(el.outputs["Result"], rp.inputs[0])
    dt = node(nt, "ShaderNodeVectorMath", -900, -300, _operation="DOT_PRODUCT")
    dt.inputs[1].default_value = tuple(Vector(sun_dir).normalized()); nt.links.new(nrm.outputs[0], dt.inputs[0])
    cl = node(nt, "ShaderNodeMath", -750, -300, _operation="MAXIMUM"); cl.inputs[1].default_value = 0.0
    nt.links.new(dt.outputs["Value"], cl.inputs[0])
    p1 = node(nt, "ShaderNodeMath", -600, -300, _operation="POWER"); p1.inputs[1].default_value = 60.0
    nt.links.new(cl.outputs[0], p1.inputs[0])
    p2 = node(nt, "ShaderNodeMath", -600, -450, _operation="POWER"); p2.inputs[1].default_value = 6.0
    nt.links.new(cl.outputs[0], p2.inputs[0])
    hm = node(nt, "ShaderNodeMath", -450, -450, _operation="MULTIPLY"); hm.inputs[1].default_value = 0.35
    nt.links.new(p2.outputs[0], hm.inputs[0])
    a1 = node(nt, "ShaderNodeMix", -300, -100, _data_type="RGBA", _blend_type="ADD")
    nt.links.new(hm.outputs[0], a1.inputs[0]); nt.links.new(rp.outputs["Color"], a1.inputs[6]); a1.inputs[7].default_value = (0.9, 0.62, 0.42, 1)
    a2 = node(nt, "ShaderNodeMix", -150, -100, _data_type="RGBA", _blend_type="ADD")
    nt.links.new(p1.outputs[0], a2.inputs[0]); nt.links.new(a1.outputs[2], a2.inputs[6]); a2.inputs[7].default_value = (0.75, 0.85, 1.0, 1)
    nt.links.new(a2.outputs[2], bg.inputs["Color"]); bg.inputs["Strength"].default_value = strength
    set_haze(strength)
    return w, bg


def mars_sun(sun_dir, strength=2.6):
    """Mars receives ~43% of Earth's sunlight; disc 0.35 deg. Colour slightly warmed by the dusty air."""
    return L.sun_from(sun_dir, name="mars_sun", strength=strength, color=(1.0, 0.92, 0.82), angle_deg=0.35)
