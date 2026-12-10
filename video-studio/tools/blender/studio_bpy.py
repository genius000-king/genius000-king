"""studio_bpy — reusable building blocks for agent-driven Blender scenes.

Verified against Blender 5.3 (pip `bpy==5.3.1`, Python 3.13). Works the same inside
`blender -b -P script.py`. Notes for 5.x that break code written from memory:
  * Cycles must be enabled as an add-on when using the pip module (done in `setup_render`).
  * Sky texture: 'NISHITA' is gone -> use 'MULTIPLE_SCATTERING' (physically based, default here).
  * AgX looks are named 'AgX - Punchy', 'AgX - Medium High Contrast', ... (prefix required).
  * Engine ids: 'CYCLES', 'BLENDER_EEVEE' (EEVEE Next became plain EEVEE again).

Philosophy (the anti-"bunch of cubes" rules):
  1. Real assets first (Poly Haven CC0 via tools/polyhaven.py), procedural second, primitives never visible raw.
  2. Every hard edge gets a bevel (light needs an edge to catch). Every surface gets roughness variation.
  3. Light with physical sky/HDRI + motivated sources; add atmosphere (volume) for depth.
  4. Cameras use real focal lengths and DOF; moves are eased, never linear.
"""
from __future__ import annotations

import math
import os

import bpy
from mathutils import Vector

# ---------------------------------------------------------------- scene / render

def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene


def setup_render(engine="CYCLES", res=(1920, 1080), fps=24, samples=128, look="AgX - Medium High Contrast",
                 exposure=0.0, motion_blur=True, transparent=False, percent=100, threads=0):
    import addon_utils
    if engine == "CYCLES":
        addon_utils.enable("cycles", default_set=True)
    s = bpy.context.scene
    s.render.engine = engine
    s.render.resolution_x, s.render.resolution_y = res
    s.render.resolution_percentage = percent
    s.render.fps = fps
    s.render.film_transparent = transparent
    s.render.use_motion_blur = motion_blur          # 180° shutter default (0.5 frames)
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = look
    s.view_settings.exposure = exposure
    if engine == "CYCLES":
        s.cycles.device = "CPU"
        s.cycles.samples = samples
        s.cycles.use_adaptive_sampling = True
        s.cycles.adaptive_threshold = 0.02
        s.cycles.use_denoising = True
        s.cycles.denoiser = "OPENIMAGEDENOISE"
        s.cycles.max_bounces = 8
        s.cycles.caustics_reflective = False
        s.cycles.caustics_refractive = False
        s.cycles.blur_glossy = 1.0                 # kills fireflies cheaply
        s.cycles.sample_clamp_indirect = 10.0      # clamps volume/transmission fireflies (T: nook v3 noise)
        if threads:
            s.render.threads_mode = "FIXED"
            s.render.threads = threads
    return s


def enable_ai_passes(depth=True, normal=True, mist=True):
    """Passes used downstream as control signals for AI video (depth/normal/mist)."""
    vl = bpy.context.view_layer
    vl.use_pass_z = depth
    vl.use_pass_normal = normal
    vl.use_pass_mist = mist
    return vl

# ---------------------------------------------------------------- world / light

def world_sky(sun_elevation=12.0, sun_rotation=200.0, strength=1.0, sky_type="MULTIPLE_SCATTERING",
              air=1.0, aerosol=1.0, ozone=1.0, add_sun_lamp=True, sun_lamp_strength=4.0, sun_angle=0.6):
    """Physical sky. Elevation guide (deg): night<-4, blue hour -4..0, golden hour 1..8,
    morning/late afternoon 15..30, noon 50..75. Rotation = compass direction of the sun."""
    s = bpy.context.scene
    w = s.world or bpy.data.worlds.new("World")
    s.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = sky_type
    sky.sun_elevation = math.radians(sun_elevation)
    sky.sun_rotation = math.radians(sun_rotation)
    sky.air_density, sky.aerosol_density, sky.ozone_density = air, aerosol, ozone
    sky.sun_disc = not add_sun_lamp   # lamp gives crisper, controllable shadows
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = strength
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(sky.outputs[0], bg.inputs[0])
    nt.links.new(bg.outputs[0], out.inputs[0])
    sun = None
    if add_sun_lamp:
        data = bpy.data.lights.new("Sun", "SUN")
        data.energy = sun_lamp_strength
        data.angle = math.radians(sun_angle)      # softness of shadows
        data.color = kelvin_rgb(3600 if sun_elevation < 10 else 5600)
        sun = bpy.data.objects.new("Sun", data)
        s.collection.objects.link(sun)
        aim_sun(sun, sun_elevation, sun_rotation)
    return sky, sun


