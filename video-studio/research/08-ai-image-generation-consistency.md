# 08 - AI Image Generation for Video Production: Models, Prompting, Consistency

Status: researched 2026-12-09/10 in three passes (~45 searches + ~55 page fetches). Tags follow 00-methodology/RESEARCH-METHOD.md: [E2] primary page read, [E4] expert consensus, [E5] single/secondary source, [K] unverified background knowledge, [T] tested here; [·V3] = fast-decaying, re-verify by 2027-03. Section 0/0a/0b-i/0b-ii and 0b SUPERSEDE older body text where they conflict (e.g. body 2.2 still mentions gpt-image-1.5 and old Nano Banana ids). Model versions and prices churn monthly; the agent must re-verify prices from the live pricing page before any large batch (see Section 8).

---

## 0. Key claims

Tag format per RESEARCH-METHOD.md: `[evidence·volatility·date]`. E2 = read on the official/primary page by fetch in this session; E5 = secondary/aggregator/vendor-blog; T = run in this container. All rows V3 (re-verify every 90 days, i.e. by 2027-03). Legacy tags in the body were converted: [H]->E4, [M]->E5, [L]/[K]->K, [P]->E2.

| ID | Claim | Value | Tag | Source |
|---|---|---|---|---|
| C-08-001 | OpenAI current image model ids | `gpt-image-2.5-sunburst` (editing precision), `gpt-image-2.5-flare` (fast), GPT-Image-2.6 Sunburst/Flare; `gpt-image-2` still listed | [E2·V3·2026-12] | https://developers.openai.com/api/docs/guides/image-generation |
| C-08-002 | OpenAI `gpt-image-1` status | shut down 2026-10-23 | [E2·V3·2026-12] | https://developers.openai.com/api/docs/guides/image-generation |
| C-08-003 | OpenAI max resolution / sizes | custom WxH: both edges multiple of 16, ratio <=3:1, max edge 3840, 655,360-8,294,400 px (4K); >2560x1440 "experimental" on 2.5 | [E2·V3·2026-12] | https://developers.openai.com/api/docs/guides/image-generation |
| C-08-004 | OpenAI transparency | `background="transparent"` with `output_format` png or webp is documented (per-model support not tabulated; smoke-test) | [E2·V3·2026-12] | https://developers.openai.com/api/docs/guides/image-generation |
| C-08-005 | OpenAI vector/animated output | `output_format="svg"` (n=1, edits need raster input) and `"gif"` (`frame_count` 2-16, `frame_duration_ms` 20-2000) | [E2·V3·2026-12] | https://developers.openai.com/api/docs/guides/image-generation |
| C-08-006 | OpenAI price | GPT-Image-2.5: $8/M image-in, $2/M cached, $30/M image-out; gpt-image-2 1024x1024 est. $0.006 low / $0.053 medium / $0.211 high | [E2·V3·2026-12] | https://developers.openai.com/api/docs/guides/image-generation |
| C-08-007 | OpenAI reference images | `images.edit(image=[...])` takes a list (docs example: 4); no max stated; mask edits: first image is edited, rest are references; quality low..max | [E2·V3·2026-12] | https://developers.openai.com/api/docs/guides/image-generation |
| C-08-008 | Google image model ids | `gemini-nano-banana-3` (latest), `gemini-nano-banana-2.1`, `gemini-3.1-flash-image` (NB2), `gemini-3.1-flash-lite-image`, `gemini-3-pro-image` (NB Pro); `gemini-2.5-flash-image` deprecated, shuts down 2027-03-15 | [E2·V3·2026-12] | https://aistudio.google.com/docs/image-generation ; https://aistudio.google.com/docs/pricing |
| C-08-009 | Google price per image (std/batch) | NB3 & 2.1: 1K $0.0336/$0.0168, 2K $0.0504/$0.0252, 4K $0.113/$0.0567, 8K $0.3402/$0.1701 (NB3); 3.1 Flash: 0.5K $0.045, 1K $0.067, 2K $0.101, 4K $0.151; Pro: 1K-2K $0.134, 4K $0.24 | [E2·V3·2026-12] | https://aistudio.google.com/docs/pricing |
| C-08-010 | Google max resolution | 4K all; 8K NB3 only; 0.5K 3.1 Flash only | [E2·V3·2026-12] | https://aistudio.google.com/docs/image-generation |
| C-08-011 | Google reference images | 14 total; NB3/2.1/3.1 Flash: <=10 object + <=4 character; Gemini 3 Pro Image: <=6 object + <=5 character + <=3 style | [E2·V3·2026-12] | https://aistudio.google.com/docs/image-generation |
| C-08-012 | Google transparency + layering + upscaling | `response_format.background="transparent"` (NB3; not with jpeg); `image_config.task="svg_layering"` (3-6 layers, SVG + PNG preview, >=300 s timeout); `task="upscale"` (to 2K/4K/8K, no prompt) | [E2·V3·2026-12] | https://aistudio.google.com/docs/image-generation |
| C-08-013 | Google character-consistency guidance | feed previously generated images into later prompts; add a pose reference for complex poses | [E2·V3·2026-12] | https://aistudio.google.com/docs/image-generation |
| C-08-014 | Midjourney reference params | `--oref` works on V7 only; V8.x uses the Edit Model (up to 4 reference images); `--cref` only V6/Niji 6; `--sref` V6+ . Official docs returned 403 to fetcher, so secondary | [E5·V3·2026-12] | https://docs.midjourney.com/hc/en-us/articles/36285124473997-Omni-Reference (via search summary) |
| C-08-015 | Midjourney API | no official public API found | [E5·V3·2026-12] | https://wink.ai/blog/midjourney-v8 |
| C-08-016 | FLUX.2 variants and refs | pro/max/flex up to 8 refs via API (10 in playground); klein up to 4; dev recommended <=6; output up to 4 MP; hex colour + JSON prompts | [E2·V3·2026-12] | https://docs.bfl.ml/flux_2/flux2_overview.md |
| C-08-017 | FLUX.2 licences | klein 4B Apache-2.0; klein 9B and dev non-commercial | [E2·V3·2026-12] | https://docs.bfl.ml/flux_2/flux2_overview.md |
| C-08-018 | FLUX.2 pro on Replicate | up to 8 reference images, total input cap 9 MP, edit up to 4 MP; structured JSON prompt keys scene/subjects/style/lighting/camera/color_palette | [E2·V3·2026-12] | https://replicate.com/black-forest-labs/flux-2-pro |
| C-08-019 | FLUX 3 Image exists | up to 10 reference images; bounding-box layout `[top,left,bottom,right]` on 0-1000 grid; `grounding` (web) on by default; FLUX.2 still supported; Kontext docs recommend FLUX.2 for new work | [E2·V3·2026-12] | https://docs.bfl.ml/flux_3/flux3_image_overview.md ; https://docs.bfl.ml/llms.txt |
| C-08-020 | FLUX 3 Image price | ~$0.048 per 1K image, $0.10 2K, $0.607 4K; FLUX 3.1 (2026-12-03) $0.030/MP quality, $0.015/MP fast | [E5·V3·2026-12] | https://kingy.ai/blog/flux-3-image-specs-benchmarks-comparison/ ; https://dev.to/yeekal/flux-31-image-whats-new-what-it-can-do-and-where-it-still-breaks-4bkl |
| C-08-021 | fal FLUX.2 edit schema | `fal-ai/flux-2-pro/edit`: `prompt`, `image_urls`, `image_size` (default auto), `output_format` jpeg\|png, `safety_tolerance` "1"-"5" | [E2·V3·2026-12] | https://fal.ai/models/fal-ai/flux-2-pro/edit/api |
| C-08-022 | Seedream refs on fal | `fal-ai/bytedance/seedream/v4/edit`: <=10 `image_urls`; inputs+outputs <=15; `image_size` incl. auto_2K/auto_4K | [E2·V3·2026-12] | https://fal.ai/models/fal-ai/bytedance/seedream/v4/edit/api |
| C-08-023 | Seedream 5.0 Pro price | ~$0.045/image up to ~1.5-2.4 MP, $0.09 above; extra refs ~$0.003-0.005; endpoints `bytedance/seedream/v5/pro/{text-to-image,edit}` | [E5·V3·2026-12] | https://www.getmaxim.ai/bifrost/llm-cost-calculator/model/seedream-5-0-pro |
| C-08-024 | Ideogram price | 4.0 Turbo $0.03 / Default $0.06 / Quality $0.10; 3.0 Quality $0.09; Character Reference (3.0 only) $0.10/$0.15/$0.20 | [E2·V3·2026-12] | https://ideogram.ai/features/api-pricing |
| C-08-025 | Ideogram references | `style_reference_images` (+ `style_codes`, `style_preset`); `character_reference_images` supports ONE image (+ optional mask); `style_type` AUTO/GENERAL/REALISTIC/DESIGN/FICTION | [E2·V3·2026-12] | https://developer.ideogram.ai/api-reference/api-reference/generate-v3 |
| C-08-026 | Recraft V4 | `recraftv4` $0.04 (1K), `recraftv4_vector` $0.08 SVG, `recraftv4_pro` $0.25 (2K), `recraftv4_pro_vector` $0.30; `style_reference_urls` up to 10; custom style creation $0.005 | [E2·V3·2026-12] | https://www.recraft.ai/docs/api-reference/models/recraft-v4.md |
| C-08-027 | Qwen-Image-Edit-2511 | Apache-2.0; improved character consistency/multi-person fusion; fal `fal-ai/qwen-image-edit-plus` (`image_urls`, `guidance_scale` 4, 50 steps); no max images stated | [E2·V3·2026-12] | https://huggingface.co/Qwen/Qwen-Image-Edit-2511 ; https://fal.ai/models/fal-ai/qwen-image-edit-plus/api |
| C-08-028 | BiRefNet | MIT licence; ~3.5 GB VRAM fp16 at 1024^2; fal `fal-ai/birefnet/v2` | [E2·V3·2026-12] | https://raw.githubusercontent.com/ZhengPeng7/BiRefNet/main/README.md ; https://fal.ai/models/fal-ai/birefnet/v2/api |
| C-08-029 | LoRA trainers | fal `fal-ai/flux-2-trainer` (default 1000 steps, lr 5e-5, >=10 images suggested); `fal-ai/flux-lora-fast-training` (>=4 images, `trigger_word`, `is_style`); ai-toolkit supports FLUX.2 dev/klein-base, Qwen-Image (2512/2.1), Z-Image, SDXL, Kontext-dev, Qwen-Image-Edit, video LoRAs | [E2·V3·2026-12] | https://fal.ai/models/fal-ai/flux-2-trainer/api ; https://raw.githubusercontent.com/ostris/ai-toolkit/main/README.md |
| C-08-030 | Face-adapter papers | InstantID: single face image, SD1.5/SDXL plug-in (IdentityNet); PuLID: tuning-free, Lightning T2I branch; IP-Adapter: 22M params, decoupled cross-attention | [E1·V2·2026-12] | https://arxiv.org/abs/2401.07519 ; https://arxiv.org/abs/2404.16022 ; https://arxiv.org/abs/2308.06721 |
| C-08-031 | Runway i2v input rules | `promptImage` position first/last; Veo 3.1 ratios 1280:720, 720:1280, 1080:1920, 1920:1080 (4/6/8 s); Kling 3.0 Pro 1920:1080, 1080:1920, 1440:1440; Kling 3.0 4K 3840:2160; gen4.5 1280:720, 720:1280, 1104:832, 960:960, 832:1104, 1584:672 | [E2·V3·2026-12] | https://docs.dev.runwayml.com/api/ |
| C-08-032 | Gemini API Veo | Veo 3.1 preview ids on Gemini API shut down 2026-10-22; migrate to Gemini Omni Flash (`gemini-omni-1.2-flash`, 3-15 s) | [E2·V3·2026-12] | https://aistudio.google.com/docs/video |
| C-08-033 | Arabic text support | Google lists Arabic (ar-EG) among best-performing languages; community tests: GPT Image 2 best but long text still errs; no independent benchmark and no first-hand test possible (no keys) | [E5·V3·2026-12] | https://aistudio.google.com/docs/image-generation ; https://www.the-aicity.com/2026/04/chatgpt-images-2-arabic-image-generation.html |
| C-08-034 | Numeric consistency scorer | ArcFace (InsightFace buffalo_l) + CLIP ViT-B/32 + Lab palette script runs on CPU; selftest PASS (same-face crop: ArcFace 0.95, CLIP 0.93; different content: no face, CLIP 0.34) | [T·V2·insightface2.1·torch2.15] | /home/user/genius000-king/video-studio/tools/image/consistency_score.py |

---

## 0a. Consistency stack: decision procedure (recurring character + style bible)

**Step 0 - build the bible once** (character.json + style_bible.md; see 4.6): identity text block (60-100 words), outfit variants, 6-8 hex palette with roles, lighting/lens rules, "never" list, approved sref/refs. [E4·V3]

**Step 1 - choose the engine** (first rule that matches wins):

