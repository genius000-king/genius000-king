#!/usr/bin/env python3
"""motion_math.py - motion mathematics toolkit (pure stdlib, Python >= 3.9).

Contents
  * Penner easing functions + cubic-bezier evaluation (CSS semantics)
  * Spring analysis: closed form + RK4 numeric simulation -> overshoot %, settle frames
  * design_spring(): (settle_ms, overshoot_%) -> (stiffness, damping, mass)
  * Apple / Framer / Remotion spring conversions
  * stagger calculator, frame/beat/shutter helpers

Run `python3 motion_math.py` to execute the self-test (asserts). Results tagged [T].
"""
from __future__ import annotations
import math
from typing import Callable, Dict, List, Sequence

# --------------------------------------------------------------------------
# Easing
# --------------------------------------------------------------------------
_C1 = 1.70158
_C3 = _C1 + 1
_C4 = (2 * math.pi) / 3


def _bounce_out(t: float) -> float:
    n1, d1 = 7.5625, 2.75
    if t < 1 / d1:
        return n1 * t * t
    if t < 2 / d1:
        t -= 1.5 / d1
        return n1 * t * t + 0.75
    if t < 2.5 / d1:
        t -= 2.25 / d1
        return n1 * t * t + 0.9375
    t -= 2.625 / d1
    return n1 * t * t + 0.984375


def _pow_in(n):   return lambda t: t ** n
def _pow_out(n):  return lambda t: 1 - (1 - t) ** n
def _pow_inout(n): return lambda t: (2 ** (n - 1)) * t ** n if t < 0.5 else 1 - ((-2 * t + 2) ** n) / 2


EASINGS: Dict[str, Callable[[float], float]] = {
    "linear": lambda t: t,
    "inSine": lambda t: 1 - math.cos(t * math.pi / 2),
    "outSine": lambda t: math.sin(t * math.pi / 2),
    "inOutSine": lambda t: -(math.cos(math.pi * t) - 1) / 2,
    "inQuad": _pow_in(2), "outQuad": _pow_out(2), "inOutQuad": _pow_inout(2),
    "inCubic": _pow_in(3), "outCubic": _pow_out(3), "inOutCubic": _pow_inout(3),
    "inQuart": _pow_in(4), "outQuart": _pow_out(4), "inOutQuart": _pow_inout(4),
    "inQuint": _pow_in(5), "outQuint": _pow_out(5), "inOutQuint": _pow_inout(5),
    "inExpo": lambda t: 0.0 if t == 0 else 2 ** (10 * t - 10),
    "outExpo": lambda t: 1.0 if t == 1 else 1 - 2 ** (-10 * t),
    "inOutExpo": lambda t: t if t in (0, 1) else (2 ** (20 * t - 10) / 2 if t < 0.5 else (2 - 2 ** (-20 * t + 10)) / 2),
    "inCirc": lambda t: 1 - math.sqrt(1 - t * t),
    "outCirc": lambda t: math.sqrt(1 - (t - 1) ** 2),
    "inOutCirc": lambda t: (1 - math.sqrt(1 - (2 * t) ** 2)) / 2 if t < 0.5 else (math.sqrt(1 - (-2 * t + 2) ** 2) + 1) / 2,
    "inBack": lambda t: _C3 * t ** 3 - _C1 * t ** 2,
    "outBack": lambda t: 1 + _C3 * (t - 1) ** 3 + _C1 * (t - 1) ** 2,
    "inElastic": lambda t: t if t in (0, 1) else -(2 ** (10 * t - 10)) * math.sin((t * 10 - 10.75) * _C4),
    "outElastic": lambda t: t if t in (0, 1) else 2 ** (-10 * t) * math.sin((t * 10 - 0.75) * _C4) + 1,
    "outBounce": _bounce_out,
    "inBounce": lambda t: 1 - _bounce_out(1 - t),
    # minimum-jerk (smootherstep)
    "minJerk": lambda t: t ** 3 * (10 - 15 * t + 6 * t * t),
}

