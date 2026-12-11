"""8 s motion test (192 f @ 24 fps, 144 BPM = 10 frames per beat).
  f1-84    one take: asleep -> boot -> wake (anticipation, overshoot) -> whip 1 (f30-35) -> whip 2 (f50-55)
  beat grid: downbeats at f35 + 10k (the drop lands with whip 1)
  f85-144  beat montage: 6 cuts, one per beat, a pose hit on every downbeat
  f145-192 hero wide: dance on the beat, head counter-swings (secondary motion lags 2 f)"""
import bpy, math
from mathutils import Vector
import studio_bpy as sb

FPS, END = 24, 192
JOINT_AXIS = {"yaw": 2, "p1": 0, "p2": 0, "p3": 0, "roll": 1, "hyaw": 2}
REST = dict(yaw=55.0, p1=-30.0, p2=76.0, p3=-50.0, roll=0.0, hyaw=-48.0)
SLEEP = dict(yaw=55.0, p1=-8.0, p2=112.0, p3=-8.0, roll=6.0, hyaw=-48.0)


def fcurves(obj):
    ad = obj.animation_data
    out = []
    if not ad or not ad.action:
        return out
    for layer in ad.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                out += list(bag.fcurves)
    return out


class Performer:
    """Sticky pose keys: each key() merges into the last pose, so a beat only names what moves."""
    def __init__(self, R):
        self.R = R; self.cur = dict(SLEEP)

    def key(self, f, lag=None, **angles):
        self.cur.update(angles)
        for j, v in self.cur.items():
            o = self.R[j]; ax = JOINT_AXIS[j]
            e = list(o.rotation_euler); e[ax] = math.radians(v); o.rotation_euler = e
            ff = f + (2 if (lag is None and j in ("roll", "hyaw", "p3")) else 0)   # head follows through late
            o.keyframe_insert("rotation_euler", index=ax, frame=ff)

    def finish(self):
        for j in JOINT_AXIS:
            for fc in fcurves(self.R[j]):
                for kp in fc.keyframe_points:
                    kp.interpolation = "BEZIER"; kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"


def perform(R):
    P = Performer(R)
    P.key(1, **SLEEP)
    P.key(12, **SLEEP)
    # wake: anticipation dip, rise with overshoot, settle
    P.key(16, p2=118.0, p3=-2.0, roll=8.0)
    P.key(24, p1=-34.0, p2=70.0, p3=-58.0, roll=-4.0)
    P.key(28, p1=-29.0, p2=78.0, p3=-48.0, roll=1.0)
    P.key(31, **REST)
    # whip 1 lands f35: a surprised pop toward camera
    P.key(35, p1=-36.0, p2=70.0, p3=-62.0, hyaw=-44.0)
    P.key(39, p1=-31.0, p2=77.0, p3=-49.0)
    P.key(46, p3=-46.0, roll=-6.0)                         # curious tilt
    P.key(48, roll=5.0, hyaw=-52.0)
    # whip 2 lands f55 (beat 2): lean in to the lens
    P.key(55, p1=-38.0, p2=66.0, p3=-58.0, roll=0.0, hyaw=-48.0)
    P.key(64, hyaw=-40.0, roll=-5.0)                       # glance left with the eyes
    P.key(70, hyaw=-56.0, roll=6.0)                        # glance right
    P.key(76, hyaw=-48.0, roll=0.0, p3=-44.0)
    P.key(84, p1=-32.0, p2=74.0, p3=-50.0)
    # montage: hit on every downbeat (down on the beat, recover by +5)
    hits = [dict(yaw=40.0, roll=-10.0), dict(yaw=70.0, roll=10.0), dict(yaw=55.0, p3=-70.0),
            dict(yaw=45.0, roll=-8.0, hyaw=-40.0), dict(yaw=65.0, roll=8.0, hyaw=-56.0), dict(yaw=55.0, roll=0.0, hyaw=-48.0)]
    for i, h in enumerate(hits):
        f = 85 + 10 * i
        P.key(f, p2=86.0, p3=h.get("p3", -60.0), **{k: v for k, v in h.items() if k != "p3"})
        P.key(f + 5, p2=72.0, p3=-46.0)
    # dance: sway the base on the beat, head counter-sways (keeps the face to camera), bob on offbeats
    for i in range(5):
        f = 145 + 10 * i
        side = 1 if i % 2 == 0 else -1
        P.key(f, yaw=55.0 + 16 * side, hyaw=-48.0 - 13 * side, roll=-9.0 * side, p2=84.0, p3=-58.0)
        P.key(f + 5, p2=70.0, p3=-44.0)
    P.key(195, **REST)
    P.finish()


# ------------------------------------------------------------------ cameras

def cam_rig(name, lens, fstop=2.8, dutch=0.0, focus=None):
    """root empty (TRACK_TO an aim empty) > camera child (local roll = dutch)."""
    root = bpy.data.objects.new(name + "_root", None); bpy.context.scene.collection.objects.link(root)
    aim = bpy.data.objects.new(name + "_aim", None); bpy.context.scene.collection.objects.link(aim)
    c = root.constraints.new("TRACK_TO"); c.target = aim; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
    data = bpy.data.cameras.new(name); data.lens = lens; data.sensor_width = 36
    data.dof.use_dof = True; data.dof.aperture_fstop = fstop; data.dof.aperture_blades = 7
    if focus:
        data.dof.focus_object = focus
    cam = bpy.data.objects.new(name, data); bpy.context.scene.collection.objects.link(cam)
    cam.parent = root; cam.rotation_euler = (0, 0, math.radians(dutch))
    return root, aim, cam


