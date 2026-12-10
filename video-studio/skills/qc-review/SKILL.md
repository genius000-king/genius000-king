---
name: qc-review
description: Technical and creative quality control of video shots, cuts and masters — ffprobe/ffmpeg checks (loudness, true peak, black/freeze/silence, color tags, fps, flashes), contact sheets, the vision rubric, timecoded director notes and stage-gate checklists. Use after any shot/version is produced, before every gate, and before delivery.
---

# QC & Director Review

> **Paths:** every path in this skill is relative to the framework root (the folder that holds `AGENTS.md`; this file is at `skills/<name>/SKILL.md` there; if you reached it through a symlink or plugin cache, resolve it with `realpath` first). Project files live in the user's workspace under `projects/<slug>/`.

> Evidence: `research/15-production-pipeline-qa-agents.md` (C-15-001…027). `qc.py` and `contact_sheet.py` are **[T]**, tested against 10 fixtures on ffmpeg 6.1.1.

## Scope
- IN: deterministic technical QC, frame sampling and contact sheets, the vision-LLM rubric, timecoded notes → tasks → versions, review passes per stage, stage-gate checklists.
- OUT: fixing what QC finds (route each finding to the owning skill); platform specs → `packaging-retention`; color targets → `color-typography`; mix targets → `sound-design`.

## Inputs → Outputs
- Inputs: the file under review, `shots/<id>/shot.json` (the spec), `bible/style_guide.json`, reference images, the previous version (for delta review).
- Outputs:
  - `qc/<file>.qc.json` — from `qc.py`: checks, fails, warns, and a timeline of timecoded events.
  - `qc/sheets/*.jpg` — contact sheets and cut pairs with burned-in timecodes.
  - `qc/<shot>_<ver>.review.json` — the vision verdict.
  - `review/notes_<stage>_vNNN.json` — director notes.

## Procedure
1. **Deterministic first.** Run `python3 tools/qc/qc.py FILE --profile <shot|master|web_16x9|web_9x16|strict_broadcast> [--spec-duration S] --out qc.json --report`. Add `--fps 24` for a film-rate master (profiles assume 30) and `--allow START-END` for intentional black/frozen picture (a title card on black, a fade-out); every allowed interval must be named in the review notes. Exit codes: 0 pass, 1 hard fail, 2 tool error. A hard fail stops here. The LLM never overrules a failed technical gate. (→ 15§1 r5) [T]
2. **Sample frames.**
   - `contact_sheet.py sheet` for every shot (default 3×4 at 1536 px with timecodes).
   - `pairs` around every cut (frames −2…+2).
   - `crop` to zoom wherever text, hands, logos or faces matter.
3. **Vision review in a fresh context.** A separate subagent that is never the generator scores the 9-category rubric (below) and returns JSON only. One call scoring 0–1 with pass/fail was the most consistent and human-aligned judge format. (→ C-15-005) [E2]
4. **Decide.**
   - PASS → mark ready.
   - REVISE → apply the fix route.
   - FAIL → regenerate or change approach.
   - Cap at **3 iterations per shot per stage**. After that, rewrite the brief or spec, or change METHOD; never a 4th re-roll. (→ 15§1 r6)
5. **Director pass on the assembly** (separate passes per stage, below). Write timecoded notes. One note = one actionable change with an owner.
6. **Notes → tasks → new versions.** Never overwrite a version. Only the director closes a note. Re-review only the changed shots plus their neighbouring cuts (delta review). At most 2 review rounds per stage; a third needs a scope change. (→ 15§6B.3)
7. **Master QC.** `--profile master` on the mezzanine, then each platform transcode with its own profile.

