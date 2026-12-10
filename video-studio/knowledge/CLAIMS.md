# سجل الادعاءات — Claims Registry

> مولَّد آلياً بواسطة `tools/kb/build_claims.py` من جداول "Key claims" في `research/`. لا تحرره يدوياً — حرّر التقرير وأعد التوليد.
> الوسوم حسب `00-methodology/RESEARCH-METHOD.md`: T مختبر · E1 بحث محكم · E2 مصدر رسمي · E3 بيانات واسعة · E4 إجماع خبراء · E5 رأي مفرد · K غير متحقق. V3 = يُعاد التحقق كل 90 يوماً.

**إجمالي الادعاءات المسجلة: 327**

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

## 02 — Directing & cinematography (43)

| ID | Claim | Value | Evidence | Source |
|---|---|---|---|---|
| C-02-001 | Horizontal FOV, 36 mm sensor, 24 mm lens | 73.7 deg (computed 2*atan(36/(2f))) | [T·V1·python3] | computed, scratchpad fov.py; formula standard |
| C-02-002 | Horizontal FOV, 36 mm sensor, 35 mm lens | 54.4 deg | [T·V1·python3] | computed |
| C-02-003 | Horizontal FOV, 36 mm sensor, 50 mm lens | 39.6 deg | [T·V1·python3] | computed |
| C-02-004 | Horizontal FOV, 36 mm sensor, 85 mm lens | 23.9 deg (135 mm = 15.2 deg, 14 mm = 104.3 deg) | [T·V1·python3] | computed |
| C-02-005 | Vertical FOV on 16:9 crop of 36 mm sensor (24/35/50/85 mm) | 45.7 / 32.3 / 22.9 / 13.6 deg | [T·V1·python3] | computed |
| C-02-006 | Blender camera `sensor_width` default | 36 mm; `sensor_fit` AUTO/HORIZONTAL/VERTICAL; `dof_distance` = focus distance | [E2·V2·2026-12] | https://docs.blender.org/api/5.3/bpy.types.Camera.html |
| C-02-007 | Blender f-stop property path used in this repo | `camera.data.dof.aperture_fstop` (not executed; bpy not installed in this container) | [E5·V2] | /home/user/genius000-king/video-studio/tools/blender/studio_bpy.py:451 |
| C-02-008 | 180 deg shutter exposure at 24 fps | 1/48 s (=1/(2*fps)) | [T·V1·python3] | https://developers.openai.com/cookbook/examples/sora/sora2_prompting_guide |
| C-02-009 | Lighting ratio to stops (fill = 1) | 1 stop = 2:1, 2 = 4:1, 3 = 8:1; 1:1 flat; 4:1 dramatic; 8:1 noir/horror | [E4·V1·2026-12] | https://www.studiobinder.com/blog/lighting-ratios/ https://nofilmschool.com/2017/05/understanding-lighting-ratios-what-are-they-and-why-do-they-matter https://cloud.wikis.utexas.edu/wiki/spaces/rtf318/pages/80022816 |
| C-02-010 | ASC ratio formula is (key+fill):fill with fill = 1 | e.g. key f/8, fill f/4 = 4:1 | [E5·V1] | https://www.studiobinder.com/blog/lighting-ratios/ |
| C-02-011 | Hollywood mean shot length trend, 160 films 1935-2010 | ~10 s in 1930s-40s to under 4 s after 2000; linear r = -.75 | [E1·V1] | https://pmc.ncbi.nlm.nih.gov/articles/PMC3485803 |
| C-02-012 | Extreme ASL values in that sample | longest 26.2 s (The Seven Year Itch 1955), shortest 2.2 s (Rocky IV 1985) | [E1·V1] | https://pmc.ncbi.nlm.nih.gov/articles/PMC3485803 |
| C-02-013 | Decline in shot length reliable in all five genres (action, adventure, animation, comedy, drama), r < -.55; PMC text gives no genre means | no per-genre ASL available from this source | [E1·V1] | https://pmc.ncbi.nlm.nih.gov/articles/PMC3485803 |
| C-02-014 | Shot-duration series approaches 1/f (fractal) pattern after ~1960; action closest to 1/f, then adventure, animation, comedy, drama | qualitative | [E1·V1] | https://pmc.ncbi.nlm.nih.gov/articles/PMC5849648 https://www.psychologicalscience.org/observer/the-science-of-hollywood-blockbusters-2 |
| C-02-015 | Extreme-fast example: Quantum of Solace ASL | 1.7 s | [E5·V1] | https://cinemetrics.uchicago.edu/article/616e7ecc-7915-4768-b84d-7dec79aa77c2 |
| C-02-016 | Salt caveat: ASL hides spread (same mean, different distribution); ASL = runtime / shots; Ace Ventura ASL 4.7 s, median 2.7 s | use median + distribution | [E5·V1] | https://cinemetrics.uchicago.edu/article/5dcb488e-0f5c-4a5c-824b-a052518861ba |
| C-02-017 | Murch rule of six weights | emotion 51, story 23, rhythm 10, eye-trace 7, 2D plane 5, 3D space 4 (%) | [E4·V1] | https://studiobinder.com/blog/walter-murch-rule-of-six https://nofilmschool.com/2016/11/6-rules-good-cutting-according-oscar-winning-editor-walter-murch https://cloud.wikis.utexas.edu/wiki/spaces/rtf318/pages/80022510/Murch+s+Rule+of+Six |
| C-02-018 | Shot size body cutoffs | MWS knees up, cowboy mid-thigh, MS waist, MCU chest, CU face | [E4·V1] | https://www.studiobinder.com/blog/ultimate-guide-to-camera-shots/ https://runway.com/resources/ai-camera-prompts |
| C-02-019 | Focal-length category boundaries disagree between StudioBinder pages | wide 23-35 (also 14-35), standard 35-55 (also 35-70), telephoto >70 | [E5·V1] | https://www.studiobinder.com/blog/focal-length-camera-lenses-explained/ |
| C-02-020 | Long lens compresses space and flattens faces; wide lens exaggerates approach speed and reduces perceived shake | qualitative | [E4·V1] | https://www.studiobinder.com/blog/focal-length-camera-lenses-explained/ https://docs.cloud.google.com/vertex-ai/generative-ai/docs/video/video-gen-prompt-guide |
| C-02-021 | Camera-move meanings (push-in tension/intimacy; pull-out isolation/reveal; tilt scale/awe; whip pan energy; arc dynamism; handheld raw) | qualitative | [E4·V1] | https://www.studiobinder.com/blog/different-types-of-camera-movements-in-film/ |
| C-02-022 | Sora 2 API durations and sizes | seconds "4","8","12","16","20" (default 4); sora-2: 720x1280/1280x720; sora-2-pro adds 1792x1024, 1080x1920, 1920x1080 | [E2·V3·2026-12] | https://developers.openai.com/cookbook/examples/sora/sora2_prompting_guide |
| C-02-023 | Sora 2: one clear camera move per shot; one camera setup + one action + one lighting recipe per shot block; shorter clips followed more reliably; timecoded shots allowed | rule | [E2·V3·2026-12] | same |
| C-02-024 | Veo 3.1 clip lengths and formula | 4/6/8 s; 720p/1080p; 16:9 or 9:16; [Cinematography]+[Subject]+[Action]+[Context]+[Style&Ambiance]; audio via `SFX:` and `Ambient noise:`; dialogue in quotes; timestamp prompts `[00:00-00:02]` | [E2·V3·2026-12] | https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-veo-3-1 |
| C-02-025 | Veo/Vertex: audio in separate sentences; avoid "no X", describe wanted instead / use negative-prompt field | rule | [E2·V3·2026-12] | https://docs.cloud.google.com/vertex-ai/generative-ai/docs/video/video-gen-prompt-guide |
| C-02-026 | Kling official formula and limits | Subject + Subject Movement + Scene + (Camera Language + Lighting + Atmosphere); 5 or 10 s; 16:9, 9:16, 1:1; keep visuals simple; numbers handled poorly | [E2·V3·2026-12] | https://kling.ai/quickstart/text-to-video-prompt-guide |
| C-02-027 | Kling 3.0 (third-party doc): up to 6 shots per output, up to 15 s, label shots, consistent character labels, I2V prompt describes only change | rule | [E5·V3·2026-12] | https://blog.fal.ai/kling-3-0-prompting-guide |
| C-02-028 | Seedance 2.0 grammar (third-party): 8 ordered elements; Shot 1/2/3 labels; one movement type per shot; constraints last; 15 s max (2.5: 30 s); 21:9 to 9:16; 480-1080p | rule | [E5·V3·2026-12] | https://runway.com/resources/seedance-2-0-prompt-guide |
| C-02-029 | Luma Ray-2 API | models ray-2 / ray-flash-2; 540p-4k; "5s" examples; camera via language ("camera orbit left"); keyframes frame0/frame1; camera_motion list endpoint | [E2·V3·2026-12] | https://docs.lumalabs.ai/docs/video-generation |
| C-02-030 | Runway: pair every move with speed word or timing ("slow dolly push-in over 4 seconds"); no default speed; order = size, angle, move, subject, lens, light | rule | [E2·V3·2026-12] | https://runway.com/resources/ai-camera-prompts |
| C-02-031 | TikTok 9:16 safe margins (1080x1920) | top 108, bottom 320, left 60, right 120 px | [E5·V3·2026-12] | https://www.ignitesocialmedia.com/content-creation/what-are-the-safe-zones-for-tiktoks-and-instagram-reels/ |
| C-02-032 | Reels safe area | 1010x1280 px; top 220, bottom 420 px; cross-platform "universal" ~900x1400 | [E5·V3·2026-12] | same; WebSearch results (Syllaby, Tella, bundle.social) |
| C-02-033 | Vertical microdrama practice | 9:16 1080x1920; ep 60-120 s (Film Threat says 1-3 min; DCN 60-90 s); 60-100 eps/season; 3-5 setups per scene; CU/MCU/two-shot dominant; shoot 60-80 eps in 5-10 days; crew 3-7 | [E5·V3·2026-12] | https://www.studiobinder.com/blog/how-to-film-short-drama-clips/ https://filmthreat.com/features/what-are-the-characteristics-of-vertical-micro-dramas-key-insights-on-length-and-format/ |
| C-02-034 | Blade Runner 2049 lighting facts | Alexa XT Studio + Master Primes; 100 SkyPanels in library set; 256 x 300 W Fresnels in two rings for Wallace room; ~1,400 gel rolls; motivated light | [E2·V1·2026-12] | https://arri.com/news-en/lighting-blade-runner-2049- |
| C-02-035 | Deakins 1917 camera | Alexa Mini LF + 40 mm Signature Prime on a gimbal stabilizer (TRINITY) | [E5·V1] | https://www.arri.com/news-en/the-immersive-camera-movement-of-1917- |
| C-02-036 | Dune Part Two (Fraser) | Alexa 65 main + LF; spherical lenses incl. Soviet-era; day exteriors with no artificial light, backlight separates actors from sand, bounce fill; conventional camera (no showy moves) | [E5·V1] | https://blog.frame.io/2024/04/15/the-cinematography-of-dune-2-part-two-greig-fraser/ https://www.tvbeurope.com/?p=115613 |
| C-02-037 | Oppenheimer (Hoyte van Hoytema) | 80 mm typical close-up lens in normal practice; IMAX workhorse 40 mm; Panavision built close-focus wide optics; many handheld close-ups | [E5·V1] | https://petapixel.com/2024/02/23/wide-lenses-were-created-especially-to-film-close-ups-in-oppenheimer |
| C-02-038 | Grand Budapest Hotel aspect ratios | 1.37:1 for the 1932 scenes, 1.85:1 for the modern-era scenes, 2.40:1 anamorphic for the 1968 scenes; other sources give 1.33 and 2.35 | [E5·V1] | https://www.nofilmschool.com/grand-budapest-hotel-aspect-ratios |
| C-02-039 | Anderson/Yeoman method | animatics (stick figures) for every shot; one camera, rarely extra coverage; props adjusted to frame; lights each position before actors arrive | [E5·V1] | https://www.motionpictures.org/2014/12/2014-in-review-dp-robert-yeoman-on-the-grand-budapest-hotel/ |
| C-02-040 | Film light color temperature | film lights generally 3,200-3,400 K; CTB converts tungsten to daylight, CTO the reverse | [E5·V1] | https://www.britannica.com/technology/motion-picture-technology/Lighting |
| C-02-041 | Push-in math: 15 % apparent size growth from 3.0 m | camera travels 0.39 m; over 5 s = 0.078 m/s | [T·V1·python3] | computed |
| C-02-042 | Mascelli's Five C's | camera angles, continuity, cutting, close-ups, composition; five close-up sizes; objective/subjective/POV angle classes | [E5·V1] | https://www.robertcmorton.com/the-5-cs-of-cinematography/ https://nofilmschool.com/what-close-ups-are-for |
| C-02-043 | Block: contrast raises, affinity lowers visual intensity; seven components (space, line, shape, tone, color, movement, rhythm) | rule | [E4·V1] | https://cloud.wikis.utexas.edu/wiki/spaces/rtf318/pages/80021989/Graphing+Visual+Structure https://www.oreilly.com/library/view/the-visual-story/9780240807799/009_9780080551692_chapter2.html |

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

