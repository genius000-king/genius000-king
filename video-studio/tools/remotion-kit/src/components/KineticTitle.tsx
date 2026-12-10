import {interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {dur, spr, scaleFrames} from '../lib/tokens';
import {alpha, useTheme} from '../lib/theme';

/**
 * Per-WORD masked rise reveal.
 *  - Animates by WORD only (never per glyph): required for Arabic, where splitting letters breaks joining.
 *  - letter-spacing is forced to 0 when rtl (Arabic cursive connections).
 *  - dir/lang set on the element; flex row + dir=rtl lays the first word at the right edge.
 *  - overflow:hidden line mask with padding so Arabic ascenders/diacritics and Latin descenders are not clipped.
 */
export const hasArabic = (s: string) => /[\u0600-\u06FF\u0750-\u077F\uFB50-\uFDFF\uFE70-\uFEFF]/.test(s);

export const KineticTitle: React.FC<{
  text: string; rtl?: boolean; size: number; weight?: number; start?: number;
  gap?: number; accentWords?: number[]; align?: 'start' | 'center'; maxWidth?: number;
  fontFamily?: string; lineHeight?: number; gradient?: boolean;
}> = ({text, rtl: rtlProp, size, weight = 700, start = 0, gap = dur.wordStagger, accentWords = [],
  align = 'center', maxWidth, fontFamily: fontProp, lineHeight: lhProp, gradient = true}) => {
  // Direction follows the text unless forced: an Arabic string must never render LTR in a Latin face.
  const {color, font, accentGradient, glow} = useTheme();
  const rtl = rtlProp ?? hasArabic(text);
  const fontFamily = fontProp ?? (rtl ? font.arabic : font.latin);
  const lineHeight = lhProp ?? (rtl ? 1.45 : 1.08);
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const words = text.split(/\s+/).filter(Boolean);
  const g = scaleFrames(gap, fps);
  const pad = size * (rtl ? 0.28 : 0.22); // Arabic dots/harakat need >= 0.25 em inside the mask (14§5.4)
  return (
    <div dir={rtl ? 'rtl' : 'ltr'} lang={rtl ? 'ar' : 'en'} style={{
      display: 'flex', flexWrap: 'wrap', columnGap: size * 0.28, rowGap: 0,
      justifyContent: align === 'center' ? 'center' : 'flex-start',
      maxWidth, fontFamily, fontWeight: weight, fontSize: size, lineHeight,
      letterSpacing: rtl ? 0 : '-0.025em', color: color.ink,
      // glow on the OUTER box: a text-shadow inside the overflow:hidden mask would be clipped into visible rectangles
      filter: glow ? `drop-shadow(0 ${size * 0.04}px ${size * 0.25}px ${alpha(color.primary, glow)})` : 'none', textAlign: align === 'center' ? 'center' : 'start',
    }}>
      {words.map((w, i) => {
        const s = spring({frame: frame - start - i * g, fps, config: spr.smooth, durationInFrames: scaleFrames(dur.hero, fps)});
        const accent = accentWords.includes(i);
        return (
          <span key={i} style={{display: 'inline-block', overflow: 'hidden', padding: `${pad}px 0`, margin: `${-pad}px 0`}}>
            <span style={{
              display: 'inline-block',
              transform: `translateY(${(1 - s) * 115}%) rotate(${(1 - s) * 2.5}deg)`,
              opacity: interpolate(s, [0, 0.25], [0, 1], {extrapolateRight: 'clamp'}),
              ...(accent && gradient && accentGradient ? {
                background: `linear-gradient(100deg, ${color.accent}, ${color.primary} 55%, ${color.secondary})`,
                WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent',
              } : accent && gradient ? {color: color.accent} : {}),
            }}>{w}</span>
          </span>
        );
      })}
    </div>
  );
};
