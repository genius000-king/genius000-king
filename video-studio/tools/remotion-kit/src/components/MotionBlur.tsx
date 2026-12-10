import {HtmlInCanvasMotionBlur} from '@remotion/motion-blur';
import {useVideoConfig} from 'remotion';

/**
 * Thin wrapper over the CURRENT recommended motion blur API (<HtmlInCanvasMotionBlur>, Remotion >= 4.0.529).
 * Wrap only moving layers: render cost is ~ `samples` x the wrapped subtree.
 * `disabledInPreview` keeps Studio playback smooth. Falls back to nothing special if disabled.
 */
export const MotionBlur: React.FC<{samples?: number; shutterAngle?: number; disabled?: boolean; children: React.ReactNode}> = ({
  samples = 10, shutterAngle = 200, disabled = false, children,
}) => {
  const {width, height} = useVideoConfig();
  return (
    <HtmlInCanvasMotionBlur width={width} height={height} samples={samples} shutterAngle={shutterAngle}
      disabled={disabled} disabledInPreview
      // IMPORTANT: the output <canvas> is non-positioned by default, so position:absolute siblings (e.g. a Backdrop AbsoluteFill)
      // paint OVER it and the blurred content looks like it vanished. Make the canvas positioned.
      style={{position: 'absolute', left: 0, top: 0}}>
      {children}
    </HtmlInCanvasMotionBlur>
  );
};