def sun_vector(elevation, azimuth):
    """Unit vector from the scene TOWARD the sun. Azimuth: degrees CCW from +X (0=+X, 90=+Y)."""
    el, az = math.radians(elevation), math.radians(azimuth)
    return Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))


def aim_sun(sun_obj, elevation, azimuth):
    """Orient a SUN lamp so light travels from the sun toward the scene."""
    sun_obj.rotation_euler = (-sun_vector(elevation, azimuth)).to_track_quat("-Z", "Y").to_euler()


def world_hdri(path, strength=1.0, rotation_deg=0.0):
    s = bpy.context.scene
    w = s.world or bpy.data.worlds.new("World")
    s.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    coord = nt.nodes.new("ShaderNodeTexCoord")
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Rotation"].default_value[2] = math.radians(rotation_deg)
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(path, check_existing=True)
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = strength
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(coord.outputs["Generated"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], env.inputs["Vector"])
    nt.links.new(env.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs[0], out.inputs[0])
    return env


def kelvin_rgb(k):
    """Approximate blackbody -> linear-ish RGB (Tanner Helland fit). 1900 candle, 2700 tungsten,
    3200 halogen, 4000 golden sun, 5600 daylight, 6500 overcast, 9000+ blue sky shade."""
    t = k / 100.0
    r = 255 if t <= 66 else 329.698727446 * ((t - 60) ** -0.1332047592)
    g = 99.4708025861 * math.log(t) - 161.1195681661 if t <= 66 else 288.1221695283 * ((t - 60) ** -0.0755148492)
    b = 255 if t >= 66 else (0 if t <= 19 else 138.5177312231 * math.log(t - 10) - 305.0447927307)
    c = [max(0, min(255, v)) / 255.0 for v in (r, g, b)]
    return tuple((v ** 2.2) for v in c)


def area_light(name, location, target=(0, 0, 0), energy=200.0, size=1.0, kelvin=5600, shape="RECTANGLE", size_y=None):
    data = bpy.data.lights.new(name, "AREA")
    data.energy = energy
    data.shape = shape
    data.size = size
    if size_y:
        data.size_y = size_y
    data.color = kelvin_rgb(kelvin)
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = location
    look_at(obj, target)
    return obj


def point_light(name, location, energy=50.0, radius=0.05, kelvin=2700):
    data = bpy.data.lights.new(name, "POINT")
    data.energy = energy
    data.shadow_soft_size = radius
    data.color = kelvin_rgb(kelvin)
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = location
    return obj


def volume_box(location=(0, 0, 1.5), size=(12, 12, 4), density=0.015, anisotropy=0.6, color=(1, 1, 1)):
    """Atmosphere for god rays / depth. Density 0.005 (clean air) .. 0.03 (dusty room) .. 0.1 (fog)."""
    bpy.ops.mesh.primitive_cube_add(location=location)
    box = bpy.context.active_object
    box.name = "Atmosphere"
    box.scale = (size[0] / 2, size[1] / 2, size[2] / 2)
    mat = bpy.data.materials.new("AtmosphereVol")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Density"].default_value = density
    vol.inputs["Anisotropy"].default_value = anisotropy
    vol.inputs["Color"].default_value = (*color, 1)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(vol.outputs[0], out.inputs["Volume"])
    box.data.materials.append(mat)
    box.visible_shadow = False
    return box

# ---------------------------------------------------------------- materials

