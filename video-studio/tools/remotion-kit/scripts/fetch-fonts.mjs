// Vendors Google Fonts woff2 files into public/fonts (run once: `npm run fonts`).
// Why: in sandboxes/CI with a TLS-intercepting proxy, headless Chrome cannot fetch fonts.gstatic.com
// ("ERR_CERT_AUTHORITY_INVALID") and frames time out on delayRender. Local files are also deterministic.
import {getInfo as arabic} from '@remotion/google-fonts/IBMPlexSansArabic';
import {getInfo as inter} from '@remotion/google-fonts/Inter';
import fs from 'node:fs';

const jobs = [
  [arabic(), 'IBMPlexSansArabic', ['500', '700'], ['arabic', 'latin']],
  [inter(), 'Inter', ['400', '500', '800'], ['latin']],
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
