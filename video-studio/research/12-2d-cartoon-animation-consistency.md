# 12 — 2D / Cartoon / Anime Animation with an AI-Driven Pipeline: Consistency, Hybrids, and the Recommended Studio Pipeline

Status: research, December 2026. Audience: the director agent (Claude Code) and the skill-distillation step.
Evidence tags follow `00-methodology/RESEARCH-METHOD.md` §2: `[T·V2·ver]` tested locally; `[E1]` peer-reviewed; `[E2]` official/primary; `[E3]` large-sample data; `[E4]` expert consensus (≥3 independent); `[E5]` single opinion/vendor/marketing; `[K]` background knowledge not verified. Volatility: V1 stable, V2 slow (12 mo), V3 fast (re-verify every 90 days). Legacy [H]/[M]/[L] tags in earlier drafts were converted per the §2 table (H→E4, M→E5, L→K); where a claim was later checked against a primary page it was upgraded to E2 with the date.

---

## Key claims (decision-relevant; see body for detail)

| ID | Claim | Value | Tag | Source |
|---|---|---|---|---|
| C-12-001 | Sora consumer app discontinued | web/app off 2026-04-26; announced 2026-03-24 | [E2·V3·2026-12] | https://help.openai.com/en/articles/20001152 ; https://www.engadget.com/ai/openai-is-shutting-down-its-sora-video-generation-app-211023358.html |
| C-12-002 | Sora API (Videos API, sora-2, sora-2-pro) shut down | 2026-09-24; no 1:1 replacement | [E2·V3·2026-12] (Help Center via search; secondary blogs agree) | https://help.openai.com/en/articles/20001152 |
| C-12-003 | Rhubarb 1.14.0 runs on Linux CLI and emits JSON `mouthCues[{start,end,value}]`, 0.01 s resolution | works; 5 s audio ≈ 9.7 s wall (pocketSphinx) | [T·V2·rhubarb1.14.0] | https://github.com/DanielSWolf/rhubarb-lip-sync/releases |
| C-12-004 | Rhubarb `--recognizer phonetic` produces valid viseme timelines for Arabic speech | works on Piper ar_JO TTS; accuracy per phoneme not measured | [T·V2·rhubarb1.14.0] (works) / [E5·V3] (quality) | local test, `tools/animation/lipsync.py` |
| C-12-005 | Rhubarb pocketSphinx is English-only; use phonetic otherwise | README statement | [E2·V2·2026-12] | https://github.com/DanielSWolf/rhubarb-lip-sync (README.adoc in release zip) |
| C-12-006 | Rhubarb = 6 basic shapes A–F + optional G,H,X; license MIT; output data belongs to user | as stated | [E2·V2·2026-12] | README.adoc / LICENSE.md in release zip |
| C-12-007 | Raw Rhubarb cues include <1-frame blips (min 0.02 s) so min-hold/step filtering is mandatory | min cue 0.02-0.05 s | [T·V2·rhubarb1.14.0] | local test |
| C-12-008 | See-through: single anime image → up to 23-layer PSD with inpainted occlusions; Apache-2.0; weights on HF | Apache-2.0; code+training released 2026-04-14 | [E2·V3·2026-12] | https://github.com/shitagaki-lab/see-through |
| C-12-009 | See-through VRAM | ≈12–16 GB bf16; ≈10 GB offload; ≈8 GB NF4 (1280 px) | [E2·V3·2026-12] (README; untested here) | https://github.com/shitagaki-lab/see-through |
| C-12-010 | See-through does not rig; community tools consume the PSD | StretchyStudio, Anime2.5DRig, PachiPakuGen | [E2·V3·2026-12] | same |
| C-12-011 | ToonComposer code+weights are public; built on Wan2.1-I2V-14B-480P | released 2025-08-15; MIT (HF card) | [E2·V3·2026-12] | https://huggingface.co/TencentARC/ToonComposer |
| C-12-012 | ToonComposer 480p/61 frames needs ~57 GB VRAM | ~57 GB | [E2·V3·2026-12] (via README quote in search; verify on GitHub) | https://github.com/TencentARC/ToonComposer |
| C-12-013 | ToonCrafter: 512x320, ≤16 frames, ~24 GB VRAM (community 10–12 GB), Apache-2.0 | as stated | [E2·V3·2026-12] | https://github.com/ToonCrafter/ToonCrafter |
| C-12-014 | AniDoc expects 14-frame clips, ~14 GB VRAM, Apache-2.0; training code not released | as stated | [E2·V3·2026-12] | https://github.com/ant-research/AniDoc |
| C-12-015 | LVCD: code+weights on SVD base; no license stated | research-only until clarified | [E2·V3·2026-12] | https://github.com/luckyhzt/LVCD |
| C-12-016 | Generic AI inbetweeners (EISAI, AnimeInbet, Runway interpolation) fail on large motion/occlusion/rotation; need redraw | author conclusion Apr 2024 | [E5·V3] | https://yosefk.com/blog/the-state-of-ai-for-hand-drawn-animation-inbetweening.html |
| C-12-017 | Do not RIFE-interpolate cel animation; retime AI output to 2s/3s holds | practitioner rule | [E4·V2] | body §3C/3D; Spider-Verse/Xrd stepped-animation sources |
| C-12-018 | Remotion: Math.random breaks parallel render; use seeded random | docs | [E2·V2·2026-12] | https://www.remotion.dev/docs/using-randomness |
| C-12-019 | Rig logic (bones, blink, eye-dart, on-twos, viseme lookup) is deterministic and passes unit tests; component type-checks | node 22 + tsc | [T·V2·node22] | `tools/animation/remotion-rig/` |
| C-12-020 | Meta Animated Drawings is archived/unmaintained (MIT) | read-only repo | [E2·V2·2026-12] | https://github.com/facebookresearch/AnimatedDrawings |
| C-12-021 | Qwen-Image-Edit-2511 improves character consistency over 2509 | vendor/HF claim | [E2·V3·2026-12] (claim) / [E5·V3] (degree) | https://huggingface.co/Qwen/Qwen-Image-Edit-2511 |
| C-12-022 | Kling Elements / Seedance refs / Veo ingredients improve but do not guarantee cross-shot identity; no cartoon-specific controlled tests found | comparisons are vendor blogs | [E5·V3] | https://www.elser.ai/blog/kling-vs-seedance-vs-veo-for-anime-videos-which-ai-model-wins-in-2026 |
| C-12-023 | Blender 5.x Grease Pencil: motion blur, Pen tool, corner types (5.0); 5.1 changes to fills break some GN Set-Material setups | release notes | [E2·V3·2026-12] | https://developer.blender.org/docs/release_notes/5.0/grease_pencil/ ; .../5.1/grease_pencil/ |
| C-12-024 | Wan 2.2 LoRA practice: use low-noise (or 2.1) LoRAs, apply to both experts; FLF2V native in ComfyUI | community guidance | [E5·V3] | https://comfyui-wiki.com/en/tutorial/advanced/video/wan2.2/wan2-2 ; HF forum thread |
| C-12-025 | Netflix "The Dog & The Boy" (Feb 2023) used image generation for backgrounds of all cuts | official tweet quoted | [E2·V1·2026-12] | https://fortune.com/2023/02/02/netflix-japan-ai-anime-backlash-labor-shortage/ |
| C-12-026 | Critterz: AGC world sales; ~$30M; missed Cannes 2026; Q1 2027 discussed, unconfirmed | trade press + blogs | [E5·V3] | https://variety.com/2026/film/global/critterz-agc-1236736009/ |
| C-12-027 | Guilty Gear Xrd: hand-controlled cel shading, keyframe-only sprite-like animation, 400–600 bones/char | Japanese trade reports | [E5·V2] | https://game.watch.impress.co.jp/docs/news/20150307_691725.html |
| C-12-028 | Reference-edit + part-separation + code rig is the lowest-risk path for on-model dialogue animation | design conclusion | [E5·V3] (inference) | this document |

---

## 1. TL;DR — operating rules

1. **Never ask a video model to invent a stylized character's motion across many shots and expect it to stay on-model.** Identity, line weight, and palette drift are structural, not prompt problems. [E4·V2]
2. **Separate the problems.** Identity/appeal (character design, palette, line) is solved *once* in a controlled asset step. Motion is solved by a *deterministic* system (rig, 3D, or keyframes) or by a *short, heavily-conditioned* generative clip. Backgrounds are solved by image gen + parallax. Sound/lip-sync is solved by timing data (visemes), not by pixels.
3. **Default recommendation by format:**
   - Mascot explainer: **Approach A (2D cut-out puppet in code)** + AI backgrounds + AI-generated props. Cheapest, 100% on-model, unlimited length.
   - YouTube story series: **A + selective D** (puppet for dialogue/wide shots, short reference-conditioned AI clips for "hero" action inserts, then color-matched).
   - 5-10 min short: **A (dialogue) + B (3D-as-2D for any shot needing turns/camera) + D/C inserts** + AI painted backgrounds with multiplane parallax. Budget a human/agent QA loop per shot.
   - Anime action shot (5-15 s): **B (Blender toon on 2s/3s with hand-drawn FX)** or **C/E (AI keyframes + ToonComposer/AniDoc-style inbetween/colorization)**; D only for exploratory previs.
4. **Design the character for animatability first** (section 7): ≤6 flat colors + 1 line color, strong silhouette, no gradients/textures/small patterns/accessories that need physics. Every detail you add is a consistency tax on every generative approach.
5. **Make the machine-checkable artifacts before production:** a style bible JSON (palette hex, line weight, proportions), a turnaround, an expression sheet, a mouth chart, a layered part set. Every shot is QA'd against them (section 8).
6. **Animate on 2s (12 fps) or 3s by default** in cartoon work. Stepped timing hides interpolation artifacts and reads as "drawn." Smooth 24-30 fps interpolation of AI output is the fastest way to look "AI."
7. **Do not depend on one video vendor.** OpenAI announced Sora's discontinuation on 2026-03-24 (web/app off 2026-04-26, API off 2026-09-24) [E2·V3·2026-12]; the Critterz feature missed its May 2026 Cannes premiere and reportedly changed tooling, with Q1 2027 discussed as a target [E5·V3]. Wrap every generator behind an adapter; keep all assets/refs local.
8. **Frame-level post is a last resort.** Deflicker, color-lock and line-weight normalization help, but "post cannot fix character drift" [E5·V3]: re-render/re-condition instead.
9. **Audio drives animation.** Generate/lock the VO first, then derive mouth cues (Rhubarb or forced aligner), blink/eye cues and beat markers from it. Cut animation to the track, never the reverse.
10. **Quality ceiling honesty:** rigged puppets = "South Park / Archer-lite / Cuphead-no"; 3D toon = "Guilty Gear / Arcane-lite" with enough effort; AI keyframes + inbetween = "good limited animation for short, low-complexity motion"; raw AI video = "great for 3-5 s hero moments, bad for cast continuity."

---

## 2. Root causes: why each naive approach fails

### 2.1 Pure AI image-by-image or video generation

| Failure | Technical root cause | Consequence for cartoons |
|---|---|---|
| Identity drift between shots | Each generation samples from a distribution conditioned on a text/ref embedding; refs are soft conditions, not constraints. Video models generate each clip largely independently [E5·V3]. | Costume details, head-to-body ratio, eye shape morph. Cartoons have few features so any change is noticeable. |
| Intra-clip drift | Latent video diffusion/DiT models trained mostly on live action; motion priors pull cel-shaded art toward volume/realism once motion starts [E5·V3] (Kompozy guide; multiple vendor comparisons). | Flat color regions gain gradients, line art becomes inked "photo" edges, faces gain 3D shading. |
| Per-frame flicker (frame-by-frame img2img/vid2vid) | Independent noise per frame; even with frozen seeds, small latent differences amplify at edges. Cartoons are high-contrast flat regions so flips are very visible. | "Boiling" fills, shifting highlights. Early anime vid2vid (Corridor "Rock Paper Scissors," 2023) needed frozen-noise tricks + Resolve deflicker + hand fixes [E5·V3]. |
| Line-weight instability | Lines are 1-3 px high-frequency structure; VAE compression (8x spatial) and step-wise denoising re-draw them every frame. No explicit stroke model. | Line thickness/wobble changes, lines vanish in motion, double lines. |
| Palette drift | Color is a global-ish latent attribute; the sampler re-estimates it; encoder/decoder color shifts; prompts for "red jacket" cover many reds. | Skin and costume hex values wander shot to shot; histogram checks show it clearly. |
| Topology change of drawings | A drawn character is a set of *discrete parts with persistent identity* (eyes, hair clumps). Diffusion has no part identity or correspondence; occlusion/disocclusion is re-hallucinated. Hair clumps, fingers, accessories appear/vanish. | "Morphing," extra fingers, collars that change shape in a turn. ToonCrafter/AniDoc papers explicitly cite large motion & occlusion as failure zones [E5·V3]. |
| Mouth/lip-sync | Generic audio-to-face models are trained on photoreal faces; cartoon mouths have non-anatomical shape vocabularies. | Mouth is mush or shape set differs per frame. |
| Length cap | Clip lengths of ~5-15 s; extension chains accumulate error. | Whole-film generation is a stitch of drifting segments. |