## 08 — AI image generation (34)

| ID | Claim | Value | Evidence | Source |
|---|---|---|---|---|
| C-08-001 | OpenAI current image model ids | `gpt-image-2.5-sunburst` (editing precision), `gpt-image-2.5-flare` (fast), GPT-Image-2.6 Sunburst/Flare; `gpt-image-2` still listed | [E2·V3·2026-12] | https://developers.openai.com/api/docs/guides/image-generation |
| C-08-002 | OpenAI `gpt-image-1` status | shut down 2026-10-23 | [E2·V3·2026-12] | https://developers.openai.com/api/docs/guides/image-generation |
| C-08-003 | OpenAI max resolution / sizes | custom WxH: both edges multiple of 16, ratio <=3:1, max edge 3840, 655,360-8,294,400 px (4K); >2560x1440 "experimental" on 2.5 | [E2·V3·2026-12] | https://developers.openai.com/api/docs/guides/image-generation |
| C-08-004 | OpenAI transparency | `background="transparent"` with `output_format` png or webp is documented (per-model support not tabulated; smoke-test) | [E2·V3·2026-12] | https://developers.openai.com/api/docs/guides/image-generation |
| C-08-005 | OpenAI vector/animated output | `output_format="svg"` (n=1, edits need raster input) and `"gif"` (`frame_count` 2-16, `frame_duration_ms` 20-2000) | [E2·V3·2026-12] | https://developers.openai.com/api/docs/guides/image-generation |
| C-08-006 | OpenAI price | GPT-Image-2.5: $8/M image-in, $2/M cached, $30/M image-out; gpt-image-2 1024x1024 est. $0.006 low / $0.053 medium / $0.211 high | [E2·V3·2026-12] | https://developers.openai.com/api/docs/guides/image-generation |
| C-08-007 | OpenAI reference images | `images.edit(image=[...])` takes a list (docs example: 4); no max stated; mask edits: first image is edited, rest are references; quality low..max | [E2·V3·2026-12] | https://developers.openai.com/api/docs/guides/image-generation |
| C-08-008 | Google image model ids | `gemini-nano-banana-3` (latest), `gemini-nano-banana-2.1`, `gemini-3.1-flash-image` (NB2), `gemini-3.1-flash-lite-image`, `gemini-3-pro-image` (NB Pro); `gemini-2.5-flash-image` deprecated, shuts down 2027-03-15 | [E2·V3·2026-12] | https://aistudio.google.com/docs/image-generation https://aistudio.google.com/docs/pricing |
| C-08-009 | Google price per image (std/batch) | NB3 & 2.1: 1K $0.0336/$0.0168, 2K $0.0504/$0.0252, 4K $0.113/$0.0567, 8K $0.3402/$0.1701 (NB3); 3.1 Flash: 0.5K $0.045, 1K $0.067, 2K $0.101, 4K $0.151; Pro: 1K-2K $0.134, 4K $0.24 | [E2·V3·2026-12] | https://aistudio.google.com/docs/pricing |
| C-08-010 | Google max resolution | 4K all; 8K NB3 only; 0.5K 3.1 Flash only | [E2·V3·2026-12] | https://aistudio.google.com/docs/image-generation |
| C-08-011 | Google reference images | 14 total; NB3/2.1/3.1 Flash: <=10 object + <=4 character; Gemini 3 Pro Image: <=6 object + <=5 character + <=3 style | [E2·V3·2026-12] | https://aistudio.google.com/docs/image-generation |
| C-08-012 | Google transparency + layering + upscaling | `response_format.background="transparent"` (NB3; not with jpeg); `image_config.task="svg_layering"` (3-6 layers, SVG + PNG preview, >=300 s timeout); `task="upscale"` (to 2K/4K/8K, no prompt) | [E2·V3·2026-12] | https://aistudio.google.com/docs/image-generation |
| C-08-013 | Google character-consistency guidance | feed previously generated images into later prompts; add a pose reference for complex poses | [E2·V3·2026-12] | https://aistudio.google.com/docs/image-generation |
| C-08-014 | Midjourney reference params | `--oref` works on V7 only; V8.x uses the Edit Model (up to 4 reference images); `--cref` only V6/Niji 6; `--sref` V6+ . Official docs returned 403 to fetcher, so secondary | [E5·V3·2026-12] | https://docs.midjourney.com/hc/en-us/articles/36285124473997-Omni-Reference |
| C-08-015 | Midjourney API | no official public API found | [E5·V3·2026-12] | https://wink.ai/blog/midjourney-v8 |
| C-08-016 | FLUX.2 variants and refs | pro/max/flex up to 8 refs via API (10 in playground); klein up to 4; dev recommended <=6; output up to 4 MP; hex colour + JSON prompts | [E2·V3·2026-12] | https://docs.bfl.ml/flux_2/flux2_overview.md |
| C-08-017 | FLUX.2 licences | klein 4B Apache-2.0; klein 9B and dev non-commercial | [E2·V3·2026-12] | https://docs.bfl.ml/flux_2/flux2_overview.md |
| C-08-018 | FLUX.2 pro on Replicate | up to 8 reference images, total input cap 9 MP, edit up to 4 MP; structured JSON prompt keys scene/subjects/style/lighting/camera/color_palette | [E2·V3·2026-12] | https://replicate.com/black-forest-labs/flux-2-pro |
| C-08-019 | FLUX 3 Image exists | up to 10 reference images; bounding-box layout `[top,left,bottom,right]` on 0-1000 grid; `grounding` (web) on by default; FLUX.2 still supported; Kontext docs recommend FLUX.2 for new work | [E2·V3·2026-12] | https://docs.bfl.ml/flux_3/flux3_image_overview.md https://docs.bfl.ml/llms.txt |
| C-08-020 | FLUX 3 Image price | ~$0.048 per 1K image, $0.10 2K, $0.607 4K; FLUX 3.1 (2026-12-03) $0.030/MP quality, $0.015/MP fast | [E5·V3·2026-12] | https://kingy.ai/blog/flux-3-image-specs-benchmarks-comparison/ https://dev.to/yeekal/flux-31-image-whats-new-what-it-can-do-and-where-it-still-breaks-4bkl |
| C-08-021 | fal FLUX.2 edit schema | `fal-ai/flux-2-pro/edit`: `prompt`, `image_urls`, `image_size` (default auto), `output_format` jpeg\ | [E2·V3·2026-12] | https://fal.ai/models/fal-ai/flux-2-pro/edit/api |
| C-08-022 | Seedream refs on fal | `fal-ai/bytedance/seedream/v4/edit`: <=10 `image_urls`; inputs+outputs <=15; `image_size` incl. auto_2K/auto_4K | [E2·V3·2026-12] | https://fal.ai/models/fal-ai/bytedance/seedream/v4/edit/api |
| C-08-023 | Seedream 5.0 Pro price | ~$0.045/image up to ~1.5-2.4 MP, $0.09 above; extra refs ~$0.003-0.005; endpoints `bytedance/seedream/v5/pro/{text-to-image,edit}` | [E5·V3·2026-12] | https://www.getmaxim.ai/bifrost/llm-cost-calculator/model/seedream-5-0-pro |
| C-08-024 | Ideogram price | 4.0 Turbo $0.03 / Default $0.06 / Quality $0.10; 3.0 Quality $0.09; Character Reference (3.0 only) $0.10/$0.15/$0.20 | [E2·V3·2026-12] | https://ideogram.ai/features/api-pricing |
| C-08-025 | Ideogram references | `style_reference_images` (+ `style_codes`, `style_preset`); `character_reference_images` supports ONE image (+ optional mask); `style_type` AUTO/GENERAL/REALISTIC/DESIGN/FICTION | [E2·V3·2026-12] | https://developer.ideogram.ai/api-reference/api-reference/generate-v3 |
| C-08-026 | Recraft V4 | `recraftv4` $0.04 (1K), `recraftv4_vector` $0.08 SVG, `recraftv4_pro` $0.25 (2K), `recraftv4_pro_vector` $0.30; `style_reference_urls` up to 10; custom style creation $0.005 | [E2·V3·2026-12] | https://www.recraft.ai/docs/api-reference/models/recraft-v4.md |
| C-08-027 | Qwen-Image-Edit-2511 | Apache-2.0; improved character consistency/multi-person fusion; fal `fal-ai/qwen-image-edit-plus` (`image_urls`, `guidance_scale` 4, 50 steps); no max images stated | [E2·V3·2026-12] | https://huggingface.co/Qwen/Qwen-Image-Edit-2511 https://fal.ai/models/fal-ai/qwen-image-edit-plus/api |
| C-08-028 | BiRefNet | MIT licence; ~3.5 GB VRAM fp16 at 1024^2; fal `fal-ai/birefnet/v2` | [E2·V3·2026-12] | https://raw.githubusercontent.com/ZhengPeng7/BiRefNet/main/README.md https://fal.ai/models/fal-ai/birefnet/v2/api |
| C-08-029 | LoRA trainers | fal `fal-ai/flux-2-trainer` (default 1000 steps, lr 5e-5, >=10 images suggested); `fal-ai/flux-lora-fast-training` (>=4 images, `trigger_word`, `is_style`); ai-toolkit supports FLUX.2 dev/klein-base, Qwen-Image (2512/2.1), Z-Image, SDXL, Kontext-dev, Qwen-Image-Edit, video LoRAs | [E2·V3·2026-12] | https://fal.ai/models/fal-ai/flux-2-trainer/api https://raw.githubusercontent.com/ostris/ai-toolkit/main/README.md |
| C-08-030 | Face-adapter papers | InstantID: single face image, SD1.5/SDXL plug-in (IdentityNet); PuLID: tuning-free, Lightning T2I branch; IP-Adapter: 22M params, decoupled cross-attention | [E1·V2·2026-12] | https://arxiv.org/abs/2401.07519 https://arxiv.org/abs/2404.16022 https://arxiv.org/abs/2308.06721 |
| C-08-031 | Runway i2v input rules | `promptImage` position first/last; Veo 3.1 ratios 1280:720, 720:1280, 1080:1920, 1920:1080 (4/6/8 s); Kling 3.0 Pro 1920:1080, 1080:1920, 1440:1440; Kling 3.0 4K 3840:2160; gen4.5 1280:720, 720:1280, 1104:832, 960:960, 832:1104, 1584:672 | [E2·V3·2026-12] | https://docs.dev.runwayml.com/api/ |
| C-08-032 | Gemini API Veo | Veo 3.1 preview ids on Gemini API shut down 2026-10-22; migrate to Gemini Omni Flash (`gemini-omni-1.2-flash`, 3-15 s) | [E2·V3·2026-12] | https://aistudio.google.com/docs/video |
| C-08-033 | Arabic text support | Google lists Arabic (ar-EG) among best-performing languages; community tests: GPT Image 2 best but long text still errs; no independent benchmark and no first-hand test possible (no keys) | [E5·V3·2026-12] | https://aistudio.google.com/docs/image-generation https://www.the-aicity.com/2026/04/chatgpt-images-2-arabic-image-generation.html |
| C-08-034 | Numeric consistency scorer | ArcFace (InsightFace buffalo_l) + CLIP ViT-B/32 + Lab palette script runs on CPU; selftest PASS (same-face crop: ArcFace 0.95, CLIP 0.93; different content: no face, CLIP 0.34) | [T·V2·insightface2.1·torch2.15] | /home/user/genius000-king/video-studio/tools/image/consistency_score.py |

