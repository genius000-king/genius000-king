// usage: node gen.js promptfile outprefix
const { chromium } = require('playwright'); const fs = require('fs');
const [,, pf, outp] = process.argv; const prompt = fs.readFileSync(pf, 'utf8').trim();
(async () => {
  const ctx = await chromium.launchPersistentContext(__dirname + '/profile', { headless: false, viewport: { width: 1280, height: 900 }, acceptDownloads: true,
    args: ['--disable-blink-features=AutomationControlled','--no-first-run'] });
  const p = ctx.pages()[0] || await ctx.newPage();
  await p.goto('https://gemini.google.com/app', { waitUntil: 'domcontentloaded', timeout: 60000 });
  const box = p.locator('rich-textarea div[contenteditable="true"]').first();
  await box.waitFor({ timeout: 40000 }); await box.click();
  await p.keyboard.insertText(prompt); await p.waitForTimeout(800); await p.keyboard.press('Enter');
  console.log('sent');
  const t0 = Date.now(); let srcs = [];
  while (Date.now() - t0 < 240000) {
    await p.waitForTimeout(4000);
    srcs = await p.$$eval('model-response img', els => els.map(e => e.src).filter(s => s && (s.startsWith('blob:') || s.includes('googleusercontent')) && !s.includes('=s32') ));
    const busy = await p.locator('[aria-label*="Stop"], .stop-icon').count();
    if (srcs.length && !busy) break;
  }
  await p.waitForTimeout(3000);
  srcs = await p.$$eval('model-response img', els => els.map(e => e.src).filter(s => s && (s.startsWith('blob:') || s.includes('googleusercontent'))));
  console.log('images', srcs.length);
  let i = 0;
  for (const s of srcs) {
    console.log('src', s.slice(0,120));
    let buf = null;
    if (s.includes('googleusercontent')) {
      const full = s.replace(/=[sw]\d+[^/]*$/, '=s0');
      for (const u of [full, s]) { try { const r = await ctx.request.get(u); if (r.ok()) { buf = await r.body(); break; } } catch(e) {} }
    }
    if (!buf) {
      try {
        const img = p.locator('model-response img').nth(i); await img.hover(); await p.waitForTimeout(600);
        await p.locator('model-response button[aria-label="More options"]').nth(i).click(); await p.waitForTimeout(1000);
        const [d] = await Promise.all([p.waitForEvent('download', { timeout: 60000 }), p.locator('[role="menuitem"]:has-text("Download")').first().click()]);
        const f = `${outp}_${i}.png`; await d.saveAs(f); buf = fs.readFileSync(f);
      } catch (e) { console.log('dl fail', e.message); const el = p.locator('model-response img').nth(i); buf = await el.screenshot().catch(()=>null); }
    }
    if (buf) { fs.writeFileSync(`${outp}_${i}.png`, buf); }
    i++;
  }
  const txt = (await p.locator('model-response').last().innerText().catch(()=>'')).replace(/\s+/g,' ').slice(0,300);
  console.log('saved', i, '| text:', txt);
  await p.screenshot({ path: `${outp}_page.png` });
  await ctx.close();
})().catch(e => { console.error('ERR', e.message); process.exit(1); });