### 2.2 Pure code animation (SVG/Canvas/WebGL procedural)

Root causes of "ugly polygons / clip-art":
- Vector primitives with uniform strokes, perfect geometry, no line-weight variation, no squash/stretch, no overlap/follow-through → reads as "PowerPoint."
- Character design done by programmer rather than by illustration; AI-generated *vector* output (SVG from LLM) is usually crude.
- Linear/ease-in-out interpolation everywhere (the "motion-graphics feel"), no timing contrasts (holds, snaps), no anticipation.
- No acting: poses are the same few states.
- Rigid rigs: rotations about pivots without mesh deformation produce visible joint gaps/cracks.

The fix is NOT to abandon code, but to feed code **good raster/vector art parts** (illustrated by AI, cleaned) and **good motion principles** (holds, 2s timing, smears, arcs, overlap).

### 2.3 Why hybrids win

Hybrid principle: *use the generative model where its failure modes are cheap (textures, backgrounds, single-image art, painterly look, single hero keyframes) and a deterministic system where its failure modes are expensive (identity over time, timing, lip-sync, camera).* The hybrid also gives the agent **numeric handles** (transform curves, frame numbers, hex values) which an LLM director can reason about, edit and QA.

---

## 3. Approaches A–E in depth

### 3A. RIGGED 2D PUPPETS (cut-out animation)

**Concept:** AI generates a *clean, flat-colored* character; it is decomposed into layered parts; parts are rigged in a runtime; motion is keyframed/procedural; mouth is a swap-set driven by viseme cues.

**Quality ceiling:** Good "limited animation" à la South Park, Bee and PuppyCat-lite, Cyanide & Happiness-style, many YouTube explainer channels, Duolingo-style Rive mascots. Great for dialogue, reactions, walking-in-place, gestures. Weak for full-body 3D turns, complex acting with overlapping drawn deformation, action. [E4·V2]

#### 3A.1 Production steps

**Step 1 — Character design for rigging (before any generation).**
- Pose: neutral "A/T-pose-lite" front view with arms slightly away from body, feet apart, mouth closed, eyes open, hair not covering face. This is the "rig pose."
- Separately designed: 3/4 left & right, side, back (for turnaround) — but a cut-out rig usually only supports front, 3/4 (via head-swap sets) and profile (via swap set). Budget **view-sets**: each view is its own mini-rig (head views are most important: front, 3/4L, 3/4R, profile).
- Rules: flat colors, constant-width outline in a darker hue (not black if soft look), no fabric pattern, no semi-transparent parts.

**Step 2 — Generate the master art.**
- Use a reference-edit model (Qwen-Image-Edit-2511 — improved character consistency, built-in LoRA support [E2·V3·2026-12]; Nano Banana-class editors; FLUX Kontext-class editors; Midjourney --cref/--sref/omni-ref for exploration) or a trained character LoRA (Flux / Qwen-Image / SDXL anime). Generate: front view, 3/4, side, back, expression sheet (8-12 expressions), hand poses (open, fist, point, grip), mouth chart.
- Choose models that produce a *clean* line + flat color; prompt "flat cel colors, no gradients, plain white/green background, uniform outline." Post-fix: quantize palette to the bible's hexes (k-means / nearest-palette mapping in Python), upscale w/ line-preserving upscaler (e.g., Real-ESRGAN anime variant) and re-quantize.

**Step 3 — Part separation (the "layering" step) — the biggest 2026 change.**
Options, in order of automation:
1. **See-through** (shitagaki-lab, SIGGRAPH 2026): single anime illustration → layered PSD with up to 23 semantically named layers (front hair, back hair, face, eyebrow, eyelash, eyewhite, irides, mouth, nose, ears, neck, topwear, handwear, bottomwear, legwear, footwear, tail, wings, objects, plus an inpainted head base) including *occlusion completion* [E2·V3·2026-12]. **Verified 2026-12 on the repo README:** license **Apache-2.0** (weights license not separately stated — check HF cards before commercial use); inference + training code released (training 2026-04-14); weights on Hugging Face (LayerDiff 3D, fine-tuned Marigold depth, SAM body-parsing; NF4 quantized variants auto-download); **VRAM ≈12–16 GB bf16 at 1280 px, ≈10 GB with group-offload (1.5x slower), ≈8 GB with NF4 or block-swap** [E2·V3·2026-12]. Hands-on: Python 3.12, PyTorch 2.8, CUDA 12.8, ~14 GB downloads, ~2 min inference on a 96 GB card [E5·V3]. Failure cases: ponytails merge into back hair, footwear layer missing from PSD, struggles with frills, props over face, extreme perspective, chibi, semi-transparent FX [E5·V3]. It automates segmentation + inpaint, NOT rigging; the README names community tools that consume its PSD: StretchyStudio (browser auto-rig), Anime2.5DRig (PSD → animated 2.5D avatar), PachiPakuGen (generates blink/lip-sync materials), PNGAL [E2·V3·2026-12]. Not tested here (no GPU in this container).
2. **Qwen-Image-Layered** (Alibaba, arXiv 2512.15603, Dec 2025): decomposes an image into variable RGBA layers; coarser than See-through for faces (about 3 groups) but generic (works on non-anime, props, scenes) [E4·V2]. ~40 GB BF16 per hands-on [E5·V3].
3. **Bunraku** (arXiv 2607.27348): trains Qwen-Image-Layered-derived model on ~10K Live2D models with an 8x32 Live2D taxonomy to output an editable Live2D character [K·V3] (search snippet only).
4. **Generate parts directly**: prompt an editor with "isolated head, neutral, on green screen" / "left arm only with sleeve" using the master sheet as reference; or generate the character *already as an exploded parts sheet* ("character part sheet, each part separated on white"). More tedious but controllable; works well for simple mascots.
5. **SAM2 / SAM3 + inpainting**: segment by clicking, inpaint occluded areas with the editor (Qwen-Image-Edit / FLUX Fill). Python-scriptable: the agent can compute masks by point prompts at known landmarks.
6. **Manual** in Photopea/Krita/GIMP (rarely needed but best fallback).

Agent rule: after decomposition, **always verify each layer on a checkerboard AND on a contrasting background** (black-on-transparent legwear looked "missing" in one test [E5·V3]); check occluded areas are inpainted (e.g., arm-behind-torso, neck under head, hair behind face).

**Step 4 — Part inventory for a standard humanoid cut-out (minimum viable):**
- Head group: head-base, hair-back, hair-front (+ bangs separate if they move), ears, eyebrows (L/R), eyes (L/R: white + iris/pupil + upper lid + lower lid, or one "eye state" swap-set), nose (optional), mouth swap-set, face-extras (blush, sweat drop, tears, anger vein = toggled sprites).
- Torso group: neck, torso, pelvis (hip cover), tail/cape/ties as separate parts.
- Arms: upper arm, forearm, hand (hand swap-set: open, relaxed, fist, point, grip, thumbs-up) × 2.
- Legs: thigh, shin, foot × 2 (for walking). For talking-head mascots, legs can be one block.
- Accessories: held props separate layers, with their own pivots.
Use z-order table; keep it in the rig JSON.

**Step 5 — Pivot points and hierarchy.** Define pivots at anatomical joints and *name them in the rig config*:
- Root (between feet) → hips → spine/torso → neck → head.
- Shoulder pivot at the arm-socket (inside the torso overlap region), elbow at the forearm overlap midpoint, wrist at the hand's cuff.
- Hair pivots at the attachment point on the skull (so hair lags).
- Overlap rule: each joint overlaps by ≥15-20% of the child part's width and the **parent part's artwork must extend beyond the visible seam** so rotation doesn't reveal gaps (inpainted overlap area from See-through helps).
- Head pivot at the base of the skull/neck; add a *second* pivot-less "squash" transform for head squash/stretch.

**Step 6 — Mesh deformation (where cut-out becomes "alive").** Pure rigid parts look stiff. Add:
- Mesh grid on torso, hair clumps, cloth (Spine/DragonBones/Live2D/Rive all do mesh + bones/weights). Use for breathing (torso scaleY 1.0→1.02), cloth sway, hair flow, squash/stretch.
- In code (Remotion/SVG/Canvas/WebGL): PixiJS Mesh/SimplePlane or a tiny WebGL warp with a control-point lattice; or SVG `feDisplacementMap` (cheap, low quality). In Remotion, WebGL is rendered per-frame via `@remotion/three` or a canvas; keep deterministic (no wall-clock; drive everything from `useCurrentFrame()`).

**Step 7 — Runtime choices.**

| Runtime | Strengths | Weaknesses | Use when |
|---|---|---|---|
| **Remotion + SVG/Canvas/Pixi (custom rig JSON)** | Full code control, deterministic frame rendering, agent can edit JSON, easy in video pipeline, free | You build the rig runtime; mesh warping is DIY | Default for the studio; mascot explainers; series |
| **Spine** (Esoteric) | Mature skeletal + mesh + IK + constraints; runtimes in JS (pixi/canvas/WebGL); animation export JSON; Rhubarb→Spine tooling exists [E5·V3] | Paid license for editor; JS runtime license (Spine Runtimes License requires a Spine license) | When you want a professional rig authored once and rendered headless |
| **Rive** | State machines, blend; web runtime; real-time viseme-driven talking mascots (Duolingo-style) are an established pattern [E5·V3]; deterministic render via canvas | Editor is GUI (no agent authoring easily); .riv binary | Interactive/real-time mascots; app embedding |
| **Live2D Cubism** | Best 2.5D face/hair/body parallax from single illustration; huge ecosystem, auto-parameters | Cubism SDK licensing; rigging is GUI-heavy; parameter art-mesh work | VTuber-grade talking characters; See-through → Live2D pipeline |
| **DragonBones** (open-source, effectively dormant) | Free, Spine-like | Less maintained | Only if free needed |
| **Moho / Toon Boom Harmony / Adobe Character Animator** | Best authoring; Moho Switch layers & smart bones; Harmony deformers; Character Animator has webcam/audio lip-sync, "Ah, D, Ee, F, L/N, Oh, R, S, Uh, W-Oo, M/B/P" viseme set [E5·V3] | GUI-driven; hard for an agent to drive; export via render | Human-supervised polish; commercial-grade output |
| **Blender 2D (Grease Pencil / armature on image planes)** | Free, scriptable (bpy), same pipeline as approach B, camera/parallax built in | Cut-out rigs in Blender are less ergonomic than Spine | When project already uses Blender |

Recommended default for the agent: **custom JSON rig rendered in Remotion** (PixiJS or Canvas2D + simple mesh) for full automation, with Spine as the "pro rig" upgrade path when a human rigger is available.

**Step 8 — Mouth chart / lip-sync.**
- Classic Preston Blair chart: AI-E, O, U, FV, L, MBP, WQ, etc. (≈10). Rhubarb Lip Sync uses 6 basic shapes (A-F) + 3 optional (G, H, X) [E4·V2]. The A-F set: A = closed (MBP), B = slightly open w/ clenched teeth (consonants K,S,T, EE), C = open (EH, AE), D = wide open (AA), E = rounded (AO, ER), F = puckered (UW, OW, W); G = F/V (teeth on lip); H = L (tongue up); X = idle/silence (closed relaxed) [E2·V2·2026-12]. 
- Generate the mouth set **as separate sprites in the character's style** with the editor model: "same character, same camera, mouth shape D (wide open) etc." Then **composite only the mouth region** into the head base — i.e., mouths are swap layers anchored to a mouth pivot; this guarantees the rest of the face never changes. Check each mouth in the palette check.
- Pipeline: `rhubarb -f json --extendedShapes GX -r phonetic|pocketSphinx dialogue.wav -d transcript.txt -o cues.json`. PocketSphinx is English-only; use `-r phonetic` for other languages (less precise) [E4·V2]. Output cues: `{start, end, value}`. Convert to a frame array: at 24 fps, `frame = round(t*24)`; **hold each mouth ≥ 2 frames (on 2s: change mouth only on even frames)**; collapse 1-frame blips; apply "anticipation": shift mouth cues 1 frame earlier than audio (audio lag perception) [E4·V1].
- Alternative: forced alignment (Montreal Forced Aligner, WhisperX word timings + g2p → viseme map) or TTS-provided visemes (Azure/ElevenLabs/OpenAI timing data) [E5·V3].
- Emphasis layer: head nods/eyebrow raise on stressed words (word-level energy peaks from audio RMS / pitch). Without this, the puppet reads dead even when the mouth is perfect.
- Avoid AI lip-sync models for cartoon faces (Hedra, Kling lip sync, etc.): they work best on semi-real/anime-ish faces in generated video, with variable fidelity [K·V3]. Use them only for D-style clips; for puppets, viseme swap is more consistent.

