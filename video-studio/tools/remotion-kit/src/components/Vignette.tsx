import {AbsoluteFill} from 'remotion';
import {alpha, isLight, useTheme} from '../lib/theme';

export const Vignette: React.FC<{strength?: number; tint?: string}> = ({strength, tint}) => {
  const t = useTheme();
  const s = strength ?? t.grade.vignette;
  // dark identities darken toward black; light (paper) identities toward their ink, so paper never goes grey-blue
  const c = tint ?? (isLight(t.color.bg) ? t.color.ink : '#000000');
  return (
    <AbsoluteFill style={{
      pointerEvents: 'none',
      background: `radial-gradient(ellipse 125% 105% at 50% 46%, ${alpha(c, 0)} 52%, ${alpha(c, s)} 100%)`,
    }} />
  );
};
