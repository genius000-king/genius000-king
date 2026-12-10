// Vendors Google Fonts woff2 files into public/fonts (run once: `npm run fonts`).
// Why: in sandboxes/CI with a TLS-intercepting proxy, headless Chrome cannot fetch fonts.gstatic.com
// ("ERR_CERT_AUTHORITY_INVALID") and frames time out on delayRender. Local files are also deterministic.
import {getInfo as arabic} from '@remotion/google-fonts/IBMPlexSansArabic';
import {getInfo as inter} from '@remotion/google-fonts/Inter';
import {getInfo as reemKufi} from '@remotion/google-fonts/ReemKufi';
import {getInfo as amiri} from '@remotion/google-fonts/Amiri';
import {getInfo as mono} from '@remotion/google-fonts/JetBrainsMono';
import {getInfo as alexandria} from '@remotion/google-fonts/Alexandria';
import {getInfo as readex} from '@remotion/google-fonts/ReadexPro';
import fs from 'node:fs';

const jobs = [
  [arabic(), 'IBMPlexSansArabic', ['500', '700'], ['arabic', 'latin']],
  [inter(), 'Inter', ['400', '500', '800'], ['latin']],
  // identity fonts (all OFL-1.1): cinematic Kufi, editorial Naskh, timecode mono, modern display
  [reemKufi(), 'ReemKufi', ['500', '700'], ['arabic', 'latin']],
  [amiri(), 'Amiri', ['400', '700'], ['arabic', 'latin']],
  [mono(), 'JetBrainsMono', ['500', '700'], ['latin']],
  [alexandria(), 'Alexandria', ['400', '800'], ['arabic', 'latin']],
  // house face (knowledge/playbooks/type.md): every reading role
  [readex(), 'ReadexPro', ['400', '500', '700'], ['arabic', 'latin']],
];
const manifest = [];
for (const [info, name, weights, subsets] of jobs) {
  for (const w of weights) for (const s of subsets) {
    const url = info.fonts.normal[w][s];
    const file = `public/fonts/${name}-${w}-${s}.woff2`;
    if (!fs.existsSync(file)) {
      const res = await fetch(url);
      if (!res.ok) throw new Error(`${url} -> ${res.status}`);
      fs.writeFileSync(file, Buffer.from(await res.arrayBuffer()));
    }
    manifest.push({family: info.fontFamily, weight: w, subset: s, file, unicodeRange: info.unicodeRanges[s]});
  }
}
fs.writeFileSync('public/fonts/manifest.json', JSON.stringify(manifest, null, 2));
console.log(`fonts: ${manifest.length} files`);
