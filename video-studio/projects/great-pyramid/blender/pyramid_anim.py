"""«الهرم الأكبر» — animation: 14 shots, 1320 frames @ 24 fps (55 s).
Camera language (directing R2): every shot is an operated rig  cam_root (path) -> cam_head (Damped Track -> aim)
-> camera (rotation noise only). Aim keys lag the subject by 5 f. Per-shot light cheat (CG-07): sun + sky keyed CONSTANT
at cut - 0.5 f so motion blur never smears a state change across a cut.
Motion feel (motion R1): cubic-bezier segments set as explicit F-curve handles.
Big moves:  S3 tiers slam down course-block by course-block; S6 east half lifts into the sky while the east bedrock sinks
(cutaway along the meridian); S12 west tiers explode outward leaving the passage network floating; S13 reassemble."""
import bpy, math
from mathutils import Vector
import studio_bpy as sb
import pyramid_set as ps

FPS = 24
CURVES = {                       # cubic-bezier (x1, y1, x2, y2)
    "monumental": (0.37, 0.0, 0.63, 1.0),
    "heavy_push": (0.6, 0.0, 0.25, 1.0),
    "reveal": (0.5, 0.0, 0.1, 1.0),
    "dive": (0.55, 0.0, 0.2, 1.0),
    "fall": (0.45, 0.0, 0.95, 0.55),          # gravity-like ease-in, arrives at speed
    "lift": (0.65, 0.0, 0.9, 0.6),            # slow break-away, accelerating out
    "settle": (0.2, 0.0, 0.1, 1.0),
    "smooth": (0.4, 0.0, 0.2, 1.0),
    "linear": (0.0, 0.0, 1.0, 1.0),
    "drift": (0.33, 0.0, 0.67, 1.0),
}
SEG = {}                         # (id_name, data_path, frame*2) -> curve name for the segment starting at that key
SHOTS = []
scn = None


# ------------------------------------------------------------------ keyframe utilities
def _fcurves(idb, path=None):
    ad = idb.animation_data
    if not ad or not ad.action:
        return []
    out = []
    for layer in ad.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                out += [f for f in bag.fcurves if path is None or f.data_path == path]
    return out


def key(idb, path, frame, value, curve="monumental", owner=None):
    """Set idb.<path> = value and key it at frame. curve names the segment that STARTS here ('const' = hold)."""
    if path.startswith('["'):
        idb[path[2:-2]] = value
    else:
        setattr(idb, path, value)
    idb.keyframe_insert(path, frame=frame)
    SEG[((owner or idb).name, path, round(frame * 2))] = curve


def shape_all():
    """Apply CURVES to every keyed segment (explicit free handles)."""
    ids = list(bpy.data.objects) + [bpy.context.scene.world.node_tree] + list(bpy.data.lights) + list(bpy.data.cameras)
    for idb in ids:
        for fc in _fcurves(idb):
            kps = sorted(fc.keyframe_points, key=lambda k: k.co.x)
            name = idb.name
            for a, b in zip(kps, kps[1:]):
                cname = SEG.get((name, fc.data_path, round(a.co.x * 2)), "monumental")
                if cname == "const" or fc.data_path.startswith("hide"):
                    a.interpolation = "CONSTANT"; continue
                x1, y1, x2, y2 = CURVES[cname]
                a.interpolation = "BEZIER"
                dt, dv = b.co.x - a.co.x, b.co.y - a.co.y
                a.handle_right_type = "FREE"; b.handle_left_type = "FREE"
                a.handle_right = (a.co.x + x1 * dt, a.co.y + y1 * dv)
                b.handle_left = (a.co.x + x2 * dt, a.co.y + y2 * dv)
            if kps:
                kps[-1].interpolation = "CONSTANT" if fc.data_path.startswith("hide") else kps[-1].interpolation
            fc.update()


def keyvec(obj, path, frame, vec, curve="monumental"):
    key(obj, path, frame, Vector(vec), curve)


# ------------------------------------------------------------------ camera rig (R2)
def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); scn.collection.objects.link(o); o.location = loc
    if parent:
        o.parent = parent
    return o


