#!/usr/bin/env python3
"""bezier_to_blender.py - apply CSS cubic-bezier(x1,y1,x2,y2) curves to Blender F-curve keyframes.

Works on Blender 5.x layered actions (action.layers[].strips[].channelbag(slot).fcurves) and falls
back to the legacy `action.fcurves` API (<= 4.3). Tested with bpy 5.3.1 (see __main__ self-test).

Usage inside Blender / with the `bpy` module:
    import bezier_to_blender as b2b
    b2b.keyframe(obj, "location", 1, (0,0,0)); b2b.keyframe(obj, "location", 25, (4,0,0))
    b2b.apply_css_bezier(obj, "location", 1, 25, (0.16, 1, 0.3, 1))      # expo-out on all 3 axes
    b2b.apply_named(obj, "location", 1, 25, "outBack")                    # name from easings.net set
    b2b.set_builtin_easing(obj, "location", "BACK", "EASE_OUT")           # Blender native
    b2b.set_stepped(obj, "location", step=2)                              # "on twos"
Run self-test:  python -I bezier_to_blender.py   (needs `bpy` module)

Math: for the segment between keys A=(tA,vA) and B=(tB,vB), T=tB-tA, D=vB-vA
    handle_right(A) = (tA + x1*T, vA + y1*D)      handle_left(B) = (tA + x2*T, vA + y2*D)
Both handles use FREE type, so Blender evaluates exactly the CSS cubic Bezier
(x1,x2 must lie in [0,1] so the handle x stays inside the segment).
"""
from __future__ import annotations

try:
    import bpy
except ImportError:  # allow import for docs/tests without bpy
    bpy = None

EASINGS_NET = {
    "linear": (0, 0, 1, 1),
    "inSine": (0.12, 0, 0.39, 0), "outSine": (0.61, 1, 0.88, 1), "inOutSine": (0.37, 0, 0.63, 1),
    "inQuad": (0.11, 0, 0.5, 0), "outQuad": (0.5, 1, 0.89, 1), "inOutQuad": (0.45, 0, 0.55, 1),
    "inCubic": (0.32, 0, 0.67, 0), "outCubic": (0.33, 1, 0.68, 1), "inOutCubic": (0.65, 0, 0.35, 1),
    "inQuart": (0.5, 0, 0.75, 0), "outQuart": (0.25, 1, 0.5, 1), "inOutQuart": (0.76, 0, 0.24, 1),
    "inQuint": (0.64, 0, 0.78, 0), "outQuint": (0.22, 1, 0.36, 1), "inOutQuint": (0.83, 0, 0.17, 1),
    "inExpo": (0.7, 0, 0.84, 0), "outExpo": (0.16, 1, 0.3, 1), "inOutExpo": (0.87, 0, 0.13, 1),
    "inCirc": (0.55, 0, 1, 0.45), "outCirc": (0, 0.55, 0.45, 1), "inOutCirc": (0.85, 0, 0.15, 1),
    "inBack": (0.36, 0, 0.66, -0.56), "outBack": (0.34, 1.56, 0.64, 1), "inOutBack": (0.68, -0.6, 0.32, 1.6),
    "designer": (0.33, 0, 0.2, 1),
}


def fcurves_of(obj):
    """Return the list of F-curves of obj's active action (layered 5.x/4.4+ or legacy)."""
    ad = obj.animation_data
    if ad is None or ad.action is None:
        return []
    act = ad.action
    if hasattr(act, "layers") and len(act.layers) and not getattr(act, "is_action_legacy", False):
        slot = ad.action_slot
        out = []
        for layer in act.layers:
            for strip in layer.strips:
                if strip.type != "KEYFRAME":
                    continue
                cb = strip.channelbag(slot)
                if cb is not None:
                    out.extend(cb.fcurves)
        return out
    return list(act.fcurves)


def find_fcurves(obj, data_path, index=None):
    return [fc for fc in fcurves_of(obj) if fc.data_path == data_path and (index is None or fc.array_index == index)]


def keyframe(obj, data_path, frame, value):
    setattr(obj, data_path, value)
    obj.keyframe_insert(data_path, frame=frame)


def _key_at(fc, frame):
    for kp in fc.keyframe_points:
        if abs(kp.co[0] - frame) < 1e-3:
            return kp
    raise KeyError(f"no keyframe at {frame} on {fc.data_path}[{fc.array_index}]")


