---
name: ai-video-generation
description: Generates video shots with AI models (text/image/reference-to-video, first+last frame, video edit) with model routing, prompt craft, consistency control, cost discipline and automatic candidate scoring. Use for shots with method=ai_video, AI B-roll, product shots from packshots, hero inserts, and animatic drafts.
---

# AI Video Generation

> **Paths:** every path in this skill is relative to the framework root (the folder that holds `AGENTS.md`; this file is at `skills/<name>/SKILL.md` there; if you reached it through a symlink or plugin cache, resolve it with `realpath` first). Project files live in the user's workspace under `projects/<slug>/`.

⚠️ **Volatility V3** — models, ids and prices change monthly. Before ANY job: re-verify the model id and price
against `research/07 §2.4b` (verified 2026-12-10) and the provider's live model list. As of that date:
**Sora API removed (2026-09-24)**, **Veo 3.1 preview ids removed from Gemini API (2026-10-22)** → never hard-code them. (E2 → C-07)

## Scope
- IN: routing a shot to a video model, prompt writing, draft→final tiers, candidate scoring, re-roll caps, download/persist discipline, post normalization of AI clips.
- OUT: keyframes and character sheets → `ai-image-generation`; layout-locked shots → `hybrid-previz-to-ai`; grading/matching → `color-typography`; any on-screen text → `motion-design-code`.

## Inputs → Outputs
- In: `shots/<id>/spec.json`, approved keyframe(s) + character/location sheets from `bible/`, budget.
- Out: `shots/<id>/vNNN/{model}_{seed}_{res}.mp4` + sidecar JSON (prompt, params, request id, cost, score); selected take.

## Procedure
1. **Route** the shot (table below). Prefer a **gateway** (Runway API or fal) = one auth/task/poll shape for many models; go direct only for missing features (Omni stateful edit, Seedance 30-ref mode, Luma keyframes). (→ 07§2.4b)
2. **Images first**: approve a keyframe/first frame with an image model using the bible refs (`ai-image-generation` skill). Video is the expensive step. (E4 → 07§1.5)
3. **Write the prompt** with the universal structure (below), paste the character/asset block **verbatim** across shots.
4. **Draft tier × 3 candidates** (Flash/Draft/480–720p) → score (step 6) → promote best to final res. (→ 07§1.11)
5. **Download immediately + checksum** — provider URLs expire (fal media, Kling, Runway 24–48 h). Persist request id BEFORE polling. (→ 07§1.9, §6.6)
6. **Score candidates**: extract frames (start/mid/end + every 1 s), view them, check spec `acceptance`; reject morphing hands/faces, invented text, off-model identity, physics breaks, lighting jumps.
7. **After 3 failed rounds → change approach**, not wording: simplify action, split shot, cut away, switch model, or switch METHOD (hybrid/Blender/code). (→ 07§7.4)
8. **Post**: normalize (`-vf fps=24 -c:v libx264 -crf 14`, audio 48 kHz) → edit → one LUT + grain → upscale LAST.

## Universal prompt structure (→ 07§3.1)
`[shot type + lens] + [subject: who, wardrobe, marks] + [action as time-ordered beats with verbs, trajectory, speed] + [setting] + [lighting/atmosphere] + [style/grade/film stock] + [ONE camera move] + [audio: dialogue/SFX/ambience/music] + [constraints, phrased positively]`
- Add **"single continuous shot, no cuts"** on models that default to multi-shot (Omni, LTX).
- **Audio must be written or it gets invented**: e.g. "ambient only, no music, no subtitles". Seedance syntax: `{}` dialogue, `()` music, `<>` SFX, `【】` subtitles. (E2 → 07§3.1)
- Dialogue: < 8 words per beat, speaker labeled, ≤ 2 speakers per clip.
- Bind references by order and role: "the woman from Image 1", "camera motion of Video 1". (E2)
- Length sweet spot 80–200 words (Kling ≤ 2,500 chars).