| Situation | Use | Why / evidence |
|---|---|---|
| <= ~30 frames, photoreal or stylized, need results today | **Reference-image editing model** (Nano Banana Pro for up to 5 character refs; NB3/2.1 up to 4 character + 10 object; FLUX.2 pro up to 8; FLUX 3 Image up to 10; Seedream up to 10; GPT `images.edit` list) | No training; vendors document multi-reference consistency [E2·V3·2026-12] (C-08-010/011/016/019/022) |
| Need to *change* an existing frame (relight, outfit, re-pose, aspect) | **Edit model** with the frame as image 1 and an explicit "change only X, keep everything else identical" | OpenAI mask/markup edits, Gemini conversational edits, FLUX.2/Kontext edit [E2·V3·2026-12] |
| 100+ frames of one identity, extreme angles/lighting, or per-frame cost matters | **LoRA** (character) trained on a curated set (below), optionally + reference edit | LoRA bakes identity into weights; reference methods drift over long chains [E5·V3] |
| Distinct hand-drawn / unusual style across a whole film | **Style LoRA** (`is_style=true` on fal fast trainer; 30-100 images) | Reference style only approximates [E5·V3] |
| Face lock inside an open ComfyUI graph, no training | **PuLID-FLUX (v0.9.1)** for FLUX, **InstantID** for SDXL (pose-constraining) | READMEs/papers [E2·V3·2026-12] (C-08-030); fidelity weaker than LoRA for male faces in v0.9.0 |
| Look-dev only (mood, painterly) | Midjourney `--sref` (V6+), `--oref` on V7 | C-08-014 [E5·V3] |
| Logo/flat mascot as vector | Recraft style (`style_reference_urls` up to 10) or OpenAI SVG | C-08-026, C-08-005 |

**Step 2 - turnaround and expression sheets** (the canonical references):
1. Generate 8-16 candidates of the character in neutral light with the strongest model; pick one hero image (human or vision-scorer).
2. From the hero, generate a **turnaround sheet** (front, 3/4, profile, back; A-pose; flat grey; colour swatches) and an **expression sheet** (3x3: neutral, happy, laughing, sad, angry, surprised, worried, smug, sleepy) plus **mouth-shape sheet** for lip-sync (templates 3.4/3.5). Always pass the hero as image 1.
3. Crop programmatically into 5-8 single-view PNGs (face front, face 3/4, profile, full body front, full body back, outfit detail). Save under `assets/characters/<id>/refs/`.
4. Gate each crop with the numeric scorer against the hero (ArcFace >= 0.5, see Step 4) before it becomes a reference. Reject sheets with inconsistent faces (common: the 5th view drifts).
5. For every shot pass refs in a fixed order (face, full body, outfit, style) and label them in the prompt; **always reference the canonical sheet, not the previous output** to avoid telephone-game drift. [E4·V3] (Google docs advise feeding earlier generated images for 360-degree views; use canonical ones.)

**Step 3 - LoRA recipe (when Step 1 says LoRA)**
- Dataset: character 15-40 images (fal fast trainer says >= 4, flux-2-trainer suggests >= 10) [E2·V3·2026-12]; mix angles, expressions, lighting, backgrounds, 3 crop levels; synthetic sets from the hero sheet are fine but must pass the face gate (>=0.5) [E4·V3]. Style: 30-100 images.
- Captions: one `.txt` per image with the same stem; describe what varies, not the identity; `[trigger]` placeholder is replaced by `trigger_word` in ai-toolkit [E2·V3·2026-12]; fal trainers need `default_caption` if captions missing.
- Steps: fal `flux-2-trainer` defaults 1000 steps, lr 5e-5 [E2·V3·2026-12]; community practice 80-100 steps/image => 1000-2500 steps for 15-30 images, rank 16-32, save every 250 steps and choose by sample grid [E5·V3]. Qwen-Image LoRA 1000-3000 steps rank 16 [K·V3].
- Cost: fal ~$2 per 1000 steps FLUX.1-fast, ~$8/1000 FLUX.2 (secondary), so $3-20 per character [E5·V3].
- Licence trap: FLUX.2 [dev] and [klein] 9B weights are non-commercial; klein 4B is Apache-2.0; Qwen-Image Apache-2.0 [E2·V3·2026-12].
- Inference: LoRA strength 0.7-1.0, add reference edit for outfit/pose; re-score with Step 4.

**Step 4 - verify numerically** (tool: `video-studio/tools/image/consistency_score.py` [T·V2·insightface2.1·torch2.15]):
- **Face identity**: InsightFace `buffalo_l` ArcFace 512-d embedding, cosine vs best-of-references. Starting thresholds: >= 0.50 pass, 0.35-0.50 human review, < 0.35 fail; "no face found" = fail for close-ups. These are heuristics to calibrate per project on 20 known-good/known-bad frames [K·V3] (selftest only proves the plumbing: same-person crop 0.95).
- **Style/scene**: CLIP ViT-B/32 image-image cosine vs style refs: >= 0.80 pass, 0.65-0.80 review, < 0.65 fail [K·V3]. CLIP measures semantic+style similarity, not identity; do not use it alone for faces.
- **Palette**: k-means dominant Lab colours, symmetric nearest-colour deltaE76: <= 15 pass, 15-25 review, > 25 fail [K·V3]; fix by LUT/histogram match rather than regenerate.
- Command: `python3 -I video-studio/tools/image/consistency_score.py --refs hero.png sheet_front.png --cands out/*.png --json scores.json`. Combine with the LLM rubric (Section 7.2): hard fail if face verdict = fail, then rank by weighted sum.
- Drift watch: compute mean ArcFace of every shot vs the hero across the film; flag a monotonic downward trend (>0.1 over 20 shots) and re-anchor on the canonical sheet.

**Photoreal vs stylized**: photoreal faces expose drift most (skin tone, hairline, age); use best multi-ref model + ArcFace gate + LoRA if >100 shots. Stylized/cartoon holds well with hero sheet + style block; LoRA mainly to lock line weight and palette. [E5·V3]

---

## 0b-i. Image -> video first frame (rules per video model)

Primary data: Runway API model table [E2·V3·2026-12] (C-08-031); other rows secondary.

1. **Generate the keyframe at the video model's native ratio; never rely on the video model to crop or stretch.** Runway: explicit `ratio` that differs from the image *stretches* it (secondary [E5·V3]); Kling i2v follows the first frame and accepts input ratio 1:2.5-2.5:1 [E5·V3]; Veo 3.1 only 16:9/9:16 (others cropped) [E5·V3]; Runway lists Veo 3.1 as 1280x720, 720x1280, 1080x1920, 1920x1080, 4/6/8 s [E2·V3·2026-12].
2. **Resolution targets**: 16:9 -> 1920x1080 (Kling 3.0 Pro 1920:1080; Seedance 1920:1080), 1280x720 for standard tiers; 9:16 -> 1080x1920; square 1:1 -> 1440x1440 (Kling Pro) or 960x960 (standard); gen4.5 also 1104x832 (4:3), 1584x672 (21:9). 4K tiers: Kling 3.0 4K 3840x2160 / 2160x3840 / 2880x2880; Seedance 2.5 4K; Kling 4 `auto_4k` [E2·V3·2026-12]. Generate stills at >= the target (2K for 1080p, 4K for 4K) and downscale; do not feed sub-256 px images (h3_max minimum) [E2·V3·2026-12]; Grok Imagine requires ratio 0.4-2.5 [E2·V3·2026-12].
3. **Safe areas and negative space**: reserve the title/lower-third zone as smooth low-contrast gradient in the still (prompt: "left 40% empty, minimal detail"); keep subjects 8-10% inside every edge (camera moves and video-model drift crop edges); no text, logos or signage in the still (video models warp them), add text in Remotion after. [E4·V3]
4. **First+last frame** (Veo 3.1, Kling 3.0, Hailuo 3, Seedance, Wan 3 keyframe mode): generate both stills with the same refs and identical lighting direction/colour temperature; with both frames, output ratio follows the first frame [E2·V3·2026-12]. Last frame alone unsupported on Veo 3.1 [E2·V3·2026-12].
5. **Reference mode vs keyframe mode** cannot be mixed in Hailuo/Seedance/Wan; Kling O3 allows 7 reference images, Kling 4 and Kling 4 Flash 10, Hailuo3 fast/lite 9 [E2·V3·2026-12] - use character-sheet crops as references for identity in video.
6. **Compose for motion**: leave headroom/lead room in the direction of intended camera move; avoid extreme close-ups of hands/text; flat-ish lighting with a clear key direction gives fewer flicker artefacts [E5·V3].
7. **Vertical deliverables**: generate a dedicated 9:16 composition from the same refs rather than outpainting 16:9 (Section 5.1).
8. Gemini-API Veo preview ids were retired 2026-10-22; check the current i2v endpoint before wiring [E2·V3·2026-12] (C-08-032).

---

## 0b-ii. Arabic text rule (summary)

Models cannot be trusted to render *correct* Arabic: even the best (GPT Image 2.x in community tests; Google lists ar-EG as a best-supported language [E2·V3·2026-12]) still produce joining/diacritic/word errors in long strings; evidence = community Arabic-language tests and vendor-adjacent blogs only, no controlled benchmark [E5·V3] (the-aicity.com Apr/Jun 2026, ramos-almasry.com Feb 2026, elamiriai.com, kolbo.ai). Models/claims: GPT Image 2 (best in one multi-model test), Nano Banana Pro/2 (improved vs original; Pro can still distort, per a Ramadan-image guide), Qwen-Image (vendor blog claims Arabic, unverified [K·V3]), FLUX 3 Image docs say nothing on Arabic, Qwen-Image-Edit-2511 card makes no text claim [E2·V3·2026-12]. **Operating rule: generate the plate with negative space, composite Arabic in code** (Remotion/HTML with Noto Naskh Arabic / IBM Plex Sans Arabic / Cairo / Tajawal, `direction: rtl`, proper shaping via browser), and use in-image Arabic only for short decorative display text verified by OCR. No first-hand render test was possible (no API keys in this container).

---

## 0b. SECOND PASS: PRIMARY-SOURCE VERIFIED UPDATES (read first; these SUPERSEDE conflicting statements elsewhere in this file)

Second pass fetched primary pages (OpenAI developers docs, Google AI Studio docs + pricing, fal.ai model API pages, Recraft API docs, GitHub READMEs, Ideogram API reference). Tag **[E2·V3·2026-12]** = read on a primary page on 2026-12-09. Midjourney docs returned HTTP 403 to the fetcher (so MJ remains secondary).

### 0.1 Corrections to the first pass

1. **OpenAI current models are `gpt-image-2.5-sunburst`, `gpt-image-2.5-flare`, and GPT-Image-2.6 Sunburst/Flare** (Sunburst = editing precision, Flare = fast everyday) [E2·V3·2026-12]. `gpt-image-2` still exists; **`gpt-image-1` was shut down Oct 23, 2026** [E2·V3·2026-12]. So the "use gpt-image-1.5 for transparency" workaround is dead; do not rely on it.
2. **Transparent background IS documented for OpenAI**: `background="transparent"` with `output_format` `png` or `webp` [E2·V3·2026-12] (the page does not list per-model support; smoke-test on the exact model id before relying on it). This resolves the earlier "contested" status in favour of supported.
3. **OpenAI can output SVG and GIF** [E2·V3·2026-12]: `output_format="svg"` on `/v1/images/generations` and `/v1/images/edits` (n must be 1; no streaming/partial_images/output_compression; edits need raster input; optional `svg.model`; `quality` controls the internal reference image; output is static, no scripts/external resources/embedded rasters) and `output_format="gif"` with `frame_count` 2-16 (default 9), `frame_duration_ms` 20-2000 (default 200), `size` auto or WxH in multiples of 16. Docs say SVG/GIF are for the GPT-Image-2.6 models. This is a major change: native SVG from OpenAI competes with Recraft; test both for logo/icon/flat-art quality.
4. **OpenAI sizes/quality** [E2·V3·2026-12]: recommended 1024x1024, 1536x1024, 1024x1536; Sunburst/Flare accept custom WxH with both edges multiples of 16, aspect between 1:3 and 3:1, max edge 3840, total pixels 655,360-8,294,400 (4K); for 2.5, above 2560x1440 is "experimental". `quality`: low/medium/high/xhigh/max/auto (xhigh/max only on 2.5/2.6; default auto; `gpt-image-2` only up to high). 2.6 adds a `complexity` param (low/medium/high, default high, no separate fee). Pricing: GPT-Image-2.5: $8/M image input tokens, $2/M cached image input, $30/M image output, $5/M text input; 2.6 image output $30/M. Old gpt-image-2 per-image estimates at 1024x1024: $0.006 low / $0.053 medium / $0.211 high. Edit mask must have alpha, same format+size as image, <50MB. `images.edit` accepts a list of images (docs example passes four); with markup/mask edits the first image is the one edited and the rest are references. **Markup-guided editing** (`markup=` annotation PNG over the image: draw arrows/circles for where to change) is a new director-friendly control. Also Responses API image tool: `{"type":"image_generation","model":...,"action":"auto|generate|edit","quality":...}`, with `previous_response_id` for multi-turn consistency.
5. **Google's model line is newer than first-pass claimed** [E2·V3·2026-12]: model ids `gemini-nano-banana-3` (latest), `gemini-nano-banana-2.1`, `gemini-3.1-flash-image` (Nano Banana 2), `gemini-3.1-flash-lite-image` (NB2 Lite), `gemini-3-pro-image` (Nano Banana Pro), `gemini-2.5-flash-image` (legacy, **deprecated, shuts down Mar 15, 2027**). Prices per image (standard / batch) [E2·V3·2026-12]:
   - nano-banana-3: 1K $0.0336 / $0.0168; 2K $0.0504 / $0.0252; 4K $0.113 / $0.0567; **8K $0.3402 / $0.1701**
   - nano-banana-2.1: same as NB3 for 1K/2K/4K
   - gemini-3.1-flash-image: 0.5K $0.045; 1K $0.067; 2K $0.101; 4K $0.151
   - gemini-3.1-flash-lite-image: 1K $0.0336 / $0.0168
   - gemini-3-pro-image: 1K/2K $0.134; 4K $0.24
   - image generation is not in the free tier.
   Capabilities: up to **14 reference images total**; Nano Banana 3 / 2.1 / 3.1 Flash: up to 10 object images + up to 4 character images; Gemini 3 Pro Image: up to 6 object + 5 character + 3 style references [E2·V3·2026-12]. Aspect ratios incl. 1:1, 3:4, 4:3, 5:4, 16:9, 9:16 and (NB3/2.1/3.1 Flash) extreme 1:4, 4:1, 1:8, 8:1; fal's NB-Pro endpoint lists auto, 21:9, 16:9, 3:2, 4:3, 5:4, 1:1, 4:5, 3:4, 2:3, 9:16, 4:1, 1:4, 8:1, 1:8 [E2·V3·2026-12]. `image_size` 1K/2K/4K (8K NB3 only; 512 only 3.1 Flash). **Native alpha**: `response_format.background` = `auto|transparent|opaque` (docs example: stickers on `gemini-nano-banana-3`; transparent + image/jpeg returns 400; treat alpha < 16 as empty) [E2·V3·2026-12]. **`image_config.task="upscale"`** (native 1-14 image upsampling to 2K/4K/8K; no text prompt allowed, no aspect_ratio, no tools/thinking) and **`image_config.task="svg_layering"`** (returns an SVG plus PNG preview; layer decomposition 3-6 layers on NB3 v1beta; single-turn only; client timeout >= 300 s; thinking_level `high` helps complex layer splits) [E2·V3·2026-12]. `thinking_level`: NB3/2.1 minimal|medium|high (default medium); 3.1 Flash/Flash-Lite minimal|high (default minimal); cannot be disabled, thinking tokens are billed; do not set max_output_tokens [E2·V3·2026-12]. New SDK surface: `client.interactions.create(model=..., input=..., response_format={...}, generation_config={...}, previous_interaction_id=...)` and output `interaction.output_image.data` (base64). Arabic (ar-EG) is on Google's list of best-performing languages [E2·V3·2026-12]. Docs guidance for character consistency: feed previously generated images into later prompts; supply a pose reference image for complex poses [E2·V3·2026-12].
