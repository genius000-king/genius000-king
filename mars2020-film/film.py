"""Mars 2020 / Perseverance — 60 s explainer. 14 shots, 24 fps, 1440 frames. Each shot builds its own scene.

  python3 film.py SHOT OUT_DIR [--res 1280x720] [--spp 12] [--step N] [--reverse] [--labels-only]

Frames are global (f0001 = 0:00). Event times are real (ULA Mars 2020 booklet, NASA/JPL EDL timeline); screen
time is compressed between events and the on-screen HUD (overlay.py) states the real time of each event."""
import sys, os, math, json, random, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy
import numpy as np
from mathutils import Vector, Matrix, Euler, Quaternion
from bpy_extras.object_utils import world_to_camera_view
import lib as L, models as MD, sets as S, mars_env as ME, nasa_models as NM, launch_fx as LX
from lib import M

TAU = 2 * math.pi
R_E = 6371000.0
R_M = 3389500.0

SHOTS = {  # name: (first, last)
    "s01_earth": (1, 96), "s02_pad": (97, 216), "s03_srb": (217, 312), "s04_fairing": (313, 408),
    "s05_centaur": (409, 504), "s06_sep": (505, 600), "s07_cruise": (601, 720), "s08_approach": (721, 816),
    "s09_entry": (817, 936), "s10_chute": (937, 1032), "s11_powered": (1033, 1128), "s12_skycrane": (1129, 1272),
    "s13_surface": (1273, 1392), "s14_end": (1393, 1440),
    "s01b_slc41": (1441, 1536), "s05x_layers": (1537, 1776),
    "s15a_deploy": (1777, 1920), "s15b_flight": (1921, 2064), "s15c_shadow": (2065, 2112),
}
LABELS = {}   # name -> object whose screen position the overlay uses for call-outs


# ---------------------------------------------------------------- helpers
def cam_rig(keys, lens=35, roll=0.0, clip=(0.1, 1e10), dof=None, lens_keys=None, shake=None, interp="BEZIER"):
    """keys [(frame, cam_loc, aim_loc)]; shake=(strength_rad, period_frames, f0, f1) or None."""
    root = L.empty("cam_root"); aim = L.empty("cam_aim")
    c = root.constraints.new("TRACK_TO"); c.target = aim; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
    cd = bpy.data.cameras.new("cam"); cd.lens = lens; cd.sensor_width = 36; cd.clip_start, cd.clip_end = clip
    cam = L.link(bpy.data.objects.new("cam", cd)); cam.parent = root
    cam.rotation_euler = (0, 0, math.radians(roll))
    for f, loc, tgt in keys:
        root.location = loc; root.keyframe_insert("location", frame=f)
        aim.location = tgt; aim.keyframe_insert("location", frame=f)
    for o in (root, aim):
        for fc in L.fcurves(o):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR" if interp == "LINEAR" else "BEZIER"
                kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
    if lens_keys:
        L.kprop(cd, "lens", lens_keys)
    if dof:
        cd.dof.use_dof = True; cd.dof.aperture_fstop = dof[0]; cd.dof.aperture_blades = 7
        if isinstance(dof[1], bpy.types.Object):
            cd.dof.focus_object = dof[1]
        else:
            cd.dof.focus_distance = dof[1]
    if shake:
        st, per, f0, f1 = shake
        cam.keyframe_insert("rotation_euler", frame=f0)
        for i, fc in enumerate(L.fcurves(cam)):
            m = fc.modifiers.new("NOISE"); m.strength = st * (1.0 if i < 2 else 0.4); m.scale = per; m.phase = 7.3 * (i + 1)
            m.use_restricted_range = True; m.frame_start = f0; m.frame_end = f1; m.blend_in = 6; m.blend_out = 6
    bpy.context.scene.camera = cam
    return cam, root, aim


def follow_cam(f0, f1, tgt_fn, off_fn, aim_fn=None, step=2, **kw):
    """Camera locked to a moving subject: keyed every `step` frames from smooth functions of the frame, so the
    subject never drifts out of frame between sparse keys. off_fn(f) = camera offset from the subject,
    aim_fn(f) = aim offset (default 0)."""
    keys = []
    fr = list(range(f0, f1 + 1, step)) + ([f1] if (f1 - f0) % step else [])
    for f in fr:
        t = Vector(tgt_fn(f)); keys.append((f, t + Vector(off_fn(f)), t + (Vector(aim_fn(f)) if aim_fn else Vector())))
    return cam_rig(keys, **kw)


def lerpv(keys, f):
    """Piecewise smooth (eased) interpolation of vectors keyed [(frame, (x, y, z))]."""
    if f <= keys[0][0]:
        return Vector(keys[0][1])
    for (fa, va), (fb, vb) in zip(keys, keys[1:]):
        if f <= fb:
            u = ease((f - fa) / (fb - fa)); return Vector(va).lerp(Vector(vb), u)
    return Vector(keys[-1][1])


def shake_keys(cam, f0, f1, st, per=3.0, seed=1):
    """Add another noise window (e.g. a jolt at an event)."""
    for i, fc in enumerate(L.fcurves(cam)):
        m = fc.modifiers.new("NOISE"); m.strength = st * (1.0 if i < 2 else 0.4); m.scale = per; m.phase = 3.1 * (i + 1) + seed
        m.use_restricted_range = True; m.frame_start = f0; m.frame_end = f1; m.blend_in = 2; m.blend_out = 8


def orient_planet(root, lat, lon, heading=0.0):
    """Rotate a planet root so (lat, lon) sits at +Z (the top), with local east = +Y, north = -X, then heading
    about Z. Texture u=0 is lon -180 (equirectangular)."""
    ph = math.radians(lon + 180.0); be = math.radians(lat - 90.0)
    R = Matrix.Rotation(math.radians(heading), 4, "Z") @ Matrix.Rotation(be, 4, "Y") @ Matrix.Rotation(-ph, 4, "Z")
    root.rotation_euler = R.to_euler()


def ease(t):
    t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)


def key_path(o, f0, f1, fn, step=1, rot_fn=None):
    """Bake a python function of frame into location keys (and optional rotation)."""
    for f in range(f0, f1 + 1, step):
        o.location = fn(f); o.keyframe_insert("location", frame=f)
        if rot_fn:
            o.rotation_euler = rot_fn(f); o.keyframe_insert("rotation_euler", frame=f)
    for fc in L.fcurves(o):
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"


def vis(o, pairs, recursive=True):
    objs = [o] + (list(o.children_recursive) if recursive else [])
    for x in objs:
        for f, v in pairs:
            x.hide_render = not v; x.keyframe_insert("hide_render", frame=f)
            for fc in L.fcurves(x):
                if fc.data_path == "hide_render":
                    for kp in fc.keyframe_points:
                        kp.interpolation = "CONSTANT"


def sun_disc(direction, dist=4e8, strength=60.0, ang_deg=0.53, color=(1.0, 0.96, 0.9)):
    r = dist * math.tan(math.radians(ang_deg / 2))
    o = L.sphere("sun_disc", r, tuple(Vector(direction).normalized() * dist), None, 32, 16)
    L.set_mat(o, L.emission_mat("sun_emit", color, strength))
    o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = False
    return o


def set_pstr(m, pairs, interp="BEZIER"):
    L.kinput(S.pstr(m), pairs, interp)


def light(name, kind, loc, energy, color=(1, 0.6, 0.3), size=1.0, parent=None):
    d = bpy.data.lights.new(name, kind); d.energy = energy; d.color = color
    if kind in ("POINT", "SPOT"):
        d.shadow_soft_size = size
    o = bpy.data.objects.new(name, d); o.location = loc
    return L.link(o, parent)


# ================================================================ S01 · Earth from orbit, sunrise over Arabia
def s01():
    """Earth from orbit, morning over Florida on launch day (11:50 UTC 30 Jul 2020): sun at the Cape el ~16 deg,
    az ~77 deg (computed from declination +18.5 deg, subsolar lon ~+1 deg). Camera over the Atlantic, SE of the Cape."""
    el, az = math.radians(16.0), math.radians(77.0)
    sd = Vector((-math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)))   # north=-X, east=+Y
    E = space_earth_setup(0.0, 28.56, -80.58, 0.0, sd, exposure=-0.35)
    keys = [(1, (560e3, 520e3, 640e3), (-140e3, -190e3, 0)), (96, (390e3, 340e3, 430e3), (-110e3, -150e3, 0))]
    cam_rig(keys, lens=30, clip=(100, 1e10))
    LABELS.update({"cape": L.empty("cape_mark", (0, 0, 0))})


