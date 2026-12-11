"""Look-match set: an original desk robot on a white-oak worktop against smooth painted plaster,
raked by a low warm sun through venetian blinds and a plant (both off camera, shadow-only).
Units: metres. Worktop top at z = 0, wall plane at y = +WALL_Y, camera side is -y.

v2 lookdev targets (measured on the reference, see edit/metrics.py):
  hero red sRGB ~ (195, 19, 44); background mean saturation 63-92/255; luma p5 ~100, p95 ~244;
  hard key : fill about 6-8 : 1 on the hero; the robot's own shadow lands on the wall beside it."""
import bpy, bmesh, math, os
from mathutils import Vector
import studio_bpy as sb

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
TEX = f"{PROJ}/assets/tex"
MODELS = f"{PROJ}/assets/models"
WALL_Y = 0.20

RED = (0.46, 0.008, 0.034)       # linear; ~ sRGB (184, 26, 41) before light
FACE_PX = 22
FACE_W = 0.094                   # perforated area width (m)
HEAD = (0.112, 0.034, 0.112)     # a panel, not a cube


def tex_path(name, kind):
    p = f"{TEX}/{name}/{name}/{name}_{kind}_2k.jpg"
    return p if os.path.exists(p) else None


# ------------------------------------------------------------------ materials

def pbr_obj(name, tex, tile_m=0.6, rough_range=(0.4, 0.8), normal_strength=0.5, hue=0.5, sat=1.0, val=1.0,
            coat=0.0, coat_rough=0.3, tint_rgb=None, coords="Object", rot_deg=0.0, contrast=0.0):
    """Image PBR in object space (real-world scale, independent of UV unwraps). tile_m = metres per tile."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / tile_m,) * 3
    mp.inputs["Rotation"].default_value[2] = math.radians(rot_deg)
    nt.links.new(tc.outputs[coords], mp.inputs["Vector"])

    def img(kind, non_color):
        path = tex_path(tex, kind)
        if not path:
            return None
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path, check_existing=True)
        if non_color:
            t.image.colorspace_settings.name = "Non-Color"
        nt.links.new(mp.outputs["Vector"], t.inputs["Vector"])
        return t
    d = img("diff", False)
    hs = nt.nodes.new("ShaderNodeHueSaturation")
    hs.inputs["Hue"].default_value, hs.inputs["Saturation"].default_value, hs.inputs["Value"].default_value = hue, sat, val
    nt.links.new(d.outputs["Color"], hs.inputs["Color"])
    col = hs.outputs["Color"]
    if contrast:
        gm = nt.nodes.new("ShaderNodeGamma"); gm.inputs["Gamma"].default_value = 1.0 + contrast   # hue-safe grain contrast
        nt.links.new(col, gm.inputs["Color"]); col = gm.outputs["Color"]
    if tint_rgb:
        mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"
        mul.inputs["Factor"].default_value = 1.0; mul.inputs["B"].default_value = (*tint_rgb, 1)
        nt.links.new(col, mul.inputs["A"]); col = mul.outputs["Result"]
    nt.links.new(col, p.inputs["Base Color"])
    r = img("rough", True)
    if r:
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = rough_range
        nt.links.new(r.outputs["Color"], mr.inputs["Value"]); nt.links.new(mr.outputs["Result"], p.inputs["Roughness"])
    n = img("nor_gl", True)
    if n:
        nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = normal_strength
        nt.links.new(n.outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs["Normal"], p.inputs["Normal"])
    p.inputs["Coat Weight"].default_value = coat
    p.inputs["Coat Roughness"].default_value = coat_rough
    return m


def mat_plastic(name="RedPlastic", base=RED, rough=0.40):
    """Satin moulded ABS: no subsurface (it pinks the red), a thin soft coat, sub-mm orange peel."""
    m = sb.principled(name, base=base, roughness=rough, coat=0.12, rough_variation=0.04, rough_scale=220)
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    p.inputs["Coat Roughness"].default_value = 0.22
    p.inputs["Specular IOR Level"].default_value = 0.5
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 3200; n.inputs["Detail"].default_value = 2
    b = nt.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value = 0.025; b.inputs["Distance"].default_value = 0.0003
    nt.links.new(n.outputs["Fac"], b.inputs["Height"]); nt.links.new(b.outputs["Normal"], p.inputs["Normal"])
    return m


def mat_dark(name="Seam", base=(0.012, 0.004, 0.004), rough=0.6):
    return sb.principled(name, base=base, roughness=rough, rough_variation=0.0)


def mat_gunmetal():
    return sb.principled("Gunmetal", base=(0.10, 0.10, 0.105), roughness=0.38, metallic=1.0, rough_variation=0.08, rough_scale=400)


def mat_face(img_path):
    """Lit dots: colour from a 22x22 pattern sampled per cell in the head's object space (Closest)."""
    m = bpy.data.materials.new("FaceDots"); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tc = nt.nodes.new("ShaderNodeTexCoord"); tc.object = bpy.data.objects.get("Head")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    nt.links.new(sep.outputs["X"], comb.inputs["X"]); nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Location"].default_value = (0.5, 0.5, 0); mp.inputs["Scale"].default_value = (1 / FACE_W, 1 / FACE_W, 1)
    nt.links.new(comb.outputs[0], mp.inputs["Vector"])
    im = nt.nodes.new("ShaderNodeTexImage"); im.name = "Pattern"
    im.image = bpy.data.images.load(img_path, check_existing=False)
    im.image.colorspace_settings.name = "Non-Color"; im.interpolation = "Closest"; im.extension = "CLIP"
    nt.links.new(mp.outputs["Vector"], im.inputs["Vector"])
    p = nt.nodes.new("ShaderNodeBsdfPrincipled")
    p.inputs["Base Color"].default_value = (0.05, 0.003, 0.004, 1); p.inputs["Roughness"].default_value = 0.6
    p.inputs["Emission Color"].default_value = (1.0, 0.95, 0.90, 1)
    em = nt.nodes.new("ShaderNodeMath"); em.operation = "MULTIPLY"; em.inputs[1].default_value = 14.0
    nt.links.new(im.outputs["Color"], em.inputs[0]); nt.links.new(em.outputs[0], p.inputs["Emission Strength"])
    nt.links.new(p.outputs[0], out.inputs["Surface"])
    return m


