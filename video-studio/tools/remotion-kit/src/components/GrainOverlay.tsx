import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {useTheme} from '../lib/theme';

/**
 * Animated per-frame film grain. Pure function of the frame number:
 * feTurbulence `seed` changes every frame (cycling through `cycle` seeds), so renders are
 * reproducible. mix-blend-mode keeps it from greying the image.
 */
export const GrainOverlay: React.FC<{
  opacity?: number; frequency?: number; cycle?: number; blend?: 'overlay' | 'soft-light' | 'multiply';
}> = ({opacity: opacityProp, frequency: freqProp, cycle = 24, blend = 'overlay'}) => {
  const frame = useCurrentFrame();
  const t = useTheme();
  const opacity = opacityProp ?? t.grade.grainOpacity;
  const frequency = freqProp ?? t.grade.grainFrequency;
  if (opacity <= 0) return null;
  const seed = frame % cycle;
  return (
    <AbsoluteFill style={{pointerEvents: 'none', mixBlendMode: blend, opacity}}>
      <svg width="100%" height="100%">
        <filter id="kit-grain" x="0" y="0" width="100%" height="100%" colorInterpolationFilters="sRGB">
          <feTurbulence type="fractalNoise" baseFrequency={frequency} numOctaves={2} seed={seed} stitchTiles="stitch" />
          <feColorMatrix type="saturate" values="0" />
          <feComponentTransfer>
            {/* push contrast so the grain has real dark/light grains around mid-grey */}
            <feFuncR type="linear" slope="1.8" intercept="-0.4" />
            <feFuncG type="linear" slope="1.8" intercept="-0.4" />
            <feFuncB type="linear" slope="1.8" intercept="-0.4" />
          </feComponentTransfer>
        </filter>
        <rect width="100%" height="100%" filter="url(#kit-grain)" />
      </svg>
    </AbsoluteFill>
  );
};