## 09 — Code-driven video (0)

_لا يوجد جدول Key claims بعد في هذا التقرير._

## 10 — Blender pipeline (28)

| ID | Claim | Value | Evidence | Source |
|---|---|---|---|---|
| C-10-001 | Current Blender line, Dec 2026 | 5.0 (Nov 2025), 5.2 LTS (Jul 2026), 5.3 in dev; pip `bpy` 5.3.1 used here | `[T·V3·bpy5.3.1]` / `[E2·V3·2026-12]` | https://developer.blender.org/docs/release_notes/5.2/python_api/ |
| C-10-002 | pip `bpy` 5.0.0 targets CPython 3.11; old versions at download.blender.org/pypi/bpy | 3.11 (5.3.1 venv here = Python 3.13) | `[E2·V2·2026-12]` | https://pypi.org/project/bpy/ |
| C-10-003 | Engine id for EEVEE in 5.x | `BLENDER_EEVEE` (4.2-4.5: `BLENDER_EEVEE_NEXT`) | `[T·V2·bpy5.3.1]` | https://developer.blender.org/docs/release_notes/5.0/eevee/ |
| C-10-004 | EEVEE render without GL/EGL in container | process abort, exit 134 | `[T·V2·bpy5.3.1]` | local test (run13) |
| C-10-005 | Compositor GPU device default aborts headless w/o EGL; fix | `render.compositor_device='CPU'` | `[T·V2·bpy5.3.1]` | local test |
| C-10-006 | Cycles CPU+OIDN tiny-scene preview time | ~1.2 s at 320x180, 12 spp | `[T·V3·bpy5.3.1]` | local test |
| C-10-007 | Sky Texture types in 5.3.1 | SINGLE_SCATTERING, MULTIPLE_SCATTERING (default), PREETHAM, HOSEK_WILKIE; no NISHITA | `[T·V2·bpy5.3.1]` | local test |
| C-10-008 | Sky dust parameter rename | `dust_density` -> `aerosol_density` | `[T·V2·bpy5.3.1]` | local test |
| C-10-009 | AgX look names need prefix | `AgX - Punchy`, `AgX - Medium High Contrast` | `[T·V2·bpy5.3.1]` | local test |
| C-10-010 | Action API in 5.x | `action.fcurves` removed; use layers/strips/channelbags | `[E2·V2·2026-12]` + `[T]` | https://docs.blender.org/api/5.0/change_log.html |
| C-10-011 | Compositor API in 5.3 | `scene.node_tree` gone; `compositing_node_group` (deprecated for 6.0); no `CompositorNodeComposite` | `[T·V2·bpy5.3.1]` | local test |
| C-10-012 | GN modifier input access in 5.3 | `mod.properties.inputs[id]=v`; `mod[id]` fails | `[T·V2·bpy5.3.1]` | https://developer.blender.org/docs/release_notes/5.2/python_api/ |
| C-10-013 | Collection passed via GN modifier input + populated collection | depsgraph eval hang (bug/limitation) | `[T·V3·bpy5.3.1]` | local test (run9/12) |
| C-10-014 | Cycles 5.0 volume algorithm | null-scattering, unbiased, default | `[E2·V2·2026-12]` | https://developer.blender.org/docs/release_notes/5.0/cycles/ |
| C-10-015 | 5.2 LTS headline features | node-based physics, online asset libraries, EEVEE raytracing overhaul | `[E2·V3·2026-12]` | https://digitalproduction.com/2026/07/21/blender-5-2-lts-lands-with-node-physics/ |
| C-10-016 | Poly Haven assets licence & API credit | CC0; "Powered by Poly Haven" asked for live-API products | `[E2·V2·2026-12]` | https://github.com/Poly-Haven/Public-API |
| C-10-017 | Poly Haven API host/spec | api.polyhaven.com; `/assets`, `/files/{id}`, swagger.json | `[E2·V2·2026-12]` | https://api.polyhaven.com/api-docs/swagger.json |
| C-10-018 | blender-mcp integrations | Poly Haven, Sketchfab, Hyper3D Rodin, Hunyuan3D; needs running Blender + add-on | `[E2·V3·2026-12]` | https://github.com/ahujasid/blender-mcp |
| C-10-019 | Principled 4.x+ socket names | `Subsurface Weight`, `Specular IOR Level`, `Coat Weight`, `Sheen Weight`, `Transmission Weight`, `Emission Color` | `[T·V2·bpy5.3.1]` (pbr_material/wear build OK) + `[K]` for full list | https://docs.blender.org/manual/en/latest/render/shader_nodes/shader/principled.html |
| C-10-020 | Hunyuan3D vs TRELLIS shape accuracy (CAD image-to-mesh) | IoU 0.692 vs 0.202 (Easy split) | `[E1·V3·2026-12]` (narrow task) | https://arxiv.org/pdf/2605.01171 |
| C-10-021 | Meshy-6 "63.8% preferred" | vendor benchmark | `[E5·V3·2026-12]` | https://www.meshy.ai/compare |
| C-10-022 | Tripo 2.5 variants removal date in one catalog | Dec 1, 2026 | `[E5·V3·2026-12]` | https://help.scenario.com/en/articles/comparing-generative-3d-models/ |
| C-10-023 | Draco/MeshOpt glTF extensions in pip bpy 5.3.1 | libs missing -> compressed GLBs won't import | `[T·V3·bpy5.3.1]` | local test (exporter log) |
| C-10-024 | Sun lamp starting strength (golden hour/noon) | 3-6 W/m2 under AgX | `[E4·V2]` practitioner default | https://www.blenderguru.com |
| C-10-025 | Fog density ranges (haze 0.0005-0.002 ... dense 0.1-0.2 /m) | table in §6.4 | `[K·V2]` (engineering estimates, tune by eye) | n/a |
| C-10-026 | Handheld noise (rot strength 0.004-0.012 rad, period 20-40 f) | default, overridable | `[E5·V2]`; mechanism `[T]` (noise modifiers attach on 5.3.1) | n/a |
| C-10-027 | Dielectric albedo range / skin SSS values | 0.02-0.9; SSS 0.1-0.3 | `[K·V1]` | https://docs.blender.org/manual/en/latest/ |
| C-10-028 | Fab/Megascans & Mixamo have no official automation API | no public API | `[K·V3]` | https://www.mixamo.com |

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

