import {AbsoluteFill, Sequence} from 'remotion';
import {TransitionSeries, springTiming, type TransitionPresentation} from '@remotion/transitions';
import {fade} from '@remotion/transitions/fade';
import {CaptionTrack, GrainOverlay, LightLeak, Vignette, circleReveal, pushBlur, zoomThrough} from './components';
import {CounterScene, ParallaxScene, TitleScene} from './scenes';
import type {Spec, SceneSpec} from './lib/schema';
import {ThemeProvider, alpha, resolveTheme} from './lib/theme';
import './lib/fonts';

// eslint-disable-next-line @typescript-eslint/no-explicit-any
const presentation = (t: SceneSpec['transitionOut']): TransitionPresentation<any> => {
  switch (t) {
    case 'zoomThrough': return zoomThrough();
    case 'pushBlur': return pushBlur({direction: 'left'});
    case 'circleReveal': return circleReveal({x: 50, y: 55});
    default: return fade();
  }
};

export const sceneFrames = (spec: Spec, fps: number) => spec.scenes.map((s) => Math.round(s.seconds * fps));
export const totalFrames = (spec: Spec, fps: number) => {
  const n = sceneFrames(spec, fps).reduce((a, b) => a + b, 0);
  const trs = spec.scenes.filter((s, i) => i < spec.scenes.length - 1 && s.transitionOut !== 'cut').length;
  return n - trs * spec.transitionFrames;
};

const Scene: React.FC<{scene: SceneSpec; rtl: boolean}> = ({scene, rtl}) => {
  if (scene.type === 'title') return <TitleScene scene={scene} rtl={rtl} />;
  if (scene.type === 'parallax') return <ParallaxScene scene={scene} rtl={rtl} />;
  return <CounterScene scene={scene} rtl={rtl} />;
};

export const Episode: React.FC<{spec: Spec}> = ({spec}) => {
  const fps = 30;
  const theme = resolveTheme(spec.theme);
  const frames = sceneFrames(spec, fps);
  const els: React.ReactNode[] = [];
  spec.scenes.forEach((s, i) => {
    const hasTr = i < spec.scenes.length - 1 && s.transitionOut !== 'cut';
    els.push(
      <TransitionSeries.Sequence key={s.id} durationInFrames={frames[i]}>
        <Scene scene={s} rtl={spec.rtl} />
      </TransitionSeries.Sequence>,
    );
    if (hasTr) {
      els.push(
        <TransitionSeries.Transition key={s.id + '-t'} presentation={presentation(s.transitionOut)}
          timing={springTiming({config: {damping: 200}, durationInFrames: spec.transitionFrames, durationRestThreshold: 0.001})} />,
      );
    }
  });
  // Light-leak flashes sit OUTSIDE the series (Transition and Overlay cannot be adjacent in TransitionSeries).
  const leaks: React.ReactNode[] = [];
  let cursor = 0;
  spec.scenes.forEach((s, i) => {
    const hasTr = i < spec.scenes.length - 1 && s.transitionOut !== 'cut';
    cursor += frames[i] - (hasTr ? spec.transitionFrames : 0);
    if (theme.lightLeaks && hasTr && (s.transitionOut === 'zoomThrough' || s.transitionOut === 'pushBlur')) {
      leaks.push(
        <Sequence key={s.id + '-leak'} from={cursor - 6} durationInFrames={28} layout="none">
          <LightLeak dur={28} color={s.transitionOut === 'zoomThrough' ? theme.color.highlight : theme.color.accent} tail={alpha(theme.color.secondary, 0.55)} />
        </Sequence>,
      );
    }
  });
  return (
    <ThemeProvider theme={theme}>
    <AbsoluteFill style={{background: theme.color.bg}}>
      <TransitionSeries>{els}</TransitionSeries>
      {leaks}
      <CaptionTrack captions={spec.captions} rtl={spec.rtl} />
      <Vignette />
      <GrainOverlay />
    </AbsoluteFill>
    </ThemeProvider>
  );
};
