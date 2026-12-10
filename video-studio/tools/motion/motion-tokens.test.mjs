// Run: npx tsc motion-tokens.ts --target es2022 --module es2022 --outDir out && node motion-tokens.test.mjs
import assert from 'node:assert/strict';
import * as m from './out/motion-tokens.js';
const close = (a, b, t) => assert.ok(Math.abs(a - b) <= t, `${a} vs ${b}`);
close(m.zeta(m.spr.default), 0.5, 1e-12); close(m.overshoot(0.5), 0.163, 5e-4);
close(m.springAnalytic(10 / 30, {}), 1.155, 0.0035);          // Remotion spring() frame 10 @30
close(m.springAnalytic(10 / 30, m.spr.bouncy), 1.253, 0.0035);
close(m.springAnalytic(5 / 30, m.spr.snappy), 0.830, 0.0035);
close(m.springAnalytic(20 / 30, m.spr.heavy), 1.095, 0.0035);
const b = m.bezier(...m.ease.outExpo); close(b(1e-5) / 1e-5, 6.25, 0.05); close(m.bezier(...m.ease.inOutCubic)(0.5), 0.5, 1e-6);
const ap = m.toApple({}); close(ap.dampingFraction, 0.5, 1e-12); close(ap.response, 0.628, 0.001);
const s = m.fromDurationBounce(0.5, 0.3); close(s.stiffness, 157.9, 0.05); close(s.damping, 17.6, 0.05);
close(m.zetaFromOvershoot(0.163), 0.5, 0.002);
const d = m.staggerDelays(20, { each: 0.1, max: 0.7 }); close(Math.max(...d), 0.7, 1e-9);
const c = m.staggerDelays(5, { each: 0.1, from: 'center' }); assert.equal(c[2], 0); close(c[0], c[4], 1e-12);
assert.equal(m.beatFrame(4, 120, 30), 60); close(m.shutterExposure(180, 24), 1 / 48, 1e-12);
const ae = m.aeEase(m.ease.outExpo, 1, 100); close(ae.outSpeed, 625, 1e-9); close(ae.inInfluencePct, 70, 1e-9);
console.log('motion-tokens TS tests OK');
