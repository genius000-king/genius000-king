import {AbsoluteFill, interpolate, useCurrentFrame} from 'remotion';
import {ease} from '../lib/tokens';

/** Specular glint travelling across its parent (soft-light blend). */
export const LightSweep: React.FC<{start?: number; dur?: number; angle?: number; strength?: number; width?: number}> = ({
  start = 0, dur = 28, angle = 18, strength = 0.8, width = 14,
}) => {
  const f = useCurrentFrame();
  const x = interpolate(f, [start, start + dur], [-30, 130], {
    easing: ease.inOutQuint, extrapolateLeft: 'clamp', extrapolateRight: 'clamp',
  });
  const visible = f >= start && f <= start + dur;
  if (!visible) return null;
  return (
    <AbsoluteFill style={{
      mixBlendMode: 'soft-light', pointerEvents: 'none',
      background: `linear-gradient(${90 + angle}deg, transparent ${x - width}%, rgba(255,255,255,${strength}) ${x}%, transparent ${x + width}%)`,
    }} />
  );
};

/** Warm light leak flash, intended for <TransitionSeries.Overlay> at a cut. */
export const LightLeak: React.FC<{dur?: number; color?: string; tail?: string; from?: number}> = ({dur = 26, color = '#ff9a4d', tail = 'rgba(255,60,130,.55)', from = 0}) => {
  const f = useCurrentFrame() - from;
  const p = interpolate(f, [0, dur], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const a = Math.sin(p * Math.PI);
  const x = interpolate(p, [0, 1], [-20, 120]);
  return (
    <AbsoluteFill style={{
      mixBlendMode: 'screen', pointerEvents: 'none', opacity: a * 0.9, filter: 'blur(30px)',
      background: `radial-gradient(55% 95% at ${x}% 40%, ${color} 0%, ${tail} 38%, transparent 72%)`,
    }} />
  );
};