def apply_css_bezier_fc(fc, f0, f1, curve):
    """Set the segment f0->f1 of one F-curve to CSS cubic-bezier `curve`=(x1,y1,x2,y2)."""
    x1, y1, x2, y2 = curve
    if not (0 <= x1 <= 1 and 0 <= x2 <= 1):
        raise ValueError("x1,x2 must be within [0,1]")
    a, b = _key_at(fc, f0), _key_at(fc, f1)
    T, D = b.co[0] - a.co[0], b.co[1] - a.co[1]
    a.interpolation = "BEZIER"
    a.handle_right_type = "FREE"
    b.handle_left_type = "FREE"
    a.handle_right = (a.co[0] + x1 * T, a.co[1] + y1 * D)
    b.handle_left = (a.co[0] + x2 * T, a.co[1] + y2 * D)
    fc.update()


def apply_css_bezier(obj, data_path, f0, f1, curve, index=None):
    """Apply to all array axes (or one `index`)."""
    fcs = find_fcurves(obj, data_path, index)
    if not fcs:
        raise KeyError(data_path)
    for fc in fcs:
        apply_css_bezier_fc(fc, f0, f1, curve)


def apply_named(obj, data_path, f0, f1, name, index=None):
    apply_css_bezier(obj, data_path, f0, f1, EASINGS_NET[name], index)


def set_builtin_easing(obj, data_path, interpolation="BEZIER", easing="AUTO", index=None, **extra):
    """Native Blender interpolation: CONSTANT LINEAR BEZIER SINE QUAD CUBIC QUART QUINT EXPO CIRC BACK BOUNCE ELASTIC;
    easing: AUTO EASE_IN EASE_OUT EASE_IN_OUT. extra: back=, amplitude=, period= (BACK / ELASTIC)."""
    for fc in find_fcurves(obj, data_path, index):
        for kp in fc.keyframe_points:
            kp.interpolation = interpolation
            kp.easing = easing
            for k, v in extra.items():
                setattr(kp, k, v)
        fc.update()


def set_stepped(obj, data_path, step=2, offset=0, index=None):
    """'On twos/threes' look via a Stepped modifier."""
    for fc in find_fcurves(obj, data_path, index):
        m = fc.modifiers.new("STEPPED")
        m.frame_step, m.frame_offset = step, offset


def add_cycles(obj, data_path, index=None):
    for fc in find_fcurves(obj, data_path, index):
        fc.modifiers.new("CYCLES")


def add_noise(obj, data_path, scale=24.0, strength=0.02, depth=2, phase=0.0, index=None):
    """Handheld-style noise: `scale` = frames per noise feature (24 @24fps ~ 1 Hz)."""
    for fc in find_fcurves(obj, data_path, index):
        m = fc.modifiers.new("NOISE")
        m.scale, m.strength, m.depth, m.phase = scale, strength, depth, phase


def set_motion_blur(scene, shutter_angle_deg=180.0, enabled=True):
    scene.render.use_motion_blur = enabled
    scene.render.motion_blur_shutter = shutter_angle_deg / 360.0


def push_to_nla(obj, strip_name="Take", frame_start=1):
    """Move the active action into an NLA track strip and clear the active action."""
    ad = obj.animation_data
    act = ad.action
    slot = ad.action_slot
    track = ad.nla_tracks.new()
    strip = track.strips.new(strip_name, int(frame_start), act)
    if slot is not None and hasattr(strip, "action_slot"):
        strip.action_slot = slot
    ad.action = None
    return track, strip


