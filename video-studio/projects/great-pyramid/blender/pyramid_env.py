"""Giza environment around the Khufu set: dune sea, queens' pyramids, mastaba fields, causeway, temple pavement,
scanned desert rocks (Poly Haven CC0), the hero-block workshop (sledge, ropes, wet sand, water jar, mallet)
and torch lights for the interior close-ups.
Layout is an informed approximation of the plateau (K: positions are not survey-accurate); it serves scale and
context, not mapping. Everything inside |x|,|y| < 230 (the bedrock drawer) is parented to the drawer half it
sits on, so the section reveal carries it away."""
import bpy, bmesh, math, os, random
from mathutils import Vector, noise
import studio_bpy as sb
import pyramid_set as ps

ASSETS = "/home/user/genius000-king/video-studio/projects/great-pyramid/assets"
MODELS = f"{ASSETS}/models"


def tex2(name, kind):
    return f"{ASSETS}/tex/{name}/{name}/{name}_{kind}_2k.jpg"


# ------------------------------------------------------------------ materials
def mat_dune():
    """Golden dune sand: scan texture near, big tonal waves far, wind ripples in the bump, lee slopes darker."""
    m = bpy.data.materials.new("DuneSand"); m.use_nodes = True
    nt = m.node_tree; L = nt.links; bsdf = nt.nodes["Principled BSDF"]; N = ps.node
    tc = N(nt, "ShaderNodeTexCoord", (-1600, 0))
    mp = N(nt, "ShaderNodeMapping", (-1400, 200)); mp.inputs["Scale"].default_value = (0.3, 0.3, 0.3)
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    dif = ps.img_box(nt, tex2("sand_01", "diff"), mp.outputs[0], (-1100, 400))
    nor = ps.img_box(nt, tex2("sand_01", "nor_gl"), mp.outputs[0], (-1100, 100), noncolor=True)
    nm = N(nt, "ShaderNodeNormalMap", (-800, 100)); nm.inputs["Strength"].default_value = 0.6
    L.new(nor.outputs["Color"], nm.inputs["Color"])
    # wind ripples: stretched, distorted bands (~0.25 m wavelength) -> bump
    rp = N(nt, "ShaderNodeMapping", (-1400, -300)); rp.inputs["Scale"].default_value = (1.0, 4.0, 1.0)
    rp.inputs["Rotation"].default_value = (0, 0, math.radians(18))
    L.new(tc.outputs["Object"], rp.inputs["Vector"])
    wv = N(nt, "ShaderNodeTexWave", (-1150, -300)); wv.wave_type = "BANDS"; wv.bands_direction = "Y"
    wv.inputs["Scale"].default_value = 1.0; wv.inputs["Distortion"].default_value = 6.0; wv.inputs["Detail"].default_value = 3.0
    wv.inputs["Detail Scale"].default_value = 0.4
    L.new(rp.outputs[0], wv.inputs["Vector"])
    bp = N(nt, "ShaderNodeBump", (-600, -200)); bp.inputs["Strength"].default_value = 0.35; bp.inputs["Distance"].default_value = 0.03
    L.new(wv.outputs["Fac"], bp.inputs["Height"]); L.new(nm.outputs["Normal"], bp.inputs["Normal"])
    L.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    # far tonal variation + slope darkening (steep lee faces carry finer, darker sand)
    big = N(nt, "ShaderNodeTexNoise", (-1100, 700)); big.inputs["Scale"].default_value = 0.0012; big.inputs["Detail"].default_value = 6
    L.new(tc.outputs["Object"], big.inputs["Vector"])
    ramp = N(nt, "ShaderNodeValToRGB", (-850, 700))
    ramp.color_ramp.elements[0].color = (0.95, 0.80, 0.60, 1); ramp.color_ramp.elements[1].color = (1.30, 1.12, 0.86, 1)
    L.new(big.outputs["Fac"], ramp.inputs[0])
    geo = N(nt, "ShaderNodeNewGeometry", (-1100, 950))
    sep = N(nt, "ShaderNodeSeparateXYZ", (-900, 950)); L.new(geo.outputs["Normal"], sep.inputs[0])
    sl = N(nt, "ShaderNodeMapRange", (-700, 950)); sl.inputs["From Min"].default_value = 0.80; sl.inputs["From Max"].default_value = 0.98
    sl.inputs["To Min"].default_value = 0.80; sl.inputs["To Max"].default_value = 1.0
    L.new(sep.outputs[2], sl.inputs["Value"])
    m1 = N(nt, "ShaderNodeMix", (-500, 500), data_type="RGBA", blend_type="MULTIPLY"); m1.inputs[0].default_value = 1.0
    L.new(dif.outputs["Color"], m1.inputs[6]); L.new(ramp.outputs[0], m1.inputs[7])
    m2 = N(nt, "ShaderNodeMix", (-300, 500), data_type="RGBA", blend_type="MULTIPLY"); m2.inputs[0].default_value = 1.0
    L.new(m1.outputs[2], m2.inputs[6]); L.new(sl.outputs[0], m2.inputs[7])
    hs = N(nt, "ShaderNodeHueSaturation", (-100, 500)); hs.inputs["Saturation"].default_value = 1.05; hs.inputs["Value"].default_value = 1.05
    L.new(m2.outputs[2], hs.inputs["Color"]); L.new(hs.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.96
    return m


def mat_wood():
    m = bpy.data.materials.new("SunWood"); m.use_nodes = True
    nt = m.node_tree; L = nt.links; bsdf = nt.nodes["Principled BSDF"]; N = ps.node
    tc = N(nt, "ShaderNodeTexCoord", (-1200, 0))
    mp = N(nt, "ShaderNodeMapping", (-1000, 0)); mp.inputs["Scale"].default_value = (0.7, 0.7, 0.7)
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    dif = ps.img_box(nt, tex2("rough_wood", "diff"), mp.outputs[0], (-700, 200))
    nor = ps.img_box(nt, tex2("rough_wood", "nor_gl"), mp.outputs[0], (-700, -100), noncolor=True)
    nm = N(nt, "ShaderNodeNormalMap", (-400, -100)); nm.inputs["Strength"].default_value = 1.0
    L.new(nor.outputs["Color"], nm.inputs["Color"]); L.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    hs = N(nt, "ShaderNodeHueSaturation", (-400, 200)); hs.inputs["Saturation"].default_value = 0.7; hs.inputs["Value"].default_value = 1.25
    L.new(dif.outputs["Color"], hs.inputs["Color"]); L.new(hs.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.85
    return m


def mat_rope():
    m = bpy.data.materials.new("Rope"); m.use_nodes = True
    nt = m.node_tree; L = nt.links; bsdf = nt.nodes["Principled BSDF"]; N = ps.node
    tc = N(nt, "ShaderNodeTexCoord", (-900, 0))
    wv = N(nt, "ShaderNodeTexWave", (-650, 0)); wv.wave_type = "BANDS"; wv.bands_direction = "DIAGONAL"
    wv.inputs["Scale"].default_value = 30.0; wv.inputs["Distortion"].default_value = 1.5
    L.new(tc.outputs["UV"], wv.inputs["Vector"])
    ramp = N(nt, "ShaderNodeValToRGB", (-400, 0))
    ramp.color_ramp.elements[0].color = (0.18, 0.12, 0.06, 1); ramp.color_ramp.elements[1].color = (0.55, 0.42, 0.25, 1)
    L.new(wv.outputs["Fac"], ramp.inputs[0]); L.new(ramp.outputs[0], bsdf.inputs["Base Color"])
    bp = N(nt, "ShaderNodeBump", (-200, -200)); bp.inputs["Strength"].default_value = 0.6
    L.new(wv.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.9
    return m


def tint_imported(objs, sat=0.55, val=1.1, hue=0.51):
    """Pull scanned rocks toward Giza limestone: desaturate, lift, nudge hue warm."""
    done = set()
    for o in objs:
        if o.type != "MESH":
            continue
        for slot in o.material_slots:
            m = slot.material
            if not m or m.name in done or not m.use_nodes:
                continue
            done.add(m.name)
            nt = m.node_tree; bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if not bsdf or not bsdf.inputs["Base Color"].is_linked:
                continue
            src = bsdf.inputs["Base Color"].links[0].from_socket
            hs = nt.nodes.new("ShaderNodeHueSaturation")
            hs.inputs["Hue"].default_value = hue; hs.inputs["Saturation"].default_value = sat; hs.inputs["Value"].default_value = val
            nt.links.new(src, hs.inputs["Color"]); nt.links.new(hs.outputs["Color"], bsdf.inputs["Base Color"])


def mat_wet():
    """Darkened, slightly glossier sand fading out radially (alpha) so the stain has no hard edge."""
    m = bpy.data.materials.new("WetSand"); m.use_nodes = True
    nt = m.node_tree; L = nt.links; nt.nodes.clear(); N = ps.node
    out = N(nt, "ShaderNodeOutputMaterial", (600, 0))
    bs = N(nt, "ShaderNodeBsdfPrincipled", (0, 200)); bs.inputs["Base Color"].default_value = (0.20, 0.13, 0.07, 1)
    bs.inputs["Roughness"].default_value = 0.55
    tr = N(nt, "ShaderNodeBsdfTransparent", (0, -100)); mix = N(nt, "ShaderNodeMixShader", (300, 0))
    tc = N(nt, "ShaderNodeTexCoord", (-900, 0))
    ln = N(nt, "ShaderNodeVectorMath", (-700, 0), operation="LENGTH"); L.new(tc.outputs["Object"], ln.inputs[0])
    nz = N(nt, "ShaderNodeTexNoise", (-700, -250)); nz.inputs["Scale"].default_value = 3.0
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    ad = N(nt, "ShaderNodeMath", (-500, 0), operation="MULTIPLY_ADD"); ad.inputs[2].default_value = -0.25
    L.new(nz.outputs["Fac"], ad.inputs[0]); ad.inputs[1].default_value = 0.5
    s2 = N(nt, "ShaderNodeMath", (-350, 0), operation="ADD"); L.new(ln.outputs["Value"], s2.inputs[0]); L.new(ad.outputs[0], s2.inputs[1])
    mr = N(nt, "ShaderNodeMapRange", (-200, 0)); mr.inputs["From Min"].default_value = 0.35; mr.inputs["From Max"].default_value = 1.0
    mr.inputs["To Min"].default_value = 0.85; mr.inputs["To Max"].default_value = 0.0
    L.new(s2.outputs[0], mr.inputs["Value"])
    L.new(mr.outputs[0], mix.inputs[0]); L.new(tr.outputs[0], mix.inputs[1]); L.new(bs.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], out.inputs["Surface"])
    return m


def mat_terracotta():
    """Unglazed Nile-clay: mottled firing, dusty upper surfaces."""
    m = bpy.data.materials.new("Terracotta"); m.use_nodes = True
    nt = m.node_tree; L = nt.links; bsdf = nt.nodes["Principled BSDF"]; N = ps.node
    tc = N(nt, "ShaderNodeTexCoord", (-900, 0))
    nz = N(nt, "ShaderNodeTexNoise", (-700, 0)); nz.inputs["Scale"].default_value = 6.0; nz.inputs["Detail"].default_value = 8
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    ramp = N(nt, "ShaderNodeValToRGB", (-450, 0))
    ramp.color_ramp.elements[0].color = (0.20, 0.08, 0.035, 1); ramp.color_ramp.elements[1].color = (0.42, 0.22, 0.11, 1)
    L.new(nz.outputs["Fac"], ramp.inputs[0])
    geo = N(nt, "ShaderNodeNewGeometry", (-700, -300)); sep = N(nt, "ShaderNodeSeparateXYZ", (-500, -300))
    L.new(geo.outputs["Normal"], sep.inputs[0])
    dust = N(nt, "ShaderNodeMix", (-200, 0), data_type="RGBA"); dust.inputs[7].default_value = (0.55, 0.45, 0.33, 1)
    mr = N(nt, "ShaderNodeMapRange", (-350, -300)); mr.inputs["From Min"].default_value = 0.3; mr.inputs["To Max"].default_value = 0.7
    L.new(sep.outputs[2], mr.inputs["Value"]); L.new(mr.outputs[0], dust.inputs[0])
    L.new(ramp.outputs[0], dust.inputs[6]); L.new(dust.outputs[2], bsdf.inputs["Base Color"])
    bp = N(nt, "ShaderNodeBump", (-200, -300)); bp.inputs["Strength"].default_value = 0.25
    L.new(nz.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.85
    return m


def zir_jar(name, mat, scale=1.0):
    """Egyptian storage/water jar (zir): lathe profile, rounded belly, narrow neck, rolled rim, pointed base."""
    prof = [(0.02, 0.0), (0.09, 0.03), (0.18, 0.12), (0.24, 0.26), (0.25, 0.38), (0.22, 0.5), (0.14, 0.6),
            (0.085, 0.66), (0.08, 0.72), (0.105, 0.75), (0.095, 0.77), (0.07, 0.76)]
    bm = bmesh.new(); seg = 32; rings = []
    for r, z in prof:
        rings.append([bm.verts.new((r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg), z)) for k in range(seg)])
    for a, b in zip(rings[:-1], rings[1:]):
        for k in range(seg):
            bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]))
    bm.faces.new(list(reversed(rings[0])))
    for v in bm.verts:                      # hand-thrown irregularity
        if v.co.length > 0:
            v.co += v.co.normalized() * 0.006 * noise.noise(v.co * 9.0)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    o.scale = (scale * 0.85, scale * 0.85, scale * 0.85)
    sd = o.modifiers.new("s", "SUBSURF"); sd.levels = sd.render_levels = 1
    return o


