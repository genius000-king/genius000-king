// motion-tokens.ts - fps-independent motion tokens (seconds) + pure helpers. Remotion/GSAP/CSS compatible.
// Curves: easings.net CSS cubic-bezier set; Material 3 tokens from material-web v0_192 _md-sys-motion.scss.
// Springs: Remotion config shape (mass/stiffness/damping). Tested: see motion-tokens.test.mjs (npx tsc && node).
export type Bezier = readonly [number, number, number, number];

export const ease = {
  linear: [0, 0, 1, 1],
  outSine: [0.61, 1, 0.88, 1], outQuad: [0.5, 1, 0.89, 1], outCubic: [0.33, 1, 0.68, 1],
  outQuart: [0.25, 1, 0.5, 1], outQuint: [0.22, 1, 0.36, 1], outExpo: [0.16, 1, 0.3, 1], outBack: [0.34, 1.56, 0.64, 1],
  inSine: [0.12, 0, 0.39, 0], inCubic: [0.32, 0, 0.67, 0], inQuart: [0.5, 0, 0.75, 0], inExpo: [0.7, 0, 0.84, 0], inBack: [0.36, 0, 0.66, -0.56],
  inOutSine: [0.37, 0, 0.63, 1], inOutQuad: [0.45, 0, 0.55, 1], inOutCubic: [0.65, 0, 0.35, 1],
  inOutQuart: [0.76, 0, 0.24, 1], inOutExpo: [0.87, 0, 0.13, 1],
  designer: [0.33, 0, 0.2, 1], // short ease-in, long ease-out (AE ~33% / 80% influence)
  m3Standard: [0.2, 0, 0, 1], m3StandardDecel: [0, 0, 0, 1], m3StandardAccel: [0.3, 0, 1, 1],
  m3EmphasizedDecel: [0.05, 0.7, 0.1, 1], m3EmphasizedAccel: [0.3, 0, 0.8, 0.15], m3Legacy: [0.4, 0, 0.2, 1],
} as const satisfies Record<string, Bezier>;

/** Semantic roles: agents pick roles, not raw curves. */
export const role = {
  enter: ease.outQuint, enterHero: ease.outExpo, exit: ease.inCubic, move: ease.inOutCubic,
  moveSoft: ease.designer, pop: ease.outBack, hover: ease.outCubic, wipe: ease.inOutQuart,
  camera: ease.inOutQuad, loop: ease.inOutSine,
} as const;

/** Durations in seconds. M3 tokens: short1..4 = 50..200 ms, medium1..4 = 250..400, long1..4 = 450..600, extra-long 700..1000. */
export const dur = {
  micro: 0.12, fast: 0.2, base: 0.35, slow: 0.5, hero: 0.8, exitFactor: 0.65,
  transition: 0.6, cameraShort: 2, cameraLong: 5,
  stagger: { char: 0.03, word: 0.09, line: 0.15, item: 0.08 },
} as const;
export const f = (sec: number, fps: number) => Math.round(sec * fps);

export interface SpringCfg { mass: number; stiffness: number; damping: number }
/** Remotion spring configs (partial: unspecified fields use Remotion defaults mass 1, stiffness 100, damping 10). */
export const spr = {
  smooth: { damping: 200 },                          // Remotion overdamped branch: settles ~0.77 s (not textbook physics)
  snappy: { damping: 20, stiffness: 200 },           // zeta .707, os 4.3%, 15 f @30 (measureSpring)
  default: {},                                       // zeta .5, os 16.3%, 28 f @30
  bouncy: { damping: 8 },                            // zeta .4, os 25.4%, 36 f @30
  gentle: { damping: 14, stiffness: 120 },           // zeta .64, os 7.4%
  heavy: { damping: 15, stiffness: 80, mass: 2 },    // zeta .59, os 9.9%, 44 f @30
  stiff: { damping: 30, stiffness: 300 },            // zeta .87
} as const;
const full = (c: Partial<SpringCfg>): SpringCfg => ({ mass: 1, stiffness: 100, damping: 10, ...c });
export const zeta = (c: Partial<SpringCfg>) => { const s = full(c); return s.damping / (2 * Math.sqrt(s.stiffness * s.mass)); };
export const omega0 = (c: Partial<SpringCfg>) => { const s = full(c); return Math.sqrt(s.stiffness / s.mass); };
export const overshoot = (z: number) => (z > 0 && z < 1 ? Math.exp((-Math.PI * z) / Math.sqrt(1 - z * z)) : 0); // fraction
export const zetaFromOvershoot = (os: number) => { if (os <= 0) return 1; const L = Math.log(os); return -L / Math.sqrt(Math.PI ** 2 + L * L); };
export const settleSec2pct = (c: Partial<SpringCfg>) => 4 / (zeta(c) * omega0(c)); // envelope approximation
export const fromApple = (response: number, dampingFraction: number, mass = 1): SpringCfg => ({
  mass, stiffness: mass * (2 * Math.PI / response) ** 2, damping: (4 * Math.PI * dampingFraction * mass) / response,
});
export const toApple = (c: Partial<SpringCfg>) => ({ response: (2 * Math.PI) / omega0(c), dampingFraction: zeta(c) });
export const fromDurationBounce = (duration: number, bounce: number): SpringCfg => {
  const z = bounce >= 0 ? 1 - bounce : 1 / (1 + bounce); const k = (2 * Math.PI / duration) ** 2;
  return { mass: 1, stiffness: k, damping: 2 * z * Math.sqrt(k) };
};
/** Textbook unit-step response, t in seconds (matches Remotion for underdamped springs; NOT for overdamped). */
export function springAnalytic(t: number, c: Partial<SpringCfg> = {}, v0 = 0): number {
  if (t <= 0) return 0;
  const z = zeta(c), w0 = omega0(c);
  if (z < 1 - 1e-9) {
    const wd = w0 * Math.sqrt(1 - z * z);
    return 1 - Math.exp(-z * w0 * t) * (Math.cos(wd * t) + ((z * w0 - v0) / wd) * Math.sin(wd * t));
  }
  if (z <= 1 + 1e-9) return 1 - Math.exp(-w0 * t) * (1 + (w0 - v0) * t);
  const r = Math.sqrt(z * z - 1), s1 = -w0 * (z - r), s2 = -w0 * (z + r);
  const c1 = (v0 + s2) / (s1 - s2), c2 = -1 - c1;
  return 1 + c1 * Math.exp(s1 * t) + c2 * Math.exp(s2 * t);
}

