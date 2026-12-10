import {Composition, type CalculateMetadataFunction} from 'remotion';
import {Episode, totalFrames} from './Episode';
import {SpecSchema, type Spec} from './lib/schema';
import raw from '../public/data/demo.json';
import {StyleFrameA, StyleFrameB, StyleFrameC} from './styleframes/StyleFrames';

type Props = {spec: Spec};
const FPS = 30;

const calc: CalculateMetadataFunction<Props> = ({props}) => {
  const spec = SpecSchema.parse(props.spec);
  return {durationInFrames: totalFrames(spec, FPS), props: {spec}};
};

const defaultProps: Props = {spec: SpecSchema.parse(raw)};

export const RemotionRoot = () => (
  <>
    <Composition id="Demo16x9" component={Episode} width={1920} height={1080} fps={FPS} durationInFrames={360}
      defaultProps={defaultProps} calculateMetadata={calc} />
    <Composition id="Demo9x16" component={Episode} width={1080} height={1920} fps={FPS} durationInFrames={360}
      defaultProps={defaultProps} calculateMetadata={calc} />
    <Composition id="StyleA" component={StyleFrameA} width={1080} height={1920} fps={FPS} durationInFrames={1} />
    <Composition id="StyleB" component={StyleFrameB} width={1080} height={1920} fps={FPS} durationInFrames={1} />
    <Composition id="StyleC" component={StyleFrameC} width={1080} height={1920} fps={FPS} durationInFrames={1} />
  </>
);
