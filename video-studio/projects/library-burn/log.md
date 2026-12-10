# library-burn — «ما تبقّى» production log

## Brief → script (G0–G3)
- User ask: a library full of books; suddenly all books and papers fly and burn. Full video with export. Script left to the director.
- Script: 7 shots, 30 s + 2 s title (script/script.md). Act structure: stillness → threat → flight → ignition → fire → aftermath. Ending image carries the theme (the open book survives) without words.

## Compute constraints and the method decision
- 4 CPU cores, no GPU. EEVEE runs only on llvmpipe (40 s for an EMPTY scene) → Cycles CPU.
- No fluid/smoke simulation (bake + volume render would cost days). Fire = shader burn front (glowing edge → char → cut-out) + upright flame cards + ember particles + moving fire lights + one smoke volume.
- All motion is computed keyframes from Python (no physics bake): frame ranges render independently; two processes share the frame folder (placeholders, no overwrite) and resume after a crash.
- Probe on the heaviest frame (520) at 960x540: 7.6 s fixed overhead, 2.35 s per sample; motion blur ~free. → samples per shot: 16 calm, 12 action, 10 fire; OIDN denoise; render at 960x540, upscale to 1080p in assembly (lanczos + light unsharp + grain). Honest: the master is an upscale of a 540p render.

## Director's review loop (what the frames showed, what changed)
1. Set v1: far too dark (moon only). → cool moon-bounce fill, moon 4, exposure +0.8, candle sconces on the shelves (warm pools; the wind snuffs them in S4 so the fire becomes the only warm light).
2. Desk asset was 0.49 m (a coffee table) → wooden_table_02 (0.80 m). Oil lamp asset is 0.80 m (floor lamp) → scaled 0.48. glTF glass/flame alpha read black in Cycles → real glass + emissive flame; the light moved into the flame.
3. Back wall empty → shelf runs either side of the window (one generic `shelf_run` for every wall). 5,563 books, one cover shader (Object Info random → curated leather palette + gold bands).
4. The open book looked blank → procedural printed text block. A "white rectangle" turned out to be the cover placed 0.6 m off by an op-time location bug → set explicitly and verified with a geometry probe.
5. Page turn v1 read as a solid block (Simple Deform bend) → 14 shape keys of an analytic curl (outer edge lags the gutter), cross-faded.
6. Fire v1 blown out: 900 objects, white cone flames, 6×260 W lights → 440 books + 230 pages, flock tightens into a column in S6, flame cards dimmer/ragged, fire lights 95 W, exposure −0.7 in S6 only.
7. S7 lost the book (camera pitched too high) → solved with the angle maths (book at −13° below centre, 32 mm).
8. Grade: Kodak 2383 crushed S7's shadows → neutral look + halation 0.2 + vignette + grain 6 (framework grade.py).

## Sound
- Fully synthesised (audio/design.py): room tone + clock, wind (outside → inside, whistle), page rustle, shelf rattle (420 knocks), rumble, whoosh, flock of 70 wing tracks, snuffed candles, ignition whoomph, fire roar + 1–260 crackles/s, sub boom at frame 540, ash hiss, tension drone, one low D under the title.
- Opening raised from −54 to about −44 LUFS short-term at the master gain: a silent first 3 s reads as broken audio.

## Render v001 (final)
- 720 frames at 960x540, two Cycles processes (forward + reverse shot order), 07:25 → 11:47 UTC (~4 h 20 min, ~21.7 s/frame combined).
- Watchers on a 2 h background limit died twice before the end; the render processes did not. Lesson: a watcher's exit is not the renderer's exit — check processes before assuming a crash.

## Assembly + QC (what failed, what changed)
1. Master pass 1 failed QC: −15.8 LUFS. loudnorm `linear=true` silently fell back to dynamic (input LRA > target, and +10 dB of gain would breach TP), and dynamic mode undershoots a 32 s file.
2. Gain + oversampled limiter reached −14.5, but the limiter took **11 dB** off the climax boom at 22.5 s: the −6 dB pure sub set the whole mix's peak. Fixed at the source: sub −13 dB + saturated body (harmonics a phone can play) + air; crackles −36…−24 dB; shelf knocks capped. Remaining limiting ≈ 6 dB on 100 ms transients.
3. AAC added ~0.7 dB of true-peak overshoot (−1.2 dBTP wav → −0.5 in mp4). Limiter ceiling −2.5 dBFS → **−14.7 LUFS, −1.6 dBTP, LRA 8.1** in both mp4s.
4. 9:16 had SAR 10240:10239 (scale to 1080x608) → `setsar=1`.
5. Desk wood read pink under the lamp → S2/S5 desaturated to 0.8 in assembly. Tried a highlight roll-off on the S6 burn core: it greyed the fire; left as rendered (the white core is shader emission, a v002 fix).
6. Framework fix: `qc.py` gained `--fps` (a 24 fps film failed the 30 fps profile) and `--allow START-END` (title card on black + fade-out flagged as black frames).
- QC (web_16x9 / web_9x16, --fps 24 --allow 29.2-32.0): **PASS**, 0 fails, 0 warns. Luma spikes at 4.0 s and 7.0 s are hard cuts S1→S2, S2→S3.
- Failed masters kept, not overwritten: renders/v001/rejected_audio_qc/.

## Director's verdict on v001 (for v002)
- Strong: S1 moonlit hall, S2 page curl, S3 tremble, S5 the page meeting the lamp, the S6 fire peak (515–548), S7 composition, the title.
- Weak: S4/S6 flock reads as one undifferentiated swarm — no hero book for the eye to follow; the S6 burn core goes near-white (emission too hot); S7 aftermath shows a clean room (no smoke haze, no char on shelves), which undersells the loss.

## Deliverables
- renders/v001/ma_tabaqqa_16x9_v001.mp4 (1920x1080, 24 fps, H.264 + AAC, −14.7 LUFS / −1.6 dBTP measured)
- renders/v001/ma_tabaqqa_9x16_v001.mp4 (16:9 frame over a blurred copy; a true vertical needs its own cameras)