def mat_wall():
    """Smooth painted plaster: near-white warm albedo (~0.78), faint trowel normal, matte."""
    return pbr_obj("Plaster", "painted_plaster_wall", tile_m=1.4, rough_range=(0.82, 0.95), normal_strength=0.18,
                   sat=0.08, val=1.36, tint_rgb=(1.0, 0.97, 0.93))


def mat_oak():
    """Oiled white oak, straight grain, warmed to the honey-brown of the reference worktop."""
    return pbr_obj("Oak", "white_oak_veneer", tile_m=0.55, rough_range=(0.30, 0.50), normal_strength=0.35,
                   hue=0.48, sat=1.3, val=1.05, coat=0.18, coat_rough=0.28, rot_deg=90, contrast=0.35)


def mat_shadow_caster():
    m = bpy.data.materials.new("Caster"); m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.05, 0.05, 0.05, 1)
    return m


# ------------------------------------------------------------------ geometry

def rbox(name, size, loc=(0, 0, 0), bevel=0.004, seg=4, mat=None, parent=None):
    o = sb.box(name, size, loc, bevel=bevel, mat=mat)     # NB sb.box bakes loc into the mesh (origin 0)
    o.modifiers["Bevel"].segments = seg
    if parent:
        o.parent = parent
    return o


def cyl(name, r, depth, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.003, mat=None, parent=None, verts=72):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name
    sb.finish_hard_surface(o, bevel=bevel)
    o.modifiers["Bevel"].segments = 4
    if mat:
        sb.assign(o, mat)
    if parent:
        o.parent = parent
    return o


def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e)
    e.empty_display_size = 0.02
    if parent:
        e.parent = parent
    e.location = loc
    return e


def grille_panel(name, n=FACE_PX, width=FACE_W, border=0.0035, hole_frac=0.34, thick=0.0035, mat=None):
    """Perforated panel as real geometry: per cell a ring of quads from a 16-gon hole to the cell
    square, welded, then Solidify turns holes into tubes. XZ plane; back at y=0, front at y=-thick."""
    bm = bmesh.new()
    pitch = width / n; h = pitch / 2; r = pitch * hole_frac; K = 16
    for i in range(n):
        for j in range(n):
            cx = -width / 2 + h + i * pitch; cz = -width / 2 + h + j * pitch
            inner, outer = [], []
            for k in range(K):
                a = 2 * math.pi * k / K; c, sn = math.cos(a), math.sin(a); mm = max(abs(c), abs(sn))
                inner.append(bm.verts.new((cx + r * c, 0, cz + r * sn)))
                outer.append(bm.verts.new((cx + h * c / mm, 0, cz + h * sn / mm)))
            for k in range(K):
                k2 = (k + 1) % K
                bm.faces.new((inner[k], inner[k2], outer[k2], outer[k]))
    W2, B = width / 2, width / 2 + border
    ro = [bm.verts.new(v) for v in ((-B, 0, -B), (B, 0, -B), (B, 0, B), (-B, 0, B))]
    ri = [bm.verts.new(v) for v in ((-W2, 0, -W2), (W2, 0, -W2), (W2, 0, W2), (-W2, 0, W2))]
    for k in range(4):
        k2 = (k + 1) % 4
        bm.faces.new((ri[k], ri[k2], ro[k2], ro[k]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=pitch * 1e-3)
    for f in bm.faces:
        if f.normal.y > 0:
            f.normal_flip()
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    so = o.modifiers.new("Solid", "SOLIDIFY"); so.thickness = thick; so.offset = 1.0; so.use_even_offset = True
    bv = o.modifiers.new("Bevel", "BEVEL"); bv.width = 0.0003; bv.segments = 2; bv.limit_method = "ANGLE"
    if mat:
        sb.assign(o, mat)
    return o


def dot_array(name, parent, y, radius):
    pitch = FACE_W / FACE_PX
    bpy.ops.mesh.primitive_circle_add(vertices=12, radius=radius, fill_type="NGON", rotation=(math.pi / 2, 0, 0))
    d = bpy.context.active_object; d.name = name
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)    # arrays must step in XZ
    for axis, vec in (("X", (pitch, 0, 0)), ("Z", (0, 0, pitch))):
        a = d.modifiers.new(f"Arr{axis}", "ARRAY"); a.count = FACE_PX
        a.use_relative_offset = False; a.use_constant_offset = True; a.constant_offset_displace = vec
    d.parent = parent
    d.location = (-FACE_W / 2 + pitch / 2, y, -FACE_W / 2 + pitch / 2)
    return d


