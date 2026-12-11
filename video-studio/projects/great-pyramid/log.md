# «الهرم الأكبر» — production log

## Director's decisions (v001)
- **World, not a diagram.** Khufu sits on a real Giza: gravel plateau → golden transverse dune sea (420×420 displaced grid, NNW wind),
  Khafre + Menkaure, the three queens' pyramids (ruined), mastaba streets half-buried in sand, causeway, basalt temple pavement,
  160 scanned desert boulders (Poly Haven CC0, tinted to limestone). Scale is told by things people recognise.
- **One stone first.** S1 starts on a single block on a wooden sledge (ropes, wet sand, water jars — how they moved it),
  then crashes out to the monument. S2 slams the block onto the sledge (dust, shake, the loudest silence before it).
- **Light is cheated per shot** (sun keyed CONSTANT at cut − 0.5 f): side light outside, the cut face in shadow inside so the
  torches and the blue light-lines read, backlit sunset for the release.
- **Certainty legend.** Known spaces = faint Egyptian-blue fill + bright edge lines; the 2017 Big Void and the 2023 corridor =
  amber, dashed. The lost capstone = amber dashed wireframe.
- **Cutaway** = the east half lifts into the sky while the east bedrock sinks: the section is revealed, not cross-faded.
- **Exploded view** = the west tiers fly outward (top first) so the passage network floats alone; collapse in reverse at ~65 %.
- **Type:** Readex Pro for labels, Alexandria 800 only for hero numbers, Arabic-Indic digits, RTL callouts anchored to 3D points.
- **Egypt without kitsch:** sand gusts carry every cut (right → left, the reading direction), dust motes in light, impact dust,
  heat shimmer on aerials, Khufu's cartouche twice: red ochre in the relieving chambers (the workers' paint), ivory seal at the end.
- **Sound:** maqam Hijaz on D, 120 BPM so every cut lands on the grid; ney, darbuka (maqsum), riq, qanun plucks, D drone.
  Score leaves 1–4 kHz open and ducks inside the chambers for the user's voice-over. Stems delivered separately.

## Self-review notes that changed the film
- v5: sand terracotta-red, white plastic mannequin, a Chinese porcelain vase (wrong culture) → removed; lathe-built zir jars.
- v6: the sun helper takes a math angle, not a compass bearing → the sun stood in the north (impossible at 30° N). Fixed with
  `light_state(compass=…)`.
- v6: section face read as graph paper → faces on x = 0 get a joint-less sawn-stone material.
- flip v1: gallery was abstract stripes → camera pulled out to 44 m, outlines only on the outer/top corbel course.
- composite v1: dust bursts read as cartoon clouds, gusts as "warp speed" → fbm-textured dust and short grains.

## Render
- 1280×720, Cycles CPU, 10 spp + OIDN, motion blur 0.5, two resumable processes (forward/reverse, 0-byte claim files).
- Composite → 1920×1080 (Lanczos + light sharpening), H.264 CRF 15, BT.709 tags. Audio −14 LUFS, ≤ −1 dBTP.

## v001 → v002 (finish only; 3D plates unchanged)
- v001 QC **FAIL**: true peak −0.4 dBTP on the AAC file (the PCM master read −1.9: AAC overshoot ≈ 1.5 dB). Fix: measure TP on the encoded file, limiter ceiling 0.63, loop until ≤ −1.2.
- v001 stems (24-bit) clipped at 0.0 dBFS: pre-limiter stems at master gain exceed full scale. Fix: 32-bit float stems.
- Self-review: the height label «١٤٦٫٦ م» was crossed by its own line and the base label sat on the centre line. Fix: labels pushed out by their projected half-extent; base label at 25 % along the edge.
- v002 QC **PASS**: 1920×1080 24 fps BT.709, −14.4 LUFS, −2.1 dBTP, no black/freeze/silence. Luma spikes at 25.0 s and 42.0 s are intended hard cuts.
- Known, left: the top relieving chamber reads black for ~2 frames before its glow comes on (f902–903).
