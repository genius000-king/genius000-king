---
name: cartoon-animation
description: Produces consistent, on-model 2D/cartoon/anime animation (mascot explainers, animated story series, short films, anime action shots) with a hybrid pipeline — code puppet rigs, toon-shaded Blender, and tightly-conditioned AI inserts — plus lip-sync from VO. Use whenever a video has recurring illustrated characters.
---

# Cartoon Animation — on-model 2D at scale

> **Paths:** every path in this skill is relative to the framework root (the folder that holds `AGENTS.md`; this file is at `skills/<name>/SKILL.md` there; if you reached it through a symlink or plugin cache, resolve it with `realpath` first). Project files live in the user's workspace under `projects/<slug>/`.

Core insight (→ research/12§1–2): identity drift, line boil and palette drift in AI video are **structural**
(per-frame stochastic diffusion), not prompt problems. So split the problem:
**appearance** is solved once (bible + assets) · **motion** by a deterministic system (rig / 3D / keyframes) ·
**backgrounds** by AI painting + multiplane · **mouths** by timing data (visemes), never by pixels.

## Scope
- IN: character bible and assets, per-shot routing (puppet rig / toon 3D / AI inbetween / ref-conditioned AI / line-driven), multiplane backgrounds, viseme lip-sync, on-model QA.
- OUT: generic image generation → `ai-image-generation`; general Remotion motion → `motion-design-code`; Blender toon shading details → `blender-3d`; VO itself → `sound-design`.

## Inputs → Outputs
- In: `brief.yaml`, `script/script.yaml`, locked VO (`audio/vo/*.wav`), style refs (3–5 images).
- Out: `bible/bible.json` + character assets; per-shot renders `shots/<id>/vNNN/`; QA scores in `receipt.json`.

## Procedure
1. **Bible first — no shot starts without a locked bible** (→ 12§6). Create `bible/bible.json` (schema 12§6.2):
   palette hex per character, line color + width, proportions as numbers, QA thresholds. Generate turnaround,
   expression sheet, mouth chart (A–H, X), hand set with a reference-edit image model; palette-snap; asset QA ≥ 0.9.
2. **Route each shot** with the decision rule (→ 12§5.2):
   ```
   ≤2 characters + simple camera + dialogue          → A  puppet rig (code)
   turns / orbits / crowds / vehicles                  → B  toon-shaded Blender
   one acting beat ≤5 s with approved keyframes        → C  AI first/last-frame inbetween → QA → else A/B
   hero spectacle, budget allows                       → D  ref-conditioned AI video, 3–5 takes → else B
   artist-supplied lines, premium shot                 → E  line-driven + AI colorize
   ALWAYS: backgrounds = AI paint + multiplane; mouths = visemes when speaking on camera
   ```
3. **Audio first** (→ 12§8.4): lock VO → `python tools/animation/lipsync.py <vo.wav> --fps 24` →
   viseme timeline JSON. Arabic: Rhubarb `--recognizer phonetic` (pocketSphinx is English-only).
4. **Animatic** with AI storyboard panels using the approved character refs, timed to VO. Validate pacing before expensive work.
5. **Build puppet (A)**: parts (generate-as-parts / See-through for anime / SAM+inpaint) → rig JSON (10–25 layers,
   pivots, hierarchy, mouth set) → renderer `tools/animation/remotion-rig/` → **rig stress test clip**
   (all poses, extreme rotations, every mouth) → fix seams.
6. **Animate**: pose-keyed timeline + procedural layers (blink, eye-dart, breath, hair spring, lip-sync).
7. **Backgrounds**: plate with style ref → depth → layers → inpaint → multiplane parallax (→ 12§4.3); 10–20% color overlay to light-match characters; paper grain.
8. **Generative inserts (C/D)**: style suffix + action + camera lock + negatives; approved start frame + refs; N=3–5 cheap takes →
   auto-QA → best → upscale → **stepped retime to 2s** → palette lock → composite. Max 2 extension hops.
9. **Composite & grade**: one grain, one LUT, same black/white points; FX sprites (smears, impact frames, speed lines); text in code.
10. **QA every gate** (→ 12§7) and export without frame blending.