## 13 — Attention, retention, platforms (30)

| ID | Claim | Value | Evidence | Source |
|---|---|---|---|---|
| C-13-001 | Max YouTube Short length | 3 minutes; uploads max 1080p; title <=100 chars | [E2·V3·2026-12] | https://support.google.com/youtube/answer/10059070 |
| C-13-002 | Shorts view counting change | Start/replay counts since 2025-03-31, no minimum watch; old metric = engaged views | [E2·V3·2026-12] | https://support.google.com/youtube/answer/10059070 |
| C-13-003 | View definition for all formats | First-frame view from 2026-08-24; CTR/AVD/retention/YPP still on engaged views | [E2·V3·2026-12] | https://blog.youtube/inside-youtube/engaged-views-youtube-explained/ |
| C-13-004 | YouTube 1080p SDR upload bitrate | 8 Mbps (24-30 fps), 12 Mbps (48-60 fps); 4K 35-45 / 53-68 | [E2·V3·2026-12] | https://support.google.com/youtube/answer/1722171 |
| C-13-005 | YouTube upload codec/audio | MP4 faststart, H.264 High, closed GOP = fps/2, 2 B-frames, 4:2:0; AAC-LC 48 kHz, stereo 384 kbps | [E2·V3·2026-12] | https://support.google.com/youtube/answer/1722171 |
| C-13-006 | "Intro" metric definition | % still watching at 30 s; Typical = your last 10 similar-length videos; key moments need video >=60 s and >=100 views | [E2·V3·2026-12] | https://support.google.com/youtube/answer/9314415 |
| C-13-007 | 30-s retention floor (contradiction resolved) | 50% alarm (YouTube "above typical"), 60% target, 70% stretch | [E5·V3·2026-12] | https://support.google.com/youtube/answer/9314415 https://vidiq.com/blog/post/increase-audience-retention-youtube/ |
| C-13-008 | Typical CTR range | Half of channels/videos sit at 2-10%; Home impressions lower CTR | [E2·V3·2026-12] | https://support.google.com/youtube/answer/7628154 |
| C-13-009 | Clickbait penalty mechanism | High CTR + low AVD can reduce recommendations/impressions | [E2·V3·2026-12] | https://support.google.com/youtube/answer/7628154 |
| C-13-010 | Test and Compare | Up to 3 titles/thumbnails; winner by watch-time share, not CTR; desktop only | [E2·V3·2026-12] | https://support.google.com/youtube/answer/16391400 |
| C-13-011 | TikTok ad specs | 9:16 >=540x960, <=10 min (non-Spark), <=500 MB, >=516 kbps; separate Arabic RTL safe-zone file | [E2·V3·2026-12] | https://ads.tiktok.com/help/article/video-ads-specifications |
| C-13-012 | Reels length vs reach (2.73M Reels) | 90-179 s +7.4% reach vs baseline; >=180 s -49.3% (not recommended to new audiences) | [E3·V3·2026-12] | https://buffer.com/library/instagram-reels-length |
| C-13-013 | Safe box default | Keep text/faces in centered 900x1400 of 1080x1920; verify per app | [E5·V3] | https://adaptlypost.com/blog/social-media-safe-zones-2026-complete-guide |
| C-13-014 | Shorts vs long-form shares 2026 | Shorts ~61% of measured views; long-form views +76% YoY (799,718 videos) | [E3·V3·2026-12] | https://www.tubefilter.com/2026/08/03/youtube-shorts-long-form-study-metricool/amp/ |
| C-13-015 | Coherence / signaling / redundancy effects | d = 0.86 / 0.70 / 0.10 (Mayer 2021 medians) | [E1·V1] | https://www.cambridge.org/core/product/identifier/CBO9780511811678A008/type/BOOK_PART |
| C-13-016 | Spatial contiguity and segmenting effects | d=0.72 (Ginns), g=0.63; segmenting d=0.35 transfer, 0.42 retention | [E1·V1] | https://pmc.ncbi.nlm.nih.gov/articles/PMC7940870 |
| C-13-017 | Cuts elicit orienting response; unrelated rapid cuts not encoded | Lang et al. 1993 / LC4MP; edit-rate threshold unknown | [E1·V1] (secondary view) | https://www.wikipedia.org/wiki/LC4MP |
| C-13-018 | Information-gap theory | Curiosity = perceived gap between known and wanted; Psych Bull 116(1):75-98 | [E1·V1] | https://stafforini.com/works/loewenstein-1994-psychology-curiosity-review/ |
| C-13-019 | LLM Arabic subtitles cost more reading | +48% fixations, +56% fixation duration, +81.5% reading time vs professional (n=82) | [E1·V3·2026-12] | https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12286245/ |
| C-13-020 | Faces in thumbnails | 300k viral videos: with/without face perform similarly overall; multi-face best | [E3·V3] | https://www.searchenginejournal.com/do-faces-help-youtube-thumbnails-heres-what-the-data-says/563944/ |
| C-13-021 | Thumbnail text length | 500 breakouts: median overlay 5 words, most <=3, 28% no text; faces 69% | [E5·V3] | https://vidiq.com/research/youtube-thumbnail-study/ |
| C-13-022 | Instagram top Reels signals | Watch time (seconds), sends per reach, likes per reach (Mosseri, Jan 2025) | [E5·V3] | https://www.searchenginejournal.com/instagram-algorithm-shift-why-sends-matter-more-than-ever/521389/ |
| C-13-023 | YouTube ranks on satisfaction too | CTR + watch time + survey satisfaction, per-viewer ranking (Beaupre) | [E5·V3] | https://www.searchenginejournal.com/how-youtubes-recommendation-system-works-in-2025/538379/ |
| C-13-024 | Meta hook/hold benchmarks | Hook rate 25% floor, >30% good; hold 40-50% (ThruPlays/3-s plays) | [E5·V3] | https://billo.app/blog/hook-rate/ |
| C-13-025 | Subtitle/sound-off usage | 69% watch sound-off in public (n=5,616, 2019); Kapwing exports with subtitles 38%->51% (2024->2026) | [E5·V3] | https://www.kapwing.com/resources/how-many-people-use-subtitles-in-2026-2/ |
| C-13-026 | Saudi platform reach (ad reach, Oct 2025) | YouTube 27.5M (79.2%), TikTok 38.6M 18+, Snapchat 25.3M, Instagram 18.2M | [E3·V3·2026-12] | https://datareportal.com/reports/digital-2026-saudi-arabia |
| C-13-027 | Ramadan timing in MENA | Most browsing/decisions 8 PM-2 AM; 38% of engagement after Taraweeh, 24% before suhoor | [E5·V3·2026-12] | https://business.google.com/en-all/think/consumer-insights/ramadan-2026-marketing-viewing-trends-ctv/ |
| C-13-028 | Biggest Arabic podcast episode | Fnjan 110.8M views (Aug 2024); 74% outside Saudi; 21% English subtitles | [E2·V3·2026-12] | https://www.guinnessworldrecords.com/news/2024/8/saudi-podcast-episode-tops-global-youtube-charts-with-over-100-million-views |
| C-13-029 | MrBeast first-minute rule | First minute = most important; sample lost 21M of 60M in minute 1 (leaked handbook) | [E5·V3] | https://www.alexanderjarvis.com/memo-how-to-succeed-in-mrbeast-production/ |
| C-13-030 | Saudi YouTube RPM planning range | ~$1.4-6 (vendor estimates conflict) | [E5·V3] | https://fluxnote.io/guides/youtube-middle-east-rpm-2026 |