# ================================================================ S02 · SLC-41, ignition and liftoff
def s02():
    s = L.setup_render(RES, SPP, exposure=-0.15, look="AgX - Medium High Contrast", mblur=0.5)   # = s01b: no jump at the join
    el, az = 16.0, 77.0   # 07:50 EDT, 30 July: low morning sun in the ENE (computed, see s01)
    w, sd, sun = LX.world_hdri(az, el, strength=0.62, sun_scale=0.4)
    LX.volume_settings(step_rate=3.0, max_steps=64, bounces=2)
    # the same SLC-41 set as the drone shot before it: this shot continues that camera move without a cut
    pad = S.launch_pad(); LX.apply_pad_look(conc_tint=(3.6, 3.55, 3.45), ground_tint=(0.45, 0.8, 1.4))
    LX.add_mlp_detail(); LX.add_slc41_site(); LX.scrub_vegetation(keep_out=LX.SLC41_KEEP_OUT)
    A = MD.build_atlas(); root = A["root"]; Z0 = 9.8
    LX.add_atlas_detail(A); LX.apply_atlas_look(A)
    # liftoff: RD-180 at f121, SRBs + release at f146; z = 1/2 a t^2
    def zf(f):
        t = max(0.0, (f - 146) / 24.0); return Z0 + 0.5 * 9.5 * t * t
    key_path(root, 97, 216, lambda f: (0, 0, zf(f)), step=2)
    # flames: a short white-hot core inside a longer, softer outer flame (RD-180 kerosene: yellow-orange;
    # AJ-60A solids: brilliant white-yellow with aluminium sparkle)
    core = A["core"]
    mrd_c = S.plume_mat("rd180_core", core=(1.0, 0.93, 0.75), edge=(1.0, 0.7, 0.35), strength=0.0, length=9)
    mrd_o = S.plume_mat("rd180_outer", core=(1.0, 0.62, 0.25), edge=(1.0, 0.32, 0.08), strength=0.0, length=26)
    msrb_c = S.plume_mat("srb_core", core=(1.0, 0.9, 0.62), edge=(1.0, 0.68, 0.3), strength=0.0, length=12)
    msrb_o = S.plume_mat("srb_outer", core=(1.0, 0.6, 0.2), edge=(1.0, 0.32, 0.06), strength=0.0, length=34)
    for i, x in enumerate((-0.72, 0.72)):
        S.plume(f"rdpl_c{i}", core, (x, 0, -2.85), 0.62, 0.85, 9, mrd_c)
        S.plume(f"rdpl_o{i}", core, (x, 0, -2.85), 0.7, 2.2, 26, mrd_o)
    for k, srb in enumerate(A["srbs"]):
        S.plume(f"srbpl_c{k}", srb, (0, 0, -0.25), 0.58, 0.8, 12, msrb_c, rot=(0, math.radians(-3), 0))
        S.plume(f"srbpl_o{k}", srb, (0, 0, -0.25), 0.62, 2.4, 34, msrb_o, rot=(0, math.radians(-3), 0))
    # strengths kept below the point where the view transform clips everything to white: the eye should read a
    # white-hot root, a yellow body and an orange fringe (the earlier 45-70 rendered a featureless white rod)
    fk = float(os.environ.get("M2020_FLAMEK", "2.0"))
    set_pstr(mrd_c, [(120, 0.0), (123, 12.0 * fk), (216, 14.0 * fk)]); set_pstr(mrd_o, [(120, 0.0), (124, 4.5 * fk), (216, 5.0 * fk)])
    set_pstr(msrb_c, [(145, 0.0), (147, 16.0 * fk), (216, 18.0 * fk)]); set_pstr(msrb_o, [(145, 0.0), (148, 6.5 * fk), (216, 7.5 * fk)])
    pl = light("plume_light", "POINT", (0, 0, -6), 0.0, (1.0, 0.66, 0.34), 4.0, core)
    # (was 1.2-1.5e6: that lit the smoke column behind the vehicle into a white rod that hid the actual flame)
    L.kprop(pl.data, "energy", [(120, 0), (126, 6e4), (145, 8e4), (150, 2.2e5), (216, 2.6e5)])
    # the flame lights the smoke around it: that golden glow is what reads as "fire" in every launch photo
    pl.visible_volume_scatter = True
    pl2 = light("plume_light2", "POINT", (0, 0, -22), 0.0, (1.0, 0.5, 0.18), 8.0, core)
    e2 = float(os.environ.get("M2020_PL2", 7e6))
    L.kprop(pl2.data, "energy", [(120, 0), (124, 0.2 * e2), (145, 0.25 * e2), (150, e2), (216, e2)])
    # exhaust: volumetric clouds forced out of both ends of the east-west flame trench, rolling along the ground,
    # lit orange from beneath by the flame; then the SRB smoke column left behind the rising vehicle
    vm = LX.smoke_vol("exhaust_vol", (0.86, 0.82, 0.76), density=0.9, glow=((1.0, 0.66, 0.36), 0.0))
    L.kinput(vm.node_tree.nodes["glow"].outputs[0], [(120, 0.0), (126, 0.25), (146, 0.3), (150, 0.7), (216, 0.4)])
    rnd = random.Random(3)
    # Atlas V at SLC-41 vents its exhaust through an east-west flame trench: two walls of smoke roll out sideways
    # within a second of ignition, then climb and swell until they tower over the pad (KSC footage, 30 July 2020)
    for side in (-1, 1):
        for i in range(int(os.environ.get('M2020_TRENCH', 26))):
            x = side * rnd.uniform(10, 150); k = abs(x) / 150.0
            c = Vector((x, rnd.uniform(-12, 12) * (1 + 1.6 * k), rnd.uniform(4.0, 12.0) * (1 - 0.3 * k) + 3.0))
            r = rnd.uniform(12.0, 20.0) * (0.75 + 0.7 * k)
            o = LX.vpuff(f"trench{side}_{i}", tuple(c), r, vm, seed=i + 7 * side)
            fb = 121 + int(k * 16) + rnd.randint(0, 5)          # born as the front reaches it
            fb2 = max(fb, 146 + int(k * 14))
            jit = rnd.uniform(0.85, 1.2)
            L.kscale(o, [(fb - 1, 0.01), (fb + 5, 0.5 * jit), (fb2 + 12, 1.0 * jit), (216, 1.55 * jit)])
            out = Vector((side * 0.8, c.y / 60.0, 0.0))
            rise = Vector((0, 0, rnd.uniform(14, 34) * (0.6 + 0.6 * k)))
            L.kloc(o, [(fb, tuple(c)), (216, tuple(c + out * rnd.uniform(10, 26) + rise))])
            vis(o, [(97, False), (fb - 1, True)])
    # the cloud that wells up around the launch platform itself once the solids light (f146)
    for i in range(8):
        a = TAU * i / 8 + rnd.uniform(-0.3, 0.3)
        c = Vector((22 * math.cos(a), 22 * math.sin(a), 6.0))
        o = LX.vpuff(f"base{i}", tuple(c), rnd.uniform(14, 20), vm, seed=60 + i)
        fb = 146 + rnd.randint(0, 6)
        L.kscale(o, [(fb - 1, 0.01), (fb + 8, 0.7), (216, 1.5)])
        L.kloc(o, [(fb, tuple(c)), (216, tuple(c * 1.6 + Vector((0, 0, rnd.uniform(10, 22)))))])
        vis(o, [(97, False), (fb - 1, True)])
    cmv = LX.smoke_vol("column_vol", (0.86, 0.84, 0.8), density=1.6, core=(0.02, 0.28), glow=((1.0, 0.62, 0.3), 0.0))
    L.kinput(cmv.node_tree.nodes["glow"].outputs[0], [(146, 0.0), (150, float(os.environ.get("M2020_CGLOW", 3.0))), (216, float(os.environ.get("M2020_CGLOW", 3.0)) * 0.8)])
    for i in range(5):   # column behind the rising vehicle: born as the nozzle exits pass each height
        zc = 2.0 + i * 4.5
        fb = next((f for f in range(146, 217) if zf(f) - 2.3 > zc + 22.0), 999)   # smoke stays behind the ~25 m flame
        if fb > 214:
            break
        o = LX.vpuff(f"column{i}", (rnd.uniform(-1.5, 1.5), rnd.uniform(-1.5, 1.5), zc), rnd.uniform(8.0, 10.5) * (1.25 - 0.03 * i), cmv, seed=i)
        L.kscale(o, [(fb - 1, 0.01), (fb, 0.6), (fb + 8, 0.95), (216, 1.3)])
        vis(o, [(97, False), (fb - 1, True)])
    # LOX / LH2 boil-off venting before ignition (thin vapour)
    vv = LX.smoke_vol("vent_vol", (0.97, 0.97, 0.98), density=0.12)
    for i in range(4):
        o = LX.vpuff(f"vent{i}", (2.6 + i * 1.2, 0.5, 40 + i * 2.5), 1.8 + 0.4 * i, vv, seed=i + 30)
        L.kloc(o, [(97, (2.6 + i * 1.2, 0.5, 40 + i * 2.5)), (146, (9.0 + i * 2.5, 3.0, 42 + i * 3))])
        L.kscale(o, [(97, 0.8), (140, 1.4), (150, 0.01)])
    # continuous with s01b: its drone ends at (70,-185,44) looking at (0,0,38); here the drone drifts on, the
    # engines light, and the camera tilts up with the vehicle while the trench smoke rolls out east and west
    # (framing after the KSC long-lens and aerial launch views of 30 July 2020)
    cam, cr, ca = cam_rig([(97, (70, -185, 44), (0, 0, 38)), (146, (78, -194, 50), (0, 0, 42)),
                           (216, (94, -214, 92), (0, 0, 66))], lens=32, dof=None,
                          shake=(0.003, 2.5, 124, 216))
    LABELS.update({"atlas": root})


# ================================================================ S01B · Space Launch Complex 41 from the air, final seconds
def s01b():
    F0, F1 = SHOTS["s01b_slc41"]
    L.setup_render(RES, SPP, exposure=-0.15, look="AgX - Medium High Contrast", mblur=0.5)
    w, sd, sun = LX.world_hdri(77.0, 16.0, strength=0.62, sun_scale=0.4)
    LX.volume_settings(step_rate=2.0, max_steps=48, bounces=2)
    S.launch_pad(); LX.apply_pad_look(conc_tint=(3.6, 3.55, 3.45), ground_tint=(0.45, 0.8, 1.4))   # albedo ~0.32 concrete, green July scrub
    LX.add_mlp_detail(); LX.add_slc41_site()
    LX.scrub_vegetation(keep_out=LX.SLC41_KEEP_OUT)
    A = MD.build_atlas(); root = A["root"]; root.location = (0, 0, 9.8)
    LX.add_atlas_detail(A); LX.apply_atlas_look(A)
    # low drone push from the south: side-lit by the sunrise (ENE), lightning towers framing the vehicle,
    # the Atlantic on the right horizon
    cam_rig([(F0, (-40, -320, 36), (0, 0, 34)), (F1, (70, -185, 44), (0, 0, 38))], lens=32,
            shake=(0.0015, 6.0, F0, F1))
    LABELS.update({"pad": L.empty("lab_pad", (0, 0, 8)), "atlas": L.empty("lab_atlas", (0, 0, 58)),
                   "vif": L.empty("lab_vif", (-480, 20, 92)), "tower": L.empty("lab_tower", (70, -60, 66)),
                   "lh2": L.empty("lab_lh2", (-150, 150, 26))})


# ================================================================ S03 · ascent, SRB jettison (T+1:49)
def s03():
    # ~45 km over the Atlantic east of the Cape: the real Earth below (ocean, cloud) under a dark-blue sky, the
    # same planet model as the fairing shot that follows. (A sky-texture world put a white fog under the horizon.)
    el, az = math.radians(28), math.radians(80)
    sd = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))
    E = space_earth_setup(45e3, 28.9, -79.0, 0.0, sd, exposure=-0.5)
    A = MD.build_atlas(); root = A["root"]; LX.add_atlas_detail(A); LX.apply_atlas_look(A)
    root.rotation_euler = (0, math.radians(52), 0)     # pitched over toward the east (+X)
    root.location = (-20, 0, -25)
    for h in A["fairing"]:
        pass
    # at ~40 km the RD-180 plume balloons: white-hot cores at the nozzles inside a wide, fading orange envelope
    mrd = S.plume_mat("rd180_vac", core=(1.0, 0.7, 0.38), edge=(1.0, 0.36, 0.1), strength=0.18, length=90)
    S.plume("rd_alt", A["core"], (0, 0, -2.85), 1.4, 22.0, 90, mrd)
    mcore = S.plume_mat("rd180_alt_core", core=(1.0, 0.95, 0.8), edge=(1.0, 0.72, 0.4), strength=28.0, length=10)
    for i, x in enumerate((-0.72, 0.72)):
        S.plume(f"rd_alt_core{i}", A["core"], (x, 0, -2.85), 0.62, 1.4, 10, mcore)
    # SRB jettison in two pairs: f252 and f282. The core keeps accelerating (~16 m/s^2 relative), so the spent
    # boosters fall back along the axis while the forward separation thrusters push their noses OUT: each one
    # pivots about its own aft end around its local Y axis (positive = nose away from the core; the old negative
    # sign swung the noses through the core). check_clearance.py s03_srb verifies there is no overlap.
    axis = Vector((0, 0, 1))
    for k, srb in enumerate(A["srbs"]):
        f0 = 252 if k in (0, 2) else 282
        p0 = srb.location.copy(); rad = Vector((p0.x, p0.y, 0)).normalized(); r0 = srb.rotation_euler.copy()
        spin = (-1) ** k * 0.06
        def fn(f, p0=p0, rad=rad, f0=f0):
            t = max(0.0, (f - f0) / 24.0)
            return tuple(p0 + rad * (1.8 * t + 1.0 * t * t) - axis * (0.5 * 16.0 * t * t))
        def rf(f, r0=r0, f0=f0, spin=spin):
            t = max(0.0, (f - f0) / 24.0)
            return (r0.x, r0.y + (0.22 * t + 0.16 * t * t), r0.z + spin * t)
        key_path(srb, 217, 312, fn, step=1, rot_fn=rf)
        # separation thruster puffs at the attach points
        pm = S.cloud_mat(f"septh{k}", (0.9, 0.88, 0.85), emit=(1.0, 0.7, 0.4), estr=0.0)
        b = pm.node_tree.nodes["Principled BSDF"]
        L.kinput(b.inputs["Emission Strength"], [(f0 - 1, 0.0), (f0, 30.0), (f0 + 4, 0.0)])
        L.kinput(b.inputs["Alpha"], [(f0, 0.9), (f0 + 10, 0.45), (f0 + 28, 0.0)])
        for zz in (2.2, 17.0):
            o = S.puff(f"sep_puff{k}{zz}", srb, (-0.5, 0, zz), 0.6, pm, seed=k)
            o.parent = A["core"]; o.location = (p0.x * 0.82, p0.y * 0.82, zz)
            L.kscale(o, [(f0 - 1, 0.01), (f0, 0.3), (f0 + 10, 1.1), (f0 + 30, 1.9)])
    earthshine(craft_coll("s03_craft", [root]), 1.3)        # sunlit ocean below fills the shadow side
    tgt = Vector((-20, 0, -25)) + Vector((math.sin(math.radians(52)), 0, math.cos(math.radians(52)))) * 15
    # camera on the sunlit (east) side: from the old west-side position the vehicle was a silhouette over the sea
    cam_rig([(217, tgt + Vector((24, -58, 4)), tgt), (312, tgt + Vector((12, -58, 8)), tgt + Vector((-6, 0, -4)))],
            lens=38, shake=(0.004, 2.0, 217, 312))
    LABELS.update({"srb": A["srbs"][1]})


# ---------------------------------------------------------------- shared: rocket in space over Earth
def craft_coll(name, roots, skip=("rd_vac", "rl10_pl", "plume")):
    """Collection of every hardware object under `roots` (for light / shadow linking). Plumes are skipped: they
    only emit, and a fill light would turn their thin glow into a lit grey cloud."""
    coll = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(coll)
    def rec(o):
        if not any(k in o.name for k in skip) and o.name not in coll.objects:
            coll.objects.link(o)
        for ch in o.children:
            rec(ch)
    for r in roots:
        rec(r)
    return coll


def earthshine(coll, strength=1.1, down=(0, 0, -1), color=(0.62, 0.74, 1.0)):
    """In low orbit the sunlit Earth fills half the sky below the craft (albedo ~0.3), so shadowed hardware is lit
    by a soft blue bounce from below, never pure black. Linked to the craft only, and only the craft blocks it
    (the Earth sphere itself would otherwise shadow its own reflected light)."""
    f = L.sun_from(Vector(down), name="earthshine", strength=strength, color=color, angle_deg=70.0)
    f.light_linking.receiver_collection = coll
    f.light_linking.blocker_collection = coll
    return f


def space_earth_setup(alt, lat, lon, heading, sun_dir, exposure=-0.4):
    L.setup_render(RES, SPP, exposure=exposure, look="AgX - Medium High Contrast", mblur=0.5)
    L.world_space(0.35, rot_z=0.4)
    E = L.earth(R_E, (0, 0, -(R_E + alt)), sun_dir=sun_dir, clouds="inline", atmo=False)
    E["atmo"] = L.atmosphere_shell("atmo", R_E * 1.011, E["root"], sun_dir, (0.22, 0.48, 1.0), 2.0, 3.2, R_E)
    orient_planet(E["root"], lat, lon, heading)
    L.sun_from(sun_dir, strength=4.2)
    return E


