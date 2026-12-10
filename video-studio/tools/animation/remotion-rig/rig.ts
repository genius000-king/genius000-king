// rig.ts - pure, deterministic 2D cut-out rig logic (no React, no Remotion imports => unit-testable in node).
// Time is ALWAYS a function of the frame number. Randomness is seeded (Remotion renders frames in parallel/out of order).

export type Vec = [number, number];
export type Shape = 'A'|'B'|'C'|'D'|'E'|'F'|'G'|'H'|'X';
export type BoneXf = { x?: number; y?: number; rot?: number; sx?: number; sy?: number }; // deltas vs rest; rot in degrees
export type Pose = Record<string, BoneXf>;

export interface Part { src: string; at: Vec; size: Vec; z?: number }         // at = top-left in ROOT (rest-pose) image coords
export interface Bone {
  id: string; parent: string | null;
  pivot: Vec;                                                                   // joint position in ROOT rest-pose coords
  parts?: Part[];
}
export interface MouthSet { dir: string; at: Vec; size: Vec; fallback?: Partial<Record<Shape, Shape>> } // at = mouth top-left (ROOT coords), attached to bone `headBone`
export interface RigDef {
  name: string; fps: number; size: Vec; bones: Bone[];
  headBone: string; mouth: MouthSet;
  eyes: { bone: string; open: Part; half: Part; closed: Part }[];               // lid state sprites, usually one per eye (or one combined)
  pupils?: { bone: string; part: Part; range: Vec }[];                           // iris sprite, moved by eye-dart (px range)
  follow?: { bone: string; parent: string; lagFrames: number; gain: number }[]; // overlap: bone copies parent's rot delayed
  seed: number;
}

// ---------- seeded PRNG (mulberry32); same seed => same sequence on every render worker ----------
export function prng(seed: number) {
  let a = seed >>> 0;
  return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}

// ---------- easing / interpolation ----------
export const clamp = (v: number, lo = 0, hi = 1) => Math.min(hi, Math.max(lo, v));
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const easeSnap = (t: number) => 1 - Math.pow(1 - clamp(t), 3);          // fast-in, soft landing (cartoon snap)
export const easeInOut = (t: number) => { t = clamp(t); return t < .5 ? 4*t*t*t : 1 - Math.pow(-2*t + 2, 3) / 2; };
/** quantise a frame to "on N's" - frames 0,1 -> 0; 2,3 -> 2 ... (N=2 => 12 fps look on a 24 fps timeline) */
export const onTwos = (frame: number, step = 2) => Math.floor(frame / step) * step;

// ---------- pose keyframes ----------
export interface PoseKey { f: number; pose: Pose; ease?: (t: number) => number }
export function samplePose(keys: PoseKey[], frame: number): Pose {
  if (!keys.length) return {};
  if (frame <= keys[0].f) return keys[0].pose;
  const last = keys[keys.length - 1];
  if (frame >= last.f) return last.pose;
  let i = 0; while (keys[i + 1].f <= frame) i++;
  const a = keys[i], b = keys[i + 1];
  const t = (b.ease ?? easeSnap)((frame - a.f) / (b.f - a.f));
  return blendPose(a.pose, b.pose, t);
}
export function blendPose(a: Pose, b: Pose, t: number): Pose {
  const out: Pose = {};
  for (const id of new Set([...Object.keys(a), ...Object.keys(b)])) {
    const A = a[id] ?? {}, B = b[id] ?? {};
    out[id] = { x: lerp(A.x ?? 0, B.x ?? 0, t), y: lerp(A.y ?? 0, B.y ?? 0, t), rot: lerp(A.rot ?? 0, B.rot ?? 0, t),
                sx: lerp(A.sx ?? 1, B.sx ?? 1, t), sy: lerp(A.sy ?? 1, B.sy ?? 1, t) };
  }
  return out;
}
export function addPose(a: Pose, b: Pose): Pose {                                // additive layering (idle on top of keyed pose)
  const out: Pose = { ...a };
  for (const [id, B] of Object.entries(b)) {
    const A = out[id] ?? {};
    out[id] = { x: (A.x ?? 0) + (B.x ?? 0), y: (A.y ?? 0) + (B.y ?? 0), rot: (A.rot ?? 0) + (B.rot ?? 0),
                sx: (A.sx ?? 1) * (B.sx ?? 1), sy: (A.sy ?? 1) * (B.sy ?? 1) };
  }
  return out;
}

// ---------- idle cycles ----------
/** breathing: torso squash/stretch + shoulder lift. period in seconds. */
export function breathPose(frame: number, fps: number, torso = 'torso', period = 4): Pose {
  const s = Math.sin((2 * Math.PI * frame) / (fps * period));
  return { [torso]: { sy: 1 + 0.010 * s, sx: 1 - 0.004 * s, y: -0.8 * s } };
}
/** idle sway of hips + counter-rotation of head (moving hold) */
export function swayPose(frame: number, fps: number, hips = 'hips', head = 'head', period = 6): Pose {
  const s = Math.sin((2 * Math.PI * frame) / (fps * period) + 1.3);
  return { [hips]: { x: 1.5 * s }, [head]: { rot: -0.8 * s } };
}