## Rules (MUST)
- Loudness and photosensitivity are blocking gates, not polish. (→ 15§1 r10) [E2]
- EBU R128 broadcast: −23.0 LUFS ±0.5 LU (live ±1.0), true peak ≤ −1 dBTP. Short-form < 1 min: max short-term loudness ≤ −18 LUFS. (→ C-15-011, C-15-012) [E2]
- BT.1702-3 harmful flash: opposing luminance swings ≥ 20 cd/m² with the darker image < 160 cd/m², > 3 flashes in 1 s **and** area > 25 % of the screen. Saturated-red transitions are harmful. Patterns: > 5 stripe pairs over > 40 % (static) or > 25 % (moving). (→ C-15-013, C-15-014) [E2]
- `qc.py`'s flash check is a **heuristic triage only**: whole-frame luma, no area, red or pattern test. For compliance use Harding FPA (commercial) or EA IRIS (BSD-3, which does not certify). PEAT is not licensed for TV or film. (→ C-15-015…018) [E2/T]
- `freezedetect` flags intentional holds and low-motion graphics, so allow-list them from `shot.json` rather than treating them as fails. (→ C-15-020) [T]
- Every review note carries `tc` (HH:MM:SS:FF against the reviewed file), shot, category, severity, note, fix and owner. A note without an owner is invalid. (→ 15§6B.2)
- Text accuracy: every on-screen string must equal `shot.json.on_screen_text` exactly. Any extra text or a watermark in a generated plate is a critical fail. (→ 15§6.3)
- Workers never edit the manifest. Status changes come only from the orchestrator or QC scripts. (→ 15§1 r2)

## Technical profile defaults (qc.py)
| Check | Default threshold | Blocking |
|---|---|---|
| Codec/pix_fmt | H.264 High yuv420p (web), ProRes 422 HQ (master) | yes |
| Resolution/SAR | exact W×H, SAR 1:1 (add `setsar=1` after scale+pad) | yes |
| FPS | constant, equal to the manifest fps | yes |
| Duration | ±1 frame (shot), ±0.1 s (master) | yes |
| Color tags | bt709 ×3, tv range | yes |
| Audio | 48 kHz stereo, AAC-LC or PCM | yes |
| Integrated loudness | web −14 ±1 LUFS; broadcast −23 ±0.5 | yes |
| True peak | ≤ −1.0 dBTP (web); ≤ −2.0 conservative. Measure the **encoded** file: AAC added ~0.7 dB of overshoot in library-burn (−1.2 wav → −0.5 mp4) [T] | yes |
| Black frames | any > 0.1 s not in the spec | yes |
| Freeze | > 0.5 s outside allow-listed holds | warn |
| Silence | > 1.0 s at −50 dB inside the programme | warn |
| Clipping | peak at 0 dBFS or flat_factor > 0 | yes |
| Letterbox | cropdetect equals the full frame | yes |
| Flash heuristic | > 3 flashes in any 1 s | yes |
| Captions | parse OK, no overlaps, ≤ 42 chars/line, ≤ 2 lines, ≤ 20 cps | yes |
| Netflix loudness (−27 LKFS dialogue-gated, TP −2) | **UNVERIFIED**: the live page could not be fetched | — |

## Vision rubric (score 1–5 each; JSON out)
The categories are composition, legibility, text_accuracy, on_model, continuity, style_adherence, artifacts, motion_pacing and brand_safety.
- **Critical flags** (any one → FAIL): TEXT_ERROR, WRONG_LOGO, DEFORMED_ANATOMY_FOCAL, OFF_MODEL_PRIMARY, UNWANTED_TEXT_OR_WATERMARK, SAFE_AREA_VIOLATION_TEXT, BRAND_SAFETY, CONTINUITY_BREAK_MAJOR, GLITCH_FRAME.
- **PASS:** no flags, mean ≥ 4.0 and no category below 3. **REVISE:** no flags and mean ≥ 3.0. **FAIL:** otherwise.
- **Fix routes:** prompt_edit | swap_references | regenerate_seed | overlay_text_in_comp | reframe_crop | trim_or_cover_with_cut | grade_in_comp | deflicker | speed_ramp | rewrite_spec | change_approach | human_needed.
- The full prompt is in research/15 §6.3. Keep it byte-identical across calls (prompt caching) and put the variable shot data after it. Cite only the burned-in timecodes. Give at most 8 findings, most severe first. When something is unclear, ask for a zoom crop instead of guessing.

