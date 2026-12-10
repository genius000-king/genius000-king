# 13 — Attention, Retention, Packaging and Platforms (Dec 2026)

Purpose: operational knowledge base for an AI-directed video studio (Claude Code as director). Audience: Arabic (Saudi/Gulf/MENA) plus global.

Method note and honesty clause. Two passes: pass 1 (about 20 searches, 3 fetches) and pass 2 (about 30 further searches and 25 page fetches, Dec 9-10 2026; primary YouTube/TikTok/DataReportal/Google pages and PMC papers fetched; Meta, X, Snap, Reddit, Instagram Help blocked or title-only). Tags follow /video-studio/00-methodology/RESEARCH-METHOD.md: [E1] peer-reviewed; [E2] official primary; [E3] large dataset (>=1000 items, method disclosed); [E4] >=3 independent practitioners; [E5] single/vendor/anecdote (all practitioner blogs here are conservatively E5); [K] unverified background knowledge. Suffix V1 stable, V2 slow, V3 fast-changing (re-verify every 90 days), then verification month. Anything platform-related not tagged E2 should be re-verified in-app before hard-coding. Old tags from pass 1 were mechanically converted: [R]->E1, [P]->E2, [D]->E3, [C]/[A]->E5.

### Key claims (decision-relevant)

| ID | Claim | Value | Tag | Source |
|---|---|---|---|---|
| C-13-001 | Max YouTube Short length | 3 minutes; uploads max 1080p; title <=100 chars | [E2·V3·2026-12] | https://support.google.com/youtube/answer/10059070 |
| C-13-002 | Shorts view counting change | Start/replay counts since 2025-03-31, no minimum watch; old metric = engaged views | [E2·V3·2026-12] | https://support.google.com/youtube/answer/10059070 |
| C-13-003 | View definition for all formats | First-frame view from 2026-08-24; CTR/AVD/retention/YPP still on engaged views | [E2·V3·2026-12] | https://blog.youtube/inside-youtube/engaged-views-youtube-explained/ |
| C-13-004 | YouTube 1080p SDR upload bitrate | 8 Mbps (24-30 fps), 12 Mbps (48-60 fps); 4K 35-45 / 53-68 | [E2·V3·2026-12] | https://support.google.com/youtube/answer/1722171 |
| C-13-005 | YouTube upload codec/audio | MP4 faststart, H.264 High, closed GOP = fps/2, 2 B-frames, 4:2:0; AAC-LC 48 kHz, stereo 384 kbps | [E2·V3·2026-12] | https://support.google.com/youtube/answer/1722171 |
| C-13-006 | "Intro" metric definition | % still watching at 30 s; Typical = your last 10 similar-length videos; key moments need video >=60 s and >=100 views | [E2·V3·2026-12] | https://support.google.com/youtube/answer/9314415 |
| C-13-007 | 30-s retention floor (contradiction resolved) | 50% alarm (YouTube "above typical"), 60% target, 70% stretch | [E5·V3·2026-12] | https://support.google.com/youtube/answer/9314415 ; https://vidiq.com/blog/post/increase-audience-retention-youtube/ |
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

Primary-source tags use V3 where platform specs/algorithms move fast; all V3 claims are due for re-check 2027-03.

---

## 1. TL;DR operating rules

