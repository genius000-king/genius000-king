---
name: sound-design
description: Voice-over (TTS or human), VO processing, music choice/editing under a music_policy, SFX cue sheets, ducking and the final mix at platform loudness — Arabic (MSA/Gulf) and English. Use for every audio task in a project: VO generation and calibration, music selection, SFX spotting, mixing, loudness delivery and audio QA.
---

# Sound Design, VO & Mix

> **Paths:** every path in this skill is relative to the framework root (the folder that holds `AGENTS.md`; this file is at `skills/<name>/SKILL.md` there; if you reached it through a symlink or plugin cache, resolve it with `realpath` first). Project files live in the user's workspace under `projects/<slug>/`.

> Evidence: `research/06-sound-music-voiceover.md`. Old tags there map like this: [H] → E3/E4, [M] → E5, [L] → K. The broadcast loudness standards were re-verified in research/15 (C-15-011…013) [E2]. Tools: `tools/audio/mix.py` (stdlib + ffmpeg) and `tools/audio/tts_local.py` (Piper).

## Scope
- IN: voice casting, TTS rendering and timing, the VO chain, music by emotion/BPM, music editing, `music_policy`, SFX taxonomy and spotting, ducking, mix levels, loudness deliverables, audio QA.
- OUT: script wording and tashkeel policy → `video-scriptwriting` (shared rules); caption rendering → `color-typography`; picture timing → `editing-assembly`; file-level QC → `qc-review`.

## Inputs → Outputs
- Inputs:
  - `script.yaml` (vo, vo_direction, music_cue, sfx);
  - `brief.yaml` (language/dialect, platform, `music_policy`);
  - the picture-locked timeline or `cuts.json`.
- Outputs, all under `audio/`:
  - `vo/beat_NN.wav` + `vo/timestamps.json`;
  - `music/cue_NN.wav` + `licenses.json`;
  - `sfx/cues.json`;
  - `stems/` (vo, music, sfx, amb);
  - `master.wav` (48 kHz/24-bit);
  - `audio_report.json`;
  - `captions.srt`.

## Procedure
1. **Intake.** Record language (en / ar-MSA / ar-Gulf), platform target, fps and `music_policy ∈ {none, ambience, vocal_only, percussion_only, instrumental_ok}`. (→ 06§13 r1)
2. **Voice casting.**
   - Generate 3 candidate voices from 2 providers on a 30 s test paragraph *in the project's register*.
   - Have a native reviewer score each 1–5 on dialect authenticity, loanwords, rhythm and emotion.
   - Lock the winning voice. (→ 06§8.1)
3. **Render VO per beat.**
   - Chunk at paragraph boundaries, ≤ 1,000–3,000 chars.
   - Use timestamp output where available (forced alignment otherwise).
   - Cache each chunk by hash.
   - Measure every beat with ffprobe and write `measured_s` back to the script. Arabic calibration loop: see `video-scriptwriting`.
4. **Process VO** (chain below). TTS output is already clean, so skip denoise and compress lightly (2–4 dB GR).
5. **Choose music** within `music_policy`: pick BPM by emotion (table), produce 3 candidates and score them, edit to length on bar boundaries, and log licence and prompt.
6. **Spot SFX.** Write `sfx/cues.json` with anchors (onset, peak, end) on frames. Apply the density caps.
7. **Mix.** `mix.py` applies ducking and two-pass loudnorm to the platform target. (→ 06§9)
8. **QA.**
   - `audio_report.json`.
   - ASR WER against the script < 5 %.
   - Listen-through flags, plus a native check for Arabic.
   - At most 2 automatic fix loops, then flag to the user. (→ 06§13 r7)

