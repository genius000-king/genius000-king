---
name: ai-image-generation
description: Generate and control AI images — keyframes/first frames for video, style frames, character hero + turnaround/expression sheets, thumbnails plates, textures/backgrounds — with model routing (Gemini Nano Banana, GPT-Image, FLUX, Seedream, Ideogram, Recraft, Qwen), reference-image consistency, LoRA when needed, and numeric consistency scoring. Use before any image-to-video shot, for storyboards/animatics, and for any recurring character or style bible.
---

# AI Image Generation & Consistency

> **Paths:** every path in this skill is relative to the framework root (the folder that holds `AGENTS.md`; this file is at `skills/<name>/SKILL.md` there; if you reached it through a symlink or plugin cache, resolve it with `realpath` first). Project files live in the user's workspace under `projects/<slug>/`.

> Evidence: `research/08-ai-image-generation-consistency.md`. Claims C-08-001…034 were mostly read from official pages [E2·V3·2026-12]; **re-verify by 2027-03**. Models and prices change monthly, so query the provider before estimating. Scorer `tools/image/consistency_score.py` passed its self-test on CPU (ArcFace + CLIP + Lab palette). [T]

## Scope
- IN:
  - model routing;
  - prompting for stills;
  - multi-reference consistency;
  - edit models;
  - LoRA training decisions;
  - character turnaround, expression and mouth sheets;
  - first frames for image-to-video;
  - numeric consistency gates;
  - transparency, vector and layer outputs.
- OUT:
  - video generation itself → `ai-video-generation`;
  - Blender-conditioned stylization → `hybrid-previz-to-ai`;
  - cartoon puppet assets and rigs → `cartoon-animation`;
  - packaging rubric → `packaging-retention`;
  - text, typography and grading → `color-typography`.

## Inputs → Outputs
- Inputs:
  - `bible/style.md`
  - `bible/characters/<id>/character.json` (identity text block of 60–100 words, outfits, palette of 6–8 hex values with roles, never-list)
  - `shots/<id>/shot.json` (framing, aspect, `ai` block)
- Outputs:
  - `assets/characters/<id>/hero.png`
  - `assets/characters/<id>/refs/*.png` (5–8 single-view crops)
  - `shots/<id>/vNNN/keyframe.png` (+ `lastframe.png`)
  - `scores.json`
  - `receipt.json` with model, version, prompt, seed, refs hashes and cost

## Procedure
1. **Build the bible once.** Write the identity block, outfits, palette roles, lighting/lens rules, never-list, and approved style refs. (→ 08§0a step 0)
2. **Route the engine.** The first matching rule in Decision rules wins.
3. **Create the hero and sheets** (for recurring characters).
   1. Generate 8–16 candidates in neutral light and pick one hero.
   2. From the hero (always passed as image 1), generate a turnaround: front, 3/4, profile and back, A-pose, flat grey, swatches.
   3. Generate a 3×3 expression sheet and a mouth-shape sheet for lip-sync.
   4. Crop the sheets programmatically into 5–8 single views.
   5. Gate each crop with ArcFace ≥ 0.50 against the hero. The 5th view usually drifts, so reject it if it fails. (→ 08§0a step 2)
4. **Per shot.**
   - Pass refs in a fixed order (face, full body, outfit, style) and label them in the prompt.
   - **Always reference the canonical sheet, never the previous output**, to avoid telephone-game drift.
   - Generate at the video model's native ratio and at or above its resolution. (→ 08§0a, §0b-i)
5. **Score.** Run `consistency_score.py` on face, CLIP style and palette. A face fail is a hard fail. Rank the rest by weighted sum, then run the vision rubric from `qc-review`.
6. **Fix or retry.**
   - A palette miss gets an LUT or histogram match, not a regeneration.
   - An identity miss gets more or better refs.
   - After 3 failures, switch method (LoRA or a different model).
7. **Track drift across the film.** Plot each shot's mean ArcFace against the hero. A monotonic drop of more than 0.1 over 20 shots means you re-anchor on the canonical sheet.
8. **Write the receipt** with all parameters and cost. Cache by hash(model, version, prompt, seed, params, refs).

