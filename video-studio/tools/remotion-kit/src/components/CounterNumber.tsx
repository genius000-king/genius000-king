import {interpolate, useCurrentFrame} from 'remotion';
import {ease, dur} from '../lib/tokens';

export const CounterNumber: React.FC<{
  to: number; from?: number; start?: number; duration?: number; prefix?: string; suffix?: string;
  locale?: string; decimals?: number; style?: React.CSSProperties;
}> = ({to, from = 0, start = 0, duration = dur.hero * 1.6, prefix = '', suffix = '', locale = 'en-US', decimals = 0, style}) => {
  const f = useCurrentFrame();
  const t = interpolate(f, [start, start + duration], [0, 1], {easing: ease.outExpo, extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const v = from + (to - from) * t;
  return (
    <span dir="ltr" style={{fontVariantNumeric: 'tabular-nums', fontFeatureSettings: '"tnum"', ...style}}>
      {prefix}{new Intl.NumberFormat(locale, {minimumFractionDigits: decimals, maximumFractionDigits: decimals}).format(v)}{suffix}
    </span>
  );
};
