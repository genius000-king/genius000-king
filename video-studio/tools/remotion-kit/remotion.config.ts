import {Config} from '@remotion/cli/config';

Config.setVideoImageFormat('png');          // PNG frames: no JPEG banding in gradients/grain
Config.setCodec('h264');
Config.setCrf(16);
Config.setPixelFormat('yuv420p');
Config.setColorSpace('bt709');
Config.setChromiumOpenGlRenderer('angle');  // WebGL / HTML-in-canvas friendly
Config.setOverwriteOutput(true);