def noise(fc, strength, scale, phase, depth=0, rng=None, blend=(0, 0)):
    m = fc.modifiers.new("NOISE"); m.strength = strength; m.scale = scale; m.phase = phase; m.depth = depth
    if rng:
        m.use_restricted_range = True; m.frame_start, m.frame_end = rng; m.blend_in, m.blend_out = blend
    return m


def shot(name, f0, f1, path, aim, lens=35, operator="drone", fstop=None, focus=None, shakes=(), aim_lag=5):
    """path/aim: [(frame, (x,y,z), curve)], frames absolute. operator: tripod | drone | handheld | crane.
    Track To (up = Y) keeps the horizon level; the noise lives on the child camera only."""
    root = empty(f"{name}_root", path[0][1])
    head = empty(f"{name}_head", parent=root)
    tgt = empty(f"{name}_aim", aim[0][1])
    c = head.constraints.new("TRACK_TO"); c.target = tgt; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.sensor_width = 36.0
    cd.clip_start = 0.05; cd.clip_end = 20000.0
    cam = bpy.data.objects.new(name, cd); scn.collection.objects.link(cam); cam.parent = head
    for f, loc, cv in path:
        keyvec(root, "location", f, loc, cv)
    for f, loc, cv in aim:
        keyvec(tgt, "location", f + aim_lag, loc, cv)
    if fstop:
        cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop; cd.dof.aperture_blades = 7
        if isinstance(focus, list):
            for f, d in focus:
                cd.dof.focus_distance = d; cd.dof.keyframe_insert("focus_distance", frame=f)
        elif focus:
            cd.dof.focus_distance = focus
    # operator wander on the camera only (never on the constrained head)
    cam.keyframe_insert("rotation_euler", frame=f0)
    prof = {"tripod": (0.010, 10, 0.0, 6), "drone": (0.016, 30, 0.004, 7), "handheld": (0.03, 28, 0.005, 6),
            "crane": (0.012, 24, 0.003, 7)}[operator]
    for i, fc in enumerate(sorted(_fcurves(cam, "rotation_euler"), key=lambda f: f.array_index)):
        k = (1.0, 0.6, 1.0)[i]
        noise(fc, prof[0] * k, prof[1], 11 + 7 * i + f0 * 0.01)
        if prof[2]:
            noise(fc, prof[2] * k, prof[3], 31 + 5 * i + f0 * 0.01, depth=1)
        for (fs, dur, amp) in shakes:            # impact shakes: 2-3 Hz energy, fast decay
            noise(fc, amp * k, 3.5, 3 + 13 * i + fs * 0.1, rng=(fs, fs + dur), blend=(0, dur * 0.8))
    m = scn.timeline_markers.new(name, frame=f0); m.camera = cam
    SHOTS.append({"name": name, "f0": f0, "f1": f1, "cam": cam})
    return cam


def light_state(G, f, elev, compass, sun_e=4.8, sky_s=0.14):
    """Per-shot light cheat, keyed CONSTANT at cut - 0.5. compass = bearing the sun stands at (0 N, 90 E, 180 S).
    studio_bpy's azimuth is a math angle from +X (east), counter-clockwise: az = 90 - compass."""
    az = 90.0 - compass
    t = f - 0.5 if f > 1 else 1
    sun, sky = G["sun"], G["sky"]
    sb.aim_sun(sun, elev, az)
    key(sun, "rotation_euler", t, sun.rotation_euler.copy(), "const")
    key(sun.data, "energy", t, sun_e, "const", owner=sun.data)
    wn = bpy.context.scene.world.node_tree
    sky.sun_elevation = math.radians(elev); sky.sun_rotation = math.radians(az)
    sky.keyframe_insert("sun_elevation", frame=t); sky.keyframe_insert("sun_rotation", frame=t)
    SEG[(wn.name, sky.path_from_id("sun_elevation"), round(t * 2))] = "const"
    SEG[(wn.name, sky.path_from_id("sun_rotation"), round(t * 2))] = "const"
    bg = next(n for n in wn.nodes if n.type == "BACKGROUND")
    bg.inputs["Strength"].default_value = sky_s; bg.inputs["Strength"].keyframe_insert("default_value", frame=t)
    SEG[(wn.name, bg.inputs["Strength"].path_from_id("default_value"), round(t * 2))] = "const"


