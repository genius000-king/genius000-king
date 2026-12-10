import {useVideoConfig} from 'remotion';
/** Layout unit: 1u = 1/1080 of the SHORT side. Makes 16:9 and 9:16 share one set of numbers. */
export const useUnit = () => {
  const {width, height} = useVideoConfig();
  const u = Math.min(width, height) / 1080;
  return {u, width, height, portrait: height > width};
};
