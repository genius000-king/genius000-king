---
name: editing-assembly
description: Assemble and pace the cut — from cleaned VO word timestamps, script beats, shots/b-roll and music to an EDL, then render with transitions, J/L cuts, punch-ins, captions and SFX hooks. Use at gate G6 (assembly), for rough-cut revisions from QC notes, for silence/filler removal, beat-synced montages and shot-length audits.
---

# Editing & Assembly

> **Paths:** every path in this skill is relative to the framework root (the folder that holds `AGENTS.md`; this file is at `skills/<name>/SKILL.md` there; if you reached it through a symlink or plugin cache, resolve it with `realpath` first). Project files live in the user's workspace under `projects/<slug>/`.

> Evidence: `research/03-editing-montage.md`. That report's second pass was interrupted, so its body tags are old-style: [H] → E3/E4, [M] → E5, [L] → K. Cut-priority weights come from C-02-017 [E4]; shot-length history from C-02-011 [E1]. `tools/edit/assemble.py` is **[T]**: a 3-clip EDL with fade, J-cut, L-cut and punch-in rendered to exactly 8.500 s, matching the expected length (ffmpeg 6.1.1, 2026-12).

## Scope
- IN: VO cleanup (silence, fillers, retakes), beat ↔ word alignment, the visual-change schedule, asset choice per slot, the transition budget, J/L cuts, punch-ins, music grid snapping, caption and text timing, the pacing audit, EDL/OTIO, render.
- OUT: mix levels and loudness → `sound-design`; caption typography → `color-typography`; shot design → `visual-direction`; final QC → `qc-review`.

## Inputs → Outputs
- **Inputs:**
  - `audio/vo/*.wav` and word timestamps
  - `script.yaml` with each beat's intent and emotion
  - approved shots from `shots/<id>/vNNN/` and the b-roll library
  - `audio/music/*.wav` and its BPM
  - the format preset
- **Outputs:**
  - `edit/edl_vNNN.json` (the `assemble.py` schema) plus an optional `.otio`
  - `edit/plan_vNNN.json`, giving the reason for every cut
  - `edit/rough_vNNN.mp4`
  - `edit/cuts.json`

## Procedure (edit-decision algorithm, → 03§9)
1. **Audio first.**
   - Transcribe to words (WhisperX) and remove fillers, retakes and dead air.
   - Add 4 ms micro-crossfades and room-tone fill at every audio edit.
   - Rebuild the word timestamps against the cleaned audio.
2. **Align beats to words.** Use fuzzy or forced alignment so every beat gets `t_start` and `t_end`. Sentence boundaries are pauses ≥ 0.25 s.
3. **Music grid.** Detect beats and downbeats (librosa/madmom), then cut the music to the VO length on bar boundaries.
4. **Visual-change schedule.** Walk the VO with intervals drawn from the preset (lognormal, σ ≈ 0.35). Apply the intent multiplier: hook ×0.6, evidence ×1.0, turn/emotion ×1.4, CTA ×0.8. Snap each change point, in this order:
   1. to a sentence or clause boundary within ±0.5 s;
   2. else to a word onset, cutting 2–3 frames early;
   3. if music sync is on, to the nearest downbeat within 0.25 s, biased 1–3 frames early.
5. **Pick the asset for each slot.** Score each candidate as `0.4·semantic + 0.2·mood + 0.15·novelty (no reuse within 30 s) + 0.1·size-variety (≥ 1 step) + 0.1·motion-fit + 0.05·color-continuity`. If nothing passes, fall back to an A-roll punch-in, a text card or a graphic. Trim 6–10 frames from the head and tail of AI clips.
6. **Transitions.**
   - Hard cut by default.
   - Topic change: a 6–8 frame whip or zoom, or a 12-frame dissolve in calm styles.
   - Chapter break: an 18-frame dip to black plus a title card.
   - Emphasis: a 6-frame snap punch-in plus a hit SFX.
   - Reveal: a 1–2 s riser that cuts on the downbeat.
   - Non-hard transitions stay ≤ 20 % of all cuts, never more than 2 in a row.