def glow(o, f, v, dur=8, curve="smooth"):
    """Ramp o['glow'] to v over dur frames starting at f (keeps the previous value until f)."""
    prev = float(o.get("glow", 0.0))
    key(o, '["glow"]', f, prev, curve)
    key(o, '["glow"]', f + dur, v, "const")


def torch(lt, f, e, dur=6):
    prev = lt.data.energy
    key(lt.data, "energy", f, prev, "smooth", owner=lt.data)
    key(lt.data, "energy", f + dur, e, "const", owner=lt.data)


# ------------------------------------------------------------------ the film
def build(G):
    global scn
    scn = bpy.context.scene
    scn.frame_start, scn.frame_end = 1, 1320
    scn.render.fps = FPS
    scn.render.use_motion_blur = True; scn.render.motion_blur_shutter = 0.5
    GL, GH, T = G["glows"], G["ghosts"], G["torches"]
    tw, te, bed_e = G["tiers_w"], G["tiers_e"], G["bed_e"]
    hb = G["hero_block"]
    # KingGranite falls with the tier it sits in
    gr = G["granite"]; gr.parent = tw[4]
    B = Vector(hb.location); BC = B + Vector((0, 0, 0.1))

    # initial state (frame 1): whole pyramid, everything dark
    for o in list(GL.values()) + list(GH.values()) + [G["cap"]]:
        key(o, '["glow"]', 1, 0.0, "const")
    for lt in T.values():
        key(lt.data, "energy", 1, 0.0, "const", owner=lt.data)
    for o in tw + te:
        keyvec(o, "location", 1, (0, 0, 0), "const")
    keyvec(bed_e, "location", 1, (0, 0, 0), "const")
    keyvec(hb, "location", 1, B, "const")

    # ---------------- S1 HOOK 1-72: one stone, crash pull-out to the monument
    light_state(G, 1, 14, 118)
    shot("S01_hook", 1, 72,
         path=[(1, B + Vector((1.05, 1.15, 0.18)), "drift"), (22, B + Vector((0.95, 1.02, 0.16)), "reveal"),
               (72, (255, 250, 58), "const")],
         aim=[(1, BC, "drift"), (22, BC, "reveal"), (64, (0, 0, 62), "const")],
         lens=50, operator="handheld", fstop=2.8, focus=[(1, 1.5), (22, 1.4), (40, 30.0), (60, 340.0)])

    # ---------------- S2 WEIGHT 73-180: the block slams onto its sledge, low orbit
    light_state(G, 73, 14, 118)
    drop_top = B + Vector((0, 0, 3.6)); land = 96
    keyvec(hb, "location", 72.5, drop_top, "const")
    keyvec(hb, "location", land - 19, drop_top, "fall")
    keyvec(hb, "location", land, B, "const")
    orb = lambda th, z, r=4.7: B + Vector((r * math.cos(math.radians(th)), r * math.sin(math.radians(th)), z))
    shot("S02_weight", 73, 180,
         path=[(73, orb(128, 0.45), "linear"), (110, orb(105, 0.55), "linear"), (145, orb(80, 0.75), "linear"),
               (180, orb(58, 0.95), "const")],
         aim=[(73, B + Vector((0, 0, 1.6)), "fall"), (land - 2, BC, "settle"), (180, BC, "const")],
         lens=28, operator="handheld", fstop=4.0, focus=4.7, shakes=((land, 14, 0.09),), aim_lag=4)

    # ---------------- S3 BUILD 181-336: course-tiers slam down, aerial rising orbit
    light_state(G, 181, 14, 100)
    for t, (a, b) in enumerate(zip(tw, te)):
        start = 192 + t * 16; land_t = start + 14
        for o in (a, b):
            keyvec(o, "location", 180.5, (0, 0, 300), "const")
            keyvec(o, "location", start, (0, 0, 300), "fall")
            keyvec(o, "location", land_t, (0, 0, 0), "const")
    glow(G["cap"], 312, 1.0, dur=12)
    shot("S03_build", 181, 336,
         path=[(181, (330, 300, 26), "monumental"), (336, (420, -60, 175), "const")],
         aim=[(181, (0, 0, 20), "monumental"), (336, (0, 0, 70), "const")],
         lens=32, operator="drone",
         shakes=tuple((192 + t * 16 + 14, 8, 0.02 + 0.006 * (6 - t)) for t in range(7)))

    # ---------------- S4 HEIGHT / BASE 337-432: crane up the east face to a level profile
    light_state(G, 337, 13, 138)
    shot("S04_scale", 337, 432,
         path=[(337, (290, 30, 2.0), "reveal"), (400, (430, 18, 72), "drift"), (432, (452, 14, 76), "const")],
         aim=[(337, (60, 0, 18), "reveal"), (400, (0, 0, 72), "drift"), (432, (0, 0, 72), "const")],
         lens=28, operator="crane")

    # ---------------- S5 PUSH-IN 433-528: from the north, rush the entrance
    light_state(G, 433, 14, 70)
    ent = Vector((0, ps.face_y(16.9), 17.6))
    shot("S05_push", 433, 528,
         path=[(433, (60, 560, 70), "heavy_push"), (520, ent + Vector((7, 14, 3.5)), "drift"), (528, ent + Vector((6.4, 12.8, 3.3)), "const")],
         aim=[(433, (0, 60, 40), "heavy_push"), (515, ent, "const")],
         lens=35, operator="drone", shakes=((498, 16, 0.012),))

    # ---------------- S6 CUTAWAY 529-600: east half lifts away, east bedrock sinks, the network lights up
    light_state(G, 529, 14, 110)
    for o in te:
        keyvec(o, "location", 534, (0, 0, 0), "lift")
        keyvec(o, "location", 566, (160, 0, 330), "const")
    keyvec(bed_e, "location", 540, (0, 0, 0), "lift")
    keyvec(bed_e, "location", 568, (0, 0, -125), "const")
    order = ["descending", "lower_horizontal", "subterranean", "subterranean_pit", "ascending", "queen_passage", "queen"] + \
            [f"gallery_{i}" for i in range(7)] + ["king_passage", "antechamber", "king"] + [f"relieving_{i}" for i in range(5)] + \
            ["shaft_kn", "shaft_ks"]
    for i, nm in enumerate(order):
        glow(GL[nm], 568 + int(i * 1.3), 1.0, dur=6)
    shot("S06_cutaway", 529, 600,
         path=[(529, (290, 250, 95), "drift"), (600, (340, 70, 62), "const")],
         aim=[(529, (0, 0, 45), "drift"), (600, (0, 0, 32), "const")],
         lens=30, operator="drone", shakes=((540, 26, 0.012),))

    # ---------------- S7 LOWER CHAMBER 601-696: dive down the descending passage into the torch-lit chamber
    light_state(G, 601, 14, 250, sun_e=3.0, sky_s=0.09)
    torch(T["subterranean"], 610, 420.0, dur=14)
    glow(GL["subterranean"], 612, 0.16, dur=16); glow(GL["subterranean_pit"], 612, 0.16, dur=16)
    shot("S07_lower", 601, 696,
         path=[(601, (18, 74, 10), "dive"), (680, (12.5, 0.5, -27.2), "drift"), (696, (12.0, 0.0, -27.3), "const")],
         aim=[(601, (0, 44, -6), "dive"), (676, (-3, -5, -28.6), "const")],
         lens=24, operator="handheld", fstop=5.6, focus=[(601, 30.0), (670, 15.0), (690, 15.0)])
    glow(GL["subterranean"], 697, 1.0, dur=4); glow(GL["subterranean_pit"], 697, 1.0, dur=4)
    torch(T["subterranean"], 697, 0.0, dur=3)

    # ---------------- S8 QUEEN'S 697-744
    torch(T["queen"], 700, 260.0, dur=8); glow(GL["queen"], 700, 0.16, dur=10)
    shot("S08_queen", 697, 744,
         path=[(697, (16, 22, 27.5), "reveal"), (744, (9.0, 3.5, 24.6), "const")],
         aim=[(697, (0, 8, 24), "reveal"), (740, (-1.6, 0, 23.9), "const")],
         lens=24, operator="handheld", fstop=5.6, focus=10.0, aim_lag=3)
    glow(GL["queen"], 745, 1.0, dur=4); torch(T["queen"], 745, 0.0, dur=3)

    # ---------------- S9 GRAND GALLERY 745-840: race up alongside the gallery
    torch(T["gallery"], 748, 1400.0, dur=8)
    for i in range(7):
        glow(GL[f"gallery_{i}"], 750, 0.35, dur=10)
    shot("S09_gallery", 745, 840,
         path=[(745, (44, 50, 22.0), "heavy_push"), (840, (38, -6, 47.0), "const")],
         aim=[(745, (0, 32, 29), "heavy_push"), (836, (0, 2, 40), "const")],
         lens=32, operator="drone", aim_lag=4)
    for i in range(7):
        glow(GL[f"gallery_{i}"], 841, 1.0, dur=4)
    torch(T["gallery"], 841, 0.0, dur=3)

    # ---------------- S10 KING'S 841-936: granite chamber, tilt up the relieving stack
    torch(T["king"], 844, 520.0, dur=8); glow(GL["king"], 844, 0.14, dur=10)
    for i in range(5):
        glow(GL[f"relieving_{i}"], 842, 0.0, dur=4)
        glow(GL[f"relieving_{i}"], 880 + i * 6, 1.0, dur=6)
    shot("S10_king", 841, 936,
         path=[(841, (15, -2, 45.5), "smooth"), (880, (12.5, -10, 47.0), "reveal"), (936, (24, -12.5, 57.5), "const")],
         aim=[(841, (-2, -9, 46.5), "smooth"), (880, (-2, -11, 47.0), "reveal"), (930, (-2, -11, 58.5), "const")],
         lens=24, operator="handheld", fstop=5.6, focus=[(841, 16.0), (880, 14.0), (930, 27.0)])
    glow(GL["king"], 937, 1.0, dur=4); torch(T["king"], 937, 0.0, dur=3)

    # ---------------- S11 UNKNOWN 937-1008: pull back; the void appears (hypothesis: amber, dashed)
    light_state(G, 937, 14, 250, sun_e=3.0, sky_s=0.09)
    glow(GH["big_void"], 950, 1.0, dur=14); glow(GH["nfc"], 962, 1.0, dur=12)
    shot("S11_void", 937, 1008,
         path=[(937, (20, -6, 52), "reveal"), (1008, (118, 74, 62), "const")],
         aim=[(937, (0, 6, 48), "reveal"), (1000, (0, 26, 44), "const")],
         lens=30, operator="drone")

    # ---------------- S12 EXPLODED 1009-1104: the west half flies apart, the network floats
    light_state(G, 1009, 16, 112)
    for t, o in enumerate(tw):
        s0 = 1016 + (6 - t) * 3                       # outer (top) tiers first
        keyvec(o, "location", s0, (0, 0, 0), "heavy_push")
        keyvec(o, "location", s0 + 26, (-(26 + 9 * t), 0, 7.0 * t), "const")
        c0 = 1072 + t * 2                             # collapse in reverse order, ~65 % of the explode time
        keyvec(o, "location", c0, (-(26 + 9 * t), 0, 7.0 * t), "settle")
        keyvec(o, "location", c0 + 17, (0, 0, 0), "const")
    shot("S12_exploded", 1009, 1104,
         path=[(1009, (250, 190, 115), "drift"), (1104, (236, -150, 92), "const")],
         aim=[(1009, (-40, 0, 52), "drift"), (1104, (-30, 0, 48), "const")],
         lens=32, operator="drone", shakes=((1090, 10, 0.012),))

    # ---------------- S13 REASSEMBLE 1105-1200: bedrock rises, east half drops home, pull back
    light_state(G, 1105, 14, 112)
    keyvec(bed_e, "location", 1106, (0, 0, -125), "settle")
    keyvec(bed_e, "location", 1124, (0, 0, 0), "const")
    for o in te:
        keyvec(o, "location", 1114, (160, 0, 330), "fall")
        keyvec(o, "location", 1134, (0, 0, 0), "const")
    for o in list(GL.values()) + list(GH.values()):
        glow(o, 1140, 0.0, dur=12)
    glow(G["cap"], 1150, 0.0, dur=14)
    shot("S13_reassemble", 1105, 1200,
         path=[(1105, (300, 150, 80), "drift"), (1130, (330, 120, 86), "reveal"), (1200, (700, -380, 150), "const")],
         aim=[(1105, (0, 0, 40), "drift"), (1130, (0, 0, 50), "reveal"), (1195, (-160, -260, 60), "const")],
         lens=32, operator="drone", shakes=((1134, 14, 0.035),))

    # ---------------- S14 RELEASE 1201-1320: the three, backlit at sunset
    light_state(G, 1201, 3.5, 268, sun_e=5.5, sky_s=0.16)
    shot("S14_release", 1201, 1320,
         path=[(1201, (905, -455, 9), "drift"), (1320, (865, -405, 13), "const")],
         aim=[(1201, (-592, -293, 150), "drift"), (1320, (-600, -285, 150), "const")],
         lens=35, operator="tripod")

    shape_all()
    return SHOTS