6. **Recraft V4 API** [E2·V3·2026-12]: model ids `recraftv4` (raster 1K, $0.04), `recraftv4_vector` (SVG, $0.08), `recraftv4_pro` (raster 2K, $0.25), `recraftv4_pro_vector` (SVG, $0.30); default model if omitted is `recraftv4_1`. Endpoints `POST https://external.api.recraft.ai/v1/images/generations` and `POST https://external.api.recraft.ai/v1/styles` (create style, $0.005, send `model` + `image_urls`; styles are bound to the model they were created with). Style control: `style_id` (UUID) or `style_reference_urls` (up to 10 URLs) plus `style_match` flexible|precise; curated `style` is NOT supported in V4. Colors: `controls.colors=[{"rgb":[255,102,0]}]`, `controls.background_color={"rgb":[...]}`; `negative_prompt`, `text_layout`, `artistic_level`, `no_text` unsupported. Bearer auth; result URLs are temporary (~24 h): download immediately. On fal: `fal-ai/recraft/v4/pro/text-to-vector` takes `prompt`, `image_size`, `colors` (list of {r,g,b}), `background_color`, `enable_safety_checker`, returns `images[]` (image/svg+xml) [E2·V3·2026-12]; `fal-ai/recraft/vectorize` takes `image_url` (PNG/JPG/WEBP, <5MB, <16MP, max side <4096, min side >256) and returns `image` (SVG) [E2·V3·2026-12].
7. **Ideogram API** [E2·V3·2026-12]: `POST https://api.ideogram.ai/v1/ideogram-v3/generate` (multipart, `Api-Key` header; page marks it legacy and recommends `POST /v2/image/generate/ideogram-3`). Params: `prompt`, `rendering_speed` (example TURBO), `style_type` AUTO|GENERAL|REALISTIC|DESIGN|FICTION (default GENERAL), `style_reference_images` (<=25MB each, 50MB total), `style_codes` (8-char hex), `style_preset`, `character_reference_images` (**only 1 image**; extra "character reference" pricing) + optional `character_reference_images_mask`, `magic_prompt`, `aspect_ratio` (e.g. 1x1, 3x1), `resolution`, `negative_prompt`, `num_images`, `color_palette`, `custom_model_uri`, `seed`. No transparent-background endpoint on this page (earlier "[K·V3] transparent endpoint" claim unverified). No prices on the page.
8. **Midjourney** (secondary only; docs 403): official Omni Reference article says `--oref` is **V7-only**; V8.x users are pointed to the **Edit Model, which takes up to 4 reference images**; `--cref` works only on V6/Niji 6; `--sref` carries across versions (V6+) [E5·V3]. So my earlier "oref maybe on V8" caveat resolves to: **pin `--v 7` for `--oref`, or use the V8.x Edit Model**. Third-party "Midjourney API" providers remain unofficial/ToS-risky.
9. **fal.ai endpoint ids and schemas** are in 0.2 and Section 7.3. fal pages do NOT list prices in the schema view; use fal /pricing or the `x-fal-billing` info in the model page at runtime.
10. **Seedream on fal**: v4 edit endpoint `fal-ai/bytedance/seedream/v4/edit` accepts `image_urls` up to **10** (extra ones: only last 10 used), `image_size` incl. `auto_2K`/`auto_4K`, `num_images`, `max_images` (>1 enables multi-image/sequential generation; **inputs + outputs must total <= 15**), `enhance_prompt_mode` standard|fast, min area 921,600 px [E2·V3·2026-12]. Seedream 5.0 Pro endpoint ids on fal: `bytedance/seedream/v5/pro/text-to-image`, `bytedance/seedream/v5/pro/edit` (and `/us/` variants; also `v5/lite`, `v5/flash`, and a `v5.5` edit page exists) [E5·V3]. Magnific's wrapper uses a `reference_images` array (not fal's schema).

### 0.2 Exact fal.ai endpoint ids and schemas read on primary pages [E2·V3·2026-12]

| Task | Endpoint id | Key inputs | Output |
|---|---|---|---|
| FLUX.2 pro t2i | `fal-ai/flux-2-pro` | `prompt`, `image_size` (default landscape_4_3; enum square_hd, square, portrait_4_3, portrait_16_9, landscape_4_3, landscape_16_9 or {width,height}), `seed`, `safety_tolerance` "1"-"5" (default "2"), `enable_safety_checker`, `output_format` jpeg\|png (default jpeg), `sync_mode` | `images[{url,...}]`, `seed` |
| FLUX.2 pro edit (multi-ref) | `fal-ai/flux-2-pro/edit` | `prompt`, `image_urls` (list), `image_size` (default `auto`), same safety/seed/format params | `images`, `seed` |
| FLUX.1 Kontext multi | `fal-ai/flux-pro/kontext/multi` | `prompt`, `image_urls`, `guidance_scale` (3.5), `num_images`, `output_format`, `safety_tolerance` (default "2"), `enhance_prompt`, `aspect_ratio` (21:9,16:9,4:3,3:2,1:1,2:3,3:4,9:16,9:21), `seed` | `images`, `seed`, `prompt`, `timings`, `has_nsfw_concepts` |
| Nano Banana Pro edit | `fal-ai/nano-banana-pro/edit` | `prompt`, `image_urls`, `aspect_ratio` (auto + list above), `resolution` 1K\|2K\|4K (default 1K), `num_images` (1), `output_format` png\|jpeg\|webp, `seed`, `thinking_level` (Pro supports only `high`), `enable_web_search`, `safety_tolerance` "1"-"6" (default "4"), `system_prompt`, `limit_generations` (true), `return_history`, `history`, `temperature` | `images`, `description`, `conversations`, `grounding_metadata` |
| Seedream 4 edit | `fal-ai/bytedance/seedream/v4/edit` | see 0.1 #10 | `images`, `seed` |
| Qwen-Image-Edit-Plus | `fal-ai/qwen-image-edit-plus` | `prompt`, `image_urls` (no stated max), `image_size` (default square_hd), `num_inference_steps` (50), `guidance_scale` (4), `negative_prompt`, `acceleration` none\|regular, `num_images`, `output_format` jpeg\|png, `seed` | `images`, `seed`, `timings`, `has_nsfw_concepts`, `prompt` |
| Recraft V4 Pro vector | `fal-ai/recraft/v4/pro/text-to-vector` | see 0.1 #6 | `images[]` SVG |
| Recraft vectorize | `fal-ai/recraft/vectorize` | `image_url` | `image` SVG |
| BiRefNet v2 matting | `fal-ai/birefnet/v2` | `image_url`, `model` ("General Use (Light)" default; "General Use (Light 2K)", "General Use (Heavy)", "Matting", "Portrait", "General Use (Dynamic)"), `operating_resolution` 1024x1024 (default)\|2048x2048\|2304x2304 (Dynamic only), `refine_foreground` (true), `output_format` webp\|png\|gif (png default), `output_mask`, `mask_only`, `sync_mode` | `image`, `mask_image` |
| SAM 3 (image) | `fal-ai/sam-3/image` | `image_url`, `prompt` (text concept, default "wheel"), `point_prompts` [{x,y,label 0/1,object_id}], `box_prompts` [{x_min,y_min,x_max,y_max}], `apply_mask`, `return_multiple_masks`, `max_masks` (3), `include_scores`, `include_boxes`, `output_format` | `masks[]`, `image`, `metadata`, `scores`, `boxes` (normalized cxcywh) |
| Depth (legacy/simple) | `fal-ai/imageutils/depth` | `image_url`, `a`, `bg_th`, `depth_and_normal` | `image` (depth map) |
| Depth Anything V2 | `fal-ai/image-preprocessors/depth-anything/v2` [E5·V3] | `image_url` | `image` |
| Marigold depth | `fal-ai/marigold-v2` [E5·V3] | image | depth |
| Video depth | `fal-ai/depth-anything-video` [E5·V3] ($0.04/s of video) | video | video |
| Upscale (SD-based) | `fal-ai/clarity-upscaler` | `image_url`, `upscale_factor` (2), `prompt` ("masterpiece, best quality, highres"), `creativity` (0.35 = denoise), `resemblance` (0.6 = ControlNet strength) | `image` |
| FLUX LoRA fast trainer | `fal-ai/flux-lora-fast-training` | `images_data_url` (zip; >= 4 images), `steps` (example 1000), `trigger_word`, `is_style` (disables segmentation + captioning), `create_masks` (true), `is_input_format_already_preprocessed`, `data_archive_format` | `diffusers_lora_file`, `config_file`, `debug_preprocessed_output` |
| FLUX.2 trainer | `fal-ai/flux-2-trainer` | `image_data_url` (zip; >= 10 images suggested), `steps` (default 1000), `learning_rate` (default 0.00005), `default_caption` (needed if no caption files), `output_lora_format` fal\|comfy | `diffusers_lora_file`, `config_file` |

Note the parameter-name differences: `images_data_url` (flux-lora-fast-training) vs `image_data_url` (flux-2-trainer); `image_url` (single) vs `image_urls` (list). Upload local files with `fal_client.upload_file(path)` to obtain URLs.

### 0.3 Open-source tool facts verified from READMEs [E2·V3·2026-12]

- **vtracer** (`pip install vtracer`; CLI `vtracer -i in.png -o out.svg`): CLI/Python knobs: `--clustering color-cluster|bw|watershed` (default color-cluster), `--hierarchical stacked|cutout` (**cutout = gapless/seam-free shapes, best for animation layers**; stacked default), `--mode pixel|polygon|spline`, `--filter-speckle 0-128`, `--color-precision 1-8`, `--gradient-step 0-255`, `--path-precision`, hidden `corner_threshold` 0-180 (default 60), `segment_length` 3.5-10 (default 4), `splice_threshold` 0-180 (default 45; leave defaults), `--simplify 1-2.5` (usually halves file size), `--preset bw` for line art. Python: `vtracer.convert_file("in.png","out.svg")`, `vtracer.Config(mode=..., hierarchical="cutout")`, `cfg.palette=[hex...]` (**palette-lock tracing to the style bible colours**), `vtracer.Config.poster()`, `Config(clustering="watershed", watershed_detail=192)`, `Config(clustering="bw", adaptive=True)`.
  Recipe for animatable SVG: quantise artwork first, trace with `hierarchical="cutout"`, `mode="spline"`, palette from the bible, `filter_speckle` 4-8, then simplify and run SVGO.