# CSS cubic-bezier equivalents (easings.net set; see test for fit error vs. the Penner functions)
BEZIERS: Dict[str, Sequence[float]] = {
    "linear": (0, 0, 1, 1),
    "inSine": (0.12, 0, 0.39, 0), "outSine": (0.61, 1, 0.88, 1), "inOutSine": (0.37, 0, 0.63, 1),
    "inQuad": (0.11, 0, 0.5, 0), "outQuad": (0.5, 1, 0.89, 1), "inOutQuad": (0.45, 0, 0.55, 1),
    "inCubic": (0.32, 0, 0.67, 0), "outCubic": (0.33, 1, 0.68, 1), "inOutCubic": (0.65, 0, 0.35, 1),
    "inQuart": (0.5, 0, 0.75, 0), "outQuart": (0.25, 1, 0.5, 1), "inOutQuart": (0.76, 0, 0.24, 1),
    "inQuint": (0.64, 0, 0.78, 0), "outQuint": (0.22, 1, 0.36, 1), "inOutQuint": (0.83, 0, 0.17, 1),
    "inExpo": (0.7, 0, 0.84, 0), "outExpo": (0.16, 1, 0.3, 1), "inOutExpo": (0.87, 0, 0.13, 1),
    "inCirc": (0.55, 0, 1, 0.45), "outCirc": (0, 0.55, 0.45, 1), "inOutCirc": (0.85, 0, 0.15, 1),
    "inBack": (0.36, 0, 0.66, -0.56), "outBack": (0.34, 1.56, 0.64, 1), "inOutBack": (0.68, -0.6, 0.32, 1.6),
}

# Material 3 tokens (material-web tokens/versions/v0_192/_md-sys-motion.scss) [E2]
M3_EASING = {
    "emphasized": (0.2, 0, 0, 1), "emphasized-accelerate": (0.3, 0, 0.8, 0.15),
    "emphasized-decelerate": (0.05, 0.7, 0.1, 1), "standard": (0.2, 0, 0, 1),
    "standard-accelerate": (0.3, 0, 1, 1), "standard-decelerate": (0, 0, 0, 1),
    "legacy": (0.4, 0, 0.2, 1), "legacy-accelerate": (0.4, 0, 1, 1), "legacy-decelerate": (0, 0, 0.2, 1),
}
M3_DURATION_MS = {"short1": 50, "short2": 100, "short3": 150, "short4": 200, "medium1": 250, "medium2": 300,
                  "medium3": 350, "medium4": 400, "long1": 450, "long2": 500, "long3": 550, "long4": 600,
                  "extra-long1": 700, "extra-long2": 800, "extra-long3": 900, "extra-long4": 1000}


def cubic_bezier(x1: float, y1: float, x2: float, y2: float) -> Callable[[float], float]:
    """CSS cubic-bezier(x1,y1,x2,y2) as f(t). P0=(0,0), P3=(1,1). Newton + bisection fallback."""
    if not (0 <= x1 <= 1 and 0 <= x2 <= 1):
        raise ValueError("x1,x2 must be in [0,1]")
    cx, cy = 3 * x1, 3 * y1
    bx, by = 3 * (x2 - x1) - cx, 3 * (y2 - y1) - cy
    ax, ay = 1 - cx - bx, 1 - cy - by
    X = lambda u: ((ax * u + bx) * u + cx) * u
    Y = lambda u: ((ay * u + by) * u + cy) * u
    dX = lambda u: (3 * ax * u + 2 * bx) * u + cx

    def f(t: float) -> float:
        if t <= 0: return 0.0
        if t >= 1: return 1.0
        u = t
        for _ in range(8):
            e = X(u) - t
            if abs(e) < 1e-9: return Y(u)
            d = dX(u)
            if abs(d) < 1e-9: break
            u -= e / d
        lo, hi, u = 0.0, 1.0, t
        for _ in range(60):
            if X(u) < t: lo = u
            else: hi = u
            u = (lo + hi) / 2
        return Y(u)
    return f


def bezier_to_ae(x1, y1, x2, y2, duration_s=1.0, delta=1.0) -> dict:
    """CSS bezier -> After Effects temporal ease (influence %, speed units/s)."""
    return {
        "out_influence_pct": x1 * 100,
        "out_speed": (y1 / x1) * delta / duration_s if x1 else float("inf"),
        "in_influence_pct": (1 - x2) * 100,
        "in_speed": ((1 - y2) / (1 - x2)) * delta / duration_s if x2 != 1 else float("inf"),
    }