## Rules (MUST)
- Priority: **intelligible VO > story-critical SFX > music > ambience**. When they conflict, the voice wins. (→ 06§1 r1) [E4]
- Loudness targets:
  - EBU R128: −23.0 LUFS ±0.5, TP ≤ −1 dBTP.
  - Short-form < 1 min: max short-term ≤ −18 LUFS. (→ C-15-011/012) [E2]
  - ATSC A/85: −24 LKFS ±2, −2 dBTP. [E4]
  - Web/social: −14 LUFS integrated, ≤ −1 dBTP. This is practitioner convention; YouTube only normalizes downward. [E4/E5]
- Netflix −27 LKFS dialogue-gated / −2 dBTP is **UNVERIFIED** (the page has moved). (→ C-15-027, X-008)
- Loudnorm is always two-pass: measure, then apply with `linear=true`. Single-pass dynamic mode pumps. For AAC delivery leave TP at −1.5 for codec overshoot, and **re-measure after encoding**. (→ 06§1 r12, §9.4) [E4]
- Never leave digital silence (−inf). Keep room tone at −50 to −60 dBFS. (→ 06§1 r7) [E5]
- Religious or conservative content defaults to **no melodic instruments** (ambience, vocal-only or daf/percussion only). Never put music under Quran recitation. Never AI-synthesize Quran or azan recitation, or imitate a known reciter. Use licensed recordings with permission. (→ 06§8.3) [policy]
- Never clone a voice without consent. Never put artist names in music prompts. Do not use Suno/Udio output for client work unless the current terms for a paid plan allow commercial use: check at the time of use, since the 2025 label settlements changed those terms. (→ 06§13 r9, §14) [E5·V3]
- Arabic Gulf TTS is the weakest link industry-wide; MSA is good. Every Arabic deliverable gets a native listening check, recorded in the report. (→ 06§1 r8, §8.1) [E5·V3]
- Gemini TTS: only ar-EG Arabic is documented, with no Gulf locale. Azure ar-SA voices speak Saudi-accented MSA. (→ 06§14, §8.1) [E2·V3]
- SFX land on the event frame, or 1–2 frames **before** it for whooshes and risers. Never late. (→ 06§1 r6) [E5]

- **TTS gate:** run `tools/audio/vo_check.py` on every TTS beat. CER ≤ 0.05 passes; a beat with digits in the transcript needs a listen. If a word is misread consistently, **reword it**; re-rolling the same word won't fix it. (→ C-06-004, C-06-005) [T]
- **Calibrate WPM on the first real TTS beats** before you lock scene durations. Piper ar_JO runs at about 96 WPM, not 150; a 155-WPM estimate came out 24 % short on the voice and 43 % short on the cut. (→ C-06-001, C-06-007) [T]

## Defaults (tunable; E5 unless tagged)
| Element | Default |
|---|---|
| VO stem (processed) | −18 to −16 LUFS-S, peaks ≤ −3 dBFS |
| Music bed under VO | −26 to −22 LUFS-S alone; duck 4–8 dB (sidechain 3–6 dB on top); in VO-free gaps −20 to −16, ramped over 0.4–0.8 s |
| VO-to-music difference during speech | ≥ 8 LU (comfortable 10–14); VO peaks ≈ 6 dB over music peaks |
| SFX hits | peaks −10 to −4 dBFS; ≥ 6 dB under VO in speech |
| Ambience | −40 to −32 LUFS-S |
| Master | pre-limiter ≈ −16/−15 LUFS integrated, limiter −1.0 dBTP, final −14 |
| LRA | social explainers 3–8 LU; broadcast ≤ 15; cinematic ≤ 20 |
| Pre-key-line silence | 0.3–1.0 s (music dropped, ambience at −40) |
| SFX density | ≤ 3 layers per hit; no SFX on every cut for > 30 s; ≥ 4 whoosh variants in the palette |
| VO lead-in / tail | 0.4–0.8 s / 1.5–3 s, snapped to frames |
| Music fades | in 0.3–1.5 s; out 1–3 s (logo end 2–4 s, log curve); never linear under 0.5 s |
| Panning | VO mono centre; music stereo 100–130 % width with lows < 120 Hz in mono; no widening on VO |
| Reverb | VO dry or 5–10 % small room 0.4–0.7 s with 15–30 ms pre-delay; music hall 1.5–2.5 s |

