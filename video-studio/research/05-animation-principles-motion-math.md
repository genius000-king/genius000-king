# 05 — Animation Principles & Motion Mathematics

Knowledge base for an AI-orchestrated, code-driven motion studio (Remotion/React, GSAP, CSS, Canvas/WebGL, Blender Python).
Date: December 2026. Confidence tags: **[V]** verified by running code or fetching primary docs in this research session; **[H]** high (well-established, multiple sources / derivable); **[M]** medium (convention or recollection of a spec; check before relying); **[L]** low / heuristic.

---

## 1. TL;DR — Operating Rules

1. **Nothing moves linearly.** Default to a strong ease-out for entrances (`cubic-bezier(0.16,1,0.3,1)` ≈ expo-out, or `(0.22,1,0.36,1)` quint-out), ease-in for exits (`(0.7,0,0.84,0)` / `(0.5,0,0.75,0)`), and symmetric-ish ease-in-out for on-screen A→B moves (`(0.65,0,0.35,1)`). Linear only for: constant-speed scrolls/tickers, opacity cross-fades, rotation loops, color/blur ramps.
2. **Think in speed, not value.** An ease is the *speed graph*. Entrance = high initial speed decaying to 0 (the eye lands softly). Exit = speed starts at 0 and ends high (element leaves "at speed"). Judge curves by their velocity profile, not their shape in the value plane.
3. **Durations (at any fps, in ms, then convert):** micro-feedback 100–150 ms; small element enter/exit 200–350 ms; large element / panel 350–500 ms; hero/title reveal 600–1000 ms; scene transition 400–800 ms; camera move 1.5–6 s. Exits ≈ 60–75 % of the matching entrance. Frames = ms × fps / 1000.
4. **Springs for "physical" things, Béziers for "designed" things.** Spring (ζ 0.5–0.9) for pops, drops, drags, anything with mass. Bézier for choreographed layouts, wipes, camera. Never stack a bounce on every element — one bouncy hero, everything else ζ≥0.8 or ease-out.
5. **Volume-preserving squash/stretch:** 2D `sx·sy = 1` → `sx = 1/sy`. 3D: `sx = sz = 1/√sy`. Subtle UI: sy ∈ [0.92, 1.08]; playful: [0.7, 1.35]. Scale about the contact point, not the centre.
6. **Anticipation + overshoot + settle** is the 3-beat grammar of appeal: anticipation 3–6 frames @24 fps (125–250 ms) moving 8–20 % of the main travel the opposite way; overshoot 4–15 % (UI) / 15–30 % (playful); settle ≈ 2–3× the attack time.
7. **Stagger, don't synchronise.** Cascade items 40–100 ms apart (2–4 frames @30), cap the *total* cascade ≤ ~700 ms (compress the per-item delay as n grows), lead with the most important element, and let items overlap (each item's duration ≥ 3× its delay).
8. **Hierarchy of motion:** one primary mover per beat, secondary 30–60 % amplitude/delay-offset, tertiary ambient (< 10 % amplitude, slow). If everything moves at the same intensity, nothing is read.
9. **Reading time rules text holds.** Hold = `max(1.0 s, 0.33 s × words)` after the reveal has *completed* (≈3 words/s) for headline text; 17–20 chars/s for captions; add 0.4 s for unfamiliar jargon / numbers. Never animate text out while it is still being read.
10. **Shutter 180°** → exposure = 1/(2·fps). Add motion blur (Remotion `<CameraMotionBlur shutterAngle={180} samples={8–10}>`) for anything moving > ~ 1.5 % of frame width per frame; skip it for stepped/anime/"on twos" looks and for sharp UI-style graphics at 60 fps.
11. **Organic = low-frequency noise.** Handheld camera: 0.4–1.5 Hz dominant, 1–4 px position, 0.1–0.4° roll at 1080p, 2–3 octaves. Anything with a dominant band > ~ 6 Hz reads as electrical jitter, unless intentionally "boil" at 8–12 Hz stepped.
12. **Camera scale moves are exponential, not linear:** `s(t) = s0·(s1/s0)^(t/T)`. Cinematic slow push-in ≈ 0.5–1.5 % per second (e.g. 1.00→1.06 over 6 s with ease-in-out), parallax shift ∝ 1/depth.
13. **Always `extrapolate: clamp`** in `interpolate` and measure springs (`measureSpring`) — never guess when a spring ends.
14. **Frame-accurate music sync:** frames per beat = `fps·60/BPM`. Put the *impact* (peak velocity or arrival) on the beat, i.e. start the move ~ (arrival-time − attack-time) earlier, not the beginning on the beat.
15. **Verify visually:** render stills at frames {0, 25 %, 50 %, 75 %, end} and a sampled velocity plot; check for pops (discontinuities in value or velocity at keyframe joins).

---

## 2. The 12 Principles → Motion-Design Rules with Numbers

Source: Thomas & Johnston, *The Illusion of Life* (1981); Williams, *The Animator's Survival Kit*; Lasseter, "Principles of Traditional Animation Applied to 3D Computer Animation" (SIGGRAPH '87) [H]. Numbers below are practitioner translations [M–H]; ranges not point values.

### 2.1 Squash & Stretch
- Purpose: convey mass/elasticity, absorb velocity, give an eye-trail.
- **Volume invariant:** 2D area `sx·sy = 1`. Parametrise by one scalar `s` (stretch along motion): `sy = s`, `sx = 1/s`. For 3D rigs: `sx = sz = 1/√s`.
- Drive `s` from speed: `s = 1 + k·(|v|/v_max)` with `k ≈ 0.15–0.35` for stretch in flight; at contact `s = 1 − k_sq·(impact)` with `k_sq ≈ 0.15–0.4`. Return to 1 by spring (ζ≈0.5, ~3–6 frames @24 to first return).
- Pivot: transform-origin at the contact point (ball bottom), not the centre, otherwise the ball sinks into / floats off the floor.
- Rigid objects (cars, text blocks): use ≤ 3–5 % stretch or use only a skew/overshoot; logos: ≤ 8 %.
- Typography: per-glyph squash 0.9–1.1 on pop-in; never exceed 1.2 or the type loses legibility/brand integrity.
- Code: `transform: scale(${1/s}, ${s})` with `transform-origin: 50% 100%`.

### 2.2 Anticipation
- A small counter-movement before the main action; primes the eye; its size is proportional to the force of the action.
- Frames @24: tiny UI 2–3; normal 4–6; big (jump, swing) 8–12 [M]. In ms: 80–250 ms. At 30 fps: 3–7 frames. At 60 fps: 6–15.
- Amplitude: 8–20 % of the main travel in the opposite direction (UI: 5–10 %, e.g. button press-down scale 0.96–0.98 before release).
- Ease: anticipation ease-out into the pose, then main action starts with an ease-in-ish snap (use `Easing.back` as a single-curve shortcut: `back(1.5–2.5)` ease-in gives dip then launch).
- Skip anticipation for: reactions to impacts, ultra-fast "snap" transitions, exits (exits get *less* anticipation).

### 2.3 Staging
- One clear idea per shot. Silhouette/contrast first; motion draws the eye — the *only moving thing* wins. Rule: when an element enters, freeze or dim other motion (reduce ambient to < 20 %).
- Composition: rule-of-thirds anchors, leave lead room in the direction of motion (≈ 10–15 % of frame width), text safe area 90 % (title-safe 80 %).
- Motion direction carries meaning: left→right = progress/forward; up = positive/enter-from-below for reveals (rising 20–60 px is enough); down = settling/negative.
- Reveal order = read order = importance order.

### 2.4 Straight-Ahead vs Pose-to-Pose
- Pose-to-pose = keyframes with eases (planned, controllable — default in code). Straight-ahead = frame-by-frame simulation (springs, particles, noise, verlet chains, flocking), unplanned, organic.
- Hybrid rule for code: key the *primary* action pose-to-pose; produce secondary action (hair, antennae, cloth, text tails, trailing ribbons) **straight-ahead by simulation** (a spring or low-pass chasing the primary).
- In Remotion (stateless per frame) straight-ahead sims must be *deterministic closed forms* (analytic spring, noise(t)) or pre-integrated up to the current frame (loop 0..frame). Never use `Math.random()` — use seeded `random('seed')` from `remotion`.

### 2.5 Follow-Through & Overlapping Action
- Parts keep moving after the body stops; parts move at different rates. Heavy/loose parts lag, then overshoot.
- **Offset rule:** child segment lags parent by 2–4 frames @24 (80–170 ms), increasing by ~1–2 frames per segment down a chain (hair, tail, tentacle, text lines).
- **Low-pass formulation:** `child(t) = child(t−1) + α(parent(t) − child(t−1))`, `α = 1 − e^{−dt/τ}`, τ = 2–4 frames. Spring formulation: child chases parent with ζ 0.4–0.6 (overshoot = follow-through).
- Settling: follow-through decays in 2–3 oscillations; amplitude 10–25 % of the move for drag items.
- Text/layout: lines of a paragraph offset by 3–5 frames @30 each; background plate follows the foreground by 2–4 frames.

### 2.6 Slow In & Slow Out (Ease)
- More drawings near the extremes, fewer in the middle. See §3 for math. Default entrance: strong ease-out; exit: ease-in; A→B: ease-in-out asymmetric (ease-out heavier).
- Bias: *humans decelerate more gently than they accelerate*; accelerations ≈ 35 % of the curve, decelerations ≈ 65 %. This is why AE "33 %→80 %" or `(0.4,0,0.2,1)`-style Material curves (short ease-in, long ease-out) feel better than symmetric sine.

### 2.7 Arcs
- Natural limbs and thrown masses move on arcs. Straight lines read mechanical (use deliberately for UI, robots, camera slides).
- Code recipes: (a) path = quadratic/cubic Bézier with control point offset 10–25 % of chord length perpendicular to travel; (b) different eases on x and y (x: `inOut(quad)`, y: `out(cubic)`) yields arcs for free; (c) rotate around a distant pivot (`transform-origin` off-element) rather than translating.
- Ballistic: `y(t) = y0 + v0 t − ½ g t²`, `x(t) = x0 + vx t`. For frame-art gravity pick g so that a hop of height h lasts T: `g = 8h/T²`, `v0 = 4h/T`. (E.g., h = 200 px, T = 0.5 s → g = 6400 px/s²; v0 = 1600 px/s.)
- Arcs for camera: orbit (circular) beats pan+tilt for hero product shots.

### 2.8 Secondary Action
- Supports, never competes. Amplitude ≤ 30–50 % of primary, begins ≥ 3–6 frames after primary peaks, ends before primary settles or at the same time. Examples: dust puff on landing, glow pulse on a button after click, underline draw after a title lands, particle sparks.