- **BiRefNet**: **MIT licence** [E2·V3·2026-12]. Variants: General (swin_v1_large; 2048x2048 variant; lite swin_v1_tiny), General matting, Portrait matting, HR, HR-matting, Dynamic (256-2304 px), lite-2K (up to 2560x1440); BiRefNet-V2 has its own repo. HF load: `AutoModelForImageSegmentation.from_pretrained('zhengpeng7/BiRefNet', trust_remote_code=True)`. VRAM at 1024x1024 ~3.5 GB (fp16) to ~4.8-5.5 GB (fp32); ~58-96 ms/img on RTX 4090.
- **Real-ESRGAN**: models `RealESRGAN_x4plus` (general; default), `RealESRGAN_x4plus_anime_6B` (anime/illustration, small), NCNN `realesrgan-x4plus-anime`, `realesr-animevideov3` (anime video), `realesr-general-x4v3` (small general; `-dn` denoise strength option). CLI: `python inference_realesrgan.py -n RealESRGAN_x4plus_anime_6B -i in -o out -s 4 -t 0 [--face_enhance] [--fp32] --ext png`. `--face_enhance` uses GFPGAN (can alter identity; leave off for character consistency). README does not state licence (repo LICENSE file; BSD-3 per prior knowledge [K·V3]).
- **IP-Adapter** (Tencent): variants base, plus, plus-face, Face, FaceID (+Plus, PlusV2, SDXL versions, Portrait; FaceID ones "experimental"); usage: image-prompt-only `scale=1.0`; image+text `scale≈0.5`; CLIP center-crops, so pre-resize non-square refs. Licence not stated on README (FaceID weights are non-commercial per InsightFace dependency [K·V3]). Strongest on SDXL/SD1.5; FLUX variants are weaker.
- **PuLID**: v1 / v1.1 (SDXL), **PuLID-FLUX v0.9.0 (better prompt-following, ID fidelity weak for some male inputs) and v0.9.1 (+~5 pt ID similarity)**; runs on 16 GB GPU (12 GB demo, fp8 with PyTorch >= 2.4.1); official ComfyUI support absent, community nodes: cubiq/PuLID_ComfyUI, ZHO's ComfyUI-PuLID-ZHO. Licence not stated on README.
- **InstantID**: SDXL-only (face embedding + keypoint ControlNet -> constrains head pose); no real FLUX port as of early 2026 (community guides conflict) [E5·V3]. **ACE++** (Alibaba): FLUX.1-Fill-dev-based in-context editing/subject-consistency LoRAs; its authors state further ACE development on FLUX is suspended [E5·V3]. Community guidance: InstantID for SDXL pipelines, PuLID-FLUX for FLUX pipelines; for 2026 production prefer reference-editing models (NB/GPT/FLUX.2/Seedream) over face-adapters.
- **Upscalers** (secondary): Topaz Gigapixel = faithful, local, redraw modes (Redefine/Wonder) hallucinate; Magnific = generative, cloud, credits, avoid on product shots; SUPIR = free, needs ~16 GB+ VRAM; Clarity (fal `fal-ai/clarity-upscaler`) = SD tile-ControlNet upscaler, keep `creativity` 0.2-0.35 and `resemblance` >= 0.6 to preserve style. Real new option: **Gemini `image_config.task="upscale"`** (faithful, text-free upsampling to 4K/8K).

### 0.4 Arabic text: real reports (no real test possible)

No provider was reachable without an API key in this environment, so **no first-hand Arabic render test was run**. Documented community reports (Arabic-language blogs, 2025-2026; mostly hobbyist, not controlled tests) [E5·V3]:
- ChatGPT Images 2.0 / GPT Image 2 was judged the best at Arabic lettering in one multi-model test; **long Arabic text inside images still needs review and may need several attempts**; advice: put the exact text in quotation marks, keep phrases short, proof-read every word (the-aicity.com Apr/Jun 2026; elamiriai.com).
- Nano Banana (original/2) left a word incomplete across attempts; **Pro improved clearly**; a Ramadan-image guide reports Pro can still output distorted Arabic, blamed on prompt phrasing and Arabic text settings (ramos-almasry.com Feb 2026). One tester called base Nano Banana Arabic "not publishable".
- Kolbo.ai (a vendor) says NB2, NB Pro and GPT Image 2 are the most reliable and GPT Image 2 strongest on letterforms [K·V3].
- Common failure classes: broken letter joining (connected forms), missing/misplaced diacritics, long words, mirrored order in mixed Arabic+Latin lines, Western vs Eastern-Arabic numerals.
- Google's docs list Arabic (ar-EG) among best-supported languages for NB3-line models [E2·V3·2026-12].
**Conclusion/rule unchanged and reinforced:** generate short display Arabic only; OCR-verify with a vision model (exact string match after normalisation); for anything brand-critical or longer than ~4-5 words, leave negative space and set the text in Remotion/HTML with a real Arabic font (e.g. Noto Naskh/Kufi, IBM Plex Sans Arabic, Cairo, Tajawal). The sources' own best practice: generate the background first, add Arabic with a professional font.

### 0.5 What changes in the routing table

- Native-alpha PNG/WebP: **try `gpt-image-2.5/2.6` with `background="transparent"` and Gemini `gemini-nano-banana-3` with `response_format.background="transparent"` first** (verify edges on dark+light backgrounds); fall back to chroma-key + BiRefNet (`fal-ai/birefnet/v2`, `model="Matting"` or `"Portrait"`, `refine_foreground=true`).
- SVG/vector: Recraft V4 (`recraftv4_vector`) remains the specialist; also test OpenAI `output_format="svg"` and Gemini `svg_layering` (layered SVG for multi-layer animation!) before vtracer on raster.
- Layered assets for parallax: **Gemini `svg_layering` (3-6 layers) is the first thing to try**; alternative remains depth + SAM 3 + inpaint.
- Cheap volume storyboards: `gemini-nano-banana-3` at 1K ($0.0336, batch $0.0168) or 2.1; finals: `gemini-3-pro-image` 2K ($0.134) or `gpt-image-2.5-sunburst` at quality high/xhigh; 4K via NB3 $0.113 is cheaper than Pro $0.24.
- Character consistency inputs: Gemini 3 Pro Image supports 5 character + 6 object + 3 style refs; NB3-line 4 characters + 10 objects; GPT `images.edit` multi-image; FLUX.2 edit; Seedream up to 10.

---

## 1. TL;DR operating rules

1. **Use reference-image editing models as the consistency engine, not seeds.** In late 2026 the practical way to hold a character across dozens of frames is: one canonical "hero sheet" image (or 3-6 reference images) fed back in on every call to a multi-reference editing model (Nano Banana Pro / Nano Banana 2, GPT Image 2, FLUX.2 [pro/flex], Seedream 5 Pro). Seeds only help within one model+prompt+size.
2. **Train a LoRA only when** (a) you need >100 images of one identity/style, (b) the style is non-photoreal and idiosyncratic, or (c) you need cheap per-image cost at volume or an open-weights/commercially-clean pipeline. Otherwise reference-editing wins on time-to-first-result (minutes vs. hours).
3. **Route by task, not by loyalty** (table in 2.3). Typical split: GPT Image 2 or Nano Banana Pro for text/typography/layout and complex instructions; FLUX.2 or Seedream 5 Pro for multi-reference consistency at volume; Midjourney for aesthetic/mood style frames; Recraft for SVG; Ideogram/Qwen-Image for typographic posters; open-weights (Qwen-Image, FLUX.2 dev/klein, Z-Image) + LoRA for locked styles.
4. **Always write a Style Bible + Character Bible (JSON/Markdown) once** and inject its text block into every prompt, plus attach the same reference images. Scaffold prompt = [shot] + [subject block, verbatim] + [style block, verbatim] + [lighting/lens] + [constraints]. Change only the shot line between frames.
5. **Never trust a single generation.** Generate N=3-4 candidates, auto-score with a vision LLM against a rubric (identity, style, composition, artifacts, text accuracy), keep the best, store prompt + params + refs as sidecar JSON.
6. **Text in images:** for English/Latin, current models are good. For **Arabic**, GPT Image 2 and Nano Banana Pro/2 are reported strong but still make occasional single-glyph/diacritic errors [E5·V3]. Rule: generate Arabic text in-image only for large display text, verify by OCR (Gemini/Claude vision) and, for anything legally/brand critical, **composite the Arabic text in Remotion/HTML/Blender with a real font** and generate the image with empty negative space. Shaping/RTL joining is solved by the renderer, not the diffusion model.
7. **Transparent PNG:** do not rely on native alpha. Status is contested (see 2.2 GPT Image). Default pipeline: generate on a flat chroma-contrasting background (neutral grey or green, with "no shadows, no reflections, hard edges") then matte with BiRefNet / SAM 3 + alpha refinement. Native alpha only when verified on that specific model/endpoint in a smoke test.
8. **Avoid the AI look in prompt + post:** specify real camera/lens/film stock, motivated single-source lighting, imperfection (asymmetry, skin texture, flyaways), restrained palette; then apply grain, halation, slight desaturation, vignette and a unified grade across the whole sequence in post (Section 6).
9. **Resolution plan:** generate at 1-2K native, upscale only the keepers (4x for video plates not needed: 1080p/4K video frames need 1920x1080 or 3840x2160 at most). Use a conservative upscaler (see 5.4) to keep style.
10. **Legal default:** commercial use is generally permitted on paid API tiers of OpenAI, Google, BFL (non-dev licences), ByteDance, Recraft (paid), Ideogram (paid), Midjourney (paid plans; companies >$1M revenue need Pro/Mega) [E5·V3]. Do not prompt "in the style of [living artist]", do not prompt trademarked characters/logos or real people's likeness. See Section 2.6/ Legal.

---

## 2. Model cards and routing (December 2026)

### 2.1 Leaderboard snapshot (context only)

- Arena (formerly LMArena) text-to-image: snapshot Nov 12, 2026 had **GPT-Image-2.5 "Sunburst"** first (~1411 Elo), followed by GPT-Image-2.6 variants; Microsoft MAI-Image-2.6, Grok Imagine Image 2.0, Google Nano Banana line and Reve 2.1 in the next tier [E5·V3].
- Artificial Analysis AA-Image-T2I v2.1: GPT Image 2.x variants top; Reve 2.1 and Nano Banana 2 close behind in an earlier snapshot [E5·V3]. The two snapshots could not be reconciled (different versions); **always read the live leaderboard** at artificialanalysis.ai/image/leaderboard/text-to-image and arena.ai/leaderboard/image/text-to-image.
- Takeaway: OpenAI's GPT Image line leads preference leaderboards; arena rank != best for consistency/control. Naming churn (2 / 2.5 / 2.6 "Sunburst/Flare" code names) means the agent should query the API's model list rather than hard-code names.

### 2.2 Model cards

**OpenAI GPT Image 2 (gpt-image-2; 2.5/2.6 appear on arenas) [E5·V3]**
- Strengths: instruction following, dense text/layout, multilingual text incl. Arabic (good, not perfect; occasional glyph errors in small diacritized text) [E5·V3], conversational editing, multi-image compositing, optional "thinking" mode (slower, 30-60 s; reviewers claim multiple consistent images per prompt, up to 8) [K·V3]. Native up to ~4K reported [E5·V3].
- Weaknesses: slower than Flash-class models; style "polish" tends toward clean/commercial/stock look; identity lock across many frames is good but drifts without the same refs; aspect ratios limited to presets (1024x1024, 1536x1024, 1024x1536 plus larger/custom sizes on 2).
- Transparent background: **conflicting**. Most sources say `background:"transparent"` is unsupported/400s on gpt-image-2 and works on gpt-image-1.5/1; one source claims support since Aug 2026 [K·V3]. Smoke-test it.
- Price: token-billed. Output estimates 1024x1024: ~$0.006 low / ~$0.053 medium / ~$0.211 high; 1024x1536/1536x1024: ~$0.005 / $0.041 / $0.165; image input $8/M tokens, output $30/M, Batch 50% off [E5·V3]. Reseller flat rates $0.03-$0.22 [K·V3].
- Refs: up to ~4 input images commonly cited [K·V3]; Images edit endpoint accepts multiple.
- API: `client.images.generate` / `client.images.edit` (Images API) or Responses API with image_generation tool.

**Google Nano Banana Pro (Gemini 3 Pro Image, gemini-3-pro-image-preview; announced Nov 20, 2025) [E4·V3]**
- Strengths: best-in-class multilingual text rendering and infographic/diagram fidelity (generally credited) [E5·V3], up to 14 reference images blended (up to ~5 characters of consistency) per Google positioning [E5·V3], 1K/2K/4K, many aspect ratios (1:1, 2:3, 3:2, 3:4, 4:3, 4:5, 5:4, 9:16, 16:9, 21:9), search grounding, conversational multi-turn editing, SynthID watermark (invisible).
- Weaknesses: can look slightly "clean/CG"; safety filter blocks on real people; sometimes ignores precise spatial instructions; no native alpha.
- Price: **$0.134 per 1K/2K image, $0.24 per 4K**; Batch ~50% off; each input image ~560 tokens (~$0.0011) [E4·V3].

**Google Nano Banana 2 (Gemini 3.1 Flash Image; announced Feb 26, 2026) [E4·V3]**
- Flash speed, roughly half the price (~$0.067 per 1K image) [E5·V3], supports 512px-4K [E5·V3], image-search grounding [K·V3], most of Pro's text quality. Best default workhorse for storyboard/iteration volume; use Pro for final hero frames/dense text.
- Reference limits: reports vary (up to 14 objects, 4-5 characters) [K·V3]; test.

**Black Forest Labs FLUX.2 family [E5·V3]**
- FLUX.2 [pro] (managed, zero-config), [flex] (controllable steps/guidance, strong typography), [dev] (open weights, non-commercial licence unless licensed), [klein] 4B/9B (fast/cheap; 4B is Apache-2.0 reportedly [K·V3]).
- Multi-reference: fal's pro edit endpoint accepts up to **9** reference images; BFL claims up to 8 via API / 10 in playground [E5·V3]. Strong for identity+product consistency, hex-colour prompts, JSON-structured prompts, up to ~4MP.
- Price: pro ~$0.03 for first MP + $0.015 per extra input/output MP on fal; flex ~$0.05/MP; klein ~$0.005-0.015/MP (sources conflict) [E5·V3]. FLUX.1 Kontext (dev/pro/max) is the previous-gen in-context editing line; still available but superseded by FLUX.2 for multi-ref.
- Weakness: Arabic text weaker than GPT/Nano Banana [K·V3]; less "aesthetic" than MJ by default. Best open path: LoRA on FLUX.2 dev via ai-toolkit/fal.