**Step 9 — Blink / eye cycles / micro-motion (the "alive" layer).**
- Blink: every 2-6 s random (seeded), closing 2 frames (on 2s: 1 key), closed 1-2 frames, open 2-3 frames; skip blink during big head turns; blink on head-turn start (natural). Use eyelid swap-set: open, half, closed (3 sprites).
- Eye dart (saccade): iris offset ±(5-12% of eye width) every 1-3 s, hold for 8-24 frames; look at conversation partner/object; lead head turns with the eyes by 2-3 frames.
- Breathing: torso scaleY sine 0.5-1% at 0.2-0.3 Hz; shoulders ±1-2 px.
- Idle sway: pelvis x ±1-2% w/ 3-4 s period; hair lag 3-6 frames.
- "Moving hold": never hold a pose absolutely still > 12 frames; add 1-2 px drift on 2s steps.

**Step 10 — Secondary motion & principles.**
- Overlap/follow-through: children rotate with phase lag of 2-4 frames relative to parent (spring: `x'' = -k(x - target) - c x'`, k≈120-200, c≈10-18 at 24 fps for hair; heavier for cape).
- Squash & stretch on head/torso at accents (±4-8%).
- Anticipation 3-6 frames before big moves; settle with 1-2 overshoots.
- Timing: hold poses 4-12 frames on 2s; use "snap" easing (cubic-bezier(0.2,0,0,1)) for entries; avoid `ease-in-out` everywhere.
- Arcs: arms/hands move on arcs; use two-bone IK (`law of cosines`) for hands reaching props.
- Smears/multiples: for fast arm swings, swap to a smear sprite for 1 frame (AI-generated smear versions possible).

**Step 11 — Acting via pose library.** Predefine 8-15 *keyposes* (neutral, talk-A, point, shrug, arms-cross, laugh, surprise, sad slump, run-start, etc.) as joint-angle dictionaries. The director agent composes shots as `[(frame, pose, ease)]` arrays + procedural layers (blink/breath/lip-sync/eyedart). This is highly LLM-friendly.

#### 3A.2 Concrete Remotion rig architecture (drop-in code, tested logic)

Files (in the repo): `/home/user/genius000-king/video-studio/tools/animation/remotion-rig/rig.ts` (pure logic; **unit-tested** with `node --experimental-strip-types rig.test.mjs en_vis.json ar_vis.json` → "ALL OK", incl. viseme lookup against real `lipsync.py` output) and `Character.tsx` (Remotion component; **type-checked** with tsc --strict against remotion/react types, not rendered here) [T·V2·node22.23+tsc]. Lip-sync timeline comes from `/home/user/genius000-king/video-studio/tools/animation/lipsync.py` (section 3A.3b).

**Architecture (bones as nested transforms):**
- A rig is JSON (`RigDef`): `bones[]` each with `id`, `parent`, `pivot` (joint position in *root rest-pose image coordinates*, i.e. pixels in your master character image) and `parts[]` (sprite `src`, top-left `at` in the same root coordinates, `size`, `z`).
- Rendering = recursive `<div>` per bone: positioned at `pivot − parent.pivot`, `transform-origin: 0 0` (so rotation is about the joint), `transform: translate() rotate() scale()` from the frame's pose; children are nested inside, so rotating a shoulder carries the elbow/hand. Parts sit inside their bone at `at − pivot`. No per-frame layout math beyond this → deterministic and cheap.
- Pose = `Record<boneId,{x,y,rot,sx,sy}>` of **deltas from rest**. Final pose = keyed pose (`samplePose` with snap easing) + additive idle layers (`breathPose`, `swayPose`) + overlap bones (`followRot`), all evaluated at `onTwos(frame)` → the whole character holds on 2s.
- **Determinism:** never `Math.random()`/`Date.now()`/stateful springs. Remotion renders frames in parallel browser tabs and out of order; Math.random breaks the final render, and Remotion's seeded `random()` is the documented fix [E2·V2·2026-12, remotion.dev/docs/using-randomness]. `rig.ts` ships its own mulberry32 `prng(seed)` so the same logic runs in node tests. Blink/eye-dart schedules are pure functions of `(seed, frame)`.
- **Overlap/follow-through without state:** `followRot` samples the *parent's keyed rotation `lag` frames earlier* (two delayed samples blended 70/30) and scales by `gain` → hair/tail/cape lag the head with no simulation history. Set per-bone `lagFrames` 3-6, `gain` 0.4-0.8.
- **Blink:** `blinkStarts(total, fps, seed)` → sorted start frames (gaps 2.5-5.5 s, ~12% double-blinks); `lidAt` returns `open|half|closed` (half 2f, closed 2f, half 2f at 24 fps, scaled for other fps). Swap sprites (`eyes[i].open/half/closed`); hide the pupil sprite while not open.
- **Eye dart:** `eyeLook` returns a [-1,1]² offset, holds 0.35-1.25 s, 35% chance to re-center, 2-frame snap; multiplied by `pupils[i].range` px.
- **Mouth:** `shapeAt(visemeJson, frame)` (binary search over the run-length `runs`) → `resolveShape` (falls back G→B, H→C, X→A if you did not draw those) → `<Img src={mouthDir/<shape>.png}>` anchored in the head bone so it turns/squashes with the head.
- **Known limitation:** nested transformed `div`s create stacking contexts, so `z` only orders parts *within* a bone subtree. If a hand must pass between torso and arm layers of different subtrees, flatten: render parts as siblings in a z-sorted list and apply each bone's *world matrix* (compose parent transforms in code) instead of nesting. Keep nested mode as default (simpler); switch only when needed.
- **Pixel quality:** export parts at 2x, scale down; avoid sub-pixel rotation shimmer on 1-px lines (render at 2x output then downscale with ffmpeg, or keep line ≥2 px).

**Minimal usage:**
```tsx
// Composition.tsx
import {Character} from './Character';
import rig from './mira.rig.json';            // RigDef
import visemes from './line01.vis.json';      // from lipsync.py --fps 24 --step 2
import {PoseKey, easeSnap} from './rig';

const keys: PoseKey[] = [
  {f: 0,  pose: {}},                                              // rest
  {f: 24, pose: {armR: {rot: -70}, forearmR: {rot: -25}, head: {rot: 4}}, ease: easeSnap},  // wave up
  {f: 40, pose: {armR: {rot: -60}, forearmR: {rot: 25}}},                                     // wave out
  {f: 72, pose: {}},
];
export const Scene = () => <Character rig={rig as any} keys={keys} visemes={visemes as any}
                                      durationInFrames={visemes.durationFrames} scale={0.9} x={300} y={80}/>;
```
Rig JSON skeleton (pivots in master-image pixels):
```json
{"name":"mira","fps":24,"size":[1200,1800],"seed":7,"headBone":"head",
 "bones":[
  {"id":"hips","parent":null,"pivot":[600,1000],"parts":[{"src":"mira/pelvis.png","at":[470,950],"size":[260,200]}]},
  {"id":"torso","parent":"hips","pivot":[600,980],"parts":[{"src":"mira/torso.png","at":[450,640],"size":[300,360]}]},
  {"id":"head","parent":"torso","pivot":[600,660],"parts":[{"src":"mira/head.png","at":[430,330],"size":[340,360],"z":5}]},
  {"id":"hairBack","parent":"head","pivot":[600,420],"parts":[{"src":"mira/hair_back.png","at":[400,300],"size":[400,420],"z":-1}]},
  {"id":"armR","parent":"torso","pivot":[470,700],"parts":[{"src":"mira/arm_r_upper.png","at":[430,690],"size":[80,200]}]},
  {"id":"forearmR","parent":"armR","pivot":[460,880],"parts":[{"src":"mira/arm_r_fore.png","at":[430,870],"size":[70,190]}]}],
 "mouth":{"dir":"mira/mouths","at":[540,540],"size":[120,70]},
 "eyes":[{"bone":"head","open":{"src":"mira/eye_open.png","at":[500,470],"size":[200,60]},
          "half":{"src":"mira/eye_half.png","at":[500,470],"size":[200,60]},
          "closed":{"src":"mira/eye_closed.png","at":[500,470],"size":[200,60]}}],
 "pupils":[{"bone":"head","part":{"src":"mira/pupils.png","at":[520,480],"size":[160,40]},"range":[6,3]}],
 "follow":[{"bone":"hairBack","parent":"head","lagFrames":4,"gain":0.6}]}
```
Authoring workflow for the agent: (1) from See-through/part-sheet PNGs compute each part's bbox → `at,size` automatically (PIL `getbbox` on the part inside the root-size canvas — parts exported with the master canvas size make `at=[0,0]`); (2) set pivots from SAM/landmark detection or a one-time human click; (3) render the **rig stress test** (all bones ±limit, all 9 mouths, blink, dart) and QA for gaps; (4) only then animate.

#### 3A.3b Rhubarb lip-sync: tested here (Linux container, Rhubarb 1.14.0)

What was run [T·V2·rhubarb1.14.0]: downloaded `Rhubarb-Lip-Sync-1.14.0-Linux.zip` from the GitHub release (87 MB; works via direct download, `gh api` was blocked for this repo); generated speech with **Piper TTS 1.9.0** (`pip install piper-tts`, voices `en_US-lessac-medium` and `ar_JO-kareem-medium` from `rhasspy/piper-voices` on Hugging Face — both downloaded and ran on CPU); ran Rhubarb on a 5.0 s English WAV and a 7.4 s Arabic WAV.

| Run | Recognizer | Wall time | Cues | Shapes used | Notes |
|---|---|---|---|---|---|
| EN + transcript (`-d`) | pocketSphinx | 9.7 s wall for 5.0 s audio (CPU, incl. model load) | 42 | A,B,C,E,F,X | cleanest; no G/H appeared in this sentence |
| EN | phonetic | not timed | 49 | A,B,C,D,E,F,H,X | more cues, includes D and H |
| **AR** | **phonetic** | not timed | 60 | A,B,C,D,E,F,G,H,X | **works, plausible**: frequent A (closed) matches m/b sounds; min cue 0.02 s |
| AR | pocketSphinx | not timed | 50 | A,B,C,D,E,F,G,H,X | runs without error but recognizes English phonemes → wrong-by-design; **do not use** |

Findings: (1) Output JSON = `{"metadata":{"soundFile","duration"},"mouthCues":[{"start","end","value"},…]}`, cues contiguous from 0.00 to duration, 0.01 s resolution, first and last cue are `X`; (2) shortest raw cue 0.02-0.05 s (<1 frame at 24 fps) → **must** be min-hold filtered (done in `lipsync.py`); (3) the `phonetic` recognizer is the language-independent route and **does produce structurally valid, speech-synchronous visemes for Arabic** — the *accuracy of the mouth shape per sound* was **not** verified against ground truth (only synthetic Piper speech; no human review of video), so treat as "good enough for stylized cartoons, verify visually" [T·V2·rhubarb1.14.0 for "works"; E5 for "plausible"]; (4) input must be WAV/OGG — `lipsync.py` converts anything else with ffmpeg to 16 kHz mono; (5) CPU only; pocketSphinx took ~2x the audio duration in wall time on this container; (6) license MIT, and the lip-sync data you generate belongs to you (LICENSE.md) [E2·V2·2026-12]; (7) Rhubarb has an official Spine tool and `.dat` export for Moho/OpenToonz (`--datUsePrestonBlair`) [E2·V2·2026-12].

Mouth chart (README, verified against `README.adoc` shipped in the release) and the mapping to a Preston-Blair-style chart and to what to draw:

| Rhubarb | Preston Blair (README `--datUsePrestonBlair`) | Sounds (README) | What to draw | Fallback if not drawn |
|---|---|---|---|---|
| A | MBP | P, B, M — closed lips, slight pressure | lips pressed | required |
| B | etc | most consonants K, S, T…; EE vowel — slightly open, clenched teeth | teeth-together slit | required |
| C | E | EH, AE — open | medium open | required |
| D | AI | AA — wide open | widest open | required |
| E | O | AO, ER — slightly rounded | small round | required |
| F | U | UW, OW, W — puckered | tight pucker | required |
| G | FV | F, V — upper teeth on lower lip | teeth on lip | use B (`--shapes HX` to avoid emitting it) |
| H | L | long L — tongue raised, at least as open as C, less than D | open + tongue tip | use C |
| X | rest | idle/pause — same drawing as the walking-around mouth | neutral closed | use A |
Smoothing rules from README: A/B→C→D and C/D→E→F should look smooth (in-between shapes); do not draw E wider than C.

**Helper:** `/home/user/genius000-king/video-studio/tools/animation/lipsync.py` (stdlib only; needs `rhubarb` binary via `--rhubarb`/`$RHUBARB_BIN`/PATH, ffmpeg for non-WAV). `python3 lipsync.py voice.mp3 --fps 24 --lang ar -o line01.vis.json` or `--lang en --dialog transcript.txt` (pocketSphinx + transcript for best English accuracy). Output: raw `cues`, per-frame `frames`, run-length `runs`; options `--step 2` (mouth changes only on even frames = on twos), `--min-hold 2`, `--lead 1` (mouth 1 frame early), `--shapes ''` (A-F only). Tested on EN and AR WAV and MP3 input [T·V2·rhubarb1.14.0].

**Known quality traps:** joint seams (add overlap art), shimmering edges from sub-pixel rotation of 1-px lines (render at 2x and downscale, or use SVG-traced outlines), head rotations beyond ±15° looking flat (use 3/4 view-swap at thresholds), hands (the AI-generated hands often differ per sheet — build a fixed hand library once).

**Examples:** South Park (cut-out construction paper aesthetic, now Maya cut-out), Archer/Bob's Burgers (Flash/Harmony rigs), Duolingo/Rive mascots (state machines + visemes [E5·V3]), countless YouTube explainers (Vyond/Animaker templates). AI-era examples: Live2D VTubers; See-through → Live2D demonstrations.

### 3B. 3D AS 2D (toon-shaded 3D, "NPR")

**Concept:** build/obtain a simple 3D character (or generate with image-to-3D then clean), render with toon shading + inked outlines, **limit animation to 2s/3s with hand-keyed poses**, add 2D FX, optionally paint over.

**Why it's strong for consistency:** geometry is the identity; any camera angle is on-model; turnarounds free. This is the only approach where *turns, 3/4 views, camera moves, and crowd shots* are trivially consistent. Used in Guilty Gear Xrd (Arc System Works), Dragon Ball FighterZ, Arcane, Spider-Verse, Blender Studio's "Cowboi" / "Wing It" NPR work [E5·V3].

#### 3B.1 Principles from the canon

- **Guilty Gear Xrd (Junya C. Motomura, GDC 2015):** avoid computed shading; artists control shadow shapes by hand (vertex-normal edits / light-direction-per-character), face stays bright, hand-tweaked shadow-threshold textures, custom line thickness via vertex color; **animate like sprites — keyframe-only, no smooth in-between, 400-600 bones/character for 2D-style deformation, with deliberately "bad" non-physical poses per camera** [E5·V1] (Japanese trade reports; the "2 frames" claim is unverified). Handout/slides: ggxrd.com PDF; ASW Academy "Toon Line Control" slides.
- **Spider-Verse (Imageworks):** *linework is a first-class problem*: Kismet tool in Houdini for procedural lines, hand-drawn lines in Blender/Maya, painterly compositing nodes, **animation on 2s for characters with 1s for fast action ("variable frame rate")**, misregistration/halftone/ben-day dots, hand-drawn 2D FX on cards [E5·V2] ("on twos" is secondary commentary). Lesson: **hand-drawn marks on top of CG = the cheapest "illustrated" signal.**
- **Arcane (Fortiche):** painted-texture characters, hand-painted backgrounds, hand-drawn FX; per available sources only blog-level detail [K·V3]. Lesson: **painted textures that are baked into maps (not computed) + 2D FX.**
- **Blender Studio:** Toon Character Workflow training; "Cowboi" Grease Pencil NPR short; "Wing It!" shading write-up [E5·V3].

#### 3B.2 Blender toolkit (Blender 5.x)

- **Blender 5.0 Grease Pencil additions (release notes, verified):** motion blur for GP objects (compositing behind meshes ignores it), Edit-Mode Pen tool, per-point corner types, better corner/cyclic caps; 5.1 notes warn fill changes can break some Geometry Nodes setups [E2·V3·2026-12]. No toon-shader-specific features found in the 5.0 EEVEE notes search; toon shading remains node-based (Shader-to-RGB) or add-on based. **Grease Pencil in Blender 5** is the GPv3 rewrite; Line Art modifier generates strokes from mesh (silhouette, crease, intersection, contour) with occlusion levels, per-collection masks, thickness/opacity by depth [E4·V2]. Release notes 5.1 warn: some modifier setups break because of Grease Pencil fill changes; Geometry Nodes Set Material no longer fills strokes [E2·V3·2026-12]. Line Art is occasionally buggy (lines not updating until visibility toggled) [E5·V3] → in headless batch, force a frame update (`bpy.context.view_layer.update()`, toggle modifier visibility) and verify with a test render.
- **Outline methods:** (1) Line Art GP; (2) inverted-hull (backface-culled, thickness via vertex color/solidify) — very stable, great for characters; (3) Freestyle (slow, flickery on animation unless tuned); (4) compositor edge-detect from Normal/Depth/Object-ID passes (aVersion_Lines-style) [E5·V3]; (5) Geometry Nodes outlines. For consistency use **inverted hull + ID-based inner lines** (deterministic, no flicker).
- **Toon shading:** EEVEE Next (Blender 5): Shader-to-RGB → ColorRamp (constant interpolation) for 2-3 bands; custom light-vector via empty to place shadows (Xrd-like), shadow threshold texture painted in vertex-color/texture to control shapes; **custom split normals** (data-transfer normals from a proxy sphere on the face / "face normal transfer") to avoid ugly nose/jaw shadows — the standard anime face-shading trick [E4·V2]; hair highlights ("angel ring") via matcap or view-dependent gradient texture. Make It Toon! (add-on for Blender 5.3+) [E5·V3] provides ready lights/shadows.
- **Stepped animation:** Keyframes with `CONSTANT` interpolation or on `scene.frame_step`/render `frame_step=2` (render only even frames and hold = "on twos"); better: keep 24 fps timeline, bake action with `bpy.ops.nla.bake(step=2)` and set F-curve interpolation to constant for stepped look; use *different* steps per layer (characters on 2s, camera on 1s, FX on 1s/3s — Spider-Verse mix). Armature "pose-to-pose" with constant interpolation + occasional "inbetween" poses for fast moves; add smear meshes.
- **Hand-drawn overlays:** GP objects for: FX (impact lines, smoke), smear frames, highlights; these hand-drawn accents (can be AI-generated raster FX sprites too).
- **Character source:** (a) VRoid/VRM-style anime base (VRoid Studio is free; check licenses), (b) Blender-Studio rigs (CC), (c) image-to-3D (Hunyuan3D, TRELLIS, Meshy, Tripo) — outputs are usually messy topology with baked lighting; for toon use needs retopo, face normal cleanup [E5·V3]. (d) Mixamo-style retargeting for body motion; **always add hand-keyed accents**, mocap-only reads "3D."
- **Agent-scriptable:** `bpy` headless: `blender -b scene.blend -P render.py -- --frames 1-48 --step 2`. Provide: character `.blend` with named collections; shot template that loads char, assigns action, sets camera, light, line-art collection masks, render engine settings; output EXR/PNG sequence + ID/Depth passes for later compositing.

#### 3B.3 Optional AI stylization pass (low strength)

Goal: add painterly/hand-drawn texture to the toon render without losing identity.
- Method 1 (safest): **Do NOT img2img per-frame.** Instead stylize *textures once* (paint-over the diffuse maps with AI, bake) and *backgrounds* once. Characters stay deterministic. [recommendation, M]
- Method 2: **vid2vid with strong structural conditioning** (depth + lineart/normal ControlNet-equivalents on Wan-VACE / Wan Fun-Control / Hunyuan control models), denoise strength 0.2-0.35, fixed seed, multi-frame windows (16-33 frames) with overlap & blend, reference image for style, then deflicker. Expect small line wobble; accept on 2s hold (stylize *held frames only* and duplicate — halves flicker since each hold repeats exactly) — key trick: **stylize the 12 fps key frames, not the 24 fps timeline.**
- Method 3: Video-to-video restyle models (Runway Aleph / Luma Modify / Kling edit/Wan VACE) [K·V3] — they preserve motion but alter lines; use at low strength + color lock.
- QA after stylization: re-run palette and on-model checks (section 8). Reject if mean ΔE vs. bible > threshold.

**Quality ceiling:** high (Arcane/Xrd territory) but requires 3D asset competence; the agent can automate rendering/shot assembly, less so modeling/rigging/face-shading polish. Cost: GPU-render minutes, mostly human or tool time on asset prep. Anime-like faces in 3D remain the hardest "uncanny" bit (face normals, eye highlights, mouth shapes via shape keys per Rhubarb cue — viseme shape keys work well in Blender, `rhubarb-lipsync` Blender add-ons exist [E4·V2]).

### 3C. AI KEYFRAMES + AI INBETWEENING

**Concept:** produce on-model key poses (AI image editing + LoRA + human/agent approval), then fill motion with a *keyframe-conditioned* video model, then clean up.

#### 3C.1 Keyframe generation (consistent)
- Train a **character LoRA** (Flux / Qwen-Image / SDXL-anime) on 15-50 images (guides: 15-50 images typical [E5·V3]) — images must be programmatically diverse (poses/expressions/angles) but *style-uniform*; produce the dataset from the master sheet by editing model + manual curation; caption with a trigger token; train ~1500-3000 steps (ai-toolkit/Kohya) [E5·V3].
- **Reference-edit models** (Qwen-Image-Edit-2511, Nano Banana-class, Kontext-class, Seedream edit) let you do "same character, now pose X" without training; consistency improved but not perfect [E2·V3·2026-12] on improvement, [E5·V3] on degree. Practical: feed the *sheet + pose reference (stick figure / OpenPose / depth of a 3D mannequin render)*; pose control via DWPose/Depth ControlNet-equivalents in Qwen-Image-Edit/Flux workflows.
- Keyframe selection (animator language): *extremes + breakdowns*. Provide 2-5 keys per second of motion for ToonCrafter-style tools; for 2s animation, you need ~every 4-8th frame as key with 3-7 inbetweens.
- Quantize palette; line-normalize; verify on-model with a VLM before sending to the video stage.

#### 3C.2 Inbetweening tools (state of the art, Dec 2026)