### 2.9 Timing (and Spacing)
- **Timing** = number of frames; **spacing** = distribution of positions across those frames (the ease). Timing charts: mark keys "1" and "12" with the in-between ratios.
- Fewer frames = faster/lighter/snappier; more = heavier/slower/weightier. Mass cue: halve the duration to make an object feel half as heavy (all else equal).
- Spacing chart for ease-out over 8 frames, easeOutCubic: progress at n/8 → `1−(1−n/8)³` = 0.330, 0.578, 0.759, 0.875, 0.943, 0.979, 0.996, 1.0 — note first step covers 33 % (hard attack), last step 0.4 %.
- Odd-frame timing rules: avoid holding exactly 12 frames @24 (1/2 s) for everything — vary by ±1–3 frames to avoid metronomic feel, except where synced to music.

### 2.10 Exaggeration
- Push pose/timing 120–150 % beyond realistic to read at small sizes; keep consistent across the piece. Numeric scale:
  - Corporate/UI: overshoot 3–8 %, squash ±5 %, anticipation 5–10 %.
  - Product/explainer: overshoot 8–15 %, squash ±10–15 %.
  - Playful/kids/game: overshoot 15–30 %, squash ±20–35 %, anticipation 15–25 %.
  - Cartoon extreme: stretch up to 150–200 % for 1–2 frames (smear).
- Choose a **level once per project** and put it in tokens (§5).

### 2.11 Solid Drawing → Solid Design
- Volume, weight, balance in 3D → in motion graphics: consistent light direction, perspective vanishing points, consistent shadows/offsets (shadow distance ∝ height), consistent line weights, and baseline/centre-of-mass logic (type blocks should look weighted: motion origin at visual mass centre).
- Avoid "twins" (mirror-symmetrical simultaneous motion) → offset left/right by 2–3 frames and vary amplitude 5–10 %.
- 3D: use real perspective camera (FOV 35–50 mm-equivalent for products; 24–28 mm for wide environments) rather than fake scale.

### 2.12 Appeal
- Clear silhouette, readable at thumbnail size, consistent shape language (round = friendly, angular = tension). In motion: smooth, controlled easing, intentional asymmetry, motion that reveals character. Appeal ≠ cuteness — it is *clarity + charisma*. Test: freeze 5 random frames; each should look intentional (no accidental overlaps, tangents, cropped limbs).

### 2.13 Extras (Williams / pro practice)
- **Moving holds:** when a pose holds > 6–8 frames @24, add 1–3 % drift (scale 1.00→1.02, or 2–6 px translation) with ease-out so the frame is never dead. For camera "life" on stills: Ken Burns (§9).
- **Smears/multiples:** for movement faster than ~ 1 object-length per frame use stretch (smear) frames or multiples (§8).
- **Offsetting arcs / "breaking joints"**, **drag**, **weight** (heavier = longer anticipation, slower acceleration, smaller overshoot, quicker settling) — formulas in §4.
- **Timing hierarchy:** hits on odd frames within a beat feel snappy; avoid holding two things landing on the same frame unless intentionally synced "slam".

---

## 3. Easing — The Mathematics

### 3.1 Cubic Bézier (CSS / AE / Remotion `Easing.bezier`)
Control points `P0=(0,0)`, `P1=(x1,y1)`, `P2=(x2,y2)`, `P3=(1,1)`, parameter `u ∈ [0,1]`:

```
x(u) = 3(1−u)² u · x1 + 3(1−u) u² · x2 + u³
y(u) = 3(1−u)² u · y1 + 3(1−u) u² · y2 + u³
```
Easing function `f(t) = y(u*)` where `u*` solves `x(u*) = t`. `x1,x2 ∈ [0,1]` (so x is monotone, a function of u); `y1,y2` can leave [0,1] → overshoot/anticipation.
Solving: Newton–Raphson on `x(u) − t` with `x'(u) = 3(1−u)²x1 + 6(1−u)u(x2−x1) + 3u²(1−x2)`, ~4–8 iterations, bisection fallback if `x'(u) < 1e-6` (this is what WebKit/Remotion use).
Speed: `f'(t) = (dy/du)/(dx/du)`. Initial slope = `y1/x1`; final slope = `(1−y2)/(1−x2)`. Hence `cubic-bezier(0.16,1,0.3,1)` starts with slope 6.25× average speed and ends with slope 0.

### 3.2 CSS Bézier ↔ After Effects / Blender graph editor
For a segment between keyframes A (t_A, v_A) and B (t_B, v_B): `T = t_B − t_A`, `Δ = v_B − v_A`.

| CSS | AE Temporal Ease |
|---|---|
| `x1` | **Outgoing influence of A** = `x1 × 100 %` |
| `y1/x1` | **Outgoing speed of A** = `(y1/x1)·Δ/T` units/sec (sign follows Δ) |
| `1 − x2` | **Incoming influence of B** = `(1−x2) × 100 %` |
| `(1−y2)/(1−x2)` | **Incoming speed of B** = `((1−y2)/(1−x2))·Δ/T` |

Worked examples [H, derived]:
- AE "Easy Ease" = speed 0, influence 33.33 % both sides = `cubic-bezier(0.333,0,0.667,1)` (close to CSS `ease-in-out` `(0.42,0,0.58,1)` at 42 %).
- `(0.65,0,0.35,1)` = speed 0, influence 65 % in & out (easeInOutCubic-like, "strong" ease-in-out).
- `(0.16,1,0.3,1)` (expo-out feel): out-influence 16 %, out-speed = (1/0.16)·Δ/T = 6.25·Δ/T; in-influence 70 %, in-speed 0. Practical AE recipe: set outgoing influence ~16 %, speed ≈ 6× average; incoming influence 70 %, speed 0. (Equivalently "Easy Ease In 80 %" is the common shorthand for strong ease.)
- Motion designer default asymmetric ease-in-out: out-influence 33 % / in-influence 80 % ≡ `cubic-bezier(0.33,0,0.2,1)` — short, gentle takeoff; long soft landing.
- Blender: handles in (frame, value) space: `handle_right = (t_A + x1·T, v_A + y1·Δ)`, `handle_left(B) = (t_A + x2·T, v_A + y2·Δ)`, handle types `FREE` (see §10.2).
- Caveat: AE speed/influence applies to a single property dimension; for spatial properties (position) there's separate *spatial* path interpolation. Use "separate dimensions" for per-axis eases.

### 3.3 Named Curves — exact CSS cubic-bezier values (easings.net) [H]

| Name | cubic-bezier | Feel / use |
|---|---|---|
| linear | (0,0,1,1) | mechanical; tickers, loops |
| easeInSine | (0.12,0,0.39,0) | barely perceptible start; gentle exits |
| easeOutSine | (0.61,1,0.88,1) | soft; subtle fades/moves |
| easeInOutSine | (0.37,0,0.63,1) | breathing, ambient loops |
| easeInQuad | (0.11,0,0.5,0) | |
| easeOutQuad | (0.5,1,0.89,1) | default "natural" mild |
| easeInOutQuad | (0.45,0,0.55,1) | |
| easeInCubic | (0.32,0,0.67,0) | standard exit |
| easeOutCubic | (0.33,1,0.68,1) | standard entrance |
| easeInOutCubic | (0.65,0,0.35,1) | confident A→B; the "motion designer default" |
| easeInQuart | (0.5,0,0.75,0) | |
| easeOutQuart | (0.25,1,0.5,1) | punchy, decisive |
| easeInOutQuart | (0.76,0,0.24,1) | dramatic |
| easeInQuint | (0.64,0,0.78,0) | |
| easeOutQuint | (0.22,1,0.36,1) | very snappy-then-glide; premium UI |
| easeInOutQuint | (0.83,0,0.17,1) | |
| easeInExpo | (0.7,0,0.84,0) | late-accelerating exit |
| easeOutExpo | (0.16,1,0.3,1) | hero entrances, "whoosh and land" |
| easeInOutExpo | (0.87,0,0.13,1) | scene wipes, extreme |
| easeInCirc | (0.55,0,1,0.45) | |
| easeOutCirc | (0,0.55,0.45,1) | |
| easeInOutCirc | (0.85,0,0.15,1) | |
| easeInBack | (0.36,0,0.66,−0.56) | anticipation dip 10 % then launch (c1=1.70158) |
| easeOutBack | (0.34,1.56,0.64,1) | overshoot ≈ 10 % then settle |
| easeInOutBack | (0.68,−0.6,0.32,1.6) | both |

Design-system curves [M — verify against current specs before shipping]:
- Material 2: standard `(0.4,0,0.2,1)`, decelerate `(0,0,0.2,1)`, accelerate `(0.4,0,1,1)`.
- Material 3 (CSS tokens): standard `(0.2,0,0,1)`, standard-decelerate `(0,0,0,1)`, standard-accelerate `(0.3,0,1,1)`, emphasized-decelerate `(0.05,0.7,0.1,1)`, emphasized-accelerate `(0.3,0,0.8,0.15)` (emphasized itself is a path curve approximated by `(0.2,0,0,1)`).
- Apple: UIKit "easeInOut" ≈ `(0.42,0,0.58,1)`; modern iOS prefers springs (§4).
- Note: the fetch of the M3 page did not return token tables during this research; values above are from memory of the published tokens → treat [M].

### 3.4 Closed-form polynomial/trig/exp/back/elastic/bounce (Penner), t ∈ [0,1]
```
easeInPow(n):   t^n
easeOutPow(n):  1 − (1−t)^n
easeInOutPow(n): t<½ ? 2^(n−1) t^n : 1 − (−2t+2)^n / 2
sineIn: 1 − cos(πt/2)         sineOut: sin(πt/2)         sineInOut: −(cos(πt)−1)/2
expoIn: t==0 ? 0 : 2^(10t−10)   expoOut: t==1 ? 1 : 1 − 2^(−10t)
circIn: 1 − √(1−t²)           circOut: √(1−(t−1)²)
backIn(s=1.70158):  (s+1)t³ − s t²
backOut:            1 + (s+1)(t−1)³ + s(t−1)²      peak overshoot ≈ 10.0 % for s=1.70158
elasticOut(c4=2π/3): t∈{0,1}? t : 2^(−10t) sin((10t − 0.75)·c4) + 1
elasticIn : −2^(10t−10) sin((10t − 10.75)·c4)
bounceOut: n1=7.5625, d1=2.75:
   t<1/d1: n1 t²
   t<2/d1: n1 (t−=1.5/d1) t + 0.75
   t<2.5/d1: n1 (t−=2.25/d1) t + 0.9375
   else: n1 (t−=2.625/d1) t + 0.984375
```
Back overshoot `max = (s)`-dependent: for backOut with s=1.70158 peak ≈ 1.1; with s=2.5 ≈ 1.17 [H]. Remotion: `Easing.back(s)`, `Easing.elastic(bounciness)`, `Easing.bounce`, `Easing.poly(n)`, `Easing.sin`, `Easing.exp`, `Easing.circle`, `Easing.bezier`, modifiers `Easing.in/out/inOut`.
Note: elastic/bounce are 90s cartoon-y; rarely right for premium motion — prefer springs with tuned ζ.