# --------------------------------------------------------------------------
# Springs
# --------------------------------------------------------------------------
def zeta_omega(stiffness: float, damping: float, mass: float = 1.0):
    return damping / (2 * math.sqrt(stiffness * mass)), math.sqrt(stiffness / mass)


def overshoot_pct_formula(zeta: float) -> float:
    """%OS = 100*exp(-pi*zeta/sqrt(1-zeta^2)) for 0<zeta<1, else 0."""
    return 100 * math.exp(-math.pi * zeta / math.sqrt(1 - zeta * zeta)) if 0 < zeta < 1 else 0.0


def spring_position(t: float, stiffness=100.0, damping=10.0, mass=1.0, v0=0.0) -> float:
    """Closed-form unit step response 0->1 (textbook physics). t in seconds."""
    if t <= 0: return 0.0
    z, w0 = zeta_omega(stiffness, damping, mass)
    if z < 1 - 1e-9:
        wd = w0 * math.sqrt(1 - z * z)
        return 1 - math.exp(-z * w0 * t) * (math.cos(wd * t) + ((z * w0 - v0) / wd) * math.sin(wd * t))
    if z <= 1 + 1e-9:
        return 1 - math.exp(-w0 * t) * (1 + (w0 - v0) * t)
    r = math.sqrt(z * z - 1)
    s1, s2 = -w0 * (z - r), -w0 * (z + r)
    c1 = (v0 + s2) / (s1 - s2)
    c2 = -1 - c1
    return 1 + c1 * math.exp(s1 * t) + c2 * math.exp(s2 * t)


def spring_position_rk4(t_end: float, stiffness, damping, mass=1.0, dt=1 / 4800, v0=0.0) -> List[float]:
    """Independent numeric check (RK4). Returns samples at step dt (index i -> t=i*dt)."""
    x, v, out = 0.0, v0, [0.0]
    a = lambda x, v: (stiffness * (1 - x) - damping * v) / mass
    n = int(t_end / dt)
    for _ in range(n):
        k1x, k1v = v, a(x, v)
        k2x, k2v = v + 0.5 * dt * k1v, a(x + 0.5 * dt * k1x, v + 0.5 * dt * k1v)
        k3x, k3v = v + 0.5 * dt * k2v, a(x + 0.5 * dt * k2x, v + 0.5 * dt * k2v)
        k4x, k4v = v + dt * k3v, a(x + dt * k3x, v + dt * k3v)
        x += dt * (k1x + 2 * k2x + 2 * k3x + k4x) / 6
        v += dt * (k1v + 2 * k2v + 2 * k3v + k4v) / 6
        out.append(x)
    return out


def analyze_spring(stiffness=100.0, damping=10.0, mass=1.0, fps=30, threshold=0.005, t_max=30.0) -> dict:
    """Overshoot % and settle time using the closed form sampled at 1/(fps*50) s.
    settle = last time |1-x|>threshold (default 0.005 = Remotion measureSpring default),
    reported in seconds, ms and (ceil) frames at `fps`."""
    z, w0 = zeta_omega(stiffness, damping, mass)
    dt = 1 / (fps * 50)
    n = int(t_max / dt)
    peak, last = 0.0, 0.0
    for i in range(1, n + 1):
        x = spring_position(i * dt, stiffness, damping, mass)
        peak = max(peak, x)
        if abs(1 - x) > threshold:
            last = i * dt
    settle = last + dt
    return {"zeta": z, "omega0": w0, "overshoot_pct": max(0.0, (peak - 1) * 100),
            "overshoot_pct_formula": overshoot_pct_formula(z),
            "peak_time_s": (math.pi / (w0 * math.sqrt(1 - z * z))) if z < 1 else None,
            "settle_s": settle, "settle_ms": settle * 1000, "settle_frames": math.ceil(settle * fps - 1e-9)}