| Tool | What | Strengths | Limits | Maturity |
|---|---|---|---|---|
| **ToonCrafter** (Tencent/CUHK, SIGGRAPH Asia 2024) | Generative cartoon interpolation between 2 keyframes via video diffusion fine-tuned on cartoon data | Handles non-linear motion & occlusion better than flow methods | **Verified: Apache-2.0; 512x320, max 16 frames; ~24 GB VRAM (community fp16 ~10-12 GB); code+weights since 2024-05-29;** large motion/identity drift mid-clip [E2·V3·2026-12] | OSS; ComfyUI nodes (kijai DynamiCrafterWrapper, AIGODLIKE ToonCrafter) |
| **ToonComposer** (arXiv 2508.10881, ICLR 2026) | Fine-tune of **Wan2.1-I2V-14B-480P**; inbetween + colorization after keyframing; inputs: ≥1 colored reference + sparse sketches at arbitrary times + text; region masks [E2·V3·2026-12] | Artists draw keyframe sketches only | **Verified: code (TencentARC/ToonComposer) + weights (HF, 480p & 608p) released 2025-08-15; HF card says MIT; README: 480p/61 frames needs ~57 GB VRAM; needs the Wan2.1 base separately** [E2·V3·2026-12]. Heavy → rent an 80 GB GPU | Research, usable |
| **AniDoc** (CVPR 2025) | Sketch sequence + reference image → colored animation with correspondence matching; handles inbetween | Good color fidelity to reference | **Verified: Apache-2.0; inference code + U-Net/ControlNet weights released (SVD + CoTracker2 downloaded separately); ~14 GB VRAM; expects exactly 14 frames per clip (72 tested with code edits); training & sparse-sketch interpolation code still TODO** [E2·V3·2026-12] | OSS research |
| **LVCD** (SIGGRAPH Asia 2024) | Reference-based line-art video colorization on Stable Video Diffusion with sketch-guided ControlNet; long videos via overlapped sampling | Strong temporal color consistency | **Verified: inference + training code and `lvcd.ckpt` released; no license stated on the repo page (treat as research-only until clarified); VRAM not stated** [E2·V3·2026-12]. Needs per-frame line art (see E) | OSS research |
| **AnimeColor / TimeColor (2025-Jan 2026)** | Newer colorization works | — | [K·V3] not verified | Research |
| **Wan 2.2 first-last-frame (FLF2V)** in ComfyUI | General video model with first+last-frame control; Lightning 4-step LoRAs for speed [E4·V2] | Easy, 5 s clips (81 frames @16fps native), works with anime stills | Not cartoon-specific; mid-frames may "go 3D"; color shift mid-clip | Production-usable for simple moves |
| **Kling / Vidu / Hailuo / Seedance start-end-frame** | API first-last frame video | Higher polish; strong motion | Style may drift mid-clip; API cost | Production API |
| **RIFE / FILM / AnimeInterp / EISAI** | Flow-based frame interpolation | Fast, sharp for smooth motion | Fails on animation's large, non-linear, "on 2s/3s" motion; creates ghosting between drawings; *do not use for cel animation timing* — it destroys stepped timing | RIFE is fine for camera/pans & backgrounds only |

**Practitioner evidence (second pass, Dec 2026).** (a) Independent 2024 test of EISAI/AnimeInbet/Runway interpolation: extra limbs, ghosting, destroyed features on rotation, "not production-ready, outputs usually need erasing/redrawing"; author's hope is 3D-motion-reconstruction methods and, above all, *controllability* [E5·V3, yosefk.com, 2024-04-17]. (b) A 20-year animation director and several 2026 industry posts: AI inbetweening "fills gaps without a feel for spacing" and studios keep animators for acting/style [E5·V3]. (c) Practitioner Wan 2.2 notes: use low-noise or Wan 2.1 LoRAs (not high-noise ones), load on both experts, prototype at 480–720p short clips and scale up [E5·V3, HF forum]. (d) A paid ComfyUI workflow (Playbook3D) renders a grey-boxed Blender animation through Flux Kontext depth LoRA + Wan 2.2 Fun Control to get "character consistency without LoRA training" — exactly the "3D as structure, AI as skin" pattern recommended below, but a vendor claim [E5·V3]. (e) Wan-Animate paper reports VACE is unstable on identity in character-animation tasks; no anime-specific benchmark exists [E1·V3 for the paper claim; no cartoon test found]. **Reddit (r/animation, r/StableDiffusion, r/aivideo, r/blender, r/comfyui) could not be accessed** — the search tool blocks reddit.com and WebFetch refuses old.reddit.com — so no first-hand Reddit thread results are cited anywhere in this report.

**What is achievable now [E5·V3]:** 2-5 s clips of one character performing simple actions (turn head, wave, walk, hair/cape flow, blink-talk) between two on-model keyframes with acceptable line and color retention *when the keyframes are close in pose* and the background is simple/flat or separated. Complex multi-character interaction, hands, fast action, camera moves with perspective change = still fail frequently (expect 20-50% reject rate; budget 3-5 samples per shot [K·V3]).

#### 3C.3 Cleanup stack
1. Generate at 2x → pick best of N seeds by automated score (on-model + flicker).
2. **Palette snap:** per-frame nearest-palette quantization of flat regions (k-means to bible palette in Lab); preserves flat fills, kills gradient creep.
3. **Line reinforcement:** extract line mask (adaptive threshold/ XDoG), re-draw to bible line color/width via morphological ops; or replace with traced lines from keyframes.
4. **Deflicker/temporal smoothing** on *flat regions only* (median over 3 frames within label-region masks); avoid blurring lines.
5. **Retime to 2s:** subsample every second frame and duplicate (hold) — hides small differences; **never** RIFE-interpolate to 24/30 fps.
6. **Composite** character on separately-generated background (clean via matte: SAM/RVM/BiRefNet; green-screen prompt for generation).
7. Manual/agent fix of worst frames: replace frame with nearest keyframe + warp (TPS/optical-flow warp) rather than regenerate.

### 3D. AI VIDEO MODELS WITH STRONG REFERENCE CONDITIONING

**Landscape (Dec 2026; vendor sources → [E5·V3]; names/versions differ across blogs):**
- **Kling 3.x** — "Elements": reusable character elements from 2-4 images or a video; Character-ID-like consistency across separate generations; strong motion; multi-shot sequencing [E5·V3].
- **Seedance 2.x (ByteDance)** — most reference inputs (up to ~9-12 images/videos/audio in 2.0; some blogs claim 30 for "2.5" [K·V3]); good for reference-rich hero shots [E5·V3].
- **Veo 3.1** — "Ingredients to Video" up to 3 reference images; consistency strong *within* a generation, no cross-video persistence analog [E5·V3].
- **Wan 2.x (Alibaba, open weights; 2.2 verified, 2.5/2.7/3.0 versions cited by vendor blogs [K·V3])** — self-hostable, LoRA-trainable (Musubi Tuner/ai-toolkit/DiffSynth; community: ~3-5k steps, lr 2e-4, separate loaders for high/low-noise experts in 2.2 [E5·V3]); considered best for keeping "drawn look" [E5·V3].
- **Hailuo, Vidu (reference-to-video strong on anime; Vidu has long anime focus [K·V3]), Runway (Gen-4/ Aleph), Luma Ray, Grok Imagine, Higgsfield wrappers** — evaluate per project.
- **Sora** — discontinued. **Verified:** OpenAI announced 2026-03-24 it would discontinue the consumer app and API; OpenAI Help Center article 20001152 "What to know about the Sora discontinuation" gives **web/app shutdown 2026-04-26 and API (Videos API, sora-2, sora-2-pro) shutdown 2026-09-24**; no one-to-one replacement [E2·V3·2026-12] (Help Center URL via search result, page body not fetched; Engadget/Axios/CBS/NPR confirm the announcement; API date also from 5+ secondary blogs). Disney exited its planned deal [E5·V3].
- **Hunyuan Video / LTX / Mochi** — open options; LTX for fast previs.

**What works:** 
- *Short hero clips* (3-8 s) with 1-3 characters on a plain/simple background, from a **clean on-model start frame**, low motion complexity, with a style-lock prompt ("2D cel animation, flat colors, uniform outlines, no 3D shading, no camera shake, limited animation on twos").
- Multi-ref conditioning (character sheet + style frame + background plate).
- Native audio/dialog (Veo/Kling/Seedance) for rough scratch; but replace the voice with locked VO.

**Limits [E5·V3]:**
- Cross-shot identity is *probabilistic*; Elements/reference features raise but do not guarantee; quality gap grows with cast size and with stylization distance from the training distribution.
- Cel shading fights live-action priors; motion adds 3D shading creep.
- Smooth in-betweening — AI video has "too smooth" motion; looks like rotoscoped/ interpolated; needs retime to 2s/3s.
- Text/prop continuity.
- Cost & latency (see matrix) and vendor churn.

**Temporal-consistency post stack (for D and C outputs):**
1. *Color lock:* compute per-clip palette; map via 3D LUT / Lab nearest-neighbor to bible palette; for skin/hair apply masked correction (SAM2 mask propagation).
2. *Deflicker:* ffmpeg `deflicker=mode=pm:size=5` for global luminance; for local: temporal median on region interiors; DaVinci Resolve Deflicker (as used by Corridor [E5·V3]).
3. *Line normalization:* detect lines (XDoG/Canny on luminance), dilate/erode to a target width, recolor to bible line color; or overlay traced lines from first frame warped by tracking.
4. *Stepped retime:* `ffmpeg -vf "fps=12,fps=24"` style hold (select every 2nd, duplicate) — preserve the look of animation on twos.
5. *Face/mouth override:* replace the mouth region with viseme sprites when VO sync matters (tracked face region + composite) — hybrid of A and D.
6. *Upscale:* anime-tuned (Real-ESRGAN anime / Topaz) then re-quantize palette to avoid color re-introduction [E5·V3].

### 3E. TRADITIONAL FRAME-BY-FRAME ASSISTED BY AI

**Concept:** humans (or an agent controlling a pose/line tool) provide *structure* (rough/line art keys); AI provides *color, cleanup, inbetween* constrained by that structure. Best when the **line is the identity**.

Stages:
1. **Rough/key animation.** Sources: (a) human drawings (Krita/TVPaint/Procreate/Clip Studio); (b) 3D blockout rendered as line art (Blender Line Art → this is Approach B rendered to **lines only**) used as structural guide — **the most automatable path**: 3D skeleton animation → lineart pass → AI paints/colors; (c) AI-generated sketch frames from a pose sequence (weak consistency).
2. **Line cleanup:** AI line-art extraction/clean (Anime2Sketch / manga-lineart extractors, `lineart_anime` preprocessors) — retain a single consistent stroke width via vectorization (potrace/autotrace) + re-stroke.
3. **Colorization:** reference-based video colorization: **LVCD**, **AniDoc**, **ToonComposer**, AnimeColor/TimeColor [E5·V3]; image-level: MangaNinja (reference-guided line-art colorization & point-controlled matching) [E5·V3], ColorizeDiffusion; Flux/Qwen edit with "colorize this line art with palette/ref" for single frames, then propagate by correspondence. Use *flat-color region labeling* (segmentation of closed line regions + assign palette by a reference-matching step) as a deterministic fallback: closed-region fill via flood-fill on line art gives perfect palette adherence; AI only assigns which region gets which color (VLM/semantic parts). This is the "paint bucket" approach and is rock solid when lines are closed.
4. **Inbetween:** ToonCrafter/ToonComposer from line keys; or classical (AnimeInterp/EISAI) when motion small; **human check** on every inbetween.
5. **Compositing & shadows:** shadow layer via 3D proxy or AI "cel shadow" generation with fixed light direction, thresholded to 2-tone.

**Where it shines:** anime-style action when you have/produce a reliable line source (human artist, or 3D line-art). **Where it fails:** needs dense line frames; heavy human/agent labor if lines are hand-made; AI colorizers produce color bleeding around thin lines and drift on hair/clothing details [E5·V3].

### 3F. Rigging/automation tools worth knowing
- **Meta Animated Drawings** (facebookresearch/AnimatedDrawings): drawing → auto detect/segment/pose-rig → retarget BVH mocap, MP4/GIF export, multi-character, non-human skeletons via config. **Verified 2026-12: MIT code/weights, repository is ARCHIVED & read-only (unmaintained)**; Python 3.8, TorchServe (Docker ~16 GB RAM), tested only on macOS 13 / Ubuntu 18.04; human-like skeleton assumed; mask errors need manual fixing [E2·V2·2026-12]. Use only as a prototype/reference, not a production dependency.
- **Adobe Character Animator:** webcam + mic performance capture, lip-sync (auto viseme from audio), triggers, physics (dangles); layered PSD/AI input; powerful for human-in-the-loop animation (The Late Show cartoon Trump, Simpsons live episodes) [E5·V3].
- **Live2D auto-rig** helpers and See-through/Bunraku-style decomposers [E5·V3].
- **Moho Smart Bones, Toon Boom Harmony Auto-rig**, Spine's weights auto-gen.
- **Animaker/Vyond/Plotagon-type** template tools: fast but generic style; poor consistency with custom characters; not agent-friendly.
- **Pose-driven generators:** "Animate Anyone / UniAnimate / MimicMotion / Wan-Animate/ VACE" — drive a still character from a pose-video; works on anime characters with variable results [K·V3].

---

## 4. Backgrounds and environments (where AI is strongest)

**Evidence:** Netflix Japan's *The Dog & The Boy* (Feb 2023; WIT Studio + Rinna Inc.) used image generation for backgrounds of all three-minute cuts, credited "AI (+Human)" — backlash was about labor/credit, but the *technical* result (painterly, slightly lacking subtlety) shows static painted backgrounds are the lowest-risk generative use [E4·V2]. Toei reportedly cut One Piece background-prep time with AI [E5·V3]. Backgrounds are static, no identity-in-motion problem, high tolerance for variation, and painterly style is easy for image models.