### 3.5 Speed graph vs value graph — reading them
- Value graph: steep = fast. Speed graph (derivative) = the feel. For polynomial easeInOut of order n the peak speed at t=½ is `n×` the average speed (quad 2×, cubic 3×, quart 4×) [H, derivable: d/dt of 2^(n−1)t^n at ½ = n]. Minimum-jerk peaks at 1.875×.
- easeOutExpo/(0.16,1,0.3,1) initial slope 6.25×; easeOutQuint initial 5×; easeOutCubic 3×; easeOutQuad 2×. Higher = punchier arrival.
- Overshoot easing: value >1 region; speed crosses zero at the apex — visible as a micro-pause; keep apex dwell short (< 4 frames).
- Continuity: when chaining segments, match outgoing speed of segment N to incoming speed of N+1 (C¹ continuity) or you get a visible "hitch" at the join. In AE: use continuous Bézier; in code: prefer one spring or one `interpolate` with multi-stop input range plus a *single* shared easing over the whole range, rather than per-segment easings that each end at zero speed (stop-and-go).

### 3.6 Which curve when (rules)
| Situation | Curve | Duration |
|---|---|---|
| Element enters screen | out: expo/quint/(0.22,1,0.36,1) | 400–700 ms |
| Element leaves screen | in: (0.5,0,0.75,0) or (0.7,0,0.84,0) | 250–400 ms |
| On-screen reposition | inOut `(0.65,0,0.35,1)` or `(0.33,0,0.2,1)` | 300–600 ms |
| Fade only | linear or easeOutSine | 150–300 ms |
| Hover/press | easeOutCubic | 100–200 ms |
| Scale pop | spring ζ 0.5–0.7 | 300–500 ms |
| Loop/breathe | easeInOutSine | 1.5–4 s |
| Camera move | inOut quad/cubic (soft) | 2–6 s |
| Wipe/transition | inOut quart/expo | 400–800 ms |

---

## 4. Spring Physics

### 4.1 Equation
Damped harmonic oscillator for displacement `x` from target: `m x'' + c x' + k x = 0`.
- Natural frequency `ω0 = √(k/m)` (rad/s); `f0 = ω0/2π`.
- Damping ratio `ζ = c / (2√(k m))`.
- Critical damping `c_crit = 2√(km)`.
Solutions with `x(0)=−1` (unit step from 0 to 1: position `p = 1 + x`), `x'(0)=v0`:
- **Underdamped (ζ<1):** `ωd = ω0√(1−ζ²)`; `p(t) = 1 − e^{−ζω0 t}[cos ωd t + ((ζω0 − v0)/ωd) sin ωd t]` (v0 = initial velocity toward target in unit/s).
- **Critical (ζ=1):** `p(t) = 1 − e^{−ω0 t}(1 + (ω0 − v0) t)`.
- **Overdamped (ζ>1):** `s± = −ω0(ζ ∓ √(ζ²−1))`; sum of two decaying exponentials; slow pole `ω0(ζ−√(ζ²−1))` dominates.

Derived metrics (underdamped) [H]:
- **Overshoot** `M_p = exp(−πζ/√(1−ζ²))` → ζ=0.2: 52.7 %; 0.3: 37.2 %; 0.4: 25.4 %; 0.5: 16.3 %; 0.6: 9.5 %; 0.7: 4.6 %; 0.8: 1.5 %; 0.9: 0.15 %.
- **Peak time** `t_p = π/ωd`.
- **Settling time** (2 %): `≈ 4/(ζω0)`; to ε: `≈ ln(1/(ε√(1−ζ²)))/(ζω0)`.
- Critically damped is the fastest non-overshooting; ζ ∈ [0.7, 1] gives fastest settle within ~5 % overshoot.
- Zero overshoot with fastest arrival: ζ = 1. Overdamped is slower, not "smoother-faster".
- Stiffness controls speed (`ω0∝√k`), damping controls bounce, mass scales time by √m (heavier = slower, same ζ if c scaled).

### 4.2 Remotion `spring()` — verified behaviour [V]
Defaults: `mass 1, damping 10, stiffness 100, overshootClamping false` (docs). `durationInFrames` stretches the curve to end exactly then (`durationRestThreshold`, e.g. 0.001 → reaches 99.9 % at that frame); `measureSpring({fps, config, threshold})` returns frames to rest (default threshold 0.005).

I ran `spring()` and `measureSpring()` from the `remotion` npm package @30 fps (frames 0,5,10,15,20,30,45,60):

| Config | values | measureSpring (frames @30) | ζ | ω0 | physics overshoot |
|---|---|---|---|---|---|
| default {} (k100,c10,m1) | 0, .696, 1.155, 1.075, .979, 1.002, .999, 1 | 28 | 0.50 | 10.0 | 16.3 % |
| smooth {damping:200} | 0, .496, .845, .960, .990, 1, 1, 1 | 23 | 10 (overdamped) | 10 | 0 |
| snappy {damping:20, stiffness:200} | 0, .830, 1.042, 1.005, .998, 1... | 15 | 0.71 | 14.1 | 4.3 % |
| bouncy {damping:8} | 0, .754, 1.253, 1.076, .937, 1.016, .998, 1 | 36 | 0.40 | 10 | 25.3 % |
| heavy {damping:15, stiffness:80, mass:2} | 0, .350, .827, 1.064, 1.095, 1.007, .997, 1 | 44 | 0.59 | 6.3 | 9.9 % |

**Surprise:** for underdamped configs Remotion matches the textbook solution (my RK integration: default 16.3 %, snappy 4.3 %, bouncy 25.3 %, heavy 9.9 %; Remotion samples 1.155/1.042/1.253/1.095 at 30 fps frames, consistent). But for heavy overdamping (`damping:200`, ζ=10) the textbook slow pole (0.5 s⁻¹) would take ~9 s to settle (1 % at 9.2 s); **Remotion's smooth config settles in 0.77 s** (23 frames) — its overdamped branch is not the textbook solution. So: treat Remotion overdamped springs as "an ease-out with time constant ≈ 0.14 s at damping 200", and always `measureSpring`. Don't port overdamped configs to other libraries (Framer/Apple) expecting identical results.

Remotion preset recipes (feel):
- **Smooth / no bounce:** `{damping:200}` — 0.75 s ease-out; text, backgrounds, camera.
- **Snappy (UI, minimal bounce):** `{damping:20, stiffness:200}` — 0.5 s, 4 % overshoot.
- **Default pop:** `{}` — 16 % overshoot, ~0.9 s.
- **Bouncy / playful:** `{damping:8}` — 25 % overshoot, 1.2 s.
- **Heavy / weighty:** `{damping:15, stiffness:80, mass:2}` — slow rise, 10 % overshoot, 1.5 s.
- **Gentle:** `{damping:14, stiffness:120}` — 7 % overshoot, 0.6 s (react-spring "gentle").
- **Stiff-no-bounce:** `{damping:30, stiffness:300}` — ζ 0.87, 0.3 s to 1 %.
Typical agent use: `const p = spring({frame: frame - delay, fps, config})`, then `interpolate(p, [0,1], [from,to])` (values >1 overshoot naturally). For length control use `durationInFrames`; note it rescales time, so it changes the effective frequency (feel).

### 4.3 Conversions between systems
Mass m=1 unless stated; all physics identical for underdamped.
- Framer Motion / Remotion: `stiffness k, damping c, mass m` → `ω0=√(k/m)`, `ζ = c/(2√(km))`. Framer defaults: stiffness 100, damping 10, mass 1 (same as Remotion defaults) [H]. Framer also has `visualDuration + bounce` (perceptual): `ζ ≈ 1 − bounce` [M].
- Apple SwiftUI `.spring(response:, dampingFraction:)`: `response = 2π/ω0` (period of the undamped oscillation), `dampingFraction = ζ`. So **`stiffness = (2π/response)²·m`, `damping = 4π·ζ·m/response`** [H].
  - Example: response 0.5, ζ 0.8 → ω0=12.57, k=157.9, c=20.1 (m=1).
- Apple `.spring(duration:, bounce:)` (iOS 17+): `bounce ≥ 0: ζ = 1 − bounce`; `bounce < 0: ζ = 1/(1+bounce)`; `duration` ≈ response [M]. Presets: `.smooth` bounce 0, `.snappy` ≈ 0.15, `.bouncy` ≈ 0.3, default duration 0.5 [M].
- Inverse: given ζ and wanted time-to-peak `t_p`: `ω0 = π/(t_p√(1−ζ²))`, `k = mω0²`, `c = 2ζmω0`.
- Given desired settle time T₂ % and ζ<1: `ω0 ≈ 4/(ζ T₂)`.
- react-spring configs (tension=k, friction=c, mass=1) [H]: default 170/26 (ζ 0.997, critical), gentle 120/14 (ζ 0.64), wobbly 180/12 (ζ 0.45), stiff 210/20 (ζ 0.69), slow 280/60 (ζ 1.79), molasses 280/120 (ζ 3.6).
- Frame counts: `settle_frames ≈ fps · 4/(ζω0)` for 2 %.

### 4.4 Choosing ζ and ω0 — rules
| ζ | Overshoot | Feel | Use |
|---|---|---|---|
| 1.0 | 0 % | smooth, mechanical-premium | camera, backgrounds, text blocks |
| 0.85–0.95 | 0.1–0.6 % | snappy, "iOS" | UI, cards |
| 0.7 | 4.6 % | lively but professional | default pop |
| 0.5 | 16 % | bouncy | icons, badges, stickers |
| 0.3 | 37 % | jelly/boing | playful accents, once |
| <0.2 | >50 % | wobbly, long ring | gags |
Speed: f0 1.5–3 Hz (ω0 10–19) for UI-scale; ≥4 Hz reads as twitchy; ≤1 Hz as heavy/drifty.
Interrupt-safe / velocity-continuous: springs preserve velocity when retargeted (implement state `(x,v)` and integrate); Béziers can't — use springs for interactive or retargeted motion.