def zeta_from_overshoot(os_pct: float) -> float:
    """Inverse of %OS: zeta = -ln(OS)/sqrt(pi^2+ln^2(OS)); 0% -> 1.0 (critical)."""
    if os_pct <= 0: return 1.0
    L = math.log(os_pct / 100)
    return -L / math.sqrt(math.pi ** 2 + L * L)


def design_spring(settle_ms: float, overshoot_pct: float = 0.0, mass: float = 1.0, threshold: float = 0.005) -> dict:
    """Desired settle time (to within `threshold` of target) + overshoot% -> (stiffness, damping, mass).
    zeta from overshoot (closed form); omega0 from scaling: settle(omega0) = settle(1)/omega0 at fixed zeta."""
    z = zeta_from_overshoot(overshoot_pct)
    ref = analyze_spring(*_kcm(z, 1.0, mass), fps=60, threshold=threshold, t_max=2000)
    w0 = ref["settle_s"] / (settle_ms / 1000)
    k, c, m = _kcm(z, w0, mass)
    return {"stiffness": k, "damping": c, "mass": m, "zeta": z, "omega0": w0}


def _kcm(z, w0, m):
    return (m * w0 * w0, 2 * z * m * w0, m)


def spring_from_apple(response: float, damping_fraction: float, mass: float = 1.0) -> dict:
    return {"mass": mass, "stiffness": mass * (2 * math.pi / response) ** 2,
            "damping": 4 * math.pi * damping_fraction * mass / response}


def spring_from_duration_bounce(duration: float, bounce: float) -> dict:
    """SwiftUI Spring(duration:bounce:) / motion.dev; zeta = 1-bounce (bounce>=0) else 1/(1+bounce)."""
    z = 1 - bounce if bounce >= 0 else 1 / (1 + bounce)
    k = (2 * math.pi / duration) ** 2
    return {"mass": 1.0, "stiffness": k, "damping": 2 * z * math.sqrt(k)}


def spring_to_apple(stiffness, damping, mass=1.0) -> dict:
    z, w0 = zeta_omega(stiffness, damping, mass)
    return {"response": 2 * math.pi / w0, "dampingFraction": z, "duration": 2 * math.pi / w0,
            "bounce": 1 - z if z <= 1 else 1 / z - 1}


# --------------------------------------------------------------------------
# Stagger / timing helpers
# --------------------------------------------------------------------------
def stagger(n: int, each: float = 0.08, max_total: float = 0.7, origin: str = "start",
            ease: Callable[[float], float] | None = None) -> List[float]:
    """Per-item delays in seconds. origin: start|end|center|edges. `each` shrinks so total<=max_total."""
    if n <= 1: return [0.0] * n
    pos = []
    for i in range(n):
        if origin == "start": p = i
        elif origin == "end": p = n - 1 - i
        elif origin == "center": p = abs(i - (n - 1) / 2)
        elif origin == "edges": p = (n - 1) / 2 - abs(i - (n - 1) / 2)
        else: raise ValueError(origin)
        pos.append(p)
    span = max(pos)
    d = min(each, max_total / span) if span else 0.0
    total = d * span
    return [(ease(p / span) * total if ease else p * d) if span else 0.0 for p in pos]


def frames(sec: float, fps: float) -> int: return round(sec * fps)
def frames_per_beat(bpm: float, fps: float) -> float: return fps * 60 / bpm
def beat_frame(n: int, bpm: float, fps: float) -> int: return round(n * frames_per_beat(bpm, fps))
def shutter_exposure_s(angle_deg: float, fps: float) -> float: return angle_deg / 360 / fps
def hold_seconds(words: int, wps: float = 3.0, base: float = 0.5) -> float: return base + words / wps
def ballistic(h: float, T: float) -> dict: return {"g": 8 * h / T ** 2, "v0": 4 * h / T}
def squash(s: float) -> dict: return {"sx": 1 / s, "sy": s}