**ByteDance Seedream 5.0 Pro (also 4.5/4.0) [E5·V3]**
- Strengths: multi-reference (up to ~10 refs), strong character/era consistency (Seedream 4.5 blog score 9.6/10 - single unverified source [K·V3]), 2K (some listings say 4K for 4.x/5 lite; Pro commonly listed 2K) [K·V3], good photoreal Asian-market aesthetics, bilingual EN/ZH text.
- Price: ~$0.045/image up to ~1.5-2.4MP, $0.09 above that; extra reference images ~$0.003-0.005 each (first sometimes free) [E5·V3]. Older Seedream 4.x: ~$0.03/image [E5·V3].
- API: BytePlus ModelArk; also fal, Replicate, kie.ai, etc. Latency up to ~2 min per image reported for Pro [K·V3].

**Midjourney V8 / V8.1 / V8.2 [E5·V3]**
- Aesthetic leader for mood, painterly, cinematic style frames. V8.1 reportedly "brought back the Midjourney aesthetic"; V8.2 adds an **Edit model** that reportedly replaces Omni Reference, Character Reference and Retexture [K·V3]. `--sref` (style reference and sref codes), image prompts and `--iw` work in V8.x; `--oref` (omni reference) works in **V7** (`--v 7`) and is claimed by third-party APIs for V8.1 [K·V3]. Omni Reference takes ONE reference with a weight control (`--ow`).
- No official public API (as of searches); third-party wrappers exist (ToS risk). Treat MJ as a human-in-the-loop/Discord/web tool or via compliant wrappers only.
- Weakness: weakest character consistency of the group in most comparisons; limited text; no batch automation officially.
- Pricing: subscription (Basic ~$10, Standard $30, Pro $60, Mega $120/month) [E5·V3].

**Recraft V4 / V4.1 (Vector, Pro Vector, Styles) [E4·V3]**
- The only mainstream model generating **native SVG** (editable paths). V4 Vector $0.08/image, V4 Pro Vector $0.30/image; V4.1 Vector $0.088, Pro $0.33; Styles Vector ~$0.055 (API units) [E4·V3]. Raster versions also exist (cheaper). Custom style creation (upload reference images, ~$0.005/request on OpenRouter) gives style consistency [E5·V3].
- Strengths: logos, icons, flat illustration, brand colour control (pass RGB palette), clean text in design contexts.
- Weakness: complex photoreal scenes are not its game; SVG often has many paths - clean up before animation.

**Ideogram 3.x [K·V3]** Strong typography and poster/graphic design, style reference (upload up to 3 refs), character reference, magic prompt; API ~ $0.03-0.09/image depending on speed tier [K·V3]. Use for typographic title cards in Latin text.

**Qwen-Image (2 / 2.1 / Edit 2511-class) [E5·V3]**: open weights (Apache-2.0 for the 20B Qwen-Image), the strongest open model for multilingual text incl. Arabic (vendor-blog claim, no independent benchmark) [K·V3]; Qwen-Image-Edit supports multi-image editing; LoRA trainers exist on fal ($0.0015/step, 500-step min reported [K·V3]). Best self-hostable text-in-image option; run on fal/Replicate or local 24-32GB GPU.

**Others:** Reve 2.1 (high arena rank, good editing) [E5·V3]; Microsoft MAI-Image-2.6 [E5·V3]; Grok Imagine Image 2.0 [E5·V3]; HiDream-I1 (open, good prompt following) [K·V3]; Z-Image Turbo (fast open model with LoRA trainer on fal, $2.26/1000 steps [K·V3]); SDXL/SD3.x (legacy ecosystem, huge LoRA/ControlNet/IP-Adapter library, best for ComfyUI control stacks and cheap local batch); Adobe Firefly Image 4/5 (commercially-indemnified, trained on licensed data; best choice for IP-risk-averse clients) [E5·V3].

### 2.3 Comparison table (condensed)

| Model | Photoreal | Stylized/illustration | Text (Latin) | Arabic text | Multi-ref | Editing | Max res | Native alpha | Approx $/img | API |
|---|---|---|---|---|---|---|---|---|---|---|
| GPT Image 2.x | A | B+ | A | B+/A- | ~4 | A (chat edit, mask) | ~4K | contested | 0.04-0.21 | OpenAI |
| Nano Banana Pro | A | B+ | A | B+/A- | up to 14 | A | 4K | no | 0.134 / 0.24 (4K) | Gemini, Vertex, fal |
| Nano Banana 2 | A- | B+ | A- | B+ | up to 14 | A- | 4K | no | ~0.067 | Gemini, fal |
| FLUX.2 pro/flex | A | B+ | B+/A- | C+/B | 8-9 | A- | ~4MP | no | 0.03-0.1 | BFL, fal, Replicate |
| FLUX.2 klein | B+ | B | B | C | few | B+ | ~2MP | no | 0.005-0.015/MP | fal, local |
| Seedream 5 Pro | A | A- | B+ | C+/B | ~10 | A- | 2K-4K | no | 0.045-0.09 | BytePlus, fal |
| Midjourney V8.x | A | A+ | C+/B | C | 1 (oref v7) / sref | Edit model | ~2K+ | no | sub | Web/Discord only |
| Recraft V4 | B+ | A (vector/flat) | A- | ? | style refs | limited | vector | SVG (transparent) | 0.08-0.33 | Recraft, fal, OpenRouter |
| Ideogram 3 | B+ | A- | A | ? | 3 sref | B | ~2K | transparent endpoint [K·V3] | 0.03-0.09 | Ideogram, fal |
| Qwen-Image / Edit | B+ | B+ | A | B+ (claimed) | multi | B+ | ~2MP | no | ~0.02-0.05 hosted/free local | fal, Replicate, local |

Letter grades are my synthesis of aggregator reviews, **[K·V3]**; use as priors, then verify with the agent's own A/B (Section 7 harness).

### 2.4 Routing table

| Task | Primary | Fallback | Notes |
|---|---|---|---|
| Style frames / mood boards (look-dev) | Midjourney V8.x (human) or GPT Image 2 / Seedream 5 Pro via API | Nano Banana Pro | Generate 4x4 grid of options, pick, then lock style bible |
| Storyboard frames (sketch/animatic look) | Nano Banana 2 (fast, cheap, multi-ref) | GPT Image 2 medium | Use consistent char refs; low quality OK |
| Consistent character keyframes for I2V | Nano Banana Pro with hero sheet (3-6 refs) | FLUX.2 pro multi-ref; Seedream 5 Pro; LoRA on FLUX.2/Qwen | Final identity check via vision scoring |
| Photoreal people/products, hero shots | GPT Image 2 (high) / Nano Banana Pro | FLUX.2 pro | Add grain in post |
| Typographic title cards (Latin) | GPT Image 2 / Ideogram 3 / Nano Banana Pro | FLUX.2 flex | Or render text in code |
| Arabic text in image | Nano Banana Pro or GPT Image 2 for display text, then OCR-verify | Qwen-Image; or composite in Remotion | Brand-critical = composite via real font |
| Transparent PNG assets | Generate on flat bg + BiRefNet matting; Ideogram transparent endpoint or gpt-image-1.5 `background:transparent` if verified | SAM 3 + matting | Check edges on dark & light bg |
| SVG / vector, icons, logos | Recraft V4 Vector | Raster -> vtracer/potrace | Clean paths, limit palette |
| Backgrounds/plates with negative space | Nano Banana Pro / GPT Image 2 / FLUX.2 | MJ for mood | Specify "empty lower-third" |
| Seamless textures | FLUX.2/SDXL with tiling (ComfyUI circular padding) or GPT Image 2 prompt; verify tile in code | Substance-like procedural | Offset-test seam |
| Character turnaround/expression sheets | Nano Banana Pro / GPT Image 2 | Seedream 5 Pro | Single-image sheet then crop |
| Edits (relight, outfit, bg swap) | Nano Banana Pro / GPT Image 2 / FLUX.2 edit / Qwen-Image-Edit | MJ edit model | Mask for local edits |
| Aspect-ratio outpaint 16:9<->9:16 | Nano Banana (ref as input + target aspect) / FLUX Fill / SDXL outpaint | GPT Image edit with mask | Prefer regenerate-with-ref over pure outpaint for big expansions |
| Volume cheap batch + locked style | LoRA (FLUX.2 dev, Qwen-Image, Z-Image) | Klein | Self-host or fal |

### 2.5 Prices and access cheat-sheet

fal.ai pricing is per model page and changes; fal Nano Banana Pro lists ~$0.15/image with 4K at 2x [E5·V3]; fal LoRA trainers: FLUX.1 fast ~$2 per 1000 steps, FLUX.2 dev ~$0.008/step ($8/1000) [K·V3], Qwen-Image ~$0.0015/step [K·V3], Z-Image $2.26/1000 steps [K·V3]. Typical character LoRA = 1000-2500 steps = $2-$20. Replicate: pay-per-second GPU; ostris/flux-dev-lora-trainer ~ $2-5 per run [K·V3].

### 2.6 Legal / commercial rights (not legal advice; verify current ToS) [E5·V3]

- **OpenAI:** you own outputs, commercial use allowed, subject to content policy; no indemnity by default on API (enterprise terms vary).
- **Google:** Gemini API/Vertex outputs allowed commercially; Vertex has generative-AI indemnification for covered services; images carry SynthID; don't remove for disclosure-obligated uses.
- **BFL:** pro/flex API outputs commercial; **FLUX.2 [dev]/Kontext [dev] weights are non-commercial** unless a commercial licence is bought; klein 4B reportedly Apache-2.0 [K·V3].
- **ByteDance Seedream:** commercial via BytePlus terms; check regional terms.
- **Midjourney:** paid plans own assets; companies with >$1M annual revenue must be on Pro/Mega; Stealth mode for privacy.
- **Recraft:** paid plans commercial; free plans public/non-exclusive.
- **Ideogram:** paid plans commercial; free public.
- **Adobe Firefly:** designed for commercial safety, IP indemnity for enterprise.
- **Copyright:** purely AI-generated imagery has weak/no copyright protection in the US (Copyright Office position: human authorship required; selection/arrangement/modification of AI outputs can be protectable). Keep human-authored layers (compositing, text, design) to strengthen claims.
- **Style of living artists:** avoid naming living artists; use movements, media, and techniques instead. Ongoing litigation (Getty v. Stability, artists v. Midjourney/Stability) is unresolved for training; output-level risk is highest when prompting a named artist or a protected character.
- **Trademark/likeness:** no brand logos, no celebrities/real people (also blocked by safety filters), no minors in sensitive contexts; keep model releases for any real-photo references; EU AI Act transparency labelling for synthetic media applies from Aug 2026 [E5·V3]; add disclosure/C2PA where required.

---

## 3. Prompt templates

### 3.1 General prompt grammar (works across GPT Image / Nano Banana / Seedream / FLUX.2)

Natural-language, descriptive paragraphs beat keyword soup on all current models (FLUX.2 and Nano Banana explicitly favour full sentences; MJ still likes concise phrase lists). Order: **subject -> action/pose -> setting -> composition/camera -> lighting -> style/medium -> palette -> constraints**. Put the most important item first (FLUX.2 weights early tokens) and state constraints positively ("empty sky in the upper third") since negative prompts are unsupported on most API models (only SD/FLUX-dev style stacks and MJ `--no`).

Vocabulary bank:
- **Lenses/camera:** 24mm wide environmental; 35mm documentary; 50mm natural; 85mm portrait shallow DoF f/1.8; 135mm compressed telephoto; anamorphic 2x with oval bokeh and horizontal flares; tilt-shift; macro; low-angle hero; Dutch angle; overhead top-down; over-the-shoulder; ARRI Alexa 35 look; 16mm Kodak Vision3 500T grain; Cinestill 800T halation; Fuji Pro 400H pastels; Polaroid.
- **Lighting:** golden hour backlight with rim light; overcast softbox diffusion; Rembrandt triangle; chiaroscuro; practical lamps motivated; neon sodium vapor mix; volumetric god rays in haze; blue-hour ambient with warm window light; hard noon sun with short shadows; bounce fill; split lighting; silhouettes.
- **Medium:** gouache; oil impasto; watercolor wash with paper grain; risograph two-colour; linocut; screen-print halftone; ink and wash (sumi-e); pencil sketch; charcoal; cel-shaded 2D; Studio-Ghibli-like is a living-studio style, prefer "hand-painted pastoral backgrounds, soft cel animation"; claymation/stop-motion with fingerprints; paper-cut diorama; low-poly 3D; isometric; voxel; matte painting; vector flat.
- **Movements:** Art Deco, Bauhaus, Ukiyo-e, Impressionism, Expressionism, Constructivism, Mid-century modern poster, Swiss/International style, Memphis, Brutalism, Art Nouveau, Afrofuturism, Islamic geometric ornament (zellige, muqarnas) for MENA projects, Arabic calligraphy styles (Thuluth, Naskh, Diwani, Kufic), Ottoman miniature.
- **Quality anchors that actually help:** "shot on [camera]", "photographed for [editorial genre]", "film still from a 1990s drama", "unretouched", "candid". Avoid "8k, ultra detailed, masterpiece, trending on artstation" (induces over-detailed AI look).

### 3.2 Style frame template

```
{SHOT_TYPE} of {SUBJECT_BLOCK} {ACTION} in {SETTING}. 
Composition: {RULE: e.g., subject on left third, 16:9, wide margin right for text}. 
Camera: {LENS}, {HEIGHT/ANGLE}, {DEPTH_OF_FIELD}. 
Lighting: {KEY} from {DIRECTION}, {FILL/RIM}, {TIME_OF_DAY}, {ATMOSPHERE}. 
Style: {MEDIUM/FILM_STOCK}, {MOVEMENT}. 
Palette: {3-5 named colors or hex}, {contrast level}. 
Texture/imperfection: {grain, dust, lens flare restraint, skin pores}. 
Avoid: no text, no watermark, no extra fingers (state as: "hands rest naturally in pockets").
```
Midjourney variant: `{subject}, {setting}, {lighting}, {medium} --ar 16:9 --s 250 --sref {code or url} --v 8` (check which version your sref codes were created in; sref codes are version-specific).