## Rules (MUST)
- **No text that must be correct in a generated image**, in any language and above all Arabic. Leave clean negative space and composite all text in code. No model has a controlled benchmark for correct Arabic rendering. (→ 08§0b-ii, C-08-033) [E5 evidence of failure + policy]
- **Generate keyframes at the video model's native ratio.** Mismatched ratios get stretched or cropped. (→ 08§0b-i r1) [E2/E5]
  - Veo 3.1: 16:9 / 9:16 only.
  - Kling 3.0 Pro: 1920×1080, 1080×1920, 1440×1440.
  - Runway gen4.5 also offers 1104×832 and 1584×672.
- **Keep subjects 8–10 % inside every edge**, because camera moves and drift crop the edges. Reserve the title/lower-third zone as a smooth low-contrast area. No logos or signage in stills. (→ 08§0b-i r3) [E4]
- **First + last frame pairs** use the same refs, lighting direction and colour temperature. The output ratio follows the first frame. Veo 3.1 has no last-frame-only mode. (→ 08§0b-i r4) [E2]
- **Reference mode and keyframe mode can't be mixed** in Hailuo, Seedance or Wan. (→ 08§0b-i r5) [E2]
- **Vertical deliverables get a dedicated 9:16 generation** from the same refs, never an outpaint of 16:9. (→ 08§0b-i r7)
- **Licences:** FLUX.2 [dev] and klein 9B weights are **non-commercial**. klein 4B, Qwen-Image(-Edit) and BiRefNet are Apache-2.0 or MIT. Check before training or self-hosting. (→ C-08-017, C-08-027/028) [E2]
- **Retired IDs:** `gpt-image-1` shut down 2026-10-23. `gemini-2.5-flash-image` shuts down 2027-03-15. The Gemini-API Veo preview IDs are gone. (→ C-08-002/008/032) [E2·V3]
- **Midjourney has no official public API**, so use it for look-dev only, never in automated pipelines. (→ C-08-015) [E5]

## Model routing table (Dec 2026; V3 — re-check)
| Need | Model | Refs | Price (approx.) | Ref |
|---|---|---|---|---|
| Multi-character consistency, fast | Gemini Nano Banana 3 / 2.1 | ≤ 10 object + ≤ 4 character (14 total) | 1K $0.034, 2K $0.050, 4K $0.113, 8K $0.34 (batch halves) | C-08-009/011 |
| Max identity refs and style refs (Google) | `gemini-3-pro-image` | ≤ 6 object + 5 character + 3 style | 1–2K $0.134, 4K $0.24 | C-08-011 |
| Precise edits, transparency, SVG/GIF output | OpenAI GPT-Image 2.5/2.6 | list via `images.edit` | gpt-image-2 1024² ≈ $0.006 / 0.053 / 0.211 (low/med/high) | C-08-001…007 |
| Many refs, JSON/hex prompts, layout boxes | FLUX.2 pro (≤ 8 refs) / FLUX 3 Image (≤ 10 refs, bbox layout) | 8–10 | FLUX 3 ≈ $0.048 at 1K [E5] | C-08-016/019/020 |
| Cheap multi-ref | Seedream 4/5 (fal) | ≤ 10 | ≈ $0.045 [E5] | C-08-022/023 |
| Graphic design and posters | Ideogram 4.0 | style refs; 1 character ref (3.0 only) | $0.03 / 0.06 / 0.10 | C-08-024/025 |
| Vector, logo, flat mascot | Recraft V4 vector | ≤ 10 style refs | $0.08 SVG | C-08-026 |
| Open weights, self-hostable edit | Qwen-Image-Edit-2511 | multi | free weights | C-08-027 |
| Layered PSD-like output / upscaling | Gemini `task="svg_layering"` (3–6 layers) / `task="upscale"` (2K–8K) | — | — | C-08-012 |
| Background removal | BiRefNet (MIT) / fal `birefnet/v2` | — | — | C-08-028 |