## Routing (snapshot 2026-12 — re-verify; → 07§2.4)
| Shot need | First choice | Fallback |
|---|---|---|
| Realistic people, English dialogue ≤ 15 s | Gemini Omni Flash 1.2 | Kling 4.0, Veo 3.1 |
| Action, fights, orbit camera, physics | Seedance 2.5 | Kling 4.0 |
| Product from packshot | Omni / Seedance 2.5 refs | Kling 4.0 ref-to-video |
| Stylized / anime | Kling 4.0 + style ref | Wan 3.0; or animate in code/Blender |
| Long take 15–30 s | Kling 4.0, Seedance 2.5, Wan 3.0 | Omni extend |
| Edit existing footage (swap, relight, remove) | Runway Aleph 2.0 | Luma Modify, Kling edit |
| First/last-frame transition | Omni, Kling `end_image`, LTX-2.5 | Veo 3.1 |
| Cheapest drafts/animatic | Seedance Draft, MiniMax H3 Lite, LTX Fast | — |
| Offline / LoRA / private | LTX-2.5, Wan 2.2 in ComfyUI (rented GPU) | — |

## Rules (MUST)
- **No AI-generated on-screen text, logos, numbers — especially Arabic** (RTL shaping breaks in diffusion). Composite in Remotion. (E5/K treated as failing → 07§1.7)
- **Arabic speech**: no verified quality anywhere. Default = silent/ambient video + Arabic TTS VO; lip-sync only for close-ups via a separate tool; or avoid visible mouths (OTS, cutaways). Native-speaker/ASR check if attempted. (→ 07§1.8)
- References on **every** shot of a recurring character; continuity by first/last frame or previous-clip reference; one LUT per project. (→ 07§4.1)
- Plan shots **3–8 s** for editorial control even when 30 s is available (identity/lighting degrade past ~15–30 s). (E5 → 07§1.3)
- No real-person likeness without release; Seedance bans real-face refs; keep SynthID/C2PA; set platform "AI-generated" labels on upload. (E2 → 07§1.12, §5.6)
- Budget guard: estimate = $/s × seconds × 3 retries; refuse above project cap without approval; log actual cost per request. (→ 07§7.8)

## Defaults (tunable)
| Parameter | Default | Ref |
|---|---|---|
| Generations per keeper | 3 (easy 1.2–2, hard 5–10: hands, text, lip-sync, multi-character) | 07§5.3 (E5) |
| Parallel jobs | 3–5 (semaphore) | 07§6.6 |
| Poll | exponential 5 s → 30 s; timeout 30 min for 30 s clips | 07§6.6 |
| Shot length | 3–8 s | 07§1.3 |
| Characters per shot | ≤ 2 | 07§5.5 |

## Consistency stack (most → least reliable) (→ 07§4.1)
stored identity (Soul ID / Kling Elements / Runway References) → ref-to-video with a 4–6 image character sheet → keyframe-first I2V → first+last frame chaining (`ffmpeg -sseof -0.1` for last frame) → previous clip as reference → extension (drift grows) → LoRA on open models → seed (composition only, not identity).

## Quality gate
- [ ] Model id and price re-verified on the day of the job (V3) and written in the sidecar JSON.
- [ ] ≥ 3 draft candidates scored; frames at start/mid/end + every 1 s viewed by the agent.
- [ ] Selected take: no morphing hands/faces, no invented text, identity on-model against the bible, no physics or lighting jumps, spec `acceptance` met.
- [ ] Files downloaded and checksummed; request id persisted; cost logged.
- [ ] Normalized to the project fps/codec before edit; upscaling done last.

## Failure modes → fixes (→ 07§5.5)
| Symptom | Fix |
|---|---|
| Hands/object contact broken | simpler grip, insert shot, cut away, separate hand shot |
| Effect before cause, vanishing objects | short shot, state cause→effect order, avoid occluding key objects |
| Faces swap in groups | singles/OTS; ≤ 2 refs characters |
| Unrequested music/subtitles | specify audio; repeat prohibition per segment; replace audio in post |
| Daylight jumps between shots | time-of-day + key direction in every prompt; one LUT |
| "4K" looks soft | it's upscaled — Topaz pass last |

## Tools & code
Adapter + generate→poll→download→QC loop and vision scoring: research/07 §6.2–6.5 (fal, Omni call syntax).
Upscale/interpolate/restyle toolbox: 07§4.2. Hybrid control (depth/pose from Blender): `hybrid-previz-to-ai` skill.

## References
research/07 (all; §2.4b verified API table) · 08 (keyframes/consistency) · 11 (control) · 02§13 (camera vocabulary) · 06 (audio)