def principled(name, base=(0.8, 0.8, 0.8), roughness=0.5, metallic=0.0, ior=1.45, transmission=0.0,
               sss=0.0, sss_radius=(1.0, 0.2, 0.1), sheen=0.0, coat=0.0, emission=None, emission_strength=0.0,
               rough_variation=0.15, rough_scale=8.0):
    """Principled BSDF with built-in roughness variation (realism comes from imperfection)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    p = nt.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*base, 1)
    p.inputs["Metallic"].default_value = metallic
    p.inputs["IOR"].default_value = ior
    p.inputs["Transmission Weight"].default_value = transmission
    p.inputs["Subsurface Weight"].default_value = sss
    p.inputs["Subsurface Radius"].default_value = sss_radius
    p.inputs["Sheen Weight"].default_value = sheen
    p.inputs["Coat Weight"].default_value = coat
    if emission:
        p.inputs["Emission Color"].default_value = (*emission, 1)
        p.inputs["Emission Strength"].default_value = emission_strength
    if rough_variation > 0:
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = rough_scale
        noise.inputs["Detail"].default_value = 6
        ramp = nt.nodes.new("ShaderNodeMapRange")
        ramp.inputs["To Min"].default_value = max(0.0, roughness - rough_variation)
        ramp.inputs["To Max"].default_value = min(1.0, roughness + rough_variation)
        nt.links.new(noise.outputs["Fac"], ramp.inputs["Value"])
        nt.links.new(ramp.outputs["Result"], p.inputs["Roughness"])
    else:
        p.inputs["Roughness"].default_value = roughness
    return mat


# reference values (linear base colour, roughness, metallic, ior, extras)
MATERIAL_PRESETS = {
    "brushed_steel": dict(base=(0.56, 0.57, 0.58), roughness=0.35, metallic=1.0),
    "gold": dict(base=(1.0, 0.77, 0.34), roughness=0.22, metallic=1.0),
    "copper": dict(base=(0.95, 0.64, 0.54), roughness=0.3, metallic=1.0),
    "glossy_plastic": dict(base=(0.8, 0.1, 0.1), roughness=0.25, ior=1.46, coat=0.3),
    "matte_plastic": dict(base=(0.6, 0.6, 0.6), roughness=0.6),
    "glass": dict(base=(1, 1, 1), roughness=0.02, transmission=1.0, ior=1.45, rough_variation=0.0),
    "water": dict(base=(0.8, 0.9, 1.0), roughness=0.02, transmission=1.0, ior=1.333, rough_variation=0.0),
    "skin": dict(base=(0.8, 0.55, 0.45), roughness=0.45, sss=0.3, sss_radius=(1.0, 0.35, 0.2)),
    "fabric": dict(base=(0.3, 0.35, 0.45), roughness=0.85, sheen=0.6),
    "ceramic": dict(base=(0.9, 0.88, 0.84), roughness=0.15, coat=0.5),
    "rubber": dict(base=(0.03, 0.03, 0.03), roughness=0.8),
    "clay": dict(base=(0.75, 0.55, 0.45), roughness=0.75, sss=0.1, rough_variation=0.1, rough_scale=40),
}


def preset(name, key, **over):
    kw = dict(MATERIAL_PRESETS[key])
    kw.update(over)
    return principled(name, **kw)


def pbr_from_maps(name, maps: dict, scale=1.0, disp_strength=0.0, rough_range=None, normal_strength=1.0):
    """maps: {'diffuse','rough','normal','ao','disp'} -> paths (from polyhaven.get_texture).
    rough_range=(lo, hi) remaps the roughness map (e.g. (0.35, 0.8) to tame a mirror-like floor)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    p = nt.nodes["Principled BSDF"]
    coord = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale, scale)
    nt.links.new(coord.outputs["UV"], mp.inputs["Vector"])

    def tex(path, non_color):
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(path, check_existing=True)
        if non_color:
            t.image.colorspace_settings.name = "Non-Color"
        nt.links.new(mp.outputs["Vector"], t.inputs["Vector"])
        return t

    if "diffuse" in maps:
        d = tex(maps["diffuse"], False)
        if "ao" in maps:
            ao = tex(maps["ao"], True)
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.blend_type = "MULTIPLY"
            mix.inputs["Factor"].default_value = 0.6
            nt.links.new(d.outputs["Color"], mix.inputs["A"])
            nt.links.new(ao.outputs["Color"], mix.inputs["B"])
            nt.links.new(mix.outputs["Result"], p.inputs["Base Color"])
        else:
            nt.links.new(d.outputs["Color"], p.inputs["Base Color"])
    if "rough" in maps:
        r = tex(maps["rough"], True).outputs["Color"]
        if rough_range:
            mr = nt.nodes.new("ShaderNodeMapRange")
            mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = rough_range
            nt.links.new(r, mr.inputs["Value"])
            r = mr.outputs["Result"]
        nt.links.new(r, p.inputs["Roughness"])
    if "normal" in maps:
        n = nt.nodes.new("ShaderNodeNormalMap")
        n.inputs["Strength"].default_value = normal_strength
        nt.links.new(tex(maps["normal"], True).outputs["Color"], n.inputs["Color"])
        nt.links.new(n.outputs["Normal"], p.inputs["Normal"])
    if "disp" in maps and disp_strength > 0:
        dn = nt.nodes.new("ShaderNodeDisplacement")
        dn.inputs["Scale"].default_value = disp_strength
        nt.links.new(tex(maps["disp"], True).outputs["Color"], dn.inputs["Height"])
        nt.links.new(dn.outputs[0], nt.nodes["Material Output"].inputs["Displacement"])
    return mat