def move(root, aim, keys, ease=True):
    """keys: [(frame, loc, aim_loc)]"""
    for f, loc, tgt in keys:
        root.location = loc; root.keyframe_insert("location", frame=f)
        aim.location = tgt; aim.keyframe_insert("location", frame=f)
    for o in (root, aim):
        for fc in fcurves(o):
            for kp in fc.keyframe_points:
                kp.interpolation = "BEZIER"
                kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"


def whip(fc_owner, f0, f1):
    """Make a whip segment violent: vector handles = fast middle, eased ends via neighbour keys."""
    for fc in fcurves(fc_owner):
        for kp in fc.keyframe_points:
            if f0 <= kp.co.x <= f1:
                kp.interpolation = "BEZIER"; kp.easing = "EASE_IN_OUT"


def follow(aim, target, keys):
    """Blend a fixed aim toward a moving target (COPY_LOCATION influence keys)."""
    c = aim.constraints.new("COPY_LOCATION"); c.target = target
    for f, v in keys:
        c.influence = v; c.keyframe_insert("influence", frame=f)


def handheld(cam, strength=0.006, scale=9.0, seed=1):
    cam.keyframe_insert("rotation_euler", frame=1)
    for i, fc in enumerate(fcurves(cam)):
        m = fc.modifiers.new("NOISE"); m.strength = strength; m.scale = scale; m.phase = 13.0 * (i + 1) + seed * 7


def cameras(R):
    head = R["head"]
    bpy.context.view_layer.update()
    s = bpy.context.scene
    marks = []

    # A: one take with two whips
    rA, aA, cA = cam_rig("CamA", 50, 2.8, focus=head)
    move(rA, aA, [
        (1, (0.16, -1.22, 0.12), (0.03, 0.02, 0.14)),       # wide enough for the sleeping head (it droops right)
        (30, (0.05, -0.88, 0.13), (-0.01, 0.02, 0.17)),
        (35, (0.34, -0.58, 0.21), (0.0, 0.0, 0.27)),       # whip 1 (5 f)
        (50, (0.31, -0.54, 0.22), (0.0, 0.0, 0.27)),
        (55, (0.08, -0.54, 0.30), (0.0, -0.01, 0.30)),     # whip 2 (5 f) lands on beat 2
        (84, (0.07, -0.48, 0.30), (0.0, -0.01, 0.30)),
    ])
    for f, lens in ((1, 50), (50, 50), (55, 85), (84, 85)):
        cA.data.lens = lens; cA.data.keyframe_insert("lens", frame=f)
    for fc in fcurves(cA.data):
        for kp in fc.keyframe_points:
            kp.interpolation = "BEZIER"
    handheld(cA, 0.004, 10, 1)
    follow(aA, head, [(1, 0.0), (50, 0.0), (55, 1.0)])      # after whip 2 the frame tracks the face
    marks.append((1, cA))

    shots = [  # (frame, lens, dutch, loc, aim, drift)
        (85, 28, 14, (0.13, -0.24, 0.035), (0.0, 0.0, 0.24), (0.01, 0.01, 0.005)),     # low macro looking up
        (95, 50, 0, (0.06, -0.14, 0.64), (0.0, 0.0, 0.24), (0.0, -0.02, 0.0)),        # top-down
        (105, 85, 0, (0.42, -0.44, 0.15), (0.0, 0.02, 0.24), (0.0, 0.03, 0.0)),       # low 3/4 tele, wall behind
        (115, 85, -6, (0.04, -0.33, 0.30), (0.0, 0.0, 0.30), (0.0, 0.02, 0.0)),       # face macro
        (125, 40, -12, (-0.32, -0.50, 0.06), (0.0, 0.02, 0.20), (0.03, 0.0, 0.0)),    # low from left
        (135, 50, 8, (0.32, -0.46, 0.42), (0.0, 0.0, 0.22), (-0.02, 0.0, 0.0)),       # high 3/4
    ]
    for i, (f, lens, dutch, loc, tgt, drift) in enumerate(shots):
        r, a, c = cam_rig(f"CamM{i}", lens, 2.2 if lens >= 50 else 2.8, dutch, focus=head)
        move(r, a, [(f, loc, tgt), (f + 10, tuple(Vector(loc) + Vector(drift)), tgt)])
        handheld(c, 0.006, 6, i + 2)
        if lens >= 85:
            follow(a, head, [(f, 0.85)])
        marks.append((f, c))

    rE, aE, cE = cam_rig("CamE", 50, 2.8, focus=head)
    move(rE, aE, [(145, (0.05, -0.98, 0.12), (-0.01, 0.02, 0.16)), (192, (0.04, -0.82, 0.14), (-0.01, 0.02, 0.18))])
    handheld(cE, 0.003, 12, 9)
    marks.append((145, cE))

    for f, c in marks:
        m = s.timeline_markers.new(c.name, frame=f); m.camera = c
    s.camera = cA
    return [c for _, c in marks]


def face_sequence(R, first_png):
    """Point the face material at the PNG sequence face_0001.png..face_0192.png."""
    mat = R["dots"].data.materials[0] if R["dots"].data.materials else R["dots"].material_slots[0].material
    node = mat.node_tree.nodes["Pattern"]
    img = bpy.data.images.load(first_png, check_existing=False)
    img.source = "SEQUENCE"; img.colorspace_settings.name = "Non-Color"
    node.image = img
    node.image_user.frame_duration = END; node.image_user.frame_start = 1; node.image_user.frame_offset = 0
    node.image_user.use_auto_refresh = True; node.image_user.use_cyclic = False


def build(R, faces_dir):
    s = bpy.context.scene
    s.frame_start, s.frame_end = 1, END
    s.render.fps = FPS
    perform(R)
    cams = cameras(R)
    face_sequence(R, f"{faces_dir}/face_0001.png")
    return cams
