import {useMemo} from 'react';
import {AbsoluteFill, interpolate, random, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {noise2D} from '@remotion/noise';
import {Backdrop, CameraRig, CounterNumber, KineticTitle, hasArabic, Layer, LightSweep, LowerThird, MotionBlur} from './components';
import {dur, ease, spr} from './lib/tokens';
import {alpha, mix, useTheme} from './lib/theme';
import {useUnit} from './lib/useUnit';
import type {SceneSpec} from './lib/schema';

const Kicker: React.FC<{text: string; start?: number}> = ({text, start = 0}) => {
  const f = useCurrentFrame() - start;
  const {u} = useUnit();
  const p = interpolate(f, [0, 22], [0, 1], {easing: ease.outExpo, extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  // Arabic kicker: Arabic face, NO tracking (letter-spacing breaks joins, 14§5.5), RTL, line mirrored.
  const ar = hasArabic(text);
  const {color, font} = useTheme();
  return (
    <div dir={ar ? 'rtl' : 'ltr'} lang={ar ? 'ar' : 'en'} style={{display: 'flex', alignItems: 'center', gap: 18 * u, opacity: p, transform: `translateY(${(1 - p) * 14 * u}px)`,
      fontFamily: ar ? font.arabic : font.latin, fontWeight: ar ? 600 : 500, fontSize: (ar ? 30 : 24) * u, letterSpacing: ar ? 0 : '0.32em', color: color.accent}}>
      <span style={{width: 56 * u * p, height: 2 * u, background: `linear-gradient(${ar ? 270 : 90}deg, ${color.accent}, transparent)`}} />
      {text}
    </div>
  );
};

/* ---------------- Scene 1: title ---------------- */
export const TitleScene: React.FC<{scene: SceneSpec; rtl: boolean}> = ({scene, rtl}) => {
  const {u, portrait} = useUnit();
  return (
    <AbsoluteFill>
      <Backdrop />
      <MotionBlur samples={10} shutterAngle={220}>
        <CameraRig from={{dolly: 0, x: -14}} to={{dolly: 70, x: 14}} handheld={2.2}>
          <Layer depth={0} bleed={0.1}>
            <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center'}}>
              <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 30 * u}}>
                {scene.kicker && <Kicker text={scene.kicker} start={4} />}
                <KineticTitle text={scene.title!} rtl={rtl} size={(portrait ? 150 : 168) * u} start={8} accentWords={[2]} maxWidth={(portrait ? 900 : 1500) * u} />
                {scene.subtitle && (
                  <KineticTitle text={scene.subtitle} size={(portrait ? 42 : 46) * u} weight={400} start={34} gap={3}
                    maxWidth={(portrait ? 880 : 1300) * u} />
                )}
              </div>
            </AbsoluteFill>
          </Layer>
        </CameraRig>
      </MotionBlur>
      <LightSweep start={26} dur={34} strength={0.6} />
    </AbsoluteFill>
  );
};

/* ---------------- Scene 2: 2.5D parallax ---------------- */
const ridge = (seed: string, base: number, amp: number, freq: number) => {
  const pts: string[] = [];
  const N = 48;
  for (let i = 0; i <= N; i++) {
    const x = (i / N) * 100;
    const y = base - (noise2D(seed, i * freq, 0) * 0.5 + 0.5) * amp - Math.max(0, noise2D(seed + 'b', i * freq * 2.3, 1)) * amp * 0.25;
    pts.push(`${x.toFixed(2)},${y.toFixed(2)}`);
  }
  return `M0,100 L${pts.join(' L')} L100,100 Z`;
};

const Mountains: React.FC<{seed: string; base: number; amp: number; freq: number; fill: string; stroke?: string}> = ({seed, base, amp, freq, fill, stroke}) => {
  const d = useMemo(() => ridge(seed, base, amp, freq), [seed, base, amp, freq]);
  return (
    <svg viewBox="0 0 100 100" preserveAspectRatio="none" width="100%" height="100%">
      <defs><linearGradient id={`g-${seed}`} x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={fill} /><stop offset="1" stopColor="#07060d" /></linearGradient></defs>
      <path d={d} fill={`url(#g-${seed})`} stroke={stroke} strokeWidth={0.12} />
    </svg>
  );
};

const Orb: React.FC<{x: number; y: number; r: number; c: string}> = ({x, y, r, c}) => (
  <div style={{position: 'absolute', left: `${x}%`, top: `${y}%`, width: r, height: r, marginLeft: -r / 2, marginTop: -r / 2, borderRadius: '50%',
    background: `radial-gradient(circle at 35% 30%, #fff 0%, ${c} 22%, ${c}00 70%)`, filter: 'blur(2px)'}} />
);

const Dust: React.FC<{n: number}> = ({n}) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{mixBlendMode: 'screen', pointerEvents: 'none'}}>
      {Array.from({length: n}, (_, i) => {
        const z = random(`z${i}`), r = 2 + z * 6;
        const x = (random(`x${i}`) * 100 + noise2D('dx' + i, f * 0.004, 0) * 3 + f * (0.01 + z * 0.03)) % 100;
        const y = (((random(`y${i}`) * 100 - f * (0.02 + z * 0.05)) % 100) + 100) % 100;
        return <div key={i} style={{position: 'absolute', left: `${x}%`, top: `${y}%`, width: r, height: r, borderRadius: '50%', background: '#fff',
          opacity: 0.12 + z * 0.5, filter: `blur(${(1 - z) * 2.5}px)`}} />;
      })}
    </AbsoluteFill>
  );
};