7. **Text and captions.** On-screen time is `max(1.0, 0.3 + 0.25·words)` s. Start at the word onset −2 frames, animate in over 6–8 frames and out over 4–6 frames.
8. **Write `edl.json` and render** with `assemble.py`. Use integer frames everywhere and round once.
9. **Pacing audit** of the shot-length series:
   - Check ASL, median, the % of shots under 0.5 s, and the longest run of shots within ±15 % of one length.
   - Long-form: never > 8 s without a visual change. Short-form: never > 4 s.
   - Allow one "breath" every 20–40 s.
   - Fix by splitting (punch-in or insert) or by merging shots.
10. **QC.** Run `qc.py --profile shot` on the rough cut, then `contact_sheet.py pairs` around every cut, then the director's notes (see `qc-review`). Versions are immutable.

## Rules (MUST)
- Cut priority (Murch): emotion 51 > story 23 > rhythm 10 > eye-trace 7 > 2D plane 5 > 3D space 4. Sacrifice from the bottom up. (→ C-02-017) [E4]
- Every cut needs a motivation: new information, an emotional shift, rhythm or an attention reset. (→ 03§1 r2) [E4]
- A jump cut needs a ≥ 10–15 % punch-in, a size change of ≥ 1 step, or an angle change of ≥ 30°. Otherwise it reads as a glitch. (→ 03§1 r15) [E4]
- BPM to frames: `frames_per_beat = fps·60/BPM`, giving 12 at 120 BPM @24 and 15 @30. Accumulate positions in float seconds and round each cut once. Rounding per beat makes the cuts drift off the beat. (→ 03§1 r12) [E4, arithmetic T]
- Never zoom past the source's pixels. Above 115 % on a 1080p source only works if the source is 4K. (→ 03§1 r8) [E4]
- Picture lock comes before the final mix, grade or VFX. After lock, only trims that change net duration by ≤ 0 are allowed. (→ 03§1 r21) [E4]
- Convert VFR phone footage to CFR before editing (`-fps_mode cfr -r 30`), or sync will drift. (→ 03§11.1) [E4]
- Never keep warped hands or text from an AI clip. Trim it or regenerate it. (→ 03§14 r8)
- No cut within 2 frames of another cut unless it is an intentional flash frame. No shot shorter than 3 frames unless intentional. (→ 03§11.2)

## Defaults (tunable; mostly E5)
| Param | Long-form talk/explainer | Documentary/essay | Shorts/TikTok | Trailer/hype |
|---|---|---|---|---|
| Visual change interval | 3–5 s (first 30 s: 1.5–3 s) | 4–8 s | 1.2–3 s | 1–2 s → 0.4 s |
| Min shot | 0.8 s | 1.5 s | 0.5 s | 0.25 s |
| Punch-in alternation | 100/112/125 % | 100/105 % slow push | 100/120/135 % | — |
| B-roll coverage | 40–70 % | 60–80 % | 50–90 % | 100 % |
| Non-hard transitions | ≤ 15 % | ≤ 25 % (dissolves) | ≤ 20 % (whip/zoom) | impact-based |
| Pause between sentences | 4–10 frames | 12–24 frames | 2–6 frames | — |
| Caption style | key phrases only | optional | word-by-word, 2–4 words per chunk | titles |
| SFX density | a whoosh or pop on each change | sparse | dense | heavy |

**Frame-level specifics** (at 24 fps; scale by fps/24):
| Cut type | Value |
|---|---|
| Speech cut | 2–4 frames before the next word's onset; tail of 4–6 frames for a natural feel, 2–3 frames for retention-style editing |
| J/L cut | audio lead/tail 6–24 frames, 12 by default; 36–48 frames for an ambience lead-in; never < 4 frames |
| Cut on action | at 30–70 % through the movement; overlap 1–3 frames if it hiccups |
| Dissolve | 12–24 frames (slow: 36–72); never in the middle of a sentence |
| Fade to black | out 12–24 frames, hold 6–12 frames |
| Whip | 3–6 frames of blur, both sides in the same direction; whoosh 3 frames before |
| Speed ramp | over 6–12 frames: 100 % → 20–40 % → 100 %, apex on the beat; needs optical flow or ≥ 120 fps source |
| Freeze frame | 12–48 frames, plus a 1–2 frame flash/SFX and a 1–3 % slow scale |
| Montage | 8–16 shots of 0.5–2 s each, on the beat, escalating |
| Insert | 1–3 s with a 1–5 % push |
| Reaction | 0.5–1.5 s |
| Snap zoom | 6–12 frames, eased (never linear) |

