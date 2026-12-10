import {AbsoluteFill} from 'remotion';
import {grade} from '../lib/tokens';

export const Vignette: React.FC<{strength?: number; tint?: string}> = ({strength = grade.vignette, tint = '3,2,10'}) => (
  <AbsoluteFill style={{
    pointerEvents: 'none',
    background: `radial-gradient(ellipse 125% 105% at 50% 46%, rgba(${tint},0) 52%, rgba(${tint},${strength}) 100%)`,
  }} />
);
