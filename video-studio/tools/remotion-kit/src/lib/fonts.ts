import {loadFont as loadArabic} from '@remotion/google-fonts/IBMPlexSansArabic';
import {loadFont as loadInter} from '@remotion/google-fonts/Inter';

// loadFont() registers a delayRender internally, so frames wait for the font.
// Load ONLY used weights/subsets (Arabic needs the 'arabic' subset).
export const arabicFont = loadArabic('normal', {weights: ['500', '700'], subsets: ['arabic', 'latin']});
export const latinFont = loadInter('normal', {weights: ['400', '500', '800'], subsets: ['latin']});
export const fontsReady = () => Promise.all([arabicFont.waitUntilDone(), latinFont.waitUntilDone()]);