export const ParallaxScene: React.FC<{scene: SceneSpec; rtl: boolean}> = ({scene, rtl}) => {
  const {u, portrait} = useUnit();
  const f = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  const cardP = spring({frame: f - 16, fps: 30, config: spr.smooth});
  const {color} = useTheme();
  return (
    <AbsoluteFill style={{background: color.bg}}>
      <MotionBlur samples={8} shutterAngle={180}>
        <CameraRig from={{x: -(portrait ? 36 : 140) * u, dolly: -60, rotY: portrait ? -1 : -2.5}} to={{x: (portrait ? 36 : 140) * u, dolly: 140, rotY: portrait ? 1 : 2.5}} /* 9:16: ±140u pushed the card past x=0 (T: theme canaries) */ durationInFrames={durationInFrames} handheld={1.6} perspective={1100}>
          <Layer depth={900} bleed={0.5} fog={0.7}>
            <AbsoluteFill style={{background: `linear-gradient(180deg, ${color.bg} 0%, ${color.primary} 38%, ${color.secondary} 68%, ${color.highlight} 100%)`}} />
            <Orb x={72} y={portrait ? 74 : 62} r={(portrait ? 300 : 420) * u} c={mix(color.highlight, "#ffffff", 0.4)} /* sun sits on the horizon, never behind the title (contrast) */ />
          </Layer>
          <Layer depth={620} bleed={0.45} fog={0.5}><Mountains seed="far" base={78} amp={26} freq={0.11} fill={mix(color.primary, color.bg, 0.2)} /></Layer>
          <Layer depth={380} bleed={0.4} fog={0.25}><Mountains seed="mid" base={88} amp={30} freq={0.17} fill={mix(color.primary, color.bg, 0.55)} stroke={mix(color.secondary, "#ffffff", 0.35)} /></Layer>
          <Layer depth={160} bleed={0.3}><Mountains seed="near" base={100} amp={36} freq={0.23} fill={mix(color.primary, color.bg, 0.85)} /></Layer>
          <Layer depth={80} bleed={0.3}><Dust n={46} /></Layer>
          <Layer depth={0} bleed={0.1}>
            <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center'}}>
              <div style={{
                display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 22 * u, padding: `${44 * u}px ${70 * u}px`, borderRadius: 40 * u,
                background: 'linear-gradient(145deg, rgba(255,255,255,.14), rgba(255,255,255,.04))', backdropFilter: 'blur(18px) saturate(1.3)',
                border: '1px solid rgba(255,255,255,.18)', boxShadow: `0 ${24 * u}px ${80 * u}px ${alpha(color.bg, 0.55)}, 0 ${4 * u}px ${12 * u}px ${alpha(color.bg, 0.4)}, inset 0 1px 0 rgba(255,255,255,.35)`,
                opacity: cardP, transform: `translateY(${(1 - cardP) * 40 * u}px)`,
              }}>
                {scene.kicker && <Kicker text={scene.kicker} start={20} />}
                <KineticTitle text={scene.title!} rtl={rtl} size={(portrait ? 104 : 118) * u} start={22} accentWords={[1]} maxWidth={(portrait ? 780 : 1200) * u} />
              </div>
            </AbsoluteFill>
          </Layer>
          <Layer depth={-260} bleed={0.6} blur={9}><Dust n={8} /></Layer>
        </CameraRig>
      </MotionBlur>
      <LightSweep start={30} dur={36} strength={0.5} />
    </AbsoluteFill>
  );
};

