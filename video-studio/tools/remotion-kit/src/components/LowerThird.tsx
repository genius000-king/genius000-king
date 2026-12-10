import {interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {color, dur, ease, font, spr} from '../lib/tokens';
import {useUnit} from '../lib/useUnit';

export const LowerThird: React.FC<{name: string; role: string; start?: number; duration?: number; rtl?: boolean}> = ({
  name, role, start = 0, duration = 90, rtl = false,
}) => {
  const f = useCurrentFrame() - start;
  const {fps} = useVideoConfig();
  const {u, portrait} = useUnit();
  const inP = spring({frame: f, fps, config: spr.smooth});
  const out = interpolate(f, [duration - dur.exit, duration], [0, 1], {easing: ease.inExpo, extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const reveal = inP * (1 - out);
  const ff = rtl ? font.arabic : font.latin;
  return (
    <div dir={rtl ? 'rtl' : 'ltr'} style={{
      position: 'absolute', insetInlineStart: 90 * u, bottom: (portrait ? 420 : 150) * u,
      display: 'flex', gap: 22 * u, alignItems: 'stretch', opacity: interpolate(reveal, [0, 0.2], [0, 1], {extrapolateRight: 'clamp'}),
    }}>
      <div style={{width: 7 * u, borderRadius: 4 * u, background: `linear-gradient(${color.cyan}, ${color.violet}, ${color.pink})`,
        transform: `scaleY(${inP})`, transformOrigin: 'top', boxShadow: `0 0 ${24 * u}px ${color.violet}88`}} />
      <div style={{clipPath: rtl ? `inset(0 0 0 ${(1 - reveal) * 100}%)` : `inset(0 ${(1 - reveal) * 100}% 0 0)`, padding: `${6 * u}px ${4 * u}px`}}>
        <div style={{fontFamily: ff, fontWeight: 700, fontSize: 56 * u, color: color.ink, letterSpacing: rtl ? 0 : '-0.02em', lineHeight: 1.25}}>{name}</div>
        <div style={{fontFamily: ff, fontWeight: 500, fontSize: 30 * u, color: color.mute, letterSpacing: rtl ? 0 : '0.14em', textTransform: rtl ? 'none' : 'uppercase'}}>{role}</div>
      </div>
    </div>
  );
};
