import {createContext, useContext} from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {noise2D} from '@remotion/noise';
import {ease} from '../lib/tokens';

export type Cam = {x: number; y: number; dolly: number; rotY: number; rotX: number; roll: number};
const ZERO: Cam = {x: 0, y: 0, dolly: 0, rotY: 0, rotX: 0, roll: 0};
type RigCtx = {cam: Cam; P: number; mode: 'flat' | '3d'};
const Ctx = createContext<RigCtx>({cam: ZERO, P: 1200, mode: 'flat'});
export const useCam = () => useContext(Ctx).cam;

/**
 * 2.5D camera with two modes (same props, same look):
 *  - 'flat' (DEFAULT): each Layer gets a closed-form perspective-correct 2D transform (translate+scale) from camera x/y/dolly/rot.
 *    Pure 2D => compatible with <HtmlInCanvasMotionBlur> (TESTED: the HTML-in-canvas capture shows NOTHING for
 *    preserve-3d subtrees in Remotion 4.0.549 / headless Chromium).
 *  - '3d': real CSS 3D scene (perspective + preserve-3d + translateZ). Exact, supports rotateX/Y with true parallax,
 *    but cannot be wrapped by MotionBlur.
 * `handheld` adds low-frequency seeded simplex-noise shake => deterministic.
 */
export const CameraRig: React.FC<{
  from?: Partial<Cam>; to?: Partial<Cam>; durationInFrames?: number; perspective?: number; mode?: 'flat' | '3d';
  handheld?: number; easing?: (t: number) => number; children: React.ReactNode;
}> = ({from, to, durationInFrames, perspective = 1200, mode = 'flat', handheld = 0, easing = ease.soft, children}) => {
  const f = useCurrentFrame();
  const {durationInFrames: total} = useVideoConfig();
  const d = durationInFrames ?? total;
  const a = {...ZERO, ...from}; const b = {...ZERO, ...to};
  const t = interpolate(f, [0, d], [0, 1], {easing, extrapolateRight: 'clamp'});
  const mix = (k: keyof Cam) => a[k] + (b[k] - a[k]) * t;
  const n = (s: string, sp: number) => (handheld ? noise2D(s, f * sp, 0) * handheld : 0);
  const cam: Cam = {
    x: mix('x') + n('cx', 0.018), y: mix('y') + n('cy', 0.016), dolly: mix('dolly'),
    rotY: mix('rotY') + n('cry', 0.012) * 0.05, rotX: mix('rotX') + n('crx', 0.012) * 0.05,
    roll: mix('roll') + n('crr', 0.01) * 0.04,
  };
  const value = {cam, P: perspective, mode};
  if (mode === 'flat') {
    return (
      <Ctx.Provider value={value}>
        <AbsoluteFill style={{overflow: 'hidden', transform: cam.roll ? `rotate(${cam.roll}deg)` : undefined}}>{children}</AbsoluteFill>
      </Ctx.Provider>
    );
  }
  return (
    <Ctx.Provider value={value}>
      <AbsoluteFill style={{perspective, perspectiveOrigin: '50% 50%', overflow: 'hidden'}}>
        <AbsoluteFill style={{
          transformStyle: 'preserve-3d',
          transform: `translate3d(${-cam.x}px, ${-cam.y}px, ${cam.dolly}px) rotateX(${cam.rotX}deg) rotateY(${cam.rotY}deg) rotate(${cam.roll}deg)`,
        }}>{children}</AbsoluteFill>
      </AbsoluteFill>
    </Ctx.Provider>
  );
};

/**
 * A plane at `depth` px behind the focal plane (negative = in front). Scaled so it looks the same size at rest;
 * `bleed` oversizes it so edges never show while the camera moves. fog>0 = atmospheric perspective, blur = depth of field.
 */
export const Layer: React.FC<{depth: number; bleed?: number; blur?: number; fog?: number; children: React.ReactNode}> = ({
  depth, bleed = 0.25, blur = 0, fog = 0, children,
}) => {
  const {cam, P, mode} = useContext(Ctx);
  const filter = [blur ? `blur(${blur}px)` : '', fog ? `saturate(${1 - fog * 0.5}) brightness(${1 + fog * 0.1})` : ''].filter(Boolean).join(' ') || undefined;
  const box = {left: `${-bleed * 50}%`, top: `${-bleed * 50}%`, width: `${100 + bleed * 100}%`, height: `${100 + bleed * 100}%`};
  if (mode === '3d') {
    return <AbsoluteFill style={{...box, transform: `translateZ(${-depth}px) scale(${(P + depth) / P})`, filter}}>{children}</AbsoluteFill>;
  }
  const z = P + depth - cam.dolly;                       // distance camera -> plane
  const s = Math.max(0.05, (P + depth) / z);             // perspective scale relative to rest
  const tx = (-cam.x * P) / z - P * Math.tan((cam.rotY * Math.PI) / 180);
  const ty = (-cam.y * P) / z + P * Math.tan((cam.rotX * Math.PI) / 180);
  // translate applied BEFORE scale (screen-space px), origin = screen centre
  return <AbsoluteFill style={{...box, transform: `translate(${tx}px, ${ty}px) scale(${s})`, filter}}>{children}</AbsoluteFill>;
};
