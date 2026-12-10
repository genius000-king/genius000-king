import {Config} from '@remotion/cli/config';

Config.setVideoImageFormat('png');          // PNG frames: no JPEG banding in gradients/grain
Config.setCodec('h264');
Config.setCrf(16);
Config.setPixelFormat('yuv420p');
Config.setColorSpace('bt709');
Config.setChromiumOpenGlRenderer('swangle'); // no GPU in sandbox; use 'angle' on a GPU machine
Config.setOverwriteOutput(true);
