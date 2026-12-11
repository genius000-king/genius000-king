# Finish, sound and QC

## Optical finish (scripts/finish.py)
The finish happens at final size, after the upscale:
1. Lanczos upscale.
2. Unsharp 0.55 at σ 1.2, to bring back crispness.
3. **LED and sun bloom.** Pixels above luma 0.82 are blurred at σ 6 (× 0.55) and σ 22 (× 0.25) and added back.
4. **Warm halation.** Highlights above 0.7 are blurred at σ 14 and tinted toward orange.
5. **Vignette** of about 22 % at the corners.
6. **Grain.** 0.012, half-resolution noise, stronger in the shadows, with fresh noise on every frame, held frames included.
7. H.264, CRF 16, preset slow, yuv420p, **BT.709 tags**, faststart.

These are what make clean Cycles plates feel photographed. Keep them subtle and check the result at 100 %.

**Text and logos.** Render them to an RGBA overlay sequence at final size and composite with `--overlay`.
- Arabic: Pillow with raqm layout, `direction="rtl"`, a real Arabic font (Readex Pro, Alexandria). Never animate per letter and never letter-space.
- Fade in over 6–8 frames. Keep the text clear of the hero's face.

## Original score (no licences, synced to the frame)
Pattern: `examples/beat.py`. Synthesise each voice in numpy/scipy:
- **Kick.** A pitch-dropping sine (46 + 120·e^(−32t) Hz) plus a click.
- **Snare.** Tone, band-passed noise, and three clap bursts 11–23 ms apart.
- **Hats.** High-passed noise; the open hat on the "and".
- **Bass.** Square + saw through a one-pole low-pass sweeping 1980 → 180 Hz, with slight drive.
- **Chords.** E-piano stabs: sine + a 7.1× bell partial + tremolo.
- **Pad and riser.**
- Then a 16th-note swing (+18 ms on the off-16ths), a convolution reverb with a short noise IR, and arrangement by bar from the drop frame `T0 = (f_drop − 1) / fps`.

**Arrange as the story.** Groove → **stop for the gag** (room tone, a switch click, a creak) → return bigger → a button chord on the end card.

**SFX give the character a voice**, all frame-locked with `fr(f) = (f − 1) / fps`:
- servo whines with pitch rising with speed, on every big move;
- whooshes on whips;
- blips on face changes;
- a boot chime;
- ticks on the equaliser.
The reference had none, which is one place we beat it.

Write float32 stems (music, sfx, mix). 24-bit stems at master gain clipped once.

## Mastering
`finish.py --audio mix.wav --lufs -14`:
1. Measured gain.
2. A 192 kHz-oversampled `alimiter` (limit 0.63).
3. Measure **on the encoded AAC file**, because AAC overshoots the PCM by about 1.5 dB. That made the pyramid v001 fail QC.
4. Loop until integrated loudness is within ±1 LU of target and true peak ≤ −1.2 dBTP.

## QC before sending
1. `ffprobe`: resolution, fps, codec, BT.709 tags, duration = frames / fps.
2. Loudness and true peak (printed by the finisher).
3. `--sheet` contact sheet: view it. Also extract a frame at every cut and at the story beat.
4. `look_metrics.py --ref ... --ours` on 3–5 final frames, to catch drift in warmth, background value or hero colour.
5. Watch it once with sound, start to end.
6. **Report honestly.** List what is still below the reference and why. Examples: "animation still more mechanical than the reference", "one set only", "synthesised score below a licensed track", "the wood reads flatter".