### 3.3 Storyboard / animatic look

```
Rough storyboard panel, black marker and grey wash on white paper, loose confident linework, 
2-3 grey tones plus one accent color ({HEX}) only for {key prop}. 
Panel {N}: {SHOT_TYPE}, {ACTION}. Include simple perspective guides, 
no shading detail, no text. 16:9 frame with thin black border. 
Characters are simplified silhouettes consistent with reference sheet [attach ref].
```
Tip: generate storyboard on Nano Banana 2 (cheap) at 1K. Add arrows via post (Pillow) rather than prompting. For animatic, feed panels in order to Remotion with ken-burns and temp audio.

### 3.4 Character turnaround sheet

```
Character design model sheet on a plain light-grey background, orthographic, 
same character shown in 5 views left to right: front, three-quarter front, side profile, three-quarter back, back. 
Full body, identical proportions, height line markers, neutral A-pose, feet visible, 
even flat lighting, no shadows, consistent outfit: {OUTFIT_BLOCK}. 
Character: {IDENTITY_BLOCK}. Style: {STYLE_BLOCK}. Include a row of color swatches at the bottom 
(skin, hair, primary clothing, secondary clothing, accent). 16:9.
```
Then crop each view programmatically and use individual crops as references. Photoreal: ask for "casting-style reference photos: front, profile, three-quarter, full body, on seamless grey backdrop, soft studio light".

### 3.5 Expression sheet

```
Expression sheet of the same character as reference image 1, 3x3 grid, head and shoulders, identical framing, 
lighting and style: neutral, happy, laughing, sad, angry, surprised, worried, smug, sleepy. 
Keep hairstyle, face structure, colors identical. Plain background. No text labels.
```
Also produce mouth shapes (visemes A-I, M/B/P, O, U, F/V, L, rest) for lip-sync puppets: "9 mouth shapes close-up for 2D lip-sync, same character".

### 3.6 Props / assets

```
Single {PROP} isolated, centered, three-quarter top view, flat neutral grey (#808080) background, 
soft even lighting, no cast shadow, no reflections on floor, crisp edges, generous margin on all sides, 
{STYLE_BLOCK}. 
```
For game/sprite-like: "isometric", "front orthographic". Ask for **multiple variations in a grid** (2x3) then crop; consistent style by attaching a style reference.

### 3.7 Backgrounds/plates with negative space

```
Wide establishing plate of {LOCATION}, {TIME}, {WEATHER}, {STYLE_BLOCK}. 
No characters. Composition leaves the {left 40% / lower third / upper-right quadrant} intentionally empty and low-contrast 
(smooth gradient, minimal detail) to host title text. Horizon on the lower third line. 
Camera locked-off, {LENS}. 16:9.
```
Parallax layers: generate **separate** plates per layer when possible:
- BG: "far distance: sky, mountains, atmospheric haze, no foreground objects."
- MG: "midground buildings/trees only, on flat #00FF00 chroma green background" (for matting) or request layout "with sky left empty".
- FG: "foreground framing elements (leaves, railings) at bottom edge only, on flat chroma green".
Keep the same style block + same lighting direction text. Alternatively generate one full scene and split by depth+SAM (Section 5.5), then inpaint occluded areas behind layers using the editing model ("remove the character and fill the background naturally").

### 3.8 Seamless textures

```
Seamless tileable texture of {MATERIAL}, top-down, flat even lighting, no vignette, no perspective, 
no focal point, uniform detail across the whole image, {SCALE}. 1:1.
```
Always verify tile: use numpy roll by half in x and y and inspect seam; fix with inpainting on the seam cross (mask a 10% band) or use ComfyUI circular padding with SDXL/FLUX tiling nodes. For PBR: derive normal/roughness from albedo via depth/normal models (Marigold normals, DSINE, StableNormal) [E5·V3].

### 3.9 Sprite sheets / cutout puppet parts

```
Character cutout puppet parts sheet on flat chroma green (#00FF00), same character as reference, 
separate pieces laid out with gaps: head (front), torso, upper arm L/R, forearm L/R, hand open/closed, 
thigh L/R, shin L/R, foot L/R, plus 6 interchangeable mouths and 3 pairs of eyes. 
Flat cel-shaded style, thick consistent outline, no overlapping pieces, no shadows. 
```
This works moderately; expect manual cleanup. Alternative: generate full-body character in neutral pose, matte, then ask the editing model "same character with arm raised, separate pieces..."; or segment with SAM 3 and inpaint hidden regions (arm behind torso).
Sprite animation sheets: "4x4 grid walk cycle, same character, side view, 16 equally spaced frames" — models are poor at exact frame uniformity; prefer image-to-video for motion and extract frames, or Blender/Spine rigs from separated parts.

### 3.10 Per-model prompt notes

- **GPT Image 2:** very literal; give exact text in quotes; specify "render exactly this text: ...". Use `quality` low for storyboards, medium for most, high for finals. Edits: "Change only X; keep everything else identical" works well. Transparent: say "transparent background" only if verified; else chroma.
- **Nano Banana (Pro/2):** conversational; refer to input images as "image 1/ image 2" or "the character in the first image". State aspect ratio via API `aspect_ratio` / `image_size` ("1K","2K","4K"). Strong at "restyle this to X while keeping the face". Use "Do not change the face, pose or clothing" style guardrails. Ask for images only (`response_modalities=["IMAGE"]`) to avoid text replies.
- **FLUX.2:** full-sentence prompts, can include hex colours ("#E4572E accent") and JSON-structured prompts; flex exposes `guidance` (3-5 typical) and `steps`; pro has prompt_upsampling. For multi-ref say "the woman from image 1 wearing the jacket from image 2".
- **Seedream:** accepts bilingual prompts; use "reference image 1 ... image 2" phrasing; set `size` and optional sequential generation (group images, up to ~15) for storyboards in one call [E5·V3] - good for batch consistency.
- **Midjourney:** short, comma-separated; `--ar`, `--s` (0-1000; 100-250 for controlled), `--c`/chaos for variation, `--no`, `--sw` style weight, `--oref URL --ow 100-400` (V7), `--sref code`, `--p` personalization; draft mode for cheap iteration. 
- **Recraft:** choose `style` (vector_illustration, icon, etc.) and pass `controls.colors` RGB list for palette lock; request "simple shapes, limited colors, no gradients" to reduce path count.
- **Ideogram:** quote text; choose "design" style; use typography-specific prompts ("bold sans serif title reading 'X' centered").
- **Qwen-Image:** excellent with long text strings, bilingual; describe text position and font style explicitly.

### 3.11 Arabic text prompt pattern

```
A cinematic poster ... with the Arabic title "{ARABIC STRING}" in large Thuluth-style calligraphy, 
centered in the upper third, gold on deep navy, correctly joined letters, right-to-left, 
fully vowelled only if specified: "{DIACRITIZED STRING}". Do not add any other text.
```
Rules: keep strings short (<= 4-5 words), supply the exact Unicode string, avoid tashkeel unless essential, request large size, run OCR check (Gemini/Claude vision: "Transcribe the Arabic text exactly; return JSON") and compare with Levenshtein; retry up to 3x; else composite. Also verify directionality (not mirrored) and no Latin-digit mixups (Eastern vs Western Arabic numerals).

---

## 4. Consistency playbook

### 4.1 Decision tree

1. Photoreal character, <= 30 images, need fast: **Nano Banana Pro/2 with 3-6 refs** (face close-up, 3/4, full-body, outfit). Then vision-score identity.
2. Photoreal character, 100+ images or need perfect identity incl. extreme angles/lighting: **LoRA** (FLUX.2 dev or Qwen-Image / Z-Image) trained on 20-40 images, optionally combined with refs; or PuLID/InstantID in ComfyUI for face-only lock on SDXL/FLUX.1.
3. Stylized/cartoon/illustration character: reference editing works well because styles are simpler; **hero sheet + style bible** with Nano Banana, Seedream 5 Pro or FLUX.2 multi-ref. For a distinctive hand-drawn style across hundreds of frames, **style LoRA** (20-50 images) beats everything.
4. Style only (not identity): Midjourney `--sref` (code or 1-5 images) or Recraft custom style or FLUX.2 style reference image, Ideogram style reference.
5. Product/prop identity: multi-ref editing (FLUX.2 / Nano Banana), include 3+ angles; logos/labels via compositing.

### 4.2 Reference-image workflow (the default)

1. **Create the canonical identity**: generate 8-16 candidates of the character in neutral light; pick best; generate a turnaround sheet + expression sheet from it; crop to 5-8 clean refs. Store as `assets/characters/{id}/refs/*.png` with `character.json` (name, text identity block, outfit variants, palette hex, negative traits).
2. **Identity block** (verbatim text, ~60-100 words): age range, face shape, eye/hair specifics, skin tone with descriptors (not Fitzpatrick only), distinguishing marks (scar left eyebrow, mole), build, default outfit with colors/materials. Using the same words every time reduces drift.
3. **Each shot call:** `refs = [face_ref, fullbody_ref, outfit_ref, style_ref]` (order consistent), prompt = scaffold with identity+style blocks + shot line. Tell the model what each ref is: "Image 1: character face reference. Image 2: outfit. Image 3: style/lighting reference. Keep the character identity from images 1-2."
4. **Chain, do not drift:** always reference the canonical sheet, not the previous output (error accumulation = "telephone game" drift). Exception: scene continuity within a sequence (use previous frame as an additional ref for background/lighting continuity).
5. **Limit crowding:** 2-4 characters per frame max for reliable identity; for ensemble scenes, composite separately generated characters or use Nano Banana Pro's multi-character support and verify.
6. **Verification loop:** vision model compares candidate vs canonical refs (rubric in Section 7); retry with stronger guardrails ("exact same face as image 1") up to 3 times; fall back to inpaint face with ref.
7. **Outfit/age/state variants:** treat each as its own reference set (`outfit_battle.png`); never describe outfits ad hoc.

Per-model notes: Nano Banana: strongest for "same person, new scene" with few failure modes but can slide toward glossy generic faces over many hops; FLUX.2: strong with 2-4 refs, best open-weights lineage; GPT Image 2: strong with conversational edit of the existing image ("edit this image: ..."), weaker when generating new scenes from refs only [K·V3]; Seedream: very good multi-image identity, check likeness for non-Asian faces [K·V3]; MJ: use `--oref` on V7 for one subject; `--cref` is legacy V6; V8.2 Edit model for modifications [K·V3].

### 4.3 Midjourney specifics

- **Style:** `--sref <code>` or `--sref url1 url2` (weights via `::`), `--sw 0-1000` (default 100). Random sref codes (`--sref random`) are a fast way to discover looks; save codes in the style bible with the model version.
- **Character:** V7 `--oref <url> --ow <1-1000>` (default 100; higher increases fidelity but fights style; 25-50 to restyle, 200-400 for strict). One reference only; cannot be combined with Draft/some modes; costs 2x GPU time [E5·V3]. V8.x status uncertain: pin `--v 7` for oref workflows until verified [K·V3].
- **Personalization:** `--p` profile codes for house aesthetics.
- **Automation:** no official API; do not scrape. Use as look-dev, then transfer style to API models via style description + reference image exports.

### 4.4 LoRA training playbook

**When:** unique style/character at scale, open-weights pipelines, cost-sensitive volume, privacy.

**Base model choice (Dec 2026):** FLUX.2 [dev] (quality; non-commercial licence unless licensed), Qwen-Image (Apache-2.0, strong text, heavy 20B), Z-Image Turbo (light, fast, cheap trainer on fal), FLUX.1 dev (mature ecosystem), SDXL (cheapest, best control ecosystem), HiDream. Trainers: **ostris/ai-toolkit** (supports FLUX.2, Qwen-Image, Z-Image; recommended default), kohya-ss (SDXL/FLUX), musubi-tuner (Qwen/video), fal hosted trainers (zero-setup), Replicate trainers.

**Dataset:**
- Character: 15-40 images (10-20 can work; 31 used in a Qwen run [K·V3]); mixed angles (front, 3/4, profile, back), expressions, lighting, backgrounds, 3+ crop levels (face, bust, full-body); avoid sunglasses/hands over face; 1024px+ square-ish or bucketed.
- Style: 30-100 images with diverse subjects, same rendering look; no watermarks/text.
- Synthetic datasets: generate with NB Pro from the hero sheet (varied poses/scenes), curate hard, then train — standard trick to get LoRA for a purely AI-designed character. Remove near-duplicates; check identity consistency manually/with vision scorer; garbage-in amplifies drift.
- **Captions:** short natural-language caption per image, with a unique trigger token (e.g., `ohwx` or `zk_char`, rare token) for character; describe what varies (clothes, pose, background, lighting) and NOT the invariant identity features (so the trigger absorbs them). For style LoRA, caption content only (not style), optionally trigger word. FLUX/Qwen prefer natural sentences; SDXL tags okay.
- Regularization images usually unnecessary for FLUX/Qwen; helpful for SDXL overfit.