# ------------------------------------------------------------------ geometry helpers
def load_model(mid, hide=True):
    """Import a Poly Haven glTF once; returns its mesh objects (prototypes, hidden)."""
    root, new = sb.import_gltf(f"{MODELS}/{mid}/{mid}.gltf", name=mid)
    meshes = [o for o in new if o.type == "MESH"]
    for o in meshes:   # bake parent transforms so linked copies can be placed freely
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
    bpy.context.view_layer.update()
    for o in meshes:
        bpy.context.view_layer.objects.active = o
        for ob in bpy.context.selected_objects:
            ob.select_set(False)
        o.select_set(True)
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        o.select_set(False)
        if hide:
            o.hide_render = True; o.hide_viewport = True
    for o in new:
        if o.type != "MESH":
            bpy.data.objects.remove(o, do_unlink=True)
    return meshes


def place_copy(proto, loc, rot_z=0.0, scale=1.0, parent=None, sink=0.0):
    o = proto.copy(); bpy.context.scene.collection.objects.link(o)
    o.hide_render = False; o.hide_viewport = False
    # sit the lowest point on z=loc.z (minus sink so it reads embedded)
    zmin = min(v.co.z for v in proto.data.vertices) if len(proto.data.vertices) < 400000 else 0.0
    o.scale = (scale, scale, scale); o.rotation_euler = (0, 0, rot_z)
    o.location = (loc[0], loc[1], loc[2] - zmin * scale - sink * scale)
    if parent:
        o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o


