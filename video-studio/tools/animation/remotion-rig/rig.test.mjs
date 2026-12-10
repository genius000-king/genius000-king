import * as R from './rig.ts';
import fs from 'node:fs';
import assert from 'node:assert/strict';
const fps = 24, total = 24 * 30;
// determinism
assert.deepEqual(R.blinkStarts(total, fps, 7), R.blinkStarts(total, fps, 7));
assert.notDeepEqual(R.blinkStarts(total, fps, 7), R.blinkStarts(total, fps, 8));
const bs = R.blinkStarts(total, fps, 7); console.log('blinks in 30s:', bs.length, bs.slice(0, 6));
assert.ok(bs.length >= 5 && bs.length <= 14);
// blink states
const s = bs[0]; assert.equal(R.lidAt(s - 1, bs, fps), 'open'); assert.equal(R.lidAt(s, bs, fps), 'half'); assert.equal(R.lidAt(s + 2, bs, fps), 'closed'); assert.equal(R.lidAt(s + 6, bs, fps), 'open');
// on twos
assert.equal(R.onTwos(5), 4); assert.equal(R.onTwos(4), 4);
// eyelook deterministic + bounded
const a = R.eyeLook(100, fps, 3), b = R.eyeLook(100, fps, 3); assert.deepEqual(a, b); assert.ok(Math.abs(a[0]) <= 1.0001);
// pose sampling
const keys = [{ f: 0, pose: { arm: { rot: 0 } } }, { f: 12, pose: { arm: { rot: 90 } } }];
assert.equal(R.samplePose(keys, 12).arm.rot, 90); assert.ok(R.samplePose(keys, 6).arm.rot > 45);
const fp = R.framePose(keys, 5, fps); assert.deepEqual(R.framePose(keys, 4, fps), fp); // held on twos (4,5 identical)
// viseme lookup on REAL lipsync.py output
for (const f of process.argv.slice(2)) {
  const v = JSON.parse(fs.readFileSync(f, 'utf8'));
  for (let i = 0; i < v.durationFrames; i++) assert.equal(R.shapeAt(v, i), v.frames[i].shape, `frame ${i}`);
  console.log('viseme lookup OK', f.split('/').pop(), v.durationFrames, 'frames');
}
assert.equal(R.resolveShape('G', new Set(['A','B','C','D','E','F'])), 'B'); assert.equal(R.resolveShape('X', new Set(['A','B','C','D','E','F'])), 'A');
console.log('ALL OK');