def tint(mat, hue=0.5, saturation=1.0, value=1.0):
    """Re-colour a texture-driven material without new maps: HueSaturation between whatever feeds
    Base Color and the BSDF. hue 0.5 = no shift (0..1 wraps the wheel), saturation/value multiply."""
    nt = mat.node_tree
    p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    sock = p.inputs["Base Color"]
    if not sock.links:
        return mat
    src = sock.links[0].from_socket
    hs = nt.nodes.new("ShaderNodeHueSaturation")
    hs.inputs["Hue"].default_value, hs.inputs["Saturation"].default_value = hue, saturation
    hs.inputs["Value"].default_value = value
    nt.links.new(src, hs.inputs["Color"])
    nt.links.new(hs.outputs["Color"], sock)
    return mat


def assign(obj, mat):
    if obj.data.materials:
        obj.data.materials[0] = mat
    else:
        obj.data.materials.append(mat)

# ---------------------------------------------------------------- geometry helpers

def finish_hard_surface(obj, bevel=0.01, segments=3, subdiv=0, smooth_angle=35):
    """Bevel + weighted normals + smooth-by-angle: the minimum to stop a mesh looking 'CG primitive'."""
    b = obj.modifiers.new("Bevel", "BEVEL")
    b.width = bevel
    b.segments = segments
    b.limit_method = "ANGLE"
    b.harden_normals = True
    if subdiv:
        sd = obj.modifiers.new("Subdiv", "SUBSURF")
        sd.levels = subdiv
        sd.render_levels = subdiv
    obj.modifiers.new("WeightedNormal", "WEIGHTED_NORMAL").keep_sharp = True
    for poly in obj.data.polygons:
        poly.use_smooth = True
    try:
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.shade_auto_smooth(angle=math.radians(smooth_angle))
    except Exception:
        pass
    return obj


def box(name, size, location, bevel=0.01, mat=None):
    bpy.ops.mesh.primitive_cube_add(location=location)
    o = bpy.context.active_object
    o.name = name
    o.scale = (size[0] / 2, size[1] / 2, size[2] / 2)
    bpy.ops.object.transform_apply(scale=True)
    finish_hard_surface(o, bevel=bevel)
    if mat:
        assign(o, mat)
    return o


def plane(name, size, location=(0, 0, 0), mat=None, uv_scale=1.0):
    bpy.ops.mesh.primitive_plane_add(size=1, location=location)
    o = bpy.context.active_object
    o.name = name
    o.scale = (size[0], size[1], 1)
    bpy.ops.object.transform_apply(scale=True)
    if uv_scale != 1.0:
        for loop in o.data.uv_layers.active.data:
            loop.uv *= uv_scale
    if mat:
        assign(o, mat)
    return o