def battered_box(bm, cx, cy, sx, sy, h, batter=0.12, z0=0.0):
    """Mastaba: rectangular footprint, walls leaning in (batter = top inset per side, fraction of h)."""
    b = batter * h
    lo = [bm.verts.new((cx + x, cy + y, z0)) for x, y in ((-sx, -sy), (sx, -sy), (sx, sy), (-sx, sy))]
    hi = [bm.verts.new((cx + x * (sx - b) / sx, cy + y * (sy - b) / sy, z0 + h)) for x, y in ((-sx, -sy), (sx, -sy), (sx, sy), (-sx, sy))]
    bm.faces.new(list(reversed(lo))); bm.faces.new(hi)
    for i in range(4):
        bm.faces.new((lo[i], lo[(i + 1) % 4], hi[(i + 1) % 4], hi[i]))


def stepped_pyramid(name, cx, cy, base_half, height, courses, keep=1.0, mat=None):
    """Ruined small pyramid: stepped courses up to keep*height (top lost)."""
    bm = bmesh.new(); hc = height / courses; loops = []
    for k in range(int(courses * keep)):
        a = base_half * (1 - k * hc / height) - 0.3
        for z in (k * hc, (k + 1) * hc):
            loops.append([bm.verts.new((cx + x, cy + y, z)) for x, y in ((-a, -a), (a, -a), (a, a), (-a, a))])
    for i in range(len(loops) - 1):
        A, B = loops[i], loops[i + 1]
        for j in range(4):
            bm.faces.new((A[j], A[(j + 1) % 4], B[(j + 1) % 4], B[j]))
    bm.faces.new(list(reversed(loops[0]))); bm.faces.new(loops[-1])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if mat: me.materials.append(mat)
    return o