def joint(name, r, length, parent, red, gm, dark):
    """Joint housing: red drum, dark parting groove each side, gunmetal axle caps."""
    cyl(name, r, length, rot=(0, math.pi / 2, 0), mat=red, parent=parent, bevel=0.0025)
    for sx in (-1, 1):
        cyl(f"{name}g{sx}", r * 0.97, 0.0012, (sx * (length / 2 - 0.004), 0, 0), rot=(0, math.pi / 2, 0), mat=dark, parent=parent, bevel=0.0)
        cyl(f"{name}c{sx}", r * 0.55, 0.003, (sx * (length / 2 + 0.0008), 0, 0), rot=(0, math.pi / 2, 0), mat=gm, parent=parent, bevel=0.0008)


def build_robot(face_png):
    """Rig: Robot > Yaw > P1 (shoulder) > P2 (elbow) > P3 (wrist) > Roll > HeadYaw > Head.
    Every pivot is an empty; geometry hangs off it, so animation is rotation keys only."""
    red, gm, dark = mat_plastic(), mat_gunmetal(), mat_dark()
    root = empty("Robot")
    cyl("Base", 0.043, 0.052, (0, 0, 0.026), mat=red, parent=root, bevel=0.0045)
    cyl("BaseGroove", 0.0428, 0.0012, (0, 0, 0.012), mat=dark, parent=root, bevel=0.0)
    cyl("BaseFoot", 0.040, 0.004, (0, 0, 0.002), mat=dark, parent=root, bevel=0.001)
    cyl("Collar", 0.028, 0.008, (0, 0, 0.056), mat=gm, parent=root, bevel=0.0015)
    sensor = cyl("Sensor", 0.0032, 0.003, (0, -0.0425, 0.034), rot=(math.pi / 2, 0, 0), mat=dark, parent=root, bevel=0.0006)
    led = cyl("StatusLED", 0.0014, 0.002, (0, -0.0436, 0.034), rot=(math.pi / 2, 0, 0), parent=root, bevel=0.0)
    sb.assign(led, sb.principled("LED", base=(1, 1, 1), emission=(1.0, 0.95, 0.9), emission_strength=4.0, rough_variation=0))
    yaw = empty("Yaw", (0, 0, 0.060), parent=root)
    rbox("Shoulder", (0.050, 0.044, 0.026), (0, 0, 0.013), bevel=0.006, mat=red, parent=yaw)
    p1 = empty("P1", (0, 0, 0.034), parent=yaw)
    joint("J1", 0.020, 0.058, p1, red, gm, dark)
    L1 = 0.086
    rbox("Link1", (0.024, 0.030, L1), (0.019, 0, L1 / 2), bevel=0.006, mat=red, parent=p1)
    p2 = empty("P2", (0, 0, L1), parent=p1)
    joint("J2", 0.018, 0.064, p2, red, gm, dark)
    L2 = 0.070
    rbox("Link2", (0.022, 0.028, L2), (-0.020, 0, L2 / 2), bevel=0.0055, mat=red, parent=p2)
    p3 = empty("P3", (0, 0, L2), parent=p2)
    joint("J3", 0.016, 0.050, p3, red, gm, dark)
    roll = empty("Roll", (0, 0, 0.014), parent=p3)
    cyl("Neck", 0.009, 0.016, (0, 0, 0.008), mat=gm, parent=roll, bevel=0.0015)
    hyaw = empty("HeadYaw", (0, 0, 0.016), parent=roll)
    hw, hd, hh = HEAD
    head = empty("Head", (0, 0, hh / 2 + 0.002), parent=hyaw)      # origin = display centre
    # shell in two parts with a dark parting line between them (reads as a real moulded product)
    front_d, back_d, gap = 0.019, 0.0138, 0.0012
    rbox("HeadFront", (hw, front_d, hh), (0, -hd / 2 + front_d / 2, 0), bevel=0.0045, seg=5, mat=red, parent=head)
    rbox("HeadBack", (hw - 0.002, back_d, hh - 0.002), (0, hd / 2 - back_d / 2, 0), bevel=0.0055, seg=5, mat=red, parent=head)
    rbox("HeadSeam", (hw - 0.003, gap + 0.002, hh - 0.003), (0, -hd / 2 + front_d + gap / 2, 0), bevel=0.003, seg=2, mat=dark, parent=head)
    panel = grille_panel("Grille", mat=red)
    panel.parent = head; panel.location = (0, -hd / 2 + 0.0002, 0)
    pitch = FACE_W / FACE_PX
    dots = dot_array("FaceDots", head, -hd / 2 - 0.0010, pitch * 0.35)
    sb.assign(dots, mat_face(face_png))
    return dict(root=root, yaw=yaw, p1=p1, p2=p2, p3=p3, roll=roll, hyaw=hyaw, head=head, dots=dots)