def import_gltf(path, location=(0, 0, 0), rotation_z_deg=0.0, scale=1.0, name=None):
    """Import .gltf/.glb, .blend (appends all objects) or .fbx; returns (root, new_objects)."""
    before = set(bpy.data.objects)
    ext = os.path.splitext(path)[1].lower()
    if ext in (".gltf", ".glb"):
        bpy.ops.import_scene.gltf(filepath=path)
    elif ext == ".fbx":
        bpy.ops.import_scene.fbx(filepath=path)
    elif ext == ".blend":
        with bpy.data.libraries.load(path, link=False) as (src, dst):
            dst.objects = list(src.objects)
        for o in dst.objects:
            if o is not None and o.type in {"MESH", "EMPTY", "CURVE", "ARMATURE"}:
                bpy.context.scene.collection.objects.link(o)
    else:
        raise ValueError(f"unsupported asset format: {ext}")
    new = [o for o in bpy.data.objects if o not in before and o.name in bpy.context.scene.objects]
    roots = [o for o in new if o.parent is None or o.parent not in new]
    if len(roots) > 1:  # group under an empty so it moves as one
        root = bpy.data.objects.new(name or os.path.basename(path), None)
        bpy.context.scene.collection.objects.link(root)
        for r in roots:
            r.parent = root
    else:
        root = roots[0]
    root.location = location
    root.rotation_euler[2] += math.radians(rotation_z_deg)
    root.scale = (scale, scale, scale)
    return root, new


def world_bbox(objs):
    pts = []
    for o in objs:
        if o.type == "MESH":
            pts += [o.matrix_world @ Vector(c) for c in o.bound_box]
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return mn, mx


def drop_to_floor(root, objs, floor_z=0.0):
    bpy.context.view_layer.update()
    mn, _ = world_bbox(objs)
    root.location.z += floor_z - mn.z

def group_objects(root):
    return [root] + list(root.children_recursive)


def place_on_surface(root, surface_objs, offset=(0.0, 0.0), max_footprint=None):
    """Put an asset ON another (table top, shelf): centre it on the surface's bbox (+offset in metres),
    rest its lowest point on the surface's highest point, and optionally scale it down so its XY
    footprint is <= max_footprint * surface footprint (prevents props hanging in the air)."""
    bpy.context.view_layer.update()
    smn, smx = world_bbox(surface_objs)
    kids = group_objects(root)
    if max_footprint:
        mn, mx = world_bbox(kids)
        ratio = max((mx.x - mn.x) / max(1e-6, smx.x - smn.x), (mx.y - mn.y) / max(1e-6, smx.y - smn.y))
        if ratio > max_footprint:
            root.scale = root.scale * (max_footprint / ratio)
            bpy.context.view_layer.update()
    mn, mx = world_bbox(kids)
    cx, cy = (mn.x + mx.x) / 2, (mn.y + mx.y) / 2
    root.location.x += (smn.x + smx.x) / 2 + offset[0] - cx
    root.location.y += (smn.y + smx.y) / 2 + offset[1] - cy
    root.location.z += smx.z - mn.z
    bpy.context.view_layer.update()
    return root

def rest_on(root, x, y, from_z=3.0, ignore=()):
    """Drop an asset straight down at (x, y) until it touches the first surface below (ray cast).
    Use for props on irregular furniture (cushion on a seat) where a bbox top would be wrong."""
    bpy.context.view_layer.update()
    kids = group_objects(root)
    skip = set(kids) | set(ignore)
    depsgraph = bpy.context.evaluated_depsgraph_get()
    origin, hit_z = Vector((x, y, from_z)), None
    for _ in range(16):
        hit, loc, _n, _i, obj, _m = bpy.context.scene.ray_cast(depsgraph, origin, Vector((0, 0, -1)))
        if not hit:
            break
        if obj.original in skip or obj in skip:
            origin = loc + Vector((0, 0, -1e-4))
            continue
        hit_z = loc.z
        break
    if hit_z is None:
        raise RuntimeError(f"rest_on: no surface under ({x}, {y})")
    mn, mx = world_bbox(kids)
    root.location.x += x - (mn.x + mx.x) / 2
    root.location.y += y - (mn.y + mx.y) / 2
    root.location.z += hit_z - mn.z
    bpy.context.view_layer.update()
    return hit_z

# ---------------------------------------------------------------- camera

