# سجل الادعاءات — Claims Registry

> مولَّد آلياً بواسطة `tools/kb/build_claims.py` من جداول "Key claims" في `research/`. لا تحرره يدوياً — حرّر التقرير وأعد التوليد.
> الوسوم حسب `00-methodology/RESEARCH-METHOD.md`: T مختبر · E1 بحث محكم · E2 مصدر رسمي · E3 بيانات واسعة · E4 إجماع خبراء · E5 رأي مفرد · K غير متحقق. V3 = يُعاد التحقق كل 90 يوماً.

**إجمالي الادعاءات المسجلة: 137**

## 01 — Scriptwriting (27)

| ID | Claim | Value | Evidence | Source |
|---|---|---|---|---|
| C-01-001 | Intro metric: share still watching at 30 s; "OK" floor | >=60% at 30 s; strong >=65% (vidIQ own-channel sample: best video 67.9%, worst 38.1%) | [E5·V3·2026-12] | https://vidiq.com/blog/post/increase-audience-retention-youtube/ |
| C-01-002 | Typical long-form average percentage viewed | ~30% for 6-9 min educational; platform average low-to-mid 20s | [E5·V3·2026-12] | https://vidiq.com/blog/post/increase-audience-retention-youtube/ |
| C-01-003 | Shorts average % viewed (vidIQ trailing 12 mo) | 73.6% (not comparable to long-form) | [E5·V3·2026-12] | https://vidiq.com/blog/post/increase-audience-retention-youtube/ |
| C-01-004 | MrBeast handbook (leaked, secondhand): first minute is critical; example 21M of 60M viewers left in minute 1 | re-engage at ~3 min and ~6 min; avg video 818 s; 1 min 38 s AVD gap = 120M vs 45M views | [E5·V3·2026-12] | https://www.danielscrivner.com/how-to-succeed-in-mrbeast-production-summary/ |
| C-01-005 | Same handbook: "every 3 minutes create a re-engage mechanism"; end abruptly | re-hook <=3 min; do not signal the ending | [E5·V3·2026-12] | https://blog.dailycmo.net/mrbeast-employee-handbook/ |
| C-01-006 | Galloway (via Colin & Samir compilation): confirm the click in first ~7 s; add a new hook by 15-30 s | 7 s / 15-30 s | [E5·V3·2026-12] | https://thetranscriptdesk.substack.com/p/the-youtube-playbook-in-37-minutes |
| C-01-007 | Galloway: first minute of 10-min video deserves 20-30% of production attention; write 30-40 title variants | 20-30% / 30-40 titles | [E5·V3·2026-12] | https://thetranscriptdesk.substack.com/p/the-new-rules-of-youtube-2025-edited |
| C-01-008 | Pace "new problems" not edits; connect beats with "but/therefore" (Colin & Samir citing South Park writers) | but/therefore chain | [E4·V1] (converges: Olson ABT, SciAm, AAAS, Colin & Samir) | https://www.scientificamerican.com/blog/observations/how-the-word-but-could-save-the-world/ |
| C-01-009 | Kallaway hook = Context Lean -> Scroll-stop interjection ("but") -> Contrarian snapback; ~4 s window shorts; 2-4 lines | 3 steps, 4 s | [E5·V3·2026-12] | https://sozai.app/transcript/create-hooks-better-than-99-percent-people/index.md |
| C-01-010 | Four hook failure modes: delay, confusion, irrelevance, disinterest; ~6th-grade wording | fix list | [E5·V3·2026-12] | https://sozai.app/transcript/create-hooks-better-than-99-percent-people/index.md |
| C-01-011 | Veritasium: show the misconception first, let viewer be wrong, then dismantle | misconception-first | [E5·V1] | https://www.scientificamerican.com/article/how-youtube-star-derek-muller-of-veritasium-is-challenging-scientific/ |
| C-01-012 | Kurzgesagt: sourcesheet per video, ~a dozen script drafts, narration sets animation timing, ~1,200 h/video | process | [E2·V2·2026-12] (process page); 1,200 h = [E5] | https://kurzgesagt.org/youtube/ |
| C-01-013 | English VO pace by style | calm doc 125-145; explainer 150-165; energetic/ads 165-185 WPM | [E5·V2·2026-12] (sources disagree +-10) | https://typecast.ai/learn/words-per-minute-voice-over-script-length/ |
| C-01-014 | Measured TTS: 57 words ran 21.2 s at 1.0x (~161 WPM incl. silence) and 31.5 s at 0.8x (~109 WPM); speed slider not exactly inverse | measure exported audio | [E5·V3·2026-12] | https://typecast.ai/learn/words-per-minute-voice-over-script-length/ |
| C-01-015 | Long-form word budget at ~150 WPM: 5 min = 750 words, 10 min = 1,500; shorts 120-200 words | budgets | [E5·V2·2026-12] | https://studiobinder.com/blog/script-writing-on-youtube |
| C-01-016 | Arabic baseline for synthetic MSA: ~4.5 syllables/s; WPM is a poor unit for Arabic | use syllables/s, calibrate per voice | [E1·V2] (Interspeech 2021; numbers from abstract/snippet, PDF unreadable via fetch) | https://faculty.ksu.edu.sa/sites/default/files/aldholmi_etal21_interspeech.pdf |
| C-01-017 | Arabic TTS (Sestek/Knovvu vendor docs): engine auto-diacritizes by default; defaults to MSA; do not mix dialects in one sentence; avoid over-diacritizing; write long numbers in words or group + 200-300 ms breaks | rules | [E2·V3·2026-12] (provider docs) | https://docs.sestek.com/docs/arabic-voices-best-practices |
| C-01-018 | Microsoft: diacritic-prediction model cut word-level pronunciation errors by 78%; applied to Ar-SA and Ar-EG neural voices | 78% | [E2·V3·2026-12] (vendor self-report) | https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/azure-ai-voices-in-arabic-improved-pronunciation/4360306 |
| C-01-019 | ElevenLabs: write numbers/dates/symbols out in words; `apply_text_normalization` on/off/auto adds latency; set `language_code` for short/ambiguous text | rules | [E2·V3·2026-12] | https://elevenlabs.io/docs/help-center/product/core-capabilities/text-to-speech/why-are-numbers-dates-symbols-and-acronyms-not-properly-pronounced-or-spoken-in-the-correct-language |
| C-01-020 | Habibi benchmark (preprint): diacritics not required; on Saudi subset ElevenLabs v3 alpha had higher subjective dialect score (DMOS 3.70 vs 3.58) while open model had lower WER-O (16.87 vs 18.94); on UAE open model better on WER | test per dialect | [E5·V3·2026-12] (preprint, authors' own model) | https://arxiv.org/html/2601.13802v2 |
| C-01-021 | Al Daheeh: ~50-100 people on team, 10-15 write each script; presenter wrote everything in year 1, now writes every 6-12 months; dictation cut recording ~4 h -> ~2 h | team writing room | [E5·V2·2026-12] (single interview via news site) | https://www.e3lam.com/708581/ |
| C-01-022 | Al Daheeh style (book review): short scripted segments, clear linear narration, MSA narration mixed with colloquial Egyptian dialogue, wordplay titles, "the treasure is in the sources" | register = mixed | [E5·V2·2026-12] | https://www.shorouknews.com/news/view.aspx?cdate=26112021&id=ed5a2a0e-ec5e-416c-a1e9-648e37dabb40 |
| C-01-023 | Arabic documentary VO rules (Al Jazeera Institute): enrich the image, don't describe it; avoid padding; shorten sentences; do not reveal the conclusion early in investigations; vary breath/intensity | rules | [E2·V1] (institutional training article) | https://institute.aljazeera.net/ar/ajr/article/449 |
| C-01-024 | AI-prose markers: "delve/resonate/navigate/meticulous", repeated sentence structures, "isn't just X, it's Y", no contractions/slang; em dash is a weak/contested signal; some markers fading as people avoid them | use clusters, not single words | [E1·V3·2026-12] (Juzek & Ward, Yakura via Reuters Institute) | https://reutersinstitute.politics.ox.ac.uk/news/how-ai-generated-prose-diverges-human-writing-and-why-it-matters |
| C-01-025 | UGC ad: hook 2-3 s, total <20 s / ~60 words (one guide); 30-s variant: hook 3 s, problem 5 s, solution+proof 10 s, CTA 2 s, 60-75 words | timings | [E5·V3·2026-12] | https://runneth.com/blog/how-to-write-ugc-ad-scripts |
| C-01-026 | Dan Harmon Story Circle: You, Need, Go, Search, Find, Take, Return, Change; bottom half starts at Go | 8 steps | [E4·V1] | https://studiobinder.com/blog/dan-harmon-story-circle |
| C-01-027 | Lint script `ailint.py` (banned phrases, long sentences, em-dash density, uniform rhythm) runs and flags planted tells | works on sample | [T·V2·python3.x/PyYAML6.0.3] | Section 16 (this file) |

## 02 — Directing & cinematography (0)

_لا يوجد جدول Key claims بعد في هذا التقرير._

## 03 — Editing & montage (0)

_لا يوجد جدول Key claims بعد في هذا التقرير._

## 04 — 2D motion styles (0)

_لا يوجد جدول Key claims بعد في هذا التقرير._

## 05 — Animation principles & motion math (0)

_لا يوجد جدول Key claims بعد في هذا التقرير._

## 06 — Sound, music, VO (0)

_لا يوجد جدول Key claims بعد في هذا التقرير._

## 07 — AI video generation (29)

| ID | Claim | Value | Evidence | Source |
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
| C-07-013 | Seedance dialogue syntax: `{}` dialogue, `()` music, `<>` SFX, `【】` subtitles; name language before non-Chinese dialogue; native audio languages include **Arabic** (vendor claim, quality untested) | syntax | [E2·V3·2026-12] | https://docs.byteplus.com/en/docs/modelark/seedance-2-5-prompt-guide |
| C-07-014 | Wan 3.0 model id `wan3.0-video`; 480/720/1080P; <=30 s; text/image/video/audio/document inputs; $0.05/$0.10/$0.20 per s (Singapore intl), $0.0413/$0.0825/$0.165 other regions; billable = input + output seconds; 300 RPM | as stated | [E2·V3·2026-12] | https://www.alibabacloud.com/help/en/model-studio/wan3-0-video |
| C-07-015 | Wan 3.0 announced 13 Aug 2026; Alibaba admits audio texture and on-screen text still need work; no open-weight statement | text | [E2·V3·2026-12] | https://www.alibabacloud.com/blog/wan3-0-30-second-ai-video-generation-from-any-input_603452 |
| C-07-016 | Wan-AI HF org shows Wan2.2 family (incl. Animate-2 14B, Aug 2026) as open; no Wan 2.5/2.6/2.7/3.0 visible in the 10 of 27 repos rendered | open status | [E5·V3·2026-12] | https://huggingface.co/Wan-AI |
| C-07-017 | Kling v4: 3-30 s, 720p/1080p, ratios 16:9/9:16/1:1/21:9; `kling-v4-flash` 3-20 s 720p; `multi_prompt` per-shot (<=512 chars each) exists on AIMLAPI wrapper; official kling.ai doc page for v4 not retrievable | as stated | [E5·V3·2026-12] | https://docs.aimlapi.com/api-references/video-models/kling-ai/v4-text-to-video.md https://picsart.com/api-platform/models/kling-v4/llms.txt |
| C-07-018 | Kling official API: `POST /v1/videos/text2video`, `model_name` field; v2.1-master retired 15 Sep 2026 | endpoint | [E2·V3·2026-12] | https://kling.ai/document-api/api/video/2-1-master/text-to-video.md |
| C-07-019 | Kling 4.0 dialogue language list (zh, en, ja, ko, es, pt, de, fr, hi...) does not name Arabic | gap | [E5·V3·2026-12] | https://kling.ai/ar/feature/kling-video-3 |
| C-07-020 | Runway API credits $0.01; gen4.5 12 cr/s; aleph2 28 cr/s (56 min); gen4_turbo 5; veo3.1 40 (audio)/20; veo3.1_fast 15/10; Seedance 2.0 720p 30; Kling 3.0 Std 9/13 | per s | [E2·V3·2026-12] | https://docs.dev.runwayml.com/guides/pricing/ |
| C-07-021 | Runway API is a multi-model gateway: `POST /v1/image_to_video`, `/v1/text_to_video`; model ids include `gen4.5`, `veo3.1`, `kling3.0_pro`, `seedance2`, `seedance2_5`, `hailuo3`, `wan3`, `gemini_omni_flash_1.2`; poll `GET /v1/tasks/{id}` >=5 s; outputs expire 24-48 h; header `X-Runway-Version: 2024-11-06` | as stated | [E2·V3·2026-12] | https://docs.dev.runwayml.com/api/ |
| C-07-022 | Luma `ray-3.2`, `ray-3.2+hdr`; 1080p native; 16 keyframes; edit/reframe; credits T2V/I2V 5 s: 20/50/100/400 at 360/540/720/1080p; HDR x2, HDR+EXR x3; Scale plan min 4 units, no-train guarantee | as stated | [E2·V3·2026-12] | https://lumalabs.ai/api |
| C-07-023 | fal Seedance 2.5 endpoints `bytedance/seedance-2.5/us/{text-to-video,image-to-video,reference-to-video}`, `bytedance/seedance-2.5/draft/complete`; ~$0.22/0.47/1.16/1.84 per s at 480p/720p/1080p/4K (token-billed) | fal list | [E2·V3·2026-12] | https://fal.ai/models/bytedance/seedance-2.5/us/text-to-video |
| C-07-024 | fal queue API: statuses IN_QUEUE/IN_PROGRESS/COMPLETED, webhooks, retries up to 10, results expire | as stated | [E2·V3·2026-12] | https://fal.ai/docs/model-apis/model-endpoints/queue |
| C-07-025 | LTX-2.5: 22B DiT, gated HF repo, LTX-2.x Community License (free commercial <$10M revenue), Gemma 4 12B text encoder, frames%8==1, 24 fps, audio+video, 4K via x2 latent upscaler | as stated | [E2·V3·2026-12] | https://huggingface.co/Lightricks/LTX-2.5 https://docs.comfy.org/tutorials/video/ltx/ltx-2-5 |
| C-07-026 | HunyuanVideo-1.5: 8.3B, min 14 GB VRAM with offload, 480p/720p (+SR to 1080p), 121 frames default, tencent-hunyuan-community licence, ComfyUI support | as stated | [E2·V3·2026-12] | https://huggingface.co/tencent/HunyuanVideo-1.5 |
| C-07-027 | AA with-audio T2V board (v2.1, 9 Dec 2026): top ~12 within ~35 Elo; Wan 3.0 1172, MiniMax H3 1163, Seedance 2.5 1151, Omni Flash 1.2 1150, Kling 4.0 1143 | Elo | [E2·V3·2026-12] | https://artificialanalysis.ai/video/leaderboard/text-to-video |
| C-07-028 | Real-world yield ~3 generations/keeper (1.2-10 by shot type) | planning | [E5·V3·2026-12] | https://dev.to/watchingyourback1/i-audited-1283-ai-video-pricing-rates-across-53-platforms-heres-the-real-cost-per-usable-clip-e4f |
| C-07-029 | No independent Arabic text-in-frame or Arabic lip-sync test found (EN + AR searches) | gap | [E5·V3·2026-12] | searches 9-10 Dec 2026 |

## 08 — AI image generation (0)

_لا يوجد جدول Key claims بعد في هذا التقرير._

## 09 — Code-driven video (0)

_لا يوجد جدول Key claims بعد في هذا التقرير._

## 10 — Blender pipeline (0)

_لا يوجد جدول Key claims بعد في هذا التقرير._

## 11 — Hybrid 3D→AI (28)

| ID | Claim | Value | Evidence | Source |
|---|---|---|---|---|
| C-11-001 | fal Wan 2.2 VACE Fun A14B depth price | $0.05/$0.075/$0.10 per video second at 480p/580p/720p, billed at 16 fps | [E2·V3·2026-12] | https://fal.ai/models/fal-ai/wan-22-vace-fun-a14b/depth/llms.txt |
| C-11-002 | fal VACE Fun defaults | 81 frames (17-241), 16 fps, 30 steps, guidance 5, shift 5, sampler unipc, preprocess false | [E2·V3·2026-12] | https://fal.ai/models/fal-ai/wan-22-vace-fun-a14b/depth/llms.txt |
| C-11-003 | fal Wan 2.2 Fun Control price | $0.10 per video second at 16 fps; `preprocess_type` depth/pose | [E2·V3·2026-12] | https://fal.ai/models/fal-ai/wan-fun-control/llms.txt |
| C-11-004 | Wan VACE native window | 832x480, 16 fps, 81 frames, dims divisible by 16 | [E5·V3] | https://dev.to/neeraj_sharma_757fbb49aa7/make-ai-video-follow-your-camera-a-tested-blender-script-for-depth-guided-video-models-5890 |
| C-11-005 | Depth convention for control videos | near=white, far=black, constant NEAR/FAR (e.g. 0.5/30 m), black world | [E5·V3] | https://dev.to/neeraj_sharma_757fbb49aa7/make-ai-video-follow-your-camera-a-tested-blender-script-for-depth-guided-video-models-5890 |
| C-11-006 | Blender Standard transform is not linear | emission 0.5 -> 187/255 (Standard) vs 127/255 (Raw) in 8-bit PNG | [T·V2·bpy5.3.1] | tools/blender/ai_passes.py (test vt.py) |
| C-11-007 | Blender 5.3.1 compositor API | `scene.node_tree` absent; use `compositing_node_group` or avoid via material_override | [T·V2·bpy5.3.1] | local test |
| C-11-008 | Blender 5.3.1 engine ids / actions | only BLENDER_EEVEE; `action.fcurves` removed; `use_nodes` deprecated (6.0) | [T·V2·bpy5.3.1] | local test |
| C-11-009 | Freestyle in 5.3.1 | new lineset has `linestyle=None`; must create one; works with Cycles | [T·V2·bpy5.3.1] | local test |
| C-11-010 | Camera export correctness | K@w2c_opencv reprojects to world_to_camera_view within 0.01 px | [T·V2·bpy5.3.1] | local test (chk.py) |
| C-11-011 | WanVideoWrapper Fun-camera pose format | RealEstate10K-style: idx, fx fy cx cy (normalised), 3x4 w2c; first frame becomes origin; frames 1 mod 4 | [E2·V3·2026-12] | https://huggingface.co/aliensmn/ComfyUI-WanVideoWrapper/blob/main/fun_camera/nodes.py |
| C-11-012 | ReCamMaster camera input | 10 presets via --cam_type; 81 frames; 832x480 training; schema of camera_extrinsics.json undocumented | [E2·V3·2026-12] | https://github.com/KwaiVGI/ReCamMaster |
| C-11-013 | Uni3C camera input | parametric d_r/d_theta/d_phi/offsets/focal_length, traj_type custom/free/swing/orbit; no pose-file format documented | [E2·V3·2026-12] | https://github.com/alibaba-damo-academy/Uni3C |
| C-11-014 | Claude+Higgsfield+Wan VACE demo cost | ~$4 total (6 tests x $0.20, $2.40 full, $0.40 splice) for a 30 s shot | [E5·V3] | https://github.com/az9713/claude-higgsfield-blender-demo |
| C-11-015 | Seedance 2.0 vs 2.5 realism on identical blockout | 4/10 vs 8/10 (asset analyser score); 2.0 kept faceted low-poly look | [E5·V3] | https://www.scenario.com/explorations/previs-to-picture/ |
| C-11-016 | Seedance layout/camera fidelity | 9-9.5/10 across sampled frames; returned 361 frames for 360 requested | [E5·V3] | https://www.scenario.com/explorations/previs-to-picture/ |
| C-11-017 | Scenario previs-to-picture cost | 4,198 credits total, 2,042 for the Seedance 2.5 15 s 1080p pass | [E5·V3] | https://www.scenario.com/explorations/previs-to-picture/ |
| C-11-018 | The Beacon (7-min film) budget/time | ~7 days, ~$300-400 own spend, 53 blockouts, 720p Seedance 2.5, hero face needed fixes | [E5·V3] | https://news.hamidun.com/en/news/16515/a-seven-minute-ai-film-in-7-days-for-300-400-blender-blockou |
| C-11-019 | Runway Aleph pricing | v1: 15 credits/s, 5 s max; aleph2 API: 28 credits/s, 56 min, ~$0.01/credit | [E2·V3·2026-12] | https://docs.dev.runwayml.com/guides/pricing/ |
| C-11-020 | Aleph 2 max length | 30 s / 1080p (third-party only) | [E5·V3] | https://www.atlascloud.ai/blog/tips/runway-aleph |
| C-11-021 | Kling 3.0 Motion Control limits | reference video 3-10 s (orientation=image) or 3-30 s (orientation=video) | [E2·V3·2026-12] | https://docs.comfy.org/built-in-nodes/KlingMotionControl |
| C-11-022 | Wan 2.2 Animate windows | 77-frame windows chained 77+76; verified to 4 windows (305 frames) by one author | [E5·V3] | https://gist.github.com/yangdafish/36bbe0d3277cd66875eee1b2215ee95b |
| C-11-023 | LTX IC-LoRA usage | one control mode at a time (VRAM); strength 1.0 start; depth/pose/canny/union for LTX-2/2.3 | [E2·V3·2026-12] | https://docs.ltx.video/open-source-model/usage-guides/ic-lo-ra |
| C-11-024 | Wan VACE VRAM | 1.3B runs on 6 GB laptop GPU; 14B/video ~24 GB or cloud | [E5·V3] | https://flick.art/blog/blender-ai-filmmaking |
| C-11-025 | Blender 5.3 native Gaussian splats | PLY/SPZ/USD import; Workbench/EEVEE/Cycles; no export; colour handling incomplete | [E5·V3] | https://digitalproduction.com/2026/09/22/blender-5-3-brings-gaussian-splats-home/ |
| C-11-026 | Asteria hybrid pipeline | 3D-tracked animatics + CGI renders condition custom LoRAs; logos re-comped from clean 3D renders | [E5·V3] | https://www.topazlabs.com/news/asteria-is-building-the-future-of-filmmaking-with-hybrid-ai-workflows-and-topaz-video |
| C-11-027 | Marey pose transfer price | $2.00 per request, human performances only | [E5·V3] | https://fal.ai/models/moonvalley/marey/pose-transfer |
| C-11-028 | Over-detailed blockouts hurt | rough shapes usually enough; CG look leaks; blockout does not fix identity | [E4·V3] | https://flick.art/blog/blender-ai-filmmaking https://www.mixar.app/blog/blender-blockout-to-video |

## 12 — 2D cartoon consistency (28)

| ID | Claim | Value | Evidence | Source |
|---|---|---|---|---|
| C-12-001 | Sora consumer app discontinued | web/app off 2026-04-26; announced 2026-03-24 | [E2·V3·2026-12] | https://help.openai.com/en/articles/20001152 https://www.engadget.com/ai/openai-is-shutting-down-its-sora-video-generation-app-211023358.html |
| C-12-002 | Sora API (Videos API, sora-2, sora-2-pro) shut down | 2026-09-24; no 1:1 replacement | [E2·V3·2026-12] (Help Center via search; secondary blogs agree) | https://help.openai.com/en/articles/20001152 |
| C-12-003 | Rhubarb 1.14.0 runs on Linux CLI and emits JSON `mouthCues[{start,end,value}]`, 0.01 s resolution | works; 5 s audio ≈ 9.7 s wall (pocketSphinx) | [T·V2·rhubarb1.14.0] | https://github.com/DanielSWolf/rhubarb-lip-sync/releases |
| C-12-004 | Rhubarb `--recognizer phonetic` produces valid viseme timelines for Arabic speech | works on Piper ar_JO TTS; accuracy per phoneme not measured | [T·V2·rhubarb1.14.0] (works) / [E5·V3] (quality) | local test, `tools/animation/lipsync.py` |
| C-12-005 | Rhubarb pocketSphinx is English-only; use phonetic otherwise | README statement | [E2·V2·2026-12] | https://github.com/DanielSWolf/rhubarb-lip-sync |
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
| C-12-023 | Blender 5.x Grease Pencil: motion blur, Pen tool, corner types (5.0); 5.1 changes to fills break some GN Set-Material setups | release notes | [E2·V3·2026-12] | https://developer.blender.org/docs/release_notes/5.0/grease_pencil/ |
| C-12-024 | Wan 2.2 LoRA practice: use low-noise (or 2.1) LoRAs, apply to both experts; FLF2V native in ComfyUI | community guidance | [E5·V3] | https://comfyui-wiki.com/en/tutorial/advanced/video/wan2.2/wan2-2 |
| C-12-025 | Netflix "The Dog & The Boy" (Feb 2023) used image generation for backgrounds of all cuts | official tweet quoted | [E2·V1·2026-12] | https://fortune.com/2023/02/02/netflix-japan-ai-anime-backlash-labor-shortage/ |
| C-12-026 | Critterz: AGC world sales; ~$30M; missed Cannes 2026; Q1 2027 discussed, unconfirmed | trade press + blogs | [E5·V3] | https://variety.com/2026/film/global/critterz-agc-1236736009/ |
| C-12-027 | Guilty Gear Xrd: hand-controlled cel shading, keyframe-only sprite-like animation, 400–600 bones/char | Japanese trade reports | [E5·V2] | https://game.watch.impress.co.jp/docs/news/20150307_691725.html |
| C-12-028 | Reference-edit + part-separation + code rig is the lowest-risk path for on-model dialogue animation | design conclusion | [E5·V3] (inference) | this document |

## 13 — Attention, retention, platforms (0)

_لا يوجد جدول Key claims بعد في هذا التقرير._

## 14 — Color, typography, Arabic (0)

_لا يوجد جدول Key claims بعد في هذا التقرير._

## 15 — Pipeline, QA, agents (0)

_لا يوجد جدول Key claims بعد في هذا التقرير._

## 16 — Genres & formats (0)

_لا يوجد جدول Key claims بعد في هذا التقرير._

## 17 — 3D/CGI styles (25)

| ID | Claim | Value | Evidence | Source |
|---|---|---|---|---|
| C-17-001 | EEVEE engine id in Blender 5.x | `BLENDER_EEVEE` only (old `_NEXT` removed) | [T·V2·bpy5.3.1] [E2·V2·2026-12] | https://developer.blender.org/docs/release_notes/5.0/eevee/ |
| C-17-002 | Principled BSDF socket names (4.x/5.x) | Subsurface/Transmission/Coat/Sheen Weight, Emission Color, Thin Film Thickness/IOR present | [T·V2·bpy5.3.1] | local test |
| C-17-003 | AgX look name | 'AgX - Punchy' settable | [T·V2·bpy5.3.1] | local test |
| C-17-004 | Sky type enum | SINGLE_SCATTERING, MULTIPLE_SCATTERING, PREETHAM, HOSEK_WILKIE (Nishita gone) | [T·V2·bpy5.3.1] | local test |
| C-17-005 | Compositor API 5.x | `scene.compositing_node_group`, no Composite node, Glare via sockets | [T·V2·bpy5.3.1] | local test |
| C-17-006 | Layered actions | fcurves via `anim_utils.action_get_channelbag_for_slot` | [T·V2·bpy5.3.1] | local test |
| C-17-007 | Blender 5.0 release date and features | 2025-11-18; AgX HDR, ACES 1.3/2.0, Rec.2100 PQ/HLG, null-scattering volumes, Sky multi-scatter | [E2·V2·2026-12] | https://developer.blender.org/docs/release_notes/5.0/rendering/ |
| C-17-008 | Cycles+OIDN with albedo/normal at 128-256 samples is adequate for most styles; 512-1024 for glass/liquid | samples | [E4·V2] | practitioner consensus (not re-fetched) |
| C-17-009 | Bevel width for hard goods | 0.3-1% of object size, 2-3+ segments, harden normals | [E4·V2] | practitioner |
| C-17-010 | Product light ratio key:fill | 3:1-8:1; rim 1-2 stops above key on dark bg | [E4·V2] | practitioner |
| C-17-011 | Hero camera for products | 85-135 mm, f/5.6 | [E4·V2] | practitioner |
| C-17-012 | Archviz camera | 18-24 mm + shift Y 0.1-0.2, height 1.2-1.6 m | [E4·V2] | practitioner |
| C-17-013 | Motion blur shutter | 0.5 (180 deg); stepped/stop-motion styles none | [E4·V1] | cinematography convention |
| C-17-014 | Isometric ortho camera | rotation X 54.736, Z 45 | [E4·V1] | geometry (true isometric) |
| C-17-015 | Water IOR / skin SSS radius ratio | 1.333 / (1.0,0.35,0.2) scaled to meters | [E4·V1] / [E5·V2] | physics / practitioner |
| C-17-016 | Clay look params | Rough 0.55-0.7, SSS 0.15-0.3, stepped on twos, noise jitter | [E5·V2] | https://blenderartists.org/t/clay-material-tips/1524904 |
| C-17-017 | Pastel 3D: tinted (not gray) shadows, Rough 0.35-0.5, SSS 0.1, EEVEE sufficient | values | [E5·V2] | practitioner |
| C-17-018 | Chrome needs designed environment (strip HDRI), else reads gray | rule | [E4·V1] | practitioner/physics |
| C-17-019 | Three.js MeshPhysicalMaterial supports iridescence, transmission, dispersion; AgX tonemapping r160+ | features | [K·V2] | three.js docs (not fetched) |
| C-17-020 | FOOH requires tracking+shadow catcher+plate-matched grain; vendor claim ~1,872 FOOH videos in 2025, median ~184k views | count | [E5·V3] (vendor) | https://www.fooh.com/blog/fooh-guide |
| C-17-021 | FOOH saturation risk (industry exec warnings) | qualitative | [E5·V3] | https://www.contentgrip.com/rise-of-fake-ooh-ads/ |
| C-17-022 | Agent feasibility ranking (pastel > loops > type > data > iso/low-poly > HUD > space/neon > clay > chrome > product > ... > character) | ordinal | [E5·V2] (author judgment) | this report s4.2 |
| C-17-023 | Render time estimates (10 s 1080p) | see s4.3 | [E5·V2] | estimates; one 480x270 24-sample CPU frame took ~7 s [T·V2·bpy5.3.1] |
| C-17-024 | Liquid Glass UI 3D trend 2025-26 | qualitative | [K·V3] | not verified |
| C-17-025 | AI video good at liquid macro/neon/landscape plates; weak at logos/loops/text | qualitative | [E5·V3] | not verified this cycle |