## Decision rules (consistency stack; first match wins; → 08§0a)
| Situation | Use |
|---|---|
| ≤ ~30 frames of a character, results needed today | multi-reference edit model: NB Pro (5 character refs), NB3 (4 character + 10 object), FLUX.2/3 (8–10), Seedream (10) |
| Change an existing frame (relight, outfit, re-pose, aspect) | edit model with the frame as image 1 and the instruction "change only X, keep everything else identical" |
| 100+ frames, extreme angles, or per-frame cost matters | **character LoRA**, plus reference edit for outfit and pose |
| A distinctive style across a whole film | **style LoRA** on 30–100 images |
| Face lock inside ComfyUI with no training | PuLID-FLUX / InstantID (SDXL) |
| Mood and look-dev only | Midjourney `--sref` (V6+) / `--oref` (V7) |
| Logo or mascot as vector | Recraft style refs, or OpenAI SVG |

**LoRA recipe** (→ 08§0a step 3):
- **Dataset:** 15–40 character images covering mixed angles, expressions, light, backgrounds and 3 crop levels. Synthetic images from the sheet are fine if each passes the face gate.
- **Captions:** describe what varies, not the identity, and include a `[trigger]` token.
- **Training:** fal flux-2-trainer defaults are 1000 steps at lr 5e-5. Community practice is 80–100 steps per image, rank 16–32, saving every 250 steps and choosing by sample grid.
- **Cost and inference:** about $3–20 per character. Run inference at strength 0.7–1.0.

## Numeric gates (starting thresholds, **UNVERIFIED** until calibrated on 20 known-good/bad frames; → 08§0a step 4)
| Metric | Pass | Review | Fail |
|---|---|---|---|
| ArcFace cosine (InsightFace buffalo_l) against the best ref | ≥ 0.50 | 0.35–0.50 | < 0.35; "no face" on a close-up |
| CLIP ViT-B/32 image cosine against style refs | ≥ 0.80 | 0.65–0.80 | < 0.65 (never use it alone for faces) |
| Palette ΔE76 (k-means dominant colours) | ≤ 15 | 15–25 | > 25 → fix with an LUT |

## Prompt skeleton (stills)
`[shot size, angle, lens mm] of [subject + identity block] [action/pose], [setting], [light: key direction + Kelvin + quality], [palette words + roles], [style block], [composition: subject on right third, left 40% empty smooth gradient for text], [aspect + resolution]`
- Keep the style block identical across the whole film.
- Use colour *words* plus the lighting recipe; hex values are only weakly honoured, except in FLUX.2 JSON prompts.
- Describe what you want instead of using "no X". Use the negative field where one exists.

## Quality gate
- [ ] Ratio and resolution match the target video model's native size.
- [ ] Face, CLIP and palette scores pass, or carry a logged human-review decision.
- [ ] No text, logos or signage in the image; negative space reserved for text.
- [ ] Subject 8–10 % inside the edges; lead room in the direction of the planned camera move.
- [ ] `receipt.json` records model ID, version, prompt, seed, ref hashes and cost; the result is cached.
- [ ] The licence of the model and weights fits the project's commercial use.

## Failure modes → fixes
| Symptom | Cause | Fix |
|---|---|---|
| Face drifts over many shots | chaining previous outputs | always use the canonical sheet; consider a LoRA |
| 5th turnaround view off-model | sheet drift | gate crops at ArcFace ≥ 0.5 and regenerate that view |
| Palette inconsistent | per-generation colour drift | LUT or histogram match to the hero (Reinhard 0.6) |
| Stretched video first frame | ratio mismatch | regenerate at the native ratio |
| Garbled Arabic or signage | the model rendered text | regenerate without text; composite it in Remotion |
| Plastic "AI look" | over-smooth, centred, oversaturated | real lighting recipe, asymmetric composition, restrained palette, grain later |
| Cost blow-up | no cache, too many rerolls | hash cache; 3-try cap, then change method |

## Tools & commands
- `python3 -I tools/image/consistency_score.py --refs hero.png front.png --cands out/*.png --json scores.json` (or `--selftest`) [T]
- Endpoints and schemas: research/08 §0b and §2 model cards; prompt templates for sheets and keyframes: §3; automation, naming and scoring: §7.

## References
- research/08 §0 claims, §0a consistency stack, §0b-i first-frame rules, §0b-ii Arabic, §0b second-pass updates (these supersede the body), §2 model cards, §3 templates, §4 consistency playbook, §5 asset prep, §6 AI look, §7 automation, §8 agent procedure.