def dunes(mat, R=9000.0, cells=420, inner=1050.0, full=2100.0, seed=7):
    """Transverse dune sea. Sharp-crested asymmetric waves perpendicular to a NNW wind, broken up by noise.
    Sits 0.5 m below the plateau so the gravel plateau shows until the sand piles up out of it."""
    random.seed(seed)
    wind = Vector((math.sin(math.radians(-20)), math.cos(math.radians(-20)), 0))   # blowing toward SSE
    n = cells + 1; step = 2 * R / cells
    verts = []
    for j in range(n):
        y = -R + j * step
        for i in range(n):
            x = -R + i * step
            r = math.hypot(x, y)
            f = min(1.0, max(0.0, (r - inner) / (full - inner))); f = f * f * (3 - 2 * f)
            p = Vector((x, y, 0))
            warp = noise.noise(p / 1800.0) * 3.2
            lam = 520.0 + 200.0 * noise.noise(p / 3000.0 + Vector((5, 5, 0)))
            ph = p.dot(wind) / lam * 2 * math.pi + warp
            s = 0.5 + 0.5 * math.sin(ph + 0.45 * math.sin(ph))          # asymmetric: steep lee
            s = s ** 1.7
            amp = 26.0 + 70.0 * min(1.0, r / 6000.0)
            h = f * (2.5 + amp * s * (0.55 + 0.45 * (noise.noise(p / 900.0) * 0.5 + 0.5)) + 6.0 * noise.noise(p / 600.0))
            verts.append((x, y, h - 0.5))
    faces = []
    for j in range(cells):
        for i in range(cells):
            a = j * n + i
            cxy = (-R + (i + 0.5) * step, -R + (j + 0.5) * step)
            if abs(cxy[0]) < 300 and abs(cxy[1]) < 300:
                continue                                  # keep the drawer pit clear
            faces.append((a, a + 1, a + n + 1, a + n))
    me = bpy.data.meshes.new("Dunes"); me.from_pydata(verts, [], faces); me.update()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(mat)
    o = bpy.data.objects.new("Dunes", me); bpy.context.scene.collection.objects.link(o)
    return o


