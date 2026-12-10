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

## Deliverables
- renders/v001/ma_tabaqqa_16x9_v001.mp4 (1920x1080, 24 fps, H.264 + AAC, −14 LUFS / −1.5 dBTP target)
- renders/v001/ma_tabaqqa_9x16_v001.mp4 (16:9 frame over a blurred copy; a true vertical needs its own cameras)