/* ---------------- Scene 3: counter ---------------- */
export const CounterScene: React.FC<{scene: SceneSpec; rtl: boolean}> = ({scene, rtl}) => {
  const {u, portrait} = useUnit();
  const f = useCurrentFrame();
  const c = scene.counter!;
  const ringP = interpolate(f, [6, 70], [0, 0.78], {easing: ease.outExpo, extrapolateRight: 'clamp'});
  const R = 330 * u, C = 2 * Math.PI * R;
  const pulse = interpolate(f, [70, 84], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const {color, font, glow} = useTheme();
  return (
    <AbsoluteFill>
      <Backdrop colors={[color.accent, color.primary, color.secondary]} speed={0.005} />
      <CameraRig from={{dolly: -40}} to={{dolly: 60}} handheld={1.4}>
        <Layer depth={0} bleed={0.1}>
          <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center'}}>
            <div style={{position: 'relative', width: R * 2 + 80 * u, height: R * 2 + 80 * u, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
              <svg width={R * 2 + 80 * u} height={R * 2 + 80 * u} style={{position: 'absolute', transform: 'rotate(-90deg)', overflow: 'visible'}}>
                <defs><linearGradient id="ring" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor={color.accent} /><stop offset="1" stopColor={color.highlight} /></linearGradient></defs>
                <circle cx="50%" cy="50%" r={R} fill="none" stroke={alpha(color.ink, 0.08)} strokeWidth={14 * u} />
                <circle cx="50%" cy="50%" r={R} fill="none" stroke="url(#ring)" strokeWidth={14 * u} strokeLinecap="round"
                  strokeDasharray={C} strokeDashoffset={C * (1 - ringP)} style={{filter: glow ? `drop-shadow(0 0 ${16 * u}px ${alpha(color.primary, glow * 2)}) drop-shadow(0 0 ${44 * u}px ${alpha(color.secondary, glow)})` : 'none'}} />
              </svg>
              <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 6 * u}}>
                {scene.kicker && <Kicker text={scene.kicker} start={4} />}
                <CounterNumber to={c.to} from={c.from} start={6} duration={70} suffix={c.suffix}
                  style={{fontFamily: font.latin, fontWeight: 800, fontSize: (portrait ? 128 : 150) * u, letterSpacing: '-0.04em', color: color.ink,
                    textShadow: glow ? `0 ${6 * u}px ${50 * u}px ${alpha(color.primary, glow * 1.4)}` : 'none', transform: `scale(${1 + pulse * 0 + Math.sin(pulse * Math.PI) * 0.035})`}} />
                <KineticTitle text={c.label} rtl={rtl} size={52 * u} weight={500} start={14} gradient={false} />
              </div>
            </div>
          </AbsoluteFill>
        </Layer>
      </CameraRig>
      {scene.lowerThird && <LowerThird name={scene.lowerThird.name} role={scene.lowerThird.role} start={34} duration={85} rtl={rtl} />}
      <LightSweep start={72} dur={26} strength={0.5} />
    </AbsoluteFill>
  );
};