## Rules (MUST)
- Never rely on prompts for identity; never let a model redesign a character. (E4 → 12§1.1, §8.14)
- Animate on **2s (12 fps) by default**, 1s for impacts; **never RIFE/frame-interpolate cel animation** — smooth interpolation is the fastest "AI look". (E4·V2 → C-12-017)
- Rhubarb raw cues contain sub-frame blips: apply **min-hold ≥ 2 frames** and step filtering; silence = shape X. (T → C-12-007)
- Seeded randomness only in Remotion (`random(seed)`), never `Math.random`. (E2 → C-12-018)
- Stylize **held frames only** (low strength) — per-frame img2img causes line boil. (E4 → 12§8.14)
- Wrap every video generator behind an adapter; keep refs/assets local (Sora API closed 2026-09-24). (E2·V3 → C-12-002)
- Post cannot fix character drift → re-render/re-condition instead of deflickering a broken take. (E5 used as policy: cheaper)

## Defaults (tunable)
| Parameter | Default | Range | Ref |
|---|---|---|---|
| Character colors | ≤ 6 flat + 1 shadow tone each | 4–8 | 12§6.1 |
| Line width @1080p | exterior 2.5 px, interior 1.5 px | 1.5–4 | 12§6.1 |
| Character height in frame | WS 18% · MS 55% · CU 90% | — | 12§6.3 |
| Blink interval | 2.5–5.5 s random (seeded) | — | 12§6.2 |
| Mouth cue shift | 1–2 frames EARLY | 0–3 | 12§8.15 |
| Generative takes per insert | 3–5 | ≤ 5 then fallback | 12§5.2 |
| Stylization strength (held frames) | 0.2–0.35 | ≤ 0.4 | 12§5.2 |
| QA thresholds | on-model VLM ≥ 0.8 · palette ΔE ≤ 8 · line-width CV ≤ 0.25 | per bible | 12§6.2, §7.6 |

## Quality gate
- [ ] Silhouette recognizable as black fill at 64 px (each character, distinct from cast).
- [ ] Shot gate: VLM on-model ≥ 0.8 on 9 sampled frames; palette ≥ 90% in-gamut of bible; line CV ≤ 0.25; flicker below threshold; holds intact.
- [ ] Lip-sync: mouth closed (X/A) on silences; plosives (P/B/M) closed; no shape held < 2 frames.
- [ ] Fail 3× → fallback to deterministic method (A/B) or held still + camera move. Log it.

## Failure modes → fixes (→ 12§8.15)
| Symptom | Fix |
|---|---|
| Face changes within AI clip | shorter clip, first+last frame, stronger refs, less motion; or puppet face override |
| Colors shift mid-shot | per-frame palette snap / masked color lock |
| Lines boil | stylize held frames only; redraw lines from keyframe |
| Rig joints gap | extend parent art under child; bridge piece |
| Puppet stiff | spring follow-through, moving holds, anticipation, 2s timing |
| Parallax reveals holes | reduce range, inpaint more, add FG blockers |
| Overall "AI look" | simplify, flat shading, 2s timing, paper grain, hand-made FX accents |

## Quality ceilings (be honest with the user — 12§1.10)
puppet ≈ South Park/Archer-lite · toon 3D ≈ Guilty Gear/Arcane-lite with effort · AI keyframes+inbetween = good limited animation for short beats · raw AI video = great 3–5 s hero moments, bad for cast continuity.

## Tools
- `tools/animation/lipsync.py` — audio → viseme JSON at fps [T·rhubarb1.14.0]
- `tools/animation/remotion-rig/` — rig logic + Character component (unit-tested; render-verify before first use)
- `tools/blender/studio_bpy.py` — for approach B scenes; `ai_passes.py` for lineart/depth control
- GPU-only models (See-through ~8–16 GB, ToonCrafter ~24 GB, ToonComposer ~57 GB) need a rented GPU (→ 07§4.3)

## References
research/12 (all) · 05§2 (12 principles) · 05§11 (character basics) · 06§3 (VO) · 08§4 (consistency) · 11§3 (passes)