def pose(R, yaw=55.0, p1=-30.0, p2=76.0, p3=-50.0, roll=0.0, hyaw=-48.0):
    """Degrees. Rest pose = zig-zag stance turned 55 deg so the zig-zag reads in profile."""
    R["yaw"].rotation_euler = (0, 0, math.radians(yaw))
    R["p1"].rotation_euler = (math.radians(p1), 0, 0)
    R["p2"].rotation_euler = (math.radians(p2), 0, 0)
    R["p3"].rotation_euler = (math.radians(p3), 0, 0)
    R["roll"].rotation_euler = (0, math.radians(roll), 0)
    R["hyaw"].rotation_euler = (0, 0, math.radians(hyaw))


def build_room():
    oak, wall = mat_oak(), mat_wall()
    top = sb.box("Worktop", (2.6, 0.44, 0.035), (0, WALL_Y - 0.22, -0.0175), bevel=0.0025, mat=oak)
    sb.box("Cabinet", (2.6, 0.02, 0.86), (0, WALL_Y - 0.44 + 0.03, -0.47), bevel=0.002, mat=oak)
    w = sb.plane("Wall", (5.0, 3.0), (0, 0, 0), mat=wall)
    w.rotation_euler = (math.pi / 2, 0, 0); w.location = (0, WALL_Y, 0.6)
    return top, w


def build_light(elev=22.0, az=-44.0, strength=9.0, angle=0.9, kelvin=4700):
    """One hard warm sun from front-right (az = math angle CCW from +X) + a cool sky for lifted shadows.
    Blinds (1.4 m up-sun) and a plant (2.2 m) are shadow-only, never seen by camera."""
    sky, sun = sb.world_sky(sun_elevation=elev, sun_rotation=90 - az, strength=0.14, sun_lamp_strength=strength, sun_angle=angle)
    sky.sun_disc = False
    sun.data.color = sb.kelvin_rgb(kelvin)
    sb.aim_sun(sun, elev, az)
    sb.area_light("RoomBounce", (-0.4, -1.8, 0.5), target=(0, 0.1, 0.15), energy=16.0, size=2.4, kelvin=3800)
    d = sb.sun_vector(elev, az)
    caster = mat_shadow_caster()
    rig = empty("BlindsRig", tuple(d * 1.4 + Vector((0, 0, 0.10))))
    rig.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    rig.rotation_euler.rotate_axis("Z", math.radians(22))
    for i in range(-8, 9):
        s = sb.box(f"Slat{i}", (2.6, 0.045, 0.002), (0, i * 0.17, 0), bevel=0.0, mat=caster)
        s.parent = rig
        s.visible_camera = False; s.visible_glossy = False
    root, new = sb.import_gltf(f"{MODELS}/potted_plant_02/potted_plant_02.gltf", name="Plant")
    root.location = tuple(Vector((0.20, WALL_Y, 0.50)) + d * 1.5 - Vector((0, 0, 0.30))); root.scale = (1.0, 1.0, 1.0)
    for o in new:
        if o.type == "MESH":
            o.visible_camera = False; o.visible_glossy = False
    return sun, rig


def build_props():
    """Out-of-focus neutral props, so red stays the only saturated colour."""
    out = []
    for mid, loc, sc in (("ceramic_vase_03", (-0.30, 0.10, 0), 0.62), ("ceramic_pot", (0.32, 0.12, 0), 0.38)):
        root, new = sb.import_gltf(f"{MODELS}/{mid}/{mid}.gltf", location=loc, scale=sc, name=mid)
        out.append(root)
    return out
