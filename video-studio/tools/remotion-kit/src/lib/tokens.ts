/**
 * ONE FILE for motion + design tokens. Components never hard-code easings,
 * durations or springs - they import from here, so a whole video can be re-skinned
 * or re-timed by editing this file (or by swapping a preset).
 */
import {Easing} from 'remotion';

export const ease = {
  outExpo: Easing.bezier(0.16, 1, 0.3, 1),     // entrances: fast start, long settle
  outQuart: Easing.bezier(0.25, 1, 0.5, 1),
  inOutQuint: Easing.bezier(0.83, 0, 0.17, 1), // camera moves, wipes
  inExpo: Easing.bezier(0.7, 0, 0.84, 0),      // exits: accelerate away
  soft: Easing.bezier(0.45, 0.05, 0.25, 1),    // slow camera drifts
  outBack: Easing.bezier(0.34, 1.56, 0.64, 1), // tasteful overshoot (small UI only)
} as const;

export const spr = {
  smooth: {damping: 200},                               // titles, UI - zero bounce
  snappy: {damping: 22, stiffness: 220, mass: 0.8},
  pop: {damping: 13, stiffness: 190, mass: 0.7},        // captions / stickers
  heavy: {damping: 30, stiffness: 90, mass: 1.5},       // big camera pushes
} as const;

/** Durations in FRAMES at 30 fps. Use `scaleFrames(f, fps)` for other fps. */
export const dur = {
  micro: 6, short: 12, base: 20, long: 32, hero: 48,
  stagger: 3,          // gap between siblings
  wordStagger: 4,      // gap between title words
  transition: 12,
  exit: 12,
} as const;
export const scaleFrames = (f: number, fps: number) => Math.round((f * fps) / 30);

// Colour, fonts and grade moved to ./theme.tsx (identity is per project, chosen at G2).