### VO chain (→ 06§4)
| # | Stage | Setting |
|---|---|---|
| 1 | HPF | 80 Hz 12 dB/oct (male 70–80, female 90–100; TTS 60–80) |
| 2 | Denoise | human recordings only: `afftdn=nr=10:nf=-50`, ≤ 6–12 dB |
| 3 | Subtractive EQ | −2…−3 dB at 200–300 Hz (Q 1.0–1.5); −2 dB at 400–500 if boxy |
| 4 | Compressor | 3:1, attack 10–20 ms, release 80–150 ms, 3–6 dB GR, knee 6 dB |
| 5 | De-esser | 6–8 kHz, 3–6 dB (Arabic /s ʃ χ/: check 4–8 kHz, gentle 2–4 dB) |
| 6 | Presence/air | +2 dB at 3–4 kHz; +1.5…+3 dB shelf at 10 kHz if clean (Arabic: about 1 dB less at 2–3 kHz than English) |
| 7 | Limiter | −1.0 dBTP, lookahead 5 ms, 1–3 dB GR |
| 8 | Normalize | VO stem to −17 LUFS-S |

### Music by intent (→ 06§5.1)
| Intent | Palette | BPM |
|---|---|---|
| Corporate/explainer | light pop-electronic, plucks | 100–120 |
| Tech/SaaS | minimal electronic, arps | 110–128 |
| Launch/hype | cinematic electronic, risers | 120–140 |
| Emotional | piano + strings, pads | 60–80 |
| Documentary | orchestral textures, hybrid | 70–100 |
| Gaming/youth | trap, DnB, phonk | 130–175 (half-time 65–88) |
| Kids | ukulele, marimba | 110–130 |
| Gulf cultural | oud, qanun, nay, daf; maqam Hijaz (drama), Bayati (warm), Rast (heroic), Nahawand (soft), Saba (sad); khaleeji 6/8 ≈ 100–120 | 80–120 |
| Religious/respectful | nasheed-style vocals, ambience or daf only | 60–90 |

Beat math: at 120 BPM, 1 beat = 0.5 s = 15 frames @30 (12 @24) and one 4/4 bar = 2.0 s. Pick a BPM whose beat divides the average shot length. Cut on downbeats with a 10–50 ms crossfade.

### SFX taxonomy (→ 06§6.1)
| Type | Length | Peak (dBFS) |
|---|---|---|
| Whoosh/swish | 80–600 ms (long: 0.6–1.2 s) | −12…−8 |
| Riser | 1–4 s, bar-synced, *end* anchored on the hit | −14…−10, rising |
| Impact/hit | 0.5–2.5 s with tail | −8…−4 |
| Sub drop | 0.8–2 s, 30–60 Hz | −10 (check small speakers) |
| UI click/tick | 20–120 ms | −18…−12 |
| Pop | 50–200 ms | −16…−12 |
| Glitch | 100–500 ms | −14…−10 |
| Shimmer/chime | 0.3–1.5 s | −16 |

## Decision rules
- **Arabic register → voice.**
  - MSA documentary → ElevenLabs v3-class or Azure ar-SA/ar-AE.
  - Gulf dialect → a consented native clone, a Gulf library voice, or the open Habibi-TTS / NAMAA-Saudi; A/B at least 2 of them.
  - Draft or offline → `tts_local.py` (Piper), for timing only, never the final voice.
- **Music arc mirrors the story arc.**
  - Hook: high energy or intriguing minimal.
  - Problem: filtered/minor with no drums.
  - Turn: 0.3–1 s stop-time.
  - Solution: full drums and a lift.
  - CTA: resolve on the tonic.
  - Raise energy by at most +3 dB and one layer per section. (→ 06§5.2)
