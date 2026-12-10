import {AbsoluteFill, interpolate} from 'remotion';
import type {TransitionPresentation, TransitionPresentationComponentProps} from '@remotion/transitions';
import {ease} from '../lib/tokens';

/** Custom TransitionSeries presentations. Verified against @remotion/transitions 4.0.549 types:
 *  component receives {presentationProgress(0..1), presentationDirection('entering'|'exiting'), passedProps, children, ...}. */

// 1) zoomThrough: exiting scene zooms past the camera + blurs; entering scene settles from slightly small.
type ZoomProps = {intensity?: number; blur?: number};
const ZoomThrough: React.FC<TransitionPresentationComponentProps<ZoomProps>> = ({children, presentationProgress: p, presentationDirection, passedProps}) => {
  const k = passedProps.intensity ?? 0.55, b = passedProps.blur ?? 22;
  const exiting = presentationDirection === 'exiting';
  const e = ease.inOutQuint(p);
  const scale = exiting ? 1 + e * k : 1 - (1 - e) * k * 0.35;
  const opacity = exiting ? 1 - Math.pow(e, 3) : interpolate(e, [0, 0.7], [0, 1], {extrapolateRight: 'clamp'});
  const blur = (exiting ? e : 1 - e) * b;
  return <AbsoluteFill style={{transform: `scale(${scale})`, opacity, filter: blur > 0.3 ? `blur(${blur}px)` : undefined}}>{children}</AbsoluteFill>;
};
export const zoomThrough = (props: ZoomProps = {}): TransitionPresentation<ZoomProps> => ({component: ZoomThrough, props});

// 2) pushBlur: both scenes slide together (push) with velocity-based DIRECTIONAL blur (SVG feGaussianBlur "bx by").
type PushProps = {direction?: 'left' | 'right' | 'up'; maxBlur?: number};
const PushBlur: React.FC<TransitionPresentationComponentProps<PushProps>> = ({children, presentationProgress: p, presentationDirection, passedProps}) => {
  const dirn = passedProps.direction ?? 'left';
  const e = ease.inOutQuint(p);
  const vel = Math.sin(Math.PI * Math.min(1, Math.max(0, p))); // peaks mid-transition
  const exiting = presentationDirection === 'exiting';
  const vertical = dirn === 'up';
  const sign = dirn === 'right' ? -1 : 1;
  const pos = exiting ? -e * 100 * (vertical ? 1 : sign) : (1 - e) * 100 * (vertical ? 1 : sign);
  const blur = vel * (passedProps.maxBlur ?? 40);
  const id = `pb-${presentationDirection}`;
  return (
    <AbsoluteFill style={{transform: vertical ? `translateY(${pos}%)` : `translateX(${pos}%)`, filter: blur > 0.5 ? `url(#${id})` : undefined}}>
      <svg width="0" height="0" style={{position: 'absolute'}}>
        <filter id={id} x="-10%" y="-10%" width="120%" height="120%">
          <feGaussianBlur stdDeviation={vertical ? `0 ${blur}` : `${blur} 0`} />
        </filter>
      </svg>
      {children}
    </AbsoluteFill>
  );
};
export const pushBlur = (props: PushProps = {}): TransitionPresentation<PushProps> => ({component: PushBlur, props});

// 3) circleReveal: entering scene revealed through an expanding feathered-edge circle from a chosen point.
type CircleProps = {x?: number; y?: number};
const CircleReveal: React.FC<TransitionPresentationComponentProps<CircleProps>> = ({children, presentationProgress: p, presentationDirection, passedProps}) => {
  const x = passedProps.x ?? 50, y = passedProps.y ?? 50;
  const e = ease.inOutQuint(p);
  if (presentationDirection === 'exiting') {
    return <AbsoluteFill style={{transform: `scale(${1 + e * 0.04})`, opacity: 1 - e * 0.25}}>{children}</AbsoluteFill>;
  }
  const r = e * 150;
  const mask = `radial-gradient(circle at ${x}% ${y}%, #000 ${Math.max(0, r - 6)}%, transparent ${r}%)`;
  return <AbsoluteFill style={{WebkitMaskImage: mask, maskImage: mask}}>{children}</AbsoluteFill>;
};
export const circleReveal = (props: CircleProps = {}): TransitionPresentation<CircleProps> => ({component: CircleReveal, props});