def look_at(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def camera(name="Cam", lens=35, location=(5, -5, 1.6), target=(0, 0, 1), fstop=2.8, focus=None,
           sensor=36.0, shift_x=0.0, shift_y=0.0):
    data = bpy.data.cameras.new(name)
    data.lens = lens
    data.sensor_width = sensor
    data.shift_x, data.shift_y = shift_x, shift_y
    data.dof.use_dof = fstop is not None
    if fstop:
        data.dof.aperture_fstop = fstop
        data.dof.aperture_blades = 7          # polygonal bokeh reads as "real lens"
        if isinstance(focus, bpy.types.Object):
            data.dof.focus_object = focus
        elif focus is not None:
            data.dof.focus_distance = float(focus)
        else:
            data.dof.focus_distance = (Vector(target) - Vector(location)).length
    cam = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(cam)
    cam.location = location
    look_at(cam, target)
    bpy.context.scene.camera = cam
    return cam


def set_ease(obj, ease="BEZIER", handle="AUTO_CLAMPED"):
    """Ensure eased (non-linear) keys. For holds use 'CONSTANT'."""
    ad = obj.animation_data
    if not ad or not ad.action:
        return
    curves = []
    try:  # Blender 4.4+/5.x layered actions
        for layer in ad.action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    curves += list(bag.fcurves)
    except AttributeError:
        curves = list(ad.action.fcurves)
    for fc in curves:
        for kp in fc.keyframe_points:
            kp.interpolation = ease
            kp.handle_left_type = kp.handle_right_type = handle


def animate_move(obj, frames_locs, target=None):
    """frames_locs: [(frame, (x,y,z)), ...]. Eased Bezier between keys. If target given, the
    object keeps looking at it (via Track To constraint)."""
    for f, loc in frames_locs:
        obj.location = loc
        obj.keyframe_insert("location", frame=f)
    set_ease(obj)
    if target is not None:
        if not isinstance(target, bpy.types.Object):
            e = bpy.data.objects.new(obj.name + "_aim", None)
            bpy.context.scene.collection.objects.link(e)
            e.location = target
            target = e
        c = obj.constraints.new("TRACK_TO")
        c.target = target
        c.track_axis = "TRACK_NEGATIVE_Z"
        c.up_axis = "UP_Y"
    return obj


def handheld(obj, strength=0.004, scale=25.0, rot=True):
    """Subtle organic camera noise (F-curve Noise modifier). 0.002-0.006 m reads as 'operator',
    >0.02 reads as 'shaky cam'."""
    path = "rotation_euler" if rot else "location"
    obj.keyframe_insert(path, frame=bpy.context.scene.frame_start)
    ad = obj.animation_data
    curves = []
    try:
        for layer in ad.action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    curves += [fc for fc in bag.fcurves if fc.data_path == path]
    except AttributeError:
        curves = [fc for fc in ad.action.fcurves if fc.data_path == path]
    for i, fc in enumerate(curves):
        m = fc.modifiers.new("NOISE")
        m.strength = strength * (1 if rot else 10)
        m.scale = scale
        m.phase = 17.0 * (i + 1)

# ---------------------------------------------------------------- render / QA

def render_still(path, frame=None):
    s = bpy.context.scene
    if frame is not None:
        s.frame_set(frame)
    s.render.image_settings.file_format = "PNG"
    s.render.filepath = path
    bpy.ops.render.render(write_still=True)
    return path


def render_frames(out_dir, start, end, step=1):
    s = bpy.context.scene
    s.frame_start, s.frame_end, s.frame_step = start, end, step
    s.render.image_settings.file_format = "PNG"
    s.render.filepath = os.path.join(out_dir, "f_")
    bpy.ops.render.render(animation=True)
    return out_dir


def scene_report():
    """Cheap self-check before spending render time."""
    rep = {"objects": 0, "tris": 0, "missing_images": [], "no_material": [], "lights": 0, "camera": None}
    deps = bpy.context.evaluated_depsgraph_get()
    for o in bpy.context.scene.objects:
        if o.hide_render:
            continue
        rep["objects"] += 1
        if o.type == "LIGHT":
            rep["lights"] += 1
        if o.type == "MESH":
            ev = o.evaluated_get(deps)
            me = ev.to_mesh()
            rep["tris"] += sum(len(p.vertices) - 2 for p in me.polygons)
            ev.to_mesh_clear()
            if not o.material_slots or not any(s.material for s in o.material_slots):
                rep["no_material"].append(o.name)
    for img in bpy.data.images:
        if img.source == "FILE" and img.filepath and not os.path.exists(bpy.path.abspath(img.filepath)) and not img.packed_file:
            rep["missing_images"].append(img.filepath)
    rep["camera"] = bpy.context.scene.camera.name if bpy.context.scene.camera else None
    return rep
