// Character.tsx - Remotion component. Drop next to rig.ts. Pass the rig JSON, pose keys and lipsync.py output.
import React from 'react';
import { AbsoluteFill, Img, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { Bone, PoseKey, RigDef, VisemeJson, Shape, blinkStarts, boneCss, children, eyeLook, framePose, lidAt, onTwos, partCss, resolveShape, shapeAt } from './rig';

const ALL: Shape[] = ['A','B','C','D','E','F','G','H','X'];

export const Character: React.FC<{
  rig: RigDef; keys: PoseKey[]; visemes: VisemeJson; haveMouths?: Shape[]; step?: number; scale?: number; x?: number; y?: number; durationInFrames: number;
}> = ({ rig, keys, visemes, haveMouths = ALL, step = 2, scale = 1, x = 0, y = 0, durationInFrames }) => {
  const frame = useCurrentFrame(); const { fps } = useVideoConfig();
  const f = onTwos(frame, step);                                       // everything animates on 2s
  const pose = framePose(keys, frame, fps, step, rig);
  const blinks = React.useMemo(() => blinkStarts(durationInFrames, fps, rig.seed), [durationInFrames, fps, rig.seed]);
  const lid = lidAt(f, blinks, fps);
  const look = eyeLook(f, fps, rig.seed);
  const mouth = resolveShape(shapeAt(visemes, f), new Set(haveMouths), rig.mouth.fallback);

  const renderBone = (b: Bone): React.ReactNode => (
    <div key={b.id} style={boneCss(rig, b, pose[b.id]) as React.CSSProperties}>
      {(b.parts ?? []).map(p => <Img key={p.src} src={staticFile(p.src)} style={partCss(b, p) as React.CSSProperties} />)}
      {rig.eyes.filter(e => e.bone === b.id).map((e, i) => <Img key={'lid' + i} src={staticFile(e[lid].src)} style={partCss(b, e[lid]) as React.CSSProperties} />)}
      {(rig.pupils ?? []).filter(p => p.bone === b.id && lid === 'open').map((p, i) => (
        <Img key={'pu' + i} src={staticFile(p.part.src)} style={{ ...(partCss(b, p.part) as React.CSSProperties), transform: `translate(${look[0] * p.range[0]}px, ${look[1] * p.range[1]}px)` }} />))}
      {b.id === rig.headBone && (
        <Img src={staticFile(`${rig.mouth.dir}/${mouth}.png`)}
             style={{ position: 'absolute', left: rig.mouth.at[0] - b.pivot[0], top: rig.mouth.at[1] - b.pivot[1], width: rig.mouth.size[0], height: rig.mouth.size[1], zIndex: 50 }} />)}
      {children(rig, b.id).map(renderBone)}
    </div>
  );
  const roots = children(rig, null);
  return <AbsoluteFill><div style={{ position: 'absolute', left: x, top: y, width: rig.size[0], height: rig.size[1], transformOrigin: '0 0', transform: `scale(${scale})` }}>{roots.map(renderBone)}</div></AbsoluteFill>;
};