**Hyperparameters (starting points, [E5·V3] from community guides):**
- FLUX (1/2) character: rank 16-32 (up to 64 for style), alpha = rank (or half), LR 1e-4 (AdamW8bit; 5e-5 safer), batch 1-2 with grad-accum, **1000-2500 steps** (~80-100 steps per image for 10-20 images is typical; ~1500-2000 for 20-30 images), 1024px, cache latents, text-encoder frozen, save every 250 steps and pick by sample grids.
- Qwen-Image: rank 16, LR ~5e-5 to 1e-4, shift 2.2, 1000-3000 steps; 24-32GB VRAM or 3-bit quant with offload; 12GB cards run slow with offload [K·V3].
- SDXL: rank 32-64, LR 1e-4 (unet), 1500-3000 steps, batch 2-4, 1024px.
- Overfit signs: identical poses/backgrounds in samples, burnt colors, trigger-only works; underfit: identity weak. Choose earlier checkpoint if overfit; LoRA strength 0.7-1.0 at inference.
**Cost:** fal hosted: ~$2 per 1000 steps (FLUX.1 fast), ~$8/1000 (FLUX.2 dev), ~$1.5-2.3/1000 (Qwen/Z-Image) [K·V3]; a character LoRA ~ $3-$20 and 15-60 minutes. Local 4090: free but 1-3h. Inference on fal LoRA endpoints ~ model price + small LoRA overhead. 
**Combine:** LoRA + reference image (FLUX.2 edit with LoRA) or LoRA + ControlNet pose/depth for composition control.

### 4.5 ComfyUI stack for control (open weights)

- **IP-Adapter** (style/composition transfer; SDXL strong, FLUX versions weaker), **IP-Adapter FaceID / InstantID** (SDXL face identity from 1 image, moderate quality), **PuLID** (FLUX.1/SDXL, good face fidelity w/o training, less style bleed), **FLUX Redux** (image variation/style mix), **ControlNet** (pose/OpenPose/DWPose, depth, canny/lineart, tile, union), **Kontext/FLUX.2 edit** for instruction edits, **Qwen-Image-Edit** for in-context edits, **Inpaint** with Differential Diffusion. Use these when you need pose control for storyboard-to-keyframe fidelity: draw/blocking pose in Blender -> depth/OpenPose ControlNet -> render in character LoRA style.
- Blender-guided pipeline: block scene with proxy characters, render depth+normal+line passes, feed to ControlNet or as a ref image to Nano Banana ("render this blockout as a finished frame, same camera"); gives perfect camera continuity across shots.

### 4.6 Seed, scaffolds, style bible, palette lock, color match

- **Seeds:** deterministic only on same model/version/size/sampler; useful for A/B (change one word), for FLUX/SD local; hosted APIs (OpenAI/Gemini) mostly ignore seeds. Record seed anyway.
- **Prompt scaffold:** frozen paragraphs per bible (identity block, style block, lighting block, lens block); programmatic assembly; diff-able in git; never free-type.
- **Style bible (Markdown/JSON), one per project:** logline/mood words (5), medium & rendering rules, line weight, texture, palette (6-8 hex with roles: bg, key, accent, shadow tint, highlight tint), lighting rules (key direction, contrast ratio, color temp), lens/camera rules, composition rules (rule of thirds, headroom), "never" list (no lens flare, no HDR glow, no text), reference image set (3-5 sref images), approved example frames, prompt style block, MJ sref code, LoRA name/strength, model routing, negative traits list, grade LUT name.
- **Palette lock:** in-prompt hex lists (FLUX.2, Recraft `colors`); verify post-gen via k-means palette extraction (Pillow/scikit-learn) and reject if deltaE of dominant colors > threshold; correct in post with palette mapping / LUT.
- **Post color matching:** match all frames to a reference frame using histogram matching / Reinhard transfer in Lab (skimage `match_histograms`, OpenCV), or apply a single project LUT (3D LUT .cube) in FFmpeg/Remotion/DaVinci; match grain & sharpness; fix white balance drift per shot. This often fixes 80% of "style drift" for photoreal.
- **Aspect/size lock:** fixed canonical sizes per project (e.g., 2048x1152 -> 1920x1080 delivery); generate with composition safe areas.

### 4.7 Which method for which look

| Look | Best identity method | Best style method | Notes |
|---|---|---|---|
| Photoreal humans | NB Pro/2 multi-ref; LoRA for 100+ shots; PuLID for open | Reference lighting frame + grade LUT | Biggest drift: skin tone, age, hairline |
| Stylized 3D/Pixar-like | Multi-ref (Seedream/NB/FLUX.2) | style block + sref | Models handle well |
| 2D cartoon/flat | Multi-ref sheet; LoRA for strict model-sheet | Recraft style / LoRA | Line weight drift: fix w/ LoRA |
| Painterly/illustrative | MJ sref + NB refs | MJ sref/LoRA | MJ for look-dev, API for production |
| Anime | LoRA on SDXL/Illustrious-class or Qwen/FLUX LoRAs | LoRA | Character LoRAs are standard here |
| Products | multi-ref + composite logos | studio lighting block | Never let model draw labels |

---

## 5. Asset-prep pipeline (images -> animatable assets)

### 5.1 Editing workflows

- **Inpainting:** local fixes (hands, text, objects). Hosted: GPT Image edit with mask (alpha mask: transparent area = edit), Nano Banana text-instructed region edits ("replace only the mug"), FLUX.1 Fill / FLUX.2 edit, Qwen-Image-Edit, SDXL inpaint. Best practice: mask slightly larger than target, specify "match lighting and grain", use 2-3 candidates, blend with feathered mask in post to avoid seams.
- **Outpainting / aspect conversion:** 16:9 -> 9:16 and back. Prefer "reframe with reference": feed original as ref and request the target aspect with "extend the scene, same style/lighting, no new characters" (Nano Banana `aspect_ratio`, Seedream `size`); for strict pixel preservation use mask-based outpaint (place image on larger canvas, mask empty area, FLUX Fill / SDXL outpaint / GPT edit) then feather. Large expansions (>50% new area) work better as regenerate-from-ref. For vertical cuts from 16:9, often smarter to generate a **separate 9:16 composition** with same refs than to outpaint.
- **Relighting:** instruction-based ("relight with warm sunset from camera-left, keep identity") on NB Pro/GPT Image/Kontext/FLUX.2 edit; IC-Light for SD1.5/FLUX-based relight in ComfyUI [E5·V3]; or use depth+normal maps in Blender/three.js for controllable relighting of 2.5D.
- **Color/style transfer:** reference-image + "match the grade of image 2".

### 5.2 Background removal / matting

- **BiRefNet** (MIT; ~0.2B params; 2-4GB VRAM; prompt-free; excellent hair/edges; general-use and portrait variants; Dec 2026 still a top open pick) [E5·V3]. **BEN2/BEN v2**, **Bria RMBG (RMBG-2.0 is non-commercial licence - avoid for commercial)** [E5·V3]. **rembg** (wraps u2net/isnet/BiRefNet; simple CLI/py; quick). **SAM 3 / 3.1** (Meta; text-promptable segmentation by concept, 10-12GB VRAM reported) for "select the lamp" / instance masks [E5·V3]. **fal** hosted: `fal-ai/birefnet/v2`, `fal-ai/bria/background/remove`, `fal-ai/imageutils/rembg` [E5·V3].
- For fine edges (hair/glass): run BiRefNet -> alpha matting refinement (pymatting, ViTMatte) using a trimap from eroded/dilated mask. Defringe: decontaminate colors (estimate foreground, remove chroma spill) — critical for green-screen-origin assets.
- QA: composite onto black, white, and a mid-grey checker; auto-measure halo via edge luminance.

### 5.3 Vectorization (raster -> SVG)

- **Recraft V4 Vector** directly produces SVG (best); **Recraft vectorize endpoint** converts raster to SVG (~$0.01-0.04) [K·V3].
- **vtracer** (Rust/Python; color stacked or binary; cheap, good for flat art): `vtracer --input in.png --output out.svg --colormode color --hierarchical stacked --filter_speckle 4 --color_precision 6 --layer_difference 16 --corner_threshold 60 --mode spline`. **potrace** (b/w, single color; use `--svg` with posterize layers via ImageMagick). **Inkscape trace bitmap** CLI; **Adobe Illustrator Image Trace** (manual). Pre-process: flatten palette (k-means to 6-12 colours), remove gradients/noise, upscale 2x, then trace; post-process with SVGO and merge paths. Works well only for flat/cartoon/icon art, poor for photoreal/gradients.
- For animation: group by colour layers -> Lottie via Rive/After Effects/lottie tooling, or animate SVG paths in Remotion/GSAP/Motion; keep path counts < ~2000 per asset for performance.

### 5.4 Upscaling (style-preserving)

- **Conservative/faithful** (keep style, add no hallucinated detail): Real-ESRGAN (x4plus, anime6B variant for illustration), **SwinIR**, **Topaz Gigapixel** (Standard/Low-res models; "Redefine/Recover" generative modes hallucinate), **Magnific** (creative; hallucination slider - keep creativity low), **SUPIR** (heavy, adds detail), **Clarity upscaler** (SD-based, tile ControlNet), **Ultimate SD Upscale** (ComfyUI tiled img2img at denoise 0.15-0.3), **Nano Banana Pro 4K / GPT Image 4K re-render** (model-native upscale via ref), **fal creative-upscaler / aura-sr** (fast GAN, good on AI images) [E5·V3].
- Rules: illustration -> Real-ESRGAN anime or AuraSR; photoreal -> Topaz low-hallucination or SD tile with denoise <= 0.25; always re-add grain after upscaling; for video, upscale keyframes consistently with the same settings (different seeds produce shimmer between frames). Avoid generative upscale on faces needing identity fidelity.

### 5.5 Layer separation, depth, segmentation, normals

1. **Depth:** Depth Anything V2 (Small/Base/Large; Small=Apache-2.0, bigger = CC-BY-NC) and **Depth Anything 3** (Nov 2025 paper; arXiv 2511.10647; any-view geometry, improved monocular depth) [E5·V3]; Marigold/Lotus/DepthPro (Apple) as alternatives; fal/Replicate endpoints exist. Output 16-bit PNG; normalise per image.
2. **Segmentation:** SAM 2 / SAM 3 (text/click prompts) for instances; SAM 3D for object 3D reconstruction (new, Nov 2025) [E5·V3]. Use depth + masks to split into 3-5 layers: far BG, mid BG, MG, subject, FG.
3. **Inpaint occlusions:** for each layer, mask-out removed objects and inpaint the hole behind (LaMa / FLUX Fill / NB edit "remove X and fill background") so layers can move without revealing gaps. Extend layer canvases ~10-15% beyond frame for camera moves.
4. **2.5D parallax:** Remotion/three.js/Blender: place layers as planes at z by depth bins, camera dolly 3-6% scale/translate; or displace a mesh with the depth map (soften depth edges so parallax bends rather than tears; a reference implementation using Depth Anything V2 Small + BiRefNet needed ~26 s per 5 s 1080p clip [K·V3]). Add depth-of-field/haze from depth map.
5. **Normals for relighting:** from depth (Sobel -> normal) crude; better: Marigold-normals, DSINE, StableNormal; feed to Blender/three.js with point lights or to Remotion shaders; combine with albedo (delit images) for subtle practical-light animation (flickering lamp).
6. **Cutout puppets:** rig parts in Spine/DragonBones/Rive or Blender 2D (grease/planes) or Remotion with transform hierarchies; set pivot points at joints; matte parts with BiRefNet; use overlap margins at joints (generate parts with extra margin).
7. **Image-to-video prep:** keyframes should be clean, with safe margins, lighting/direction consistent between start and end frames (first+last frame conditioning), and without text near edges (I2V models warp text; add text in post).

---

## 6. Avoiding the "AI look"

**Tells:** plastic over-smoothed skin; waxy highlights; over-saturated HDR with glowing edges; excessive volumetric haze; centered, symmetrical, "poster" composition with everything in focus; generic fantasy/teal-orange palette; perfect symmetrical faces; teeth/eyes/hands artifacts; nonsense/garbled text and signage; over-detailed noisy textures everywhere (no visual hierarchy); uniform lighting without motivated source; identical "model" faces and ages; too-clean environments; background bokeh blobs; clichéd props (floating dust, lens flare).

**Prompt-level fixes:**
- Specify real photographic context: "candid documentary photo, 35mm, available light, slight motion blur, unretouched skin with pores, minor asymmetry, flyaway hair, creased clothing".
- Motivated lighting: name the source (window left, overhead fluorescent, street lamp).
- Composition constraints: off-center, cropped subject, foreground obstruction, negative space, imperfect framing; "snapshot" aesthetics; varied scale.
- Specify age, ethnicity and distinct features precisely; avoid beauty adjectives ("beautiful", "stunning") that induce generic faces.
- Limit detail: "simple background, shallow depth, few props".
- Palette restraint: "muted desaturated palette, three colours".
- Remove magic words ("8k", "hyper-detailed", "masterpiece", "cinematic" overused - pair with specific cinematography instead).
- For illustrated: ask for "visible brush strokes, uneven edges, paper texture, misregistration" and avoid "digital painting, trending".

**Model-level:** pick the aesthetic-appropriate model (MJ for painterly; GPT/NB for clean; FLUX.2 flex with lower guidance for less over-cooked results; lower `--s` / `--stylize` in MJ; lower CFG on SD/FLUX-dev); use "raw" modes (MJ `--style raw`).