## Review passes per stage (→ 15§6B.1)
- **Animatic:**
  1. A cold read with no sound.
  2. With temp VO: any shot < 0.75 s that can't be read; any shot > 6 s without change.
  3. A text pass: read time ≈ 0.3 s/word + 0.5 s.
  4. A continuity pass: screen direction and eyelines.
  5. On approval, write PICTURE LOCK to the manifest.
- **Rough cut:**
  1. One full watch at 1×, writing notes only.
  2. Cut by cut, frames −2…+2: jump cuts, flash frames, J/L cuts.
  3. Motion: easing, overshoot, jitter, text leaving safe areas.
  4. Cross-shot color match.
  5. `qc.py --profile shot` on every shot.
- **Final:**
  1. `qc.py master` all green.
  2. Spot check the first and last frames, every cut, every title, and a frame every 2 s.
  3. Listen through for VO vs music (ducking 8–12 dB) and clicks.
  4. OCR text proof against the script.
  5. Captions within ±2 frames.
  6. Open each deliverable as a viewer would.

## AI-artifact triage signals (cheap, before vision)
| Signal | How | Status |
|---|---|---|
| Flicker or shimmer | `tblend=all_mode=difference,signalstats`, oscillation of the 2nd difference | [K] not implemented |
| Identity drift inside a shot | CLIP/ArcFace similarity at t vs t+1 s | see `tools/image/consistency_score.py` if present |
| Text corruption | OCR the frames, normalized edit distance ≤ 0.1 against the spec | [K] |
| Stuck generation | `mpdecimate` or frame hash runs | [K] |
| Baked-in bars | `cropdetect` (in qc.py) | [T] |

## Quality gate (stage-gate checklist)
- [ ] G2/G4 design frames: `design_audit.py` hard checks pass (contrast ≥ 4.5 body / ≥ 3 large, all text boxes inside x 60–920, y 250–1440 on 9:16). Advisory results (palette share, type scale, squint rank) are written in the notes. [T]
- [ ] Motion renders: the theme is not `draft` (grey) unless the user approved a grey identity.

Copy the rest from research/15 §6B.4 (Gates 0–9). The director's G0–G8 in `studio-director` maps onto it. Human taste gates: brief, style frames, animatic/picture lock, final. (→ 15§1 r11)

## Failure modes → fixes
| Symptom | Cause | Fix |
|---|---|---|
| Loudness fail on the master but stems are fine | no final limiter or wrong target | `sound-design` loudnorm two-pass at the profile target |
| SAR ≠ 1:1 | scale+pad without setsar | add `setsar=1` |
| Freeze warnings on motion graphics | static holds | allow-list holds in `shot.json` |
| Vision reviewer praises everything | same context as the generator | fresh subagent, critical-flag-first prompt |
| Endless re-rolls | no cap | 3 iterations, then change spec or METHOD |
| Notes ignored | no owner or version | notes JSON with an owner; a new version per fix |

## Tools & commands
- `python3 tools/qc/qc.py FILE --profile web_16x9 --report --out qc.json` [T]
- `python3 tools/qc/contact_sheet.py sheet|pairs|shots|crop VIDEO OUTDIR [--every N] [--threshold 0.4] [--crop-at T --crop x,y,w,h]` [T]
- Design audit of a still: `python3 -I tools/qc/design_audit.py FRAME.png audit.json --out audit.report.json [--strict]` (spec format in the file header; exit 1 = a hard check failed) [T]
- Self-test after any ffmpeg upgrade: `python3 tools/qc/tests/run_tests.py` (≈ 2 min, 10 fixtures) [T]
- Loudness by hand: `ffmpeg -i f -af ebur128=peak=true -f null - 2>&1 | sed -n '/Summary:/,$p'`

## References
- research/15 §0 claims, §1 rules, §2 gates, §3 manifest, §4 orchestration, §5 technical QC, §6 vision QC, §6B director review, §7 delivery, §8 budget, §11 gaps.