## 14 — Color, typography, Arabic (28)

| ID | Claim | Value | Evidence | Source |
|---|---|---|---|---|
| C-14-001 | ffmpeg drawtext joins Arabic correctly only with text_shaping=1; shaping off gives isolated forms + reversed order | text_shaping=1 mandatory | [T·V2·ffmpeg6.1.1] | tools tests, section 10 |
| C-14-002 | libass (`ass=` filter) shapes pure Arabic but lays out mixed AR+Latin lines with LTR base; RLM/RLE prefixes did not fix it | split events or use Chromium for mixed lines | [T·V2·ffmpeg6.1.1] | section 10 |
| C-14-003 | Chromium: per-letter spans break joining (isolated forms); per-word spans and clip-path reveals keep joining | animate by word/line/clip | [T·V3·playwright-chromium] | tools/type/arabic_text_test.mjs |
| C-14-004 | Chromium keeps Arabic letters joined under letter-spacing (only word gaps grow); spec says UA must not space cursive letters | still set letter-spacing:0 | [T·V3] + [E2·V2·2026-12] | https://www.w3.org/TR/css-text-3/#cursive-tracking |
| C-14-005 | Remotion @remotion/google-fonts: v4 loadFont() without args loads all subsets/weights; v5 requires non-empty weights+subsets | pass weights:[...], subsets:['arabic','latin'] | [E2·V3·2026-12] | https://www.remotion.dev/docs/google-fonts/load-font |
| C-14-006 | Remotion waits for CSS fonts automatically (v2.2+); manual FontFace needs delayRender/continueRender | — | [E2·V3·2026-12] | https://www.remotion.dev/docs/fonts |
| C-14-007 | Netflix Arabic: max 42 chars/line, 2 lines, adult 20 cps, children 17 cps, SDH 23/20; no italics; % spelled out; Western digits in examples | use as caption ceiling | [E2·V3·2026-12] | https://partnerhelp.netflixstudios.com/hc/en-us/articles/215517947 |
| C-14-008 | Netflix general: min 5/6 s, max 7 s per subtitle event, 2 lines max | — | [E2·V3·2026-12] | https://partnerhelp.netflixstudios.com/hc/en-us/articles/215758617 |
| C-14-009 | WCAG 2.3.1: <=3 general or red flashes per second; flash = opposing luminance change >=10% of max with darker state <0.80; area threshold 341x256 CSS px at 1024x768 (25% of 10 degree field) | 3 flashes/s | [E2·V2·2026-12] | https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html |
| C-14-010 | WCAG 1.4.3: 4.5:1 text, 3:1 large (>=18pt or >=14pt bold = 24px / ~18.5px); no rounding | 4.5 / 3 | [E2·V2·2026-12] | https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html |
| C-14-011 | All recommended Google Arabic families (Cairo, Tajawal, IBM Plex Sans Arabic, Noto Sans/Kufi/Naskh Arabic, Almarai, Readex Pro, Alexandria, Lalezar, Reem Kufi, Amiri, Aref Ruqaa, Marhey, El Messiri, Changa) are OFL-1.1 | free commercial/video use | [E2·V3·2026-12] | https://api.fontsource.org/v1/fonts/cairo |
| C-14-012 | Variable: Cairo, Noto Sans/Kufi/Naskh, Readex Pro, Alexandria, Reem Kufi, Marhey, El Messiri, Changa. Static only: Tajawal, IBM Plex Sans Arabic, Almarai, Amiri, Aref Ruqaa, Lalezar | weight animation only on variable | [E2·V3·2026-12] | Fontsource API |
| C-14-013 | Thmanyah typeface is free to download for commercial use, no redistribution of files | check licence text | [E5·V3·2026-12] | https://ask.thmanyah.com/hc/en-001/articles/45993930027281-Thmanyah-Font-for-Everyone |
| C-14-014 | 29LT families (Bukra/Zarid/Azal) are commercial; desktop EULA limits installs; broadcast/embedding terms not confirmed | buy appropriate licence | [E5·V3·2026-12] | https://www.29lt.com https://v-fonts.com/publishers/29lt |
| C-14-015 | Dubai Font: free under Dubai Executive Council EULA v1.00 with embedding conditions | read EULA | [E5·V2·2026-12] | https://www.fontsquirrel.com/license/dubai |
| C-14-016 | After Effects removed the Text Engine preference (Dec 2021); universal engine; RTL via Paragraph panel / Essential Graphics | — | [E4·V2·2026-12] | Adobe community threads (section 9) |
| C-14-017 | Resolve Text+/Fusion Arabic: only conflicting forum reports (R15 broken, R18 beta working); no vendor doc | render Arabic in Chromium, import as alpha | [E5·V3·2026-12] | https://forum.blackmagicdesign.com/viewtopic.php?p=579761 |
| C-14-018 | Vertical safe zones: no official spec; vendor guides agree ~900x1400 common center of 1080x1920; TikTok ~108/320/120 (top/bottom/right), Reels ~210/310/84, Shorts ~120/300/96 | use 250 top / 480 bottom conservative | [E5·V3·2026-12] | https://adaptlypost.com/en/blog/social-media-safe-zones-2026-complete-guide |
| C-14-019 | Rec.709 BT.1886 = gamma 2.4 dim room; sRGB ~2.2 bright; colorists split on which to grade for web; platforms inconsistent | test on target device | [E4·V2·2026-12] | https://lowepost.com/forums/topic/1144-resolve-gamma-24-vs-rec709-scene/ |
| C-14-020 | Resolve: DaVinci Wide Gamut Intermediate in RCM is the recommended default over ACES unless ACES pipeline required (Cullen Kelly, Frame.io) | RCM+DWG | [E4·V2·2026-12] | https://blog.frame.io/2024/02/12/davinci-resolve-color-management-vs-aces-which-should-you-choose/ |
| C-14-021 | Identity .cube written with red-fastest ordering round-trips through ffmpeg lut3d with max error 1/255 | ordering correct | [T·V2·ffmpeg6.1.1] | tools/color/lut.py verify |
| C-14-022 | In ffmpeg chains, lutrgb/split after eq/colorbalance needs `format=gbrp` first; without it halation went magenta | insert format=gbrp | [T·V2·ffmpeg6.1.1] | tools/color/grade.py |
| C-14-023 | blend filter: first input is the TOP layer; opacity weights the first input, so LUT-strength blend needs [graded][orig] order | — | [T·V2·ffmpeg6.1.1] | tools/color/grade.py |
| C-14-024 | -colorspace/-color_trc/-color_primaries only tag; RGB->YUV conversion needs scale out_color_matrix=bt709; tags verified with ffprobe | — | [T·V2·ffmpeg6.1.1] (tag output) + [K] (swscale default bt601, docs fetch failed) | ffprobe test, section 10 |
| C-14-025 | Teal-orange via colorbalance at strong values (rs -0.10/bs +0.15/rh +0.12) oversaturates skin to orange; halved values usable | rs -0.05 bs 0.08 rh 0.06 | [T·V2·ffmpeg6.1.1] | test chart, section 10 |
| C-14-026 | Fontsource Arabic-subset files exclude Latin and some punctuation (em dash) | use full font or latin+arabic subsets | [T·V3·fontsource5.3.1] | section 10 |
| C-14-027 | Type scale: caption 4.0–5.0% frame height, title-safe 90% | defaults | [E4·V2] | EBU R95, practitioner consensus (not re-fetched) |
| C-14-028 | Arabic size +10–15% vs Latin and line-height 1.5–1.8 | defaults | [E5·V1] | design practice; not independently measured |