**Rhythm:**
- Never more than 3 consecutive shots within ±15 % of the same length unless the cut is deliberately metric.
- Accent cuts land on bars 1, 5 and 9 and on the drop.
- Hard hits fall on the beat; "feels on-beat" cuts fall 1–3 frames early.

**Silence removal:**
- Threshold −30 to −35 dBFS; minimum gap 0.25–0.35 s; keep 0.10–0.20 s margins.
- Keep sentence pauses of 0.3–0.5 s and paragraph pauses of 0.6–1.0 s.

## Decision rules
- **Content density:** tutorials and essays cannot carry Shorts-level density. More than 15 effects per minute, or stacked zoom + SFX + captions on emotional content, increases fatigue. (→ 03§1 r19)
- **Cross-cutting tension:** shorten the alternation, e.g. 8 → 6 → 4 → 2 s. (→ 03§3)
- **Music under VO:** use the `sound-design` level targets (bed −26 LUFS-S, VO-to-music ≥ 8 LU) rather than 03's raw "duck 18–24 dB" figure. (→ X-023)
- **Assembly engine:**
  - simple cuts, fades and J/L cuts → `assemble.py` (ffmpeg xfade);
  - heavy graphics or captions → a Remotion `<Series>`/`<TransitionSeries>` timeline driven by the same EDL (→ `motion-design-code`);
  - human handoff → OTIO to Resolve.

## Quality gate
- [ ] Duration equals the picture lock ±1 frame (ffprobe).
- [ ] Pacing audit passes: no change-free stretch over 8 s long-form / 4 s short-form; ≤ 3 equal-length shots in a row; a breath every 20–40 s.
- [ ] Transition budget respected; every non-hard transition has its reason in `plan.json`.
- [ ] Frames ±3 checked at every cut: no stray frames, no blinks or half-open mouths, no clipped consonants, no double voices, no media handles exposed.
- [ ] Zooms stay within source resolution; beat hits land within ±2 frames.
- [ ] Full watch at 1.5× for sag, once muted (visual story) and once audio only (sound story).
- [ ] `qc.py` clean: no black frames, no clipping, no unintended freezes.

## Failure modes → fixes
| Symptom | Cause | Fix |
|---|---|---|
| Jump-cut glitch | same framing | punch-in ≥ 10–15 % or alternate 100/112/125 % |
| Metronomic, lifeless | constant intervals | lognormal jitter plus intent multipliers |
| Chaotic, tiring | over-editing | the genre preset and a breath every 20–40 s |
| Pops at cuts | no micro-fades | 2–6 ms fades plus room tone |
| Cuts drift off beat | rounding per beat | accumulate float seconds, round once |
| Stray flash frame | sloppy trim | scene-detect for shots under 3 frames |
| Soft punch-in | zoom past source pixels | cap the zoom or use a 4K source |
| AI clip pops at head/tail | generation artifacts | trim 6–10 frames |

## Tools & commands
- `python3 tools/edit/assemble.py edl.json out.mp4 [--dry-run] [--print-cmd]` [T]. Per clip: `transition{type∈xfade set|cut, dur}`, `audio_offset` (< 0 is a J-cut, > 0 an L-cut), `zoom [s0, s1]`, `mute`. Optional `vo` and `music` with `duck_db`.
- `python3 tools/edit/auto_edl.py words.json broll_dir music.wav vo.wav out_edl.json [--bpm 120] [--fps 30] [--asl 3.5]`. The agent reported this tested; it has not been re-run here.
- Cut detection and checks: `python3 tools/qc/contact_sheet.py shots|pairs VIDEO OUT` [T]

## References
- research/03 §1 rules, §3 cut taxonomy with frame specifics, §4 pacing, §5 music editing, §6 dialogue, §8 automation recipes, §9 edit-decision algorithm, §10 presets, §11 QA checklist, §14 agent rules.
- research/02 C-02-011…017 (shot-length science, Murch).