# ================================================================ S04 · payload fairing jettison (T+3:27.6), ~115 km
def s04():
    sd = Vector((0.35, 0.75, 0.55)).normalized()
    E = space_earth_setup(115e3, 29.0, -73.0, 0.0, sd)
    A = MD.build_atlas(); root = A["root"]; LX.add_atlas_detail(A); LX.apply_atlas_look(A)
    for srb in A["srbs"]:
        vis(srb, [(1, False)])
    root.rotation_euler = (math.radians(-74), 0, 0)    # nose toward +Y (east, downrange), nearly horizontal
    root.location = (0, -30, 0)
    st = MD.build_m2020(with_inside=False); st["root"].parent = A["centaur"]
    st["root"].rotation_euler = (math.pi, 0, 0); st["root"].location = (0, 0, 46.9 + 2.68)
    earthshine(craft_coll("craft04", [root]), 1.3)
    mrd = S.plume_mat("rd180_vac2", core=(1.0, 0.8, 0.5), edge=(1.0, 0.38, 0.1), strength=0.14, length=120)
    S.plume("rd_vac", A["core"], (0, 0, -2.85), 1.6, 40.0, 120, mrd)
    # fairing: hinge open 0..18 deg over 6 frames, then release and drift out/back with tumble
    f0 = 338
    for k, hng in enumerate(A["fairing"]):
        sgn = 1 if k == 0 else -1
        mid = hng.location.copy(); out = Vector((mid.x, mid.y, 0)).normalized()
        axis_rot = 1  # rotation about local Y-ish: compute an euler about the tangent
        tan = Vector((-out.y, out.x, 0))
        def rf(f, tan=tan, out=out):
            t = (f - f0) / 24.0
            if t <= 0:
                return (0, 0, 0)
            ang = min(t / 0.25, 1.0) * math.radians(18) + max(0, t - 0.25) * math.radians(28)
            q = Quaternion(tan, -ang)
            return q.to_euler()
        def fn(f, mid=mid, out=out):
            t = (f - f0) / 24.0
            if t <= 0.25:
                return tuple(mid)
            tt = t - 0.25
            return tuple(mid + out * (3.0 * tt + 1.5 * tt * tt) - Vector((0, 0, 1)) * (6.0 * tt * tt))
        key_path(hng, 313, 408, fn, step=1, rot_fn=rf)
    # look along the vehicle from ahead-left, Earth below
    def wp(local):
        return root.matrix_world @ Vector(local)
    bpy.context.view_layer.update()
    nose = wp((0, 0, 50)); mid = wp((0, 0, 38))
    cam_rig([(313, nose + Vector((-22, 18, 9)), mid), (408, nose + Vector((-30, 8, 12)), wp((0, 0, 44)))],
            lens=30, shake=(0.0025, 3.0, 313, 408))
    LABELS.update({"fairing": A["fairing"][0], "spacecraft": st["root"]})


# ================================================================ S05 · BECO (T+4:22), Atlas/Centaur sep (4:28), Centaur MES1 (~4:38)
def s05():
    sd = Vector((0.35, 0.75, 0.55)).normalized()
    E = space_earth_setup(150e3, 29.5, -70.0, 0.0, sd)
    A = MD.build_atlas(); root = A["root"]; LX.add_atlas_detail(A); LX.apply_atlas_look(A)
    for srb in A["srbs"]:
        vis(srb, [(1, False)])
    for h in A["fairing"]:
        vis(h, [(1, False)])
    root.rotation_euler = (math.radians(-80), 0, 0); root.location = (0, -20, 0)
    st = MD.build_m2020(with_inside=False); st["root"].parent = A["centaur"]
    st["root"].rotation_euler = (math.pi, 0, 0); st["root"].location = (0, 0, 46.9 + 2.68)
    earthshine(craft_coll("craft05", [root]), 1.3)
    mrd = S.plume_mat("rd180_vac3", core=(1.0, 0.8, 0.5), edge=(1.0, 0.38, 0.1), strength=0.45, length=120)
    S.plume("rd_vac3", A["core"], (0, 0, -2.85), 1.6, 40.0, 120, mrd)
    set_pstr(mrd, [(409, 0.14), (428, 0.14), (432, 0.0)])
    mrl = S.plume_mat("rl10", core=(0.85, 0.85, 1.0), edge=(0.3, 0.4, 1.0), strength=0.0, length=40)
    S.plume("rl10_pl", A["centaur"], (0, 0, 33.4 - 2.2), 0.7, 9.0, 40, mrl)
    set_pstr(mrl, [(468, 0.0), (471, 0.8), (476, 0.28), (504, 0.22)])
    # separation at f440: core falls back along -axis (Centaur keeps coasting, retro motors on the core)
    fs = 440
    def core_fn(f):
        t = max(0.0, (f - fs) / 24.0); return (0, 0, -(0.6 * t + 1.4 * t * t))
    def core_rot(f):   # no tumble until the interstage has slid clear of the Centaur (~3.5 m, t ~ 1.5 s): the
        # core pivots at its base, 34 m below the interface, so any earlier tilt swings the ISA into the Centaur
        t = max(0.0, (f - fs) / 24.0 - 1.5); return (0.05 * t * t, 0.025 * t, 0)
    key_path(A["core"], 409, 504, core_fn, step=1, rot_fn=core_rot)
    def cen_fn(f):   # after ignition the Centaur pulls away forward
        t = max(0.0, (f - 470) / 24.0); return (0, 0, 2.0 * t * t)
    key_path(A["centaur"], 409, 504, cen_fn, step=2)
    # retro puffs at the ISA
    pm = S.cloud_mat("retro", (0.92, 0.9, 0.86), emit=(1.0, 0.75, 0.45), estr=0.0)
    L.kinput(pm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], [(fs - 1, 0), (fs, 25.0), (fs + 6, 0.0)])
    L.kinput(pm.node_tree.nodes["Principled BSDF"].inputs["Alpha"], [(fs, 0.8), (fs + 8, 0.35), (fs + 24, 0.0)])
    for k in range(4):
        a = TAU * k / 4 + 0.4
        o = S.puff(f"retro{k}", A["core"], (2.2 * math.cos(a), 2.2 * math.sin(a), 34.0), 0.8, pm, seed=k + 40)
        L.kscale(o, [(fs - 1, 0.01), (fs + 1, 0.4), (fs + 16, 1.4), (fs + 26, 1.9)])
        vis(o, [(409, True), (fs + 26, False)])
    bpy.context.view_layer.update()
    def wp(local):
        return root.matrix_world @ Vector(local)
    sep = wp((0, 0, 36))
    cam_rig([(409, sep + Vector((-26, -14, 10)), sep), (504, sep + Vector((-34, -24, 14)), wp((0, 0, 44)))],
            lens=32, shake=(0.002, 3.0, 409, 504))
    LABELS.update({"centaur": A["centaur"], "core": A["core"]})


# ================================================================ S05X · ascent through the atmosphere, parking orbit, escape
# Times: ULA Mars 2020 booklet (SRB 1:49.3, PLF 3:27.6, BECO 4:22.1, MES1 4:38.1, MECO1 11:27.9, MES2 44:59.5,
# MECO2 52:50.1, separation 57:32.8) and its C3 = 14.49 km^2/s^2. Ascent altitudes are approximate (not published for
# this flight); the parking orbit is taken as ~200 km circular. Ground-track check of this model (azimuth 111 deg):
# crosses South Africa ~T+37 min, MES2 over the southern Indian Ocean, separation at 7.4S 125E (Indonesia) as reported.
MU_E = 398600.4418                       # km^3/s^2
ASC_H = [(0, 0.0), (47, 12.0), (109.3, 45.0), (207.6, 115.0), (262.1, 150.0), (278.1, 155.0), (450, 185.0), (687.9, 200.0)]
ASC_S = [(0, 0.0), (47, 4.0), (109.3, 60.0), (207.6, 300.0), (262.1, 500.0), (278.1, 560.0), (450, 1400.0), (687.9, 2835.0)]
LAYERS = [("tropo", 0, 12, (0.35, 0.72, 1.00)), ("strato", 12, 50, (0.24, 0.50, 1.00)),
          ("meso", 50, 85, (0.38, 0.36, 1.00)), ("thermo", 85, 600, (0.62, 0.32, 0.95))]
G_TAB = [(0, 0.0), (12, 120.0), (50, 330.0), (85, 480.0), (100, 540.0), (200, 700.0), (600, 1000.0)]
TKEYS = [(1545, 0.0), (1558, 47.0), (1572, 109.3), (1590, 207.6), (1602, 262.1), (1608, 278.1), (1640, 687.9),
         (1662, 1000.0), (1684, 2699.5), (1704, 3170.1), (1724, 3452.8), (1776, 7000.0)]


def pchip(tab):
    """Monotone cubic (Fritsch-Carlson) through [(x, y)]: no overshoot, so altitude never dips."""
    xs = [a for a, _ in tab]; ys = [b for _, b in tab]; n = len(xs)
    d = [(ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]) for i in range(n - 1)]
    m = [d[0]] + [0.0 if d[i - 1] * d[i] <= 0 else 2 / (1 / d[i - 1] + 1 / d[i]) for i in range(1, n - 1)] + [d[-1]]
    def f(x):
        if x <= xs[0]:
            return ys[0]
        if x >= xs[-1]:
            return ys[-1] + m[-1] * (x - xs[-1])
        i = max(k for k in range(n - 1) if xs[k] <= x); h = xs[i + 1] - xs[i]; t = (x - xs[i]) / h
        return ((2 * t ** 3 - 3 * t * t + 1) * ys[i] + (t ** 3 - 2 * t * t + t) * h * m[i]
                + (-2 * t ** 3 + 3 * t * t) * ys[i + 1] + (t ** 3 - t * t) * h * m[i + 1])
    return f


def mission_track():
    """t (s) -> (downrange angle deg, altitude km) in the inertial plane of the parking orbit."""
    Re = 6371.0; h_of = pchip(ASC_H); s_of = pchip(ASC_S)
    rp = Re + 200.0; rate = math.degrees(math.sqrt(MU_E / rp ** 3)); th1 = math.degrees(2835.0 / Re)
    C3 = 14.49; e = 1 + rp * C3 / MU_E; a = MU_E / C3; n = math.sqrt(MU_E / a ** 3); p = rp * (1 + e)
    tp = 3050.0; thp = th1 + (tp - 687.9) * rate
    def hyp(t):
        M = n * (t - tp); F = math.asinh(M / e) if abs(M) > 1e-9 else 0.0
        for _ in range(40):
            F -= (e * math.sinh(F) - F - M) / (e * math.cosh(F) - 1)
        nu = 2 * math.atan(math.sqrt((e + 1) / (e - 1)) * math.tanh(F / 2))
        return thp + math.degrees(nu), p / (1 + e * math.cos(nu)) - Re
    def tr(t):
        if t <= 687.9:
            return math.degrees(s_of(t) / Re), h_of(t)
        circ = (th1 + (t - 687.9) * rate, 200.0)
        if t <= 2699.5:
            return circ
        hy = hyp(t)
        if t >= 3170.1:
            return hy
        u = ease((t - 2699.5) / (3170.1 - 2699.5))
        return circ[0] + (hy[0] - circ[0]) * u, circ[1] + (hy[1] - circ[1]) * u
    return tr


def g_alt(h):
    """Display altitude (km): the thin atmosphere is stretched so its layers can be read (marked on screen)."""
    if h >= G_TAB[-1][0]:
        return G_TAB[-1][1] + (h - G_TAB[-1][0])
    for (h0, g0), (h1, g1) in zip(G_TAB, G_TAB[1:]):
        if h <= h1:
            return g0 + (g1 - g0) * (h - h0) / (h1 - h0)


def plane_pt(th_deg, h_km):
    r = (6371.0 + g_alt(h_km)) * 1000.0; a = math.radians(th_deg)
    return Vector((r * math.sin(a), 0.0, r * math.cos(a)))


def annulus(name, r0, r1, n, parent, m, th0=0.0, th1=TAU):
    """Flat ring in the XZ plane (faces the -Y camera), optionally a partial arc."""
    verts, faces = [], []
    for i in range(n + 1):
        a = th0 + (th1 - th0) * i / n
        verts += [(r0 * math.sin(a), 0, r0 * math.cos(a)), (r1 * math.sin(a), 0, r1 * math.cos(a))]
        if i < n:
            faces.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    o = L.link(bpy.data.objects.new(name, me)); o.parent = parent; L.set_mat(o, m)
    o.visible_shadow = False
    return o


