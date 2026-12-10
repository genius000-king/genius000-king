# 07 — AI Video Generation: Landscape and Craft (as of 9 Dec 2026)

Scope: model-by-model cards, routing, prompting, consistency, control, pro workflows/economics, automation code, agent rules, sources.
Method note: first pass 9 Dec 2026 (~35 sources), **second pass 10 Dec 2026 (~30 more fetches, official-first)**. Tags follow `research/../00-methodology/RESEARCH-METHOD.md`: **E2** = official/primary page fetched this pass; **E4** = >=3 independent sources agree; **E5** = single secondary source/vendor blog/estimate; **K** = unverified/memory. Volatility **V3** (model/price data; re-verify every 90 days) and date `2026-12` on essentially every claim. Legacy tags were mechanically converted: [H]->E4, [M]->E5, [L]->K (claims upgraded to E2 are listed in the Key-claims table and section 2.5). Prices and model IDs change monthly: the agent must re-verify at call time (section 7).

## 0. Key claims (decision-relevant, verified 2026-12-10)

| id | claim | value | tag | source |
|---|---|---|---|---|
| C-07-001 | Sora web/app discontinued | 26 Apr 2026 | [E2·V3·2026-12] | https://help.openai.com/en/articles/20001152-what-to-know-about-the-sora-discontinuation |
| C-07-002 | Sora API (`sora-2`, `sora-2-pro`, snapshots) shut down; notice 24 Mar 2026; no replacement | 24 Sep 2026 | [E2·V3·2026-12] | https://developers.openai.com/api/docs/deprecations |
| C-07-003 | Veo 3.1 preview IDs (`veo-3.1-generate-preview`, `-fast-`, `-lite-`) shut down in Gemini API; replacement `gemini-omni-1.2-flash` | 22 Oct 2026 | [E2·V3·2026-12] | https://aistudio.google.com/docs/deprecations |
| C-07-004 | `veo-3.0-*-001` shut down; GA Veo only via "Gemini Enterprise Agent Platform" | 30 Jun 2026 | [E2·V3·2026-12] | https://aistudio.google.com/docs/deprecations |
| C-07-005 | `gemini-omni-1.2-flash` released 5 Nov 2026, no shutdown announced; `gemini-omni-1.1-flash` shuts 3 Dec 2026 and routes to 1.2 at 1.2 rates | as stated | [E2·V3·2026-12] | https://aistudio.google.com/docs/deprecations |
| C-07-006 | Omni 1.2 Flash price: $12.00/1M output video tokens = ~$0.023/s 360p, $0.07/s 720p, $0.104/s 1080p (upsampled), $0.209/s 4K | per s | [E2·V3·2026-12] | https://aistudio.google.com/docs/pricing |
| C-07-007 | Omni: 3-15 s, 360p/720p(default)/1080p/4k(upscaled), 9:16 or 16:9, <=6 ref images (3/char, 2 chars), stateful edit via `previous_interaction_id`, extend to 30 s, SynthID on all output, no negative prompt, no audio input | as stated | [E2·V3·2026-12] | https://aistudio.google.com/docs/omni |
| C-07-008 | Omni call = `client.interactions.create(model="gemini-omni-1.2-flash", input=...)`; video in `interaction.output_video.data` (base64) or `.uri` with `response_format={"type":"video","delivery":"uri"}` | see 6.5 | [E2·V3·2026-12] | https://aistudio.google.com/docs/omni |
| C-07-009 | Seedance 2.5 IDs: `dreamina-seedance-2-5-260628`, `dreamina-seedance-2-5-flash-261115`; 2.0: `dreamina-seedance-2-0-260128` (+fast, mini) | IDs | [E2·V3·2026-12] | https://docs.byteplus.com/docs/en/modelark/seedance-2-5.md |
| C-07-010 | Seedance 2.5: duration 4-30 s or -1 (auto); resolution 480p/720p(default)/1080p/4k (flash: 480p/720p); refs 30 img/10 vid/10 audio (flash 10/5/5; 2.0: 9/3/3); `generate_audio`, `ratio` incl 21:9 and adaptive, `output_format` mp4/mov | as stated | [E2·V3·2026-12] | same |
| C-07-011 | Seedance 2.5 rate limits: non-4K 600 RPM/10 concurrent (enterprise), 180 RPM/3 (individual); 4K 15 RPM/1 concurrent; 429 on excess | as stated | [E2·V3·2026-12] | same |
| C-07-012 | Seedance 2.5 does **not** accept reference images/videos containing real human faces; account needs >USD 30 balance (or plan/pack) to enable 2.5 | policy | [E2·V3·2026-12] | same |
| C-07-013 | Seedance dialogue syntax: `{}` dialogue, `()` music, `<>` SFX, `【】` subtitles; name language before non-Chinese dialogue; native audio languages include **Arabic** (vendor claim, quality untested) | syntax | [E2·V3·2026-12] | same (+ https://docs.byteplus.com/en/docs/modelark/seedance-2-5-prompt-guide) |
| C-07-014 | Wan 3.0 model id `wan3.0-video`; 480/720/1080P; <=30 s; text/image/video/audio/document inputs; $0.05/$0.10/$0.20 per s (Singapore intl), $0.0413/$0.0825/$0.165 other regions; billable = input + output seconds; 300 RPM | as stated | [E2·V3·2026-12] | https://www.alibabacloud.com/help/en/model-studio/wan3-0-video |
| C-07-015 | Wan 3.0 announced 13 Aug 2026; Alibaba admits audio texture and on-screen text still need work; no open-weight statement | text | [E2·V3·2026-12] | https://www.alibabacloud.com/blog/wan3-0-30-second-ai-video-generation-from-any-input_603452 |
| C-07-016 | Wan-AI HF org shows Wan2.2 family (incl. Animate-2 14B, Aug 2026) as open; no Wan 2.5/2.6/2.7/3.0 visible in the 10 of 27 repos rendered | open status | [E5·V3·2026-12] | https://huggingface.co/Wan-AI |
| C-07-017 | Kling v4: 3-30 s, 720p/1080p, ratios 16:9/9:16/1:1/21:9; `kling-v4-flash` 3-20 s 720p; `multi_prompt` per-shot (<=512 chars each) exists on AIMLAPI wrapper; official kling.ai doc page for v4 not retrievable | as stated | [E5·V3·2026-12] | https://docs.aimlapi.com/api-references/video-models/kling-ai/v4-text-to-video.md ; https://picsart.com/api-platform/models/kling-v4/llms.txt |
| C-07-018 | Kling official API: `POST /v1/videos/text2video`, `model_name` field; v2.1-master retired 15 Sep 2026 | endpoint | [E2·V3·2026-12] | https://kling.ai/document-api/api/video/2-1-master/text-to-video.md (partial) |
| C-07-019 | Kling 4.0 dialogue language list (zh, en, ja, ko, es, pt, de, fr, hi...) does not name Arabic | gap | [E5·V3·2026-12] | https://kling.ai/ar/feature/kling-video-3 (Arabic-language marketing page; search snippet) |
| C-07-020 | Runway API credits $0.01; gen4.5 12 cr/s; aleph2 28 cr/s (56 min); gen4_turbo 5; veo3.1 40 (audio)/20; veo3.1_fast 15/10; Seedance 2.0 720p 30; Kling 3.0 Std 9/13 | per s | [E2·V3·2026-12] | https://docs.dev.runwayml.com/guides/pricing/ |
| C-07-021 | Runway API is a multi-model gateway: `POST /v1/image_to_video`, `/v1/text_to_video`; model ids include `gen4.5`, `veo3.1`, `kling3.0_pro`, `seedance2`, `seedance2_5`, `hailuo3`, `wan3`, `gemini_omni_flash_1.2`; poll `GET /v1/tasks/{id}` >=5 s; outputs expire 24-48 h; header `X-Runway-Version: 2024-11-06` | as stated | [E2·V3·2026-12] | https://docs.dev.runwayml.com/api/ |
| C-07-022 | Luma `ray-3.2`, `ray-3.2+hdr`; 1080p native; 16 keyframes; edit/reframe; credits T2V/I2V 5 s: 20/50/100/400 at 360/540/720/1080p; HDR x2, HDR+EXR x3; Scale plan min 4 units, no-train guarantee | as stated | [E2·V3·2026-12] | https://lumalabs.ai/api |
| C-07-023 | fal Seedance 2.5 endpoints `bytedance/seedance-2.5/us/{text-to-video,image-to-video,reference-to-video}`, `bytedance/seedance-2.5/draft/complete`; ~$0.22/0.47/1.16/1.84 per s at 480p/720p/1080p/4K (token-billed) | fal list | [E2·V3·2026-12] | https://fal.ai/models/bytedance/seedance-2.5/us/text-to-video |
| C-07-024 | fal queue API: statuses IN_QUEUE/IN_PROGRESS/COMPLETED, webhooks, retries up to 10, results expire | as stated | [E2·V3·2026-12] | https://fal.ai/docs/model-apis/model-endpoints/queue |
| C-07-025 | LTX-2.5: 22B DiT, gated HF repo, LTX-2.x Community License (free commercial <$10M revenue), Gemma 4 12B text encoder, frames%8==1, 24 fps, audio+video, 4K via x2 latent upscaler | as stated | [E2·V3·2026-12] | https://huggingface.co/Lightricks/LTX-2.5 ; https://docs.comfy.org/tutorials/video/ltx/ltx-2-5 |
| C-07-026 | HunyuanVideo-1.5: 8.3B, min 14 GB VRAM with offload, 480p/720p (+SR to 1080p), 121 frames default, tencent-hunyuan-community licence, ComfyUI support | as stated | [E2·V3·2026-12] | https://huggingface.co/tencent/HunyuanVideo-1.5 |
| C-07-027 | AA with-audio T2V board (v2.1, 9 Dec 2026): top ~12 within ~35 Elo; Wan 3.0 1172, MiniMax H3 1163, Seedance 2.5 1151, Omni Flash 1.2 1150, Kling 4.0 1143 | Elo | [E2·V3·2026-12] | https://artificialanalysis.ai/video/leaderboard/text-to-video |
| C-07-028 | Real-world yield ~3 generations/keeper (1.2-10 by shot type) | planning | [E5·V3·2026-12] | https://dev.to/watchingyourback1/i-audited-1283-ai-video-pricing-rates-across-53-platforms-heres-the-real-cost-per-usable-clip-e4f |
| C-07-029 | No independent Arabic text-in-frame or Arabic lip-sync test found (EN + AR searches) | gap | [E5·V3·2026-12] | searches 9-10 Dec 2026 |

Corrections from the second pass: (a) earlier claim "Seedance mangles non-English speech" is a single anecdote; ModelArk docs list Arabic as natively supported, so Arabic must be tested, not assumed bad; (b) Gemini Omni exact Python syntax is now verified (6.5); (c) Seedance dialogue brace syntax conflict resolved: official = `{}` (and double quotes recommended in general ModelArk docs); (d) Kling: `multi_prompt` is exposed by at least one wrapper (AIMLAPI), contradicting SandBase's "single prompt only", so it depends on the host; (e) Seedance 2.5 cost on fal (~$0.47/s 720p) is ~2x the $0.23/s aggregator figure used earlier: **price is host-specific, query it**.

---

## 1. TL;DR operating rules

1. **The market reset in 2026.** Sora 2 is dead (app shut 26 Apr 2026, API removed 24 Sep 2026 after OpenAI announced on 24 Mar 2026 it was discontinuing Sora and Disney exited its $1B deal) [E4·V3·2026-12]. Google's Veo 3.1 *Preview* models were shut down in the Gemini API on 22 Oct 2026; the replacement is **Gemini Omni Flash** (`gemini-omni-1.2-flash`), with Veo 3.1 GA only on the Google Cloud "Gemini Enterprise Agent Platform"; Veo 3.1 Fast/Quality retiring from Flow 5 Dec 2026 [E4/E5·V3·2026-12]. Do not write any pipeline against Sora or Veo-Preview IDs.
2. **Current frontier set (Dec 2026):** Gemini Omni Flash 1.2 (Google), Seedance 2.5 / 2.5 Flash (ByteDance), Kling 4.0 / 4.0 Flash (Kuaishou), Wan 3.0 (Alibaba, API-only), MiniMax H3 (Hailuo 3.0), FLUX 3 Video (Black Forest Labs), Grok Imagine Video 1.5, HappyHorse (Alibaba), Runway Gen-4.5 + Aleph 2.0 (editing), Luma Ray 3.2 (HDR/EXR, Modify), LTX-2.5 (open weights), Veo 3.1 (GA, enterprise). Nearly all now generate **native audio** (SFX + ambience + dialogue) in one pass; Runway Gen-4.5 and Luma Ray 3.x are the notable silent/limited-audio holdouts [E5·V3·2026-12].
3. **Clip length is no longer 5-8 s.** Kling 4.0, Seedance 2.5, Wan 3.0 do up to **30 s** per generation; Omni Flash 15 s (extendable to 30); MiniMax H3 15 s; Veo 3.1 8 s. But "identity and lighting degrade past ~15-30 s on most models" — plan shots of 3-8 s for editorial control; use long takes only when the shot demands it [E5·V3·2026-12].
4. **Default budget rule: 3 generations per keeper** (range 1.2–5 for easy shots, 5–10 for ads with product/text/hands/lip-sync). Budget cost = sticker price × 3 + upscaling + audio fixes [M — estimates, no rigorous dataset].
5. **Image first, video second.** Every serious pipeline generates and approves keyframes/character sheets with an image model (Nano Banana Pro/2, Midjourney, FLUX, Soul) before spending video credits; then image-to-video or reference-to-video. Video is the expensive step; images are ~free [H across sources].
6. **Use reference-to-video ("elements"/"omni reference") for consistency** — Seedance 2.5 (up to 30 images/10 videos/10 audio), Kling 4.0 (up to 15 refs), Omni Flash (up to 6 images, 3/character, 2 characters), MiniMax H3 (9 img/3 vid/3 aud). Name each reference in the prompt ("the woman from @Image1").
7. **Text in frame is still unreliable.** Spell words letter-by-letter or supply a logo/text as a reference image; keep it large, short, high-contrast; for Arabic, composite text in post (Remotion/Blender/ffmpeg) — never trust generated Arabic glyphs (no independent test found; treat as failing) [E5/K·V3·2026-12].
8. **Arabic speech:** ModelArk docs list Arabic among Seedance 2.5's natively supported prompt/audio languages [E2 vendor claim], while Kling 4.0's published dialogue-language list does not name Arabic [E5] and Omni says non-English is not evaluated [E2]; no independent quality test exists in AR or EN searches (10 Dec 2026). Run a 5-line Arabic test on Seedance 2.5, Omni and Kling, judged by a native speaker, before relying on any. Prior note: Anecdotal: Seedance lips sync but may produce wrong sounds; Kling and Veo/Omni more reliable on sync; Omni docs say "English fully supported, other languages may work but aren't evaluated" [E5·V3·2026-12]. Safer: generate silent/ambient video, produce Arabic VO with a TTS/voice tool, add lip-sync as a separate step only for close-ups, or avoid on-camera Arabic lip-sync (use OTS/back shots, cutaways).
9. **Always store outputs immediately** — provider URLs are temporary (fal media expiry; Kling URLs; Gemini `uri` requires `store=true`).
10. **Disclose and label.** SynthID is embedded in all Google outputs; C2PA read by YouTube/TikTok/Meta; still toggle the platform "AI-generated/altered content" flag on every upload (section 5.6).
11. **Cost control:** draft at 480p/720p or "Flash/Lite/Draft" tiers → select → re-render hero shots at final resolution (only models whose draft & final share a seed/behaviour: Seedance 2.5 Draft↔Standard, Kling 4.0 Flash↔Pro, FLUX 3 Draft↔HD — verify, behaviour is not identical) [E5·V3·2026-12].
12. **Content-policy reality:** real-person face references are restricted on Seedance (suspended Feb 2026 after Hollywood cease-and-desists), Omni (no images of minors/certain recognizable people; EEA/UK/CH upload restrictions). Fictional/synthetic characters only unless you hold written likeness releases and the platform allows it.

---

## 2. Model landscape

### 2.1 Benchmarks snapshot (Artificial Analysis, Text-to-Video **with audio**, v2.1, fetched 9 Dec 2026) [H for the board; Elo moves weekly]

| Rank | Model | Elo | Released | $/min on creator API |
|---|---|---|---|---|
| 1 | Agnes Video 3.0 Preview | 1178 | n/s | 4.80 |
| 2 | Utopai X | 1172 | Sep 2026 | no API |
| 3 | **Wan 3.0** | 1172 | Aug 2026 | 12.00 |
| 4 | **MiniMax H3 (768p)** | 1163 | Jul 2026 | 4.80 |
| 5 | Hyperflow H3 | 1156 | Sep 2026 | soon |
| 6 | **Seedance 2.5** | 1151 | Jul 2026 | 34.12 |
| 7 | **FLUX 3 Max** | 1151 | Oct 2026 | 8.70 |
| 8 | **Gemini Omni Flash 1.2** | 1150 | Nov 2026 | 6.26 |
| 9 | MAGI-2 | 1149 | Nov 2026 | 4.80 |
| 10 | MiniMax H3 Max | 1147 | Aug 2026 | 9.60 |
| 11 | HeyGen Video 1 | 1147 | Oct 2026 | 2.40 |
| 12 | **Kling 4.0** | 1143 | Oct 2026 | 12.60 |
| 13 | FLUX 3 | 1137 | Jul 2026 | 14.40 |
| 14 | Seedance 2.0 | 1134 | Mar 2026 | 22.45 |
| 15 | SkyReels V4 | 1133 | Mar 2026 | 21.00 |
| 17 | Seedance 2.5 Flash 720p | 1121 | Nov 2026 | 9.00 |
| 19 | Pika H3 Flex | 1120 | Oct 2026 | 2.10 |
| 21 | Grok Imagine Video 1.5 | 1050 | May 2026 | 15.00 |
| 23 | PixVerse V6 Max | 1040 | Oct 2026 | 7.47 |

Reading the board: top ~12 models are within ~35 Elo — i.e. statistically close; **pick by control features, price, API stability and policy, not by rank**. The earlier (Aug 2026) board had Omni Flash 1245 / MiniMax H3 1242 / Seedance 2.0 1225 — the scale was re-based in v2.1, so don't compare Elo across dates. Runway Gen-4.5 sat 29th of top-50 on the LMArena text-to-video snapshot (9 Nov 2026), i.e. Runway competes on editing/workflow, not raw generation rank [E5·V3·2026-12]. Veo 3.1 Elo 1098 (Aug board), now clearly behind the 2026 cohort [E5·V3·2026-12]. Artificial Analysis also runs image-to-video, silent, and open-weights boards — check the I2V board when your pipeline is image-first.

### 2.2 Comparison table (specs/prices, mixed confidence; prices = USD list at 720p unless noted, checked Nov 2026)

| Model | Max clip | Max res | Native audio | $/s (720p / 1080p) | Inputs | API |
|---|---|---|---|---|---|---|
| **Gemini Omni 1.2 Flash** | 15 s (3-15), extend to 30 | 720p default; 1080p/4K upscaled; 9:16 or 16:9 only | Yes (sync, dialogue) | 0.07 / 0.104 (4K 0.21) | T2V, I2V, first+last frame (3-10 s), subject refs (6 img; 2 chars×3), ref video, **stateful conversational edit**, upload-edit (≤15 s), extend | Gemini API (Interactions API), AI Studio, WaveSpeed |
| **Seedance 2.5** (`dreamina-seedance-2-5-260628`) | 30 s (4-30) | 480p-1080p (4K claims for 2.0) | Yes, default on | 0.231-0.36 / 0.57-0.90 | T2V, I2V, up to 30 img + 10 vid + 10 aud refs, multi-shot timestamps | BytePlus ModelArk, Higgsfield, fal (2.0 confirmed), WaveSpeed |
| Seedance 2.5 Flash | 30 s | 480p/720p | yes | ~0.24 | same | ModelArk, WaveSpeed |
| Seedance 2.0 | 15 s | up to 4K claimed (10 s at 4K) | yes, lip-synced | 0.15 / 0.37 | 9 img/3 vid/3 aud refs, 6 aspect ratios incl 21:9; responds to *shot numbers, not timestamps* | fal `bytedance/seedance-2.0/...` |
| **Kling 4.0** | 30 s (3-30) | 720p/1080p via API; 4K/HDR announced (4K from 19 Nov per one source) | Yes, stereo, always on | 0.157 / 0.235 (4K 0.549) | T2V, I2V (+end image), **reference-to-video** (≤10 img, ≤5 vid), **video-edit**, announced 15 refs/7 elements/voices | Kling official (unit billing), fal, Replicate, SandBase, WaveSpeed |
| Kling 4.0 Flash | 20 s | 720p | yes | 0.094 | same endpoints | official API since 4 Nov |
| Kling 3.0 (Pro) | 15 s | 4K, up to 60 fps | optional (0.084 silent / 0.126 audio) | — | multi-shot (≤6 cuts), 5 languages audio | fal `fal-ai/kling-video/v3/pro/...`, O3 edit endpoint |
| **Wan 3.0** (`wan3.0-video`) | 30 s (2-30) | 1080p | optional | 0.083-0.10 / 0.165-0.20 | T2V, I2V, document-to-video | Alibaba Model Studio/Qwen Cloud; **API-only, no weights** |
| **MiniMax H3 / Hailuo 3.0** | 15 s | 2K (768p tier) | yes, stereo | 0.08-0.10 / 0.13-0.14 (2K) | 9 img/3 vid/3 aud refs; 24 fps only | MiniMax, fal/WaveSpeed; 33B base weights on HF under community license (768p) [E5·V3·2026-12] |
| FLUX 3 Video | 20 s | HD–4K (720p native, 1080p upscaled) | yes, event-synced; lip-sync dialogue in 14+ languages | 0.15 HD / 0.24 FHD / 0.41 4K / 0.06 draft | keyframes, continuation | BFL API |
| Grok Imagine Video 1.5 | 15 s | 480p-1080p | yes | 0.14 (Lite 0.03) | T2V, I2V | xAI API |
| HappyHorse 1.0/1.1 (Alibaba) | 15 s | 1080p | yes | 0.124-0.14 | T2V, I2V | WaveSpeed, Runway API partner model |
| Veo 3.1 (GA, Google Cloud) | 8 s (4/6/8), extend | native 4K | yes, 48 kHz | 0.40 w/audio, 0.20 silent (4K 0.60); Fast 0.10-0.15; Lite 0.05 | T2V, I2V, refs, first/last, extend | Vertex/Enterprise Agent Platform; fal `fal-ai/veo3.1` |
| Runway Gen-4.5 | 2-10 s | 720p class (1280×720, 1104×832 etc.) | **no** | 0.12 | T2V/I2V; HDR/ProRes/EXR outputs (+5 credits/s) | Runway API ($0.01/credit) |
| **Runway Aleph 2.0** (`aleph2`) | up to 30 s in | 1080p | n/c | 0.28 (56-credit min) | **video-to-video edit** by text + image/keyframes; `/v1/video_to_hdr` | Runway API |
| Luma Ray 3.2 | 10 s | 720p (1080p $1.20/5 s) | not documented | ~0.06-0.09 | T2V, I2V, **Modify Video**, Reframe; HDR/EXR; 9:16…21:9 | Luma API |
| LTX-2.5 (open, 22B) | 10-20 s | up to 4K | yes | 0.09-0.12 hosted; local free | T2V, I2V, first/last, multi-shot, IC-LoRA | open weights (LTX-2 Community License, free <$10M ARR) [E5·V3·2026-12]; ComfyUI native |
| Pika H3 Flex / 2.5 | 3-15 s | 480-768p | yes | 0.02 / 0.04 | effects-led social | Pika, fal |
| PixVerse V6 | 15 s | 1080p | yes | — | camera/lens control, multi-image refs | PixVerse API |
| Vidu Q3 | — | — | yes + subtitles | — | multi-shot narrative | Vidu API |
| Adobe Firefly Video | 5 s fixed | 1080p | — | credits | licensed-data model, Topaz Astra built-in | Firefly |
| Midjourney Video (V1) | 5 s ext. | 480p | no | sub | image-to-video only, **no API** | none |
| Sora 2 | — | — | — | — | **removed** | dead |

### 2.3 Model cards

**Gemini Omni Flash 1.2 (Google).** Strengths: best quality-per-dollar; unified generate+edit model; conversational stateful editing via `previous_interaction_id` ("make the violin invisible" preserves everything not mentioned); extension appends 3-10 s using last 10 s of the clip up to 30 s total; subject references keep two characters apart; SynthID on everything. Weaknesses: only 9:16 and 16:9; 1080p/4K are *upscaled*; defaults to **multiple shots** unless told "single continuous shot"; no negative-prompt field (write "Do not…"); no audio inputs/voice reference; can't add dialogue to an uploaded clip that already contains talking; extension only appends; regional restrictions on uploads (EEA/CH/UK); reported ~15% stutter in dialogue takes [K·V3·2026-12]. Use for: default workhorse, edits and fixes, product animation, dialogue shots in English, quick iteration. Model-ID caveat: docs show `gemini-omni-1.2-flash`; third-party says 1.1 routed to 1.2 from 3 Dec [K·V3·2026-12]. Confidence H on doc features.

**Seedance 2.5 (ByteDance).** Strengths: best action/physics and dynamic camera in same-prompt tests (Curious Refuge, 2026) [E5·V3·2026-12]; massive multimodal reference system (30/10/10); 30-s coherent shots with whole-second timestamps (2.5 only; 2.0 needs "Shot N"); native audio incl. lip-sync; Draft tier for cheap look-dev. Weaknesses: most expensive of the flagships (≈$0.57-0.90/s 1080p; $122 vs $42 per finished minute in one retry model); style-reference drift and abrupt lighting change; leaf/pattern repetition; mangles speech in non-English (Mandarin "unrecognisable" in one test, Arabic unverified); declines photoreal portraits of real people; yield in a small product test 3/5 [E5·V3·2026-12]; logos small/unreadable at 720p, standard bitrate hurts small text. Use for: action, fights, dynamic camera orbits, product with reference images, music-video-style multi-reference work. Legal: Hollywood (Disney, Paramount, MPA) cease-and-desists Feb 2026 → ByteDance suspended real-person uploads and promised IP safeguards; expect refusals on famous IP/likeness [E4·V3·2026-12].

**Kling 4.0 / Flash (Kuaishou).** Strengths: 30-s shots, stereo audio, reference-to-video (≤10 img + ≤5 vid, 30 s combined), true video-edit endpoint (3-30 s in, ≤300 MB, keeps length), best style-match to anime/illustrated references, better typography and multi-shot dialogue in some tests, cheapest 30-s option ($7.05 for 30 s at 1080p), failed runs not charged. Weaknesses: slow (5 s 720p took 339 s; 30 s ≈498 s; another test 19 min queue); API exposes fewer features than announced (no multi-shot per-shot prompts, only image+end_image not 10 keyframes, no 4K at launch, no toggle for audio, no seed/negative prompt) [E5·V3·2026-12]; staged-feeling action; invented near-English neon signs; edits preserve source flaws. Endpoints (SandBase naming): `kwaivgi/kling-video/v4/{text-to-video,image-to-video,reference-to-video,video-edit}`; prompt ≤2,500 chars; set `resolution` explicitly (default 1080p). Camera control is prompt-only on this API.

**Wan 3.0 (Alibaba).** Top-3 on AA with-audio board, 30 s, cheap ($0.083-0.10/s 720p). **API-only** — not open weights (several SEO pages claim otherwise; Alibaba hasn't published weights) [E5·V3·2026-12]. For open-weights Wan, the last flagship is Wan 2.2 (Apache 2.0); Wan 2.5-2.7 mostly closed. In ComfyUI Wan 3.0 is only a paid Partner Node. Use for: long shots with sound on a budget.

**MiniMax H3 / Hailuo 3.0.** Value at high resolution (2K at $0.13-0.14/s), stereo audio, 15 s, reference system 9/3/3, 24 fps only; Highspeed/Lite tiers $0.06/$0.04 for drafts; 33B base weights on Hugging Face (768p) under community license [E5·V3·2026-12]. Hailuo 2.3 (Oct 2025) remains the budget realistic-human-motion model, silent. Use for: high-res value, human motion, drafts.

**FLUX 3 Video (BFL).** 20 s, event-synced audio, lip-sync dialogue in 14+ languages (claimed), keyframes + continuation, Draft tier $0.06/s, consistent with FLUX 3 image model → good for same-model keyframe-to-video [E5·V3·2026-12]. Open weights announced, not released [E5·V3·2026-12].

**Grok Imagine Video 1.5 (xAI/"SpaceXAI").** Cheap, fast, audio on by default, lowest arena Elo of charted models; Lite $0.03/s. Use for volume/social drafts. Content rules are laxer than Google's but verify ToS for commercial use.

**Veo 3.1 (Google DeepMind).** Still the reference for 4K, 48 kHz audio and cinematic polish, reference images, scene extension, first/last frame. But: 8 s only, priciest ($0.40/s w/audio), preview API gone, Fast/Quality leaving Flow 5 Dec 2026. Use only if a client demands Veo/Vertex SLAs, native 4K, or Google indemnification (check Google Cloud generative AI indemnity terms).

**Runway.** Gen-4.5 ($0.12/s, 2-10 s, 720p-class, no audio) is not the leader on generation; its value is the **editing stack**: Aleph 2.0 (video-to-video: swap product/colorway, change lighting/time of day/season, remove objects/people, restyle, re-frame; up to 30 s, 1080p; one edit across multiple cuts; keyframes first/last/timestamp; ProRes/PNG/10-bit/HDR export), References, Act-Two (performance transfer), and professional output formats (EXR/ACEScg). API at $0.01/credit; new accounts start with limited concurrency. Runway's own failure list: effects before causes, objects vanishing when occluded, actions succeeding contrary to setup. Prompt rule: one subject, one action, one camera move.

**Luma Ray 3.x.** Ray3 (HDR), Ray3 Modify (18 Dec 2025: reimagine form/environment/identity while keeping actor motion and performance, start/end-frame control) and the unified Ray 3.2 API (Modify Video, I2V, T2V, Reframe; aspect ratios 9:16, 3:4, 1:1, 4:3, 16:9, 21:9). Strong for HDR/EXR post pipelines and re-skinning real footage. Self-hosted source URLs often fail ("Failed to download video") — upload to Luma's storage/public CDN.

**LTX-2.5 (Lightricks, open).** 22B open weights (gated HF repo; LTX-2 Community License, free under $10M ARR), 16 GB+ VRAM stated [E5·V3·2026-12], native multi-shot, synced audio, 4K HDR, first/last-frame, IC-LoRA control (pixel/spatial upscaler LoRA) and official ComfyUI templates. The practical local/offline model; also hosted at $0.03-0.12/s. HunyuanVideo and Wan 2.2 remain usable locally; LoRA training for character consistency happens here, not on closed APIs (details in section 4).

**Others.** Pika H3 Flex (cheapest, effects/social, $0.02/s), PixVerse V6 (camera/lens control, ranked #2 earlier on AA, 15 s 1080p), Vidu Q3 (multi-shot, subtitles), Adobe Firefly Video (5 s, licensed-data story, safest for brand IP; includes Topaz Astra), Midjourney Video (V1 only: 5 s, 480p, no API — style exploration, not automation), Higgsfield (aggregator + Cinema Studio 3.5 + Soul ID + Popcorn storyboard; sits on top of Kling/Veo/Seedance/Wan), HeyGen Video 1 (avatar/ads), Agnes/Utopai/MAGI-2 (new entrants; limited track record — test before trusting).

### 2.4b Verified API quick-reference (fetched 2026-12-10; `n/v` = not verified on an official page; all tags V3, re-check every 90 days)

| Provider / model | Model id | Endpoint | Inputs | Max dur. | Resolutions | fps | Audio | Price per s | Rate limits | Commercial / policy | Source (2026-12-10) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Google Gemini Omni 1.2 Flash | `gemini-omni-1.2-flash` | Gemini API Interactions: `client.interactions.create(...)` | text, image (I2V), first+last frame, <=6 subject refs, ref video (<=3 s), edit via `previous_interaction_id`, upload-edit <=15 s, extend | 15 s (extend to 30) | 360p/720p/1080p/4k (1080p+ upsampled); 9:16, 16:9 | 24 (E5) | yes, native; no audio input | $0.023 / 0.07 / 0.104 / 0.209 (360p/720p/1080p/4K) | n/v (no provisioned throughput) | SynthID on all output; EEA/CH/UK upload limits; minors/certain people refused | [E2] https://aistudio.google.com/docs/omni ; https://aistudio.google.com/docs/pricing ; https://aistudio.google.com/docs/deprecations |
| ByteDance Seedance 2.5 (BytePlus ModelArk) | `dreamina-seedance-2-5-260628`; flash `dreamina-seedance-2-5-flash-261115` | `POST https://ark.ap-southeast.bytepluses.com/api/v3/contents/generations/tasks` (+ task GET/cancel) | text; content roles `first_frame`,`last_frame`,`reference_image`,`reference_video`,`reference_audio`; 30/10/10 refs (flash 10/5/5); `omni_reference_task_type` auto/edit/extend | 30 s (4-30, -1 auto) | 480p/720p/1080p/4k (flash 480/720); ratios 21:9..9:16, adaptive | n/v (24 implied) | `generate_audio` bool; dialogue `{}` | token-billed; table not on page (fal: ~$0.22/0.47/1.16/1.84) | 600 RPM/10 conc. (ent.), 180/3 (indiv.); 4K 15 RPM/1 | no real-human-face refs; balance >USD 30 to enable; commercial ToS n/v | [E2] https://docs.byteplus.com/docs/en/modelark/seedance-2-5.md |
| Seedance 2.5 on fal | `bytedance/seedance-2.5/us/{text,image,reference}-to-video`, `.../draft/complete` | fal queue (`queue.fal.run`) | prompt, resolution (def. 720p), duration (def. auto), `generate_audio`, `draft` toggle; returns `video.url`, `seed` | 30 s | 480p-4K | 24 (token formula) | yes | $0.2205/0.4730/1.164/1.840 | n/v | fal ToS n/v | [E2] https://fal.ai/models/bytedance/seedance-2.5/us/text-to-video |
| Alibaba Wan 3.0 | `wan3.0-video` (+ `wan3.0-video-prime`) | Model Studio async video API (path n/v on fetched page) | text, image (first / first+last), reference-to-video, video extension, audio/doc inputs | 30 s | 480P/720P/1080P | 30 (E5, English API ref snippet) | yes (optional) | Intl (Singapore) $0.05/0.10/0.20; other regions $0.0413/0.0825/0.165; billed input+output seconds | 300 RPM all regions | API-only; open-weights none announced | [E2] https://www.alibabacloud.com/help/en/model-studio/wan3-0-video ; https://www.alibabacloud.com/blog/wan3-0-30-second-ai-video-generation-from-any-input_603452 |
| Kuaishou Kling 4.0 / 4.0 Flash | `kling-v4`, `kling-v4-flash` (`model_name`) | official `POST /v1/videos/text2video` (kling.ai doc, partial); wrappers: fal `fal-ai/kling-video/v4/...`, AIMLAPI `kling-video/v4/text-to-video` | text, image (+`end_image`), reference-to-video (<=10 img, <=5 vid), video-edit (3-30 s in), `multi_prompt` on some hosts | 30 s (flash 20 s) | 720p/1080p (4K announced); 16:9, 9:16, 1:1, 21:9 | n/v | yes stereo, no toggle | $0.157/0.235 (720p/1080p); flash $0.094; edit $0.094/0.141 (input+output) | n/v | official page not retrievable; use host ToS | [E5] https://docs.aimlapi.com/api-references/video-models/kling-ai/v4-text-to-video.md ; https://blog.sandbase.ai/kling-4-0-api-guide-2026/ ; [E2 partial] https://kling.ai/document-api/api/video/2-1-master/text-to-video.md |
| Runway (gateway + own) | `gen4.5`, `aleph2`, `gen4_turbo`, `veo3.1`, `kling3.0_pro`, `seedance2_5`, `hailuo3`, `wan3`, `gemini_omni_flash_1.2`, ... | `POST /v1/image_to_video`, `/v1/text_to_video`; `GET /v1/tasks/{id}`; header `X-Runway-Version: 2024-11-06` | text, `promptImage` first (+last), refs, seed, audio per model | gen4.5 2-10 s; veo3.1 4/6/8; kling3.0_4k 3-15 | model-specific ratios | n/v | per model | credits x $0.01: gen4.5 12 (=$0.12), aleph2 28 (min 56), gen4_turbo 5, veo3.1 40/20, veo3.1_fast 15/10, Seedance 2.0 720p 30 | 429; tiers n/v; poll >=5 s; URLs expire 24-48 h | credits purchasable in dev portal; ToS n/v | [E2] https://docs.dev.runwayml.com/guides/pricing/ ; https://docs.dev.runwayml.com/api/ |
| Luma Ray 3.2 | `ray-3.2`, `ray-3.2+hdr` | Luma Agents API: types `video`, `video_edit`, `video_reframe` (legacy Dream Machine `POST /dream-machine/v1/generations`, models `ray-2`,`ray-flash-2`) | text, image, up to 16 keyframes, V2V edit (<=30 s source), reframe, motion transfer | gen 5 s blocks; V2V 10/15/20 s | 360p-1080p native; 16-bit HDR/EXR | n/v | n/v | credits 5 s: 20/50/100/400; 10 s: 60/150/300/1200; V2V 5 s: 180/240/360/720; reframe 10/20/40/120 per s; HDR x2, HDR+EXR x3 | Build tier: limits, no SLA; Scale: 1 unit = 1 RPM (Base), min 4 units | Scale plan: SLA + no-train guarantee | [E2] https://lumalabs.ai/api ; https://docs.lumalabs.ai/docs/video-generation |
| MiniMax H3 | `MiniMax-H3` (E5; unconfirmed) | platform.minimax.io (not fetched) | T2V, I2V, reference gen | 15 s | 768p / 2K | 24 (E5) | stereo | $0.08 (768p) / $0.13 (2K) per resellers | n/v | open 768p weights under community licence (E5) | [E5] https://openrouter.ai/minimax/hailuo-3 ; https://magichour.ai/api/minimax-h3 |
| Lightricks LTX-2.5 (self-host) | HF `Lightricks/LTX-2.5`, `-Diffusers` (gated) | local: ComfyUI / `ltx_pipelines` / Diffusers | T2V, I2V, FLF2V, audio+video, IC-LoRAs | auto (frames %8==1; 121 = ~5 s) | divisible by 32; 1920x1088, x2 latent upscale to 3840x2176 | 24 (up to 50 per Comfy docs) | yes | $0 (GPU cost) | n/a | LTX-2.x Community License: free <$10M revenue | [E2] https://huggingface.co/Lightricks/LTX-2.5 ; https://docs.comfy.org/tutorials/video/ltx/ltx-2-5 |
| OpenAI Sora 2 | `sora-2`, `sora-2-pro` | Videos API | - | - | - | - | - | **removed 24 Sep 2026**, no replacement | - | - | [E2] https://developers.openai.com/api/docs/deprecations |
| Google Veo 3.1 (GA) | n/v on fetched pages (Vertex GA ids not listed) | Google Cloud "Gemini Enterprise Agent Platform"; also via Runway `veo3.1`, fal `fal-ai/veo3.1` | - | 8 s | up to 4K (E5) | - | yes | Runway: $0.40 audio / $0.20 silent; Fast $0.15/$0.10 | n/v | n/v | [E2 partial] https://aistudio.google.com/docs/deprecations ; https://docs.dev.runwayml.com/guides/pricing/ |

Practical consequence: **Runway's API (and fal) already proxy Veo, Kling, Seedance, Hailuo, Wan and Omni behind one auth, one task-poll shape and one billing line**, which is the simplest single adapter for the studio; use direct APIs when a feature is missing from the gateway (e.g. Omni stateful edit, Seedance 30-ref omni mode, Luma keyframes).

### 2.4 "Which model for which shot" routing table

| Shot need | First choice | Fallback | Notes |
|---|---|---|---|
| Realistic people, dialogue in English, ≤15 s | Gemini Omni Flash 1.2 | Kling 4.0, Veo 3.1 | check lip-sync stutter; keep lines short |
| Dialogue in non-English / Arabic | Kling 4.0 (per-character sync) or avoid on-camera | separate TTS + lip-sync tool | verify with native speaker; no solid evidence |
| High-energy action, fights, dynamic orbit camera | Seedance 2.5 | Kling 4.0 | physics better in Seedance |
| Product shot from a packshot image | Omni Flash / Seedance 2.5 (refs) / MiniMax H3 | Kling 4.0 reference-to-video | write "no logo changes, no extra details"; test 3× |
| Logo/label legibility | Kling 4.0 or composite in post | — | letter-spell text; avoid <720p |
| Stylized/anime/illustrated | Kling 4.0 (style match) | Seedance (drifts), Wan 3.0 | give style ref image; stylized 2D consistency still weak |
| Long continuous take 15-30 s | Kling 4.0, Seedance 2.5, Wan 3.0 | Omni extend (to 30 s) | single continuous shot, segment timeline in prompt |
| Multi-shot sequence in one gen | Seedance 2.5 (timestamps), LTX-2.5 multishot, Kling 3.0 (≤6 cuts) | Omni (default multi-shot) | still cut manually for control |
| Edit existing footage (swap, relight, restyle, remove) | Runway Aleph 2.0 | Luma Modify, Omni stateful edit, Kling video-edit | |
| Real actor performance → new character | Luma Ray3 Modify, Runway Act-Two/Aleph | Kling 4.0 video-edit | rights/likeness check |
| First+last frame transitions / morphs | Omni (3-10 s), Kling 4.0 `end_image`, Veo 3.1, LTX-2.5 | | |
| Native 4K deliverable | Veo 3.1 Std, LTX-2.5, Kling 3.0/4.0 (4K tier) | Topaz Astra upscale | most "4K" is upscaled |
| HDR/EXR grade-ready | Luma Ray 3.2, Runway Gen-4.5/Aleph HDR | | |
| Cheapest draft/animatic | Pika H3 Flex, Grok Lite, LTX-2.3 Fast, MiniMax H3 Lite, Seedance Draft | | $0.02-0.06/s |
| Offline/private/LoRA | LTX-2.5, Wan 2.2, HunyuanVideo in ComfyUI | | |
| Brand-safe licensed | Adobe Firefly Video | Veo 3.1 (Google indemnity) | |

---

## 3. Prompting craft

### 3.1 Universal structure (works across models; order of importance)

`[Shot type + lens] + [Subject (who, wardrobe, distinguishing marks)] + [Action as time-ordered beats] + [Setting] + [Lighting/atmosphere] + [Style/grade/film stock] + [Camera movement] + [Audio: dialogue, SFX, ambience, music] + [Constraints/negatives]`

BytePlus's official Seedance 2.5 formula: *Subject → action/event → scene & environment → visual style → camera movement/shot cuts → sound*, omit unnecessary parts [E4·V3·2026-12]. Google's Omni guidance: scene description, camera movement, lighting, mood; "describe motion in detail — vague prompts like 'make it move' give weaker results" [E4·V3·2026-12]. Runway: one subject, one action, one camera move [E5·V3·2026-12].

Rules that hold on every model:
- **One camera move per shot** (push-in, orbit, tracking, crane up); stack moves only on models that advertise multi-shot.
- **Describe motion as verbs + trajectory + speed** ("slowly pushes in", "hand slides mug 20 cm to the right"). Avoid abstract adjectives ("epic", "dynamic").
- **State shot count.** Omni and LTX default to multiple shots: say "single continuous shot" or "Shot 1 / Shot 2".
- **Write positive instructions.** No negative-prompt field on Omni, Kling 4.0 API, Seedance (negatives accepted mainly for subtitles/audio: "No subtitles", "No BGM; generate only environmental sounds and action sounds"). Visual negatives that worked in tests: "no cuff, no logo, no added details, no text" — still 3/5 yield.
- **Audio must be written** or it will be invented (unrequested stereo music track appeared in a Seedance test). Specify "ambient only, no music, no subtitles".
- **Dialogue:** short lines (<8 words per beat), speaker labelled, delivery described. Seedance 2.5 official syntax: `{}` dialogue, `()` music, `<>` sound effects, `【】` subtitles; name the language before non-Chinese lines; general ModelArk docs also recommend double quotes around dialogue; negatives like "No BGM" work but subtitles/music sometimes persist, so repeat the prohibition at every segment [E2·V3·2026-12] (https://docs.byteplus.com/docs/en/modelark/seedance-2-5.md ; https://docs.byteplus.com/en/docs/modelark/seedance-2-5-prompt-guide). Don't stack >2 speakers per clip.
- **Don't write character age on Seedance** (age inference unreliable) [K·V3·2026-12]; describe by role/appearance.
- **Re-mention characters** when extending beyond Omni's last-10-s window, or pass them as references again.
- **Keep prompt phrasing identical for recurring assets** across shots (asset description "block" pasted verbatim) — measured in practice to reduce drift [E5·V3·2026-12].
- **Prompt length:** Kling ≤2,500 chars; 80-200 words is the sweet spot for most; Seedance timeline prompts can run longer.
- **Reference binding:** refer by upload order and role ("the product in Image 1", "motion of Video 1", "voice of Audio 1"); do not rely on text labels inside images [E2·V3·2026-12]. Omni: describe usage in natural language; control tags like `<FIRST_FRAME>` are deprecated [E4·V3·2026-12].

### 3.2 Templates

**A. Single hero shot (any model)**
```
Medium close-up, 50mm, shallow depth of field. {CHARACTER BLOCK}. She {action beat 1}, then {beat 2}.
Setting: {location, time of day}. Lighting: {key/fill/backlight, practicals}. Look: {film stock / grade}.
Camera: slow push-in, handheld micro-shake. Audio: {SFX}, {ambience}, no music. Single continuous shot, no cuts.
```

**B. Seedance 2.5 timeline (official style)**
```
Image 1 is the character (face, outfit locked). Image 2 is the location. Video 1 provides camera motion only.
Summary: A courier runs across a rain-soaked rooftop at night, cinematic neo-noir, handheld tracking.
0-5s: she sprints toward the camera, puddles splashing, camera retreats at same speed.
5-10s: she vaults a vent pipe; low angle, rain streaks in rim light.
10-15s: she stops at the ledge, city lights below, breathing heavily; slow push-in on face.
Constraints: keep outfit and face identical to Image 1. Audio: rain, footsteps, distant sirens; no BGM; no subtitles.
```
(2.0 variant: replace timestamps with `Shot 1:`, `Shot 2:`.)

**C. Product (reference-driven)**
```
Vertical 9:16 product video. The exact {product} from Image 1 on a light-grey studio surface. Camera circles slowly 90 degrees,
then a hand lifts the product toward the lens. No logo changes, no added details, no text. Soft box key light, subtle reflection.
Audio: quiet room tone, soft foley of fabric/handling, no music.
```
Test result (Seedance 2.5, 5 tries): 3 usable; failures added a cuff / crumpled start. Refer to "the product in Image 1" not "the reference photo".

**D. Omni Flash single continuous shot (official example)**
`A single unbroken tracking shot following a paper airplane gliding through a bustling library` (15 s). Edit follow-up: `Make the violin invisible.` Extension: `Continue the scene.`

**E. Video edit (Aleph / Kling video-edit / Omni edit)**
State **what changes and what stays**: "Make the sneakers red; keep motion, camera, lighting and background unchanged." Aleph examples: "Change the season to winter", "Tighter shot on the product, same moment."

**F. Text-in-frame**
`A black ceramic mug with the word B-R-E-W in clean white sans-serif capital letters, large, centred on the side facing camera.` Or pass the logo as Image N. Add check step in QC.

### 3.3 Vocabulary that works
- Camera: dolly in/out, push-in, pull-back, tracking, orbit/arc, crane up, whip pan, rack focus, handheld, Steadicam, locked-off, FPV, top-down, low-angle, over-the-shoulder, Dutch.
- Lens: 14/24/35/50/85 mm, anamorphic, shallow DoF, macro; Higgsfield Cinema Studio exposes focal length 8-75 mm and aperture as explicit controls.
- Light: golden hour, overcast softbox, neon-lit rain, practicals, rim light, chiaroscuro, volumetric haze.
- Look: 35mm film grain, Kodak Vision3 500T, bleach-bypass, teal-orange, handheld documentary, "shot on ARRI Alexa".
- Physics-grounding: mass and contact words ("heavy", "splashes", "cloth drags") help; Runway warns about causality failures (effect before cause).
- Pacing: "slow motion 120 fps feel", "time-lapse", cuts per second for rhythm.
- Kling 4.0 prompt tip: if framing drifts, add "keep full body in frame" [E5·V3·2026-12].

### 3.4 Model-specific notes
- **Omni:** audio automatic unless described; timecode brackets like `[0-5s]` reportedly steer pacing [K·V3·2026-12]; extension re-mention rule; `task` param forces mode but docs say prompt first.
- **Seedance 2.5:** whole-second timestamps ok; up to 30 images; "Seedance Skill `sd25-pe`" prompt-enhancer recommended by ByteDance (untested by us) [E5·V3·2026-12]; spell out text.
- **Kling 4.0:** name refs `@Image1`, `@Video1`; edit prompts say what changes and what stays; crop start image to target aspect ratio (I2V has no `aspect_ratio` field).
- **Runway:** short, literal prompts; multi-shot by editing separate clips.
- **Luma Modify:** keyframe + character controls; mode presets (Adhere/Flex/Reimagine, ≈9 modes in 3 categories) [E5·V3·2026-12].
- **LTX-2.5:** needs rich descriptive paragraph prompts; multishot via "Shot n" blocks; ComfyUI docs have templates.

---

## 4. Consistency and control

### 4.1 Consistency stack (ranked by reliability)
1. **Trained or stored identity** — Higgsfield Soul ID (20+ photos, trained once, then usable across Kling/Veo/Seedance/Wan), Kling Elements, Runway References. Cheapest in labor; platform-locked.
2. **Reference-to-video with a character sheet** — 4-6 reference images per character (front, 3/4, profile, full-body, expression variants) and 3-4 per location, generated in Nano Banana Pro / Midjourney / FLUX. Seedance is "heavily influenced by character sheets, hard to override style" — so choose sheet style deliberately [E5·V3·2026-12].
3. **Keyframe-first image-to-video** — generate each shot's first frame with an image model using the same refs; approve; animate. Best control of wardrobe/lighting; cost = images only.
4. **First + last frame** (Omni 3-10 s, Kling `end_image`, Veo, LTX) to hit the same composition at clip joins; chain clips by using the last frame of clip N as first frame of N+1 (extract with ffmpeg `-sseof -0.1`).
5. **Previous clip as video reference for next scene** — reported "most useful technique" for continuity in Seedance 2.0 breakdowns [E5·V3·2026-12].
6. **Extension** (Omni up to 30 s; Veo) — drift grows; re-inject references.
7. **LoRA on open models** (LTX-2.5, Wan 2.2) — train on 20-40 curated images/short clips; strong identity but needs GPU and gives lower base quality than closed models. Use IC-LoRA controls on LTX for pose/depth/edge.
8. **Seed control** — only on some APIs (Seedance via ModelArk, fal params); Kling 4.0 API exposes no seed; seed locks composition roughly, not identity. Don't rely on it.

Practices:
- **Visual bible first**: 8-12 style frames, character sheets, location plates, prop sheets; save exact prompt text. LUT chosen up front.
- **Locked visual register per scene** (genre, lighting, lens set once per scene) [H across guides].
- **Generate the hardest shot of the scene first**; scene usually holds if it does.
- **Wardrobe continuity**: describe garments with identical wording + attach reference; avoid patterns/text on clothing; keep accessories few.
- **Lighting continuity**: specify time-of-day and key direction in every shot; unify with one LUT and a grade pass; abrupt daylight change was a documented Seedance failure.
- **Fix without regenerating**: Nano Banana Pro edits to character details on keyframes; Omni stateful edit; Aleph/Kling video-edit for object swaps.
- **Background characters**: text description only.

### 4.2 Control toolbox
| Need | Tool |
|---|---|
| Camera moves | prompt vocabulary (Kling 4.0 API has no camera params); Higgsfield "Camera MoveSet" (10), PixVerse lens control; Luma Reframe; reference video for camera motion (Seedance/MiniMax "Video 1 provides camera motion") |
| Motion transfer / performance | video references (Seedance, MiniMax), Runway Act-Two, Luma Ray3 Modify, Kling video-edit |
| Video-to-video/restyle | Runway Aleph 2.0 (28 credits/s), Luma Modify (Ray 3.2; legacy Ray2 modify $0.01582/Mpx), Kling 4.0 video-edit ($0.094/s 720p input+output), Omni edit, Wan VACE (open) |
| Pose/depth/edge | open: LTX IC-LoRA, Wan VACE, ControlNet-style workflows in ComfyUI |
| Inpaint/outpaint video | Aleph (remove logo/person/car), Luma Reframe (outpaint to new aspect), Omni edit |
| Extend/continue | Omni (+3-10 s per turn to 30 s), Veo extend, Kling 30 s native, LTX continuation, FLUX 3 continuation |
| Upscale | Topaz Astra 2 (cloud; promptable, Creativity/Sharpness sliders; also inside Adobe Firefly) / Topaz Video AI desktop (~$299/yr; up to 16K, interpolation); Adobe bought Topaz (June 2026) [E5·V3·2026-12]; Magnific video upscale; native 4K from Kling/Veo/LTX |
| Frame interpolation | Topaz Video AI (Chronos/Apollo), RIFE (ComfyUI), ffmpeg `minterpolate` (low quality) |
| Lip-sync | built-in native audio first; for fixes: Sync Labs / Kling lip-sync / HeyGen-style tools (not verified in this research — test) ; Omni cannot add dialogue to an existing talking clip |
| Audio | native; plus ElevenLabs (VO, SFX), Suno/Udio (music), Freesound; "audio is the biggest driver of perceived quality" |
| HDR/ProRes | Runway outputs (+5 credits/s ProRes), `/v1/video_to_hdr`, Luma EXR |

### 4.3 Open-weight models on rented GPUs (verified specs where official; speeds are estimates)

| Model | Weights status | Size / VRAM | Output | License | ComfyUI | Source |
|---|---|---|---|---|---|---|
| **LTX-2.5** (Lightricks) | open, gated HF | 22B DiT + Gemma 4 12B text encoder; no VRAM figure published; fp8-cast + CPU offload; ComfyUI int8 "convrot" files; the default VAE decode "cannot be offloaded" (use conv VAE if OOM, softer faces/text) | native audio+video, 24 fps (Comfy: up to 4K HDR, 50 fps), x2 latent upscaler to 4K, frames%8==1, 960x544 two-stage examples; FLF2V, IC-LoRAs (Pixel-Spatial-Upscaler, Clean-Plate, Day-To-Night, Water, Colorization) | LTX-2.x Community: free <$10M revenue [E2] | official templates (T2V, I2V, FLF2V, DFR) [E2] | https://huggingface.co/Lightricks/LTX-2.5 ; https://docs.comfy.org/tutorials/video/ltx/ltx-2-5 |
| **HunyuanVideo-1.5** (Tencent) | open (Nov 2025) | 8.3B; **min 14 GB with offload** [E2] | 480p/720p T2V+I2V, SR to 1080p, 121 frames default (~5 s at 24 fps), step-distilled 480p I2V, FP8 GEMM (Dec 2025) | tencent-hunyuan-community [E2] | repo guide + community plugin [E2] | https://huggingface.co/tencent/HunyuanVideo-1.5 |
| **Wan 2.2** (Alibaba, last open flagship; Animate-2 14B variants updated Aug 2026) | open | TI2V-5B: ComfyUI docs say fits 8 GB with offload; A14B (MoE) 14B: sources disagree (24 GB tight at fp8/GGUF, 40-80 GB comfortable) [E5] | 480p/720p, ~5 s clips; Animate (character swap / pose transfer), S2V (speech-to-video) | Apache 2.0 for Wan 2.2 (E5; check repo) | docs.comfy.org/tutorials/video/wan/wan2_2 | https://huggingface.co/Wan-AI ; https://docs.comfy.org/tutorials/video/wan/wan2_2 |
| Wan 2.5-3.0 | API only (no weights seen) | - | - | - | Partner Nodes (paid) | [E5] |
| MiniMax H3 base | 33B weights, 768p, community licence | n/v | n/v | community | n/v | [E5] https://wavespeed.ai/blog/posts/ai-video-generation-models-2026/ |

**Rented-GPU cost per finished minute (all [E5·V3·2026-12]: GPU prices are snapshots from RunPod/Modal pages, speeds are community timings; measure before committing).**
- Prices: RunPod RTX 4090 ~$0.34 (community) to $0.69 (secure)/h; A100 80GB ~$1.39-2.19/h; H100 SXM ~$2.69-4.39/h (pages disagree), per-second billing. Modal H100 ~$0.001097/s (~$3.95/h), A100-80GB ~$2.50/h, no idle charge. Sources: https://www.runpod.io/gpu-cloud/pricing ; https://www.spheron.network/blog/modal-gpu-pricing-2026-per-second-billing/
- Wan 2.2 14B on a 4090: community figures ~3 min for 5 s at 480p (int8), ~8 min for 5 s at 720p (https://dev.to/thurmon_demich/best-gpu-for-wan-22-in-2026-5-picks-ranked-14b-ready-120l, unsourced). At $0.69/h that is ~$0.09 per 5 s clip at 720p, i.e. **~$1.1 per raw minute (12 clips), ~$3.3 at 3 generations per keeper**, plus ~$0.01/min amortised storage. On an H100 (assume 2-3x faster, unmeasured) cost per raw minute is similar (~$1-2) but wall-clock is far better.
- Compare with API: Omni 720p $4.2/min raw, Wan 3.0 $6/min, Kling 4.0 $9.4/min, Seedance 2.5 $14-28/min. Self-hosting wins on cost only at volume or when you need LoRAs/privacy; it loses on quality (closed models lead the AA board; no open model appears in its top 25 with audio except those listed as hosted) and on engineering time.
- Recommended setup: RunPod pod with ComfyUI template + network volume (models are 20-60 GB; gated LTX needs HF token accepted beforehand), or Modal function with the model baked into an image/volume for burst batch jobs; drive ComfyUI via its HTTP/WebSocket API (`POST /prompt`, poll `/history/{id}`) from the same adapter interface as section 6.3. Untested in this sandbox (no GPU).

---

## 5. Pro workflows and economics

### 5.1 The consensus pipeline (2025-26 creator breakdowns)
1. **Script/shot list with an LLM** (Claude Project: genre, tone, length, ≤2 characters, 1-2 locations, minimal dialogue → shot list with type, action, camera, lighting). 2-min film ≈ 15-25 shots; "6-10 shots" is the minimalist version.
2. **Visual bible** in image tools (Luma Canvas, Midjourney, Nano Banana Pro, Soul).
3. **Keyframes per shot**: 3-5 variants per shot, pick for character match/composition/lighting.
4. **Animate**: 2-3 variants per shot at 3-6 s (AI clips often cut better at 2-3 s than 5); lock aspect ratio and (if available) seed.
5. **Edit** (DaVinci Resolve): assemble per shot list; straight cuts; review rough cut muted first.
6. **Sound**: layered ambience, Foley, music, VO; "audio is the biggest driver of perceived quality" (MindStudio guide).
7. **Grade**: one LUT across sources; film grain to unify generations; **upscale/denoise** (Topaz Astra) before final grade for 4K deliverables.
8. **Titles/credits/text in post** (never generated).

Higgsfield pipeline (vendor-side): script → Soul ID train → Popcorn storyboard (4/6/8 frames, locks blocking) → Cinema Studio shots (genre, lighting, palette, camera moveset, lens, focal length, aperture set explicitly) → Seed Audio per scene → assembly; "chain short clips joined at matching first/last frames rather than one long take"; "identity and lighting degrade past 30 s on most models".

Claude-as-studio pattern (aivideoadvisor/MindStudio): Claude writes script + prompts, tools do images/video; ≈ $140-200 for a 2-3 min short, 2-3 days full-time or 2-3 weeks part-time (self-reported) [K·V3·2026-12].

### 5.2 Economics (all estimates; sticker × retries)
| Model | 1080p w/audio $/min sticker | Usable 10 s clip @3 tries (dev.to audit, Nov 2026) |
|---|---|---|
| Gemini Omni 1.2 Flash | ≈6.24 | n/a (≈$0.7/10 s clip sticker at 720p) |
| Veo 3.1 Fast / Runway Gen-4.5 | ≈7.20 | Veo 3.1 $3.15; Runway $3.60 |
| Kling 4.0 | ≈14.10 | $5.19 (30 s: $15.54) |
| FLUX 3 Video | ≈14 | — |
| Wan 3.0 | ≈10-12 | $3.72 (30 s: $11.19) |
| Veo 3.1 Standard | 24 | — |
| Seedance 2.5 | 34-41 | $12.00 (30 s: $36.03) |

- Finished-minute estimates: Kling 4.0 ≈ $42 (180 s raw × $0.235) vs Seedance 2.5 ≈ $122 at a 3:1 raw-to-final ratio; documented real productions $315-750/finished minute all-in [K/E5·V3·2026-12].
- **Same model, different host price spread 8× (Seedance 2.5) to 19× (Veo 3.1)**; pricing pages understate by 3-10× once retries counted; 30/52 platforms wipe unused credits; 40/42 free tiers exclude commercial use [M, one auditor]. Use direct APIs/aggregators with transparent per-second billing for agents.
- Latency: Kling 4.0 5 s ≈ 5.5 min, 30 s ≈ 8 min (but 19 min seen); Seedance ≈ 2.7 min at 5 s; Omni scales with duration/resolution; plan async with parallelism.

### 5.3 Yield by shot type (practitioner synthesis [K/E5·V3·2026-12])
- Easy (single subject, simple motion, landscape/atmosphere): 1.2-2 gens/keeper.
- Medium (person walking/talking, product turntable): 2-4.
- Hard (hands interacting with objects, multi-character interaction, readable text, fast action, lip-sync dialogue, precise logo): 5-10, or switch to composite/post fix.
- Hardest-first and short-shot rules reduce waste. Test with Draft/Flash tier first.

### 5.4 Real production notes
- 3-minute animated episode: ~3 generations per usable shot reported [K·V3·2026-12].
- Product ads: "5-10 generations per keeper" for Meta ads [K·V3·2026-12].
- Seedance 2.0 K-pop AI series (Zephyr), AI short with Higgsfield workflow (KRAQ VOID, note.com): keyframe from Soul Cinema → Claude-written Seedance prompt → clip; previous scene video used as reference [E5·V3·2026-12].
- Post essentials everyone repeats: cut tight, grade with one LUT, add grain, replace all text/logos, rebuild audio mix, upscale last.

### 5.5 Known limits (Dec 2026) and workarounds
| Limit | Status | Workaround |
|---|---|---|
| Text rendering | improved but still invents near-English signage; small text illegible ≤720p | letter-spell, logo as image ref, large text, or composite in post; Arabic always composite (RTL shaping/ligatures break in diffusion output) |
| Arabic speech | no verified quality; Seedance non-English words mangled in tests | TTS voiceover + separate lip-sync, or avoid on-camera speech; native-speaker QC |
| Hands/object interaction | better but 5-10 gens/keeper | simple grips, cut away, insert shots, generate hand shots separately from reference |
| Physics/causality | Seedance best; Runway lists effect-before-cause, vanishing objects | short shots, state cause→effect order, avoid occlusion of key objects |
| Long-duration coherence | 30 s possible, degrades | 3-8 s shots, chain by last frame, re-inject refs |
| Multi-character interaction | 2 characters max per Omni refs; faces swap in crowds | block characters in storyboard, cut between singles/OTS |
| Stylized 2D consistency | Kling best at style match; others drift | style ref image on every shot, LoRA on open model, or animate in Remotion/Blender |
| Resolution | "4K" is mostly upscaled | Topaz Astra pass |
| Mid-clip edit | Omni extension append-only | Aleph/Kling edit |
| Audio quirks | unrequested music; dialogue stutter | specify audio; regenerate; replace in post |

### 5.6 Legal/ethics (not legal advice; verify current ToS)
- **Commercial rights:** paid API/plan outputs are generally commercial-use; free tiers usually not (40/42 free tiers exclude it) [E5·V3·2026-12]. Read each provider's ToS before delivery; keep generation logs (prompt, model ID, date, request ID) as provenance.
- **Likeness:** no real-person faces without a release; Seedance suspended real-person references (Feb 2026); Omni refuses certain recognizable people and minors; EEA/UK/CH upload restrictions.
- **IP:** Hollywood studios (Disney, Paramount, Netflix, WB, Sony, MPA) sent cease-and-desists over Seedance 2.0 (Feb 2026); never prompt for brands/characters you don't own. Adobe Firefly = licensed-training story; Google/Adobe typically offer enterprise indemnity (verify contract).
- **Watermarks/provenance:** all Gemini/Omni outputs carry **SynthID** (programmatically detectable); platforms read **C2PA Content Credentials** — preserve metadata where possible, but metadata is stripped by re-encodes, so also disclose manually.
- **Platform labels:** YouTube "Altered or synthetic content" toggle in Studio (required for realistic synthetic people/events); TikTok "AI-generated content" toggle + auto-label via C2PA; Meta "AI info" label + disclosure expectations for photoreal video/realistic audio; EU AI Act Article 50 transparency obligations from 2 Aug 2026 for EU-facing content [M — sources are blog summaries; confirm on official help pages]. Ads: Meta/Google/TikTok ad policies add rules for synthetic people in ads; FTC applies to endorsements/testimonials.

---

## 6. Automation: code

### 6.1 Provider adapter pattern
Providers fall in 3 flavors: (a) **queue-based aggregator** (fal: `submit → status → result`, webhooks, up to 10 retries; statuses IN_QUEUE/IN_PROGRESS/COMPLETED; results expire — download), (b) **operation-polling** (Gemini Interactions API, BytePlus ModelArk tasks, Runway tasks, Luma generations, Kling run IDs), (c) local ComfyUI API. Normalize them behind one interface: `submit(spec) -> job_id`, `poll(job_id) -> status`, `fetch(job) -> bytes`.

### 6.2 fal.ai example (verified API shape from fal docs)

```python
# pip install fal-client ; export FAL_KEY=...
import fal_client, time, pathlib, json, hashlib, subprocess, requests

def submit_fal(endpoint: str, args: dict, webhook_url: str | None = None):
    h = fal_client.submit(endpoint, arguments=args, webhook_url=webhook_url)
    return h  # h.request_id: persist it; resumable from another process

def wait_fal(h, timeout=1800, poll=5):
    t0 = time.time()
    while True:
        st = h.status(with_logs=False)
        name = type(st).__name__           # Queued / InProgress / Completed
        if name == "Completed":
            return h.get()                 # dict, video models -> result["video"]["url"]
        if time.time() - t0 > timeout:
            h.cancel(); raise TimeoutError(h.request_id)
        time.sleep(poll)
```

### 6.3 Generic generate → poll → download → QC loop

```python
import os, time, json, hashlib, pathlib, subprocess, requests, random
from dataclasses import dataclass, field

OUT = pathlib.Path("shots"); OUT.mkdir(exist_ok=True)

@dataclass
class ShotSpec:
    shot_id: str
    prompt: str
    provider: str                 # "fal:bytedance/seedance-2.0/image-to-video", "gemini", "kling", ...
    duration: int = 5
    resolution: str = "720p"      # draft first
    aspect: str = "16:9"
    image_url: str | None = None  # first frame
    end_image_url: str | None = None
    refs: list[str] = field(default_factory=list)
    n_candidates: int = 3
    max_cost_usd: float = 5.0

PRICE_PER_S = {"seedance-2.5": 0.231, "kling-4.0": 0.157, "omni-flash": 0.07, "wan-3.0": 0.083}  # re-verify!

def est_cost(model_key, spec, n=1):
    return PRICE_PER_S[model_key] * spec.duration * n

class Budget:
    def __init__(self, cap): self.cap, self.spent = cap, 0.0
    def charge(self, x):
        if self.spent + x > self.cap: raise RuntimeError(f"budget cap hit: {self.spent+x:.2f}>{self.cap}")
        self.spent += x

def download(url, path, retries=4):
    for i in range(retries):
        try:
            with requests.get(url, stream=True, timeout=120) as r:
                r.raise_for_status()
                with open(path, "wb") as f:
                    for chunk in r.iter_content(1 << 20): f.write(chunk)
            return path
        except Exception:
            time.sleep(2 ** i + random.random())
    raise RuntimeError("download failed " + url)

def probe(path):
    out = subprocess.check_output(["ffprobe","-v","error","-print_format","json","-show_streams","-show_format",str(path)])
    j = json.loads(out); v = next(s for s in j["streams"] if s["codec_type"]=="video")
    has_audio = any(s["codec_type"]=="audio" for s in j["streams"])
    return dict(w=v["width"], h=v["height"], dur=float(j["format"]["duration"]), audio=has_audio)

def basic_qc(path, spec):
    m = probe(path); issues = []
    if abs(m["dur"] - spec.duration) > 1.0: issues.append(f"duration {m['dur']:.1f}")
    # frozen/black detection
    r = subprocess.run(["ffmpeg","-i",str(path),"-vf","freezedetect=n=-60dB:d=1,blackdetect=d=0.5:pix_th=0.1",
                        "-an","-f","null","-"], capture_output=True, text=True).stderr
    if "freeze_start" in r: issues.append("frozen frames")
    if "black_start" in r: issues.append("black frames")
    return m, issues

def extract_frames(path, n=6):
    d = path.with_suffix(""); d.mkdir(exist_ok=True)
    subprocess.run(["ffmpeg","-y","-i",str(path),"-vf",f"fps={n}/{probe(path)['dur']}","-frames:v",str(n),
                    str(d/"f%02d.jpg")], check=True, capture_output=True)
    return sorted(d.glob("f*.jpg"))

def run_shot(spec: ShotSpec, adapter, budget: Budget, judge):
    results = []
    for k in range(spec.n_candidates):
        budget.charge(adapter.estimate(spec))
        job = adapter.submit(spec, seed=random.randint(0, 2**31))   # persist job id to disk here
        state = adapter.wait(job, timeout=1800)                      # backoff polling, resume on TLS errors
        if state.failed: continue
        p = OUT / f"{spec.shot_id}_c{k}.mp4"
        download(state.url, p)                                       # URLs are temporary!
        meta, issues = basic_qc(p, spec)
        if issues: results.append((p, 0.0, issues)); continue
        score, notes = judge(p, extract_frames(p), spec)             # vision-model scoring
        results.append((p, score, notes))
    return max(results, key=lambda r: r[1]) if results else None
```

### 6.4 Candidate scoring with a vision model (Claude) + CLIP/aesthetic

```python
import anthropic, base64, json
client = anthropic.Anthropic()

RUBRIC = """You are a strict QC reviewer for AI-generated video. You see 6 frames in time order.
Score 0-10 each: prompt_adherence, identity_consistency (vs reference if given), anatomy (hands/faces/limbs),
physics_plausibility, text_legibility (10 if no text expected & none present), artifact_free (flicker, morphing, warping),
composition. Also list 'defects' and a boolean 'reject'. Output JSON only."""

def judge(path, frames, spec, ref_image=None):
    content = []
    if ref_image:
        content += [{"type":"text","text":"Reference character:"}, img_block(ref_image)]
    content += [{"type":"text","text":f"Intended prompt: {spec.prompt}"}] + [img_block(f) for f in frames]
    msg = client.messages.create(model="claude-sonnet-5-5", max_tokens=600, system=RUBRIC,
                                 messages=[{"role":"user","content":content}])
    j = json.loads(msg.content[0].text)
    if j.get("reject"): return 0.0, j
    keys = ["prompt_adherence","identity_consistency","anatomy","physics_plausibility","artifact_free","composition"]
    return sum(j[k] for k in keys)/len(keys), j

def img_block(p):
    b = base64.b64encode(open(p,"rb").read()).decode()
    return {"type":"image","source":{"type":"base64","media_type":"image/jpeg","data":b}}
```
Add cheap numeric filters before the LLM: CLIP similarity of frames to prompt/reference (open_clip), LAION aesthetic score, frame-to-frame SSIM/optical-flow variance (flicker), face embedding distance (insightface) vs character sheet. Use VBench-style metrics for batch comparisons of models. Keep LLM judge for the top 2 candidates only.

### 6.5 Gemini Omni: verified call syntax [E2·V3·2026-12] (source: https://aistudio.google.com/docs/omni, snippets condensed from official docs; not executed here because no API key in sandbox, so not tagged T)

```python
import base64, time
from google import genai
client = genai.Client()                       # GEMINI_API_KEY from env

# text -> video (inline base64 for small outputs)
it = client.interactions.create(model="gemini-omni-1.2-flash",
        input="A marble rolling fast on a chain reaction style track.")
open("out.mp4","wb").write(base64.b64decode(it.output_video.data))

# large outputs (>4 MB): URI delivery, poll Files API until ACTIVE, then download
it = client.interactions.create(model="gemini-omni-1.2-flash", input="A beautiful sunset.",
        response_format={"type":"video","delivery":"uri","duration":"15s"})   # 3-15 s
uri = it.output_video.uri; fid = uri.split("/")[-1]
while True:
    info = client.files.get(name=f"files/{fid}")
    if info.state.name == "ACTIVE": break
    if info.state.name == "FAILED": raise RuntimeError("generation failed")
    time.sleep(5)
client.files.download(file=uri, destination="output.mp4")

# image-to-video / references (<=6 images; <=3 per character; <=2 characters)
img = lambda p,m: {"type":"image","data":base64.b64encode(open(p,"rb").read()).decode(),"mime_type":m}
it = client.interactions.create(model="gemini-omni-1.2-flash",
        input=[img("cat.png","image/png"), img("yarn.png","image/png"),
               {"type":"text","text":"A cat playfully batting at a ball of yarn."}])

# stateful edit
r2 = client.interactions.create(model="gemini-omni-1.2-flash",
        previous_interaction_id=it.id, input="Make the violin invisible.")

# extend an uploaded clip (appends 3-10 s, total <=30 s)
vf = client.files.upload(file="my_video.mp4")
r3 = client.interactions.create(model="gemini-omni-1.2-flash",
        input=[{"type":"video","uri":vf.uri},{"type":"text","text":"Continue the scene."}])
```
Notes: `task` (text_to_video/image_to_video/reference_to_video/edit/extend) under `generation_config.video_config` is only a fallback; raw REST returns the video in the `steps` array; `store=true` is needed for service-hosted URIs; no negative prompt, temperature or system instructions.

### 6.6 Operational rules for the loop
- Persist `request_id`/run ID **before** polling (TLS EOFs killed a poller while job ran server-side — recover via ID).
- Poll with exponential backoff (5 s → 30 s); timeouts 30 min for 30 s clips; use webhooks (fal) when running on a server.
- Cancel on timeout (`handler.cancel()`); queued jobs refund, in-progress may still bill.
- Concurrency limits: new Runway API accounts limited; fal rate limits per account; throttle with a semaphore (3-5 parallel).
- Idempotency: key shot+prompt+seed+model hash; skip if file exists.
- File layout: `project/shots/{scene}/{shot}/{model}_{seed}_{resX}.mp4`, sidecar `.json` (prompt, params, request id, cost, score, SynthID/C2PA status); keep keyframes in `project/keyframes/`.
- Two-stage: draft (480-720p / Flash) × N candidates → pick → hero re-render ×1-2 at final res (note outputs differ when re-rendered; if exact draft must be kept, use upscale instead).
- After selection: normalize (ffmpeg `-vf scale,fps=24`, `-c:v libx264 -crf 14`, audio 48 kHz), upscale (Topaz Astra) last.
- Never ship generated text; composite titles in Remotion.

---

## 7. Agent instructions (operational)

1. **Before any generation job: re-verify model availability and price** (call provider model-list or read docs); model names churn monthly (Veo preview, Sora, Omni 1.1→1.2). If a hard-coded ID returns 404/deprecated, fall back via routing table.
2. **Plan**: write shot list (≤8 s per shot normally), asset bible (characters, locations, props, LUT), audio plan. Decide per shot with the routing table (section 2.4).
3. **Images first**: produce character sheets and per-shot keyframes with an image model; get approvals (self-QC via vision judge) before spending on video.
4. **Draft tier ×3 candidates**, auto-score (section 6.4), promote best to hero resolution; stop after 3 failed rounds and change approach (simplify action, cut away, split shot, switch model, or composite).
5. **Prompts**: use the universal structure; one camera move; positive phrasing; audio written; character block pasted verbatim; reference binding explicit; spell text or avoid it. Always add "single continuous shot, no cuts" when using Omni/LTX for single scenes.
6. **Consistency**: references on every shot of a recurring character; continuity via first/last frame or previous-clip reference; one LUT; same lighting spec per scene.
7. **Arabic**: no generated Arabic text; render in Remotion with proper RTL fonts. Arabic dialogue: use TTS + lip-sync tool or avoid visible mouths; QC with native speaker or Arabic-capable model transcript (ASR) check on generated audio.
8. **Budget**: set per-project cap; compute est. = $/s × s × (3 retries); refuse to exceed without approval; log actual cost per request.
9. **Safety/legal**: no real people without release; no third-party IP; keep prompts/log provenance; do not strip SynthID/C2PA; add disclosure labels on upload.
10. **Always download immediately and checksum**; never rely on provider URLs.
11. **Post**: ffmpeg normalize → edit (Remotion/Resolve/ffmpeg concat) → sound design → grade (single LUT + grain) → upscale → render; verify final with ffprobe (fps, res, audio loudness −14 LUFS for social).
12. **Report to the user** a table: shot, model, candidates, score, cost, issues.

Confidence on this section: operating logic H; specific numbers M.

---

## 7b. Gaps and unverified (as of 2026-12-10)

- **Kling official docs**: kling.ai/document-api pages for `kling-v4` returned only titles; model_name values, 4K/HDR, 15-reference "Omni Reference", elements/voices, `multi_prompt` availability and pricing are from wrappers (Picsart, AIMLAPI, SandBase, fal) [E5]. No official rate limits or commercial terms.
- **Veo 3.1 GA** model IDs, limits and Vertex pricing: Google pages fetched did not list them; Veo Flow retirement (5 Dec 2026) is from a secondary source [E5].
- **MiniMax H3** official docs (platform.minimax.io) not fetched: model id, price and limits are reseller figures [E5]; the open-weights claim is secondary.
- **Wan 3.0 open-weights**: Alibaba docs/blog silent; HF Wan-AI listing partial (10 of 27 repos rendered); treat as API-only [E5].
- **Wan 3.0 request schema, fps, audio parameters**: Alibaba page returned model id, modes, prices, 300 RPM only.
- **Seedance 2.5 official per-second price table** (page gives token billing only) and commercial-use terms; `sd25-pe` prompt skill untested.
- **Runway rate limits/concurrency tiers**, Aleph 2.0 endpoint (`aleph2` not listed in the first 100k chars of the API reference), Luma credit-to-USD conversion.
- **Omni**: rate limits, Zero-retention/commercial terms; code snippets are condensed from official docs and not executed (no key/GPU in sandbox), so none carries tag T.
- **Arabic**: no independent text-in-frame or lip-sync test (English or Arabic search); everything Arabic is hypothesis.
- **Open-weight speed/VRAM**: Wan 2.2 14B and LTX-2.5 VRAM figures are community numbers or absent; RunPod/Modal prices conflict between pages.
- **Community evidence**: Reddit not retrievable; failure-mode lore is from blog tests.
- **Disclosure policies** (YouTube/TikTok/Meta/EU AI Act Art. 50) come from blog summaries, not platform help pages [E5].
- **Yield rates** (1.2-10 generations per keeper) are planning assumptions, not measured datasets [E5].
- Nothing in this report is locally tested (**T**): sandbox has no provider keys or GPU.

## 8. Sources (fetched/searched 9 Dec 2026 unless noted)

Second-pass official sources (fetched 2026-12-10):
32. OpenAI Help: Sora discontinuation (app 26 Apr 2026, API 24 Sep 2026) https://help.openai.com/en/articles/20001152-what-to-know-about-the-sora-discontinuation ; OpenAI API deprecations https://developers.openai.com/api/docs/deprecations
33. Google AI Studio deprecations https://aistudio.google.com/docs/deprecations ; pricing https://aistudio.google.com/docs/pricing ; models https://aistudio.google.com/docs/models ; Omni https://aistudio.google.com/docs/omni ; Vertex video overview https://docs.cloud.google.com/vertex-ai/generative-ai/docs/video/overview
34. BytePlus ModelArk Seedance 2.5 https://docs.byteplus.com/docs/en/modelark/seedance-2-5.md ; prompt guide https://docs.byteplus.com/en/docs/modelark/seedance-2-5-prompt-guide ; create-task API https://docs.byteplus.com/en/docs/modelark/create-video-generation-task-api
35. Alibaba Cloud Model Studio wan3.0-video https://www.alibabacloud.com/help/en/model-studio/wan3-0-video ; blog https://www.alibabacloud.com/blog/wan3-0-30-second-ai-video-generation-from-any-input_603452 ; HF Wan-AI https://huggingface.co/Wan-AI
36. Runway API pricing https://docs.dev.runwayml.com/guides/pricing/ ; API reference https://docs.dev.runwayml.com/api/
37. Luma https://lumalabs.ai/api ; https://docs.lumalabs.ai/docs/video-generation
38. fal Seedance 2.5 https://fal.ai/models/bytedance/seedance-2.5/us/text-to-video ; Kling wrappers https://docs.aimlapi.com/api-references/video-models/kling-ai/v4-text-to-video.md ; https://picsart.com/api-platform/models/kling-v4/llms.txt ; Kling doc stub https://kling.ai/document-api/api/video/2-1-master/text-to-video.md
39. HF LTX https://huggingface.co/Lightricks/LTX-2.5 ; ComfyUI LTX-2.5 https://docs.comfy.org/tutorials/video/ltx/ltx-2-5 ; HunyuanVideo-1.5 https://huggingface.co/tencent/HunyuanVideo-1.5
40. GPU prices https://www.runpod.io/gpu-cloud/pricing ; https://www.spheron.network/blog/modal-gpu-pricing-2026-per-second-billing/ ; Wan 2.2 VRAM https://dev.to/thurmon_demich/best-gpu-for-wan-22-in-2026-5-picks-ranked-14b-ready-120l
41. Arabic-language search results (Kling Arabic pages, Kolbo hybrid dubbing guide) https://kling.ai/ar/feature/kling-video-3 ; https://kolbo.ai/ar/blog/ai-lipsync-dubbing-arabic

First-pass sources (mixed reliability):
1. Gemini Omni 1.2 Flash docs — https://aistudio.google.com/docs/omni (capabilities, limits, SynthID; truncated at 100k chars)
2. Gemini API video docs (Veo 3.1 Preview shutdown 22 Oct 2026; Genie 4) — https://aistudio.google.com/docs/video (redirect from https://ai.google.dev/gemini-api/docs/video)
3. BytePlus ModelArk Seedance 2.5 tutorial (updated 8 Dec 2026) — https://docs.byteplus.com/en/docs/ModelArk/2607688 (body not retrievable; details via search)
4. fal.ai queue API docs — https://fal.ai/docs/model-apis/model-endpoints/queue
5. fal.ai ByteDance video docs — https://fal.ai/docs/model-api-reference/video-generation-api/bytedance ; Veo 3.1 — https://fal.ai/docs/model-api-reference/video-generation-api/veo3.1
6. Artificial Analysis T2V with-audio leaderboard v2.1 — https://artificialanalysis.ai/video/leaderboard/text-to-video ; methodology https://artificialanalysis.ai/methodology/video
7. Luma Ray3 Modify — https://lumalabs.ai/blog/news/ray3-modify ; API https://lumalabs.ai/api ; TechCrunch 18 Dec 2025 https://techcrunch.com/2025/12/18/luma-releases-a-new-ai-model-that-lets-users-generate-a-video-from-a-start-and-end-frame
8. ComfyUI LTX-2.5 docs — https://docs.comfy.org/tutorials/video/ltx/ltx-2-5 ; Comfy partner nodes https://docs.comfy.org/tutorials/partner-nodes/lightricks/ltx-2-5
9. Runway dev docs (via TechBloat summary) — https://www.techbloat.com/runway-gen-4-5-or-aleph-2-0-best-fit-for-each-video-task.html

Secondary (mixed reliability):
10. WaveSpeed model roundup — https://wavespeed.ai/blog/posts/ai-video-generation-models-2026/
11. VideoGen ranking (Aug 2026) — https://videogen.io/best-ai-video-models
12. TeamDay price table (28 Nov 2026) — https://www.teamday.ai/blog/best-ai-video-models-2026
13. SandBase Kling 4.0 API test (23 Oct 2026) — https://blog.sandbase.ai/kling-4-0-api-guide-2026/
14. Curious Refuge Kling 4.0 vs Seedance 2.5 — https://curiousrefuge.com/blog/kling-vs-seedance
15. Aliteq Seedance prompts (BytePlus guide quoted, updated 7 Nov 2026) — https://aliteq.com/seedance-prompts
16. Rendley Seedance 2.5 prompting — https://rendley.com/blog/how-to-prompt-seedance-2-5
17. dev.to pricing audit (30 Nov 2026) — https://dev.to/watchingyourback1/i-audited-1283-ai-video-pricing-rates-across-53-platforms-heres-the-real-cost-per-usable-clip-e4f
18. TopVidTools yield analysis (503 on fetch; search snippet only) — https://topvidtools.com/ai-video-real-cost-yield-rate/
19. MindStudio short film under $200 — https://www.mindstudio.ai/blog/how-to-make-ai-short-film-under-200-claude-seedance
20. Higgsfield short-film pipeline — https://higgsfield.ai/blog/ai-short-film-pipeline ; Seedance 2.0 breakdowns https://higgsfield.ai/blog/guide-youtube-seedance2.0 ; KRAQ VOID note https://note.com/kraq_void/n/nf04eb9d7ba67
21. Sora shutdown coverage — https://petapixel.com/2026/03/24/openai-kills-sora-and-loses-disneys-1b-investment/ ; https://www.hollywoodreporter.com/business/digital/openai-shutting-down-sora-ai-video-app-1236546187/
22. Seedance 2.0 Hollywood/Disney/MPA — https://techcrunch.com/2026/02/15/hollywood-isnt-happy-about-the-new-seedance-2-0-video-generator/ ; https://www.nbcnews.com/tech/tech-news/seedance-2-bytedance-copyright-infringement-concerns-hollywood-rcna259173
23. Wan 3.0 open-source status — https://videogenapi.com/blog/wan-3-0-release ; https://kenerateai.com/blogs/is-wan-3-0-open-source
24. LTX-2.5 open weights — https://comfyui-wiki.com/en/news/2026-08-11-ltx-2-5-open-weights-release
25. Disclosure rules roundups — https://www.clipspeed.ai/blog/ai-generated-video-disclosure-rules.html ; https://orisu.ai/blog/ai-content-disclosure-for-marketing-teams
26. Arabic/lip-sync tests — https://maxfusion.ai/blog/ai-video-models-lip-sync-2026 ; https://videosprompt.org/blogs/best-ai-video-generator-supports-arabic-complete-comparison-2026
27. Topaz Astra — https://www.videoproc.com/resource/topaz-astra-review.htm ; https://www.adobe.com/products/firefly/partner-models/topaz.html
28. Kling 4.0 price trackers — https://beatapi.io/blog/kling-4-0-api-pricing ; https://aireiter.com/blog/kling-4-0-api-pricing-fal-cost-vs-seedance-vidu
29. Gemini Omni migration guides — https://apidog.com/blog/gemini-omni-1-2-flash-or-veo/ ; https://aiidelist.com/blog/veo-3-1-preview-api-shutdown-omni-flash-migration
30. Runway pricing — https://root.film/runway ; https://aipresso.com/blog/runway-pricing
31. Other model comparison hubs — https://www.gradually.ai/en/ai-video-model-comparison/ ; https://runware.ai/blog/ai-video-model-comparison ; https://www.ngram.com/blog/state-of-generative-ai-video-models-2026

Gaps and honesty notes: (a) no Reddit threads were retrievable — community failure-mode claims here come from blog tests; (b) Arabic text/speech: no independent test found; (c) Midjourney V2 video, Vidu Q3, PixVerse V6, Pika H3 details are thin; (d) Omni Python call syntax not verified verbatim; (e) Kling "elements"/15-reference/4K claims are announced features not all exposed by third-party APIs; (f) Seedance 2.5 official body page not retrievable — dialogue syntax conflicting; (g) many prices from affiliates; re-verify.