# ------------------------------------------------------------------ 2D anchors for the overlay layer
def anchor_points(G):
    GL, GH = G["glows"], G["ghosts"]
    P = {"block_top": Vector(G["hero_block"].location) + Vector((0, 0, 0.6)),
         "apex": Vector((0, 0, ps.H_ORIG)), "top": Vector((0, 0, 138.5)), "base_c": Vector((0, 0, 0)),
         "base_ne": Vector((ps.BASE_HALF, ps.BASE_HALF, 0)), "base_se": Vector((ps.BASE_HALF, -ps.BASE_HALF, 0)),
         "base_nw": Vector((-ps.BASE_HALF, ps.BASE_HALF, 0)), "base_sw": Vector((-ps.BASE_HALF, -ps.BASE_HALF, 0)),
         "entrance": Vector((0, ps.face_y(16.9), 17.6))}
    for nm in ("subterranean", "queen", "king", "gallery_3", "relieving_4", "descending", "antechamber"):
        P[nm] = Vector(GL[nm].location)
    P["big_void"] = Vector(GH["big_void"].location); P["nfc"] = Vector(GH["nfc"].location)
    for t, z in enumerate(ps.TIER_Z[:-1]):
        a = ps.half(z) - 0.6
        P[f"tier{t}_l"] = Vector((a, a, z)); P[f"tier{t}_r"] = Vector((a, -a, z)); P[f"tier{t}_b"] = Vector((-a, a, z))
    return P