def glow_mat(name, color, strength, alpha=1.0):
    """Additive glow: emission over a transparent surface (alpha scales the emission, never hides what is behind)."""
    m = bpy.data.materials.new(name); nt = L._p(m); nt.nodes.remove(nt.nodes["Principled BSDF"])
    e = L.node(nt, "ShaderNodeEmission", 0, 100, Color=(*color, 1), Strength=strength * alpha)
    t = L.node(nt, "ShaderNodeBsdfTransparent", 0, -100)
    add = L.node(nt, "ShaderNodeAddShader", 200, 0); nt.links.new(e.outputs[0], add.inputs[0]); nt.links.new(t.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], nt.nodes["Material Output"].inputs[0])
    return m


def s05x():
    F0, F1 = SHOTS["s05x_layers"]
    L.setup_render(RES, SPP, exposure=-0.25, look="AgX - Medium High Contrast", mblur=0.0)
    L.world_space(0.4, rot_z=1.2)
    tr = mission_track(); t_of = pchip(TKEYS)
    root = L.empty("plane_root"); root.rotation_euler = (0, math.radians(-12.0), 0)
    sd = Vector((-0.45, -0.8, 0.4)).normalized()
    E = L.earth(R_E, (0, 0, 0), sun_dir=sd, clouds="inline", atmo=False, segs=384)
    az = 111.0
    orient_planet(E["root"], 28.56, -80.58, -math.degrees(math.atan2(math.sin(math.radians(az)), -math.cos(math.radians(az)))))
    spin = L.empty("earth_spin", (0, 0, 0), root); spin.rotation_mode = "QUATERNION"
    bpy.context.view_layer.update()
    pole = (E["root"].matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()
    E["root"].parent = spin            # identity parent inverse: the planet turns with the plane root (launch site = path start)
    pole_l = pole                      # pole in the spin's local frame = the oriented planet's own +Z
    wE = 2 * math.pi / 86164.1
    for f in range(F0, F1 + 1, 2):
        spin.rotation_quaternion = Quaternion(pole_l, wE * t_of(f)); spin.keyframe_insert("rotation_quaternion", frame=f)
    L.sun_from(sd, strength=4.0)
    # ---- atmosphere layers (stretched), boundary lines, Karman line
    lab = {}
    for name, h0, h1, col in LAYERS:
        r0 = (6371.0 + g_alt(h0)) * 1000.0; r1 = (6371.0 + g_alt(h1)) * 1000.0
        if name == "thermo":     # fades out upward: three sub-bands
            for k in range(3):
                ra = r0 + (r1 - r0) * k / 3; rb = r0 + (r1 - r0) * (k + 1) / 3
                annulus(f"band_{name}{k}", ra, rb, 720, root, glow_mat(f"bm_{name}{k}", col, 1.3, 0.11 * (1 - k / 3.0)))
        else:
            annulus(f"band_{name}", r0, r1, 720, root, glow_mat(f"bm_{name}", col, 1.3, 0.13))
        annulus(f"line_{name}", r1 - 600, r1 + 600, 720, root, glow_mat(f"lm_{name}", col, 2.2))
        lab[f"L_{name}"] = L.empty(f"L_{name}", tuple(plane_pt(-1.4, (h0 + min(h1, 200)) / 2)), root)
    rk = (6371.0 + g_alt(100)) * 1000.0
    km = glow_mat("karman_m", (1.0, 1.0, 1.0), 1.8)
    for k in range(180):                                # dashed: 180 dashes around the planet
        a0 = TAU * k / 180
        annulus(f"karman{k}", rk - 700, rk + 700, 3, root, km, a0, a0 + TAU / 360)
    lab["L_karman"] = L.empty("L_karman", tuple(plane_pt(-1.4, 100)), root)
    # ---- camera: frame width W(f) (km) and centre; act 1 hugs the limb, act 2 pulls back to the whole planet
    pts_far = [root.matrix_world @ plane_pt(*tr(t)) for t in range(3000, 6201, 100)]
    xs = [p.x for p in pts_far] + [-R_E * 1.15, R_E * 1.15]; zs = [p.z for p in pts_far] + [-R_E * 1.15, R_E * 1.15]
    c2 = Vector(((max(xs) + min(xs)) / 2, 0, (max(zs) + min(zs)) / 2))
    w2 = max(max(xs) - min(xs), (max(zs) - min(zs)) * 16 / 9) * 1.08 / 1000.0
    def wc_act1(th, rad_km, w):
        return (root.matrix_world @ plane_pt(th, 0)).normalized() * (R_E + rad_km * 1000.0), w
    K1 = [(F0, 1.2, 240, 900.0), (1572, 1.6, 290, 1000.0), (1602, 4.5, 360, 1600.0), (1640, 12.5, 460, 3500.0)]
    cE = Vector((0, 0, 0))
    K2 = [(1640, None, None), (1662, cE, 31000.0), (1708, cE, 33000.0), (1748, c2, max(w2, 40000.0))]
    def cam_state(f):
        if f <= K1[-1][0]:
            i = max(k for k in range(len(K1)) if K1[k][0] <= f); j = min(i + 1, len(K1) - 1)
            u = 0.0 if i == j else ease((f - K1[i][0]) / (K1[j][0] - K1[i][0]))
            th = K1[i][1] + (K1[j][1] - K1[i][1]) * u; rr = K1[i][2] + (K1[j][2] - K1[i][2]) * u
            w = math.exp(math.log(K1[i][3]) + (math.log(K1[j][3]) - math.log(K1[i][3])) * u)
            return wc_act1(th, rr, w)
        ks = [(1640,) + wc_act1(K1[-1][1], K1[-1][2], K1[-1][3])] + K2[1:]
        if f >= ks[-1][0]:
            return ks[-1][1], ks[-1][2] * (1.0 + 0.03 * (f - ks[-1][0]) / max(1, F1 - ks[-1][0]))
        i = max(k for k in range(len(ks)) if ks[k][0] <= f); (fa, ca, wa), (fb, cb, wb) = ks[i], ks[i + 1]
        x = max(0.0, min(1.0, (f - fa) / (fb - fa)))
        u = 1 - (1 - x) ** 2.2 if fa == 1640 else ease(x)     # leave the limb fast so the craft stays in frame
        w = math.exp(math.log(wa) + (math.log(wb) - math.log(wa)) * u)
        wu = u if abs(math.log(wb / wa)) < 1e-6 else (math.log(w) - math.log(wa)) / (math.log(wb) - math.log(wa))
        return ca.lerp(cb, wu ** 2.0 if fa == 1640 else wu), w
    lens = 50.0
    keys = []
    for f in range(F0, F1 + 1):
        c, w = cam_state(f); D = w * 1000.0 * lens / 36.0
        keys.append((f, c + Vector((0, -D, 0)), c))
    cam_rig(keys, lens=lens, clip=(2000.0, 1e10), interp="LINEAR")
    wf = {f: cam_state(f)[1] * 1000.0 for f in range(F0, F1 + 1)}   # metres across the frame
    # ---- trajectory: one curve per phase, revealed behind the craft (point index = frame)
    phases = [("asc", 1545, 1640, (1.0, 0.45, 0.08), 1.1), ("coast", 1640, 1684, (0.25, 0.7, 1.0), 1.0),
              ("burn2", 1684, 1704, (1.0, 0.38, 0.05), 1.3), ("esc", 1704, F1, (1.0, 0.8, 0.35), 1.0)]
    for nm, fa, fb, col, stg in phases:
        cu = bpy.data.curves.new(f"traj_{nm}", "CURVE"); cu.dimensions = "3D"
        sp = cu.splines.new("POLY"); N = (fb - fa) * 4; sp.points.add(N)
        for i in range(N + 1):
            t = t_of(fa + (fb - fa) * i / N); sp.points[i].co = (*plane_pt(*tr(t)), 1.0)
        cu.bevel_resolution = 2; cu.use_fill_caps = True; cu.bevel_factor_mapping_end = "RESOLUTION"
        o = L.link(bpy.data.objects.new(f"traj_{nm}", cu)); o.parent = root; o.visible_shadow = False
        o.data.materials.append(glow_mat(f"tm_{nm}", col, stg))
        for f in range(F0, F1 + 1):
            cu.bevel_depth = wf[f] * 0.0011; cu.keyframe_insert("bevel_depth", frame=f)
            cu.bevel_factor_end = max(0.0, min(1.0, (f - fa) / (fb - fa))); cu.keyframe_insert("bevel_factor_end", frame=f)
        vis(o, [(F0, False), (fa + 1, True)])
    # dashed preview of the rest of the escape leg ("toward Mars"), after separation
    pts = [plane_pt(*tr(t)) for t in range(3453, 9001, 60)]
    dash = glow_mat("todash_m", (1.0, 0.85, 0.45), 1.6)
    segs_ = [(tuple(pts[i]), tuple(pts[i + 1])) for i in range(0, len(pts) - 1, 2)]
    d_o = L.ribbon_lines("to_mars_dash", segs_, 90000.0, root, dash); d_o.visible_shadow = False
    vis(d_o, [(F0, False), (1728, True)])
    lab["to_mars"] = L.empty("to_mars", tuple(plane_pt(*tr(6000.0))), root)
    # ---- the craft marker (bright core + soft halo) and event rings that pop as it passes
    craft = L.sphere("craft_dot", 1.0, (0, 0, 0), root, 24, 12); L.set_mat(craft, L.emission_mat("cdot_m", (1, 0.95, 0.85), 30.0))
    halo = L.sphere("craft_halo", 1.0, (0, 0, 0), craft, 24, 12); L.set_mat(halo, glow_mat("halo_m", (1.0, 0.7, 0.35), 2.0, 0.5))
    halo.scale = (3.2, 3.2, 3.2); halo.visible_shadow = False; craft.visible_shadow = False
    for f in range(F0, F1 + 1):
        craft.location = plane_pt(*tr(t_of(f))); craft.keyframe_insert("location", frame=f)
        r = wf[f] * 0.0036; craft.scale = (r, r, r); craft.keyframe_insert("scale", frame=f)
    EV = [("ev_srb", 1572), ("ev_plf", 1590), ("ev_sep1", 1602), ("ev_meco1", 1640), ("ev_mes2", 1684),
          ("ev_meco2", 1704), ("ev_sep", 1724)]
    rm = glow_mat("ring_m", (1.0, 1.0, 1.0), 8.0)
    for nm, fe in EV:
        pos = plane_pt(*tr(t_of(fe)))
        o = annulus(nm, 0.78, 1.0, 48, root, rm, 0, TAU); o.location = pos
        e = L.empty(nm + "_lab", tuple(pos), root); lab[nm] = e
        for f in range(fe - 1, F1 + 1):
            base = wf[f] * 0.0085; u = (f - fe) / 6.0
            k = 0.0 if f < fe else (1.6 - 0.6 * ease(u) if u < 1 else 1.0)
            o.scale = (base * k,) * 3; o.keyframe_insert("scale", frame=f)
        vis(o, [(F0, False), (fe, True)])
    LABELS.update(lab); LABELS["craft"] = craft


# ================================================================ S06 · spacecraft separation (T+57:32.8) over Indonesia
def s06():
    el, az, hd = math.radians(-20.0), math.radians(288.0), math.radians(30.0)
    v = Vector((-math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)))
    sd = (Matrix.Rotation(hd, 3, "Z") @ v).normalized()
    E = space_earth_setup(1200e3, -7.0, 112.0, 30.0, sd, exposure=-0.3)
    sun_disc(sd, strength=80.0)
    A = MD.build_atlas(); LX.add_atlas_detail(A); LX.apply_atlas_look(A)
    for x in [A["core"]] + A["srbs"] + A["fairing"]:
        vis(x, [(1, False)])
    root = A["root"]; root.rotation_euler = (math.radians(-60), 0, math.radians(20)); root.location = (0, 0, -40)
    st = MD.build_m2020(with_inside=False); st["root"].parent = A["centaur"]
    st["root"].rotation_euler = (math.pi, 0, 0); st["root"].location = (0, 0, 46.9 + 2.68)
    fs = 540
    spin = L.empty("sc_spin", (0, 0, 46.9 + 2.68), A["centaur"])
    st["root"].parent = spin; st["root"].location = (0, 0, 0)
    def fn(f):
        t = max(0.0, (f - fs) / 24.0); return (0, 0, 46.9 + 2.68 + 0.45 * t)
    def rf(f):   # 2 rpm spin after release (12 deg/s), slight wobble
        t = max(0.0, (f - fs) / 24.0); return (0.01 * math.sin(t * 3), 0, math.radians(12) * t)
    key_path(spin, 505, 600, fn, step=1, rot_fn=rf)
    bpy.context.view_layer.update()
    c = spin.matrix_world.translation
    ax = (A["centaur"].matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()
    # the sun is 20 deg below the local horizon (Java ~19:47): lit faces point down toward Earth, so the camera sits
    # on the sun's side looking away from it, down at the night side and its city lights
    sh = Vector((sd.x, sd.y, 0)).normalized()
    # key light on the vehicle only (light linking): the real sun is 20 deg below the craft's horizon, which would
    # light only its underside; Earth keeps the true geometry (night side, city lights, sunlit limb)
    coll = bpy.data.collections.new("craft_lit"); bpy.context.scene.collection.children.link(coll)
    def addrec(o):
        if o.name not in coll.objects:
            coll.objects.link(o)
        for ch in o.children:
            addrec(ch)
    addrec(A["centaur"])
    kd = (Matrix.Rotation(math.radians(40), 3, "Z") @ Vector((sd.x, sd.y, 0)).normalized())
    kd = (kd * math.cos(math.radians(18)) + Vector((0, 0, math.sin(math.radians(18))))).normalized()
    key = L.sun_from(kd, strength=3.6)
    key.light_linking.receiver_collection = coll
    earthshine(coll, 0.45, color=(0.55, 0.68, 1.0))   # night side below: only the lit limb and city glow bounce
    caz, cel, cdist = (float(x) for x in os.environ.get("M2020_S06CAM", "40,15,22").split(","))
    cdh = (Matrix.Rotation(math.radians(caz), 3, "Z") @ sh).normalized()
    cd = (cdh * math.cos(math.radians(cel)) + Vector((0, 0, math.sin(math.radians(cel))))).normalized()
    cam_rig([(505, c + cd * cdist, c), (600, c + cd * cdist * 0.85 + ax * 2.5, c + ax * 1.5)],
            lens=30, shake=(0.0015, 4.0, 505, 600))
    LABELS.update({"spacecraft": spin})


# ================================================================ S07 · cruise: 203 days, 472 million km
def s07():
    L.setup_render(RES, max(SPP, 10), exposure=-0.2, look="AgX - Medium High Contrast", mblur=0.2)
    L.world_space(0.5, rot_z=2.0)
    AU = 100.0
    sun_o = L.sphere("sun", 9.0, (0, 0, 0), None, 64, 32)
    sm = bpy.data.materials.new("sun_surf"); nt = L._p(sm); nt.nodes.remove(nt.nodes["Principled BSDF"])
    t = L.tex_node(nt, f"{L.ASSETS}/2k_sun.jpg", -600, 0)
    em = L.node(nt, "ShaderNodeEmission", -200, 0, Strength=18.0); nt.links.new(t.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs[0]); L.set_mat(sun_o, sm)
    pl = light("sun_light", "POINT", (0, 0, 0), 2.2e6, (1, 0.97, 0.92), 5.0)
    def ring(name, rfn, color, strength, n=360, r=0.38):
        pts = [(rfn(TAU * i / n) * math.cos(TAU * i / n), rfn(TAU * i / n) * math.sin(TAU * i / n), 0) for i in range(n)]
        pairs = [(pts[i], pts[(i + 1) % n]) for i in range(n)]
        o = L.ribbon_lines(name, pairs, r, None, L.emission_mat(name + "_m", color, strength))
        o.visible_shadow = False
        return o
    rE = lambda th: 1.0 * AU
    a_m, e_m, w_m = 1.524, 0.0934, math.radians(336)
    rM = lambda th: a_m * (1 - e_m ** 2) / (1 + e_m * math.cos(th - w_m)) * AU
    ring("orbit_earth", rE, (0.35, 0.65, 1.0), 2.0)
    ring("orbit_mars", rM, (1.0, 0.45, 0.2), 2.0)
    # Earth at launch 307.6 deg -> arrival 147.7; Mars 339 -> 88 deg; 203 days
    sd = Vector((1, 0, 0))
    Ep = L.earth(6.5, (0, 0, 0), sun_dir=sd, clouds="inline", atmo=False, night=False, segs=96)   # not to scale
    Mr = L.mars(4.8, (0, 0, 0), sun_dir=sd, atmo=False, segs=96)
    F0, F1 = 612, 708
    def th_e(f):
        u = ease((f - F0) / (F1 - F0)); return math.radians(307.6 + 203 * 0.9856 * u)
    def th_m(f):
        u = ease((f - F0) / (F1 - F0)); return math.radians(339 + 109 * u)
    key_path(Ep["root"], 601, 720, lambda f: (math.cos(th_e(f)) * AU, math.sin(th_e(f)) * AU, 0), step=2)
    key_path(Mr["root"], 601, 720, lambda f: (math.cos(th_m(f)) * rM(th_m(f)), math.sin(th_m(f)) * rM(th_m(f)), 0), step=2)
    # transfer arc (visual interpolation between the two endpoints, faster near perihelion)
    th0, th1 = math.radians(307.6), math.radians(307.6 + 140.4)
    r0, r1 = 1.015 * AU, rM(math.radians(88))
    def arc(u):
        th = th0 + (th1 - th0) * u; r = r0 + (r1 - r0) * (u ** 1.35)
        return Vector((r * math.cos(th), r * math.sin(th), 0))
    N = 160
    pairs = [(tuple(arc(i / N)), tuple(arc((i + 1) / N))) for i in range(N)]
    # reveal: one ribbon per segment, popping on as the craft passes
    trm = L.emission_mat("traj", (1.0, 0.85, 0.4), 6.0)
    craft = L.sphere("craft", 1.6, tuple(arc(0)), None, 16, 8); L.set_mat(craft, L.emission_mat("craft_m", (1, 0.95, 0.8), 40.0))
    def u_of(f):
        x = ease((f - F0) / (F1 - F0)); return x ** 0.85
    key_path(craft, 601, 720, lambda f: tuple(arc(u_of(f))), step=1)
    segs = []
    for i in range(0, N, 4):
        o = L.ribbon_lines(f"traj{i}", pairs[i:i + 4], 0.7, None, trm); o.visible_shadow = False
        fon = next((f for f in range(F0, F1 + 2) if u_of(f) >= (i + 4) / N), F1)
        vis(o, [(601, False), (fon, True)])
    cen = Vector((0, 30, 0))
    cam_rig([(601, Vector((-50, -310, 340)), Vector((0, 8, 0))), (720, Vector((45, -285, 330)), Vector((0, 18, 0)))],
            lens=30, clip=(1, 1e9))
    LABELS.update({"earth": Ep["root"], "mars": Mr["root"], "sun": sun_o, "craft": craft})


# ================================================================ S08 · arrival: cruise stage sep (E-10 min), balance masses
def s08():
    L.setup_render(RES, SPP, exposure=-0.35, look="AgX - Medium High Contrast", mblur=0.4)
    L.world_space(0.35, rot_z=3.0)
    alt = 3700e3                                    # ~10 min before entry interface
    P0 = Vector((9, -11, 3)); v = (-P0).normalized()
    right = v.cross(Vector((0, 0, 1))).normalized(); up = right.cross(v).normalized()
    vr = (Matrix.Rotation(math.radians(-26), 3, right) @ v).normalized()     # disc centre 26 deg below the view axis
    Mr = L.mars(R_M, tuple(vr * (R_M + alt)), sun_dir=Vector((0, 0, 1)))
    orient_planet(Mr["root"], 18.4, 77.5, heading=0)
    q = Vector((0, 0, 1)).rotation_difference(-vr)                          # Jezero faces the spacecraft
    Mr["root"].rotation_euler = (q.to_matrix().to_4x4() @ Mr["root"].rotation_euler.to_matrix().to_4x4()).to_euler()
    sd = (-vr * 0.55 + right * 0.65 + up * 0.5).normalized()                 # mid-afternoon at Jezero, craft side-lit
    Mr["atmo"].parent = None; bpy.data.objects.remove(Mr["atmo"])
    Mr["atmo"] = L.atmosphere_shell("mars_atmo", R_M * 1.012, Mr["root"], sd, (0.95, 0.68, 0.45), 1.1, 4.0, R_M, sunset=(0.4, 0.55, 0.95))
    L.sun_from(sd, strength=3.0)   # ~43% of Earth's sunlight
    st = MD.build_m2020(with_inside=False); root = st["root"]
    root.rotation_euler = (math.radians(180 - 35), 0, math.radians(30))   # cruise attitude, heat shield ahead
    fs = 744
    cs = st["cruise"]
    bpy.context.view_layer.update()
    up = (root.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()
    def cs_fn(f):
        t = max(0.0, (f - fs) / 24.0); return (0, 0, 2.1 + 0.6 * t)
    def cs_rot(f):
        t = max(0.0, (f - fs) / 24.0); return (0.05 * t, 0.03 * t, 0)
    key_path(cs, 721, 816, cs_fn, step=1, rot_fn=cs_rot)
    # 2 x 77 kg tungsten cruise balance masses ejected sideways
    fb = 770
    for k, c in enumerate(st["cbm"]):
        p0 = c.location.copy(); d = Vector((p0.x, p0.y, 0)).normalized()
        key_path(c, 721, 816, lambda f, p0=p0, d=d: tuple(p0 + d * max(0.0, (f - fb) / 24.0) * 3.0),
                 rot_fn=lambda f, k=k: (max(0, f - fb) * 0.15, max(0, f - fb) * 0.1 * (k + 1), 0))
    # entry vehicle turns to entry attitude (heat shield toward Mars)
    L.krot(root, [(721, (180 - 35, 0, 30)), (782, (180 - 35, 0, 30)), (816, (180 - 8, 0, 34))])
    # small RCS puffs during the turn
    pm = S.cloud_mat("rcs", (0.9, 0.9, 0.9), alpha=0.6)
    for k in range(2):
        a = TAU * k / 2
        o = S.puff(f"rcs{k}", st["backshell"], (1.65 * math.cos(a), 1.65 * math.sin(a), 0.7), 0.25, pm, seed=k + 60)
        L.kscale(o, [(783, 0.01), (785, 0.6), (800, 1.8), (801, 0.01)])
    cam_rig([(721, (9, -11, 3), (0, 0, 0)), (816, (11.5, -14, 3.8), (0, 0, -0.6))], lens=32, clip=(0.1, 1e10), shake=(0.0015, 4, 721, 816))
    LABELS.update({"cruise": cs, "cbm": st["cbm"][0], "mars": Mr["root"]})


# ================================================================ S09 · atmospheric entry: 19,500 km/h, ~1,300 C
def s09():
    L.setup_render(RES, SPP, exposure=-0.5, look="AgX - Medium High Contrast", mblur=0.5)
    L.world_space(0.15, rot_z=3.0)
    sd = Vector((0.2, 0.75, 0.45)).normalized()
    alt = 70e3
    Mr = L.mars(R_M, (0, 0, -(R_M + alt)), sun_dir=sd, atmo=False, bump=1.0)
    Mr["atmo"] = L.atmosphere_shell("mars_atmo", R_M * 1.03, Mr["root"], sd, (0.95, 0.66, 0.42), 1.6, 4.0, R_M, sunset=(0.4, 0.55, 0.95))
    orient_planet(Mr["root"], 17.0, 74.0, heading=-60)
    L.sun_from(sd, strength=3.0)
    st = MD.build_m2020(with_cruise=False, with_inside=False); root = st["root"]
    for c in st["cbm"]:
        vis(c, [(1, False)])
    vel = Vector((0, 1, -0.28)).normalized()            # flying "east", descending 15 deg
    q = Vector((0, 0, -1)).rotation_difference(vel)       # heat shield (-Z) into the flow
    aoa = Quaternion(Vector((1, 0, 0)), math.radians(16))  # 16 deg angle of attack (lifting entry)
    root.rotation_mode = "QUATERNION"; root.rotation_quaternion = q @ aoa
    # plasma: shock-layer glow hugging the heat shield + a long turbulent wake
    hsg = L.lathe("shock", [(0.0, -1.2), (1.4, -0.95), (2.45, -0.25), (2.6, 0.15)], 96, st["heatshield"], cap_bottom=False, cap_top=False)
    pmat = S.plume_mat("shock_m", core=(1.0, 0.62, 0.25), edge=(1.0, 0.3, 0.1), strength=0.0, length=2.0)
    L.set_mat(hsg, pmat); hsg.visible_shadow = False
    wake = S.plume("wake", root, (0, 0, 0.5), 2.3, 4.2, 30.0, S.plume_mat("wake_m", core=(1.0, 0.42, 0.16), edge=(0.85, 0.2, 0.42), strength=0.0, length=30.0),
                   rot=(math.pi, 0, 0))
    wm = wake.material_slots[0].material
    set_pstr(pmat, [(817, 0.0), (850, 0.5), (885, 1.4), (936, 1.0)])
    set_pstr(wm, [(817, 0.0), (850, 0.03), (885, 0.1), (936, 0.07)])
    gl = light("plasma_light", "POINT", (0, 0, -2.0), 0.0, (1.0, 0.55, 0.25), 2.0, root)
    # (was 1.2e5 W two metres in front of the shield: it lit the PICA itself into a white disc. The shield stays
    # dark brown in every JPL render; the glow belongs to the gas around it)
    L.kprop(gl.data, "energy", [(817, 0), (885, 3.5e3), (936, 2.5e3)])
    # charring: heat shield darkens through entry
    pb = M("pica").node_tree.nodes["Principled BSDF"]
    # side-on, a little behind and above (as in JPL's EDL animation): the shield edge-on with the glowing shock
    # layer wrapping its rim and the wake streaming back past the backshell. Face-on, the shock glow covered the
    # whole shield and read as a lamp.
    cam, cr, ca = cam_rig([(817, (-11.5, -3.5, 2.8), (0, 0.2, -0.4)), (936, (-10.0, -5.5, 2.0), (0, 0.6, -0.6))], lens=28,
                          shake=(0.004, 2.0, 840, 936))
    shake_keys(cam, 880, 936, 0.006, 1.6)
    LABELS.update({"heatshield": st["heatshield"]})


# ---------------------------------------------------------------- shared: Mars low-altitude world
def mars_low(alt_cam_note="", near=False, sun_dir=None, haze_far=None):
    sd = sun_dir or Vector((-0.55, 0.62, 0.48)).normalized()
    E = ME.mars_surface(near=80.0 if near else 40.0, near_res=560 if near else 60, rocks=near)
    ME.world_mars_sky(sd, 1.35); ME.mars_sun(sd, 2.3)
    if haze_far:
        ME.set_haze(1.35, haze_far)
    return E, sd


# ================================================================ S10 · parachute (~11 km, Mach 1.7) + heat shield separation
def s10():
    L.setup_render(RES, SPP, exposure=-0.15, look="AgX - Base Contrast", mblur=0.5)
    E, sd = mars_low(haze_far=55000.0)
    H = 9000.0   # scene altitude of the vehicle (m); the real deploy is at ~11 km
    st = MD.build_m2020(with_cruise=False, with_inside=False); root = st["root"]
    for c in st["cbm"]:
        vis(c, [(1, False)])
    # inside the aeroshell the rover is stowed: mast down, arm folded, wheels tucked up (it only fits a 4.5 m shell
    # that way). Placement found with check_clearance: no rover part crosses the heat shield, no descent-stage part
    # crosses the backshell.
    ds = MD.build_descent_stage(); ds["root"].parent = root; ds["root"].location = (0, 0, 0.45)
    pv = NM.build_perseverance(); pv["root"].parent = root; pv["root"].location = (0, 0, -0.45)
    stow_arm(pv); NM.stow_mast(pv); stow_mobility(pv, MOB_STOW)
    # descent: fall ~ 160 m over the shot; slight sway under the chute
    def fn(f):
        t = (f - 937) / 24.0; return (0, 0, H - 95.0 * t)
    key_path(root, 937, 1032, fn, step=2)
    L.krot(root, [(937, (12, 0, 0)), (960, (10, 0, 0)), (968, (-6, 2, 0)), (980, (4, -2, 0)), (995, (-2, 1, 0)), (1032, (1, 0, 0))])
    # six entry balance masses ejected before the chute (bank-angle / straighten-up)
    for k in range(6):
        a = TAU * k / 6 + 0.1
        o = L.box(f"ebm{k}", (0.12, 0.2, 0.08), (2.05 * math.cos(a), 2.05 * math.sin(a), 0.28), root, 0.01)
        L.set_mat(o, M("titanium"))
        p0 = o.location.copy(); d = Vector((math.cos(a), math.sin(a), -0.3)).normalized()
        key_path(o, 937, 1032, lambda f, p0=p0, d=d: tuple(p0 + d * max(0.0, (f - 944) / 24.0) * 6.0 + Vector((0, 0, -1)) * 9 * max(0.0, (f - 944) / 24.0) ** 2),
                 step=1, rot_fn=lambda f, k=k: (max(0, f - 944) * 0.3, k, 0))
    # parachute: mortar at f954, line stretch to f960, inflation f960-f969 with overshoot
    ch = MD.build_parachute(); croot = ch["root"]; croot.parent = root; croot.location = (0, 0, 2.15)
    fm = 954
    L.kscale(croot, [(fm - 1, (1, 1, 0.02)), (fm, (1, 1, 0.08)), (fm + 6, (1, 1, 1.0))], "LINEAR")
    can = ch["canopy"]
    infl = [(fm - 1, 0.04), (fm + 6, 0.07), (fm + 10, 0.6), (fm + 14, 1.08), (fm + 18, 0.97), (fm + 24, 1.0)]
    L.kscale(can, [(f, (v, v, 0.6 + 0.4 * min(v, 1.0))) for f, v in infl])
    L.kscale(ch["lines"], [(f, (v, v, 1.0)) for f, v in infl])
    L.krot(can, [(fm + 14, (0, 0, 0)), (fm + 30, (3, -2, 0)), (1000, (-2, 1, 0)), (1032, (2, 0, 0))])
    for fc in L.fcurves(croot):
        pass
    vis(croot, [(937, False), (fm, True)])
    lines = ch["lines"]
    # heat shield separation at f1000: falls away, slowly tumbling
    fh = 1000
    hs = st["heatshield"]
    key_path(hs, 937, 1032, lambda f: (0, 0, -0.5 * 6.0 * max(0.0, (f - fh) / 24.0) ** 2 * 1.0 - max(0.0, (f - fh) / 24.0) * 1.2),
             step=1, rot_fn=lambda f: (math.radians(4) * max(0, f - fh - 14) / 6.0, math.radians(2) * max(0, f - fh - 14) / 8.0, 0))
    # (the tumble starts ~0.6 s after release, once the shield has fallen ~1.5 m clear of the rover's wheels)
    # mortar puff
    pm = S.cloud_mat("mortar", (0.75, 0.6, 0.48), alpha=0.8)
    o = S.puff("mortar_puff", root, (0, 0, 2.4), 0.5, pm, seed=70)
    L.kscale(o, [(fm - 1, 0.01), (fm + 1, 1.0), (fm + 12, 3.0), (fm + 30, 0.01)])
    OFF = [(937, (-8, -9, 13)), (950, (-10, -12, 10)), (966, (-27, -33, -2)), (988, (-29, -34, 2)), (1008, (-7, -8, 13)), (1032, (-6, -7, 12))]
    AIM = [(937, (0, 0, -2)), (950, (0, 0, 0)), (966, (0, 0, 10)), (988, (0, 0, 7)), (1008, (0, 0, -4)), (1032, (0, 0, -6))]
    follow_cam(937, 1032, fn, lambda f: lerpv(OFF, f), lambda f: lerpv(AIM, f), step=2,
               lens=28, clip=(0.2, 1e7), shake=(0.003, 2.5, 937, 1032))
    cam = bpy.context.scene.camera
    shake_keys(cam, fm + 12, fm + 26, 0.012, 1.5)
    LABELS.update({"chute": can, "heatshield": hs, "rover": pv["root"]})


MOB_STOW = 0.6   # m the wheels + rocker-bogie sit higher while stowed (they drop and latch during the sky crane)


def stow_mobility(pv, lift):
    for g in [pv.get("suspension")] + pv["spins"]:
        if g is not None:
            g.location = g.location + Vector((0, 0, lift))


def stow_arm(pv, angle=-90.0):
    a3 = bpy.data.objects.get("pv_arm.003")
    if a3:
        a3.rotation_mode = "XYZ"; e = a3.rotation_euler.copy(); e.z += math.radians(angle); a3.rotation_euler = e
        return a3


# ================================================================ S11 · backshell separation (2.1 km, 320 km/h) + powered descent
def s11():
    L.setup_render(RES, SPP, exposure=-0.15, look="AgX - Base Contrast", mblur=0.5)
    E, sd = mars_low(haze_far=38000.0)
    H = 1700.0
    st = MD.build_m2020(with_cruise=False, with_inside=False); bs_root = st["root"]
    vis(st["heatshield"], [(1, False)])
    for c in st["cbm"]:
        vis(c, [(1, False)])
    ch = MD.build_parachute(); ch["root"].parent = bs_root; ch["root"].location = (0, 0, 2.15)
    def bs_fn(f):
        t = (f - 1033) / 24.0; return (0, 0, H - 85.0 * t)
    key_path(bs_root, 1033, 1128, bs_fn, step=2)
    # the backshell swings on the chute only once the descent stage has dropped clear of it (~1.3 s after
    # release); while attached, both hang level, so no tilt can push the shell through the stage
    L.krot(bs_root, [(1033, (0, 0, 0)), (1080, (0, 0, 0)), (1104, (-3, 2, 0)), (1128, (2, -1, 0))])
    ds = MD.build_descent_stage(); dsr = ds["root"]
    pv = NM.build_perseverance(); pv["root"].parent = dsr; pv["root"].location = (0, 0, -1.45); stow_arm(pv); NM.stow_mast(pv)
    stow_mobility(pv, MOB_STOW)
    fsep, fign = 1046, 1066
    def ds_fn(f):
        t = (f - 1033) / 24.0; base = Vector(bs_fn(f)) + Vector((0, 0, 0.45))   # same seat as in s10
        if f <= fsep:
            return tuple(base)
        tf = (f - fsep) / 24.0
        drop = 0.5 * 3.71 * min(tf, (fign - fsep) / 24.0) ** 2
        if f > fign:
            tp = (f - fign) / 24.0
            div = Vector((14.0 * ease(tp / 1.8) * tp, 6.0 * ease(tp / 1.8) * tp, -(3.0 * tp + 2.5 * tp * tp)))
        else:
            div = Vector((0, 0, 0))
        return tuple(base + Vector((0, 0, -drop)) + div)
    key_path(dsr, 1033, 1128, ds_fn, step=1)
    L.krot(dsr, [(fign, (0, 0, 0)), (fign + 8, (0, -14, 6)), (1100, (0, -8, 4)), (1128, (0, 0, 0))])
    pm = S.plume_mat("mle", core=(1.0, 0.85, 0.65), edge=(1.0, 0.55, 0.3), strength=0.0, length=6.0)
    for i, e in enumerate(ds["engines"]):
        S.plume(f"mle_pl{i}", e, (0, 0, -0.26), 0.1, 0.45, 6.0, pm)
    set_pstr(pm, [(fign - 1, 0.0), (fign + 2, 0.9), (fign + 8, 0.4), (1128, 0.32)])
    gl = light("mle_light", "POINT", (0, 0, -1.0), 0.0, (1.0, 0.7, 0.45), 1.0, dsr)
    L.kprop(gl.data, "energy", [(fign - 1, 0), (fign + 2, 1.5e3), (1128, 1.2e3)])
    OFF = [(1033, (-10, -13, 5)), (1050, (-11, -14, 6)), (1080, (-12, -15, 9)), (1128, (-12, -16, 10))]
    AIM = [(1033, (0, 0, 1.0)), (1050, (0, 0, 0.0)), (1080, (0, 0, -2)), (1128, (0, 0, -3))]
    follow_cam(1033, 1128, ds_fn, lambda f: lerpv(OFF, f), lambda f: lerpv(AIM, f), step=2,
               lens=30, clip=(0.2, 1e7), shake=(0.003, 2.5, 1033, 1128))
    shake_keys(bpy.context.scene.camera, fsep, fsep + 10, 0.01, 1.5)
    LABELS.update({"backshell": bs_root, "descent": dsr})


# ================================================================ S12 · sky crane (~20 m), 7.6 m bridles, touchdown, flyaway
def s12():
    L.setup_render(RES, SPP, exposure=-0.15, look="AgX - Base Contrast", mblur=0.5)
    E, sd = mars_low(near=True)
    h0 = E["h"](0, 0)
    ds = MD.build_descent_stage(); dsr = ds["root"]
    pv = NM.build_perseverance(); pr = pv["root"]; stow_arm(pv); NM.stow_mast(pv, keys=[(1236, 1.0), (1262, 0.0)])
    pr.rotation_euler = (0, 0, math.radians(20)); dsr.rotation_euler = (0, 0, math.radians(20))
    F_LOWER0, F_LOWER1, F_TD, F_CUT, F_END = 1136, 1180, 1216, 1226, 1272
    BR = 7.6
    def ds_z(f):   # descend at 0.75 m/s, touchdown when rover wheels meet the ground
        t_td = (F_TD - f) / 24.0
        return h0 + 2.2 + BR + max(t_td, 0) * 2.8
    def rover_z(f):
        if f <= F_LOWER0:
            return ds_z(f) - 2.2
        u = ease((f - F_LOWER0) / (F_LOWER1 - F_LOWER0))
        return ds_z(f) - 2.2 - BR * u if f < F_TD else h0
    def ds_fn(f):
        if f <= F_CUT:
            return (0, 0, ds_z(min(f, F_TD)) + (0 if f <= F_TD else 0.15 * (f - F_TD) / 24.0))
        t = (f - F_CUT) / 24.0
        return (-4.0 * t * t - 2 * t, 2.5 * t * t, ds_z(F_TD) + 0.15 * (F_CUT - F_TD) / 24 + 4.0 * t + 2.0 * t * t)
    key_path(dsr, 1129, F_END, ds_fn, step=1)
    key_path(pr, 1129, F_END, lambda f: (0, 0, rover_z(min(f, F_TD)) if f < F_TD else h0), step=1)
    L.krot(dsr, [(F_CUT, (0, 0, 20)), (F_CUT + 8, (0, 18, 32)), (F_END, (0, 30, 45))])
    # wheels / suspension deploy: the stowed rover hangs with wheels folded up; they drop and lock (f1162-1176)
    susp = pv["suspension"]
    groups = [susp] + pv["spins"]
    for g in groups:
        if g is None:
            continue
        p = g.location.copy()
        L.kloc(g, [(1160, tuple(p + Vector((0, 0, MOB_STOW)))), (1172, tuple(p - Vector((0, 0, 0.02)))), (1176, tuple(p))])
    # bridles: 3 nylon lines + umbilical, stretched between the descent stage BUD and the rover deck
    tops = []
    for k in range(4):
        a = TAU * k / 3 if k < 3 else 0.0
        top = L.empty(f"bud{k}", (0.12 * math.cos(a), 0.12 * math.sin(a), -0.05), dsr)
        bot = L.empty(f"rattach{k}", (0.45 * math.cos(a), 0.45 * math.sin(a), 1.25) if k < 3 else (0.0, 0.1, 1.25), pr)
        line = L.lathe(f"bridle{k}", [(0.012 if k < 3 else 0.022, 0.0), (0.012 if k < 3 else 0.022, 1.0)], 6, None)
        line.data.transform(Matrix.Rotation(-math.pi / 2, 4, "X"))
        L.set_mat(line, M("cable") if k < 3 else M("dark_metal"))
        line.parent = top
        c = line.constraints.new("STRETCH_TO"); c.target = bot; c.rest_length = 1.0; c.volume = "NO_VOLUME"; c.keep_axis = "PLANE_X"
        vis(line, [(1129, True), (F_CUT, False)])
    # pyro cutter flash at the cut
    fl = light("cut_flash", "POINT", (0, 0, 1.4), 0.0, (1.0, 0.8, 0.5), 0.1, pr)
    L.kprop(fl.data, "energy", [(F_CUT - 1, 0), (F_CUT, 800), (F_CUT + 2, 0)])
    # 8 engine plumes (hydrazine: nearly transparent, faint) + shimmer
    pm = S.plume_mat("mle2", core=(1.0, 0.86, 0.7), edge=(1.0, 0.6, 0.35), strength=0.9, length=5.0)
    for i, e in enumerate(ds["engines"]):
        S.plume(f"mle2_pl{i}", e, (0, 0, -0.26), 0.1, 0.42, 5.0, pm)
    set_pstr(pm, [(1129, 0.32), (F_TD, 0.28), (F_CUT, 0.26), (F_CUT + 3, 0.6), (F_END, 0.5)])
    gl = light("mle2_light", "POINT", (0, 0, -1.0), 1.2e3, (1.0, 0.7, 0.45), 1.0, dsr)
    # dust: a thin translucent sheet blown radially from under the engines (starts ~20 m up, strongest at
    # touchdown and on the flyaway throttle-up), small flattened puffs that fade out
    dm = S.cloud_mat("mars_dust", (0.50, 0.31, 0.18), alpha=0.0)
    L.kinput(dm.node_tree.nodes["Principled BSDF"].inputs["Alpha"],
             [(1150, 0.0), (1180, 0.12), (F_TD, 0.17), (F_CUT + 6, 0.2), (F_END, 0.06)])
    rnd = random.Random(11)
    for i in range(110):
        a = rnd.uniform(0, TAU); r = rnd.uniform(0.6, 3.2)
        x, y = r * math.cos(a), r * math.sin(a)
        p = Vector((x, y, E["h"](x, y) + rnd.uniform(0.05, 0.35)))
        o = S.puff(f"dust{i}", None, tuple(p), rnd.uniform(0.16, 0.38), dm, seed=i + 80, detail=3)
        f0 = rnd.randint(1165, F_TD + 14)
        out = Vector((math.cos(a), math.sin(a), 0.0))
        dist = rnd.uniform(3.0, 7.5); rise = rnd.uniform(0.2, 1.2)
        s0 = rnd.uniform(0.8, 1.3)
        L.kscale(o, [(f0 - 1, (0.01, 0.01, 0.01)), (f0 + 8, (s0, s0, 0.45 * s0)), (min(f0 + 50, F_END), (2.4 * s0, 2.4 * s0, 1.0 * s0))])
        L.kloc(o, [(f0, tuple(p)), (min(f0 + 50, F_END), tuple(p + out * dist + Vector((0, 0, rise))))])
        vis(o, [(1129, False), (f0, True)])
    cam_rig([(1129, (15, -20, h0 + 11), (0, 0, h0 + 16.5)), (1185, (13, -18, h0 + 7), (0, 0, h0 + 9.0)),
             (F_TD, (11, -15, h0 + 3.6), (0, 0, h0 + 4.6)), (F_END, (13, -17, h0 + 4.0), (-3, 2, h0 + 5.5))],
            lens=28, clip=(0.05, 1e6), shake=(0.0025, 3.0, 1129, F_END))
    LABELS.update({"rover": pr, "descent": dsr})


# ================================================================ S13 · on the surface: unstow, deploy, Ingenuity
def s13():
    L.setup_render(RES, SPP, exposure=-0.1, look="AgX - Base Contrast", mblur=0.5)
    E, sd = mars_low(near=True)
    h0 = E["h"](0, 0)
    pv = NM.build_perseverance(); pr = pv["root"]; pr.location = (0, 0, h0); pr.rotation_euler = (0, 0, math.radians(20))
    a3 = stow_arm(pv)
    # arm unstows f1290-1320
    if a3:
        e0 = a3.rotation_euler.copy(); e1 = e0.copy(); e1.z -= math.radians(-90)
        a3.rotation_euler = e0; a3.keyframe_insert("rotation_euler", frame=1290)
        a3.rotation_euler = e1; a3.keyframe_insert("rotation_euler", frame=1322)
    # Ingenuity: dropped from the belly (f1338), rover backs away (f1342-1362), rotors spin up, lift-off (f1372)
    ig = NM.build_ingenuity(); ir = ig["root"]
    bpy.context.view_layer.update()
    fwd = Vector((math.cos(math.radians(20)), math.sin(math.radians(20)), 0))
    belly = Vector((0.0, 0.0, h0 + 0.55))
    vis(ir, [(1273, False), (1336, True)])
    gz = E["h"](0, 0)
    key_path(ir, 1273, 1392, lambda f: tuple(belly if f < 1338 else (Vector((0, 0, gz)) if f < 1372 else Vector((0, 0, gz + 3.0 * ease((f - 1372) / 20.0))))),
             step=1)
    def back(f):
        u = ease((f - 1342) / 20.0); return tuple(Vector((0, 0, h0)) - fwd * 2.6 * u)
    key_path(pr, 1273, 1392, back, step=1)
    for w in pv["spins"]:
        L.krot(w, [(1342, (0, 0, 0)), (1362, (0, math.degrees(-2.6 / 0.2625), 0))], interp="BEZIER")
    for k, r in enumerate(ig["rotors"]):
        if r is None:
            continue
        r.rotation_mode = "XYZ"
        sgn = 1 if k == 0 else -1
        # spin-up: 0 -> ~2,500 rpm (shown strobed by motion blur); key angle per frame
        ang = 0.0
        for f in range(1350, 1393):
            sp = min(1.0, (f - 1350) / 18.0) * 47.0   # degrees per frame (strobe-safe, not the real 2,537 rpm)
            ang += sp * sgn
            r.rotation_euler = (r.rotation_euler.x, r.rotation_euler.y, math.radians(ang)); r.keyframe_insert("rotation_euler", frame=f)
    cam_rig([(1273, (7.5, -6.5, h0 + 1.5), (0, 0, h0 + 1.2)), (1330, (6.0, -7.5, h0 + 1.3), (0, 0, h0 + 1.0)),
             (1350, (3.6, -4.8, h0 + 0.9), (-0.6, 0, h0 + 0.5)), (1392, (4.4, -5.6, h0 + 1.6), (-0.6, 0, h0 + 2.0))],
            lens=30, clip=(0.05, 1e6), shake=(0.0015, 6.0, 1273, 1392))
    LABELS.update({"rover": pr, "ingenuity": ir})


# ================================================================ S15 · Ingenuity: deployment (Mar-Apr 2021), first flight (19 Apr 2021)
IG_TOP = 0.556          # model: rotor-hub / solar-panel top above the leg feet origin (m)


def ig_rig(ig, fold_deg=-115.0):
    """Leg hinges for the four landing legs (fold up against the body for the stowed, sideways ride under the
    rover) and rotor spin about the true vertical. The glTF parts use quaternions under a body rotated -90 deg
    about Y, so every axis is converted into the parent's frame. Returns the rig for ig_legs_key / ig_rotors_key."""
    bus = bpy.data.objects["ig_bus"]; bpy.context.view_layer.update()
    Rb = bus.matrix_world.to_quaternion(); Rbi = Rb.inverted()
    legs = []
    for k in range(1, 5):
        o = bpy.data.objects[f"ig_leg_0{k}"]
        c, mn, mx = NM._center(o)
        rad = Vector((c.x, c.y, 0)).normalized()
        hinge = Vector((rad.x * 0.075, rad.y * 0.075, mx.z - 0.03))
        p = L.empty(f"ig_leg_piv{k}", tuple(hinge)); p.rotation_mode = "QUATERNION"
        NM._reparent(p, bus); NM._reparent(o, p)
        legs.append((p, (Rbi @ Vector((-rad.y, rad.x, 0))).normalized(), p.rotation_quaternion.copy()))
    zp = (Rbi @ Vector((0, 0, 1))).normalized()
    rot = []
    for r in ig["rotors"]:
        me = r.data; co = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3); mw = np.array(r.matrix_world); w = co @ mw[:3, :3].T
        xy = w[:, :2] - w[:, :2].mean(0); ev, evec = np.linalg.eigh(xy.T @ xy); d = evec[:, -1]
        r.rotation_mode = "QUATERNION"
        rot.append({"o": r, "lock": -math.atan2(d[1], d[0]), "q0": r.rotation_quaternion.copy(), "prev": None})
    return {"legs": legs, "rotors": rot, "fold": math.radians(fold_deg), "zp": zp}


def ig_legs_key(R, f, amounts):
    """amounts: per-leg fold fraction (1 = folded, 0 = deployed)."""
    for (p, ax, q0), a in zip(R["legs"], amounts):
        p.rotation_quaternion = Quaternion(ax, R["fold"] * a) @ q0; p.keyframe_insert("rotation_quaternion", frame=f)


def ig_rotors_key(R, f, ang_deg):
    """Blade angles about the vertical: 0 = locked along the body X; free angles per rotor (counter-rotating)."""
    for d, a in zip(R["rotors"], ang_deg):
        q = Quaternion(R["zp"], d["lock"] + math.radians(a)) @ d["q0"]
        if d["prev"] is not None and d["prev"].dot(q) < 0:
            q = -q                                         # keep the sign continuous for component-wise interpolation
        d["prev"] = q.copy(); d["o"].rotation_quaternion = q; d["o"].keyframe_insert("rotation_quaternion", frame=f)


def snap(u):
    """Spring-loaded leg: fast swing with a small overshoot."""
    u = max(0.0, min(1.0, u)); return 1 - (1 - u) ** 3 + 0.12 * math.sin(math.pi * u) * (1 - u)


def s15a():
    """Real sequence (JPL): stowed sideways under the belly behind a debris shield (dropped 21 Mar); over six sols the
    delivery system rotated the helicopter from horizontal to vertical while its legs snapped out; on 3 Apr a cable
    cutter released it for the last ~10 cm drop; the rover then drove away so the solar panel saw the sun before the
    -90 C night. Compressed here into 6 s."""
    F0, F1 = SHOTS["s15a_deploy"]
    L.setup_render(RES, SPP, exposure=-0.05, look="AgX - Base Contrast", mblur=0.5)
    sd = Vector((0.55, -0.45, 0.55)).normalized()            # afternoon sun from the camera side, under-belly lit
    E, sd = mars_low(near=True, sun_dir=sd)
    h0 = E["h"](0, 0)
    pv = NM.build_perseverance(); pr = pv["root"]; pr.location = (0, 0, h0)
    a3 = stow_arm(pv)
    ig = NM.build_ingenuity(); ir = ig["root"]
    R = ig_rig(ig)
    hz = h0 + 0.674; hy = -0.30                               # hinge on the belly
    def mount(theta):                                         # theta = 90 stowed (sideways), 0 vertical
        return Matrix.Translation((0, hy, hz)) @ Matrix.Rotation(math.radians(theta), 4, "X") @ Matrix.Translation((0, -0.11, -IG_TOP))
    f_rot0, f_rot1, f_drop, f_go = F0 + 18, F0 + 74, F0 + 92, F0 + 104
    gz = 0.092                                                # free fall of the last 9 cm (Mars g = 3.71 m/s^2: 0.22 s)
    for f in range(F0, F1 + 1):
        u = ease((f - f_rot0) / (f_rot1 - f_rot0)); M = mount(90.0 * (1 - u))
        if f >= f_drop:
            t = (f - f_drop) / 24.0; dz = min(gz, 0.5 * 3.71 * t * t); M = Matrix.Translation((0, 0, -dz)) @ mount(0.0)
        ir.matrix_world = M; ir.keyframe_insert("location", frame=f); ir.keyframe_insert("rotation_euler", frame=f)
        # legs: two snap out mid-rotation, the other two when vertical (staggered, spring-loaded)
        ig_legs_key(R, f, [1 - snap((f - fa) / 6.0) for fa in (F0 + 44, F0 + 52, F0 + 76, F0 + 82)])
        ig_rotors_key(R, f, (0.0, 0.0))
    # rover drives away (forward, +X) at ~4 cm/s real -> compressed; wheels turn
    def drive(f):
        u = ease((f - f_go) / (F1 - f_go)); return (2.4 * u, 0.0, h0)
    key_path(pr, F0, F1, drive, step=1)
    for w in pv["spins"]:
        L.krot(w, [(f_go, (0, 0, 0)), (F1, (0, math.degrees(2.4 / 0.2625), 0))], interp="BEZIER")
    # small dust kick at touchdown of the feet
    dm = S.cloud_mat("ig_touch", (0.62, 0.45, 0.32))
    L.kinput(dm.node_tree.nodes["Principled BSDF"].inputs["Alpha"], [(f_drop, 0.0), (f_drop + 2, 0.35), (f_drop + 30, 0.0)])
    rnd = random.Random(5)
    for k in range(4):
        a = TAU * k / 4 + 0.6; c = Vector((0.3 * math.cos(a), hy - 0.11 + 0.3 * math.sin(a), h0 + 0.02))
        o = S.puff(f"igd{k}", None, tuple(c), 0.05, dm, seed=k + 3, detail=2)
        L.kscale(o, [(f_drop, 0.2), (f_drop + 30, 2.2)]); vis(o, [(F0, False), (f_drop, True), (f_drop + 31, False)])
    igc = Vector((0, hy - 0.11, h0 + 0.3))
    # ground bounce under the belly (Jezero soil reflects ~25%): soft warm light from below on the stowed helicopter
    gb = light("belly_bounce", "AREA", (0.0, hy, h0 + 0.03), 3.5, (1.0, 0.84, 0.7), 1.2)
    gb.rotation_euler = (math.pi, 0, 0)
    cam_rig([(F0, (-2.7, -0.25, h0 + 0.27), (0.0, hy - 0.05, h0 + 0.52)), (f_drop, (-2.3, -0.3, h0 + 0.25), igc + Vector((0, 0, 0.08))),
             (F1, (-1.7, -0.7, h0 + 0.55), igc)], lens=30, clip=(0.02, 1e6), shake=(0.001, 6.0, F0, F1))
    LABELS.update({"ingenuity": ir, "rover": pr})


def ig_flight_scene(F0, F1, sun_el=62.0):
    """Wright Brothers Field around local noon (first flight 12:33 LMST): flat ground, high sun."""
    az = math.radians(-35.0)
    sd = Vector((math.cos(math.radians(sun_el)) * math.cos(az), math.cos(math.radians(sun_el)) * math.sin(az), math.sin(math.radians(sun_el))))
    E, sd = mars_low(near=True, sun_dir=sd)
    LX.volume_settings(step_rate=2.0, max_steps=48, bounces=1)
    h0 = E["h"](0, 0)
    ig = NM.build_ingenuity(); ir = ig["root"]; R = ig_rig(ig)
    ig_legs_key(R, F0, [0, 0, 0, 0])
    return E, sd, h0, ig, ir, R


def ig_spin(R, F0, F1, f_unlock, f_spin, f_full, top=44.0):
    """Unlock (blades swing apart), then counter-rotating spin-up. Real: 2,537 rpm; shown at a strobe-safe rate with
    motion blur plus a translucent rotor disc that fades in with speed."""
    a = [0.0, 0.0]
    for f in range(F0, F1 + 1):
        if f < f_unlock:
            ang = (0.0, 0.0)
        elif f < f_spin:
            u = ease((f - f_unlock) / max(1, f_spin - f_unlock)); ang = (45.0 * u, -45.0 * u)
        else:
            sp = top * min(1.0, ((f - f_spin) / max(1, f_full - f_spin)) ** 1.5)
            a[0] += sp; a[1] -= sp * 1.03; ang = (45.0 + a[0], -45.0 + a[1])
        ig_rotors_key(R, f, ang)
    discs = []
    for k, rd in enumerate(R["rotors"]):
        c, mn, mx = NM._center(rd["o"])
        d = L.cyl(f"rotor_blur{k}", 0.60, 0.004, tuple(c), None, 64)
        NM._reparent(d, bpy.data.objects["ig_bus"])
        m = bpy.data.materials.new(f"rblur{k}"); nt = L._p(m); b = nt.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (0.14, 0.13, 0.13, 1); b.inputs["Roughness"].default_value = 0.6
        L.kinput(b.inputs["Alpha"], [(f_spin, 0.0), (f_full, 0.14), (F1, 0.14)])
        L.set_mat(d, m); d.visible_shadow = True; discs.append(d)
    return discs


def s15b():
    """First powered, controlled flight on another planet: spin-up to 2,537 rpm, climb to 3 m, hover, yaw, (land).
    Perseverance watched from 64.3 m; here the rover sits in the background for scale."""
    F0, F1 = SHOTS["s15b_flight"]
    L.setup_render(RES, SPP, exposure=-0.15, look="AgX - Base Contrast", mblur=0.5)
    E, sd, h0, ig, ir, R = ig_flight_scene(F0, F1)
    pv = NM.build_perseverance(); pr = pv["root"]
    pr.location = (-12.5, 5.5, E["h"](-12.5, 5.5)); pr.rotation_euler = (0, 0, math.radians(-25))
    f_unlock, f_spin, f_full, f_lift = F0 + 6, F0 + 20, F0 + 58, F0 + 64
    ig_spin(R, F0, F1, f_unlock, f_spin, f_full)
    def pos(f):
        t = (f - f_lift) / 24.0
        z = 0.0 if t <= 0 else min(3.0, 3.0 * ease(t / 2.6))
        return (0.0, 0.0, h0 + z)
    def rot(f):
        u = ease((f - (f_lift + 70)) / 40.0); return (0, 0, math.radians(96.0) * u)   # the real 96 deg yaw in the hover
    key_path(ir, F0, F1, pos, step=1, rot_fn=rot)
    # rotor wash: thin dust volumes pushed out radially along the ground at lift-off
    dv = LX.smoke_vol("ig_wash", (0.66, 0.48, 0.34), density=0.95, core=(0.1, 0.5))
    rnd = random.Random(19)
    for i in range(18):
        a = TAU * i / 18 + rnd.uniform(-0.15, 0.15); r0 = rnd.uniform(0.25, 0.45)
        c0 = Vector((r0 * math.cos(a), r0 * math.sin(a), h0 + 0.06)); out = Vector((math.cos(a), math.sin(a), 0.0))
        fb = f_full - 10 + rnd.randint(0, 8)
        o = LX.vpuff(f"wash{i}", tuple(c0), rnd.uniform(0.16, 0.28), dv, seed=i + 70)
        L.kloc(o, [(fb, tuple(c0)), (fb + 30, tuple(c0 + out * rnd.uniform(1.0, 1.8) + Vector((0, 0, 0.12)))),
                   (F1, tuple(c0 + out * rnd.uniform(2.0, 2.8) + Vector((0, 0, 0.35))))])
        L.kscale(o, [(fb - 1, 0.01), (fb + 6, 0.8), (fb + 30, 1.6), (F1, 2.4)])
        vis(o, [(F0, False), (fb - 1, True)])
    cam_rig([(F0, (2.6, -3.0, h0 + 0.45), (0, 0, h0 + 0.32)), (f_lift, (2.9, -3.4, h0 + 0.55), (0, 0, h0 + 0.5)),
             (F1, (3.6, -4.6, h0 + 1.2), (0, 0, h0 + 2.7))], lens=30, clip=(0.02, 1e6), shake=(0.0012, 6.0, F0, F1))
    LABELS.update({"ingenuity": ir})


def s15c():
    """The helicopter's own down-looking navigation camera in the hover: its shadow on Jezero's floor (the first
    image NASA released from the flight was exactly this, in black and white; desaturated in assembly)."""
    F0, F1 = SHOTS["s15c_shadow"]
    L.setup_render(RES, SPP, exposure=0.1, look="AgX - Base Contrast", mblur=0.0)    # navcam: short exposure, crisp shadow
    E, sd, h0, ig, ir, R = ig_flight_scene(F0, F1, sun_el=64.0)
    ig_spin(R, F0 - 60, F1, F0 - 60, F0 - 59, F0 - 58)
    key_path(ir, F0, F1, lambda f: (0.0, 0.0, h0 + 3.0 + 0.04 * math.sin((f - F0) / 7.0)), step=1,
             rot_fn=lambda f: (0, 0, math.radians(20.0 + 0.3 * (f - F0))))
    for o in ig["objs"]:
        o.visible_camera = False                               # the camera sits on the body: only its shadow shows
    for d in bpy.data.objects:
        if d.name.startswith("rotor_blur"):
            d.hide_render = True
    cam_rig([(F0, (0, 0, h0 + 2.98), (0.02, 0.0, h0)), (F1, (0, 0, h0 + 3.02), (0.02, 0.01, h0))], lens=14,
            clip=(0.02, 1e5), shake=(0.002, 3.0, F0, F1))
    LABELS.update({"ingenuity": ir})


# ================================================================ S14 · end card: Mars with Jezero
def s14():
    L.setup_render(RES, SPP, exposure=-0.3, look="AgX - Medium High Contrast", mblur=0.0)
    L.world_space(0.4, rot_z=0.5)
    sd = Vector((0.6, -0.5, 0.45)).normalized()
    Mr = L.mars(R_M, (0, 0, 0), sun_dir=sd)
    L.sun_from(sd, strength=3.0)
    orient_planet(Mr["root"], 18.4, 77.5, heading=0)
    root = Mr["root"]; e0 = root.rotation_euler.copy()
    # Jezero marker: small emissive ring on the surface at the top (+Z) point
    mk = L.lathe("jezero_ring", [(22e3, 0), (26e3, 0)], 64, None, cap_bottom=False, cap_top=False)
    mk.location = (0, 0, R_M * 1.0015); L.set_mat(mk, L.emission_mat("jz", (1.0, 0.85, 0.3), 25.0))
    cam_rig([(1393, (R_M * 0.25, -R_M * 3.2, R_M * 1.9), (R_M * 0.45, 0, R_M * 0.35)),
             (1440, (R_M * 0.15, -R_M * 2.8, R_M * 1.75), (R_M * 0.42, 0, R_M * 0.4))], lens=35, clip=(1e3, 1e10))
    LABELS.update({"jezero": mk})


BUILD = {"s15a_deploy": s15a, "s15b_flight": s15b, "s15c_shadow": s15c, "s01b_slc41": s01b, "s05x_layers": s05x, "s01_earth": s01, "s02_pad": s02, "s03_srb": s03, "s04_fairing": s04, "s05_centaur": s05, "s06_sep": s06,
         "s07_cruise": s07, "s08_approach": s08, "s09_entry": s09, "s10_chute": s10, "s11_powered": s11,
         "s12_skycrane": s12, "s13_surface": s13, "s14_end": s14}


def export_labels(path, f0, f1):
    s = bpy.context.scene; cam = s.camera; out = {}
    for f in range(f0, f1 + 1):
        s.frame_set(f); d = {}
        for k, o in LABELS.items():
            p = world_to_camera_view(s, cam, o.matrix_world.translation)
            d[k] = [round(p.x, 4), round(1 - p.y, 4), round(p.z, 2)]
        out[f] = d
    json.dump(out, open(path, "w"))


def main():
    global RES, SPP
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    shot, out = a[0], a[1]
    RES = tuple(int(x) for x in (a[a.index("--res") + 1] if "--res" in a else "1280x720").split("x"))
    SPP = int(a[a.index("--spp") + 1]) if "--spp" in a else 12
    step = int(a[a.index("--step") + 1]) if "--step" in a else 1
    L.reset(); L._M.clear()
    t = time.time(); BUILD[shot](); print(f"BUILD {shot} {time.time() - t:.1f}s", flush=True)
    f0, f1 = SHOTS[shot]
    s = bpy.context.scene; s.frame_start, s.frame_end = f0, f1
    os.makedirs(out, exist_ok=True)
    export_labels(os.path.join(out, f"labels_{shot}.json"), f0, f1)
    if "--labels-only" in a:
        return
    frames = list(range(f0, f1 + 1, step))
    if f1 not in frames:
        frames.append(f1)
    if "--frames" in a:
        frames = [int(x) for x in a[a.index("--frames") + 1].split(",")]
    if "--reverse" in a:
        frames.reverse()
    for f in frames:
        p = os.path.join(out, f"f{f:04d}.png")
        if os.path.exists(p):
            continue
        open(p, "wb").close()
        t = time.time(); s.frame_set(f); s.render.filepath = p
        bpy.ops.render.render(write_still=True)
        print(f"FRAME {shot} {f} {time.time() - t:.1f}s", flush=True)


if __name__ == "__main__":
    main()