- **Overrun vs picture.** Edit the music on bar boundaries, or use stems (Demucs `htdemucs_ft`) to drop the melody under VO. Never time-stretch VO more than about ±5 %.
- **Ramadan content.** Soft and warm, iftar ambience, no loud hits. (→ 06§8.3)
- **Platform variants.** Deliver social at −14 and keep a −23/−24 broadcast version when needed.

## Quality gate (→ 06§12.2)
- [ ] Integrated loudness within ±1 LU of the target **after encode**; TP ≤ −1 dBTP; 0 samples at 0 dBFS.
- [ ] No gap > 1.5 s unless intended; room tone continuous.
- [ ] VO intelligible on a phone speaker and earbuds; music clear of VO at 1–4 kHz.
- [ ] Mono sum shows no cancellation (drop < 3 dB).
- [ ] Hits within ±1 frame; captions within ±2 frames of VO.
- [ ] ASR WER < 5 % against the script; native Arabic check logged.
- [ ] `licenses.json` complete; `music_policy` respected; no hidden instruments in "vocal-only" cues.

## Failure modes → fixes
| Symptom | Cause | Fix |
|---|---|---|
| VO buried | music bed too loud or lyrical | bed at −26 LUFS-S, duck 4–8 dB, instrumental or stems without melody |
| Muddy VO | 200–400 Hz build-up | −2.5 dB at 250 Hz |
| Harsh TTS | sibilance | de-ess 6–8 kHz, −3 dB |
| Pumping master | single-pass loudnorm | two-pass with `linear=true` |
| Master lands 1–2 LU under target | `linear=true` silently fell back to dynamic: input LRA above target, or the gain needed would breach TP. Check `normalization_type` in the pass-1 JSON | lower the mix's peak-to-loudness ratio at the source (tame the one peak that sets it), then measured gain + 4x-oversampled limiter; re-measure the encoded file [T: library-burn] |
| Limiter flattens the climax | one sound (a pure sub boom) sets the whole mix's peak | drop it 6–7 dB and add saturated harmonics so small speakers still feel it; measure gain reduction per 100 ms window, keep ≤ ~6 dB [T] |
| TP overs after AAC | codec overshoot | TP −1.5 before encode; re-measure |
| Same whoosh every cut | SFX fatigue | rotate ≥ 4 variants; cap density |
| Late hits | onset anchored instead of peak | anchor `peak` with `peak_ms` in cues.json |
| Dead gaps | digital silence | room tone at −55 dBFS |
| Gulf VO sounds MSA | Azure ar-SA or MSA spelling | dialect orthography plus a dialect voice |

## Tools & commands
- `python -I tools/audio/vo_check.py --script script/script.yaml --vo-dir audio/vo --model-dir <whisper cache> --out qc/vo_check.json` (back-transcription CER and measured WPM per beat) [T]
- `python3 tools/audio/mix.py --vo vo.wav --music music.wav --sfx-cues cues.json --out master.wav [--target-lufs -14] [--tp -1] [--vo-lufs -17] [--music-lufs -26] [--duck-ms 600] [--report report.json] [--mp4-video in.mp4]` (exit 1 if QC fails)
- `python3 -I tools/audio/tts_local.py ...` (Piper; `--tashkeel`, `--strip-diacritics` for A/B tests; voices are untrusted downloads)
- Measure: `ffmpeg -nostats -i f.wav -filter_complex ebur128=peak=true:framelog=quiet -f null - 2>&1 | tail -20`
- Lip-sync for cartoons: Rhubarb `--recognizer phonetic` works on Arabic (see `cartoon-animation`).

## References
- research/06 §1 rules, §3 VO and TTS, §4 chain, §5 music, §6 SFX, §7 silence, §8 Arabic, §9 mixing, §10 code, §12 checklists, §13 agent rules, §14 open questions.
- research/15 C-15-011…013 (verified broadcast standards); knowledge/CONTRADICTIONS.md X-008.