# ---------------------------------------------------------------------------
def _selftest():
    import math, sys, os
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from motion_math import cubic_bezier

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = 24
    print("Blender", bpy.app.version_string)

    def fresh():
        bpy.ops.mesh.primitive_cube_add()
        o = bpy.context.object
        keyframe(o, "location", 1, (0, 0, 0))
        keyframe(o, "location", 25, (4, 0, 0))
        return o

    # 1. CSS bezier -> F-curve evaluation matches reference solver
    worst = 0.0
    for name, curve in EASINGS_NET.items():
        o = fresh()
        apply_css_bezier(o, "location", 1, 25, curve)
        fc = find_fcurves(o, "location", 0)[0]
        ref = cubic_bezier(*curve)
        for fr in range(1, 26):
            got = fc.evaluate(fr) / 4.0
            want = ref((fr - 1) / 24)
            worst = max(worst, abs(got - want))
        bpy.data.objects.remove(o)
    print(f"max |blender - css-bezier| over {len(EASINGS_NET)} curves x 25 frames = {worst:.5f}")
    assert worst < 2e-3, worst

    # 2. endpoints exact + overshoot present for outBack
    o = fresh(); apply_named(o, "location", 1, 25, "outBack")
    fc = find_fcurves(o, "location", 0)[0]
    assert abs(fc.evaluate(1)) < 1e-6 and abs(fc.evaluate(25) - 4) < 1e-6
    peak = max(fc.evaluate(f) for f in range(1, 26)) / 4
    assert peak > 1.05, peak
    print("outBack bezier peak =", round(peak, 4))

    # 3. native easing enums incl. BACK / ELASTIC / BOUNCE with EASE_IN_OUT
    for interp, easing in [("SINE", "EASE_IN_OUT"), ("CUBIC", "EASE_OUT"), ("EXPO", "EASE_OUT"),
                           ("BACK", "EASE_OUT"), ("BACK", "EASE_IN_OUT"), ("ELASTIC", "EASE_OUT"),
                           ("BOUNCE", "EASE_OUT"), ("CONSTANT", "AUTO"), ("LINEAR", "AUTO")]:
        o = fresh()
        set_builtin_easing(o, "location", interp, easing)
        kp = find_fcurves(o, "location", 0)[0].keyframe_points[0]
        assert kp.interpolation == interp and kp.easing == easing, (interp, easing, kp.interpolation, kp.easing)
        vals = [find_fcurves(o, "location", 0)[0].evaluate(f) for f in range(1, 26)]
        if interp == "BACK": assert max(vals) > 4.0 + 1e-3 or easing == "EASE_IN_OUT"
        if interp == "ELASTIC": assert max(vals) > 4.0
        if interp == "CONSTANT": assert vals[10] == 0.0
    o = fresh(); set_builtin_easing(o, "location", "BACK", "EASE_OUT", back=2.5)
    assert abs(find_fcurves(o, "location", 0)[0].keyframe_points[0].back - 2.5) < 1e-6
    o = fresh(); set_builtin_easing(o, "location", "ELASTIC", "EASE_OUT", amplitude=0.5, period=3.0)
    kp = find_fcurves(o, "location", 0)[0].keyframe_points[0]
    assert abs(kp.amplitude - 0.5) < 1e-6 and abs(kp.period - 3.0) < 1e-6
    print("native easing enums OK (BACK/ELASTIC/BOUNCE/EXPO/SINE/CUBIC/CONSTANT/LINEAR)")

    # 4. default AUTO_CLAMPED handles do not overshoot
    o = fresh()
    fc = find_fcurves(o, "location", 0)[0]
    assert max(fc.evaluate(f) for f in range(1, 26)) <= 4.0 + 1e-6

    # 5. modifiers: stepped (twos), cycles, noise
    o = fresh(); apply_named(o, "location", 1, 25, "inOutCubic"); set_stepped(o, "location", 2, index=0)
    fc = find_fcurves(o, "location", 0)[0]
    assert fc.evaluate(4) == fc.evaluate(5) or fc.evaluate(3) == fc.evaluate(4), "stepped"
    add_cycles(o, "location", index=0)
    add_noise(o, "location", scale=24, strength=0.05, index=1)
    assert len(find_fcurves(o, "location", 0)[0].modifiers) == 2
    print("modifiers STEPPED/CYCLES/NOISE OK")

    # 6. NLA push
    o = fresh()
    track, strip = push_to_nla(o, "Move", 1)
    assert o.animation_data.action is None and len(o.animation_data.nla_tracks) == 1
    bpy.context.scene.frame_set(25)
    assert abs(o.location.x - 4.0) < 1e-4, o.location.x
    bpy.context.scene.frame_set(13)
    assert 0.5 < o.location.x < 3.5
    print("NLA strip OK; strip frame range", strip.frame_start, strip.frame_end)

    # 7. motion blur shutter
    set_motion_blur(bpy.context.scene, 180)
    assert abs(bpy.context.scene.render.motion_blur_shutter - 0.5) < 1e-9
    print("bezier_to_blender self-test OK (bpy %s)" % bpy.app.version_string)


if __name__ == "__main__":
    _selftest()