1. Package first, script second. Idea + title + thumbnail are fixed before scripting; the first 30-60 seconds must pay off the exact promise of the package. The leaked MrBeast handbook (text read this session via a transcription page; authenticity not confirmed by the company) says "The title and thumbnail on the videos you will be producing set the expectations for the viewer" and "The first minute of each video is the most important minute"; YouTube Help's own "Intro" metric advice says the same thing in neutral language: align thumbnail and title with the content and test styles in the first 30 seconds [E2·V3·2026-12].
2. YouTube ranks on viewer satisfaction, not raw watch time. Todd Beaupre (YouTube growth and discovery) says CTR and watch time matter but the system also uses surveys and feedback; "we don't want to just assume that all time is valuable"; every viewer gets a different ranking [E5·V3]. Operational meaning: honest promise + delivered payoff beats tricks.
3. Metric definitions changed twice. Shorts: since March 31, 2025 a Short view counts every time it starts or replays, no minimum watch time (YouTube Help "Shorts" page, fetched). All formats: since Aug 24, 2026 a "view" counts from the first frame; the old definition is now an "engaged view". Analytics (CTR, AVD, retention), recommendations and YPP monetization are unchanged and still based on engaged views [E2·V3·2026-12]. Public view counts are inflated relative to history; never compare 2026 view counts with older ones without adjusting. (Contrast: in Aug 2023 YouTube's Shorts lead said the first frame alone did not count as a view [E5·V3], so any pre-March-2025 Shorts view benchmark uses the old definition.)
4. Short-form: the first 1-2 seconds decide the "viewed vs swiped away" split. There is no official threshold; a common practitioner target is >=70% viewed, <60% means rework the opening [E5·V3]. Benchmark against your own median of similar Shorts instead.
5. Long-form: the 30-second retention ("Intro") and the first drop at 0:00-0:15 are the highest-leverage zones. Typical creator-blog targets: ~60-70% still watching at 0:30; average percentage viewed ~40-55% for 5-15 min, 30-45% for 15-30 min, 25-35% for >30 min [E5·V3]; platform-wide average is in the low-to-mid 20s [E5·V3]. No official YouTube benchmark exists [E2·V3·2026-12].
6. "Pattern interrupt every N seconds" is folklore as a fixed number. What has support: change the information/visual state whenever attention is predicted to sag, remove extraneous material (coherence d~0.86 [E1·V1]), and signal structure (signaling d~0.70 [E1·V1]). Do not cut for the sake of cutting; over-editing raises cognitive load.
7. Design for sound-off: burned-in or native captions on every vertical video. Sound-off share is large (Verizon/Publicis 2019: 92% of mobile video consumed sound-off in that survey, 83% overall; Meta's "85% of Facebook video is sound-off" is cited secondhand) [E3·V3]. Arabic MENA data on this specifically is missing; assume still majority sound-off in public, sound-on on TV/YouTube long-form.
8. Test packaging with YouTube Test & Compare (up to 3 titles/thumbnails; winner chosen by watch-time share, not CTR) [E2·V3·2026-12]. Pre-release AI critique is a screening tool only, never a replacement.
9. Arab market: Saudi is among the world's highest-reach markets for YouTube and TikTok [E5·V3]; Arabic-language content is strongly preferred; the biggest Arabic hits export globally (Fnjan record episode: 110.8M views verified by Guinness as of Aug 2024; 74% of viewers from outside Saudi; 21% used English subtitles) [E2·V3·2026-12]. Plan Arabic + English subtitle tracks.
10. Never ship a hook the video does not pay off. Misleading hooks cause the satisfaction penalty and ending cliffs (see Section 9).

---

## 2. Attention science converted to rules

### 2.1 Orienting response and the physiology of cuts
- Orienting response (Sokolov; Lang's limited-capacity model of motivated mediated message processing, LC4MP): novel, sudden, or signal-relevant stimuli (cuts, motion onset, sound onset, faces, scene changes) trigger an orienting response that transiently increases attention and resource allocation; repeated identical stimuli habituate [E1·V1]. Lang's work on TV shows that structural features (cuts, edits) elicit orienting, but that too-fast sequences exceed processing capacity and impair memory [E1·V1].
- Implication: a cut or visual change is a cheap attention reset, but returns diminish with repetition (habituation) and fall off a cliff when the viewer cannot encode content between cuts.
- Rule: vary the type of change (cut, zoom, graphic, B-roll, camera angle, SFX, music shift, speaker change, text pop) rather than repeating one; keep cut cadence correlated with information density, not a clock.

### 2.2 "Pattern interrupt every N seconds": evidence vs myth
- Common guru numbers: every 3-5 s (Shorts), every 5-10 s (long-form talking head). No primary study supports a universal N. [E5·V3]
- Supported principle: attention is cyclic and sags when predictability is high and novelty/information is low. Eye-tracking and engagement studies show gaze and engagement fall during sustained static, predictable content [E1·V1].
- Practical heuristic (clearly labelled as heuristic, [E5·V3]): talking-head content: a visual change (angle/zoom/B-roll/text/graphic) every 3-8 s; screen-recording/explainer: every 5-12 s; documentary/B-roll heavy: motion carries it, cut on narrative beats; Shorts: change every 1.5-4 s in the first 10 s then relax. Always validate against the retention graph: the graph is the ground truth, not the rule.

### 2.3 Novelty, prediction error, curiosity gap
- Prediction error (dopaminergic reward-prediction literature): surprises relative to expectation drive learning and attention [E1·V1]. Content that is fully predictable gets skipped.
- Loewenstein's information-gap theory (1994): curiosity arises when a person perceives a gap between what they know and what they want to know; it requires some prior knowledge (a person needs to know enough to feel a gap) and is strongest when the gap is close to being closed [E1·V1].
- Rules:
  - Open a specific, answerable question (not a vague teaser) within the first 5 s of a Short and within the first 30 s of long-form.
  - The gap must be credible: show the evidence that an answer exists (a result, a number, a visual).
  - Close loops on schedule. Open a nested sequence of mini-loops, each resolved within 30-90 s (long-form) so satisfaction accrues; an unresolved loop for the entire video punishes satisfaction.
  - Never open a gap the package did not promise.

### 2.4 Cognitive load and Mayer's 12 multimedia principles
Mayer's cognitive theory of multimedia learning rests on dual channels (visual/verbal), limited capacity per channel, and active processing. Verified effect sizes found this session (Mayer 2021 chapter): coherence positive in 18/19 tests, median d = 0.86; signaling 26/28, d = 0.70; redundancy 8/12, d = 0.10 (weak). A meta-analysis of Mayer's corpus found overall g = 0.37 with a small decline in effect size over publication years; a meta-analysis of segmenting (56 investigations) found small-to-medium effects [E1·V1]. Note: these are learning outcomes (retention/transfer), not watch time; translate cautiously.

| Principle | Statement | Studio rule |
|---|---|---|
| Coherence | Remove extraneous words, pictures, sounds (d~0.86) | Delete decorative B-roll, background music that competes with speech, memes unrelated to the point. Every visual must carry or illustrate a claim. |
| Signaling | Cue the organization of essential material (d~0.70) | Chapter titles, numbered lists, highlight/zoom/arrow on the thing being discussed, bold keyword in captions, SFX at transitions. |
| Redundancy | Graphics + narration beats graphics + narration + identical on-screen text (d~0.10, weak) | Do not burn full-sentence on-screen text over narration in explainers; in sound-off short-form captions are the primary channel so the principle inverts (captions are then the narration channel). Key-term labels only in long-form. |
| Spatial contiguity | Place related text and graphic together | Label on the object, not in a legend or far corner; captions near the speaker's face but inside safe zone. |
| Temporal contiguity | Present related narration and visuals simultaneously | Show the graph while the number is spoken, not before/after. |
| Segmenting | Learner-paced segments beat continuous lesson | Chapters, beats of 30-90 s, short pauses (0.3-0.5 s breath) before new idea; on-screen progress ("Step 2 of 4"). |
| Pre-training | Teach key terms/names first | Introduce terms with a 2-second visual definition before use; names/characters introduced visually. |
| Modality | Graphics + spoken words > graphics + printed words | For explainers with complex visuals, narrate rather than make viewers read. |
| Multimedia | Words + pictures > words alone | Always supply a visual for abstract claims. |
| Personalization | Conversational style > formal | Second person, contractions/colloquial register (Arabic: dialect-adjacent "white" Arabic, see Section 8). |
| Voice | Human voice > machine voice (originally); modern TTS narrows the gap but evidence is mixed | Prefer a human or high-quality cloned voice with natural prosody for narrative; flag AI-voice for A/B testing. [E1·V1] |
| Image | Speaker's face on screen not necessarily helpful (weak/boundary) | Do not keep a talking head on screen when a graphic is the focus; use face for emotion/trust beats. |

Additional load-reducers: one idea per beat; <=7 +/- 2 chunks per list; avoid showing more than 3 simultaneous moving elements; do not narrate fast over dense graphics.

### 2.5 Dual coding, emotion and memory
- Dual coding (Paivio): information coded both verbally and visually is better remembered [E1·V1]. Pair each key claim with a distinct image.
- Emotional arousal enhances memory consolidation (amygdala-mediated) and engagement; high-arousal positive (awe, amusement) and negative (anger, anxiety) drive sharing, low-arousal (sadness, contentment) less so (Berger & Milkman virality research, NYT articles, 2012) [E1·V1]. Rule: identify the single target emotion per video and place its first trigger inside the hook.
- Peak-end rule (Kahneman): experiences are judged by their peak and end. Plan one clear emotional/informational peak and a deliberate, satisfying ending (see ending cliffs, Section 9) [E1·V1].

### 2.6 Eye-tracking and captions
- Viewers read subtitles automatically; reading draws gaze to the bottom/caption area and reduces attention to the rest of the frame [E1·V1]. Therefore keep the important visual action out of the caption band or move captions.
- 2025 eye-tracking study with 82 native Arabic speakers (Abu-Rayyash and Lacruz): GPT-4o-generated Arabic subtitles produced 48% more fixations, 56% longer fixation durations and 81.5% more time reading than professional subtitles [E1·V1]. Rule: machine-translated/LLM Arabic captions must be human-reviewed or at minimum style-tuned (shorter lines, natural phrasing) before release.
- Gap: no direct studies found on Arabic short-form caption font size or diacritics; use the practical rules in Section 6 and test.

---

## 3. Retention and algorithms

### 3.1 What the YouTube retention curve looks like [E5·V3]
- Relative retention is a percentage of viewers at each point; absolute retention graph begins at 100% at t=0 and drops fastest in the first 5-30 s as people who clicked but did not commit leave.
- YouTube Help ("Measure key moments for audience retention"): reports "Intro" (share still watching at 30 s), plus key moments such as spikes, dips, and continuous-watching sections [E2·V3·2026-12].
- Shapes and what they mean (practitioner reading):
  - Steep cliff in 0-5 s: package mismatch or slow/weak opening.
  - Gentle slope then plateau: healthy; audience committed.
  - Mid-video dips at the same point across videos: structural problem (sponsor read, recap, slow chapter).
  - Spikes (rewatch): valued moments, reproduce them.
  - Drop right before end: end-screen/outro signal or "wrap-up" tell.
- Benchmarks (vendor claims, no official numbers) [E5·V3]: ~60-70% at 30 s is good; average percentage viewed 40-55% (5-15 min), 30-45% (15-30 min), 25-35% (>30 min); vidIQ says a realistic target for 6-9 min talking-head/education is ~30% and platform averages sit in the low-to-mid 20s. Treat spread as +/- 10 points; compare to your own channel's last 10 videos of similar length.
- MrBeast handbook (leaked, authenticity unconfirmed): defines minutes 1-3, 3-6, 6-end as separate responsibility zones; the first minute is when people click off most; an example loss of 21M viewers in the first minute was still above platform average retention [E5·V3].

### 3.2 Intro drop-off causes (long-form)
1. Packaging/content mismatch (promise not shown in first 15 s).
2. Long preamble: logos, "like and subscribe", channel intros, sponsor first.
3. Slow start, no loop opened, low production energy in first 10 s.
4. Weak audio (levels, noise), distracting music over speech.
5. Wrong audience arrives (broad packaging to a niche video; Test & Compare's watch-time-based winner mitigates this).
6. Autoplay/home-feed viewers with low intent (the Aug 2026 first-frame view definition makes autoplay "views" abundant; engaged views remain the quality signal) [E2·V3·2026-12].

### 3.3 Re-hooks
- Insert a re-hook (new open loop, stakes escalation, "but here is where it gets weird", visual change) at roughly the first dip points: typical practitioner placements at ~0:45-1:30, then every 60-120 s in long-form [E5·V3]. Use retention graph to place them empirically in v2 of a series.
- Place the heaviest/least entertaining information after a peak, not before. Put the sponsor segment after the first payoff or mid-roll at a natural beat, never in the first 60 s.

### 3.4 What the algorithm weighs (2025-2026 statements)
- YouTube [E5·V3]: CTR, watch time, and satisfaction (surveys, likes, shares, "not interested", dislikes) are inputs; ranking is per viewer and context (device, time of day). Subscribers skip many uploads in their feed (PPC Land headline: "subscribers skip 90% of uploads in their feed", YouTube director) [E5·V3]. Recommendations did not change with the Aug 2026 view redefinition [E2·V3·2026-12].
- Test & Compare optimizes for watch time share, not CTR; labels "Winner" vs "Preferred" [E2·V3·2026-12].
- Instagram [E5·V3]: Mosseri (Jan 2025) named three top signals for Reels: watch time (seconds watched, not just percent), sends per reach (DM shares), likes per reach. Sends matter most for reaching non-followers. The "3-5x weight" quantification is not from Mosseri. No 2026 statement overturning this was found.
- TikTok: completion/watch-through, rewatch, shares, comments, follows after watching; no authoritative 2026 weighting found in this session [E5·V3].
- Shorts: YouTube measures "viewed vs swiped away" and no official statement says it is the ranking signal; its weight is unconfirmed [E5·V3]. Shorts can loop so average percentage viewed may exceed 100%.

### 3.5 Format landscape data (Metricool 2026 YouTube study, 799,718 videos, 71,177 accounts, US focus) [E3·V3]
- Shorts account for ~61% of measured views; Shorts traffic more than doubled YoY.
- Long-form views +76% YoY; long-form watch time +11% YoY; long-form engagement -45% YoY (per capture; interpret as engagement rate per view).
- Shorts average view duration "fell dramatically" (no figures).
- Sweet spot for long-form cadence: 2-4 videos/week for maximum views (vendor claim).
- Takeaway: Shorts are the reach engine; long-form is where watch time and monetization concentrate; engagement per view is declining as volume grows, so satisfaction/depth is the differentiator.

### 3.6 Shorts specifics
- Length now up to 3 minutes (since Oct 2024) [E2·V3·2026-12 / E5·V3]. Longer Shorts are not automatically better; hook quality governs distribution. Use <=60 s for entertainment/loop-driven content; 60-180 s only when each 10-15 s carries new information (story, tutorial, mini-doc).
- Loop design: end on a visual/verbal beat that connects to the first frame (cold-open sentence completed in last second), raising rewatch and average percentage viewed >100%.
- Metrics to read: viewed vs swiped away (hook), average view duration and percentage viewed (hold), subscribers gained, and shares. Benchmarks (vendor): >=70% viewed strong, <60% rework opening; do not mix up with average percentage viewed (vidIQ cites ~73.6% for its Shorts) [E5·V3]. Channel example in one guide: 26.6% viewed / 73.4% swiped away - typical splits can sit far below 70% for cold traffic, so internal benchmark first.
- Partner program: a reported change (unverified, single source) makes Shorts creators with 10M qualified Shorts views over 90 days eligible for ad and subscription revenue share from Feb 1, 2027 [E5·V3]. Verify before relying.

### 3.7 Ads (paid social) hook/hold metrics [E5·V3]
- Hook rate (thumb-stop) = 3-second video plays / impressions. Meta benchmarks: 20-25% baseline, 25% table stakes, >30% good, 40%+ elite (Taylor Sicard) [E5·V3].
- Hold rate definitions vary: ThruPlays / 3-second plays (Billo/Vaizle: 40-50% target, >=60% strong) vs "past the opening" (Taylor Sicard: <15% kill, 25% good, 35%+ elite). Label the formula in every report.
- TikTok measures hook from 2-second views so rates run higher; benchmark separately.
- Studio rule for ads: first frame must be a thumb-stopper (face + motion + problem statement), product within 3 s for DTC, captions on, native vertical, single CTA.

---

## 4. Hooks and packaging

### 4.1 Short-form hook rules (first 1-3 s)
Visual (frame 0 is the thumbnail of the feed):
- Open on motion, a face with clear emotion looking at/near the lens, or the outcome/most striking image; never a logo, fade-in, black frame, or a handshake "Hey guys".
- High contrast, subject large (face >=30% of frame height), one focal point.
- On-screen hook text at frame 0-1 (<=6 words), placed inside safe zone.
Verbal:
- Start the first word at 0.0-0.3 s; no throat clearing. State the payoff, the stakes, or a pointed question in <=12 words. Strip filler (Arabic: avoid long "بسم الله/أهلاً وسهلاً" intros in the hook; greet after the hook or in the caption).
Audio: voice dominant; any music <= -18 LUFS-ish relative to voice; one SFX on the hook beat optional.

Hook taxonomy (practitioner, with expected use) [E5·V3]:
| Type | Pattern | Best for |
|---|---|---|
| Outcome-first | Show result then "here is how" | Tutorials, transformations |
| Contrarian | "Everyone says X. They are wrong." | Commentary, education |
| Curiosity gap | Specific unanswered question | Explainers, stories |
| Stakes/challenge | "I tried X for 24 hours" | Entertainment |
| Direct address/problem | "If you struggle with X..." | Niche education, ads |
| Pattern disruption | Odd visual/sound at frame 0 | Faceless, ASMR-like |
| Social proof/number | "3 things that made me 1M" | Listicles |
| Cold-open mid-action | Start in the middle of the scene | Story, vlog |
No public study cleanly ranks these; test hooks via the viewed-vs-swiped metric across 5+ Shorts per type before concluding.

### 4.2 Long-form first 30 s
1. 0-5 s: state or show the promise (the thumbnail/title in motion). 
2. 5-20 s: stakes + credibility (why this matters/why trust us) via evidence, not self-praise.
3. 20-30 s: open the primary loop and preview the structure ("by the end you will know X; first, Y"). 
4. Deliver first payoff or visible progress by ~60 s. 
Do not: begin with the logo/animated intro, ask for subscribe, or read the sponsor.

### 4.3 Titles and thumbnails
Verified platform facts [E2·V3·2026-12]: Test & Compare lets creators test up to 3 thumbnails and titles (title testing rolled out to all creators after thumbnail testing); results are "Winner" or "Preferred" based on watch-time share; desktop Studio only; starting a new test overwrites prior results; results can vary run to run. No YouTube-official duration found (third-party guides say ~1-2 weeks).
CTR benchmarks [E5·V3]: typical channel CTR 2-10%, median ~4-5%; new videos on cold impressions often 2-5%; >10% rare and mostly on small-audience/browse-limited traffic. CTR falls as impressions scale; compare within similar traffic sources.
Design rules [E5·V3]:
- <=3 visual elements; one dominant subject; high contrast; faces with exaggerated, readable emotion (eyes visible) usually outperform abstract art for people-driven content, but not universally (test).
- Text <=3-5 words (Arabic: <=3-4 words, large bold font); title and thumbnail should add information to each other rather than repeat.
- Legible at 120x68 px (mobile feed size) - always preview small.
- Curiosity without lying; the thumbnail must be something the video visibly delivers within 60 s.
- Title: 40-60 characters, front-load the key term (Arabic titles likewise; check truncation on mobile); avoid ALL CAPS in Latin; avoid vague "you won't believe".
- Color: avoid blending with YouTube UI (red/white backgrounds blend in light mode; dark mode differs).
- CORRECTION from second pass (large-dataset evidence beats the earlier "faces usually win" line): 1of10's analysis of 300,000+ viral 2025 videos found thumbnails with and without faces "perform similarly" overall; faces helped only above a channel-size threshold and modestly; finance did better with faces, business worse; multiple faces beat a single face [E3·V3]. vidIQ's study of 500 breakout thumbnails across 30 niches (June 30 2026): 69% had a face (75% of the top 100, 80% of the top 50), 72% had overlay text with a median of 5 words, but most breakouts used <=3 words and 28% used no text at all; high contrast 56% overall but only 46% of the top 50; exaggerated expressions only 5%; the study measures breakout score vs channel median, not CTR [E3·V3]. Rule: faces are a strong default for people-led niches, not a law; test object-led and text-free variants.
- A/B logic: test one variable class at a time (emotion, subject, text, color) to learn.
Workflow: idea -> 10 title candidates -> 3 thumbnail concepts -> brief -> script built to deliver the winning promise.

---

## 5. Platform spec tables (Dec 2026)

Caution: tables merge platform-official facts with vendor guidance. Verified items are tagged. Everything else: confirm in the platform's upload UI before locking a template. Safe-zone numbers are third-party estimates; Meta/Google/TikTok publish safe-zone material mainly for ads.

### 5.1 Vertical short-form
| Spec | YouTube Shorts | TikTok | Instagram Reels |
|---|---|---|---|
| Aspect ratio | 9:16 (also 1:1, 4:5 accepted but treated as Shorts only if vertical/square and <=3 min) | 9:16 | 9:16 (feed grid crops to 3:4/4:5 preview) |
| Resolution | 1080x1920 | 1080x1920 | 1080x1920 |
| Max length | Up to 3 min; uploads max 1080p; title <=100 chars [E2·V3·2026-12] | In-app recording up to 10 min (most consistently reported); uploads reported as 30 min (TikTok-support paraphrase) or 60 min (Metricool, Android Authority); no official TikTok page could be fetched; ad (non-Spark) up to 10 min, Spark no restriction [E2·V3·2026-12 for ads; E5·V3 organic] | Reels up to 3 min since Jan 2025 (Mosseri); camera/upload up to 20 min since Nov 2025 but only Reels <=3 min are recommended to new audiences (in-app alert) [C: PetaPixel, Buffer, SMT; no Instagram Help page could be fetched] |
| Ideal length | 20-45 s loop-driven; 60-180 s only for story/tutorial | 15-45 s; 60 s+ for storytelling | 15-30 s; <=90 s |
| Frame rate | 24-60 fps; 30 default | 30 (60 ok) | 30 |
| Bitrate (1080p/30) | YouTube official SDR 1080p: 8 Mbps (24/25/30 fps), 12 Mbps (48/50/60 fps) [E2·V3·2026-12]; Shorts follow the same encode advice | ~6-8 Mbps [E5·V3]; TikTok ads need >=516 kbps, <=500 MB [E2·V3·2026-12] | ~5-8 Mbps [E5·V3] |
| Codec/container | H.264 or HEVC MP4, AAC-LC 128-256 kbps | MP4/MOV H.264 | MP4/MOV H.264, AAC |
| Loudness | -14 LUFS integrated target (YouTube normalizes, no up-gain); true peak <=-1 dBTP | -14 to -12 LUFS | -14 to -12 LUFS |
| File size cap | 256 GB generally | ~1 GB (auto-publish/ads) [E5·V3] | ~4 GB |
| Safe zone (center, 1080x1920 frame) | ~984x1500 central (one source); right ~120 px and bottom ~320-480 px covered by UI [E5·V3] | TikTok ads: safe zone varies by orientation, caption length and anchors; TikTok publishes a downloadable overlay file, with a SEPARATE RTL file for Arabic [E2·V3·2026-12]. Third-party: ~900x1492 (top 108, bottom 320, right 120, left 60) [E5·V3] | Third-party (Socialync/Evolve AMZ): top 14% (~269 px), bottom 35% (~672 px), sides 6% (~65 px) leaving ~950x979; a Lilach Bullock source says Meta asks the bottom 40% (768 px) be clear for ads with disclaimers [C; Meta page fetch returned only the title, so unconfirmed]. Use Ads Manager's yellow safe-zone overlay as the check |
| Universal conservative zone | Keep all text/faces inside 900x1400 centered; extra 80 px margin at bottom for Shorts description/channel row and Reels caption | | |

Rule: design once at 1080x1920 with a 900x1400 universal safe box, verify in each app's draft preview (TikTok "save to drafts" shows full overlay).

### 5.2 Long-form (YouTube)
| Item | Value |
|---|---|
| Aspect/res | 16:9; 1080p minimum, 4K (3840x2160) upload for better VP9/AV1 bitrate; 1440p for sharper compression |
| Frame rate | match source: 24/25/30; 60 for gameplay/sports |
| Bitrate (SDR upload, official YouTube Help table, fetched) | 8K 80-160 (std fps) / 120-240 (high fps) Mbps; 4K 35-45 / 53-68; 1440p 16 / 24; 1080p 8 / 12; 720p 5 / 7.5; 480p 2.5 / 4; 360p 1 / 1.5 [E2·V3·2026-12] |
| Audio (official) | AAC-LC, Opus or Eclipsa Audio; 48 kHz; mono 128 kbps, stereo 384 kbps, 5.1 512 kbps [E2·V3·2026-12]; loudness target -14 LUFS is practitioner convention [E5·V3] |
| Container/codec (official) | MP4, no edit lists, moov atom at front (fast start); H.264 High Profile, progressive, 2 consecutive B-frames, closed GOP of half the frame rate, CABAC, VBR, 4:2:0; encode at the recorded frame rate (24/25/30/48/50/60); deinterlace first [E2·V3·2026-12] |
| Thumbnails | 1280x720 (min 640 wide), 16:9, <=2 MB (JPG/PNG); 4K thumbnails recently allowed? verify |
| Shorts-in-long-form | 16:9 not eligible |
| Chapters | Timestamps in description; first at 0:00, >=3, >=10 s each |
| End screens | last 5-20 s; avoid dead air |

### 5.3 Other platforms
| Platform | Notes |
|---|---|
| Snapchat Spotlight | Commonly cited: 9:16, 1080x1920 ideal (540x960 minimum), 5-60 s, 15-30 s recommended; one source says the 5-60 s figure belongs to My Story uploads and that Snap publishes no universal Spotlight duration [E5·V3]. Saudi reach is very high: DataReportal late 2025 shows 25.3M Snapchat ad-reach users in Saudi, 89% of adults 18+ [E3·V3·2026-12] |
| X video | Free accounts: 140 s, 512 MB per X Help Center as cited by secondary sources; Premium: X Help pages disagree (older: <2 h at 1080p, 8 GB; newer: <4 h, 16 GB, 720p above 2 h) [E5·V3]; third-party: MP4/H.264, 1280x720 landscape common, up to 1920x1200, 30-60 fps. X's developer page fetch returned 402, help.x.com not fetched. Autoplay is muted so captions are mandatory [E5·V3] |
| Facebook Reels | Same as Reels; 85% sound-off claim is Meta-sourced but cited secondhand |
| Paid ads | TikTok Spark/in-feed: safe zone depends on ad format and caption length [E2·V3·2026-12]; 9:16 1080x1920 |

---

## 6. Captions and subtitles

### 6.1 Usage data
- Verizon Media / Publicis (2019 US survey, ~5,600 adults): 92% of mobile consumers watch with sound off in public spaces (per reports), 69% watch videos without sound in public; 80% of caption users are not hearing-impaired [E3·V3].
- Meta: "85% of Facebook video is watched without sound" (older, secondhand via Kapwing) [E5·V3]. 
- Treat these as direction, not 2026 truth. For YouTube long-form on TV (rising in Saudi, 12M+ connected-TV viewers cited by YouTube MENA) sound is on, and captions matter less than on mobile feed.
- Hypothesis for Arab audiences: public-space and work-hours mobile scrolling is sound-off; evenings/Ramadan nights on TV are sound-on. Test per channel.

### 6.2 Style rules (vertical)
- Word-by-word or 2-4 word chunk captions with active-word highlight ("Hormozi style"): popular with practitioners (Hormozi, Kallaway, Submagic/CapCut templates) [E5·V3]; direct causal evidence of retention lift is not public; plausible mechanisms: forced attention rhythm, signaling (Mayer), reduced reading load. Run A/B tests.
- Size: cap height >=5-6% of frame height (~70-90 px on 1080 wide for Latin; Arabic needs ~10-15% larger than Latin for same legibility because of diacritic/ligature complexity) [E5·V3].
- Max 2 lines, <=32 characters/line for Arabic chunks; <=3 words per chunk for emphasis style, up to ~7 words for sentence style.
- Position: lower-middle, between 55-72% of frame height from top (about y=1050-1380 px), above the UI zone; upper third for cases where the bottom is blocked by platform CTA overlays.
- High contrast: white/yellow fill with black stroke (>=6 px) or semi-opaque box; avoid colored text on busy backgrounds.
- Sync: caption on at the exact word onset; lead by 0-80 ms; avoid caption flashing faster than ~17 chars/second reading rate.
- Emoji: sparing; highlight key nouns in accent color (1 color).

### 6.3 Arabic RTL specifics [E5·V3]
- Use a font designed for Arabic screen display with full ligature/shaping support (e.g., IBM Plex Sans Arabic, Noto Naskh/Kufi Arabic, Cairo, Tajawal, Almarai, Readex Pro, IBM Plex Arabic; Thmanyah/Saudi brands use custom fonts). Avoid "Latin-first" fonts with fallback glyphs; avoid fake bold.
- Render text with a shaping engine (HarfBuzz/Libass/Skia); many cheap caption tools break connected letters when splitting per-letter animations. Never animate per-character in Arabic (breaks joining); animate per word or per line.
- Reverse word order checks: chunking must preserve right-to-left reading order; mixed Arabic + Latin/number strings require bidi markers (U+200F RLM) so punctuation does not jump sides.
- Tashkeel (diacritics): omit by default in captions (clutter; MSA readers and dialect audiences do not need them), except to disambiguate rare words or Quran quotes (render carefully, with correct text); there is no direct eye-tracking evidence found on diacritics in captions.
- Dialect vs MSA: spoken Gulf dialect captions should use a consistent Arabic orthography (Saudi/Gulf dialect spelled as spoken for casual/entertainment, Modern Standard for news/education). Do not auto-"correct" dialect to MSA in comedy/vlog.
- Digits: choose Eastern Arabic (٠١٢٣) or Western (0123) consistently; Gulf social media overwhelmingly uses Western numerals; use Western for stats and prices.
- Auto-captions: ASR (Whisper, ElevenLabs Scribe, YouTube) quality is acceptable for MSA, weaker for Gulf dialect and code-switching; mandatory human review pass. LLM-translated subtitles produce more fixations and reading time (+48% fixations, +81.5% reading time vs professional) [E1·V1].
- Bilingual: for global reach add English subtitle track (Fnjan: 21% used English subtitles) via YouTube subtitle upload (SRT/VTT) rather than burned-in.

---

## 7. Genre-specific retention patterns

| Genre | Typical pattern and levers | Rule |
|---|---|---|
| Education/explainer | Steady slope, spikes at demonstrations; drop at theory-heavy stretches | Segment (30-90 s), signal, pre-train terms, one diagram per claim, quiz-like loops; avoid redundancy text. |
| Documentary/storytelling | Higher AVD (long), plateau if narrative momentum; dips at exposition | Cold open on the most intense scene, chapters as acts, escalate stakes every 2-3 min, music as emotion layer. |
| Entertainment/challenge | High initial drop if premise unclear; stable with constant escalation | State the premise + stakes in 5 s, milestone structure (MrBeast: payoff each phase), visible progress. |
| Commentary/reaction | Dependent on opinion strength; drop on weak transitions | Strong thesis first, evidence beats, humor spikes, cut long clips. |
| Faceless (stock/AI visuals) | Retention hinges on narration + visual change; risk of "AI slop" fatigue and monetization policy on repetitive/inauthentic content (YouTube updated YPP "inauthentic content" language in July 2025) [K] | Original script and angle, human-quality voice, varied visual types, avoid reused template look. |
| Podcast/long conversation (Arab hit format) | AVD very long on TV; clips fuel Shorts | Full episodes on YouTube + 30-90 s clips; Thmanyah/Fnjan show format success. |
| Shorts/Reels news-ish | Fast hooks; text-driven | Headline hook in 1 s, 3-5 info beats. |
| Paid ads | Hook rate 25-30%+, hold rate 40%+ (Meta, vendor) | Hook variants x3 per concept; test 5 hooks per angle. |

---

## 8. Arab audience specifics

Evidence quality here is thin: mostly vendor/secondary. Verify with channel-level YouTube Studio data (Geography, Age, Time, Subtitles).

### 8.1 Consumption
- Saudi social-media identities: ~34.1M (Jan 2025, 99.6% of population, DataReportal); a Digital-2027 page reports 44.8M (Oct 2026, 127% of population) which exceeds population (identities, not people; page date anomalous) [E3·V3].
- Saudi Gazette (Aug 2026): TikTok usage 77.6% among females and 76.5% among males; YouTube reached 81.1% of males and 68.8% of females [E5·V3].
- StatCounter shares (Aug 2026): YouTube ~13.7% of social media page views in Saudi (share metric, not users) [E3·V3].
- University of Oregon document: Saudi Arabia and UAE rank 1 and 2 globally for TikTok reach relative to population; Saudi leads YouTube reach [E5·V3].
- Connected TV: YouTube MENA/Arab News cite >12M YouTube viewers in Saudi on connected TV and a shift from phones to TV [E5·V3]; implications: long-form (podcasts) plays on TV in evenings; design 16:9 with larger text, strong audio.
- Ramadan: viewing shifts to late evening/pre-dawn (suhoor); series, podcasts and TV-style content spike; Spotify named Fnjan the most-streamed podcast in MENA during Ramadan 2023 [E3·V3].
- Peak hours: no verified dataset found. Practitioner convention: evenings ~8 pm-1 am Gulf time (UTC+3), weekends (Fri/Sat); school/university schedules; Ramadan night (after iftar to suhoor). Verify with Studio "When your viewers are on YouTube".

### 8.2 Formats and why they work
- Long conversational podcasts (Thmanyah's Fnjan: record episode 110.8M views as of Aug 2024; 74% outside Saudi, 21% English subtitles) [E2·V3·2026-12]: authenticity, intimate interview, Arabic storytelling, cross-Arab appeal using accessible white dialect.
- Documentary-style explainers in MSA/light Gulf dialect (Thmanyah, Al Daheeh-style political/economic explainers), religious/self-development, cooking, comedy sketches in dialect, gaming (Arabic gaming one of the largest regional YouTube categories), football content, challenge/"experiences" vlogs, and Ramadan series.
- Dialect choice: Saudi/Gulf dialect for Gulf entertainment; "white" (simplified MSA-dialect hybrid) for pan-Arab reach; pure MSA for formal/news and kids. Egyptian dialect has outsized pan-Arab understanding (media exposure); Levantine for drama.
- Naming conventions: Arabic titles use short punchy phrases and often question forms; Arabic thumbnails: right-aligned/RTL composition, large Arabic text <=3-4 words, face looking left or right for directional flow (RTL viewers may scan right to left; test mirrored layouts).

### 8.3 Cultural sensitivities
- Religion: avoid disrespecting religious figures/symbols; Quran verses/hadith accuracy; music use (some conservative audiences prefer vocal-only/nasheed during religious content); Ramadan etiquette (no food/drink on camera in daytime scenes within public contexts in Saudi, avoid trivializing fasting).
- Politics: government criticism, regional conflicts, royal family, sectarian topics are red zones (legal exposure in KSA/UAE: cybercrime laws).
- Gender, family and modesty norms: attire, mixed-gender interactions, romance content, alcohol/gambling (prohibited imagery, advertiser-unfriendly).
- Language register: avoid profanity; regional jokes can offend (Egyptian/Gulf/Levant stereotypes).
- Local holidays: Saudi National Day (Sept 23), Founding Day (Feb 22), Eid; schedule content for them.
- Media licensing: Saudi "Mawthooq" / GCAM (General Commission for Audiovisual Media) licensing requirements for content creators and ads (background knowledge; verify current law).

### 8.4 Monetization (MENA)
- Estimates (vendor blogs; wide spread): Saudi CPM $4-10 (Fluxnote claims $4-18 in some guide), RPM $2-6 (Fluxnote Saudi $3-6, UAE $4-8, Egypt ~$0.8); Dynamoi aggregate 2026 Saudi RPM average $1.40 (one-month figure $1.76, Nov 2025) [E5·V3]. Shorts RPM tiny (Saudi ~$0.04 in one estimate).
- Planning: assume $1.5-4 RPM for Saudi-weighted Arabic long-form, $0.5-1.5 for pan-Arab/Egypt-heavy, higher with finance/real-estate/tech niches; sponsorship and product placement typically exceed AdSense for Gulf channels.
- An advantage: 74% of Fnjan viewers were outside Saudi, so geographic mix controls RPM; check Studio Revenue by Country.

---

## 9. Anti-patterns

1. Clickbait penalty: packaging that overpromises produces short AVD, low satisfaction survey scores, and eventually impressions suppression for the channel; YouTube states it measures satisfaction beyond watch time [E5·V3]. Test & Compare's watch-time metric also punishes empty clicks [E2·V3·2026-12].
2. Misleading hooks (promise in first 3 s not delivered): high initial retention then a cliff at the point viewers realize; Shorts viewed-vs-swiped may be high but follow-on satisfaction/share low.
3. Over-editing fatigue: too many effects/SFX/zooms produce habituation and cognitive overload (Lang LC4MP: fast pacing beyond capacity reduces encoding) [E1·V1]; violates coherence (d~0.86).
4. Ending cliffs, reconciled with the MrBeast memo. The memo says "The video endings must always be abrupt to protect retention" and "Don't ever signal the end of the video unless it's to build hype for the prize or payoff" [E5·V3]: that is about not telegraphing the end (no "in conclusion", no long outro) because viewers leave when they sense it. It does NOT mean ending before the promise is paid off. Operating rule: close the primary loop, deliver the last payoff, then stop within ~5-10 s (or hand off to a related video); never end mid-question, never tease a sequel instead of delivering, never run a 20-60 s "like/subscribe/thanks for watching" tail. Peak-end research [E1·V1] supports ending on the emotional peak.
5. Long intros/branding bumpers; sponsor first; "before we start..." 
6. Generic AI slop: repetitive scripts, template visuals, robotic voice (YPP inauthentic-content policy risk) [K].
7. Mixed-signal audience: switching language/genre with each video; destabilizes the recommender's per-viewer fit.
8. Metric myopia: optimizing CTR alone (clickbait), AVD alone (padding), or views post-Aug-2026 (first-frame inflation).
9. Ignoring sound-off and safe zones: captions hidden behind UI.
10. Arabic-specific: letter-by-letter animation breaking joins, unverified machine translation, mixed bidi text errors.

---

## 10. Evaluation loop (pre-release and post-release)

### 10.1 Pre-release
- Thumbnail/title: use Test & Compare in-platform after publish (it needs live traffic). Pre-publish: show candidates at 120x68 px, run 5-second "squint test" and a 5-person (ideally target-demographic) preference check; large focus groups add little for packaging relative to live testing.
- Script/cut checks (studio automation): hook-in-first-3s checklist, loop-open before 0:30, payoff map (every promise -> timestamp), Mayer lint (extraneous B-roll, text-over-narration redundancy), caption safe-zone render check, loudness check (-14 LUFS), cut cadence vs info density.
- AI-simulated audience critique: LLM personas can flag clarity, pacing and promise-payoff mismatches and are cheap, but reliability for predicting actual retention/CTR is unproven; no validated public study found; treat as a lint, not a forecast; calibrate by comparing its scores to actual retention on 20+ published videos before trusting any threshold.

### 10.2 Post-release metric schedule
| Time | Check | Action |
|---|---|---|
| 1-2 h / 24 h | Impressions, CTR (vs channel median same format), first-hour viewers vs subscribers vs browse; for Shorts viewed vs swiped away; 30-s retention | If CTR < 60% of median after ~2-5k impressions, launch Test & Compare / swap thumbnail; if 30-s retention low, repackage or note for next hook |
| 48 h-7 d | AVD and percentage viewed, retention graph shape (cliff points), traffic source mix, shares/sends, satisfaction (likes/dislike ratio, "Viewer feedback"), comments sentiment | Identify drop timestamps -> hypothesis; run title test |
| 28 d | Total views, returns (viewers who came back), subscribers gained per 1k views, revenue/RPM, search/suggested share long-tail | Update series playbook; decide sequels |
- Qualitative comment analysis: cluster comments (praise, confusion, requests, objections, dialect complaints); count "I came here for X" (package expectation) and "what is the song/where" (production); in Arabic keep dialect-aware sentiment (generic sentiment models mislabel sarcasm).
- Feed results into a "video learnings" table (hook type, thumbnail type, length, retention shape, outcome) so the director agent can compare against priors.

---

## 11. Agent instructions (for distillation into skills)

1. Packaging-first intake: require (a) target viewer, (b) one-sentence promise, (c) title + thumbnail concept, (d) target emotion, (e) payoff timestamp promise before scripting.
2. Script template (long-form): 0-5 s promise shown; 5-20 s stakes/credibility; 20-30 s loop + structure; first payoff <=60 s; re-hook every 60-120 s; peak at ~60-70%; end immediately after closing loops; 1 recommendation, no outro beg.
3. Script template (Short, 20-45 s): 0-1 s visual+verbal hook; 1-3 s stakes/question; body beats of 2-4 s; payoff; last-second loop link to first frame; <=6 words hook text; captions on.
4. Editing lint: every visual carries meaning (coherence); signal key points (highlight/zoom/label); no full-sentence on-screen text over narration in long-form; vary change types; change cadence tied to info density; no per-letter Arabic animation.
5. Safe-zone lint: text/faces in 900x1400 centered box on 1080x1920; verify in-app draft.
6. Audio lint: -14 LUFS, voice -12 to -16 LUFS short-term, music 12-18 dB under voice, no clipping.
7. Arabic lint: dialect declared; Western digits; bidi markers; shaping-safe font; human review of captions; English SRT track for global.
8. Evaluation: schedule checks at 2 h/24 h/7 d/28 d per Section 10; always compare against channel's own last-10 median of same format/length, never to global benchmarks alone.
9. Honest hook rule: automated check that every claim in title/thumbnail/hook is answered in the video and stamp its timestamp.
10. Escalation: if three consecutive videos show a cliff at the same point, rewrite the template (not the single video).
11. Metric hygiene: post Aug 24 2026 use "engaged views" / analytics views when comparing history; log which definition.
12. Content safety: apply Arab cultural checklist (Section 8.3) before render; flag politics/religion/music for human review.

---

## 12. Gaps and what could not be verified (do not treat as fact)
- No verified peak-hour data for Saudi/Gulf; no Arabic-specific sound-off percentage; no direct evidence for Arabic caption font size/diacritics; TikTok/Reels max durations and exact spec in Dec 2026 (sources conflicted); Shorts partner-program 10M threshold (single source); MrBeast memo is unverified-by-company; Test & Compare duration; ranking weights for TikTok.
- Not covered due to scope/time: Snapchat Spotlight official specs, X video official specs, Reddit sentiment pass (r/NewTubers etc.), Colin & Samir/Kallaway primary talks, vidIQ/1of10 raw datasets, Mayer principle effect sizes beyond coherence/signaling/redundancy. Recommended follow-up pass.

---

## 13. Second-pass additions (primary sources fetched Dec 9-10, 2026)

Tag format in this section follows RESEARCH-METHOD.md: [E1] peer-reviewed, [E2] official primary, [E3] large dataset with disclosed method (>=1000 items), [E4] >=3 independent practitioners, [E5] single/vendor/anecdote, [K] unverified background knowledge; suffix V1/V2/V3 volatility and verification month.

### 13.1 Academic primaries: what was actually verified

Mayer / cognitive load (fetched: Castro-Alonso, de Koning, Fiorella and Paas 2021, Educational Psychology Review 33(4):1379-1407, https://pmc.ncbi.nlm.nih.gov/articles/PMC7940870) [E1·V1·2026-12]:
- Spatial contiguity (put text/labels next to the thing they describe): Ginns (2006) d = 0.72 over 37 effect sizes; Schroeder and Cenkci (2018) g = 0.63 over 58 effect sizes. Both large.
- Segmenting: Rey et al. (2019) d = 0.35 (transfer) and 0.42 (retention). Learner pacing control: d = 0.45 transfer (significant), 0.19 retention (not significant).
- Dynamic vs static visuals: two meta-analyses, small overall advantage for dynamic.
- Signaling: four meta-analyses, small-to-large significant effects (exact values not in the fetched excerpt; Mayer 2021 median d = 0.70, 26 of 28 tests positive, from the Cambridge Handbook chapter seen in search results).
- Boundary conditions that matter for an editing pipeline: (1) expertise reversal, aids that help novices (signals, integrated text, redundancy removal) can neutralize or hurt experts, so a series for experts should drop hand-holding cues; (2) segment breaks must fall at logical idea boundaries, mid-sentence pauses are ineffective; (3) added signals such as a presenter's hand/pointer can hurt, prefer a signal that adds no new visual element (color highlight, bold, zoom); (4) these are learning-outcome effects at group level, not watch-time effects, treat as design priors to be tested against retention graphs.
- The PDF of Mayer's "Research-based principles for designing multimedia instruction" (UNH copy) could not be parsed by the fetch tool (compressed binary), so the per-principle table in Section 2.4 still depends on search-snippet medians for coherence, signaling and redundancy [E1, secondary], and K for pre-training/modality/personalization/voice/image statements. Do not hard-code effect sizes for those five.

Curiosity (Loewenstein, G. 1994, "The psychology of curiosity: A review and reinterpretation", Psychological Bulletin 116(1):75-98; confirmed bibliographic details via search; full text hosted at cmu.edu, not fetched) [E1·V1·2026-12]: curiosity is a "deprivation" state triggered by perceiving a gap between what one knows and what one wants to know. Golman and Loewenstein's later information-gap formalization: curiosity depends on the attention paid to the gap, and on one's prior knowledge (too little knowledge, no felt gap; complete knowledge, no gap). Design consequence encoded in Section 2.3 stands, but note the unfetched caveat: the "strongest when closest to closure" nuance is K.

Cuts and orienting (Lang): Lang, Geiger, Strickwerda and Sumner (1993), "The effects of related and unrelated cuts on viewers' memory for television: a limited capacity theory of television viewing"; found cuts elicit physiological and behavioral orienting responses; Lang's LC4MP (2006, Journal of Communication) models encoding, storage and retrieval as competing for limited resources; secondary summary (Wikipedia LC4MP, plus a Lang paper titled "When an edit is an edit: can an edit be too much?", Journal of Broadcasting and Electronic Media, 2000) indicates unrelated cuts do not reach memory especially when rapid, and that more edits raise orienting up to a point [E1 underlying papers, E5 as seen via secondary; primary PDFs not fetched, so the exact edit-rate threshold is K]. Meta-analysis of LC4MP exists (Huskey and colleagues; cognitive load, motivation, memory domains) [E1, seen via search only]. Operational reading: cuts that change to RELATED content (same topic, new angle) keep encoding; cuts to unrelated content reset context and cost memory.

Captions/eye-tracking: Abu-Rayyash and Lacruz 2025, 82 native Arabic speakers: GPT-4o subtitles produced 48% more fixations in the subtitle area, 56% longer fixation duration, 81.5% more time reading vs professional subtitles (https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12286245/) [E1·V3·2026-12]. A 2024 RealEye study found Spanish subtitles drew more fixations and longer reading time than Arabic ones, linked to language transparency [E5, secondary]. Thawabteh (UAEU) proposes Arabic typeface norms for subtitling (conceptual, no empirical sizes) [E1-conceptual]. No peer-reviewed study on Arabic short-form caption size or tashkeel was found [gap].

### 13.2 Official platform pages: what was fetched and what was blocked

Fetched and quoted [E2·V3·2026-12]:
- YouTube Help "Recommended upload encoding settings" (answer/1722171): MP4, fast start, no edit lists; H.264 High, progressive, 2 consecutive B-frames, closed GOP = half the frame rate, CABAC, VBR, 4:2:0; SDR bitrates 1080p 8/12 Mbps, 1440p 16/24, 4K 35-45/53-68; audio AAC-LC/Opus/Eclipsa at 48 kHz, stereo 384 kbps. Exact table is in Section 5.2.
- YouTube Help "Shorts" (answer/10059070): "up to 3 minutes", vertical uploads, max resolution 1080p, title <=100 chars; March 31 2025 view-counting change (start or replay, no minimum watch time; old metric renamed "engaged views"; YPP and ad revenue share based on engaged Shorts views); the page states Shorts YPP eligibility needs 1,000 subscribers and 10 million qualified Shorts views in 90 days. This resolves the earlier "10M threshold single source" item: it is on the official page (as a stated requirement path), but the Feb 1 2027 date from the news item remains unverified.
- YouTube blog "engaged views" (Aug 2026): first-frame view definition for all formats from Aug 24 2026.
- YouTube Help "Measure key moments for audience retention" (answer/9314415): Intro = % still watching after 30 s; Typical retention compares with your 10 latest videos of similar length; "See more" compares with all YouTube videos of similar length; key moments require video >=60 s and >=100 views; data lags 1-2 days; retention report is per video.
- YouTube Help "Impressions and CTR FAQ" (answer/7628154): half of all channels and videos sit between 2% and 10% CTR; newer (<~1 week) or <100-view videos vary more; very high impression counts such as Home lower CTR; smaller loyal audiences often show higher CTR and AVD; "clickbait" (high CTR with low AVD) can reduce recommendations and impressions; do not run multiple thumbnail/title tests on the same video outside Test and Compare because traffic sources vary; wait for substantial impressions.
- TikTok Ads "Video ad specifications": non-Spark ads 9:16 >=540x960 recommended, 16:9 >=960x540, 1:1 >=640x640; formats mp4/mov/mpeg/3gp/avi; up to 10 minutes; <=500 MB; bitrate >=516 kbps; Spark Ads follow the organic post, no duration restriction, captions limited to 4 lines; safe zone depends on orientation, caption length and anchors, with a separate RTL (Arabic) safe-zone file. Practical consequence: ask for the Arabic RTL overlay template, because the right-side action stack and caption block mirror in RTL locales [E2].
- Meta pages (facebook.com/business/help/..., help.instagram.com/...) returned only titles, the Ads Guide URL returned 404: Meta safe-zone percentages and Reels organic limits could not be confirmed from Meta. Best available [E5]: top 14%, bottom 35%, sides 6% (Socialync, Evolve AMZ), bottom 40% when ad has disclaimer (Lilach Bullock); Reels up to 3 min since Jan 2025 (Mosseri via Social Media Today), up to 20 min camera/upload since Nov 2025 (PetaPixel, BetaNews), only <=3 min eligible for recommendation to new audiences with an in-app alert (Buffer, Kapwing).
- X developer docs 402, Snap business help 404: X and Snap specs remain secondary [E5].

Resolution of the TikTok/Reels duration conflict: for TikTok ADS the official limit is 10 minutes (non-Spark) [E2]; for ORGANIC TikTok no official page was fetchable, in-app recording 10 minutes is the most consistent claim and upload limits of 30 or 60 minutes appear in different secondary sources [E5, treat as unknown, default design for <=3 min anyway]. For Reels the real constraint is distribution, not upload: >3 minutes loses recommendation to non-followers [E5·V3, Buffer 2.7M-reel dataset and in-app alert].

Reels length data (Buffer, 2,730,166 Reels for reach, 2,463,999 for engagement, Jan 1-Aug 15 2026; each account vs its own baseline; correlational) [E3·V3·2026-12]: reach vs baseline: 90-179 s +7.4%, 30-59 s +2.7%, 60-89 s +1.6%, 15-29 s -0.9%, <15 s -1.5%, >=180 s -49.3% (and 45.9% fewer views). Engagement rate vs baseline: >=180 s +2.65 points (highest). Interpretation: for reach target 30-179 s with a hook strong enough to sustain; do not exceed 180 s for discovery.

YouTube Shorts ranking statements (Todd Sherman, Shorts product lead, Aug 2023 Q&A, via TechCrunch) [E5·V3, dated]: Shorts and long-form use different recommendation logic; Shorts may test a video on a seed audience, then grow or fade; no ideal length, "as long as the story requires"; Shorts to stay focused on <=60 s at that time (superseded by 3-min limit); at that time the first frame alone did not count as a view (superseded Mar 31 2025); posting time and posting volume do not matter except for news freshness; custom thumbnails largely unnecessary for Shorts; do not delete-and-repost. "Viewed vs swiped away" definition quoted by multiple sources as the share of times viewers watched vs swiped [E5], no official cutoff.

Caption/sound data refresh (Kapwing 2026 compendium, fetched) [E5·V3 unless noted]: Kapwing first-party platform data: share of exported videos with subtitles 38% (2024) to 51% (2026) across 4.6M+ subtitle jobs a year; Verizon/Publicis 2019 n=5,616: 69% watch without sound in public places, 80% more likely to watch to the end with captions; Digiday 2016: ~85% of views for some major Facebook publishers were sound-off; Netflix April 2025: nearly half of US viewing hours with subtitles on; AP-NORC 2025: 33% of Americans always/often use subtitles, 40% of under-45s; YPulse 2023: 59% of Gen Z; Facebook (older) captioned video ads +12% average view time; Discovery Digital Networks: captions +7.32% YouTube views (13.48% in first 14 days). Controlled test (Instapage, two months alternating captioned/uncaptioned): +5% total view time, +3% viewers, +16% reach [E5]. Vendor claim of 18-23% gain for word-highlight captions has no disclosed method [E5, do not use as a rule].

### 13.3 Practitioner primaries

MrBeast production handbook (text read via Alexander Jarvis page; leaked, authenticity unconfirmed by the company) [E5·V3·2026-12]:
- "The first minute of each video is the most important minute of each video." Example: a video with 60M viewers lost ~21M in the first minute, 39M remained; a better opening would have kept ~20M more (the memo's own estimate, interpret as aspirational). 
- "If we can get them to watch the first half of the video there's a very high chance they'll watch to the end."
- AVD and average view percentage: "The longer people watch, the better a video will do." Two similar-length videos with 120M vs 45M views: the bigger kept viewers 1 min 38 s longer.
- Minutes 3-6 are the second critical stretch; re-engagement segments are placed around the 3-minute and 6-minute marks; keep that stretch "simple" and stimulating ("The simpler the better"); "No dull moments".
- Titles/thumbnails: "set the expectations", staff must know them before producing; CTR defined as clicks/impressions with a 10% illustration; make titles more extreme ("I Survived" over "I Spent").
- Endings abrupt; do not signal the end unless building hype for the payoff.
- Brand deals are "content", treated as such they boost retention.
- Average length of the last 100 videos: 818 s (about 13 min 37 s).
Decision: these are the best available inside view of a top channel's logic and match the YouTube-official Intro guidance, but one channel's process is an [E5]; use as defaults, not mandates. The 1-3 / 3-6 / 6-end zone structure and the 3 and 6 minute re-engagement beats are adopted in Section 13.5 as testable defaults.

Paddy Galloway (via Colin and Samir "The New Rules of YouTube", Creator Science, Transcript Desk edited transcripts) [E5·V3]: packaging is the highest-leverage lever ("the difference between a million views and 28 million views is how you package it"); viewers should get immediate confirmation of the title/thumbnail promise in the first seconds; thumbnails must be simple enough to read while scrolling; proxy test: if the first ~30 s of a long-form video works as a standalone Short cut, the hook is strong; a "click-and-watch" framework pairs packaging with retention. The "thumbnails are 50% of success" figure is secondhand and unverified.

Kallaway (Social Growth Engineers; transcript summaries of "Copy This Hook, It'll Blow Up Your Social Media") [E5·V3]: 3-part hook formula: context lean-in (establish topic/who), scroll-stop interjection (pattern break or sharp claim), contrarian snapback (flip expectation); also a "desire-based hook" (relatable character + dream outcome) for conversion. Treat as a taxonomy to A/B test, not as proven.

Colin and Samir (compiled advice from pro creators): sections on re-engagement hooks for long-form retention, authenticity, weekly consistency [E5, no numbers extracted].

1of10 and vidIQ datasets: see Section 4.3 correction. 1of10 "Thumbnail trends 2026" (outliers beating own average CTR by 3x+; no sample size disclosed): saturated 3-color palettes with one neon/high-saturation color, face-forward exaggerated expression, less text than 2023, AI-made thumbnails now match human quality (advantage is variant speed), thumbnails must survive ~120 px width, majority mobile [E5, vendor]. vidIQ attributes to 1of10 and ThumbnailTest that thumbnails with <=3 words beat 4+ words on average CTR [E5]. 1of10 "biggest thumbnail/title study" summary: 323,000 videos and 62.6 billion views [E3·V3 by sample size, method seen only via a secondary summary, so use cautiously]. YouTube's own caution: half of channels sit at 2-10% CTR [E2].

Reddit: www.reddit.com is blocked for the fetch tool in this environment; no r/NewTubers or r/PartneredYoutube thread numbers could be retrieved. Search surfaced only vendor and Help pages. Practitioner retention numbers below therefore come from vidIQ/AIR/Uppbeat guides [E5], not threads. Open task for a session with Reddit access.

### 13.4 Arab market addendum (English and Arabic searches)

DataReportal "Digital 2026: Saudi Arabia" (published 8 Nov 2025, data Oct 2025, fetched) [E3·V3·2026-12; figures derive from platform ad-reach tools, so "users" can exceed population or adult counts]:
| Metric | Value |
|---|---|
| Internet users | 34.4M (99.0% penetration) |
| Social media user identities | 38.6M (111% of population, +17.7% YoY) |
| YouTube ad reach | 27.5M (79.2% of population, 80.0% of internet users); 59.0% male, 41.0% female adults |
| TikTok ad reach (18+) | 38.6M (154.3% of 18+ population: an artifact of ad-tool counting, do not read as people); 60.9% male, 39.1% female; +5.81M YoY |
| Instagram ad reach | 18.2M (52.4% of population; 71.0% of adults 18+); 58.9% male |
| Snapchat ad reach | 25.3M (72.9% of population; 89.0% of adults 18+); 55.5% male, 43.5% female |
Reading: YouTube reaches ~4 in 5 people, Snapchat is bigger than Instagram, TikTok ad reach is the largest and fastest growing; audiences skew male (59-61%) on YouTube/TikTok. Plan Arabic-first content for Gulf male-skewed topics and test female-skewed formats separately.
Other Arabic-language and regional sources [E5·V3]: Al Watan (Arabic) reports Saudi users lead Gulf peers on YouTube use without a precise count; Gulf News: TikTok adds SAR 3.9bn to Saudi economy and 25,000 jobs; Arab News citing YouTube internal data: 95.8% of Saudi population uses the platform (claim; conflicts with DataReportal's 79.2% ad reach, difference is definition: "uses" vs ad-eligible reach). Saudi Gazette (Aug 2026): TikTok usage 77.6% of women and 76.5% of men; YouTube 81.1% of men and 68.8% of women.
Google/YouTube MENA first-party [E5·V3, interested party]: Kantar study (Oct 2024 post): viewers in Saudi and UAE overwhelmingly pick YouTube as the one platform to keep for a year; 85% of Saudi viewers feel a strong connection with YouTube creators (vs 78% for other platforms); 86% of Saudi viewers say YouTube plays a key role in purchase decisions; CTV reach over 12M adults in Saudi (May 2024). Think with Google Ramadan 2026: 56% of MENA viewers streamed more during Ramadan than any other time; 71% say Ramadan ads overwhelm them, 92% still receptive; 86% of Saudi viewers cite YouTube as primary Ramadan shopping guide; most browsing/shopping/decisions happen 8 PM-2 AM; 38% of engagement after Taraweeh prayers; 24% peaks before pre-dawn suhoor; Home Centre campaign +50% reach, +145% conversion, 56M views.
YouTube MENA 2025 year-end (Arabic page, fetched) [E2 for the list, V3]: top creators listed: MrBeast (453M), Abu Rany (8.6M, Gaza daily life), Al Hassan Adel (12.1M, entertainment/pranks), ShoNgxBoNg (21.2M+, gaming), Faisal Al-Saif / UTD Saudi (8.6M, Saudi tech reviews, first local tech creator on the list in five years), Abofla (47.8M, marathon gaming streams/fundraising records), Reda El Masry (4.42M), Abu Noah (13.4M, gaming/comedy), Sakhr (4.3M, Gaza), Um Saif (19.9M, short family sketches). Trending topics 2025: AI (Veo 3, Nano Banana), Labubu, Squid Game S3, Lamine Yamal, Raphinha, Grow a Garden, Blue Lock, Ramadan 2025, Eid al-Adha, brainrot. Takeaway: gaming, family/sketch comedy, authentic daily-life documentary, and Arabic tech reviews dominate; AI-meme and football/anime trend topics move fast.
Posting time (Arabic search) [E5]: no Saudi dataset found; Arabic SEO blogs say activity peaks after Maghrib prayer into the late evening, Thursday-Saturday differ from weekdays, Ramadan shifts to after Taraweeh. Official YouTube (Aug 2023 Shorts Q&A) says posting time does not matter for Shorts except news freshness [E5, dated]. Default: publish long-form 1-3 hours before the evening peak (about 5-7 PM Riyadh) so early CTR data builds, then verify with Studio's "When your viewers are on YouTube".
Fnjan record (Guinness) [E2·V3]: 110,789,073 views at 20 Aug 2024; 74% of views from outside Saudi Arabia; 21% watched with English subtitles; Thmanyah's Finjaan is the Arab flagship for the long-podcast-on-YouTube format; Think with Google notes podcast viewing on YouTube rises in Ramadan.

### 13.5 Retention-engineering checklist (timestamped; runnable by an AI reviewer)

Each item is a binary check the agent runs on the script, rough cut and final export. Thresholds are defaults [E5/E4] to be recalibrated from the studio's own retention graphs after 20+ videos.

LONG-FORM (YouTube, 16:9)
- T-minus (before scripting): package locked (title, thumbnail concept, one-sentence promise, target emotion). Check: promise sentence <=15 words; thumbnail and title each add different information; thumbnail legible at 120 px width.
- 0:00-0:03: first frame is meaningful (no black, no logo); first spoken word within 0.5 s; the visual shows the promise or its most striking evidence. Fail if: logo/intro bumper, "hey guys", sponsor, or unrelated B-roll.
- 0:03-0:15: promise restated or visibly demonstrated; stakes stated ("what you will lose/gain"); one open loop created that the title/thumbnail already implied. Fail if the video has not shown the thumbnail's key object/claim by 0:15. Visual change at least every 3-6 s for talking head [E5 heuristic].
- 0:15-0:30: credibility element (evidence, number, demo, access) not self-praise; roadmap of 1 sentence (optional); no subscribe request; first mini-payoff or surprise teased with a concrete detail. Target: >=60% still watching at 0:30 as the operating floor, with 65-70% for packaging-matched topics (see 13.7); YouTube's own list calls >=50% "above typical intro" [E2/E5].
- 0:30-1:00: first payoff delivered or visible progress; end of the "most important minute" (MrBeast) [E5]; no sponsor, no housekeeping. Check: at least one new piece of information or visual state every 10-15 s.
- Every 60-90 s: one micro-loop closes and one opens (re-hook): reveal, escalation, reversal, new question, or a visual/format change. Place the planned stronger re-engagement beats at about 3:00 and 6:00 (MrBeast memo default) [E5].
- Every chapter boundary: segmenting cue (chapter title card or verbal transition), signaling of what is new [E1].
- Informational density check (per minute): <=1 core new idea per 20-30 s for novices; remove any visual element that does not carry a claim (coherence d~0.86) [E1].
- Mid-video (40-60%): peak moment planned (strongest surprise or emotion); sponsor/CTA only after a payoff, never right before a known dip.
- Final 60 s: close the main loop; deliver last payoff; no signaling of the end beyond what builds the payoff; <=10 s of wrap-up; one related-video handoff. Avoid dead-air end screens longer than 20 s.
- Post-render: audio loudness -14 LUFS integrated, peaks <=-1 dBTP; captions burned-in for reuse clips; chapters timestamps; subtitle tracks Arabic + English.

SHORT-FORM (Shorts/Reels/TikTok, 9:16)
- 0:00-0:01: frame 0 is the thumbnail of the feed: motion or face with emotion or the outcome; hook text <=6 words inside the safe box; first word spoken by 0.3 s.
- 0:01-0:03: payoff promise or sharp question in <=12 spoken words; no greeting; viewed-vs-swiped target >=70% viewed (default), <60% triggers a hook rewrite [E5].
- 0:03-0:10: first evidence/step; a visual change every 1.5-4 s; captions on, 2-4 word chunks.
- 0:10-end: one idea per beat of 2-4 s; no filler; payoff at 70-85% of runtime; final line completes the cold-open sentence for a loop (watch for average % viewed >100%).
- Length: 15-45 s default; 45-90 s only with escalating beats; 90-179 s for story/tutorial (Buffer: best Reels reach 90-179 s but correlational) [E3]; never >180 s on Reels.
- Safe box: 900x1400 centered; 3 apps check in drafts.

AD VARIANTS: hook <=2 s, product/problem in 3 s, 3 hook variants per concept, measure 3-s plays/impressions (hook rate) and ThruPlays/3-s plays (hold) with the formula stated.

### 13.6 Packaging generation and scoring procedure (AI-runnable)

Step 1, brief (inputs): audience segment (e.g., Saudi male 18-34 gaming), promise sentence, evidence asset available (screenshot, number, person, object), target emotion, format (long-form/short), language register (Gulf dialect / white / MSA).
Step 2, generate 12 title candidates across 6 patterns (outcome-first, numbers, contrarian, curiosity-gap, challenge/stakes, "how I/why X"), each 40-60 characters (Arabic: check truncation on mobile preview), no ALL CAPS in Latin, no unanswerable vagueness. Include 2 candidates that are intentionally literal.
Step 3, generate 6 thumbnail concepts as structured specs: subject (face/object/scene), expression/emotion, <=3 elements, text 0-3 words (Arabic text <=3-4 words, high contrast, right-aligned), palette (<=3 colors, one saturated), composition (rule of thirds, RTL-aware), what the thumbnail promises vs what the video shows at <=60 s.
Step 4, score every title/thumbnail PAIR with this rubric (0-5 each; weights from evidence strength):
1. Promise clarity (weight 3): can a stranger state the video's promise in one sentence after 1 s of seeing it? [E2-aligned with Intro guidance]
2. Curiosity gap quality (weight 3): specific, answerable, credible gap, not vague [E1 Loewenstein].
3. Deliverability (weight 4, VETO if <3): is the key claim/object visibly delivered within 60 s? Anti-clickbait guard [E2: clickbait lowers recommendations].
4. Information complementarity (weight 2): title adds info the thumbnail lacks and vice versa.
5. Mobile legibility (weight 2): readable at 120x68 px; <=3 elements; contrast [E5].
6. Emotional salience (weight 2): one clear emotion; faces/expressions where niche-appropriate (not mandatory) [E3 mixed].
7. Audience fit (weight 2): dialect/register, cultural sensitivity pass (Section 8.3).
8. Distinctiveness vs the feed (weight 1): differs from last 5 uploads and top competitors (palette/composition) .
Total weighted score max = 19 x 5 = 95; require >=65 and Deliverability >=3; keep top 3 pairs.
Step 5, AI-persona simulation is allowed only as a lint: run 5 persona critiques (target viewer, skeptic, competitor channel owner, parent/elder norm check, non-native Arabic reader) and flag low promise clarity or misread text; record predicted ranking.
Step 6, live test: publish with YouTube Test and Compare using the top 3 variants (the winner is picked by watch-time share, labeled Winner or Preferred); do not stack outside tests [E2]. For Shorts, A/B testing is unavailable (per the Instapage/ContentStudio-type coverage); post sequential variants on different days and compare viewed-vs-swiped and subscribers per 1k views [E5].
Step 7, calibration loop: store (predicted score, actual CTR percentile vs channel last-10 median, 30-s retention, AVD%, satisfaction signals) per video; after 20 videos compute Spearman correlation between score and outcome; if |rho| < 0.3 retire the rubric weights and rebalance. This is the only way to learn whether the AI critique has predictive value, because no validated public study of LLM-persona forecasting of CTR/retention was found [gap].

### 13.7 Contradiction resolved: first-30-second retention floor

Claims: YouTube Help (via search quoting the retention/Intro page): videos with >=50% of the audience still watching at 30 s appear in the "above typical intros" list [E2·V3, relative to your comparison set]; vidIQ: aim for >=60% past 30 s, strongest hooks >65% [E5]; other creator guides: 70%+ is "a strong position" [E5]; AIR notes many guides quote 60-65%, higher than YouTube's own mark [E5]. Decision: these measure different things. YouTube's 50% is a relative "typical" marker (and depends on traffic source: browse/home viewers are less committed than subscribers/search); creator-guide 60-70% are aspiration bands. Operating rule for the studio: (a) alarm floor 50% (below = package/hook failure, rewrite), (b) default target 60% for cold browse traffic, (c) stretch 70%+ for subscriber/search-heavy or short-promise videos, (d) always compare to the channel's own last-10 typical band that Studio displays. Log in CONTRADICTIONS.md as "30-s retention floor: 50 (YouTube typical) vs 60 (vidIQ) vs 70 (practitioners); resolved as 50 alarm / 60 target / 70 stretch, 2026-12".

Other contradictions logged: (1) faces: earlier practitioner consensus "faces win" vs 1of10 300k-video dataset "similar": resolved to "default yes for people-led niches, test"; (2) MrBeast "abrupt endings" vs peak-end satisfaction: resolved to "no telegraphed outro, but payoff first"; (3) TikTok upload max 10/30/60 min: unresolved, unofficial; (4) Saudi YouTube reach 95.8% (YouTube internal via Arab News) vs 79.2% (DataReportal ad reach): definitional; use DataReportal for reach planning; (5) Shorts "first frame counts as a view" (2023: no; 2025/2026: yes); (6) redundancy principle (Mayer, d~0.10) vs sound-off captions: captions are the narration channel when sound is off.

---

## 13b. Gaps and unverified (updated second pass)

- Not fetchable: Meta Ads Guide/Help (safe zone percentages, Reels organic limits), Instagram Help, TikTok organic support pages, X developer/help pages, Snap business help, Reddit; so Reels/TikTok organic/X/Snap specs stay [E5].
- Not parsed: Mayer principle PDF (binary), Loewenstein 1994 full text, Lang 1993/2000 full text: edit-rate thresholds and per-principle effect sizes beyond coherence/signaling/redundancy/spatial contiguity/segmenting are [K].
- Not found: verified Saudi/Gulf hourly peak data (only Think with Google Ramadan 8 PM-2 AM, 38% post-Taraweeh, 24% pre-suhoor); Arabic-specific sound-off rate; Arabic short-form caption size/diacritics evidence; official 2026 TikTok ranking weights; validated accuracy of AI-persona thumbnail critique; Shorts Feb 1 2027 monetization date (single secondary source).
- YouTube "above typical intros >=50%" wording came from a search snippet of YouTube Help pages, the retention Help page fetched did not repeat it: treat as [E2-snippet].
- MENA RPM/CPM numbers are vendor estimates ([E5]); Saudi RPM planning range $1.4-6 is wide because sources conflict.
- MrBeast handbook text is a secondary transcription of a leaked document.
- Colin and Samir, Galloway and Kallaway material is from edited transcripts/summaries, not the original audio/video.

---

## 14. Sources (accessed Dec 2026 unless noted)
Platform-official:
1. YouTube Blog, "Engaged views explained" - https://blog.youtube/inside-youtube/engaged-views-youtube-explained/ (view redefinition, effective Aug 24, 2026)
2. YouTube Help, "How engagement metrics are counted" - https://support.google.com/youtubecreatorstudio/answer/2991785
3. YouTube Help, "A/B test titles & thumbnails" - https://support.google.com/youtube/answer/16391400
4. YouTube Help, "Test & compare thumbnails" - https://support.google.com/youtube/answer/13861714
5. YouTube Help, "Measure key moments for audience retention" - https://support.google.com/youtube/answer/9314415
6. Guinness World Records, Fnjan most-viewed podcast episode (Aug 2024) - https://www.guinnessworldrecords.com/news/2024/8/saudi-podcast-episode-tops-global-youtube-charts-with-over-100-million-views
Datasets / news:
7. Tubefilter, Metricool YouTube study (Aug 3, 2026) - https://www.tubefilter.com/2026/08/03/youtube-shorts-long-form-study-metricool/amp/
8. Tubefilter, first-frame view counting (Aug 18, 2026) - https://www.tubefilter.com/2026/08/18/youtubes-now-counting-public-views-from-the-first-frame-hoping-inflated-numbers-will-help-creators-negotiate-brand-deals/
9. DataReportal, Digital 2026/2027 Saudi Arabia - https://datareportal.com/reports/digital-2026-saudi-arabia ; https://datareportal.com/reports/digital-2027-saudi-arabia
10. Saudi Gazette (Aug 2026) - https://saudigazette.com.sa/article/664123/saudi-arabia/whatsapp-dominates-saudi-arabias-messaging-landscape-with-over-94-users
11. StatCounter Saudi social media share - https://gs.statcounter.com/social-media-stats/all/saudi-arabia
12. Arab News / YouTube MENA coverage - https://www.arabnews.pk/node/2598185/media ; https://www.arabnews.pk/node/2599758/media
13. Search Engine Journal, YouTube recommendation system 2025 - https://www.searchenginejournal.com/how-youtubes-recommendation-system-works-in-2025/538379/
14. PPC Land, "subscribers skip 90% of uploads" - https://ppc.land/subscribers-skip-90-of-uploads-in-their-feed-youtube-director-says/
15. Verizon/Publicis caption study via 3Play - https://www.3playmedia.com/blog/verizon-media-and-publicis-media-find-viewers-want-captions/ ; Kapwing subtitle statistics - https://kapwing.com/resources/subtitle-statistics
Research:
16. Mayer multimedia principles chapters and meta-analyses - https://www.doi.org/10.1007/S10648-018-9456-4 ; https://pmc.ncbi.nlm.nih.gov/articles/PMC7940870 ; https://www.unh.edu/teaching-learning-resource-hub/sites/default/files/media/2023-06/itow-research-based-principles-for-designing-multimedia-instruction-mayer.pdf
17. Abu-Rayyash and Lacruz, eye tracking of LLM vs professional Arabic subtitles (2025) - https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12286245/
18. Loewenstein (1994) "The psychology of curiosity" Psychological Bulletin; Lang LC4MP; Berger and Milkman (2012) - background knowledge, not re-fetched.
Vendor/practitioner (low-to-medium confidence):
19. vidIQ retention and Shorts algorithm - https://vidiq.com/blog/post/increase-audience-retention-youtube/ ; https://vidiq.com/blog/post/youtube-shorts-algorithm/
20. Shortimize Shorts retention - https://www.shortimize.com/blog/youtube-shorts-retention-rate
21. ContentStudio Shorts analytics - https://contentstudio.io/blog/youtube-shorts-analytics-guide
22. Billo, Madgicx, Taylor Sicard hook/hold rate - https://billo.app/blog/hook-rate/ ; https://madgicx.com/blog/hook-rate-and-hold-rate ; https://taylorsicard.com/blog/meta-ads-creative-benchmarks-2026
23. SocialPilot / SEJ Instagram ranking (Mosseri Jan 2025) - https://www.socialpilot.co/blog/instagram-reels-algorithm ; https://www.searchenginejournal.com/instagram-algorithm-shift-why-sends-matter-more-than-ever/521389/
24. Safe zones: Adaptly - https://adaptlypost.com/blog/social-media-safe-zones-2026-complete-guide ; Reap - https://reap.video/blog/short-form-video-safe-zones ; Kapwing TikTok preview - https://www.kapwing.com/video-editor/tiktok/safe-zone
25. TikTok specs: Sked Social - https://skedsocial.com/blog/tiktok-video-size-guide ; HeyOrca - https://www.heyorca.com/blog/tiktok-media-specs-best-practices-2026
26. MENA RPM: Fluxnote - https://fluxnote.io/guides/youtube-middle-east-rpm-2026 ; Dynamoi - https://dynamoi.com/data/youtube-adsense-rpm/sa
27. MrBeast leaked handbook coverage: Tubefilter - https://www.tubefilter.com/2024/09/17/mrbeast-internal-production-guide-leaked-key-points/ ; Simon Willison - https://simonwillison.net/2024/Sep/15/how-to-succeed-in-mrbeast-production/
28. AIR Media-Tech 2026 algorithm updates - https://air.io/en/trending/youtube-algorithm-in-2026-month-by-month-changes-that-affect-your-views

Second-pass sources (fetched or searched Dec 9-10, 2026):
29. YouTube Help, Recommended upload encoding settings (fetched) - https://support.google.com/youtube/answer/1722171
30. YouTube Help, Shorts (3 min, Mar 31 2025 view change, YPP 10M) (fetched) - https://support.google.com/youtube/answer/10059070
31. YouTube Help, Impressions and CTR FAQ (fetched) - https://support.google.com/youtube/answer/7628154
32. YouTube Help, Measure key moments for audience retention (fetched) - https://support.google.com/youtube/answer/9314415
33. TikTok Ads, Video ad specifications incl. Arabic RTL safe zone file (fetched) - https://ads.tiktok.com/help/article/video-ads-specifications
34. Castro-Alonso et al. 2021, Educational Psychology Review (fetched) - https://pmc.ncbi.nlm.nih.gov/articles/PMC7940870
35. Loewenstein 1994 bibliographic record and Golman and Loewenstein - https://stafforini.com/works/loewenstein-1994-psychology-curiosity-review/ ; https://www.cmu.edu/dietrich/sds/docs/golman/Information%20Gaps--Golman%20and%20Loewenstein.pdf
36. LC4MP overview (secondary) - https://www.wikipedia.org/wiki/LC4MP ; Lang 2006 record - https://experts.illinois.edu/en/publications/the-limited-capacity-model-of-motivated-mediated-message-processi/
37. Buffer, 2.7M Reels length study (fetched) - https://buffer.com/library/instagram-reels-length
38. PetaPixel, 20-minute Reels (Nov 25 2025) - https://petapixel.com/2025/11/25/instagram-updates-camera-so-you-can-film-20-minute-reels ; Social Media Today, 3-minute Reels - https://www.socialmediatoday.com/news/instagram-officially-expands-reels-length-to-3-minutes/737766/
39. TechCrunch, YouTube Shorts algorithm Q&A (Aug 25 2023, fetched) - https://techcrunch.com/2023/08/25/youtube-demystifies-the-shorts-algorithm-views-and-answers-other-creator-questions/ ; TechCrunch, Shorts view counting change (Mar 26 2025) - https://techcrunch.com/2025/03/26/youtube-is-changing-how-youtube-shorts-views-are-counted
40. Search Engine Journal, 1of10 faces study - https://www.searchenginejournal.com/do-faces-help-youtube-thumbnails-heres-what-the-data-says/563944/
41. vidIQ Research, thumbnail study 500 breakouts (June 30 2026, fetched) - https://vidiq.com/research/youtube-thumbnail-study/
42. 1of10, Thumbnail trends 2026 (fetched) - https://1of10.com/blog/youtube-thumbnail-trends-2026/
43. MrBeast handbook text (Alexander Jarvis, fetched) - https://www.alexanderjarvis.com/memo-how-to-succeed-in-mrbeast-production/
44. Colin and Samir / Paddy Galloway, The New Rules of YouTube - https://www.colinandsamir.com/resources/the-new-rules-of-youtube-from-paddy-galloway ; https://thetranscriptdesk.substack.com/p/the-new-rules-of-youtube-2025-edited
45. Kallaway hook formula transcript summaries - https://sozai.app/transcript/copy-hook-blow-up-social-media/index.md
46. DataReportal, Digital 2026: Saudi Arabia (published Nov 8 2025, fetched) - https://datareportal.com/reports/digital-2026-saudi-arabia
47. Google/YouTube MENA, Viewers in Saudi Arabia and UAE choose YouTube (Oct 14 2024, fetched) - https://blog.google/intl/en-mena/product-updates/connect-communicate/viewers-in-saudi-arabia-and-uae-choose-youtube-as-their-1-platform-advertisers/
48. Think with Google, Ramadan 2026 viewing trends (fetched) - https://business.google.com/en-all/think/consumer-insights/ramadan-2026-marketing-viewing-trends-ctv/
49. YouTube MENA 2025 top creators/topics, Arabic (fetched) - https://blog.google/intl/ar-mena/products/connect-communicate/youtube-mena-top-creators-artists-topics-2025/
50. Arabic-language searches: Al Watan - https://www.alwatan.com.sa/article/1155460 ; Gulf News TikTok Saudi economy - https://gulfnews.com/business/markets/tiktok-fuels-billions-in-saudi-arabias-economy-as-creators-businesses-thrive-1.500263111 ; Al Arabiya Instagram posting time - https://www.alarabiya.net/technology/video/2025/04/07/-من-داخل-انستغرام-كيف-تعرف-الوقت-الأنسب-لنشر-فيديوهاتك-
51. Kapwing, subtitle usage 2026 (fetched) - https://www.kapwing.com/resources/how-many-people-use-subtitles-in-2026-2/
52. Instapage captions A/B test - https://instapage.com/blog/closed-captioning-mute-videos
53. X Help, longer videos for Premium - https://help.x.com/en/using-x/premium-longer-videos
54. Snapchat Spotlight spec secondary - https://www.documentarytube.com/?p=256058 ; https://influencermarketinghub.com/what-is-snap-spotlight/
55. Meta safe zone secondary - https://www.socialync.io/tools/safe-zones/facebook-reels ; https://billo.app/blog/meta-ads-safe-zones
56. Metricool TikTok length - https://metricool.com/tiktok-video-length/ ; Android Authority - https://www.androidauthority.com/howlong-are-tiktok-videos-3163309