### 4.5 Closed-form code (stateless, safe for Remotion)
```ts
export function springAnalytic(t: number, omega0: number, zeta: number, v0 = 0): number {
  // returns progress 0→1 (unit step), t in seconds
  if (t <= 0) return 0;
  if (zeta < 1) {
    const wd = omega0 * Math.sqrt(1 - zeta * zeta);
    const e = Math.exp(-zeta * omega0 * t);
    return 1 - e * (Math.cos(wd * t) + ((zeta * omega0 - v0) / wd) * Math.sin(wd * t));
  }
  if (zeta === 1) return 1 - Math.exp(-omega0 * t) * (1 + (omega0 - v0) * t);
  const r = Math.sqrt(zeta * zeta - 1);
  const s1 = -omega0 * (zeta - r), s2 = -omega0 * (zeta + r);
  // x = p-1: x(0) = -1, x'(0) = v0  =>  c1 = (v0 + s2)/(s1 - s2), c2 = -1 - c1
  const c1 = (v0 + s2) / (s1 - s2), c2 = -1 - c1;
  return 1 + c1 * Math.exp(s1 * t) + c2 * Math.exp(s2 * t);
}
```
(This is the textbook solution. Remotion's own overdamped branch differs (see §4.2); for a "smooth" no-bounce feel in non-Remotion code prefer ζ=1 or a Bézier such as `(0.16,1,0.3,1)`.)

### 4.6 Weight, mass & drag in motion terms
- Heavier ⇒ larger anticipation, slower initial acceleration (ease-in longer), smaller/no overshoot (higher ζ), slower settle; lighter ⇒ opposite.
- Drag/follow: `ω0_child = ω0_parent·0.6–0.9`, ζ_child 0.4–0.6; chain n links: `ω0_i = ω0·0.85^i`.

---

## 5. Timing Tables

Conversion: `frames = round(ms·fps/1000)`. Prefer integer frames; at 24 fps 1 frame = 41.7 ms, 30 → 33.3, 60 → 16.7.

### 5.1 Core durations (ms → frames)
| ms | @24 | @25 | @30 | @60 |
|---|---|---|---|---|
| 50 | 1 | 1 | 2 | 3 |
| 100 | 2 | 3 | 3 | 6 |
| 150 | 4 | 4 | 5 | 9 |
| 200 | 5 | 5 | 6 | 12 |
| 250 | 6 | 6 | 8 | 15 |
| 300 | 7 | 8 | 9 | 18 |
| 400 | 10 | 10 | 12 | 24 |
| 500 | 12 | 13 | 15 | 30 |
| 600 | 14 | 15 | 18 | 36 |
| 800 | 19 | 20 | 24 | 48 |
| 1000 | 24 | 25 | 30 | 60 |
| 1500 | 36 | 38 | 45 | 90 |
| 2000 | 48 | 50 | 60 | 120 |

### 5.2 Recommended durations by element
| Element | ms | frames @30 | Notes |
|---|---|---|---|
| Hover/press feedback | 80–150 | 3–5 | Material/Apple micro |
| Icon/badge pop (spring) | 300–500 | 9–15 | ζ 0.5–0.7 |
| Small element enter (fade+8–24 px slide) | 250–400 | 8–12 | easeOutCubic/quint |
| Small element exit | 150–250 | 5–8 | exit ≈ 60–70 % of enter |
| Card/panel enter | 350–500 | 11–15 | |
| Hero title reveal | 600–1000 | 18–30 | expo/quint-out |
| Emphasis pop (scale 1→1.08→1) | 250–400 | 8–12 | |
| Underline/line draw | 400–800 | 12–24 | easeInOut |
| Counter roll-up (numbers) | 800–1500 | 24–45 | easeOutExpo/quart |
| Scene transition (wipe/push) | 400–800 | 12–24 | inOut quart/expo |
| Cross-dissolve | 500–1000 | 15–30 | linear / sine |
| Camera push-in (slow) | 3–8 s | 90–240 | 0.5–1.5 %/s scale |
| Camera pan/orbit move | 1.5–4 s | 45–120 | inOut quad/cubic |
| Dolly-in "reveal" | 1–2 s | 30–60 | expo-out |
| Loop breathe | 2–4 s | 60–120 | sine inOut |

Material 3 duration tokens [M]: short1 50, short2 100, short3 150, short4 200; medium1 250, 2 300, 3 350, 4 400; long1 450, 2 500, 3 550, 4 600; extra-long 700–1000 ms. Rule of thumb: duration grows with travel distance and element size — `ms ≈ 150 + 0.25·√(distance_px)·…` (rough: small 24 px travel 200 ms; 400 px 350–450 ms; full-screen 500–700 ms) [M].

### 5.3 Text reveal
- **Per-character:** stagger 20–40 ms (1 frame @30 ≈ 33 ms; 1–2 frames @60). Total ≤ 0.8–1.2 s (≤ ~30 chars at 30 ms). For longer strings, reveal per word.
- **Per-word:** 60–120 ms stagger (2–4 frames @30); each word 300–450 ms fade+rise 12–24 px, easeOutCubic/quint, with 4–8 px of blur-to-sharp optional.
- **Per-line:** 100–200 ms stagger (3–6 frames @30).
- **Typewriter:** 12–20 chars/s for narrative feel; 30–60 chars/s for "code" feel; with 530 ms cursor blink period (~500–600 ms).
- Mask reveal (clip, translateY 100 %→0 inside overflow hidden): 500–700 ms, easeOutQuint, 60–100 ms stagger — currently the most "premium" kinetic type default.
- Overall: the *last word must land ≥ the time needed to read the whole block* — start the hold timer from last arrival.

### 5.4 Reading / hold timing [M–H]
- Silent reading, adults, non-fiction ≈ 238 wpm (Brysbaert 2019 meta-analysis) ≈ 4 words/s; fiction ≈ 260 wpm. On-screen text in video is read *under divided attention*: plan **~2.5–3 words/s** (0.33–0.4 s/word) plus ~0.5 s orientation.
- `hold_s = 0.5 + words/3`. 4-word headline → ~1.8 s; 12-word sentence → 4.5 s; add 20 % for numbers/jargon/non-native audience.
- Captions/subtitles: Netflix English style guide: ≤ 42 chars per line, 2 lines, ≤ 20 chars/s adult (17 children), min duration 5/6 s (20 frames @24), min gap 2 frames [M]. TED/BBC similar (BBC ~160–180 wpm).
- Single huge word/number: 0.8–1.2 s hold is enough ("slam" statement).
- Logo/end card: 2–3 s.
- Minimum perceptible exposure: ≥ 2–3 frames @24 (~100 ms) for any object to register; ≥ 5–6 frames for a *recognisable* symbol; 12+ frames for a word to be read at all.

### 5.5 Beats / BPM sync
`framesPerBeat = fps·60/BPM`; `framesPerBar(4/4) = 4×that`.
| BPM | @24 | @30 | @60 |
|---|---|---|---|
| 90 | 16 | 20 | 40 |
| 100 | 14.4 | 18 | 36 |
| 120 | 12 | 15 | 30 |
| 128 | 11.25 | 14.06 | 28.1 |
| 140 | 10.29 | 12.86 | 25.7 |
- Non-integer frames/beat → compute `beatFrame(n) = Math.round(n·fps·60/BPM)` from the *start*, never accumulate rounded intervals (drift).
- Cut/accent landing at beat time; subdivision: cuts on beats (4n), text reveals on 8th notes (stagger = ½ beat), micro-accents on 16ths (¼ beat).
- Alignment: an ease-out hit "lands" at its end — start the move `attack` earlier such that arrival frame = beat frame. For ease-out with 6-frame travel, start 6 frames before the beat. For sound design: audio transient at the beat; visual impact peak 0–1 frame *before* (visual leads slightly; audio-visual asynchrony tolerance: audio may lead ≤ 45 ms, lag ≤ 125 ms for perceived sync, ITU-R BT.1359 [M]).
- Detect beats offline (librosa `beat_track`) and feed a `beats[]` frame array into the composition.

### 5.6 UI micro-interaction (Material/Apple)
Responses < 100 ms feel instantaneous; 100–300 ms feel like a direct response; 300–1000 ms noticeable transitions (keep with continuity cues); > 1 s needs progress indication (Nielsen 0.1/1/10 s limits [H]). Animations > 500 ms for utility UI feel sluggish; in marketing video, choreography may run 600–1000 ms because the viewer isn't waiting to act.

---

## 6. Stagger & Choreography

### 6.1 Formulas
Linear: `delay_i = i·d`. Total `D = (n−1)d`.
Cap total: `d = min(d_base, D_max/(n−1))` with D_max ≈ 0.5–0.8 s; d_base 3–4 frames @30 (100–130 ms) for ≤ 5 items, 1–2 frames for 10–30 items.
Eased distribution: `delay_i = D·E(i/(n−1))` with E = easeIn (items accelerate: ends bunch up, "crescendo" — use for lists that build) or easeOut (start spread, end bunch — "settling") or easeInOut.
From centre: `delay_i = d·|i − (n−1)/2|`; from edges: `d·((n−1)/2 − |i − (n−1)/2|)`; grid: `delay = d·dist((r,c),(r0,c0))/cellSize` (radial wave) or `d·(r+c)` (diagonal); random: `d·rand_seeded(i)·n` (use seeded).
Overlap: item duration `L ≥ 3d` → at least 3 items in flight at once; if `L < d` they play in sequence (feels like a slow list, no cascade).
Amplitude cascade: scale amplitude by `a_i = a0·0.9^i` or reduce travel for later items so the tail "settles" — follow-through at the group level.
Direction: stagger from the element nearest the motion's origin/previous focus; reading order for text (L→R, top→bottom); reverse stagger for exits (last in, first out, or all at once with shorter durations 60 % of entrance).

### 6.2 Hierarchy
- **Primary** (the message): arrives first or with the strongest curve/largest travel. **Secondary** (supporting copy, icons): +3–6 frames, smaller travel (50 %). **Tertiary** (background, particles, ambient): continuous low-amplitude, no attention-grabbing starts.
- "Lead with the most important element" — break the stagger order if reading order ≠ importance order (hero first, then supports).
- Maximum simultaneous *new* moving groups: 2–3 (Miller-style attention budget); more must be merged into a single group with stagger.
- Anchor with a hold: after a cascade, hold still ≥ 0.4–0.6 s before the next cascade/exit.

### 6.3 Overlapping action across scenes (transitions)
- Start the next scene's entrance when the previous exit is at 40–60 % complete (overlap 6–12 frames @30). "Match-move" elements across the cut (position/scale/colour continuity) for seamless transitions.
- Offset layers in a transition: back layer 0 frames, mid +2–3, front +4–6 (parallax feel).

---

## 7. Organic Motion

### 7.1 Noise basics
- Perlin/simplex 1-D `n(t)` ∈ [−1, 1]; multi-octave `fbm(t) = Σ_k gain^k · n(lacunarity^k · f · t)`, gain 0.5, lacunarity 2, 2–3 octaves.
- AE `wiggle(freq, amp, octaves=1, ampMult=0.5, t=time)`: freq in Hz (wiggles/s).
- Remotion: `@remotion/noise` `noise1D?` (use `noise2D(seed, x, y)`/`noise3D`) — use `noise2D('seed', frame*speed, 0)`; map time scale `x = t·f` where t seconds.

### 7.2 Values that read as natural vs jittery
| Use | freq | amplitude (1080p) | octaves | notes |
|---|---|---|---|---|
| Breathing idle scale | 0.2–0.4 Hz | ±0.5–1.5 % | 1 | sine is fine |
| Float/hover (position y) | 0.3–0.6 Hz | ±4–12 px | 1–2 | with ±1° rotation at 0.2 Hz |
| Handheld camera (calm) | 0.4–1.0 Hz | pos ±1–3 px, rot ±0.1–0.25° | 2–3 | add 5–8 Hz octave at 10–20 % amplitude |
| Handheld (documentary, energetic) | 0.8–2 Hz | pos ±3–8 px, rot ±0.3–0.6° | 3 | scale 1.04–1.08 to hide edges |
| Walking/running cam | step freq 1.8–3 Hz | pos y ±6–15 px | — | periodic (2×step) + noise |
| Explosion/impact shake | 8–15 Hz decay | ±20–60 px → 0 | — | `A·e^{−t/τ}`, τ 0.2–0.4 s, 6–12 frames |
| Earthquake rumble | 10–25 Hz | ±3–10 px | 2 | |
| Electrical jitter / glitch | 15–30 Hz | any | — | intentional only |
- **Rule:** perceived "natural" = energy concentrated < 2 Hz with correlated x/y/rotation (different seeds per axis, rotation amplitude ≈ 5–10 % of the pixel amplitude in degrees); jitter = dominant energy > 6–8 Hz or white noise per frame.
- **Smooth noise vs per-frame random:** never `random()` per frame for shake; use band-limited noise.
- Decay envelope for impact shake: `shake(t) = A·exp(−t/τ)·noise(f t)` — peak on impact frame, ~12 frames to damp.
- Deterministic phase: use different seeds for x, y, rotation.

### 7.3 Boil / hand-drawn jitter
- Boil (line wobble in traditional animation): re-seed displacement every 2–3 frames (i.e., on 2s/3s → 12/8 fps at 24), amplitude 0.5–2 px of low-frequency spatial noise (spatial freq ~ 0.01–0.03 cycles/px so strokes wobble, not fray). Use SVG `feTurbulence` baseFrequency 0.01–0.03 + `feDisplacementMap` scale 2–6 with `seed` stepping every 2–3 frames.
- Code: `seed = Math.floor(frame/3)`; displacement = `noise2D('boil'+seed, x*0.02, y*0.02)·amp`.
- Keep boil amplitude ≤ line width/2 for "pencil", up to 1–2× for "scribble" style.

### 7.4 Procedural recipes
- Floating: `y = A sin(2π f t + φ_i)` with φ_i random per element (never in phase), A 4–10 px, f 0.25–0.5 Hz.
- Flicker (light): 2–3 octave noise on opacity ±10–20 %, 6–12 Hz band-limited.
- Wind sway: `θ = θ0 + A·fbm(0.3 t + x/L)` with spatial phase for cloth/grass waves.

---

## 8. Motion Blur & Frame Rates

### 8.1 Shutter math
`exposure_time = (shutter_angle/360)/fps`. 180° @24 fps = 1/48 s = 20.8 ms; 180° @30 = 1/60; 180° @60 = 1/120; 360° @24 = 1/24; 90° @24 = 1/96 (crisp, "Saving Private Ryan" staccato).
Blur streak length (px) = `speed(px/s)·exposure`. Example: object at 1800 px/s, 180° @30 → 30 px streak; @60 → 15 px.
Sample count: spacing between samples should be ≲ 1–2 px to avoid banding (stepping "ghost" copies): `samples ≥ streak_px / 1.5`; 30 px → 20 samples (Remotion default 10 produces ghosting on fast moves → increase, or reduce the angle).
Cost: render time ≈ samples × (one frame). Budget: 8–10 for modest motion, 16–32 for hero frames.

### 8.2 Remotion
- `<CameraMotionBlur shutterAngle={180} samples={10}>` (`@remotion/motion-blur`; defaults 180/10, docs recommend 5–10) wraps absolutely-positioned content; averages renders at sub-frame time offsets [V]. Caveats from docs: destructive to colours (keep samples low as practical), videos inside share the current frame (only transforms/animations sample time). `<Trail layers lagInFrames trailOpacity>` = echo/trail effect, not true blur.
- DIY for CSS/SVG: for a moving element, render k copies at `t + (j/k − ½)·exposure` with opacity 1/k (additive averaging not available in CSS → use `mix-blend-mode: plus-lighter` with opacity 1/k or use Canvas accumulation).
- Directional blur alternative: `filter: blur()` can't be directional → use SVG `feGaussianBlur stdDeviation="sx sy"` with sx = streak/2.4 (σ ≈ length/2.4 approximates box-averaged streak), set direction by rotating a group.

### 8.3 When to use
- Use for: real-camera look, fast pans/whip-pans, spinning objects, big-type slams > ~30 px/frame, 3D renders.
- Avoid for: sharp UI/flat design at 60 fps, text that must remain legible mid-move (blur only on the *fast* portion, ramp shutter with speed), stepped/stylised animation (blur contradicts the look), pixel-art.
- Ramp blur with velocity: `blur_px = k·|v|`, k = exposure fraction → natural fade as the ease decelerates.

### 8.4 Frame rates & stepping
- **24 fps** cinematic default (film; blur at 180° feels filmic); **25** PAL/EU; **30** web/broadcast NTSC, crisper motion graphics; **60** UI, gaming, screen recordings, ultra-smooth; 120 for slow-mo conform. Choose one for the project; animation timing authored in seconds so conversion is exact.
- **On ones:** new drawing every frame (motion graphics at 30/60, fast action; Spider-Verse: camera/FX/fast action on ones). **On twos:** every 2nd frame (12 fps pose rate at 24; classic hand-drawn character default, reads as "animated" and cuts drawing cost 50 %). **On threes:** 8 fps (limited animation/anime for dialogue and slow moves).
- Why stepped looks good: holds give each pose strength and the stagger of timing ("snap") + the brain fills motion; mixing rates (character on twos, camera on ones) = *Spider-Verse* look: *Into the Spider-Verse* animated characters mostly on twos with ones for fast moves [M], while backgrounds/camera stay smooth.
- Code: `const stepped = Math.floor(frame/2)*2` then feed to animation (for twos) — optionally with 0.5 frame offsets per layer for variation. For spring/noise use the stepped time everywhere on that layer.
- Smear frames: for displacement per frame > object length, replace with a stretched shape along the motion vector (length ≈ displacement), 1–3 frames, shape tapering at the tail; or 2–3 multiples. In code: stretch along velocity `s = 1 + k·|v|` (volume-preserving, §2.1) + motion blur off for that layer.
- Fixed-frame-rate pitfalls: temporal aliasing (wagon-wheel) when rotation per frame is near a symmetry interval; limit rotation speed ≤ ½ the symmetry period/frame.

---

## 9. Camera Animation (2.5D & 3D)

### 9.1 Parallax
Pinhole: screen x = `f·X/Z`. A lateral camera shift `Δx` moves a layer at depth Z by `f·Δx/Z` px: **layer shift ∝ 1/Z**. For layers with relative depths, set `shift_i = shift_ref·(Z_ref/Z_i)`. Typical 2.5D stack (relative shift): sky/far 0.05–0.1, background 0.2–0.3, midground 0.5, subject 1.0, foreground 1.3–2.0 (foreground may be blurred, DoF).
Scale with depth when camera dollies: `scale_i = Z_i/(Z_i − ΔZ)` (move toward → nearer layers grow faster). For N layers use real `perspective` + `translateZ` in CSS/three.js rather than faking.
Gentle parallax camera drift: total shift 2–5 % of frame width over 4–6 s; subject shift ≤ 30 px.

### 9.2 Dolly vs zoom
- **Zoom (focal length):** `scale = f2/f1`; no parallax; flattens perspective; feels "observational"/documentary.
- **Dolly (camera translation):** layers scale by `Z_i/(Z_i−d)`, parallax change; feels immersive/physical.
- **Dolly-zoom (Vertigo):** keep subject size constant: `f/Z = const` → `f(t) = f0·Z(t)/Z0`.
- FOV relation: `fov = 2·atan(sensor/(2f))`; 35 mm full frame (36 mm width): f 24 → 73.7°, 35 → 54.4°, 50 → 39.6°, 85 → 23.9°. Product hero: 50–85 mm; environment: 24–35 mm.
- Keep camera cuts at scale-change ratio > 1.3× or position change > 30° (180°/30° rule) to avoid jump-cut feel.

### 9.3 Constant perceived scale rate
Zoom rate perceived ∝ `d ln s/dt`. Linear interpolation of scale is front-loaded in perceived speed. Use `s(t) = s0·(s1/s0)^{e(t/T)}` (e = ease). Remotion: `scale = Math.pow(s1/s0, easedProgress) * s0` — or `interpolate(p,[0,1],[Math.log(s0),Math.log(s1)])` then `exp`.

### 9.4 Rates that feel cinematic
- Slow push-in on static: **0.5–1.5 % scale/s** (1.00→1.05–1.10 over 6–8 s); imperceptible-but-felt < 0.5 %/s; > 3 %/s reads as a deliberate "zoom effect".
- Ken Burns stills: scale 1.0→1.08–1.20 over 5–8 s, pan ≤ 4–8 % of dimension, ease-in-out (soft) or linear for very slow; ensure source resolution ≥ scale×output.
- Pan speed: keep ≤ ~ 1/3 frame width per second for readable content (faster = whip-pan, hide with blur 360°/180°).
- Camera ease: ease-in-out with *long* easing (≥ 30–40 % of move duration in each ramp) — quad/cubic soft; avoid expo for camera except "snap reveals".
- Handheld layer: add §7.2 noise **on top of** the main move after easing (don't ease the noise).
- Rotation (roll) is rare and strong; ≤ 3–5° unless intentional Dutch.
- Whip pan: 6–10 frames @24 with 360° shutter feel, ease-in-out quart, cut hidden at peak speed.

---

## 10. Shape & Path Animation

### 10.1 Path morphing
- SVG path morph needs compatible structure: equal number of segments & same command types. Methods: (1) **flubber** `interpolate(fromPath, toPath, {maxSegmentLength: 10})` returns `t→d` (resamples both to polygons with matched vertices, handles different counts, supports `string:false`), also `toCircle/ toRect/ separate/combine` for multi-shape [M]. (2) `@remotion/paths` `interpolatePath(progress, d1, d2)` requires same structure [M]. (3) GSAP MorphSVG (now free in GSAP 3.13+ after the Webflow acquisition) handles point matching automatically, with `shapeIndex` and `origin` options [M].
- Point matching: resample both outlines to N points evenly by arc length (N=64–200); choose the start offset/rotation (and direction) minimising `Σ|pᵢ − qᵢ₊ₖ|²` (circular shift search, O(N²) for N=100 trivial); then `p(t) = (1−e(t))p + e(t)q`. Morph path via vertex lerp creates shrink-in-the-middle for rotation → for large rotations include intermediate keyframe shape or lerp in polar/angle form.
- For closed shapes with holes: match contours by area rank.
- Easing: morph with easeInOutCubic 500–800 ms; add 3–8 % overshoot scale for organic feel.

### 10.2 Trim paths / line draw
Stroke-dash trick: set `stroke-dasharray = L`, `stroke-dashoffset = L·(1−p)`; use `pathLength="1"` on the element to normalise (dasharray 1, offset `1−p`). `L` via `getTotalLength()` or `@remotion/paths getLength(d)`. `evolvePath(progress, d)` returns `{strokeDasharray, strokeDashoffset}` [M]. Trim both ends (AE Trim Paths start/end): dasharray `${(e−s)} ${1−(e−s)}`, offset `−s`.
Draw speed: constant speed along path preferred (linear parameter = arc length) with ease-in-out on p; ~ 400–800 px/s for UI underlines, 100–300 px/s for signature/handwriting. Round linecaps `stroke-linecap: round` to avoid pops at zero length (set opacity 0 at p=0).
Handwriting: stroke order matters; stagger each stroke with 20–40 % overlap.

### 10.3 Path following with orientation
`pos = getPointAtLength(d, s·L)`; heading `θ = atan2(ty, tx)` from `getTangentAtLength`. Smooth heading by sampling tangent at `s ± δ` (δ = 1–2 % of L) and averaging, or low-pass the angle (shortest-arc: `Δ = ((θ−θ_prev+π)mod2π)−π`) to avoid 360° flips. Bank into turns: `roll = k·curvature·speed`. Ease the arc-length parameter `s(t)`, not the coordinates. Reparametrise Bézier by arc length (LUT of 200 samples) to get constant speed; otherwise speed varies with control-point spacing.
Three.js: `CatmullRomCurve3.getPointAt(u)` (arc-length param) and `getTangentAt(u)`.

### 10.4 Rotation/scale pivot rules
- Rotate about the **joint** (hinge), scale about the **contact/anchor** (feet for characters, baseline-left for text blocks, centre for pops).
- CSS: `transform-origin`; or `T(p)·R(θ)·S(s)·T(−p)`. In AE: anchor point; separate position from anchor to keep arcs.
- Rotation interpolation: shortest path (`atan2`) for angles; quaternion slerp for 3D (Blender `rotation_mode='QUATERNION'` to avoid gimbal flip, or Euler with "Euler discontinuity filter").
- Scale interpolation: multiplicative (`s0·(s1/s0)^p`) so 0.5→2 passes through 1 at midpoint perceptually (geometric mean), not 1.25.
- Non-uniform scale after rotation shears — scale first, rotate second in parent/child structure.

---

## 11. Character Animation Basics (for code/Blender)

### 11.1 Walk cycle timing @24 fps (Williams-style; heel strike to heel strike = 2 steps = full cycle) [M]
| Gait | frames/step | cycle (2 steps) | steps/min |
|---|---|---|---|
| Slow stroll / sneak | 16–18 | 32–36 | 80–90 |
| Casual walk | 14 | 28 | ~103 |
| Normal walk | 12 | 24 | 120 |
| Brisk/power walk | 10 | 20 | 144 |
| Jog | 8 | 16 | 180 |
| Run | 6 (+ airborne frames) | 12 | 240 |
| Sprint | 4–5 | 8–10 | 290–360 |
Key poses: **Contact → Down (lowest) → Passing → Up (highest)** at frames 1, 4(3), 7(6), 10(9) for a 12-frame step; head bob ±1–3 % body height, pelvis rotation ±5–8°, shoulders counter-rotate 1.5–2×; arms opposite legs; feet arc on the passing; ground contact must not slide (lock contact with IK, move root at `stride_length/step_time`).
Stride length ≈ 0.4–0.45 × height (walk), step width 10–15 % height. Frequency–speed: `v ≈ stride_freq × stride_length`.
Gait at 30 fps: scale frames by 1.25 (12 → 15 per step). Cycle seamlessly: first = last pose and match tangent at the loop point (in Blender add a Cycles modifier to F-curves).

### 11.2 Weight, IK/FK, pose-to-pose
- Heavy: slower anticipation, drag at the extremities, root leads, hands lag 3–5 frames; light: lighter, faster, bouncier ζ.
- IK for contact limbs (feet planted, hands on objects); FK for sweeping arcs (arms swinging, tails). Blend IK/FK with a switch when contact releases.
- Workflow: blocking (stepped keys on strong poses: contact, extremes, breakdown), then splining; then polishing arcs, overlap, holds. In Blender: set keys with `CONSTANT` interpolation to block, switch to `BEZIER` to spline.
- Holds: never freeze; use moving holds (§2.13); in blocking keep holds 4–12 frames, vary lengths.
- Eyes: lead the head by 2–3 frames; blink 3–5 frames closed ~every 3–5 s (spontaneous 15–20/min), blink on head turns.

### 11.3 Bouncing ball (the canonical test)
Parabola per bounce, each bounce height × e² (e = restitution 0.6–0.8 → height ratio 0.36–0.64), period × e. Squash at contact 2–3 frames, stretch on the way up/down. Spacing: tightest near apex, widest at floor. Code: `y = h·(1−((t−T/2)/(T/2))²)`; bounce n: `h_n = h0·e^{2n}`, `T_n = T0·e^{n}`.

---

## 12. Perceptual Research Summary

| Phenomenon | Number | Implication | Conf |
|---|---|---|---|
| Perceptual cycle time (Card, Moran & Newell) | ~100 ms (50–200) | < 100 ms = simultaneous; feedback must land ≤ 100 ms | H |
| Response-time limits (Miller 1968, Nielsen) | 0.1 s instant, 1 s flow, 10 s attention | long waits need progress | H |
| Doherty threshold | 400 ms | UI response ≤ 400 ms keeps flow | M |
| Flicker fusion / smooth apparent motion | ≥ ~ 16–24 Hz for smooth, ~60 Hz for flicker-free CRT | 24 fps filmic with blur works; 12 fps reads stepped | H |
| Motion blur reduces strobing | 180° shutter | recommended default | H |
| Reading speed, silent adults | ~238 wpm non-fiction, 260 fiction (Brysbaert 2019) | plan ≤ 3 wps on screen | H |
| Subtitle speeds | 17–20 cps | captions pacing | M |
| Duration perception: ease-out transitions feel faster than linear of equal duration | known UX finding | use ease-out for entrances to feel quick | M |
| Speed perception thresholds: just-noticeable velocity difference ≈ 5–10 % (Weber) | vary durations ≥ 10 % for perceived difference | | M |
| Biological motion: constant-velocity looks robotic; accelerations/jerk-minimising profiles (minimum-jerk `s = 10u³ − 15u⁴ + 6u⁵`) look human | min-jerk = smootherstep | use for human-like point-to-point moves | H |
| Object persistence: hiding an element for < ~ 100 ms reads as flicker | | avoid 1–2 frame blanks | M |
| Cognitive load: ~ 3–4 chunks in working memory (Cowan) | ≤ 3–4 simultaneously animating focal items | | H |
| Change blindness: simultaneous changes elsewhere go unseen | | direct attention with the *single* motion | H |
Minimum-jerk curve: `f(u) = 10u³ − 15u⁴ + 6u⁵` (= smootherstep; peak speed 1.875× avg) — a good "human" ease-in-out with zero velocity *and* acceleration at both ends.

---

## 13. Code — Motion Tokens Library (TypeScript)

Drop-in `motion-tokens.ts` for Remotion/GSAP/CSS. Works with any fps because everything is defined in seconds.

```ts
// motion-tokens.ts — fps-independent motion tokens (seconds), pure functions.
export type Bezier = readonly [number, number, number, number];

/** ---- Easing curves (CSS cubic-bezier values; easings.net) ---- */
export const ease = {
  linear:        [0, 0, 1, 1],
  // entrances (decelerate)
  outSine:       [0.61, 1, 0.88, 1],
  outQuad:       [0.5, 1, 0.89, 1],
  outCubic:      [0.33, 1, 0.68, 1],
  outQuart:      [0.25, 1, 0.5, 1],
  outQuint:      [0.22, 1, 0.36, 1],
  outExpo:       [0.16, 1, 0.3, 1],
  outBack:       [0.34, 1.56, 0.64, 1],
  // exits (accelerate)
  inSine:        [0.12, 0, 0.39, 0],
  inCubic:       [0.32, 0, 0.67, 0],
  inQuart:       [0.5, 0, 0.75, 0],
  inExpo:        [0.7, 0, 0.84, 0],
  inBack:        [0.36, 0, 0.66, -0.56],
  // moves
  inOutSine:     [0.37, 0, 0.63, 1],
  inOutQuad:     [0.45, 0, 0.55, 1],
  inOutCubic:    [0.65, 0, 0.35, 1],
  inOutQuart:    [0.76, 0, 0.24, 1],
  inOutExpo:     [0.87, 0, 0.13, 1],
  // asymmetric designer default: short ease-in, long ease-out (AE 33% -> 80% influence)
  designer:      [0.33, 0, 0.2, 1],
  // material
  mStandard:     [0.4, 0, 0.2, 1],
  m3Standard:    [0.2, 0, 0, 1],
} as const satisfies Record<string, Bezier>;

/** Semantic roles — agents should pick roles, not raw curves. */
export const role = {
  enter: ease.outQuint,
  enterHero: ease.outExpo,
  exit: ease.inCubic,
  move: ease.inOutCubic,
  moveSoft: ease.designer,
  pop: ease.outBack,
  hover: ease.outCubic,
  wipe: ease.inOutQuart,
  camera: ease.inOutQuad,
  loop: ease.inOutSine,
} as const;

/** ---- Durations (seconds) ---- */
export const dur = {
  micro: 0.12, fast: 0.2, base: 0.35, slow: 0.5, hero: 0.8,
  exitFactor: 0.65,           // exit = enter * 0.65
  transition: 0.6, cameraShort: 2, cameraLong: 5,
  stagger: { char: 0.03, word: 0.09, line: 0.15, item: 0.08 },
} as const;
export const f = (sec: number, fps: number) => Math.round(sec * fps);

/** ---- Springs ---- */
export interface SpringCfg { mass: number; stiffness: number; damping: number }
export const spr = {
  smooth:  { damping: 200 } as Partial<SpringCfg>,                           // Remotion-only overdamped, ~0.75s
  snappy:  { damping: 20, stiffness: 200 } as Partial<SpringCfg>,            // ζ .71, 4% ovs
  default: {} as Partial<SpringCfg>,                                         // ζ .5, 16% ovs
  bouncy:  { damping: 8 } as Partial<SpringCfg>,                             // ζ .4, 25% ovs
  gentle:  { damping: 14, stiffness: 120 } as Partial<SpringCfg>,            // ζ .64, 7%
  heavy:   { damping: 15, stiffness: 80, mass: 2 } as Partial<SpringCfg>,    // ζ .59, 10%, slow
  stiff:   { damping: 30, stiffness: 300 } as Partial<SpringCfg>,            // ζ .87
};
export const zeta = (c: SpringCfg) => c.damping / (2 * Math.sqrt(c.stiffness * c.mass));
export const omega0 = (c: SpringCfg) => Math.sqrt(c.stiffness / c.mass);
export const overshoot = (z: number) => (z < 1 ? Math.exp((-Math.PI * z) / Math.sqrt(1 - z * z)) : 0);
export const settleSec2pct = (c: SpringCfg) => 4 / (zeta(c) * omega0(c));
/** Apple (response, dampingFraction) <-> physical */
export const fromApple = (response: number, dampingFraction: number, mass = 1): SpringCfg => ({
  mass, stiffness: mass * (2 * Math.PI / response) ** 2, damping: (4 * Math.PI * dampingFraction * mass) / response,
});
export const toApple = (c: SpringCfg) => ({ response: (2 * Math.PI) / omega0(c), dampingFraction: zeta(c) });

/** ---- Cubic-bezier solver (for GSAP-free / canvas use) ---- */
export function bezier(x1: number, y1: number, x2: number, y2: number) {
  const cx = 3 * x1, bx = 3 * (x2 - x1) - cx, ax = 1 - cx - bx;
  const cy = 3 * y1, by = 3 * (y2 - y1) - cy, ay = 1 - cy - by;
  const X = (u: number) => ((ax * u + bx) * u + cx) * u;
  const Y = (u: number) => ((ay * u + by) * u + cy) * u;
  const dX = (u: number) => (3 * ax * u + 2 * bx) * u + cx;
  return (t: number) => {
    if (t <= 0) return 0; if (t >= 1) return 1;
    let u = t;
    for (let i = 0; i < 8; i++) { const e = X(u) - t; if (Math.abs(e) < 1e-6) return Y(u); const d = dX(u); if (Math.abs(d) < 1e-6) break; u -= e / d; }
    let lo = 0, hi = 1; u = t;                       // bisection fallback
    while (hi - lo > 1e-6) { X(u) < t ? (lo = u) : (hi = u); u = (lo + hi) / 2; }
    return Y(u);
  };
}

/** ---- Stagger ---- */
export function staggerDelays(n: number, opts: { each?: number; max?: number; from?: 'start'|'end'|'center'|'edges'; curve?: (t:number)=>number } = {}) {
  const { each = dur.stagger.item, max = 0.7, from = 'start', curve } = opts;
  const d = n > 1 ? Math.min(each, max / (n - 1)) : 0;
  return Array.from({ length: n }, (_, i) => {
    const pos = from === 'start' ? i : from === 'end' ? n - 1 - i
      : from === 'center' ? Math.abs(i - (n - 1) / 2) : (n - 1) / 2 - Math.abs(i - (n - 1) / 2);
    const span = from === 'center' || from === 'edges' ? (n - 1) / 2 : n - 1;
    return curve && span > 0 ? curve(pos / span) * d * span : pos * d;
  });
}

/** ---- Misc math ---- */
export const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const geoLerp = (a: number, b: number, t: number) => a * Math.pow(b / a, t);   // scale
export const minJerk = (u: number) => u * u * u * (10 - 15 * u + 6 * u * u);
export const framesPerBeat = (bpm: number, fps: number) => (fps * 60) / bpm;
export const beatFrame = (n: number, bpm: number, fps: number) => Math.round(n * framesPerBeat(bpm, fps));
export const squash = (s: number) => ({ sx: 1 / s, sy: s });         // 2D volume-preserving
export const shutterExposure = (angle: number, fps: number) => angle / 360 / fps;
export const holdSeconds = (words: number, wps = 3, base = 0.5) => base + words / wps;
export const gravityForHop = (h: number, T: number) => ({ g: (8 * h) / (T * T), v0: (4 * h) / T });
```

### 13.1 Remotion usage
```tsx
import { AbsoluteFill, Easing, interpolate, spring, useCurrentFrame, useVideoConfig, random } from 'remotion';
import { CameraMotionBlur } from '@remotion/motion-blur';
import { ease, role, dur, f, spr, staggerDelays } from './motion-tokens';

export const Title: React.FC<{ words: string[] }> = ({ words }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const delays = staggerDelays(words.length, { each: dur.stagger.word, max: 0.6 });
  return (
    <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', flexDirection: 'row', gap: 24 }}>
      {words.map((w, i) => {
        const local = frame - f(delays[i], fps);
        const p = interpolate(local, [0, f(dur.slow, fps)], [0, 1], {
          easing: Easing.bezier(...role.enter), extrapolateLeft: 'clamp', extrapolateRight: 'clamp',
        });
        const pop = spring({ frame: local, fps, config: spr.snappy });   // 1.04 overshoot, 0.5s
        return (
          <span key={i} style={{
            opacity: p, transform: `translateY(${(1 - p) * 28}px) scale(${0.9 + 0.1 * pop})`,
            fontSize: 96, fontWeight: 700,
          }}>{w}</span>
        );
      })}
    </AbsoluteFill>
  );
};
// Camera push-in with exponential scale and handheld noise
export const PushIn: React.FC<{ children: React.ReactNode; seconds: number }> = ({ children, seconds }) => {
  const frame = useCurrentFrame(); const { fps } = useVideoConfig();
  const p = interpolate(frame, [0, seconds * fps], [0, 1], { easing: Easing.bezier(...ease.inOutQuad), extrapolateRight: 'clamp' });
  const s = Math.pow(1.07, p);                       // 1.00 -> 1.07 geometric
  return <CameraMotionBlur shutterAngle={180} samples={8}><AbsoluteFill style={{ transform: `scale(${s})` }}>{children}</AbsoluteFill></CameraMotionBlur>;
};
```
Rules: `Easing.bezier` takes 4 numbers; wrap with `Easing.in/out/inOut` only for base functions, not around `bezier`. `interpolate` input range must be strictly increasing; always clamp. Multi-keyframe with one curve: `interpolate(frame,[0,30,60],[0,100,0],{easing: Easing.bezier(...)})` applies the easing per segment — each segment ends at zero speed; for continuity use springs or a single segment plus derived values. Use `measureSpring` to set `<Sequence durationInFrames>`.

### 13.2 GSAP
```js
import gsap from 'gsap'; import { CustomEase } from 'gsap/CustomEase';
gsap.registerPlugin(CustomEase);
CustomEase.create('outExpo', 'M0,0 C0.16,1 0.3,1 1,1');          // SVG path form from CSS bezier
CustomEase.create('designer','M0,0 C0.33,0 0.2,1 1,1');
const tl = gsap.timeline({ defaults: { duration: 0.6, ease: 'expo.out' } });
tl.from('.hero', { y: 40, opacity: 0, duration: 0.8 })
  .from('.word', { y: 24, opacity: 0, stagger: { each: 0.08, from: 'start', ease: 'power1.in' } }, '<0.15') // overlap: start 0.15 s after previous start
  .from('.badge', { scale: 0, ease: 'back.out(2)', duration: 0.5 }, '+=0.1')
  .to('.hero', { y: -20, opacity: 0, duration: 0.35, ease: 'power3.in' }, '+=1.5');
// squash & stretch (volume preserving)
gsap.to('.ball', { y: 400, duration: 0.5, ease: 'power2.in', scaleY: 1.25, scaleX: 0.8, transformOrigin: '50% 100%' });
// elastic out: amplitude, period
gsap.to('.x', { scale: 1, ease: 'elastic.out(1, 0.4)', duration: 1.2 });
// Timeline control for Remotion-like determinism: timeline.paused(true); tl.seek(frame / fps)
```
GSAP eases: `power1..4`, `expo`, `circ`, `sine`, `back(overshoot)`, `elastic(amp, period)`, `bounce`, `steps(n)` (use `steps(2)` per second for twos), `rough`, `slow(0.7,0.7,false)`. In Remotion drive GSAP via `tl.seek(frame/fps)` inside a layout effect with timeline paused.

### 13.3 Blender (bpy) — keyframes and F-curve settings
```python
import bpy
from mathutils import Vector

scene = bpy.context.scene
scene.render.fps = 24

def keyframe_loc(obj, frame, loc):
    obj.location = loc
    obj.keyframe_insert(data_path="location", frame=frame)

def set_css_bezier(obj, data_path, index, f0, f1, x1, y1, x2, y2):
    """Apply a CSS cubic-bezier(x1,y1,x2,y2) to the segment between keys at f0 and f1 of one F-curve."""
    fc = obj.animation_data.action.fcurves.find(data_path, index=index)
    k0 = next(k for k in fc.keyframe_points if abs(k.co.x - f0) < 1e-3)
    k1 = next(k for k in fc.keyframe_points if abs(k.co.x - f1) < 1e-3)
    T = k1.co.x - k0.co.x; D = k1.co.y - k0.co.y
    k0.interpolation = 'BEZIER'
    k0.handle_right_type = 'FREE'; k1.handle_left_type = 'FREE'
    k0.handle_right = (k0.co.x + x1 * T, k0.co.y + y1 * D)
    k1.handle_left  = (k0.co.x + x2 * T, k0.co.y + y2 * D)
    fc.update()

obj = bpy.data.objects['Cube']
keyframe_loc(obj, 1, Vector((0, 0, 0)))
keyframe_loc(obj, 24, Vector((4, 0, 0)))
set_css_bezier(obj, 'location', 0, 1, 24, 0.16, 1, 0.3, 1)   # expo-out feel

# Built-in interpolation modes: 'CONSTANT' (stepped/blocking), 'LINEAR', 'BEZIER', 'SINE','QUAD','CUBIC','QUART','QUINT','EXPO','CIRC','BACK','BOUNCE','ELASTIC'
for fc in obj.animation_data.action.fcurves:
    for kp in fc.keyframe_points:
        kp.interpolation = 'QUART'
        kp.easing = 'EASE_OUT'            # 'AUTO','EASE_IN','EASE_OUT','EASE_IN_OUT'
        # kp.back = 1.70158; kp.amplitude = 0.8; kp.period = 4.0   # for BACK / ELASTIC
        kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'  # no overshoot between keys

# Looping walk cycle
fc = obj.animation_data.action.fcurves.find('location', index=2)
fc.modifiers.new('CYCLES')
# Stepped / "on twos": add a Stepped Interpolation modifier
m = fc.modifiers.new('STEPPED'); m.frame_step = 2; m.frame_offset = 0
# Noise (handheld)
n = fc.modifiers.new('NOISE'); n.scale = 24; n.strength = 0.02; n.phase = 3.1; n.depth = 2  # scale in frames per noise cycle
# Motion blur (Eevee/Cycles): shutter 0.5 == 180°
scene.render.use_motion_blur = True
scene.render.motion_blur_shutter = 0.5
```
Notes [M]: `AUTO_CLAMPED` is Blender's default handle type: no overshoot, ease at extremes. `VECTOR` handles give sharp linear-in/out corners. In Blender 4.2+ Eevee Next, motion blur settings moved to `scene.eevee.*` and the Cycles-compatible `render.motion_blur_shutter` — verify in your version. Blender 4.4+ slotted actions change fcurve access (`action.layers[0].strips[0].channelbag(slot).fcurves`) — verify the API for the installed version before scripting; the snippet above is the legacy (≤4.3) path [M].

---

## 14. Quick-Reference Tables

### 14.1 Easing feel cheat-sheet
| Want | Use |
|---|---|
| "Whoosh and land" hero entrance | outExpo (0.16,1,0.3,1) |
| Crisp UI entrance | outQuint (0.22,1,0.36,1) |
| Neutral, friendly | outCubic (0.33,1,0.68,1) |
| Confident move between two points | inOutCubic (0.65,0,0.35,1) |
| Elegant slow camera | inOutQuad (0.45,0,0.55,1) / inOutSine |
| Playful pop | outBack (0.34,1.56,0.64,1) or spring ζ 0.5 |
| Exit that doesn't linger | inCubic (0.32,0,0.67,0) |
| Dramatic reveal | inOutExpo (0.87,0,0.13,1) |
| Human reach/point | minimum jerk |

### 14.2 Spring quick-reference
| Want | k, c, m | ζ | overshoot | settle(1 %) |
|---|---|---|---|---|
| Crisp, none | 300, 35, 1 | 1.01 | 0 | ~0.3 s |
| UI snappy | 200, 20, 1 | .71 | 4 % | .46 s |
| Default pop | 100, 10, 1 | .5 | 16 % | .88 s |
| Playful | 100, 8, 1 | .4 | 25 % | 1.1 s |
| Heavy | 80, 15, 2 | .59 | 10 % | 1.0 s |
| Gentle | 120, 14, 1 | .64 | 7 % | .58 s |
(Computed by time-integration; Remotion's own samples agree within 1 %.)

### 14.3 Overshoot by ζ
0.2→52.7 %, 0.3→37.2 %, 0.4→25.4 %, 0.5→16.3 %, 0.6→9.5 %, 0.7→4.6 %, 0.8→1.5 %, 0.9→0.15 %.

### 14.4 Exaggeration presets (tokens)
| Style | overshoot | squash | anticipation | stagger | ease family |
|---|---|---|---|---|---|
| Corporate | 3–6 % | ±4 % | 5 % | 80–100 ms | quint/cubic |
| Tech/product | 4–10 % | ±8 % | 8 % | 60–90 ms | expo/quint |
| Explainer | 8–15 % | ±12 % | 12 % | 80–120 ms | cubic/back |
| Playful | 15–30 % | ±25 % | 20 % | 50–100 ms | back/spring .4–.5 |
| Cinematic | 0–3 % | 0 | 0–5 % | slow | quad/sine, long |

### 14.5 Frame-rate cheat sheet
| fps | use | step cadence |
|---|---|---|
| 24 | film, cinematic motion graphics, Blender char | ones for camera, twos (12) for character |
| 30 | web/social, crisp MG | ones |
| 60 | UI demos, screencasts | ones; blur optional |
| 12 (twos @24) / 8 (threes) | stylised/anime | stepped |

### 14.6 Shutter
| angle | @24 | @30 | @60 | look |
|---|---|---|---|---|
| 45° | 1/192 | 1/240 | 1/480 | staccato battle |
| 90° | 1/96 | 1/120 | 1/240 | crisp |
| 180° | 1/48 | 1/60 | 1/120 | natural |
| 270° | 1/32 | 1/40 | 1/80 | dreamy |
| 360° | 1/24 | 1/30 | 1/60 | smeary |

---

## 15. Review Checklists

### 15.1 Motion review (run on every shot)
- [ ] Any linear motion where an ease belongs? (speed graph: starts/ends at non-zero speed)
- [ ] Entrances decelerate, exits accelerate; exits shorter than entrances?
- [ ] Any motion that stops dead (speed → 0 then immediately restarts)? Chain with continuous velocity.
- [ ] Overshoot level consistent with project style; no more than one "bouncy" hero per beat?
- [ ] Anticipation present for big actions, absent for reactions?
- [ ] Squash/stretch volume-preserving (sx·sy ≈ 1) and pivoted at contact?
- [ ] Follow-through/overlap on secondary elements (2–4 frames lag)?
- [ ] Arcs, not straight lines (unless deliberate)?
- [ ] Stagger present, total cascade ≤ 0.7 s, items overlap?
- [ ] One primary mover at a time; ambient motion < 10 % amplitude?
- [ ] Text readable: hold ≥ 0.5 + words/3 s after reveal completes; min size/contrast; no blur on mid-read text?
- [ ] Timing varied (no 12-frame metronome) except music-locked?
- [ ] Sync: impacts on beat frames; no drift (computed from start)?
- [ ] No jitter: shake bandwidth < 2 Hz or intentional envelope decay?
- [ ] Motion blur 180° on fast moves; sample count enough (no ghost copies)?
- [ ] Camera: exponential scale, ease-in-out ≥ 30 % ramps, parallax ∝ 1/Z, 0.5–1.5 %/s push-in?
- [ ] No sub-pixel shimmering on static text (snap or avoid tiny translateX of 0.3 px); no scale jitter on glyphs (use will-change/`transform: translateZ(0)` carefully)?
- [ ] Loops seamless (first == last pose and velocity)?
- [ ] Deterministic render: seeded randomness only; no Date.now()/Math.random().
- [ ] Spot-check frames {0,¼,½,¾,end} and first/last 3 frames of each transition for pops.

### 15.2 Common failure modes → fixes
| Symptom | Cause | Fix |
|---|---|---|
| "Floaty / mushy" | ease-in-out on everything, long durations | out-heavy asymmetric, cut duration 25 % |
| "Robotic" | linear/same-duration/synchronous | stagger, vary 10–20 %, ease |
| "Jittery" | per-frame random / high-freq noise | band-limit < 2 Hz; envelope decay |
| "Stop-start" | per-segment easing to zero speed | single curve / spring / match tangents |
| "Cheap bounce" | elastic/bounce everywhere | spring ζ 0.6–0.8 or backOut 1.3 |
| "Blurry text" | fractional px transforms / blur on read | snap on hold; blur only mid-move |
| "Too busy" | everything animates | hierarchy; hold more; reduce ambient |
| "Late to the beat" | started on the beat | start earlier by travel time |
| "Pop at loop point" | tangent mismatch | Cycles modifier / match velocity |
| "Ghost copies" | too few blur samples | samples ≥ streak_px/1.5 or smaller shutter |
| "Sliding feet" | root speed ≠ stride | lock IK contact; speed = stride/step time |

---

## 16. Agent Instructions

1. **Choose the project style first** (corporate / product / explainer / playful / cinematic) → set exaggeration preset, fps, ease family; write it into `motion-tokens.ts` as constants. Do not mix presets.
2. **Author time in seconds; convert with `f(sec, fps)`**. Round once at the leaf. Keep BPM maps as `beatFrame(n)`.
3. **Pick roles, not raw numbers:** `role.enter`, `role.exit`, `role.move`; durations from `dur`. If you need a new curve, justify with a speed-graph description (initial slope / peak / final slope).
4. **Prefer springs** (snappy/gentle) for anything with weight, and `measureSpring` to size sequences; use `durationInFrames` only when a fixed length is needed. Beware overdamped Remotion springs aren't textbook physics (see §4.2).
5. **Never overwrite the shape of an ease with multiple eased segments** unless velocities at joins are matched.
6. **Stagger by default** for ≥ 3 sibling elements; cap total ≤ 0.7 s; lead with importance.
7. **Text:** per-word mask reveal for headlines, per-char only for ≤ 30 chars; compute hold with `holdSeconds(words)`.
8. **Camera:** every static shot gets a 0.5–1.5 %/s push or 2–4 px drift; use exponential scale; add handheld noise only if style demands; parallax shift ∝ 1/Z.
9. **Blur:** `CameraMotionBlur` 180°, 8–10 samples on shots with fast movement; off for stepped/UI.
10. **Randomness:** only `random('seed')`/`noise2D('seed', …)`.
11. **Verification loop:** render a contact sheet of ≥ 5 frames per beat and a numeric check (sample `p(t)` per frame; assert monotone where expected, no value discontinuity > ε, velocity continuity at joins, overshoot within preset). Look for pops by differencing consecutive frame positions.
12. **Blender:** block with `CONSTANT`, spline with `BEZIER` + `AUTO_CLAMPED`, set specific eases via `FREE` handles from CSS beziers (`set_css_bezier`), loops with `CYCLES`, stepped look with `STEPPED` modifier, motion blur shutter 0.5. Check the Blender version for action API changes.
13. When unsure about a curve's *feel*, plot speed vs time (derivative) and compare to the reference in §3.5; target initial slope 3–6× for hero entrances, ≤ 2× for background moves.
14. Report confidence: cite the tag [V/H/M/L] for any number that isn't from the tables here.

---

## 17. Sources

Fetched / run in this session [V]:
- Remotion spring docs — https://www.remotion.dev/docs/spring (defaults mass 1, damping 10, stiffness 100; durationInFrames; durationRestThreshold)
- Remotion CameraMotionBlur — https://www.remotion.dev/docs/motion-blur/camera-motion-blur (shutterAngle 180, samples 10 default; caveats)
- Remotion `spring` / `measureSpring` executed locally via the `remotion` npm package (numbers in §4.2)
- Material 3 easing/duration tokens page (fetch returned title only) — https://m3.material.io/styles/motion/easing-and-duration/tokens-specs → tokens recalled from memory [M]

Referenced from background knowledge (not re-fetched in this session; [H/M] as tagged):
- Thomas & Johnston, *The Illusion of Life: Disney Animation* (1981)
- Richard Williams, *The Animator's Survival Kit* (2001/2009) — walk/run timing, spacing charts
- John Lasseter, "Principles of Traditional Animation Applied to 3D Computer Animation", SIGGRAPH 1987
- easings.net — https://easings.net (cubic-bezier values; Penner equations)
- Robert Penner, *Programming Macromedia Flash MX* (easing equations)
- Material Design 2 motion — https://m2.material.io/design/motion/speed.html ; Material 3 — https://m3.material.io/styles/motion
- Apple HIG Motion — https://developer.apple.com/design/human-interface-guidelines/motion ; WWDC23 "Animate with springs" — https://developer.apple.com/videos/play/wwdc2023/10158/
- Framer Motion (Motion) spring docs — https://motion.dev/docs/spring
- react-spring config presets — https://www.react-spring.dev/docs/advanced/config
- GSAP eases — https://gsap.com/docs/v3/Eases/ ; CustomEase — https://gsap.com/docs/v3/Plugins/CustomEase/ ; Stagger — https://gsap.com/resources/getting-started/Staggers
- Adobe After Effects: Speed graph / influence — https://helpx.adobe.com/after-effects/using/speed.html ; Ben Marriott / School of Motion graph-editor tutorials ("Flow")
- Blender Python API: `FCurveKeyframePoints`, `Keyframe.interpolation/easing/handle_*` — https://docs.blender.org/api/current/bpy.types.Keyframe.html
- flubber — https://github.com/veltman/flubber ; `@remotion/paths` — https://www.remotion.dev/docs/paths ; `@remotion/noise` — https://www.remotion.dev/docs/noise
- Brysbaert, M. (2019) "How many words do we read per minute?" J. Memory & Language
- Card, Moran & Newell, *The Psychology of Human-Computer Interaction* (1983); Nielsen, "Response Times: The 3 Important Limits" (1993) — https://www.nngroup.com/articles/response-times-3-important-limits/
- Netflix Timed Text Style Guide (English) — https://partnerhelp.netflixstudios.com/hc/en-us/articles/217350977
- ITU-R BT.1359 (AV sync tolerances)
- Hogan, N. (1984), minimum-jerk trajectory; Flash & Hogan (1985)
- American Cinematographer / ASC on shutter angle; Sony Pictures Imageworks Spider-Verse talks (animation on twos with ones for fast action)
- Cowan (2001) working-memory capacity ~4 chunks

Caveats: this run did not complete 25+ live fetches; items marked [M] (Material 3 tokens, Apple bounce mapping, Netflix caption numbers, gait frame counts, Blender 4.x API drift, MorphSVG licensing) should be checked against the primary source before being baked into production skills.