# --------------------------------------------------------------------------
# Self-test
# --------------------------------------------------------------------------
def _selftest():
    close = lambda a, b, tol: abs(a - b) <= tol
    # 1. easing endpoints and known values
    for name, fn in EASINGS.items():
        assert close(fn(0), 0, 1e-9) and close(fn(1), 1, 1e-9), name
    assert close(EASINGS["outCubic"](0.5), 0.875, 1e-12)
    assert close(EASINGS["inOutCubic"](0.5), 0.5, 1e-12)
    assert close(EASINGS["outBack"](0.5 + 0.0), 1 + _C3 * (-0.5) ** 3 + _C1 * 0.25, 1e-12)
    # 2. bezier: linear identity, symmetry, monotone (when y in [0,1])
    lin = cubic_bezier(0, 0, 1, 1)
    assert all(close(lin(t / 10), t / 10, 1e-6) for t in range(11))
    io = cubic_bezier(*BEZIERS["inOutCubic"])
    assert close(io(0.5), 0.5, 1e-6) and close(io(0.2) + io(0.8), 1, 1e-6)
    # initial slope y1/x1 = 6.25 for outExpo bezier
    ex = cubic_bezier(*BEZIERS["outExpo"])
    eps = 1e-5
    assert close(ex(eps) / eps, 1 / 0.16, 0.05), ex(eps) / eps
    # 3. which Penner function does each bezier approximate (RMS)?
    worst = 0.0
    for nm, b in BEZIERS.items():
        if nm in EASINGS and not nm.endswith(("Back",)) and nm != "linear":
            f, g = cubic_bezier(*b), EASINGS[nm]
            rms = math.sqrt(sum((f(i / 200) - g(i / 200)) ** 2 for i in range(201)) / 201)
            worst = max(worst, rms)
            assert rms < 0.12, (nm, rms)  # loose: beziers only approximate expo/circ/sine
    # alt (older Penner-CSS) set differs from easings.net set for InOutCubic: both close, easings.net closer to the polynomial
    alt = cubic_bezier(0.645, 0.045, 0.355, 1)
    rms_a = math.sqrt(sum((alt(i / 200) - EASINGS["inOutCubic"](i / 200)) ** 2 for i in range(201)) / 201)
    rms_b = math.sqrt(sum((io(i / 200) - EASINGS["inOutCubic"](i / 200)) ** 2 for i in range(201)) / 201)
    assert rms_a < 0.02 and rms_b < 0.03, (rms_a, rms_b)
    # 4. AE mapping
    ae = bezier_to_ae(0.16, 1, 0.3, 1, duration_s=1, delta=100)
    assert close(ae["out_influence_pct"], 16, 1e-9) and close(ae["out_speed"], 625, 1e-9)
    assert close(ae["in_influence_pct"], 70, 1e-9) and close(ae["in_speed"], 0, 1e-9)
    # 5. Remotion default spring k=100,c=10,m=1
    a = analyze_spring(100, 10, 1, fps=30, threshold=0.005)
    assert close(a["zeta"], 0.5, 1e-12) and close(a["omega0"], 10, 1e-12)
    assert close(a["overshoot_pct"], 16.3, 0.1), a
    assert close(a["overshoot_pct"], a["overshoot_pct_formula"], 0.05)
    assert close(a["peak_time_s"], 0.3628, 0.001)
    # compare to Remotion spring() samples @30fps captured with remotion npm package (frame: value)
    remotion = {5: 0.696, 10: 1.155, 15: 1.075, 20: 0.979, 30: 1.002, 45: 0.999}
    for fr, v in remotion.items():
        assert close(spring_position(fr / 30, 100, 10, 1), v, 0.0035), (fr, spring_position(fr / 30), v)
    remo_snappy = {5: 0.830, 10: 1.042}; remo_bouncy = {5: 0.754, 10: 1.253}; remo_heavy = {10: 0.827, 20: 1.095}
    for fr, v in remo_snappy.items(): assert close(spring_position(fr / 30, 200, 20, 1), v, 0.0035)
    for fr, v in remo_bouncy.items(): assert close(spring_position(fr / 30, 100, 8, 1), v, 0.0035)
    for fr, v in remo_heavy.items(): assert close(spring_position(fr / 30, 80, 15, 2), v, 0.0035)
    # Remotion measureSpring default (threshold 0.005) said 28 frames @30fps
    assert abs(a["settle_frames"] - 28) <= 1, a["settle_frames"]
    # 6. closed form vs RK4 for under/critical/over-damped
    for (k, c, m) in [(100, 10, 1), (200, 20, 1), (100, 8, 1), (80, 15, 2), (100, 20, 1), (100, 40, 1)]:
        xs = spring_position_rk4(2.0, k, c, m, dt=1 / 4800)
        for i in range(0, len(xs), 480):
            assert close(xs[i], spring_position(i / 4800, k, c, m), 1e-4), (k, c, m, i)
    # 7. overshoot table
    for z, p in [(0.2, 52.7), (0.4, 25.4), (0.5, 16.3), (0.6, 9.5), (0.7, 4.6), (0.8, 1.5), (0.9, 0.15)]:
        assert close(overshoot_pct_formula(z), p, 0.06), z
    assert close(zeta_from_overshoot(16.3), 0.5, 0.002)
    # 8. design_spring round-trip
    for settle, osp in [(500, 0), (500, 5), (800, 16.3), (1200, 25), (300, 10)]:
        d = design_spring(settle, osp)
        r = analyze_spring(d["stiffness"], d["damping"], d["mass"], fps=60, threshold=0.005)
        assert close(r["settle_ms"], settle, settle * 0.02 + 20), (settle, osp, r["settle_ms"])
        assert close(r["overshoot_pct"], osp, 0.3), (osp, r["overshoot_pct"])
    # 9. Apple conversions (Apple docs example: Spring(duration .5, bounce .3) -> m1, k157.9, c17.6; k100,c10 -> duration .63 bounce .5)
    s = spring_from_duration_bounce(0.5, 0.3)
    assert close(s["stiffness"], 157.9, 0.05) and close(s["damping"], 17.6, 0.05), s
    t = spring_to_apple(100, 10, 1)
    assert close(t["duration"], 0.63, 0.005) and close(t["bounce"], 0.5, 1e-9), t
    ap = spring_from_apple(0.5, 0.8)
    assert close(ap["stiffness"], 157.9, 0.1) and close(ap["damping"], 20.11, 0.05)
    # 10. stagger
    assert stagger(5, each=0.1) == [0, 0.1, 0.2, 0.30000000000000004, 0.4] or all(close(x, y, 1e-9) for x, y in zip(stagger(5, each=0.1), [0, .1, .2, .3, .4]))
    s20 = stagger(20, each=0.1, max_total=0.7)
    assert close(max(s20), 0.7, 1e-9)
    sc = stagger(5, each=0.1, origin="center")
    assert sc[2] == 0 and close(sc[0], 0.2, 1e-9) and close(sc[0], sc[4], 1e-12)
    se = stagger(5, each=0.1, ease=EASINGS["inQuad"])
    assert close(se[-1], 0.4, 1e-9) and se[1] < 0.1
    # 11. misc
    assert frames(0.5, 24) == 12 and close(frames_per_beat(120, 30), 15, 1e-12)
    assert close(shutter_exposure_s(180, 24), 1 / 48, 1e-12)
    assert close(ballistic(200, 0.5)["g"], 6400, 1e-9) and close(ballistic(200, 0.5)["v0"], 1600, 1e-9)
    assert close(hold_seconds(12), 4.5, 1e-9)
    print("motion_math self-test OK")
    print("default spring:", {k: (round(v, 4) if isinstance(v, float) else v) for k, v in a.items()})
    for nm, cfg in {"snappy": (200, 20, 1), "bouncy": (100, 8, 1), "heavy": (80, 15, 2), "gentle": (120, 14, 1)}.items():
        r = analyze_spring(*cfg, fps=30)
        print(f"{nm:7s} zeta={r['zeta']:.3f} os={r['overshoot_pct']:.1f}% settle(0.5%)={r['settle_ms']:.0f}ms/{r['settle_frames']}f@30")
    print("design_spring(500ms, 0%)  :", {k: round(v, 2) for k, v in design_spring(500, 0).items()})
    print("design_spring(600ms, 10%) :", {k: round(v, 2) for k, v in design_spring(600, 10).items()})
    print("stagger(6, each=.08, center):", [round(x, 3) for x in stagger(6, 0.08, origin='center')])


if __name__ == "__main__":
    _selftest()