### 4.1 Style-consistent background generation
- Build a **background style frame** (1-3 hero paintings) in the style bible; generate all BGs with `--sref`/style-reference or a **style LoRA** trained on 20-60 style-consistent images; or use the editor model with the style frame as reference ("same painting style, new location: ...").
- Keep palette discipline: each location gets a 5-8 color local palette derived from the global palette + one accent; check palette overlap with character palette so the character *separates* from BG (value contrast; character is the most saturated/highest-contrast; BG lower contrast & slightly desaturated — classic "BG vs. cel" separation).
- Generate **wide plates** (e.g., 3-4x frame width) for pans, at ≥2-3x final resolution; outpaint (Flux Fill / Qwen edit) to extend consistently.
- Generate **empty** scenes (no characters/text); props that characters interact with as separate layers.
- Keep **line/edge softness lower** than the character (painted BG, no outlines) — this is style-correct for TV/anime and hides AI line wobble.
- Re-use: each location → a *location kit* (day/night/dusk variants generated by editing the same plate: "same scene at dusk", with palette-lock check), reducing per-shot cost.

### 4.2 Layer separation for multiplane parallax
Pipeline per plate: generate image → **depth** (Depth Anything V2/3, Marigold, or See-through's depth) → split into 3-6 depth layers by depth quantiles + semantic masks (SAM) → **inpaint disoccluded areas** behind foreground layers (Flux Fill/Qwen-Image-Edit with mask) → export PNG layers (RGBA).
Alternative: generate layers directly ("sky only", "far hills", "midground trees", "foreground foliage") — often cleaner for stylized BGs; or Qwen-Image-Layered for automatic decomposition [E5·V3].

### 4.3 Multiplane camera math
Classic multiplane: layers at distances z_i; camera moves by Δ; layer shift = Δ × (1 / z_i) (nearer = moves more). Practical ratio set (relative pan speed, camera pan of 100 px):
| Layer | Relative speed | Shift on 100 px camera pan |
|---|---|---|
| Sky | 0.05-0.1 | 5-10 px |
| Far (mountains/skyline) | 0.2 | 20 |
| Mid-far | 0.4 | 40 |
| Character plane (mid) | 1.0 | 100 (the camera "locks" here) |
| Foreground 1 (bushes/poles) | 1.4-1.6 | 140-160 |
| Foreground 2 (blurred, very near) | 2.0+ | 200+ (+ slight blur) |
Scale for dolly-in: scale_i = 1 + k·(1/z_i)·t; keep k small (≤8% total) on far layers. In Remotion: each layer an `<Img>` with `transform: translate3d(x*speed_i, y*speed_i,0) scale(...)`; or `@remotion/three` with a perspective camera (true parallax), orthographic with Z offsets. For painted look, add **slight stepped motion** (move on 2s) and light film grain/paper texture overlay across everything for cohesion.
- **Disocclusion limit:** parallax range ≤ ~6-8% of frame width unless layers inpainted deeply.
- **Camera moves on a held drawing:** pan/zoom/rack-focus/"shake" are cheap and read as cinematic (Ken Burns with depth). 
- **Atmospherics:** layered fog, dust motes, rain (hand-drawn or procedural particles with 2s stepped timing), light rays as additive layers.
- **Character grounding:** drop shadow (flat multiply ellipse, palette shadow color), rim/ambient light color overlay at 10-20% to integrate; match black level and grain between BG and cel.

---

## 5. Comparison matrix and recommended pipelines

### 5.1 Matrix (scores 1-5, 5 best; my synthesis — [E5·V3], calibrate with your own tests)

| Approach | Consistency | Appeal (ceiling) | Cost per finished minute* | Speed | Controllability | Max practical length | Skill/setup required | Best for |
|---|---|---|---|---|---|---|---|---|
| A. Rigged 2D puppet (code) | 5 | 3 (4 with great art/mesh) | Very low ($1-10 compute + art gen) | 4 | 5 | Unlimited | Medium (rig authoring once) | Explainers, dialogue, series |
| B. 3D-as-2D (Blender) | 5 (assets) | 4-5 | Low-med compute; high asset labor | 2-3 | 5 | Unlimited | High (3D) | Action, turns, camera, long films |
| C. AI keyframes + AI inbetween | 3 | 3-4 | Med ($10-60: many samples) | 3 | 3 | ~5-10 s per clip; stitch | Medium | Short action/emotive beats |
| D. Ref-conditioned AI video | 2-3 | 4 (when it works) | Med-high ($20-150 w/ rerolls) | 4-5 | 2 | 5-15 s per clip | Low-med | Hero shots, previs, inserts |
| E. Frame-by-frame + AI colorize | 4 (line-driven) | 5 | High labor / med compute | 1-2 | 4 | Short-medium | High (drawing) | Key moments, anime action with human lines |
| Raw prompt-to-film | 1 | 2-4 variable | Med | 5 | 1 | clip-length | Low | Mood reels only |
*Costs are order-of-magnitude [K·V3]; vendor prices change monthly; measure with your API logs.

### 5.2 Recommended pipelines

#### (1) Explainer with a mascot (1-3 min, repeating character)
1. Design mascot per style bible (flat 4-5 colors, simple shapes, big readable eyes).
2. Generate master sheet + expression set + mouth chart with reference-edit model; palette-snap.
3. Decompose into parts (generate-as-parts for simple mascots; See-through for humanoid anime-ish).
4. Rig JSON (10-25 layers) + Remotion renderer; pose library (10 poses) + hand set.
5. VO (TTS or human) → Rhubarb cues → mouth track, blink/dart/breath procedural layers, emphasis gestures at keywords from transcript timing.
6. Backgrounds: either flat brand-color plates + AI-painted props, or 3-layer parallax scenes. Add infographic elements (code-native: SVG charts/icons) — the explainer's strength is code motion graphics coexisting with a puppet.
7. Render 24 fps with mascot on 2s; QA; export.
Expected: on-model 100%; appeal = "good brand-grade" in a day; no AI video model needed.

#### (2) YouTube animated story series (5-12 min episodes, recurring cast)
- Establish **series bible** once: per-character rigs (A) + 3D versions optional (B) for turn-around-heavy scenes; location kits.
- Episode flow: script → storyboard (AI image per beat in the style, 2-6 panels per scene) → animatic with scratch VO → locked VO → lip-sync cues → shot list tagging each shot with a **method tier**:
  - Tier 1 (70-80%): puppet shots (dialogue, reactions, inserts, walking-past) with parallax BG.
  - Tier 2 (10-20%): enhanced "hold + camera + FX" (single drawn pose + 2D FX, smears) — the cheapest "wow."
  - Tier 3 (5-10%): AI video hero clip (D) from approved keyframe, 3-6 s, then stepped retime + color-lock + QA; puppet fallback if it fails QA 3x.
- Run shot-level QA gates; assemble with ffmpeg/Remotion; sound design.
- Cadence: with automation, 1 episode/week plausible [K·V3].

#### (3) 5-10 min short film
- Higher ambition → need turns, acting, camera. Use **hybrid A + B**: key characters built as simple 3D toon models (or both rig and 3D) so any camera angle is available; dialogue close-ups via 2D puppets or *3D with viseme shape keys*; **hero moments** (3-4 shots) via **E/C**: human-or-agent-curated keyframes + ToonComposer/AniDoc-style inbetween or Wan FLF2V; backgrounds painted by AI with multiplane layering; hand-drawn/AI FX sprites; unified final look via **global grade + paper/grain texture + consistent line treatment** and a *single* style-stabilizing pass on held frames (low-strength).
- Schedule: pre-production (bible, assets, VO, animatic) = 40% of effort; asset building 25%; shots 25%; QA/polish 10%.
- Hold a **look-dev test** on 3 representative shots (dialogue, walk/turn, action) before committing; measure on-model score; pick approach per shot class based on pass rate.

#### (4) Anime-style action shot (5-15 s)
Options by control level:
- **B-first (most reliable):** Blender toon character, mocap/pose-to-pose on 2s/3s, 1s on impacts, smear meshes, hand-drawn FX (GP or AI sprites), camera shake on 1s, speed lines, impact frames (1-2 frame high-contrast inverted drawings — a staple of anime action), then optional 0.2-0.35 strength painterly pass on held frames. 
- **C/E hybrid:** pose keys from 3D mannequin → render lineart/depth → AI colors (ref-edit with palette) → ToonComposer/Wan-VACE-style in-betweening conditioned on lineart/depth sequence (structure from 3D, appearance from refs). This is the "3D as structure, AI as skin" pattern — currently the best attempt to get *hand-drawn appearance with deterministic motion*; expect needing 3-5 attempts/shot [E5·V3].
- **D-only previs:** use Kling/Seedance/Wan on a start frame to explore choreography fast, then rebuild final in B/E; or use D output *as pose reference* (extract DWPose) to drive the final.
- Always: impact frames, sakuga-style held keys with fast inbetweens (1-2 frames), speed-line overlays, camera "shake on twos," lens flares, sound-sync to hits.

#### Decision rule (agent)
```
if cast_in_shot ≤ 2 and camera static/simple and dialogue-centric → A
elif need turns/orbits/crowds/vehicles → B
elif single emotive/acting beat ≤ 5s and keyframes approved → C (FLF2V/ToonComposer) → QA → else A/B fallback
elif hero spectacle & budget allows → D with refs, 3-5 takes, QA-select → else B
elif line-driven premium shot with artist-supplied lines → E
always: BG via AI painting + multiplane; mouth via visemes if speaking on-camera.
```

---

## 6. Style bible / model sheet template (agent creates BEFORE production)

### 6.1 Design rules for animatability (+ consistency)
1. **Silhouette test:** character recognizable as a black fill at 64 px. Distinct head/body proportions (e.g., head = 1/3 height for cartoon; 1/6-1/7 for anime).
2. **Shape language:** 2-3 base shapes (circle/square/triangle) per character; limited secondary shapes.
3. **Color:** ≤6 flat colors per character + 1 shadow tone per color (2-tone cel). No gradients; no gradients in hair highlights (use a flat white block). Keep hue families away from BG dominant hue. Pick a **line color** (e.g., darkest tone of local color or near-black navy) and **line width** (e.g., 2.5 px at 1080p for character exterior, 1.5 px interior).
4. **Face:** simple eyes (dot/oval + 1 highlight), minimal eyelash/brow detail, mouth as a swap set. Avoid heterochromia/fine irises/teeth detail.
5. **Costume:** avoid patterns, logos, text, fringes, buttons; single-piece garments; accessory count ≤2, rigid and attached to a parent part. Hair: large clumps; avoid hair crossing face; one hairstyle.
6. **No hands problem:** mitten/3-finger hands or simple 4-finger set from a fixed library; avoid detailed prop-gripping unless a prop-hand swap exists.
7. **Occlusion minimal:** arms visible against torso with clear separation.
8. **Proportion constants** are numbers (head width, eye distance, torso length) stored in JSON for QA.
9. **Camera-friendly:** design front, 3/4, side, back consistent; only the *views you will use* need drawing.
10. **Differentiation among cast:** each character distinct in silhouette, dominant color, and one signature shape; reduces cross-character leakage in generative models.

### 6.2 Bible JSON (machine-readable; stored at `/assets/<project>/bible.json`)
```json
{
  "project": "string",
  "style": {
    "medium": "2D cel / painted BG",
    "fps_timeline": 24, "default_step": 2,
    "resolution": [1920,1080],
    "grain": {"type":"paper","opacity":0.06},
    "line": {"color":"#1b1b2f","ext_px_1080":2.5,"int_px_1080":1.5,"variable":false},
    "shading": {"bands":2, "light_dir":"upper-left", "shadow_mult":0.78, "rim":false},
    "negative": ["gradients","3D render","photoreal","text in image","extra fingers","motion blur"]
  },
  "palette_global": {"ink":"#1b1b2f","paper":"#f6efe3","accent":"#ff5a4f"},
  "characters": [{
    "id":"mira",
    "trigger_token":"mira_char",
    "silhouette_notes":"tall hair bun, wide skirt",
    "proportions": {"heads_tall":4.5,"head_w_px":420,"eye_gap_px":150,"torso_len_px":520},
    "palette": {"skin":"#f2c7a5","skin_shadow":"#d9a47f","hair":"#3a2a6b","hair_shadow":"#2b1f52",
                "top":"#ff5a4f","top_shadow":"#d9453c","bottom":"#2d3a8c","eyes":"#2a1b12","outline":"#1b1b2f"},
    "tolerance_deltaE": 6,
    "assets": {"turnaround":"mira/turn.png","expressions":"mira/exp.png","mouths":"mira/mouths/{A..H,X}.png",
               "hands":"mira/hands/*.png","parts_psd":"mira/mira_parts.psd","rig":"mira/rig.json","lora":"mira_v3.safetensors",
               "model3d":"mira/mira.blend"},
    "voice": {"id":"...", "style":"warm, quick"},
    "behavior": {"blink_s":[2.5,5.5], "idle":"hand-on-hip sway", "signature_pose":"chin-prop"}
  }],
  "locations": [{"id":"workshop","palette":["#...","#..."],"time_of_day":["day","night"],"plate":"bg/workshop_wide.png","layers":"bg/workshop/*.png"}],
  "prompts": {"style_suffix":"flat cel colors, uniform outline #1b1b2f, 2-tone shading from upper-left, no gradient, clean background"},
  "qa_thresholds": {"palette_deltaE_max":8,"onmodel_vlm_min":0.8,"line_width_cv_max":0.25,"flicker_max":0.02}
}
```
### 6.3 Required visual assets (checklist)
- Turnaround (front, 3/4L, side, back, 3/4R) on neutral background, same scale, rig pose.
- Expression sheet (neutral, happy, sad, angry, surprised, worried, smug, laugh, deadpan, scared) — head only.
- Mouth chart (A-H, X) + viseme map table.
- Hand set; prop set; costume variants (if any).
- Color callout sheet with swatches + hex.
- Line spec sample (macro crop).
- "Do/Don't" frames: 3 good on-model, 3 off-model examples (used as VLM few-shots in QA).
- Background style frames ×3 + location palettes.
- Shot-size/scale chart (character height in px per shot type: WS 18%, MS 55%, CU 90% of frame height).

---

## 7. QA for cartoon consistency (automate every shot)

Run QA at **asset level** (once), **keyframe level** (before inbetween/video), and **shot level** (every rendered shot). Output a JSON report; auto-retry/escalate by policy.

### 7.1 On-model check with a vision model (VLM)
- Prompt a strong VLM (Claude/Gemini) with: bible turnaround + the frame (or a 3×3 contact sheet from the shot) + checklist: hair shape/color, eye style, outfit elements, proportions, line weight look, number of fingers, extra/missing accessories, style (flat vs 3D shading). Ask for JSON: `{score_0_1, issues:[{feature, severity, frame}]}`; include 3 good/3 bad few-shots. Calibrate on known bad frames; record agreement with human (target ≥85%).
- Complement with embedding similarity: DINOv2/CLIP/SigLIP embedding of character crops (via detection/matting) vs reference turnaround crops; compute cosine similarity; threshold from known-good distribution; use **anime-specific** embeddings when available (e.g., Danbooru-trained taggers like WD14/ "wd-tagger" tag consistency: compare tag sets for hair_color, eye_color, clothing) [E5·V3]. Tag-set Jaccard on character tags is a cheap, quite effective on-model proxy for anime styles.
- Face-region crop check for close-ups; mouth shape check against viseme (VLM on crops).

### 7.2 Palette checks
```python
# python -I script.py ; frame: BGR uint8
import cv2, numpy as np
from skimage.color import rgb2lab, deltaE_ciede2000
def palette_report(frame_rgb, bible_hexes, mask=None, tol=8):
    px = frame_rgb.reshape(-1,3)[(mask.reshape(-1)>0) if mask is not None else slice(None)]
    lab = rgb2lab(px[None,:,:]/255.0)[0]
    pal = rgb2lab(np.array([[int(h[i:i+2],16) for i in (1,3,5)] for h in bible_hexes])[None]/255.0)[0]
    d = np.stack([deltaE_ciede2000(lab, p[None,:]) for p in pal],1)  # N x K
    nearest = d.min(1)
    return {"pct_within_tol": float((nearest<=tol).mean()),
            "mean_dE": float(nearest.mean()),
            "p95_dE": float(np.percentile(nearest,95))}
```
- Use the character matte (from RVM/BiRefNet/SAM2) so only the character is measured; ignore antialiased edge pixels (erode mask 2 px).
- Also run **k-means histogram (k=8) in Lab** per shot; compare cluster centers/weights to bible (earth mover's distance). Cross-shot: compare consecutive shot palettes; flag ΔE jump > 6 on skin/hair.
- Pass criterion example: ≥92% of character pixels within ΔE≤8 of nearest palette color [threshold needs tuning].

### 7.3 Line-weight checks
- Extract line mask (e.g., pixels with L < threshold near the line color, or XDoG); skeletonize (`skimage.morphology.skeletonize`) and compute width = 2 × distance transform at skeleton pixels. Report mean & coefficient of variation (CV) per frame; compare across frames: |mean_t − mean_ref| / mean_ref < 0.2 and frame-to-frame jump < 0.15. 
- Check line color: histogram of line pixels, ΔE vs bible line color.
- Detect **line breaks/doubling** via connected component count on line mask (spike = broken lines).

### 7.4 Flicker / temporal metrics
- **Global luminance flicker:** std of frame mean luminance after removing intended changes (compare to a smoothed signal); threshold depends on content.
- **Local flicker in flat regions:** for each frame pair, warp (optical flow, RAFT/ Farneback) then compute mean abs diff in non-edge, non-motion areas; or **temporal warping error (E_warp)** — standard video consistency metric; with 2s timing, compute only between *held-frame changes* and check *within-hold* diff ≈ 0 (any non-zero means noise).
- **Hold integrity:** for stepped animation, assert frame[2k] == frame[2k+1] (SSIM > 0.999); this catches renderer noise.
- **Palette time-series:** per-frame mean dE of character to palette (7.2) should be flat; spikes = drift.
- **Identity time-series:** embedding similarity per 6 frames; flag dips (>2σ).
- **Edge-crawl:** high-frequency energy in line regions between consecutive frames (Laplacian variance difference).
- **FVD/CLIP-temporal** are for model benchmarking, not per-shot gating.

### 7.5 Lip-sync QA
- Re-run Rhubarb on rendered audio; compare cue timeline to the mouth-state timeline (expected-vs-actual, ≥95% frame match with ±1 frame tolerance); for AI-lipsynced clips, use VLM on mouth crops at plosives (M/B/P closed? F/V teeth?).

### 7.6 Gate policy (example)
```
asset gate: on-model ≥0.9, palette dE ok, parts check (no missing layers, alpha edges clean)
keyframe gate: VLM ≥0.85, tag Jaccard ≥0.8, palette ≥92%
shot gate: VLM(9 frames) ≥0.8, palette ≥90%, line CV ≤0.25, flicker below threshold, hold integrity pass
fail → retry (new seed / stronger refs / lower motion) up to 3 → fallback to cheaper-deterministic method (A/B) or still-with-camera.
```

---

## 8. Agent instructions (director's operational playbook)

1. **Intake:** determine format (mascot explainer / series / short / action shot), duration, cast count, style references (3-5 images), voice language, budget/latency, required platform specs.
2. **Style bible first.** Produce bible JSON + turnaround/expressions/mouths via reference-edit model; run asset QA; get human sign-off if allowed. Never start shots without a locked bible. Version it (bible_v1…); a change invalidates dependent assets — track dependencies.
3. **Choose approach per shot** with the decision rule (5.2). Default A for dialogue. Maintain a shot table: id, tier, method, inputs, seeds, QA scores, status.
4. **Audio first:** write script → VO (TTS/human) → loudness-normalize → align → Rhubarb cues JSON (`rhubarb -f json -r pocketSphinx|phonetic`). Store cues per line. Generate music/SFX after animatic timing.
5. **Animatic:** AI storyboard panels with approved characters (use refs), timed to VO; verify pacing before expensive steps.
6. **Build assets:** parts (See-through / generate-as-parts / SAM+inpaint), verify layers, build rig JSON with pivots/hierarchy/mouth-set, run a "rig stress test" clip (all poses, extreme rotations, all mouth shapes) and QA for gaps/seams.
7. **Animate shots:** compose pose-keyed timelines + procedural layers (blink, eye-dart, breath, hair springs, lip-sync). Use 2s timing by default; 1s for impacts; camera moves on 1s or 2s consistent with style.
8. **Backgrounds:** generate plates with style ref; depth → layers → inpaint; multiplane ratios (4.3); grain overlay; lighting-match to character (color overlay 10-20%).
9. **Generative inserts (C/D):** build prompt = style suffix + action + camera lock + negative; supply start frame (approved), refs (sheet, style, BG), generate N=3-5 takes at low cost tier; auto-QA; pick best; upscale/clean; **stepped retime**; color lock; composite. Never accept a take with palette/on-model fail. Don't chain extensions beyond 2 hops.
10. **3D shots (B):** use `bpy` templates; constant-interpolation keys; inverted-hull + ID lines; deterministic render; export EXR/PNG + passes; composite w/ BG & grain; optional low-strength stylization on held frames only.
11. **Composite & grade:** unify (grain, bloom restraint, halation off), global LUT, same black/white points; add 2D FX sprites; subtitle/typography code-native.
12. **QA loop** (section 7) at every gate; log numbers; escalate failing shots; keep a "known-good" frame library for few-shot VLM.
13. **Export:** ffmpeg: `-c:v libx264 -crf 14 -pix_fmt yuv420p -r 24` (or ProRes master); preserve hold frames (no frame blending); 16:9 + 9:16 via re-framing templates (design safe zones into BG plates).
14. **Do/Don't:**
   - DON'T interpolate with RIFE on character animation; DON'T per-frame img2img; DON'T let a model "redesign" a character; DON'T rely on prompts for identity; DON'T use smooth motion.
   - DO seed everything, store every prompt/seed/ref hash, keep vendor adapters swappable, snap palettes, hold on 2s, add overlap/secondary motion, use moving holds, vary timing, add small hand-made marks (FX, smears, impact frames).
15. **Failure triage table:**
| Symptom | Likely cause | Fix |
|---|---|---|
| Character face changes in clip | weak ref / long clip / too much motion | shorter clip, start+end frame, stronger refs, lower motion, face-region override with puppet/sprite |
| Colors shift mid-shot | VAE/model drift | palette snap per-frame, masked color lock |
| Lines boil | per-frame generation/denoise | stylize on held frames only; line re-draw from keyframe; deflicker lines via warp |
| Rig joints show gaps | no overlap art | extend parent art beneath child; add mesh/bridge piece |
| Puppet looks stiff | linear easing, no overlap | spring follow-through, moving holds, 2s timing, anticipation |
| Mouth looks wrong | cue timing / shapes | shift 1-2 frames earlier, min hold 2f, redraw weak shapes, ensure silence = X |
| Backgrounds mismatch between shots | style drift | style LoRA/ref, location kit, edit same plate for variants |
| Parallax reveals holes | insufficient inpaint | reduce parallax range, inpaint more, add foreground blockers |
| "AI look" overall | smooth motion, gradients, over-detail | simplify, flat shading, 2s timing, paper grain, hand-made accents |

16. **Skill modules to distill from this document:** (a) `style-bible`, (b) `character-sheet-and-parts` (generation + decomposition + verification), (c) `puppet-rig-remotion` (rig JSON schema, renderer, procedural layers), (d) `lipsync-visemes` (Rhubarb/forced-align → cue timeline → hold rules), (e) `toon-blender` (bpy templates, outlines, stepped animation), (f) `ai-keyframe-inbetween` (FLF2V/ToonComposer-like, cleanup stack), (g) `ref-video-insert` (D + post stack), (h) `bg-multiplane` (plates → depth → layers → parallax), (i) `cartoon-qa` (VLM/palette/line/flicker scripts), (j) `shot-router` (decision rule + fallbacks).

---

## 9. Gaps & unverified
- See-through: license/VRAM now verified (section 3A.1); still untested on a non-anime mascot style and on hardware here.
- ToonComposer availability is now verified; still untested: Wan 2.2 FLF2V vs. commercial FLF on a 3-key walk/wave test, and ToonComposer on a rented 80 GB GPU.
- Measure on-model pass-rates for Kling Elements / Seedance refs / Veo ingredients on *your* character across 10 shots each; log cost per accepted second.
- Rhubarb: README descriptions and Arabic behaviour now tested here (section 3A.3b); Arabic *accuracy* vs. real speech and with a human voice is still unmeasured.
- Evaluate Blender 5.x Line Art stability in headless batch; compare to inverted hull.
- Evaluate low-strength stylization on held frames: measure line-width CV and ΔE before/after.
- Critterz: no source later than ~Aug 2026; Q1 2027 release only reported as under discussion; pipeline vendor claims (Woven) conflict.
- **Reddit/community threads not accessible** (tool blocks); real-user results for cartoon-consistency in AI video are therefore secondary (blogs/forums/paid-workflow pages). Re-run this with a browser-capable tool.
- Not tested here: See-through, ToonComposer, ToonCrafter, AniDoc, LVCD (no GPU); the Remotion component was type-checked but not rendered to video; ToonComposer VRAM (57 GB) comes from a README quote in a search result.
- OpenAI Help Center article 20001152 was seen as a search result only (page body not fetched); dates corroborated by Engadget/Axios/NPR/CBS and multiple blogs.
- Arabic lip-sync: validated structurally only (synthetic Piper voice).

---

## 10. Sources (accessed/searched December 2026; confidence per claim in text)

Models, tools, research
1. ToonComposer — https://arxiv.org/html/2508.10881v1 (2025-08; ICLR 2026 listing via https://en.papernotes.org/ICLR2026/video_generation/tooncomposer_streamlining_cartoon_production_with_generative_post-keyframing/) — fetched; built on Wan 2.1 I2V; sketch+reference inputs.
2. AniDoc (CVPR 2025) — https://openaccess.thecvf.com/content/CVPR2025/papers/Meng_AniDoc_Animation_Creation_Made_Easier_CVPR_2025_paper.pdf ; https://arxiv.org/html/2412.14173v1
3. ToonCrafter — https://www.researchgate.net/publication/385962391_ToonCrafter_Generative_Cartoon_Interpolation (SIGGRAPH Asia 2024)
4. LVCD — https://www.researchgate.net/publication/385949766_LVCD_Reference-based_Lineart_Video_Colorization_with_Diffusion_Models (SIGGRAPH Asia 2024)
5. Awesome-Image-Colorization list (AnimeColor, TimeColor, etc.) — https://github.com/MarkMoHR/Awesome-Image-Colorization
6. See-through (SIGGRAPH 2026) — https://github.com/shitagaki-lab/see-through
7. See-through hands-on — https://lilting.ch/en/articles/see-through-anime-layer-decomposition (fetched)
8. Qwen-Image-Layered — https://arxiv.org/html/2512.15603v1 ; https://huggingface.co/papers/2512.15603 (Dec 2025)
9. Bunraku (Live2D from one illustration) — https://arxiv.org/html/2607.27348 (search snippet only; unverified)
10. Qwen-Image-Edit-2511 — https://huggingface.co/Qwen/Qwen-Image-Edit-2511 ; https://docs.comfy.org/tutorials/image/qwen/qwen-image-edit-2511 (Dec 2025)
11. Wan 2.2 first-last-frame — https://stable-diffusion-art.com/wan-2-2-first-last-frame-video/ ; https://comfyui-wiki.com/en/tutorial/advanced/video/wan2.2/wan2-2 ; LoRA training notes https://www.stablediffusiontutorials.com/2025/10/wan2.2-lora-training.html
12. Rhubarb Lip Sync — https://github.com/DanielSWolf/rhubarb-lip-sync (via mirrors https://github.com/wzpan/rhubarb-lip-sync ; Blender add-on https://github.com/scaredyfish/blender-rhubarb-lipsync ; WASM https://unpkg.com/rhubarb-lip-sync-wasm@0.1.8/README.md)
13. Adobe Character Animator mouth shapes — https://www.adobe.com/learn/adobe-character-animator/web/lip-sync-mouth-shapes
14. Meta Oculus viseme reference (15 visemes) — https://developers.meta.com/vr/documentation/native/audio-ovrlipsync-viseme-reference/
15. Rive talking mascots / viseme state machines — https://dev.to/uianimation/how-to-build-real-time-ai-lip-sync-using-rive-state-machine-viseme-data-26o7 ; https://dev.to/uianimation/building-duolingo-style-ai-mascot-animations-with-rive-2446 (vendor/freelancer content; [E5·V3])
16. Mascot lipsync tools compared — https://labmarcel.substack.com/p/the-complete-guide-to-mascot-lipsync

Video generation landscape (mostly vendor-adjacent; [E5·V3])
17. Kompozy, "How AI anime is created" — https://kompozy.io/guides/how-ai-anime-is-created (fetched)
18. Best AI video model for anime 2026 — https://www.screenweaver.ai/blog/best-ai-video-model-anime ; https://cinemagiq.com/resources/ai-video-generator-anime ; https://lumalabs.ai/news/ai-anime-video-generators-creators ; https://openart.ai/blog/best-ai-video-generators-for-anime/
19. Long-form character consistency guide — https://www.aimagicx.com/blog/long-form-ai-video-character-consistency-guide-2026
20. Seedance 2.0 vs Kling 3.0 vs Veo 3.1 — https://dev.to/sora2hubteam/seedance-20-vs-kling-30-vs-veo-31-which-ai-video-model-for-which-job-5fop ; https://www.elser.ai/blog/kling-vs-seedance-vs-veo-for-anime-videos-which-ai-model-wins-in-2026 ; https://aivideobootcamp.com/blog/seedance-vs-kling-vs-veo-2026/
21. Sora shutdown (2026-03-24) — https://www.axios.com/2026/03/24/openai-discontinue-sora-video-app ; https://engadget.com/ai/openai-is-shutting-down-its-sora-video-generation-app-211023358.html ; https://npr.org/2026/03/25/g-s1-115055/openai-pulls-the-plug-on-sora-the-viral-ai-video-app-that-sparked-deepfake-concerns

Productions and techniques
22. Critterz — https://deadline.com/2026/05/open-ai-produced-animated-family-film-critterz-cannes-1236879586/ ; https://variety.com/2026/film/global/critterz-agc-1236736009/ ; https://www.cartoonbrew.com/feature-film/critterz-ai-feature-openai-cannes-254237.html ; status/pipeline claims (Woven, missed Cannes) from https://studio.aifilms.ai/blog/critterz-ai-animated-feature-woven-filmmakers and https://www.documentarytube.com/blog/openais-ai-animated-movie-critterz-missed-its-cannes-debut-heres-what-happened/ — conflicting; treat as [K·V3].
23. Netflix "The Dog & The Boy" — https://en.wikipedia.org/wiki/The_Dog_%26_the_Boy ; https://www.vice.com/en/article/netflix-anime-dog-and-the-boy-ai-generated-art ; https://fortune.com/2023/02/02/netflix-japan-ai-anime-backlash-labor-shortage/ ; https://www.cartoonbrew.com/tech/netflix-japan-ai-dog-and-boy-225631.html (Feb 2023)
24. Corridor "Anime Rock, Paper, Scissors" — https://www.provideocoalition.com/live-action-to-anime-with-corridor-digital/ ; https://www.provideocoalition.com/nab-2023-how-ai-and-puget-systems-helped-corridor-digitals-anime-rock-paper-scissors-come-to-life/ ; https://80.lv/articles/turning-video-footage-into-anime-with-stable-diffusion (2023)
25. Guilty Gear Xrd (Motomura, GDC 2015) — https://gdcvault.com/play/1022031/GuiltyGearXrd-s-Art-Style-The ; https://www.ggxrd.com/Motomura_Junya_GuiltyGearXrd.pdf ; https://docswell.com/s/ASW_Academy/5LVY67-GG-Toonline-Eng ; Japanese reports https://game.watch.impress.co.jp/docs/news/20150307_691725.html ; https://www.famitsu.com/news/201508/27087024.html
26. Spider-Verse linework/compositing — https://history.siggraph.org/learning/linework-in-spider-man-across-the-spider-verse-by-grochola-maccari-lee-and-boulet-gilly ; https://history.siggraph.org/learning/non-photorealistic-compositing-of-the-spider-verse-by-davignon-and-st-clair/ ; https://beforesandafters.com/2024/01/10/giving-spider-man-across-the-spider-verse-that-crucial-hand-made-quality/ ; https://www.cartoonbrew.com/feature-film/if-its-not-broke-break-it-sony-imageworks-renegade-approach-to-spider-man-into-the-spider-verse-167321.html
27. Arcane (weak sources) — https://buildstatus.puri.sm/art-making-arcane-3 [K·V3]
28. Blender Grease Pencil 5.0/5.1 notes — https://developer.blender.org/docs/release_notes/5.0/grease_pencil/ ; https://developer.blender.org/docs/release_notes/5.1/grease_pencil/ ; https://docs.blender.org/manual/en/dev/grease_pencil/index.html
29. Blender Studio Cowboi / Toon Character Workflow / Wing It — https://studio.blender.org/blog/cowboi/ ; https://studio.blender.org/training/toon-character-workflow/ ; https://studio.blender.org/blog/shading-and-rendering-of-wing-it
30. Make It Toon! — https://superhivemarket.com/products/make-it-toon ; compositor line-art tool https://80.lv/articles/create-line-art-from-rendered-images-in-blender-s-compositor-with-this-tool/

Not independently verified (background knowledge, tagged K): MangaNinja, Anime2Sketch, RIFE/FILM/AnimeInterp/EISAI behavior on cel animation, Preston Blair chart specifics, ffmpeg deflicker usage, Spine/Rive/Live2D licensing, Reddit community consensus (r/StableDiffusion, r/blender, r/animation: not fetched). Reddit/animator-blog coverage in this report is therefore thin; treat community-derived heuristics (retime to 2s, held-frame stylization, face-normal transfer) as practitioner consensus, not measured results.

Second-pass sources (2026-12-09/10)
31. See-through repo (Apache-2.0, VRAM) — https://github.com/shitagaki-lab/see-through (fetched 2026-12)
32. ToonComposer HF — https://huggingface.co/TencentARC/ToonComposer (fetched; MIT, base Wan2.1-I2V-14B-480P); GitHub/README quote via search https://github.com/TencentARC/ToonComposer
33. ToonCrafter repo — https://github.com/ToonCrafter/ToonCrafter (fetched)
34. AniDoc repo — https://github.com/ant-research/AniDoc (fetched)
35. LVCD repo — https://github.com/luckyhzt/LVCD (fetched)
36. Meta Animated Drawings (archived) — https://github.com/facebookresearch/AnimatedDrawings (fetched)
37. Sora discontinuation — https://help.openai.com/en/articles/20001152 (search result); https://www.engadget.com/ai/openai-is-shutting-down-its-sora-video-generation-app-211023358.html (fetched); https://www.axios.com/2026/03/24/openai-discontinue-sora-video-app ; https://www.cbsnews.com/news/sora-ai-openai-discontinues/ ; API date: https://twinailabs.com/en/blog/sora-api-shutdown-september-2026 ; https://hugin.studio/news/september-27-shut-down-in-one-tense (notes OpenAI ledger/Azure inconsistencies)
38. yosefk, "The state of AI for hand-drawn animation inbetweening" — https://yosefk.com/blog/the-state-of-ai-for-hand-drawn-animation-inbetweening.html (2024-04-17, fetched)
39. Remotion docs — https://www.remotion.dev/docs/using-randomness ; https://www.remotion.dev/docs/use-current-frame ; https://www.remotion.dev/docs/flickering
40. Blender 5.0/5.1 GP notes — https://developer.blender.org/docs/release_notes/5.0/grease_pencil/ ; https://developer.blender.org/docs/release_notes/5.1/grease_pencil/ (5.1 page 403 on fetch; seen via search); https://cgcookie.com/posts/everything-new-in-blender-5-0
41. Wan-Animate paper — https://arxiv.org/html/2509.14055v1 ; Playbook3D workflow — https://playbook3d.gumroad.com/l/vpjph
42. Rhubarb 1.14.0 release zip (tested) — https://github.com/DanielSWolf/rhubarb-lip-sync/releases/download/v1.14.0/Rhubarb-Lip-Sync-1.14.0-Linux.zip ; Piper TTS voices — https://huggingface.co/rhasspy/piper-voices (en_US-lessac-medium, ar_JO-kareem-medium)
43. Critterz updates — https://www.documentarytube.com/blog/openais-ai-animated-movie-critterz-missed-its-cannes-debut-heres-what-happened/ ; https://www.peepstune.com/openais-ai-animated-movie-critterz-missed-its-cannes-2026-target/
44. Series-workflow vendor guides (E5) — https://higgsfield.ai/blog/keep-characters-consistent-ai-animated-series ; https://www.screenweaver.ai/blog/ai-anime-production-pipeline ; https://www.elser.ai/blog/ai-anime-production-workflow-explained