def export_anchors(G, path):
    import json
    from bpy_extras.object_utils import world_to_camera_view
    P = anchor_points(G)
    r = scn.render; W, H = r.resolution_x, r.resolution_y
    shots = sorted(SHOTS, key=lambda s: s["f0"])
    out = {"fps": FPS, "width": W, "height": H, "shots": [{k: s[k] for k in ("name", "f0", "f1")} for s in shots], "frames": []}
    for f in range(scn.frame_start, scn.frame_end + 1):
        scn.frame_set(f)
        sh = [s for s in shots if s["f0"] <= f][-1]
        cam = sh["cam"]
        fr = {"f": f, "shot": sh["name"], "pts": {}}
        for nm, p in P.items():
            v = world_to_camera_view(scn, cam, p)
            fr["pts"][nm] = [round(v.x, 4), round(1 - v.y, 4), round(v.z, 2)]
        sun = G["sun"]; d = sun.matrix_world.to_quaternion() @ Vector((0, 0, 1))
        v = world_to_camera_view(scn, cam, cam.matrix_world.translation + d * 5000)
        fr["pts"]["sun"] = [round(v.x, 4), round(1 - v.y, 4), round(v.z, 2)]
        out["frames"].append(fr)
    with open(path, "w") as fh:
        json.dump(out, fh)
    return path