## 15 — Pipeline, QA, agents (27)

| ID | Claim | Value | Evidence | Source |
|---|---|---|---|---|
| C-15-001 | Multi-agent (Opus lead + Sonnet workers) beat single-agent Opus on Anthropic's internal research eval | +90.2% | [E2·V2·2026-12] (vendor self-report, treat as E5 for transfer) | https://www.anthropic.com/engineering/multi-agent-research-system |
| C-15-002 | Token cost of multi-agent vs chat | ~15x (agents ~4x) | [E2·V2·2026-12] | same |
| C-15-003 | Delegation must include objective, output format, tool guidance, task boundaries | 4 elements | [E2·V2·2026-12] | same |
| C-15-004 | Multi-agent is a poor fit when agents share one context / many dependencies / low-value tasks | rule | [E2·V2·2026-12] | same |
| C-15-005 | Anthropic LLM-judge: single call, 0.0-1.0 score + pass/fail was most consistent/human-aligned | single-call judge | [E2·V2·2026-12] | same |
| C-15-006 | Evaluator-optimizer fits when criteria are clear and iteration adds measurable value | rule | [E2·V2·2026-12] | https://www.anthropic.com/engineering/building-effective-agents |
| C-15-007 | Subagent `model` omitted => same model as the parent conversation; precedence: per-call param > definition `model` > `CLAUDE_CODE_SUBAGENT_MODEL` > parent | precedence | [E2·V3·2026-12] | https://code.claude.com/docs/en/sub-agents |
| C-15-008 | Subagents start with fresh context; only the final message returns; >=20 concurrent by default; nesting depth 3 (`CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH`) | limits | [E2·V3·2026-12] | same |
| C-15-009 | Hook exit code 2 blocks PreToolUse and feeds stderr to Claude; on PostToolUse it cannot undo; SubagentStop exit 2 prevents the subagent stopping | semantics | [E2·V3·2026-12] | https://code.claude.com/docs/en/hooks |
| C-15-010 | SKILL.md: progressive disclosure; body < 500 lines; description+when_to_use capped at 1,536 chars | limits | [E2·V3·2026-12] | https://code.claude.com/docs/en/skills |
| C-15-011 | EBU R128: programme loudness -23.0 LUFS, +/-0.5 LU (live +/-1.0), True Peak <= -1 dBTP | -23 / -1 | [E2·V2·2026-12] | https://tech.ebu.ch/docs/r/r128.pdf |
| C-15-012 | EBU R128 s1 (short-form <1 min): LRA not meaningful; max short-term loudness <= -18 LUFS; same -23 LUFS / -1 dBTP | -18 LUFS ST | [E2·V2·2026-12] | https://tech.ebu.ch/docs/r/r128s1.pdf |
| C-15-013 | ITU-R BT.1702-3: harmful flash = opposing luminance changes >= 20 cd/m2 (darker image < 160 cd/m2); sequence harmful if >3 flashes (6 changes) in 1 s AND flashing area > 25% of screen; saturated-red transitions harmful; >5 s of compliant flashing may still be a risk | thresholds | [E2·V2·2026-12] | https://www.itu.int/dms_pubrec/itu-r/rec/bt/R-REC-BT.1702-3-202311-I!!PDF-E.pdf |
| C-15-014 | BT.1702 pattern rule: >5 light/dark stripe pairs; stationary > 40% of screen, or moving/flashing > 25% | thresholds | [E2·V2·2026-12] | same |
| C-15-015 | PEAT is free, Windows-only, old (v1.6), WCAG 2.3.1-based, NOT licensed for TV/film/games (points to Harding FPA) | restriction | [E2·V2·2026-12] | https://trace.umd.edu/peat/ |
| C-15-016 | Harding FPA = commercial suite (Cambridge Research Systems): flash, red-flash, pattern; frame-by-frame heat-map output | commercial | [E2·V2·2026-12] | https://www.hardingfpa.com/ |
| C-15-017 | EA IRIS (BSD-3): >3 flashes/s fail; 2-3/s over 5 s = extended fail; pattern >=0.5 s; luminance trigger +/-0.1; states it does not certify compliance | open-source option | [E2·V3·2026-12] | https://github.com/electronicarts/IRIS |
| C-15-018 | Our `qc.py` flash check (whole-frame mean luma, 10% rel. luminance, >3 flashes/1 s) detects an 8 Hz full-frame strobe (8 flashes, all transitions in 2-4 s) and passes clean footage | heuristic works on synthetic strobe only | [T·V2·ffmpeg6.1.1] | tools/qc/tests/run_tests.py |
| C-15-019 | ffmpeg 6.1.1 log formats: `lavfi.freezedetect.freeze_start: 2`; `silence_start: 1.99998`; `black_start:2 black_end:3 black_duration:1`; ebur128 Summary has `I:`, `LRA:`, `Peak:` | parsers | [T·V2·ffmpeg6.1.1] | tools/qc/qc.py |
| C-15-020 | Synthetic low-motion graphics register as `freezedetect` hits at n=-60dB (testsrc2 needed temporal noise to be "moving"); allow-list intentional holds | false-positive source | [T·V2·ffmpeg6.1.1] | tests/make_fixtures.sh |
| C-15-021 | `ebur128`-measured fixture at -14.6 LUFS / -14.0 dBTP passes web profile; +30 dB clipped fixture reads -0.5 LUFS / +0.2 dBFS and fails 3 checks | detection works | [T·V2·ffmpeg6.1.1] | tools/qc/tests/run_tests.py |
| C-15-022 | ViMax: shots render in parallel; 2 candidate keyframes per shot, vision-capable model selects (`num_candidates=1` disables); Claude Code can drive it via plugin/MCP | design | [E5·V3·2026-12] | https://github.com/HKUDS/ViMax |
| C-15-023 | FilmAgent: 15 ideas x 4 aspects, human eval avg 3.98/5; small, human-rated, work-in-progress | small eval | [E5·V3·2026-12] (arXiv preprint) | https://arxiv.org/abs/2501.12909 |
| C-15-024 | ShotGrid entity pattern: Shot->`sg_sequence`, Task->`entity` (Shot/Asset) + `step`, Version->`sg_task`, status field `sg_status_list` (short codes ip/rev/fin/na), delete = retire | data model | [E2·V2·2026-12] | https://developers.shotgridsoftware.com/python-api/reference.html |
| C-15-025 | Kitsu API: project owns task types/statuses/asset types; Episode>Sequence>Shot; Task = entity x task type, carries status/assignees/comments/previews; Playlists for review | data model | [E2·V2·2026-12] | https://api-docs.kitsu.cloud/ |
| C-15-026 | Remotion CLI: `--codec prores`, `--prores-profile` default hq, `--color-space` default becomes bt709 from v5, `--concurrency` capped at CPU threads or %, `--frames` ranges | render flags | [E2·V3·2026-12] | https://www.remotion.dev/docs/cli/render |
| C-15-027 | Netflix loudness numbers (-27 LKFS dialogue-gated +/-2; TP -2 vs -1 dBTP) come from search snippets of pages that have moved to studiopartner.netflix.net; the live pages could not be retrieved | UNVERIFIED | [K] | see Gaps |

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