**Post-processing recipe (photo):**
1. Slight desaturation (-10%) and curve contrast roll-off; lift blacks (film).
2. Add film grain (luma-weighted, 16mm/35mm profile), e.g. FFmpeg `noise=alls=12:allf=t+u` or Remotion/Blender compositor grain at 3-6% (grain applied after upscale, animated per frame in video).
3. Halation/bloom on highlights (subtle red-orange), chromatic aberration at 0.5-1px edges, gentle vignette, slight lens softness, subtle gate weave/jitter.
4. Unified LUT across all shots; match black/white points.
5. Imperfection injection: dust/scratches overlays, subtle camera shake, rolling-shutter, compression artefacts if emulating video.
6. De-AI skin: frequency separation to restore pores (add high-frequency noise texture on skin mask) at low opacity.
7. Fix text and logos manually; replace with real typography.
8. Add depth cues in post: slight atmospheric haze, depth-based blur.
**Art-direction constraints for the agent:** every frame must pass checklist: single clear focal point; at most 3 dominant hues; one motivated key light; visible foreground/midground/background separation; at least one intentional imperfection; no unintended text; hands/teeth checked; palette within bible tolerance.

---

## 7. Automation (API patterns, scoring, naming, code)

### 7.1 Patterns

- **Idempotent job spec** (JSON): `{id, shot_id, model, prompt, refs[], size, n, seed, params, style_bible_version, character_ids}`; write result images + `job.json` sidecar; content-hash name `S{seq:02d}_SH{shot:03d}_v{ver:02d}_c{cand}.png`; final choice symlinked/copied to `selected/`; version bump on any prompt/ref change; git-track specs, not images (use git-lfs/DVC or object store).
- **Rate limiting & retries:** exponential backoff with jitter on 429/5xx, concurrency 4-8, per-provider semaphores; cache by hash(prompt+refs+params).
- **Batch endpoints** (OpenAI Batch, Gemini Batch ~50% off) for non-urgent storyboards.
- **Candidate selection:** generate 3-4 candidates at cheap quality, score, upscale/regenerate winner at final quality (cheap-explore, expensive-finalize).
- **Vision scoring rubric** (LLM-as-judge, JSON output, temperature 0): identity match (0-10 vs refs), style adherence (0-10 vs style bible refs), prompt/composition adherence, artifact check (hands, teeth, anatomy, text errors), AI-look tells, text accuracy (OCR-compare), technical (focus, noise, cropping, negative space respected). Weighted sum with hard fails (text wrong, extra limbs, identity < 6). Use pairwise comparisons (A vs B) for close calls; randomise order to cancel position bias; use two different judge models for important shots.

### 7.2 Python sketch

```python
# pip install openai google-genai pillow tenacity anthropic
import os, json, base64, hashlib, pathlib, asyncio
from io import BytesIO
from PIL import Image
from tenacity import retry, wait_random_exponential, stop_after_attempt
from google import genai
from google.genai import types
import anthropic

OUT = pathlib.Path("renders"); OUT.mkdir(exist_ok=True)
gem = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
claude = anthropic.Anthropic()

def spec_hash(spec): return hashlib.sha1(json.dumps(spec, sort_keys=True).encode()).hexdigest()[:10]

@retry(wait=wait_random_exponential(min=2, max=60), stop=stop_after_attempt(5))
def gen_nano_banana(prompt, ref_paths, aspect="16:9", size="2K", model="gemini-3-pro-image-preview"):
    parts = [prompt] + [Image.open(p) for p in ref_paths]
    r = gem.models.generate_content(
        model=model, contents=parts,
        config=types.GenerateContentConfig(
            response_modalities=["IMAGE"],
            image_config=types.ImageConfig(aspect_ratio=aspect, image_size=size)))
    for part in r.candidates[0].content.parts:
        if part.inline_data: return Image.open(BytesIO(part.inline_data.data))
    raise RuntimeError("no image returned")

def b64(path): return base64.b64encode(open(path,"rb").read()).decode()

RUBRIC = """You are a strict art-director QA. Compare CANDIDATE to REFERENCES (identity) and STYLE refs.
Return JSON only: {"identity":0-10,"style":0-10,"composition":0-10,"artifacts":0-10,
"ai_look":0-10 (10=none),"text_ok":true/false,"negative_space_ok":true/false,"hard_fail":true/false,"notes":"..."}"""

def score(candidate, id_refs, style_refs, shot_desc):
    content = [{"type":"text","text":RUBRIC + f"\nSHOT: {shot_desc}"}]
    for label, paths in (("IDENTITY_REF", id_refs), ("STYLE_REF", style_refs), ("CANDIDATE",[candidate])):
        for p in paths:
            content += [{"type":"text","text":label},
                        {"type":"image","source":{"type":"base64","media_type":"image/png","data":b64(p)}}]
    msg = claude.messages.create(model="claude-sonnet-4-5", max_tokens=600, temperature=0,
                                 messages=[{"role":"user","content":content}])
    return json.loads(msg.content[0].text)  # in prod: strip code fences, validate

def total(s):
    if s["hard_fail"] or not s["text_ok"] or s["identity"] < 6: return -1
    return 0.35*s["identity"]+0.2*s["style"]+0.15*s["composition"]+0.15*s["artifacts"]+0.15*s["ai_look"]

def render_shot(spec, n=4):
    h = spec_hash(spec); d = OUT/spec["shot_id"]/h; d.mkdir(parents=True, exist_ok=True)
    (d/"job.json").write_text(json.dumps(spec, indent=2))
    best, best_s = None, -2
    for c in range(n):
        img = gen_nano_banana(spec["prompt"], spec["refs"], spec.get("aspect","16:9"), spec.get("size","1K"))
        p = d/f"cand{c}.png"; img.save(p)
        s = score(str(p), spec["id_refs"], spec["style_refs"], spec["shot_desc"])
        (d/f"cand{c}.score.json").write_text(json.dumps(s))
        if total(s) > best_s: best, best_s = p, total(s)
    if best: (d/"selected.png").write_bytes(best.read_bytes())
    return best, best_s
```
Notes: set model ids from the live model list (names change); for OpenAI use `client.images.edit(model="gpt-image-2", image=[open(p,"rb")...], prompt=..., size="1536x1024", quality="medium")` and decode `b64_json`; for FLUX.2 / Seedream / Recraft / Qwen on fal use `fal_client.subscribe("fal-ai/flux-2-pro/edit", arguments={"prompt":..., "image_urls":[...]})`; for matting `fal-ai/birefnet/v2`. Verify endpoint ids on the model pages first.

Post chain (ffmpeg/Pillow): upscale -> color match to reference (`skimage.exposure.match_histograms`) -> grain -> LUT -> export; text overlays in Remotion.

---

## 8. Agent instructions (distilled operating procedure)

**Before any batch:**
1. Re-verify model ids, prices, reference-count limits and transparent-bg support with a 1-image smoke test per provider; log results to `research/model-status.json`.
2. Create/ load `style_bible.md` and `characters/*.json`. If missing, run look-dev: 3 models x 4 prompts, pick, document.
3. Create canonical hero sheets for each recurring character/prop (turnaround + expressions); human or vision-scorer approval.

**Generation:**
4. Route via Section 2.4. Default: Nano Banana 2 for exploration, Nano Banana Pro/GPT Image 2 for finals, FLUX.2/Seedream for volume multi-ref, Recraft for SVG, MJ only with a human.
5. Assemble prompts from frozen blocks; attach refs with explicit labels; state aspect/size via API params, not prose.
6. Generate 3-4 candidates, score with rubric, retry <= 3 times, log everything in sidecar JSON.
7. Text in image: Latin short strings OK; Arabic only short display text + OCR verify; else leave negative space and composite with a real font in Remotion.
8. Transparent assets: chroma/neutral bg + BiRefNet (+ matting refinement + defringe); test on dark/light.
9. Backgrounds: plates with explicit negative-space instruction; layers generated separately or split by depth + SAM then inpainted.
10. After selection: color-match to reference frame, upscale conservatively, add grain/halation, apply project LUT, QA contact sheet of the whole sequence (check for style/identity drift side by side).

**Escalate to LoRA** if identity score averages < 7.5 after 3 retries across > 20 shots, or style drifts despite sref/ref; budget $3-20 and ~1 hour; dataset 20-40 curated images (synthetic ok), trigger token, rank 16-32, 1000-2500 steps, pick checkpoint from sample grid.

**Guardrails:** no living-artist names; no brand/logo/celebrity; check licence of base models (FLUX dev non-commercial; RMBG-2.0 non-commercial); do not scrape MJ; keep disclosure/C2PA metadata where required; never commit generated assets or keys to git; store keys in env.

**Known unknowns (verify):** GPT Image 2 native transparency; Midjourney V8.x omni-ref/Edit model state and official API; Seedream 5 Pro max resolution/4K and price tiers; Nano Banana reference limits (14 vs fewer); FLUX.2 klein licence/prices; Arabic quality ranking (no independent benchmark found).

---

## 9. Sources (all accessed via search 2026-12-09; most are secondary - confidence as tagged above)

- Artificial Analysis Text-to-Image leaderboard (AA-Image-T2I v2.1): https://artificialanalysis.ai/image/leaderboard/text-to-image
- Arena text-to-image leaderboard (snapshot Nov 12, 2026): https://arena.ai/leaderboard/text-to-image/overall ; https://arena.ai/leaderboard/image/text-to-image
- Google Gemini Developer API pricing: https://ai.google.dev/gemini-api/docs/pricing
- fal.ai Gemini 3 Pro Image page: https://fal.ai/models/fal-ai/gemini-3-pro-image-preview
- Nano Banana pricing roundups: https://benchlm.ai/media-pricing/nano-banana ; https://usagebox.com/articles/nano-banana-pro-api-pricing-cost-per-image-2026
- Nano Banana vs Pro vs 2 comparisons: https://www.buildfastwithai.com/blogs/nano-banana-vs-nano-banana-pro-vs-nano-banana-2-which-google-ai-image-model-wins ; https://evolink.ai/blog/nano-banana-2-vs-pro-speed-quality-pricing-compared ; https://www.vofy.art/blog/nano-banana-2-gemini-3-1-flash-image-generation
- GPT Image 2 pricing/reviews: https://wavespeed.ai/blog/posts/gpt-image-2-pricing-2026/ ; https://www.modellix.ai/blog/openai-image-generation-api-pricing ; https://lumalabs.ai/learning-center/articles/gpt-image-2-complete-guide ; https://uxmagic.ai/blog/gpt-image-2-review ; https://www.mejba.me/blog/gpt-image-2-review-openai-april-2026 ; https://www.digitalapplied.com/blog/chatgpt-images-2-0-features-use-cases-impact ; transparency claim: https://dredyson.com/how-i-mastered-transparent-backgrounds-in-chatgpt-images-the-hidden-truth-about-gpt-image-2-alpha-channels-api-workarounds-and-pro-level-masking-techniques-nobody-talks-about/
- FLUX.2: https://fal.ai/flux-2 ; https://fal.ai/models/fal-ai/flux-2-pro ; https://fal.ai/learn/tools/flux-image-generation-api ; https://flowith.io/blog/flux-2-pro-pricing-2026-dev-vs-pro-vs-schnell-api/ ; https://fal.ai/learn/tools/flux-vs-qwen-image
- fal pricing roundups: https://www.teamday.ai/blog/fal-ai-pricing-2026
- Seedream 5.0 Pro pricing: https://www.getmaxim.ai/bifrost/llm-cost-calculator/model/seedream-5-0-pro ; https://aiapiprices.com/seedream-5-pro-pricing/ ; https://kie.ai/blog/what-is-seedream-5 ; Seedream 4.5 benchmark: https://note.com/dora5/n/nc224cc871f54?hl=en
- Midjourney V8.x: https://wink.ai/blog/midjourney-v8 ; https://reapi.ai/blog/midjourney-v8-2-features ; https://blakecrosley.com/guides/midjourney ; https://smartaitoolsreview.com/blog/midjourney-v8-vs-v7-what-changed-2026 ; https://digitalmatters.me/artificial-intelligence-ai/midjourney-v8-1/ ; https://evolink.ai/midjourney-v8-1
- Recraft V4 docs/pricing: https://www.recraft.ai/docs/api-reference/models/recraft-v4.md ; https://www.recraft.ai/pricing?tab=api ; https://openrouter.ai/recraft/recraft-v4-pro-vector
- Consistency comparisons: https://invideo.io/blog/best-ai-image-model-comparison/ ; https://hocha.ai/blog/best-ai-tools-consistent-characters ; https://queststudio.io/blog/best-ai-models-for-character-consistency ; https://andrew.ooo/answers/best-ai-image-generators-spring-2026/ ; https://writingmate.ai/blog/best-ai-image-generator-2026-midjourney-flux-ideogram-nano-banana
- Arabic text: https://upsampler.com/blog/qwen-image-ai-text-rendering-multilingual-2026 ; https://techscoop.io/genai/arabic-culturally-fluent-image-generation-models
- LoRA training: https://fal.ai/learn/devs/how-to-fine-tune-flux-with-the-api ; https://localaimaster.com/blog/ai-toolkit-lora-training-guide ; https://www.bestaiweb.ai/how-to-train-a-custom-lora-for-flux-and-sdxl-with-kohya-ss-ai-toolkit-and-fal-ai-in-2026/ ; https://airmore.ai/lora-training-guide.html ; https://musetta.ai/blog/best-lora-training-tools-character-2026
- Background removal/depth: https://invideo.io/blog/ai-background-removal-models/ ; https://arxiv.org/html/2511.10647 (Depth Anything 3) ; https://arxiv.org/pdf/2511.16624 (SAM 3D) ; https://github.com/JohanDuran/media-toolbox/pull/3 ; https://note.com/ai_image_journey/n/nf45afca51b00?hl=en

Not covered by live research (from prior knowledge, tagged [K·V3]): Ideogram 3 specifics, Adobe Firefly, IP-Adapter/PuLID/InstantID details, vtracer flags, Real-ESRGAN/Topaz/Magnific behaviour, legal specifics, Midjourney subscription tiers, EU AI Act dates. Re-verify before relying on them.