/** Blink schedule: list of start frames, gaps uniform in [minS,maxS] seconds. Deterministic from seed. */
export function blinkStarts(totalFrames: number, fps: number, seed: number, minS = 2.5, maxS = 5.5): number[] {
  const r = prng(seed ^ 0xB11C); const out: number[] = []; let f = Math.round(r() * fps * 2) + 12;
  while (f < totalFrames) {
    out.push(f);
    if (r() < 0.12) out.push(f + Math.round(fps * 0.35));                       // occasional double-blink
    f += Math.round((minS + r() * (maxS - minS)) * fps);
  }
  return out.sort((a, b) => a - b);
}
export type Lid = 'open' | 'half' | 'closed';
/** timeline of a blink (24fps, on 2s): half(2f) closed(2f) half(2f) -> open. Scaled by fps/24. */
export function lidAt(frame: number, starts: number[], fps: number): Lid {
  const u = fps / 24;
  for (const s of starts) {
    const d = (frame - s) / u;
    if (d < 0) break;                               // starts sorted ascending
    if (d < 2) return 'half'; if (d < 4) return 'closed'; if (d < 6) return 'half';
  }
  return 'open';
}

/** Eye dart: iris offset in [-1,1]^2, hold 8-24 frames, ease over 2 frames. Deterministic from seed. */
export function eyeLook(frame: number, fps: number, seed: number, amp = 1): Vec {
  const r = prng(seed ^ 0xE1E5); let f = 0, cur: Vec = [0, 0], prev: Vec = [0, 0];
  for (let guard = 0; guard < 100000; guard++) {
    const hold = Math.round((0.35 + r() * 0.9) * fps);
    prev = cur;
    cur = r() < 0.35 ? [0, 0] : [(r() * 2 - 1) * amp, (r() * 2 - 1) * 0.5 * amp];
    if (frame < f + hold) { const t = easeSnap((frame - f) / 2); return [lerp(prev[0], cur[0], t), lerp(prev[1], cur[1], t)]; }
    f += hold;
  }
  return [0, 0];
}

// ---------- overlap / follow-through without state: sample parent's keyed rotation `lag` frames ago ----------
export function followRot(keys: PoseKey[], parentBone: string, frame: number, lagFrames: number, gain: number): number {
  const p = samplePose(keys, Math.max(0, frame - lagFrames))[parentBone]?.rot ?? 0;
  const p2 = samplePose(keys, Math.max(0, frame - 2 * lagFrames))[parentBone]?.rot ?? 0;
  return gain * (0.7 * p + 0.3 * p2);               // blends two delayed samples = cheap secondary-motion smoothing
}

// ---------- visemes ----------
export interface VisemeRun { from: number; to: number; shape: Shape }
export interface VisemeJson { fps: number; durationFrames: number; runs: VisemeRun[] }
/** O(log n) lookup. Pass the JSON written by tools/animation/lipsync.py (already on-2s, lead-shifted). */
export function shapeAt(v: VisemeJson, frame: number): Shape {
  const r = v.runs; let lo = 0, hi = r.length - 1;
  if (!r.length || frame < 0) return 'X';
  if (frame >= r[hi].to) return 'X';
  while (lo < hi) { const m = (lo + hi) >> 1; if (r[m].to <= frame) lo = m + 1; else hi = m; }
  return r[lo].shape;
}
/** map a shape to an existing sprite when the artist did not draw G/H/X (see Rhubarb README) */
export function resolveShape(s: Shape, have: Set<Shape>, fb: Partial<Record<Shape, Shape>> = {}): Shape {
  const def: Partial<Record<Shape, Shape>> = { G: 'B', H: 'C', X: 'A', ...fb };
  let cur: Shape = s, guard = 0;
  while (!have.has(cur) && guard++ < 4) cur = def[cur] ?? 'A';
  return have.has(cur) ? cur : 'A';
}

// ---------- full pose for a frame ----------
export function framePose(keys: PoseKey[], frame: number, fps: number, step = 2, rig?: RigDef): Pose {
  const f = onTwos(frame, step);
  let pose = samplePose(keys, f);
  pose = addPose(pose, breathPose(f, fps));
  pose = addPose(pose, swayPose(f, fps));
  for (const fl of rig?.follow ?? []) pose = addPose(pose, { [fl.bone]: { rot: followRot(keys, fl.parent, f, fl.lagFrames, fl.gain) } });
  return pose;
}

// ---------- bone tree helpers ----------
export function children(rig: RigDef, id: string | null) { return rig.bones.filter(b => b.parent === id); }
/** CSS for a bone wrapper: positioned at its pivot relative to parent pivot; rotation about its own origin (= pivot). */
export function boneCss(rig: RigDef, bone: Bone, xf: BoneXf = {}): Record<string, string | number> {
  const par = rig.bones.find(b => b.id === bone.parent);
  const ox = par ? par.pivot[0] : 0, oy = par ? par.pivot[1] : 0;
  return { position: 'absolute', left: bone.pivot[0] - ox, top: bone.pivot[1] - oy, width: 0, height: 0,
           transformOrigin: '0 0',
           transform: `translate(${xf.x ?? 0}px, ${xf.y ?? 0}px) rotate(${xf.rot ?? 0}deg) scale(${xf.sx ?? 1}, ${xf.sy ?? 1})` };
}
/** CSS for a part inside its bone: root-space top-left minus the bone pivot. */
export function partCss(bone: Bone, p: Part): Record<string, string | number> {
  return { position: 'absolute', left: p.at[0] - bone.pivot[0], top: p.at[1] - bone.pivot[1], width: p.size[0], height: p.size[1], zIndex: p.z ?? 0 };
}
