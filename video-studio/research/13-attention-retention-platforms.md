# 13 — Attention, Retention, Packaging and Platforms (Dec 2026)

Purpose: operational knowledge base for an AI-directed video studio (Claude Code as director). Audience: Arabic (Saudi/Gulf/MENA) plus global.

Method note and honesty clause. Roughly 20 web searches and 3 page fetches were run in this session (Dec 2026). Official platform pages (YouTube Help, YouTube blog) were treated as highest authority; most "benchmark" numbers come from vendor blogs (vidIQ, Metricool, Billo, etc.) with undisclosed methodology. Science sections (orienting response, Mayer, Loewenstein) draw on well-established literature from background knowledge plus verified effect sizes found this session; they were not all re-fetched. Every claim carries an evidence tag:

- [R] Research (peer-reviewed)
- [P] Platform-official
- [D] Large dataset (vendor study, sample stated)
- [C] Practitioner consensus
- [A] Anecdote / unverified

Anything not tagged [P] about a platform should be re-verified in-app before being hard-coded into a pipeline.

---

## 1. TL;DR operating rules

1. Package first, script second. Idea + title + thumbnail are fixed before scripting; the first 30-60 seconds must pay off the exact promise of the package. The leaked MrBeast handbook (text read this session via a transcription page; authenticity not confirmed by the company) says "The title and thumbnail on the videos you will be producing set the expectations for the viewer" and "The first minute of each video is the most important minute"; YouTube Help's own "Intro" metric advice says the same thing in neutral language: align thumbnail and title with the content and test styles in the first 30 seconds [P, fetched].
2. YouTube ranks on viewer satisfaction, not raw watch time. Todd Beaupre (YouTube growth and discovery) says CTR and watch time matter but the system also uses surveys and feedback; "we don't want to just assume that all time is valuable"; every viewer gets a different ranking [P, via secondary coverage of Creator Insider interview; verify wording against original]. Operational meaning: honest promise + delivered payoff beats tricks.
3. Metric definitions changed twice. Shorts: since March 31, 2025 a Short view counts every time it starts or replays, no minimum watch time (YouTube Help "Shorts" page, fetched). All formats: since Aug 24, 2026 a "view" counts from the first frame; the old definition is now an "engaged view". Analytics (CTR, AVD, retention), recommendations and YPP monetization are unchanged and still based on engaged views [P, fetched]. Public view counts are inflated relative to history; never compare 2026 view counts with older ones without adjusting. (Contrast: in Aug 2023 YouTube's Shorts lead said the first frame alone did not count as a view [P-secondary, TechCrunch], so any pre-March-2025 Shorts view benchmark uses the old definition.)
4. Short-form: the first 1-2 seconds decide the "viewed vs swiped away" split. There is no official threshold; a common practitioner target is >=70% viewed, <60% means rework the opening [C]. Benchmark against your own median of similar Shorts instead.
5. Long-form: the 30-second retention ("Intro") and the first drop at 0:00-0:15 are the highest-leverage zones. Typical creator-blog targets: ~60-70% still watching at 0:30; average percentage viewed ~40-55% for 5-15 min, 30-45% for 15-30 min, 25-35% for >30 min [C]; platform-wide average is in the low-to-mid 20s [C]. No official YouTube benchmark exists [P].
6. "Pattern interrupt every N seconds" is folklore as a fixed number. What has support: change the information/visual state whenever attention is predicted to sag, remove extraneous material (coherence d~0.86 [R]), and signal structure (signaling d~0.70 [R]). Do not cut for the sake of cutting; over-editing raises cognitive load.
7. Design for sound-off: burned-in or native captions on every vertical video. Sound-off share is large (Verizon/Publicis 2019: 92% of mobile video consumed sound-off in that survey, 83% overall; Meta's "85% of Facebook video is sound-off" is cited secondhand) [D/C, dated]. Arabic MENA data on this specifically is missing; assume still majority sound-off in public, sound-on on TV/YouTube long-form.
8. Test packaging with YouTube Test & Compare (up to 3 titles/thumbnails; winner chosen by watch-time share, not CTR) [P]. Pre-release AI critique is a screening tool only, never a replacement.
9. Arab market: Saudi is among the world's highest-reach markets for YouTube and TikTok [C]; Arabic-language content is strongly preferred; the biggest Arabic hits export globally (Fnjan record episode: 110.8M views verified by Guinness as of Aug 2024; 74% of viewers from outside Saudi; 21% used English subtitles) [P/D]. Plan Arabic + English subtitle tracks.
10. Never ship a hook the video does not pay off. Misleading hooks cause the satisfaction penalty and ending cliffs (see Section 9).

---

## 2. Attention science converted to rules

### 2.1 Orienting response and the physiology of cuts
- Orienting response (Sokolov; Lang's limited-capacity model of motivated mediated message processing, LC4MP): novel, sudden, or signal-relevant stimuli (cuts, motion onset, sound onset, faces, scene changes) trigger an orienting response that transiently increases attention and resource allocation; repeated identical stimuli habituate [R]. Lang's work on TV shows that structural features (cuts, edits) elicit orienting, but that too-fast sequences exceed processing capacity and impair memory [R].
- Implication: a cut or visual change is a cheap attention reset, but returns diminish with repetition (habituation) and fall off a cliff when the viewer cannot encode content between cuts.
- Rule: vary the type of change (cut, zoom, graphic, B-roll, camera angle, SFX, music shift, speaker change, text pop) rather than repeating one; keep cut cadence correlated with information density, not a clock.

### 2.2 "Pattern interrupt every N seconds": evidence vs myth
- Common guru numbers: every 3-5 s (Shorts), every 5-10 s (long-form talking head). No primary study supports a universal N. [C/A]
- Supported principle: attention is cyclic and sags when predictability is high and novelty/information is low. Eye-tracking and engagement studies show gaze and engagement fall during sustained static, predictable content [R, general].
- Practical heuristic (clearly labelled as heuristic, [C]): talking-head content: a visual change (angle/zoom/B-roll/text/graphic) every 3-8 s; screen-recording/explainer: every 5-12 s; documentary/B-roll heavy: motion carries it, cut on narrative beats; Shorts: change every 1.5-4 s in the first 10 s then relax. Always validate against the retention graph: the graph is the ground truth, not the rule.

### 2.3 Novelty, prediction error, curiosity gap
- Prediction error (dopaminergic reward-prediction literature): surprises relative to expectation drive learning and attention [R]. Content that is fully predictable gets skipped.
- Loewenstein's information-gap theory (1994): curiosity arises when a person perceives a gap between what they know and what they want to know; it requires some prior knowledge (a person needs to know enough to feel a gap) and is strongest when the gap is close to being closed [R].
- Rules:
  - Open a specific, answerable question (not a vague teaser) within the first 5 s of a Short and within the first 30 s of long-form.
  - The gap must be credible: show the evidence that an answer exists (a result, a number, a visual).
  - Close loops on schedule. Open a nested sequence of mini-loops, each resolved within 30-90 s (long-form) so satisfaction accrues; an unresolved loop for the entire video punishes satisfaction.
  - Never open a gap the package did not promise.

### 2.4 Cognitive load and Mayer's 12 multimedia principles
Mayer's cognitive theory of multimedia learning rests on dual channels (visual/verbal), limited capacity per channel, and active processing. Verified effect sizes found this session (Mayer 2021 chapter): coherence positive in 18/19 tests, median d = 0.86; signaling 26/28, d = 0.70; redundancy 8/12, d = 0.10 (weak). A meta-analysis of Mayer's corpus found overall g = 0.37 with a small decline in effect size over publication years; a meta-analysis of segmenting (56 investigations) found small-to-medium effects [R]. Note: these are learning outcomes (retention/transfer), not watch time; translate cautiously.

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
| Voice | Human voice > machine voice (originally); modern TTS narrows the gap but evidence is mixed | Prefer a human or high-quality cloned voice with natural prosody for narrative; flag AI-voice for A/B testing. [R, partly dated] |
| Image | Speaker's face on screen not necessarily helpful (weak/boundary) | Do not keep a talking head on screen when a graphic is the focus; use face for emotion/trust beats. |

Additional load-reducers: one idea per beat; <=7 +/- 2 chunks per list; avoid showing more than 3 simultaneous moving elements; do not narrate fast over dense graphics.

### 2.5 Dual coding, emotion and memory
- Dual coding (Paivio): information coded both verbally and visually is better remembered [R]. Pair each key claim with a distinct image.
- Emotional arousal enhances memory consolidation (amygdala-mediated) and engagement; high-arousal positive (awe, amusement) and negative (anger, anxiety) drive sharing, low-arousal (sadness, contentment) less so (Berger & Milkman virality research, NYT articles, 2012) [R]. Rule: identify the single target emotion per video and place its first trigger inside the hook.
- Peak-end rule (Kahneman): experiences are judged by their peak and end. Plan one clear emotional/informational peak and a deliberate, satisfying ending (see ending cliffs, Section 9) [R].

### 2.6 Eye-tracking and captions
- Viewers read subtitles automatically; reading draws gaze to the bottom/caption area and reduces attention to the rest of the frame [R, subtitle eye-tracking literature]. Therefore keep the important visual action out of the caption band or move captions.
- 2025 eye-tracking study with 82 native Arabic speakers (Abu-Rayyash and Lacruz): GPT-4o-generated Arabic subtitles produced 48% more fixations, 56% longer fixation durations and 81.5% more time reading than professional subtitles [R]. Rule: machine-translated/LLM Arabic captions must be human-reviewed or at minimum style-tuned (shorter lines, natural phrasing) before release.
- Gap: no direct studies found on Arabic short-form caption font size or diacritics; use the practical rules in Section 6 and test.

---

## 3. Retention and algorithms

### 3.1 What the YouTube retention curve looks like [C, consistent with YouTube Help definitions]
- Relative retention is a percentage of viewers at each point; absolute retention graph begins at 100% at t=0 and drops fastest in the first 5-30 s as people who clicked but did not commit leave.
- YouTube Help ("Measure key moments for audience retention"): reports "Intro" (share still watching at 30 s), plus key moments such as spikes, dips, and continuous-watching sections [P].
- Shapes and what they mean (practitioner reading):
  - Steep cliff in 0-5 s: package mismatch or slow/weak opening.
  - Gentle slope then plateau: healthy; audience committed.
  - Mid-video dips at the same point across videos: structural problem (sponsor read, recap, slow chapter).
  - Spikes (rewatch): valued moments, reproduce them.
  - Drop right before end: end-screen/outro signal or "wrap-up" tell.
- Benchmarks (vendor claims, no official numbers) [C]: ~60-70% at 30 s is good; average percentage viewed 40-55% (5-15 min), 30-45% (15-30 min), 25-35% (>30 min); vidIQ says a realistic target for 6-9 min talking-head/education is ~30% and platform averages sit in the low-to-mid 20s. Treat spread as +/- 10 points; compare to your own channel's last 10 videos of similar length.
- MrBeast handbook (leaked, authenticity unconfirmed): defines minutes 1-3, 3-6, 6-end as separate responsibility zones; the first minute is when people click off most; an example loss of 21M viewers in the first minute was still above platform average retention [A/C].

### 3.2 Intro drop-off causes (long-form)
1. Packaging/content mismatch (promise not shown in first 15 s).
2. Long preamble: logos, "like and subscribe", channel intros, sponsor first.
3. Slow start, no loop opened, low production energy in first 10 s.
4. Weak audio (levels, noise), distracting music over speech.
5. Wrong audience arrives (broad packaging to a niche video; Test & Compare's watch-time-based winner mitigates this).
6. Autoplay/home-feed viewers with low intent (the Aug 2026 first-frame view definition makes autoplay "views" abundant; engaged views remain the quality signal) [P].

### 3.3 Re-hooks
- Insert a re-hook (new open loop, stakes escalation, "but here is where it gets weird", visual change) at roughly the first dip points: typical practitioner placements at ~0:45-1:30, then every 60-120 s in long-form [C]. Use retention graph to place them empirically in v2 of a series.
- Place the heaviest/least entertaining information after a peak, not before. Put the sponsor segment after the first payoff or mid-roll at a natural beat, never in the first 60 s.

### 3.4 What the algorithm weighs (2025-2026 statements)
- YouTube [P/secondary]: CTR, watch time, and satisfaction (surveys, likes, shares, "not interested", dislikes) are inputs; ranking is per viewer and context (device, time of day). Subscribers skip many uploads in their feed (PPC Land headline: "subscribers skip 90% of uploads in their feed", YouTube director) [C-secondary]. Recommendations did not change with the Aug 2026 view redefinition [P].
- Test & Compare optimizes for watch time share, not CTR; labels "Winner" vs "Preferred" [P].
- Instagram [C]: Mosseri (Jan 2025) named three top signals for Reels: watch time (seconds watched, not just percent), sends per reach (DM shares), likes per reach. Sends matter most for reaching non-followers. The "3-5x weight" quantification is not from Mosseri. No 2026 statement overturning this was found.
- TikTok: completion/watch-through, rewatch, shares, comments, follows after watching; no authoritative 2026 weighting found in this session [C].
- Shorts: YouTube measures "viewed vs swiped away" and no official statement says it is the ranking signal; its weight is unconfirmed [C]. Shorts can loop so average percentage viewed may exceed 100%.

### 3.5 Format landscape data (Metricool 2026 YouTube study, 799,718 videos, 71,177 accounts, US focus) [D]
- Shorts account for ~61% of measured views; Shorts traffic more than doubled YoY.
- Long-form views +76% YoY; long-form watch time +11% YoY; long-form engagement -45% YoY (per capture; interpret as engagement rate per view).
- Shorts average view duration "fell dramatically" (no figures).
- Sweet spot for long-form cadence: 2-4 videos/week for maximum views (vendor claim).
- Takeaway: Shorts are the reach engine; long-form is where watch time and monetization concentrate; engagement per view is declining as volume grows, so satisfaction/depth is the differentiator.

### 3.6 Shorts specifics
- Length now up to 3 minutes (since Oct 2024) [P/C]. Longer Shorts are not automatically better; hook quality governs distribution. Use <=60 s for entertainment/loop-driven content; 60-180 s only when each 10-15 s carries new information (story, tutorial, mini-doc).
- Loop design: end on a visual/verbal beat that connects to the first frame (cold-open sentence completed in last second), raising rewatch and average percentage viewed >100%.
- Metrics to read: viewed vs swiped away (hook), average view duration and percentage viewed (hold), subscribers gained, and shares. Benchmarks (vendor): >=70% viewed strong, <60% rework opening; do not mix up with average percentage viewed (vidIQ cites ~73.6% for its Shorts) [C]. Channel example in one guide: 26.6% viewed / 73.4% swiped away - typical splits can sit far below 70% for cold traffic, so internal benchmark first.
- Partner program: a reported change (unverified, single source) makes Shorts creators with 10M qualified Shorts views over 90 days eligible for ad and subscription revenue share from Feb 1, 2027 [A]. Verify before relying.

### 3.7 Ads (paid social) hook/hold metrics [C]
- Hook rate (thumb-stop) = 3-second video plays / impressions. Meta benchmarks: 20-25% baseline, 25% table stakes, >30% good, 40%+ elite (Taylor Sicard) [C].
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

Hook taxonomy (practitioner, with expected use) [C]:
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
Verified platform facts [P]: Test & Compare lets creators test up to 3 thumbnails and titles (title testing rolled out to all creators after thumbnail testing); results are "Winner" or "Preferred" based on watch-time share; desktop Studio only; starting a new test overwrites prior results; results can vary run to run. No YouTube-official duration found (third-party guides say ~1-2 weeks).
CTR benchmarks [C]: typical channel CTR 2-10%, median ~4-5%; new videos on cold impressions often 2-5%; >10% rare and mostly on small-audience/browse-limited traffic. CTR falls as impressions scale; compare within similar traffic sources.
Design rules [C]:
- <=3 visual elements; one dominant subject; high contrast; faces with exaggerated, readable emotion (eyes visible) usually outperform abstract art for people-driven content, but not universally (test).
- Text <=3-5 words (Arabic: <=3-4 words, large bold font); title and thumbnail should add information to each other rather than repeat.
- Legible at 120x68 px (mobile feed size) - always preview small.
- Curiosity without lying; the thumbnail must be something the video visibly delivers within 60 s.
- Title: 40-60 characters, front-load the key term (Arabic titles likewise; check truncation on mobile); avoid ALL CAPS in Latin; avoid vague "you won't believe".
- Color: avoid blending with YouTube UI (red/white backgrounds blend in light mode; dark mode differs).
- CORRECTION from second pass (large-dataset evidence beats the earlier "faces usually win" line): 1of10's analysis of 300,000+ viral 2025 videos found thumbnails with and without faces "perform similarly" overall; faces helped only above a channel-size threshold and modestly; finance did better with faces, business worse; multiple faces beat a single face [D, via Search Engine Journal summary]. vidIQ's study of 500 breakout thumbnails across 30 niches (June 30 2026): 69% had a face (75% of the top 100, 80% of the top 50), 72% had overlay text with a median of 5 words, but most breakouts used <=3 words and 28% used no text at all; high contrast 56% overall but only 46% of the top 50; exaggerated expressions only 5%; the study measures breakout score vs channel median, not CTR [D]. Rule: faces are a strong default for people-led niches, not a law; test object-led and text-free variants.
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
| Max length | Up to 3 min; uploads max 1080p; title <=100 chars [P, YouTube Help fetched] | In-app recording up to 10 min (most consistently reported); uploads reported as 30 min (TikTok-support paraphrase) or 60 min (Metricool, Android Authority); no official TikTok page could be fetched; ad (non-Spark) up to 10 min, Spark no restriction [P for ads, fetched; C for organic] | Reels up to 3 min since Jan 2025 (Mosseri); camera/upload up to 20 min since Nov 2025 but only Reels <=3 min are recommended to new audiences (in-app alert) [C: PetaPixel, Buffer, SMT; no Instagram Help page could be fetched] |
| Ideal length | 20-45 s loop-driven; 60-180 s only for story/tutorial | 15-45 s; 60 s+ for storytelling | 15-30 s; <=90 s |
| Frame rate | 24-60 fps; 30 default | 30 (60 ok) | 30 |
| Bitrate (1080p/30) | YouTube official SDR 1080p: 8 Mbps (24/25/30 fps), 12 Mbps (48/50/60 fps) [P, fetched]; Shorts follow the same encode advice | ~6-8 Mbps [C]; TikTok ads need >=516 kbps, <=500 MB [P, fetched] | ~5-8 Mbps [C] |
| Codec/container | H.264 or HEVC MP4, AAC-LC 128-256 kbps | MP4/MOV H.264 | MP4/MOV H.264, AAC |
| Loudness | -14 LUFS integrated target (YouTube normalizes, no up-gain); true peak <=-1 dBTP | -14 to -12 LUFS | -14 to -12 LUFS |
| File size cap | 256 GB generally | ~1 GB (auto-publish/ads) [C] | ~4 GB |
| Safe zone (center, 1080x1920 frame) | ~984x1500 central (one source); right ~120 px and bottom ~320-480 px covered by UI [C] | TikTok ads: safe zone varies by orientation, caption length and anchors; TikTok publishes a downloadable overlay file, with a SEPARATE RTL file for Arabic [P, fetched]. Third-party: ~900x1492 (top 108, bottom 320, right 120, left 60) [C] | Third-party (Socialync/Evolve AMZ): top 14% (~269 px), bottom 35% (~672 px), sides 6% (~65 px) leaving ~950x979; a Lilach Bullock source says Meta asks the bottom 40% (768 px) be clear for ads with disclaimers [C; Meta page fetch returned only the title, so unconfirmed]. Use Ads Manager's yellow safe-zone overlay as the check |
| Universal conservative zone | Keep all text/faces inside 900x1400 centered; extra 80 px margin at bottom for Shorts description/channel row and Reels caption | | |

Rule: design once at 1080x1920 with a 900x1400 universal safe box, verify in each app's draft preview (TikTok "save to drafts" shows full overlay).

### 5.2 Long-form (YouTube)
| Item | Value |
|---|---|
| Aspect/res | 16:9; 1080p minimum, 4K (3840x2160) upload for better VP9/AV1 bitrate; 1440p for sharper compression |
| Frame rate | match source: 24/25/30; 60 for gameplay/sports |
| Bitrate (SDR upload, official YouTube Help table, fetched) | 8K 80-160 (std fps) / 120-240 (high fps) Mbps; 4K 35-45 / 53-68; 1440p 16 / 24; 1080p 8 / 12; 720p 5 / 7.5; 480p 2.5 / 4; 360p 1 / 1.5 [P] |
| Audio (official) | AAC-LC, Opus or Eclipsa Audio; 48 kHz; mono 128 kbps, stereo 384 kbps, 5.1 512 kbps [P]; loudness target -14 LUFS is practitioner convention [C] |
| Container/codec (official) | MP4, no edit lists, moov atom at front (fast start); H.264 High Profile, progressive, 2 consecutive B-frames, closed GOP of half the frame rate, CABAC, VBR, 4:2:0; encode at the recorded frame rate (24/25/30/48/50/60); deinterlace first [P] |
| Thumbnails | 1280x720 (min 640 wide), 16:9, <=2 MB (JPG/PNG); 4K thumbnails recently allowed? verify |
| Shorts-in-long-form | 16:9 not eligible |
| Chapters | Timestamps in description; first at 0:00, >=3, >=10 s each |
| End screens | last 5-20 s; avoid dead air |

### 5.3 Other platforms
| Platform | Notes |
|---|---|
| Snapchat Spotlight | Commonly cited: 9:16, 1080x1920 ideal (540x960 minimum), 5-60 s, 15-30 s recommended; one source says the 5-60 s figure belongs to My Story uploads and that Snap publishes no universal Spotlight duration [C, official Snap page not reachable]. Saudi reach is very high: DataReportal late 2025 shows 25.3M Snapchat ad-reach users in Saudi, 89% of adults 18+ [D, fetched] |
| X video | Free accounts: 140 s, 512 MB per X Help Center as cited by secondary sources; Premium: X Help pages disagree (older: <2 h at 1080p, 8 GB; newer: <4 h, 16 GB, 720p above 2 h) [C]; third-party: MP4/H.264, 1280x720 landscape common, up to 1920x1200, 30-60 fps. X's developer page fetch returned 402, help.x.com not fetched. Autoplay is muted so captions are mandatory [C] |
| Facebook Reels | Same as Reels; 85% sound-off claim is Meta-sourced but cited secondhand |
| Paid ads | TikTok Spark/in-feed: safe zone depends on ad format and caption length [P]; 9:16 1080x1920 |

---

## 6. Captions and subtitles

### 6.1 Usage data
- Verizon Media / Publicis (2019 US survey, ~5,600 adults): 92% of mobile consumers watch with sound off in public spaces (per reports), 69% watch videos without sound in public; 80% of caption users are not hearing-impaired [D, dated; 3Play/StreamingMedia/NextTV secondary reports].
- Meta: "85% of Facebook video is watched without sound" (older, secondhand via Kapwing) [C]. 
- Treat these as direction, not 2026 truth. For YouTube long-form on TV (rising in Saudi, 12M+ connected-TV viewers cited by YouTube MENA) sound is on, and captions matter less than on mobile feed.
- Hypothesis for Arab audiences: public-space and work-hours mobile scrolling is sound-off; evenings/Ramadan nights on TV are sound-on. Test per channel.

### 6.2 Style rules (vertical)
- Word-by-word or 2-4 word chunk captions with active-word highlight ("Hormozi style"): popular with practitioners (Hormozi, Kallaway, Submagic/CapCut templates) [C]; direct causal evidence of retention lift is not public; plausible mechanisms: forced attention rhythm, signaling (Mayer), reduced reading load. Run A/B tests.
- Size: cap height >=5-6% of frame height (~70-90 px on 1080 wide for Latin; Arabic needs ~10-15% larger than Latin for same legibility because of diacritic/ligature complexity) [C/heuristic].
- Max 2 lines, <=32 characters/line for Arabic chunks; <=3 words per chunk for emphasis style, up to ~7 words for sentence style.
- Position: lower-middle, between 55-72% of frame height from top (about y=1050-1380 px), above the UI zone; upper third for cases where the bottom is blocked by platform CTA overlays.
- High contrast: white/yellow fill with black stroke (>=6 px) or semi-opaque box; avoid colored text on busy backgrounds.
- Sync: caption on at the exact word onset; lead by 0-80 ms; avoid caption flashing faster than ~17 chars/second reading rate.
- Emoji: sparing; highlight key nouns in accent color (1 color).

### 6.3 Arabic RTL specifics [C + a few R]
- Use a font designed for Arabic screen display with full ligature/shaping support (e.g., IBM Plex Sans Arabic, Noto Naskh/Kufi Arabic, Cairo, Tajawal, Almarai, Readex Pro, IBM Plex Arabic; Thmanyah/Saudi brands use custom fonts). Avoid "Latin-first" fonts with fallback glyphs; avoid fake bold.
- Render text with a shaping engine (HarfBuzz/Libass/Skia); many cheap caption tools break connected letters when splitting per-letter animations. Never animate per-character in Arabic (breaks joining); animate per word or per line.
- Reverse word order checks: chunking must preserve right-to-left reading order; mixed Arabic + Latin/number strings require bidi markers (U+200F RLM) so punctuation does not jump sides.
- Tashkeel (diacritics): omit by default in captions (clutter; MSA readers and dialect audiences do not need them), except to disambiguate rare words or Quran quotes (render carefully, with correct text); there is no direct eye-tracking evidence found on diacritics in captions.
- Dialect vs MSA: spoken Gulf dialect captions should use a consistent Arabic orthography (Saudi/Gulf dialect spelled as spoken for casual/entertainment, Modern Standard for news/education). Do not auto-"correct" dialect to MSA in comedy/vlog.
- Digits: choose Eastern Arabic (٠١٢٣) or Western (0123) consistently; Gulf social media overwhelmingly uses Western numerals; use Western for stats and prices.
- Auto-captions: ASR (Whisper, ElevenLabs Scribe, YouTube) quality is acceptable for MSA, weaker for Gulf dialect and code-switching; mandatory human review pass. LLM-translated subtitles produce more fixations and reading time (+48% fixations, +81.5% reading time vs professional) [R].
- Bilingual: for global reach add English subtitle track (Fnjan: 21% used English subtitles) via YouTube subtitle upload (SRT/VTT) rather than burned-in.

---

## 7. Genre-specific retention patterns

| Genre | Typical pattern and levers | Rule |
|---|---|---|
| Education/explainer | Steady slope, spikes at demonstrations; drop at theory-heavy stretches | Segment (30-90 s), signal, pre-train terms, one diagram per claim, quiz-like loops; avoid redundancy text. |
| Documentary/storytelling | Higher AVD (long), plateau if narrative momentum; dips at exposition | Cold open on the most intense scene, chapters as acts, escalate stakes every 2-3 min, music as emotion layer. |
| Entertainment/challenge | High initial drop if premise unclear; stable with constant escalation | State the premise + stakes in 5 s, milestone structure (MrBeast: payoff each phase), visible progress. |
| Commentary/reaction | Dependent on opinion strength; drop on weak transitions | Strong thesis first, evidence beats, humor spikes, cut long clips. |
| Faceless (stock/AI visuals) | Retention hinges on narration + visual change; risk of "AI slop" fatigue and monetization policy on repetitive/inauthentic content (YouTube updated YPP "inauthentic content" language in July 2025) [P, from background knowledge; verify] | Original script and angle, human-quality voice, varied visual types, avoid reused template look. |
| Podcast/long conversation (Arab hit format) | AVD very long on TV; clips fuel Shorts | Full episodes on YouTube + 30-90 s clips; Thmanyah/Fnjan show format success. |
| Shorts/Reels news-ish | Fast hooks; text-driven | Headline hook in 1 s, 3-5 info beats. |
| Paid ads | Hook rate 25-30%+, hold rate 40%+ (Meta, vendor) | Hook variants x3 per concept; test 5 hooks per angle. |

---

## 8. Arab audience specifics

Evidence quality here is thin: mostly vendor/secondary. Verify with channel-level YouTube Studio data (Geography, Age, Time, Subtitles).

### 8.1 Consumption
- Saudi social-media identities: ~34.1M (Jan 2025, 99.6% of population, DataReportal); a Digital-2027 page reports 44.8M (Oct 2026, 127% of population) which exceeds population (identities, not people; page date anomalous) [D, caution].
- Saudi Gazette (Aug 2026): TikTok usage 77.6% among females and 76.5% among males; YouTube reached 81.1% of males and 68.8% of females [C].
- StatCounter shares (Aug 2026): YouTube ~13.7% of social media page views in Saudi (share metric, not users) [D].
- University of Oregon document: Saudi Arabia and UAE rank 1 and 2 globally for TikTok reach relative to population; Saudi leads YouTube reach [C, date/method unverified].
- Connected TV: YouTube MENA/Arab News cite >12M YouTube viewers in Saudi on connected TV and a shift from phones to TV [P/secondary]; implications: long-form (podcasts) plays on TV in evenings; design 16:9 with larger text, strong audio.
- Ramadan: viewing shifts to late evening/pre-dawn (suhoor); series, podcasts and TV-style content spike; Spotify named Fnjan the most-streamed podcast in MENA during Ramadan 2023 [D, audio].
- Peak hours: no verified dataset found. Practitioner convention: evenings ~8 pm-1 am Gulf time (UTC+3), weekends (Fri/Sat); school/university schedules; Ramadan night (after iftar to suhoor). Verify with Studio "When your viewers are on YouTube".

### 8.2 Formats and why they work
- Long conversational podcasts (Thmanyah's Fnjan: record episode 110.8M views as of Aug 2024; 74% outside Saudi, 21% English subtitles) [P-Guinness]: authenticity, intimate interview, Arabic storytelling, cross-Arab appeal using accessible white dialect.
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
- Estimates (vendor blogs; wide spread): Saudi CPM $4-10 (Fluxnote claims $4-18 in some guide), RPM $2-6 (Fluxnote Saudi $3-6, UAE $4-8, Egypt ~$0.8); Dynamoi aggregate 2026 Saudi RPM average $1.40 (one-month figure $1.76, Nov 2025) [C, low confidence]. Shorts RPM tiny (Saudi ~$0.04 in one estimate).
- Planning: assume $1.5-4 RPM for Saudi-weighted Arabic long-form, $0.5-1.5 for pan-Arab/Egypt-heavy, higher with finance/real-estate/tech niches; sponsorship and product placement typically exceed AdSense for Gulf channels.
- An advantage: 74% of Fnjan viewers were outside Saudi, so geographic mix controls RPM; check Studio Revenue by Country.

---

## 9. Anti-patterns

1. Clickbait penalty: packaging that overpromises produces short AVD, low satisfaction survey scores, and eventually impressions suppression for the channel; YouTube states it measures satisfaction beyond watch time [P-secondary]. Test & Compare's watch-time metric also punishes empty clicks [P].
2. Misleading hooks (promise in first 3 s not delivered): high initial retention then a cliff at the point viewers realize; Shorts viewed-vs-swiped may be high but follow-on satisfaction/share low.
3. Over-editing fatigue: too many effects/SFX/zooms produce habituation and cognitive overload (Lang LC4MP: fast pacing beyond capacity reduces encoding) [R]; violates coherence (d~0.86).
4. Ending cliffs, reconciled with the MrBeast memo. The memo says "The video endings must always be abrupt to protect retention" and "Don't ever signal the end of the video unless it's to build hype for the prize or payoff" [A/C: leaked, unverified]: that is about not telegraphing the end (no "in conclusion", no long outro) because viewers leave when they sense it. It does NOT mean ending before the promise is paid off. Operating rule: close the primary loop, deliver the last payoff, then stop within ~5-10 s (or hand off to a related video); never end mid-question, never tease a sequel instead of delivering, never run a 20-60 s "like/subscribe/thanks for watching" tail. Peak-end research [R] supports ending on the emotional peak.
5. Long intros/branding bumpers; sponsor first; "before we start..." 
6. Generic AI slop: repetitive scripts, template visuals, robotic voice (YPP inauthentic-content policy risk) [P, verify].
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

## 13. Sources (accessed Dec 2026 unless noted)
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
