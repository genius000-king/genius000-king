"""Performance, camera and render-loop kit for headless Blender 5.x (bpy). Proven on the desk-robot ad.

    import sys; sys.path.insert(0, "<framework>/skills/3d-studio/scripts"); import rig_kit as rk

Performer        sticky pose keys on a joint rig; head joints follow through N frames late (overlap for free)
cam_rig          root empty TRACK_TO an aim empty, camera child with a local roll (= dutch)
move             (frame, cam_loc, aim_loc) keys with eased Bezier
follow           blend the aim toward a moving object (COPY_LOCATION influence keys)
handheld         NOISE modifiers on the camera's rotation (micro-shake)
bind_cuts        timeline markers bound to cameras = the edit, inside one .blend
snap             make keys CONSTANT (light switches, lighting cheats at a cut)
key_value        key any property path at a list of (frame, value) pairs
render_loop      resumable, multi-process-safe frame loop (0-byte claim files) with held frames skipped
holds_to_json    write the hold map the finisher uses to fill skipped frames"""
import json, math, os, time
import bpy


def fcurves(id_data):
    """All fcurves of an ID in 5.x layered actions (action.fcurves no longer exists)."""
    ad = id_data.animation_data
    out = []
    if not ad or not ad.action:
        return out
    for layer in ad.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                out += list(bag.fcurves)
    return out


def ease(id_data, interp="BEZIER", handle="AUTO_CLAMPED", lo=None, hi=None):
    for fc in fcurves(id_data):
        for kp in fc.keyframe_points:
            if (lo is None or kp.co.x >= lo) and (hi is None or kp.co.x <= hi):
                kp.interpolation = interp
                if interp == "BEZIER":
                    kp.handle_left_type = kp.handle_right_type = handle


def snap(id_data, lo=None, hi=None):
    """CONSTANT interpolation: values jump exactly at the key (light switches, per-shot lighting cheats)."""
    ease(id_data, "CONSTANT", lo=lo, hi=hi)


class Performer:
    """joints = {name: (object, euler_axis_index)}. key(f, **deg) merges into the last pose, so a beat names only
    what moves. Joints in `late` are keyed `lag` frames after the body (secondary motion / overlap)."""

    def __init__(self, joints, start_pose, late=(), lag=2):
        self.J = joints; self.cur = dict(start_pose); self.late = set(late); self.lag = lag

    def key(self, f, lag=None, **deg):
        self.cur.update(deg)
        for j, v in self.cur.items():
            o, ax = self.J[j]
            e = list(o.rotation_euler); e[ax] = math.radians(v); o.rotation_euler = e
            d = self.lag if lag is None else lag
            o.keyframe_insert("rotation_euler", index=ax, frame=f + (d if j in self.late else 0))

    def hold(self, f0, f1):
        """Hold: re-key the current pose at both ends (Bezier would otherwise drift through it). Late joints keep their lag."""
        self.key(f0); self.key(f1)

    def finish(self):
        for o, _ in self.J.values():
            ease(o)


def cam_rig(name, lens, fstop=2.8, dutch=0.0, focus=None, sensor=36.0):
    root = bpy.data.objects.new(name + "_root", None); bpy.context.scene.collection.objects.link(root)
    aim = bpy.data.objects.new(name + "_aim", None); bpy.context.scene.collection.objects.link(aim)
    c = root.constraints.new("TRACK_TO"); c.target = aim; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
    data = bpy.data.cameras.new(name); data.lens = lens; data.sensor_width = sensor
    data.dof.use_dof = True; data.dof.aperture_fstop = fstop; data.dof.aperture_blades = 7
    if focus is not None:
        data.dof.focus_object = focus
    cam = bpy.data.objects.new(name, data); bpy.context.scene.collection.objects.link(cam)
    cam.parent = root; cam.rotation_euler = (0, 0, math.radians(dutch))
    return root, aim, cam


def move(root, aim, keys):
    """keys: [(frame, cam_loc, aim_loc)]. Two keys = one eased move; 5-frame gaps between keys = a whip."""
    for f, loc, tgt in keys:
        root.location = loc; root.keyframe_insert("location", frame=f)
        aim.location = tgt; aim.keyframe_insert("location", frame=f)
    ease(root); ease(aim)


def key_value(owner, path, pairs, interp="BEZIER"):
    """Key owner.<path> (e.g. a camera's 'lens', a light's 'energy') at [(frame, value)]."""
    for f, v in pairs:
        setattr(owner, path, v); owner.keyframe_insert(path, frame=f)
    ease(owner, interp)


def follow(aim, target, pairs):
    """pairs [(frame, influence)]: 0 = the aim stays where keyed, 1 = it sits on the target (framing follows)."""
    c = aim.constraints.new("COPY_LOCATION"); c.target = target
    for f, v in pairs:
        c.influence = v; c.keyframe_insert("influence", frame=f)
    return c


def handheld(cam, strength=0.004, scale=10.0, seed=1):
    """strength in radians (0.002-0.006 is believable), scale = period in frames."""
    cam.keyframe_insert("rotation_euler", frame=1)
    for i, fc in enumerate(fcurves(cam)):
        m = fc.modifiers.new("NOISE"); m.strength = strength; m.scale = scale; m.phase = 13.0 * (i + 1) + seed * 7


def bind_cuts(cuts):
    """cuts [(frame, camera_object)] -> timeline markers that switch the active camera (the edit lives in the .blend)."""
    s = bpy.context.scene
    for f, cam in cuts:
        m = s.timeline_markers.new(cam.name + f"_{f}", frame=f); m.camera = cam
    s.camera = cuts[0][1]


def render_loop(out_dir, frames, holds=None, reverse=False, log=print):
    """Render PNGs f####.png. Each frame is claimed by a 0-byte file first, so N processes (one forward, one
    --reverse) share a range without coordination; a crashed process leaves a 0-byte file: delete those to retry.
    holds {frame: source_frame}: frames that repeat a still image are not rendered (the finisher copies them)."""
    s = bpy.context.scene
    os.makedirs(out_dir, exist_ok=True)
    holds = holds or {}
    todo = [f for f in frames if f not in holds]
    if reverse:
        todo.reverse()
    for f in todo:
        p = os.path.join(out_dir, f"f{f:04d}.png")
        if os.path.exists(p):
            continue
        open(p, "wb").close()
        t = time.time()
        s.frame_set(f)
        s.render.filepath = p
        bpy.ops.render.render(write_still=True)
        log(f"FRAME {f} {time.time() - t:.1f}s")


def holds_to_json(holds, path):
    json.dump({str(k): v for k, v in holds.items()}, open(path, "w"))


def hold_range(f0, f1, src):
    """{f: src for f in f0..f1}: e.g. a frozen character on a locked camera."""
    return {f: src for f in range(f0, f1 + 1)}