# ------------------------------------------------------------------ build
def build(G):
    M = G["mats"]
    M["dune"] = mat_dune(); M["wood"] = mat_wood(); M["rope"] = mat_rope()
    M["basalt"] = sb.principled("Basalt", base=(0.05, 0.045, 0.04), roughness=0.55)
    M["wet"] = mat_wet()
    bed_e, bed_w = G["bed_e"], G["bed_w"]
    E = G.setdefault("env", {})

    def ride(o, parent):
        o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted()
        return o

    # shrink the gravel plateau so the dune sea owns the horizon
    pl = G["plateau"]
    for v in pl.data.vertices:
        if abs(v.co.x) > 1000:
            v.co.x = math.copysign(2600.0, v.co.x); v.co.y = math.copysign(2600.0, v.co.y)
    E["dunes"] = dunes(M["dune"])

    # queens' pyramids G1-a/b/c (ruined), east of Khufu: ride the east drawer
    for i, (y, hb, h, keep) in enumerate(((62.0, 24.5, 30.0, 0.72), (12.0, 24.0, 29.6, 0.66), (-38.0, 23.0, 29.0, 0.86))):
        q = stepped_pyramid(f"Queen_{'abc'[i]}", 200.0, y, hb, h, 26, keep=keep, mat=M["lime_other"])
        ride(q, bed_e)
    # mortuary-temple basalt pavement (east face), rides the east drawer
    bm = bmesh.new(); battered_box(bm, 145.0, 0.0, 26.0, 20.0, 0.35, batter=0.0)
    me = bpy.data.meshes.new("Temple"); bm.to_mesh(me); bm.free(); me.materials.append(M["basalt"])
    t = bpy.data.objects.new("TemplePavement", me); bpy.context.scene.collection.objects.link(t); ride(t, bed_e)
    # causeway: raised ruined strip running east from the temple, beyond the drawer
    bm = bmesh.new()
    for k in range(14):
        x0 = 240.0 + k * 42.0
        hh = 3.2 * (0.55 + 0.45 * random.random()) if random.random() > 0.15 else 0.8
        battered_box(bm, x0 + 20.0, 4.0 + k * 3.0, 20.5, 9.0, hh, batter=0.2)
    me = bpy.data.meshes.new("Causeway"); bm.to_mesh(me); bm.free(); me.materials.append(M["lime_other"])
    cw = bpy.data.objects.new("Causeway", me); bpy.context.scene.collection.objects.link(cw)

    # mastaba fields (west and east cemeteries): streets of battered tombs, some eroded low
    random.seed(11)
    bm = bmesh.new()
    def field(x0, x1, y0, y1, dx, dy, big=1.0):
        x = x0
        while x < x1:
            y = y0
            while y < y1:
                if random.random() > 0.38:
                    sx = (9.0 + 3.0 * random.random()) * big; sy = (5.0 + 1.5 * random.random()) * big
                    h = (3.5 + 2.5 * random.random()) * (0.4 if random.random() < 0.35 else 1.0)
                    sink = random.uniform(0.25, 0.6) * h                     # half-buried by drifted sand
                    battered_box(bm, x + random.uniform(-1, 1), y + random.uniform(-1, 1), sy, sx, h, batter=0.18, z0=-sink)
                y += dy
            x += dx
    field(-480.0, -262.0, -70.0, 270.0, 19.0, 28.0)
    field(262.0, 430.0, -200.0, -40.0, 24.0, 34.0, big=1.25)
    me = bpy.data.meshes.new("Mastabas"); bm.to_mesh(me); bm.free(); me.materials.append(M["lime_other"])
    ms = bpy.data.objects.new("Mastabas", me); bpy.context.scene.collection.objects.link(ms)
    bev = ms.modifiers.new("b", "BEVEL"); bev.width = 0.25; bev.segments = 2
    E["mastabas"] = ms

    # scanned rocks: limestone debris and outcrops across the plateau (linked copies, cheap)
    protos = {mid: load_model(mid) for mid in ("namaqualand_boulder_02", "namaqualand_boulder_04", "namaqualand_rocks_01",
                                               "namaqualand_stones_01", "sand_rocks_small_01")}
    tint_imported(sum(protos.values(), []))
    random.seed(23)
    big = protos["namaqualand_boulder_02"] + protos["namaqualand_boulder_04"] + protos["namaqualand_rocks_01"]
    def free(x, y):
        if abs(x) < 240 and abs(y) < 240: return False             # Khufu + drawer
        if -490 < x < -250 and -80 < y < 280: return False           # west cemetery
        if 250 < x < 440 and -210 < y < 40: return False             # east cemetery / causeway
        if math.hypot(x + 330, y + 400) < 160 or math.hypot(x + 560, y + 830) < 90: return False
        return True
    n = 0
    while n < 160:
        x, y = random.uniform(-1400, 1400), random.uniform(-1400, 1400)
        if not free(x, y): continue
        place_copy(random.choice(big), (x, y, 0), random.uniform(0, 6.28), random.uniform(0.8, 3.5), sink=0.15); n += 1
    # foreground debris on the east drawer around the hero area and the north base (rides with bed_e / stays)
    small = protos["namaqualand_stones_01"] + protos["sand_rocks_small_01"]
    for _ in range(70):
        x, y = random.uniform(120, 228), random.uniform(118, 228)
        o = place_copy(random.choice(small), (x, y, 0), random.uniform(0, 6.28), random.uniform(0.7, 1.6), sink=0.05)
        ride(o, bed_e)
    for _ in range(40):
        x, y = random.uniform(-228, -10), random.uniform(118, 228)
        o = place_copy(random.choice(small), (x, y, 0), random.uniform(0, 6.28), random.uniform(0.7, 1.6), sink=0.05)
        ride(o, bed_w)
    for _ in range(18):
        x, y = random.uniform(-228, 228), random.uniform(122, 228)
        o = place_copy(random.choice(big), (x, y, 0), random.uniform(0, 6.28), random.uniform(0.25, 0.6), sink=0.1)
        ride(o, bed_e if x > 0 else bed_w)

    # ---------------- hero workshop: block on a sledge, ropes forward, wet sand, water jar, mallet
    hb = G["hero_block"]; bx, by = hb.location.x, hb.location.y
    sled = bpy.data.objects.new("Sledge", None); bpy.context.scene.collection.objects.link(sled)
    sled.location = (bx, by, 0.0); sled.rotation_euler = (0, 0, math.radians(14))
    def wbox(nm, c, s, rx=0.0):
        o = ps.oriented_box(nm, Vector(c), s, 0.0, mat=M["wood"]); o.rotation_euler.x = math.radians(rx)
        b = o.modifiers.new("b", "BEVEL"); b.width = 0.015; b.segments = 2
        o.parent = sled; return o
    for sx in (-0.42, 0.42):                       # runners (length along local y = pull direction)
        wbox(f"Runner{sx}", (sx, 0.0, 0.08), (0.16, 2.3, 0.16))
        wbox(f"RunnerTip{sx}", (sx, 1.28, 0.2), (0.15, 0.5, 0.14), rx=32)
    for k in range(5):
        wbox(f"Bar{k}", (0.0, -0.9 + k * 0.45, 0.2), (1.1, 0.14, 0.08))
    hb.location = (bx, by, 0.24 + 0.5); hb.rotation_euler = (0, 0, math.radians(14))
    ride(sled, bed_e); ride(hb, bed_e)
    fwd = Vector((-math.sin(math.radians(14)), math.cos(math.radians(14)), 0))
    side = Vector((fwd.y, -fwd.x, 0))
    # ropes: tied to the runner tips, running forward along the sand with a little slack
    for sgn in (-1, 1):
        cd = bpy.data.curves.new(f"Rope{sgn}", "CURVE"); cd.dimensions = "3D"; cd.bevel_depth = 0.03; cd.bevel_resolution = 3
        sp = cd.splines.new("BEZIER"); pts = 12; sp.bezier_points.add(pts - 1)
        base = Vector((bx, by, 0)) + side * (sgn * 0.42) + fwd * 1.45
        for i, bp_ in enumerate(sp.bezier_points):
            t = i / (pts - 1)
            p = base + fwd * (t * 8.5) + side * (sgn * (0.2 * t + 0.35 * math.sin(t * 5.0 + sgn)) + 0.12 * noise.noise(Vector((t * 4, sgn, 0))))
            p.z = 0.25 * max(0.0, 1 - t * 4) ** 2 + 0.028
            bp_.co = p; bp_.handle_left_type = bp_.handle_right_type = "AUTO"
        ro = bpy.data.objects.new(f"Rope{sgn}", cd); bpy.context.scene.collection.objects.link(ro)
        cd.materials.append(M["rope"]); ride(ro, bed_e)
    # wet patch in front of the sledge (they wetted the sand to cut the pulling force)
    bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=40, radius=1.0)
    for v in bm.verts:
        v.co.x *= 0.9 + 0.25 * noise.noise(v.co * 2.0); v.co.y *= 1.9 + 0.3 * noise.noise(v.co * 3.0 + Vector((3, 0, 0)))
    me = bpy.data.meshes.new("Wet"); bm.to_mesh(me); bm.free(); me.materials.append(M["wet"])
    wet = bpy.data.objects.new("WetSand", me); bpy.context.scene.collection.objects.link(wet)
    wet.location = Vector((bx, by, 0.006)) + fwd * 3.0; wet.rotation_euler.z = math.radians(14); ride(wet, bed_e)
    # props
    terracotta = mat_terracotta()
    for k, (off_s, off_f, sc, tip) in enumerate(((0.95, 1.6, 1.0, 0.0), (1.25, 1.05, 0.8, 78.0), (-1.0, 1.9, 0.9, 0.0))):
        j = zir_jar(f"Jar{k}", terracotta, scale=sc)
        j.location = Vector((bx, by, 0)) + side * off_s + fwd * off_f
        if tip:
            j.rotation_euler = (math.radians(tip), 0, math.radians(30)); j.location.z += 0.2 * sc
        ride(j, bed_e)
    ham = load_model("wooden_hammer_01", hide=False)
    for o in ham:
        o.scale = (1.6, 1.6, 1.6)                                            # stone-mason mallet is heavier than a joiner's
        o.location += Vector((bx, by, 0)) - side * 0.95 - fwd * 0.4
        ride(o, bed_e)

    # east pit walls (seen once the east bedrock sinks away during the cutaway)
    for nm, c, sz in (("PitWallN", (116, 231.0, -23.05), (234, 2.0, 46.0)), ("PitWallS", (116, -231.0, -23.05), (234, 2.0, 46.0)),
                      ("PitWallE", (231.0, 0, -23.05), (2.0, 464, 46.0))):
        ps.oriented_box(nm, Vector(c), sz, 0.0, mat=M["bed"])
    # hero scale figure: just behind the block from the S2 orbit, so block and person read together
    G["hero_figure"].location = (161.9, 148.0, 0.0); G["hero_figure"].rotation_euler.z = math.radians(170)

    # ---------------- interior torch lights (off; the animation keys them on for close-ups)
    T = G["torches"] = {}
    for nm, loc in (("subterranean", (-3.0, -4.0, -28.2)), ("queen", (-1.6, 0.6, 23.3)), ("king", (-2.6, -10.0, 45.6)),
                    ("gallery", (-0.3, 20.5, 35.5)), ("descending", (-0.25, 50.0, 1.5))):
        lt = sb.point_light("Torch_" + nm, loc, energy=0.0, radius=1.2 if nm == "gallery" else 0.15, kelvin=1900)
        lt.visible_camera = False
        T[nm] = lt
    return G
