// arabic_text_test.mjs - visual regression canary for Arabic shaping in headless Chromium.
// Usage:  node arabic_text_test.mjs <font.woff|woff2|ttf> <out.png>
//   e.g.  node arabic_text_test.mjs ./cairo-arabic-400-normal.woff /tmp/ar_canary.png
// Renders 6 rows: (1) normal, (2) letter-spacing .12em, (3) per-letter spans, (4) per-word spans,
// (5) clip-path reveal at 60% (right->left), (6) mixed Arabic+Latin+digits with dir=rtl.
// Then LOOK at the PNG: row 1,4,5 must be joined; rows 2,3 demonstrate breakage.
// Requires: npm i playwright (chromium installed). Tested: Playwright chromium headless, 2026-12.
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.PLAYWRIGHT_PATH || 'playwright'); // PLAYWRIGHT_PATH=/opt/node-tools/node_modules/playwright
import { pathToFileURL } from 'node:url';
import path from 'node:path';
const [font, out = 'ar_canary.png'] = process.argv.slice(2);
if (!font) { console.error('usage: node arabic_text_test.mjs <font> <out.png>'); process.exit(1); }
const url = pathToFileURL(path.resolve(font)).href;
const T = 'بسم الله الرحمن الرحيم';
const letters = [...T].map(c => c === ' ' ? '<span> </span>' : `<span class=i>${c}</span>`).join('');
const words = T.split(' ').map(w => `<span class=i>${w}</span>`).join(' ');
const html = `<!doctype html><meta charset=utf8><style>
@font-face{font-family:AR;src:url(${url})}
body{background:#0B1620;color:#F2EDE4;margin:20px;font:56px/1.6 AR,sans-serif;width:1100px}
.r{direction:rtl;border-bottom:1px solid #345;display:flex;gap:30px;align-items:baseline}
.l{font:16px monospace;color:#8ab;direction:ltr;width:170px;flex:none}
.i{display:inline-block}
</style>
<div class=r><span class=l>1 normal</span><span lang=ar>${T}</span></div>
<div class=r><span class=l>2 letter-spacing</span><span lang=ar style="letter-spacing:.12em">${T}</span></div>
<div class=r><span class=l>3 per-letter spans</span><span lang=ar>${letters}</span></div>
<div class=r><span class=l>4 per-word spans</span><span lang=ar>${words}</span></div>
<div class=r><span class=l>5 clip reveal 60%</span><span lang=ar style="clip-path:inset(-0.3em 0 -0.3em 40%)">${T}</span></div>
<div class=r><span class=l>6 mixed bidi</span><span lang=ar>السعر ١٢٣٤ ر.س — Hello World 2026 (20%)</span></div>`;
const b = await chromium.launch();
const p = await b.newPage({ viewport: { width: 1180, height: 900 } });
await p.setContent(html); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300);
await p.screenshot({ path: out, fullPage: true }); await b.close(); console.log('wrote', out);
