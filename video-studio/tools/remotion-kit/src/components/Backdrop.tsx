import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {noise2D} from '@remotion/noise';
import {useTheme} from '../lib/theme';

/** Mesh-like gradient lighting: big radial blobs drifting on simplex noise (deterministic). */
export const Backdrop: React.FC<{colors?: string[]; speed?: number; base?: string; spread?: number}> = ({
  colors: colorsProp, speed = 0.006, base: baseProp, spread = 32,
}) => {
  const f = useCurrentFrame();
  const t = useTheme();
  const colors = colorsProp ?? [t.color.primary, t.color.secondary, t.color.accent];
  const base = baseProp ?? t.color.bg;
  const blobs = colors.map((c, i) => {
    const x = 50 + noise2D('bx' + i, f * speed, i * 7.3) * spread;
    const y = 50 + noise2D('by' + i, f * speed, i * 3.1 + 11) * spread;
    const r = 55 + noise2D('br' + i, f * speed * 0.7, i) * 12;
    return `radial-gradient(${r}% ${r}% at ${x}% ${y}%, ${c}CC 0%, ${c}00 68%)`;
  });
  return <AbsoluteFill style={{background: `${blobs.join(',')}, ${base}`}} />;
};