/** CSS cubic-bezier solver (Newton + bisection). Same semantics as Remotion Easing.bezier. */
export function bezier(x1: number, y1: number, x2: number, y2: number) {
  const cx = 3 * x1, bx = 3 * (x2 - x1) - cx, ax = 1 - cx - bx;
  const cy = 3 * y1, by = 3 * (y2 - y1) - cy, ay = 1 - cy - by;
  const X = (u: number) => ((ax * u + bx) * u + cx) * u;
  const Y = (u: number) => ((ay * u + by) * u + cy) * u;
  const dX = (u: number) => (3 * ax * u + 2 * bx) * u + cx;
  return (t: number) => {
    if (t <= 0) return 0; if (t >= 1) return 1;
    let u = t;
    for (let i = 0; i < 8; i++) { const e = X(u) - t; if (Math.abs(e) < 1e-9) return Y(u); const d = dX(u); if (Math.abs(d) < 1e-9) break; u -= e / d; }
    let lo = 0, hi = 1; u = t;
    for (let i = 0; i < 60; i++) { if (X(u) < t) lo = u; else hi = u; u = (lo + hi) / 2; }
    return Y(u);
  };
}

/** Stagger delays in seconds; `each` shrinks so the total span <= max. */
export function staggerDelays(n: number, o: { each?: number; max?: number; from?: 'start' | 'end' | 'center' | 'edges'; curve?: (t: number) => number } = {}) {
  const { each = dur.stagger.item, max = 0.7, from = 'start', curve } = o;
  if (n <= 1) return Array(Math.max(n, 0)).fill(0) as number[];
  const pos = Array.from({ length: n }, (_, i) =>
    from === 'start' ? i : from === 'end' ? n - 1 - i : from === 'center' ? Math.abs(i - (n - 1) / 2) : (n - 1) / 2 - Math.abs(i - (n - 1) / 2));
  const span = Math.max(...pos); const d = span ? Math.min(each, max / span) : 0; const total = d * span;
  return pos.map(p => (span ? (curve ? curve(p / span) * total : p * d) : 0));
}

export const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const geoLerp = (a: number, b: number, t: number) => a * Math.pow(b / a, t); // use for scale
export const minJerk = (u: number) => u * u * u * (10 - 15 * u + 6 * u * u);
export const framesPerBeat = (bpm: number, fps: number) => (fps * 60) / bpm;
export const beatFrame = (n: number, bpm: number, fps: number) => Math.round(n * framesPerBeat(bpm, fps));
export const squash = (s: number) => ({ sx: 1 / s, sy: s });
export const shutterExposure = (angle: number, fps: number) => angle / 360 / fps;
export const holdSeconds = (words: number, wps = 3, base = 0.5) => base + words / wps;
export const gravityForHop = (h: number, T: number) => ({ g: (8 * h) / (T * T), v0: (4 * h) / T });
export const aeEase = (c: Bezier, durationS = 1, delta = 1) => ({
  outInfluencePct: c[0] * 100, outSpeed: (c[1] / c[0]) * delta / durationS,
  inInfluencePct: (1 - c[2]) * 100, inSpeed: ((1 - c[3]) / (1 - c[2])) * delta / durationS,
});
