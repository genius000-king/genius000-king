# 02 — Directing & Cinematic Language (live action, 3D/CG, AI video, motion graphics)

Provenance and tagging (second pass, 2026-12). Tags follow `00-methodology/RESEARCH-METHOD.md`: `[T|E1..E5|K·V1..V3(·YYYY-MM)]`. Legacy tags in the body (written in pass 1) convert as: `[H]` = E4·V1, `[M]` = E5, `[L]` = K (hypothesis, A/B test before use). Any number in sections 1-19 with no inline tag is pass-1 background knowledge = **K** unless it appears in the Key-claims table (section 0) or in sections 21-23, where tags are inline. Pass 2 fetched/searched (Dec 2026): Google Veo/Vertex guides, OpenAI Sora 2 cookbook, Kling and Luma and Runway docs, StudioBinder (shot sizes, movements, focal length, lighting ratios, vertical drama), Cutting et al. (PMC), Cinemetrics, ARRI/ASC/Frame.io/NoFilmSchool DP material, platform safe-zone guides, Blender API docs. Several primary pages (ASC full articles, Filmmaker Magazine, O'Reilly Block chapter, Britannica) returned 403/empty; those facts are taken from search snippets and marked E5.

---

## 0. Key claims

| ID | Claim | Value | Tag | Source |
|---|---|---|---|---|
| C-02-001 | Horizontal FOV, 36 mm sensor, 24 mm lens | 73.7 deg (computed 2*atan(36/(2f))) | [T·V1·python3] | computed, scratchpad fov.py; formula standard |
| C-02-002 | Horizontal FOV, 36 mm sensor, 35 mm lens | 54.4 deg | [T·V1·python3] | computed |
| C-02-003 | Horizontal FOV, 36 mm sensor, 50 mm lens | 39.6 deg | [T·V1·python3] | computed |
| C-02-004 | Horizontal FOV, 36 mm sensor, 85 mm lens | 23.9 deg (135 mm = 15.2 deg, 14 mm = 104.3 deg) | [T·V1·python3] | computed |
| C-02-005 | Vertical FOV on 16:9 crop of 36 mm sensor (24/35/50/85 mm) | 45.7 / 32.3 / 22.9 / 13.6 deg | [T·V1·python3] | computed |
| C-02-006 | Blender camera `sensor_width` default | 36 mm; `sensor_fit` AUTO/HORIZONTAL/VERTICAL; `dof_distance` = focus distance | [E2·V2·2026-12] | https://docs.blender.org/api/5.3/bpy.types.Camera.html |
| C-02-007 | Blender f-stop property path used in this repo | `camera.data.dof.aperture_fstop` (not executed; bpy not installed in this container) | [E5·V2] | /home/user/genius000-king/video-studio/tools/blender/studio_bpy.py:451 |
| C-02-008 | 180 deg shutter exposure at 24 fps | 1/48 s (=1/(2*fps)) | [T·V1·python3] | computed; also Sora cookbook prompt snippet "180 deg shutter" https://developers.openai.com/cookbook/examples/sora/sora2_prompting_guide |
| C-02-009 | Lighting ratio to stops (fill = 1) | 1 stop = 2:1, 2 = 4:1, 3 = 8:1; 1:1 flat; 4:1 dramatic; 8:1 noir/horror | [E4·V1·2026-12] | https://www.studiobinder.com/blog/lighting-ratios/ ; https://nofilmschool.com/2017/05/understanding-lighting-ratios-what-are-they-and-why-do-they-matter ; https://cloud.wikis.utexas.edu/wiki/spaces/rtf318/pages/80022816 |
| C-02-010 | ASC ratio formula is (key+fill):fill with fill = 1 | e.g. key f/8, fill f/4 = 4:1 | [E5·V1] | https://www.studiobinder.com/blog/lighting-ratios/ |
| C-02-011 | Hollywood mean shot length trend, 160 films 1935-2010 | ~10 s in 1930s-40s to under 4 s after 2000; linear r = -.75 | [E1·V1] | https://pmc.ncbi.nlm.nih.gov/articles/PMC3485803 |
| C-02-012 | Extreme ASL values in that sample | longest 26.2 s (The Seven Year Itch 1955), shortest 2.2 s (Rocky IV 1985) | [E1·V1] | https://pmc.ncbi.nlm.nih.gov/articles/PMC3485803 |
| C-02-013 | Decline in shot length reliable in all five genres (action, adventure, animation, comedy, drama), r < -.55; PMC text gives no genre means | no per-genre ASL available from this source | [E1·V1] | https://pmc.ncbi.nlm.nih.gov/articles/PMC3485803 |
| C-02-014 | Shot-duration series approaches 1/f (fractal) pattern after ~1960; action closest to 1/f, then adventure, animation, comedy, drama | qualitative | [E1·V1] | https://pmc.ncbi.nlm.nih.gov/articles/PMC5849648 ; https://www.psychologicalscience.org/observer/the-science-of-hollywood-blockbusters-2 |
| C-02-015 | Extreme-fast example: Quantum of Solace ASL | 1.7 s | [E5·V1] | https://cinemetrics.uchicago.edu/article/616e7ecc-7915-4768-b84d-7dec79aa77c2 (via search snippet) |
| C-02-016 | Salt caveat: ASL hides spread (same mean, different distribution); ASL = runtime / shots; Ace Ventura ASL 4.7 s, median 2.7 s | use median + distribution | [E5·V1] | Cinemetrics (Salt) https://cinemetrics.uchicago.edu/article/5dcb488e-0f5c-4a5c-824b-a052518861ba (search snippet) |
| C-02-017 | Murch rule of six weights | emotion 51, story 23, rhythm 10, eye-trace 7, 2D plane 5, 3D space 4 (%) | [E4·V1] | https://studiobinder.com/blog/walter-murch-rule-of-six ; https://nofilmschool.com/2016/11/6-rules-good-cutting-according-oscar-winning-editor-walter-murch ; https://cloud.wikis.utexas.edu/wiki/spaces/rtf318/pages/80022510/Murch+s+Rule+of+Six |
| C-02-018 | Shot size body cutoffs | MWS knees up, cowboy mid-thigh, MS waist, MCU chest, CU face | [E4·V1] | https://www.studiobinder.com/blog/ultimate-guide-to-camera-shots/ ; https://runway.com/resources/ai-camera-prompts (CU shoulders up, MS waist up) |
| C-02-019 | Focal-length category boundaries disagree between StudioBinder pages | wide 23-35 (also 14-35), standard 35-55 (also 35-70), telephoto >70 | [E5·V1] | https://www.studiobinder.com/blog/focal-length-camera-lenses-explained/ |
| C-02-020 | Long lens compresses space and flattens faces; wide lens exaggerates approach speed and reduces perceived shake | qualitative | [E4·V1] | https://www.studiobinder.com/blog/focal-length-camera-lenses-explained/ ; Veo guide https://docs.cloud.google.com/vertex-ai/generative-ai/docs/video/video-gen-prompt-guide |
| C-02-021 | Camera-move meanings (push-in tension/intimacy; pull-out isolation/reveal; tilt scale/awe; whip pan energy; arc dynamism; handheld raw) | qualitative | [E4·V1] | https://www.studiobinder.com/blog/different-types-of-camera-movements-in-film/ ; Runway camera terms |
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
| C-02-033 | Vertical microdrama practice | 9:16 1080x1920; ep 60-120 s (Film Threat says 1-3 min; DCN 60-90 s); 60-100 eps/season; 3-5 setups per scene; CU/MCU/two-shot dominant; shoot 60-80 eps in 5-10 days; crew 3-7 | [E5·V3·2026-12] | https://www.studiobinder.com/blog/how-to-film-short-drama-clips/ ; https://filmthreat.com/features/what-are-the-characteristics-of-vertical-micro-dramas-key-insights-on-length-and-format/ |
| C-02-034 | Blade Runner 2049 lighting facts | Alexa XT Studio + Master Primes; 100 SkyPanels in library set; 256 x 300 W Fresnels in two rings for Wallace room; ~1,400 gel rolls; motivated light | [E2·V1·2026-12] | https://arri.com/news-en/lighting-blade-runner-2049- |
| C-02-035 | Deakins 1917 camera | Alexa Mini LF + 40 mm Signature Prime on a gimbal stabilizer (TRINITY) | [E5·V1] | https://www.arri.com/news-en/the-immersive-camera-movement-of-1917- (search snippet) |
| C-02-036 | Dune Part Two (Fraser) | Alexa 65 main + LF; spherical lenses incl. Soviet-era; day exteriors with no artificial light, backlight separates actors from sand, bounce fill; conventional camera (no showy moves) | [E5·V1] | https://blog.frame.io/2024/04/15/the-cinematography-of-dune-2-part-two-greig-fraser/ ; https://www.tvbeurope.com/?p=115613 |
| C-02-037 | Oppenheimer (Hoyte van Hoytema) | 80 mm typical close-up lens in normal practice; IMAX workhorse 40 mm; Panavision built close-focus wide optics; many handheld close-ups | [E5·V1] | https://petapixel.com/2024/02/23/wide-lenses-were-created-especially-to-film-close-ups-in-oppenheimer (search snippet) |
| C-02-038 | Grand Budapest Hotel aspect ratios | 1.37:1 for the 1932 scenes, 1.85:1 for the modern-era scenes, 2.40:1 anamorphic for the 1968 scenes; other sources give 1.33 and 2.35 | [E5·V1] | https://www.nofilmschool.com/grand-budapest-hotel-aspect-ratios |
| C-02-039 | Anderson/Yeoman method | animatics (stick figures) for every shot; one camera, rarely extra coverage; props adjusted to frame; lights each position before actors arrive | [E5·V1] | https://www.motionpictures.org/2014/12/2014-in-review-dp-robert-yeoman-on-the-grand-budapest-hotel/ |
| C-02-040 | Film light color temperature | film lights generally 3,200-3,400 K; CTB converts tungsten to daylight, CTO the reverse | [E5·V1] | https://www.britannica.com/technology/motion-picture-technology/Lighting (search snippet; page 403) |
| C-02-041 | Push-in math: 15 % apparent size growth from 3.0 m | camera travels 0.39 m; over 5 s = 0.078 m/s | [T·V1·python3] | computed |
| C-02-042 | Mascelli's Five C's | camera angles, continuity, cutting, close-ups, composition; five close-up sizes; objective/subjective/POV angle classes | [E5·V1] | https://www.robertcmorton.com/the-5-cs-of-cinematography/ ; https://nofilmschool.com/what-close-ups-are-for |
| C-02-043 | Block: contrast raises, affinity lowers visual intensity; seven components (space, line, shape, tone, color, movement, rhythm) | rule | [E4·V1] | https://cloud.wikis.utexas.edu/wiki/spaces/rtf318/pages/80021989/Graphing+Visual+Structure ; https://www.oreilly.com/library/view/the-visual-story/9780240807799/009_9780080551692_chapter2.html (search snippet) |

Contradictions logged: (1) wide/standard lens boundaries differ inside StudioBinder (C-02-019). (2) Microdrama episode length 60-90 / 60-120 / 1-3 min (C-02-033). (3) Grand Budapest ratios 1.33 vs 1.37 and 2.35 vs 2.39/2.40 (C-02-038). (4) Pass-1 body says Sora prompts should be "80-150 words" and Veo "100-200 words": from third-party blogs only, treat as K. (5) Pass-1 statement that Sora clips are "3-8 s" is superseded: API now allows 4-20 s, but shorter clips are followed more reliably (C-02-022/023).

---

## 1. TL;DR OPERATING RULES

1. Intention first: every shot must answer "what should the viewer feel/understand/want next?" in one sentence before any lens is chosen. No sentence, no shot.
2. One shot = one idea = one primary action. (Sora/Veo/Kling all degrade with multiple simultaneous actions; keep clips 3–8 s.)
3. Decide the sequence "visual rule" (Block): choose ONE component to carry the story contrast (e.g. color warm→cold, or space flat→deep) and keep the others in affinity (consistent).
4. Shot size is the primary emotional dial: wider = context/isolation/objectivity; tighter = intimacy/pressure/subjectivity. Escalate size across a scene (WS→MS→CU) as tension rises.
5. Lens psychology: 14–24 mm = space, distortion, unease/energy; 35 mm = natural, "documentary" feel; 50 mm = neutral; 85 mm = flattering portrait, isolation; 135+ mm = compression, voyeurism, surveillance.
6. Camera motion must be motivated (by character movement, reveal, or emotional shift). Default = locked-off or very slow push-in. Gratuitous motion is the #1 amateur/AI tell.
7. Speeds: slow push-in = 3–8 s for ~10–25 % size change; whip pan = 4–8 frames of blur; crash zoom = 6–12 frames. Always ease-in/out unless the move is deliberately mechanical.
8. Compose in layers: FG / MG / BG with at least two depth cues (overlap, size, atmospheric haze, light falloff, parallax).
9. Subject placement: thirds for most; dead-center + symmetry for authority/comedy/dread (Kubrick/Anderson); give looking room (lead room) in the direction of gaze or motion.
10. Continuity: obey 180° line, 30° rule, constant screen direction; cut on action; match eyelines. AI generators ignore these, so you must specify them in each shot spec ("subject moves left-to-right", "camera stays on the same side").
11. Lighting ratio sets mood: 1:1–2:1 flat/comic/commercial beauty; 3:1–4:1 drama; 8:1+ noir/menace. Motivate every light with a visible or implied source.
12. Color temperature storytelling: tungsten 3200 K warm/interior; daylight 5600 K neutral; shade/overcast 6500–7500 K cool; blue hour ~9000–12000 K sky; golden hour ~3500–4500 K. Mix warm key vs cool ambient for depth.
13. For AI video: structure prompts as Shot size/angle + lens + movement + subject + action + environment + lighting + style + audio, one sentence each; audio in its own sentences (Google guidance).
14. Use positive phrasing for constraints ("the camera remains still") — Runway says negation can produce opposite results; Google says use a separate negative-prompt field rather than "no/don't" where the API provides one.
15. Generate style frames/key frames first (image model), then image-to-video; text-to-video for every shot gives drift in identity, palette and lens.
16. Reference-lock characters, wardrobe, palette and lens across shots with a "series bible" pasted into each prompt.
17. Build an animatic (stills + temp VO + temp music + timing) BEFORE spending video credits. Validate timing, clarity, continuity.
18. Shot durations: establishing 3–6 s; dialog MS/CU 2–5 s; reaction 1–2 s; action 0.5–2 s; hero/beauty 3–5 s; motion-graphics text hold = reading time ≈ (words / 3.3 wps) + 0.5 s minimum 1.5 s.
19. Vary shot size and angle on consecutive cuts: size change of at least two steps or angle change ≥30° to avoid jump-cut feeling.
20. Silhouette test (animation/MG): if the key pose/hero isn't readable as a flat black shape at thumbnail size, restage.
21. Vertical (9:16) is a different composition: faces and subject in the center 60 %, keep captions/UI out of the bottom ~20 % and top ~10–14 %; use tighter sizes (MCU/CU) and stack depth vertically.
22. Review at two levels: each shot (clarity, composition, continuity, artifacts) and each sequence (rhythm, escalation, contrast, payoff). Reject and regenerate rather than "fix in post" when identity/physics fail.
23. Direct performances with verbs, intentions, obstacles, and sensory/specific cues, not adjectives ("sad") — and give VO pacing in WPM and pause marks.
24. Prefer a coherent limited kit: one lens family per sequence, one palette, one movement language. Style consistency reads as "professional".

---

## 2. THE DIRECTOR AS A DECISION SYSTEM

### 2.1 Pipeline (intention → delivery)

1. **Intention / logline.** Audience, platform, goal (inform, sell, move), desired emotion curve, one-sentence message. [H]
2. **Visual concept.** A metaphor and a "visual rule": e.g. "the world starts boxed-in (tight, symmetrical, desaturated) and opens up (wide, asymmetrical, warm) as the character changes." [Block-style]
3. **Treatment / director's notes** (1–3 pages): tone, references (3–5 films/images, each with *what specifically* is borrowed: "lighting from Prisoners, blocking from Parasite"), look (lens family, aspect ratio, palette, grain/texture), camera language (e.g. "locked-off, slow push-ins only, one handheld moment at climax"), sound/music approach, pacing (avg shot length target), what to avoid.
4. **Style frames.** 3–6 stills representing: hero wide, hero close, the "problem" mood, the "resolution" mood, typography/graphics. Approve palette and light before shot list.
5. **Shot list.** One row/JSON object per shot (see §13). Include intention column.
6. **Storyboard → animatic.** Thumbnails/AI stills in sequence, timed, with temp VO/music/SFX.
7. **Execution.** Generate/shoot/render per shot with locked bibles.
8. **Review & selects.** Shot checklist then sequence checklist (§17).
9. **Edit/grade/sound/finish.** Match grade across shots; sound sells 50 %+ of perceived quality (heuristic).

### 2.2 What a treatment looks like (template)

```
TITLE / LOGLINE: ...
AUDIENCE / PLATFORM / LENGTH / ASPECT: 
EMOTIONAL ARC: [0-5s curiosity] [5-20s tension] [20-35s release] [35-45s CTA warmth]
VISUAL RULE: contrast = COLOR (cold→warm); affinity = line (horizontal), space (deep), movement (slow)
LOOK: 35 mm spherical-equivalent, 2.39:1 / 16:9, T2.8 shallow, soft key from camera-left, 4:1, 3200K practicals vs 6500K window fill; grain light; halation low
CAMERA LANGUAGE: locked or slow push-in 4-6 s; no handheld until beat 4
REFERENCES: (A) lighting; (B) blocking; (C) editing rhythm
SOUND: room tone + sparse piano; VO calm, 150 wpm
AVOID: whip pans, lens flares, text on image, fast zooms, symmetrical faces with melted hands
```

### 2.3 Decision rules (emotion → shot choice)

| Intention | Size | Angle | Lens | Movement | Light |
|---|---|---|---|---|---|
| Intimacy / empathy | CU, MCU | eye level | 50–85 mm, f/1.8–2.8 | locked or very slow push-in | soft, motivated key, 2:1–3:1, warm |
| Power / dominance | MS to MCU | low (10–25° up) | 24–35 mm | slow push-in or dolly with subject | hard top/back light, 4:1+ |
| Vulnerability / smallness | WS/EWS | high (15–45° down) | 24–35 mm | slow pull-out or static | flat or dim, cool |
| Unease / paranoia | any | dutch 5–15°, or slightly high | 18–28 mm | handheld micro-drift, slow creep | low-key 8:1, green/cyan cast |
| Isolation | EWS with negative space | eye or high | 24–35 mm wide or 135 mm compressed | static | muted, desaturated, soft |
| Surveillance / voyeurism | MS/WS | high or through obstruction | 135–300 mm | locked, tiny drift | naturalistic |
| Awe / scale | EWS + tiny human | low or aerial | 14–24 mm | crane up/drone reveal, 6–10 s | golden hour / backlit haze |
| Energy / chaos | MS/CU rapid | varied | 24–35 mm | handheld, whip pan | contrasty, mixed color |
| Revelation | start tight → reveal | — | — | pull-out / pan reveal / rack focus | light change |
| Nostalgia / romance | MCU, shallow | eye | 50–85 mm anamorphic-look | slow lateral truck/arc | golden hour 3500K, haze, bloom |
| Comedy | static wide/medium, symmetrical | eye | 28–40 mm | locked, whip pans for punchlines | high-key, 2:1 |
| Tech/product hero | ECU macro + MS | low-ish 5–15° | 50–100 mm macro | slow orbit 30–90° over 4–6 s | soft box strip rim, gradient BG |

---

## 3. SHOT SIZES

| Code | Name | Frames | Communicates | Typical duration |
|---|---|---|---|---|
| EWS | Extreme wide / establishing | Subject tiny in environment | Scale, place, isolation, geography | 3–6 s |
| WS / LS | Wide/long | Full body + surroundings | Relationship to environment, blocking | 2–5 s |
| FS | Full | Head to toe | Body language, costume | 2–4 s |
| MWS / cowboy | Knees up | Action + some context | 2–4 s |
| MS | Waist up | Conversation, neutral | 2–5 s |
| MCU | Chest up | Emotion with posture | 2–5 s |
| CU | Face (chin to forehead) | Emotion, thought | 1.5–4 s |
| ECU | Eyes/mouth/detail | Intensity, insert detail, fear/obsession | 0.5–2 s |
| Insert | Object detail | Plot info, tactile detail | 0.5–2 s |
| OTS | Over shoulder | Relationship, dialogue, power by depth | 2–5 s |
| POV | Character's view | Subjectivity | 1–3 s |
| Two-shot | Two subjects | Relationship | 3–6 s |

Rules: scene opens wide (orient), goes in as emotion rises, goes wide again for release. Don't cut between nearly identical sizes (e.g. MS→MCU same angle is a "jump"); change by ≥2 steps or ≥30°. [H]

Face size heuristic for AI: for faces to render reliably, MS or tighter is better than WS (small faces in WS often distort in current models). [M]

## 4. ANGLES

- **Eye level:** neutral/relatable. Default.
- **Low angle (10–30° up):** power, heroism, threat; in extreme (worm's-eye) → monumentality. Ceiling visible adds claustrophobia (Citizen Kane).
- **High angle (15–45° down):** vulnerability, surveillance, overview; **overhead/top-down (90°):** map-like, god's-eye, pattern, fate; also great for food/product flat lays.
- **Dutch/canted (5–30°):** instability; use sparingly; >30° reads as camp/comic-book. Never for a whole film.
- **POV:** subjectivity; pair with a reaction shot.
- **Over-the-hip, ground-level, through-foreground (frames-within-frames):** voyeurism and depth.
- Camera height conventions: eye ~1.6 m; "dutch" and "low" typically 0.3–1 m; kitchen-counter hero 0.9 m for product.

---

## 5. LENS / FOCAL LENGTH / DEPTH OF FIELD

(Full-frame/Super35-equivalent mm. On Super35 (~1.5x crop) halve-ish; AI models respond to "35mm" as a style token rather than physics.)

| mm | Look | Use | Notes |
|---|---|---|---|
| 12–16 | Extreme wide, strong distortion | Interiors, architecture, action cam, fisheye gags | Faces warp at <1 m; Gaspar Noé, Spike Jonze |
| 18–24 | Wide, expansive, deep DOF | Landscapes, establishing, handheld action, unease close-up | Kubrick's Barry Lyndon lens ~ 36 mm; Wes Anderson uses 27–40 mm |
| 28–35 | Natural-wide, "storyteller" | Default narrative, docs, Steadicam, walk-and-talk | 35 mm is the most "human" |
| 40–50 | Neutral, eye-like | Dialogue, naturalism | Fincher/Deakins often 27–40 and 40–50 |
| 65–85 | Portrait, mild compression, flattering | Close-ups, beauty, romance | f/1.8–2.8 gives creamy BG |
| 100–135 | Compression, isolation | Tight CU, product macro, sports | Nolan/Hoyte often large formats w/ 50–80 |
| 200–400+ | Heavy compression, voyeur, flattened planes | Surveillance, sports, "crowded city" stacking, sun-over-skyline | Heat haze visible |

**Compression:** the longer the lens, the closer BG appears to the subject (same subject size means camera moves back). Use for crowded/claustrophobic, romantic sun disc, stacking skyline. Wide lens + closer camera expands space, exaggerates movement toward/away (dolly in on 24 mm feels fast; on 85 mm feels slow).

**Depth of field (full frame, subject at ~2 m):**
- f/1.4–2.0: extreme shallow, dreamy, portrait; risk: soft focus errors, "AI bokeh blob" look.
- f/2.8–4: cinematic default (shallow but readable context).
- f/5.6–8: deep enough for groups/blocking; "deep focus" (Welles, Gordon Willis) f/11–16 on wide lens.
- f/16–22: landscapes, diffraction; star-bursts on point lights.
- Shallow DOF = psychological focus/isolation; deep DOF = environment matters, objectivity, group tension. Rack focus = shift of attention/relationship.

**Anamorphic look:** 2x squeeze → 2.39:1 native, horizontal blue streak flares, oval bokeh, slight barrel and falling-off edges, shallower look; reads "epic/cinematic/70s–Hollywood". Good for AI prompts: "anamorphic lens flare, oval bokeh, 2.39:1" — flares can be overused; add only if look calls for it.

**Other optics:** split diopter (two planes in focus, De Palma), tilt-shift/macro for miniature feel, vintage glass (Cooke look: warm, soft; Helios swirly bokeh), diffusion (Black Pro-Mist: halation/glow, lifts blacks), halation (red glow around highlights, 35 mm film), film grain (Kodak Vision3 500T: tungsten, 250D: daylight).

---

## 6. CAMERA MOVEMENT VOCABULARY

| Move | Physical meaning | What it says | Typical speed/duration | Easing / notes |
|---|---|---|---|---|
| Static / locked-off | Tripod | Observation, stability, tension through stillness, comedy | any | Default; commit to it |
| Pan | Rotate horizontally | Follow, survey, connect two things | Slow 10–20°/s; reveal 30°/s | Ease in/out; end with a composed frame |
| Tilt | Rotate vertically | Reveal scale/character, up = awe, down = fear | 10–25°/s | Start composed, end composed |
| Dolly in / push-in | Move toward | Increasing focus, intimacy, dread, realization | 3–8 s, 10–25 % growth; very slow 30 s "creep" | Slow ease-in, steady, optionally ease-out |
| Dolly out / pull-back | Move away | Revelation of context, isolation, release | 3–8 s | Reveal element at end |
| Truck / lateral track | Move sideways | Follow, parallax, survey, Wes Anderson planimetric tracks | 0.5–1.5 m/s | Parallax FG sells depth |
| Pedestal | Vertical move | Reveal, subtle rise | slow | |
| Crane / jib | Arc & rise | Grand reveal, scene opening/closing | 5–10 s | Ease in/out; finish on wide |
| Handheld | Operator jitter | Documentary, immediacy, anxiety, chaos | continuous micro-motion 0.5–2 Hz | Don't prompt "shaky" for calm scenes; "subtle handheld" for naturalism |
| Steadicam / gimbal | Floating smooth follow | Dreamlike following, immersion (Shining hallways) | Walk pace 1.2–1.5 m/s | Lead from front or follow from behind |
| Drone / aerial | Free 3D | Scale, geography | 3–5 m/s, 6–12 s | Combine with orbit/ascend; mind horizon level |
| Zoom (optical) | Change FL | Documentary urgency, 70s style (Altman), voyeur | slow creep 5–15 s or crash zoom 6–12 frames | Looks flatter than dolly (no parallax) |
| Dolly zoom (Vertigo) | Dolly + opposite zoom | Disorientation, realization (Jaws, Goodfellas) | 3–5 s | Needs strong BG structure |
| Orbit / arc | Circle around | Hero presence, product, emotional peak | 90–360° in 4–10 s | Constant radius, constant subject size |
| Whip pan | Fast pan with blur | Transition, comedic/shock, time jump | 4–8 frames | Hide cut in blur; match direction on both sides |
| Rack focus | Change focal plane | Shift of attention/revelation | 0.5–2 s | Needs shallow DOF |
| Push-through / fly-through | Passing through apertures | Scene transitions, tunnels, "oner" illusion | | Cheap in CG/AI |
| Parallax slide (2.5D) | FG/BG layer offsets | Depth in MG/stills | 2–6 s | See §12 |

Move rules: (a) one primary camera move per shot; combos (push + pan) only if motivated; (b) a move needs a start frame and an end frame composed for a reason; (c) speed should match emotion — slow = weight/dread, fast = energy; (d) on wide lenses movement feels faster; (e) do not move the camera during dialogue unless the move is a slow emotional push.

For motion graphics/CSS-like easing: camera pushes `cubic-bezier(0.4,0,0.2,1)` or `easeInOutSine`; whip `easeInExpo` to blur then `easeOutExpo`. Keep scale growth ≤ 1.0→1.15 over 4–6 s for subtle "Ken Burns"; ≤1.3 for stronger. [L]

---

## 7. COMPOSITION

- **Rule of thirds:** place eyes on upper third line, subject on left/right third; **power points** at intersections. Good default [H]. Combine with lead room.
- **Centered/symmetric:** authority, absurdism, ritual, fate, dread (Kubrick one-point perspective; Anderson planimetric).
- **Golden ratio/phi grid:** similar to thirds, slightly tighter (0.382/0.618).
- **Leading lines:** roads, corridors, edges; point to the subject; converge at vanishing point.
- **Negative space:** isolation, calm; put the subject in a corner with huge sky/wall.
- **Depth layers:** FG (dark, out-of-focus element, 5–15 % of frame) – MG (subject) – BG (environment, light). Atmospheric haze increases with distance.
- **Frames within frames:** doors, windows, mirrors; suggest confinement/voyeurism.
- **Headroom:** MCU/CU: ~5–10 % of frame height above head; cropping the top of the head OK in CU for intensity. **Lead/look room:** more space on the side the subject faces/moves; less = anxiety/trapped.
- **Balance & visual weight:** large, dark, high-contrast, saturated objects are heavy; balance with small bright points.
- **Horizon:** on a third line, not center unless symmetrical; level unless dutch is intentional.
- **Eyeline:** Looking in same direction as reading direction (left→right) = positive/progress; opposite = obstacle (Block-style heuristics; cultural dependence).

### Aspect ratios
| Ratio | Use | Notes |
|---|---|---|
| 2.39:1 (scope) | Epic, landscapes, wide dialogue 2-shots | CU feels tight & dramatic; fewer headroom problems |
| 2.0:1 (Univisium) | streaming | |
| 1.85:1 | Classic cinema, balanced | |
| 16:9 (1.78) | YouTube, TV, default | |
| 4:3 / 1.37 | Nostalgic, intimate, Anderson inner-time | |
| 1:1 | Social feed | |
| 4:5 | Instagram feed vertical; more vertical real estate than 1:1 | |
| 9:16 | Reels/TikTok/Shorts | |

### Composing vertical (9:16)
- Subject in the center 60 % width, between 15 % and 70 % height; safe zones: leave top ~12 % and bottom ~20–25 % clear of key content/captions (platform UI).
- Use stacked depth (FG at bottom, subject mid, BG sky) and tall subjects (people, buildings).
- Prefer MCU/CU; wide shots lose subject. Use push-ins and vertical tilts/pedestals (tilt down to reveal) rather than lateral pans.
- Generate natively at 9:16 where the model supports it; don't crop 16:9 (loses composition).

---

## 8. CONTINUITY GRAMMAR

- **180° rule:** an imaginary axis between two subjects (or along a motion vector); keep the camera on one side so left/right positions & screen direction stay consistent. Cross it only with a neutral shot (on the axis), a visible camera move across, or a deliberate disorientation beat.
- **30° rule:** consecutive shots of the same subject must differ by ≥30° of camera position or ≥2 sizes.
- **Eyelines:** In shot-reverse-shot, A looks screen-right, B screen-left; heights matched; lens matched (same focal length for both singles unless intentionally unequal); OTS shots mirror.
- **Screen direction:** subject traveling left→right must keep going left→right in following shots; change only via a neutral head-on/tail-away shot or cutaway.
- **Match on action:** cut mid-movement (≈ on the 2nd–3rd frame of action) so the viewer's attention carries; 
- **Matching:** props, wardrobe, hair, light direction, time of day, weather.
- **Coverage pattern (dialogue):** Master (WS two-shot) → OTS A / OTS B → CU A / CU B → inserts (hands, object) → cutaways (environment) → reaction shots. Minimum for AI: master + 2 singles + 1 insert.
- **Action coverage:** WS (geography) → MS (what) → CU (detail) → POV (experience) → reaction. 
- **Establishing → closer → insert** for new locations.
- **Eye trace/cut on motion:** place the focal point (eyes) in the same screen zone across a cut (match eyes to eyes) to reduce cognitive effort (Walter Murch's "rule of six": emotion 51 %, story 23 %, rhythm 10 %, eye-trace 7 %, 2D plane 5 %, 3D space 4 %).
- **Axis in AI generation:** specify "camera on the left side of the table, subject A faces right" in every shot prompt. Model-by-model: reference images of the previous shot help; check that mouth/face direction matches.

---

## 9. BRUCE BLOCK'S VISUAL COMPONENTS — OPERATIONAL

Components: **space, line & shape, tone, color, movement, rhythm** (and story structure's intensity curve). Principle: **contrast** = increase tension/intensity; **affinity** = decrease/relaxation. Plot the story's intensity curve (exposition low → conflict rising → climax → resolution), then map the visual intensity to match (visual structure mirrors story structure).

| Component | Contrast (high intensity) | Affinity (low intensity) | Knobs for AI/CG/MG |
|---|---|---|---|
| Space | Deep space, extreme perspective, wide lens, converging lines | Flat space, telephoto, planimetric | focal length, camera height, FG/BG separation |
| Line | Strong diagonals/verticals vs horizontals | Consistent horizontals | camera angle; leading lines; dutch |
| Shape | Triangle/jagged vs circle | Repeated rounded shapes | prop/set design; framing shapes |
| Tone (value) | High-contrast, dark vs bright, ratio 8:1 | Narrow tonal range, low contrast | key/fill ratio; grading curve |
| Color | Complementary/saturated clash (orange/teal), hue shift | Monochrome/analogous, desaturated | palette hex list, grade |
| Movement | Fast, multi-directional, camera + object | Slow/still | speed (§6), direction |
| Rhythm (editing/ cut frequency) | Short ASL, irregular | Long takes, regular | ASL targets |

Operational recipe:
1. Divide script into beats; assign intensity 1–10 for each.
2. Define baseline (affinity) look: e.g. low saturation, long lens, horizontal lines.
3. At each rise, change **one** component to contrast; at the climax change 2–3.
4. Use **progressive contrast** (gradually), **sudden contrast** (shock), and **tonal contrast cuts**.
5. Keep a "visual rule" log: component → meaning (e.g. red = danger throughout).
6. Check by thumbnailing the sequence in a contact sheet — the intensity graph should be visible (e.g., saturation and contrast climb).

Color theory use: warm/advance, cool/recede; complementary pairs: orange/teal (skin vs shadows), magenta/green (sickly), yellow/purple; analogous = harmony; monochrome = mood (Matrix green, Blade Runner 2049 orange). Skin-tone line in vectorscope sits around the 11 o'clock to 1 o'clock "I-line"; keep skin consistent when grading. 

---

## 10. LIGHTING LANGUAGE

### 10.1 Three-point and ratios
- **Key**: primary, defines shape/direction; **Fill**: lifts shadows; **Back/rim/hair**: separates from BG; **Kicker**: edge from the side-back; **Background/practicals**: depth.
- **Ratio** (key+fill):fill (or key:fill in stops): 1:1 (0 stops) flat; 2:1 (1 stop) soft, beauty/comedy; 3:1 (~1.6 stops); 4:1 (2 stops) dramatic standard; 8:1 (3 stops) low-key/noir; 16:1 (4 stops) chiaroscuro/silhouette-ish.
- **High-key**: bright, low contrast, even → comedy, commercials, optimism, tech product; **Low-key**: dark, high contrast, pools of light → thriller, noir, horror, drama.
- **Hard vs soft:** hard (small/far source, sharp shadow edges) = drama, texture, sunlight; soft (large/close/diffused, overcast, bounce) = flattering, naturalistic, gentle. Source size relative to subject matters: closer & bigger = softer.
- **Key direction:** Short lighting (shadow-side toward camera) slims face & more dramatic; broad lighting wider face; top light = menace; under-light (up-light) = horror; front/flat = clinical; back-light = silhouette/rim; side light 90° = split lighting (duality).
- **Patterns:** Rembrandt (triangle of light on shadow cheek, key ~45° up and 45° side), butterfly/paramount (key above front), loop, split, broad/short.
- **Motivated light:** every key traces back to window, lamp, screen, fire, sun, neon. Add "haze/smoke + shaft of light" (volumetric god rays) for depth: volumetric = visible beams through atmosphere.
- **Practicals** (visible lamps) add depth and warmth; dim them to avoid clipping; push 2–3 K warmer than key.
- **Silhouette:** expose for BG, no front light; strong shape readability; backlit by sun or window.
- **Rim/edge:** separates dark subject from dark BG; color-contrasted rim (cyan/magenta) = sci-fi/music-video.
- **Eye light/catchlight:** a small highlight in the eyes brings life; missing catchlights → "dead" look; AI often yields good ones, CG often lacks.

### 10.2 Color temperature by time of day (approx)
| Condition | Kelvin | Feel |
|---|---|---|
| Candle | 1800–1900 | very warm |
| Sodium streetlight | ~2000 | orange |
| Tungsten household | 2700–3200 | warm interior |
| Sunrise/sunset | 2000–3500 | |
| Golden hour (low sun) | 3500–4500 | soft warm, long shadows, ideal for romance |
| Midday sun | 5200–5600 | neutral/harsh |
| Daylight film/HMI | 5600 | |
| Overcast | 6500–7000 | soft cool |
| Open shade | 7500–8000 | blue |
| Blue hour (twilight) | 9000–12000 (apparent) | deep blue ambient, glowing warm windows |
| LED/fluorescent | 4000–6500, green spike | office/sickly |
| Moonlight (motivated) | stylized 4000–7000 blue | night "movie blue" |

Mixed temperature (warm practical vs cool ambient) is the cheapest way to create depth and "cinematic" feel.

### 10.3 Lighting by genre
| Genre | Style | Details |
|---|---|---|
| Thriller/noir | Low-key, hard, 8:1, side/top light, slashes (Venetian blinds), wet streets, practical pools, cyan/amber | Fincher: green-yellow tint, top light, practical sources, dark BG |
| Horror | Underexposed, under/top lights, flicker, single motivated source, desaturated or red/green | negative fill |
| Romance/drama | Soft key, warm golden hour, backlit hair, haze, bloom | 2:1–3:1 |
| Comedy/commercial | High-key, bright even, saturated, 1.5:1–2:1 | |
| Sci-fi | Neon rim, cyan/magenta/orange, volumetric haze, screens as light sources | Blade Runner 2049: huge soft/hard single sources, orange dust |
| Documentary | Available light, soft window | |
| Product/tech | Strip softboxes, gradient BG, rim edges, specular highlights controlled; black-acrylic floor reflections | |
| Epic/fantasy | Golden-hour backlight, god rays, hard sun, large wide scale | |
| Music video | Colored gels, strobe/flashes, hard backlight, smoke, high contrast | |
| Corporate explainer | Clean high-key, soft key, subtle brand color accent in BG | |

---

## 11. DIRECTOR / DP SIGNATURE STYLES AS PARAMETER SETS

(Confidence [M]; treat as stylistic prompts, not physical facts. Never use "in the style of [living artist]" in publishable AI prompts if platform policy forbids; use the parameters instead.)

| Style | Lens | Movement | Composition | Palette | Lighting | Pacing |
|---|---|---|---|---|---|---|
| **Kubrick** | Wide 18–35 mm; Zeiss 50 mm f/0.7 candle-lit (Barry Lyndon) | Steadicam glide, slow zoom-out/in, symmetrical dolly | One-point perspective, centered, long corridors, deep space | Cool/neutral + red accents, sterile whites | Practical-only (Barry Lyndon), top soft box overheads (2001/Shining) | Slow, long takes, deliberate |
| **Wes Anderson** | 27–40 mm wide, deep focus; | Lateral tracks, whip pans, top-down inserts, tableaux | Planimetric, strictly symmetrical, centered; props centered; frame-within-frame; text cards | Pastels: pink/mustard/teal, saturated, color-blocked per film | Flat, bright, even, soft frontal | Fast dialogue, precise snap cuts, chapters |
| **Fincher** (Cronenweth/Messerschmidt) | 27–40 mm, sharp, deep stops f/4–5.6 (RED/digital clean) | Locked or motivated slow dolly; no handheld; impossible CG moves through objects | Strict thirds, deliberately level, rule-of-thirds eye-line; over-shoulder | Desaturated, green/yellow/teal, low shadow detail | Low-key, top-lit, practical-motivated, 4:1–8:1 | Precise, tight, 2–4 s shots, many takes |
| **Villeneuve / Deakins / Fraser** | 24–40 mm wide, large format; Deakins' soft-light wraps | Slow push/dolly, very restrained, majestic | Huge scale, tiny figures, negative space, monolith shapes | Monochrome palettes per world (orange Dune: Arrakis, Blade Runner 2049 orange/teal), fog | Large soft single source, haze, silhouettes, fog | Slow burn, 5–10 s holds, sound heavy |
| **Nolan / Hoyte van Hoytema** | IMAX 65 mm/70 mm, 50–80 mm for large format, tight faces | Handheld on IMAX for intimacy, practical, dynamic, whips; big practical | Huge frames, CU faces, symmetrical set pieces, shifting AR | Naturalistic, desaturated, blue/steel; practical grain | Natural daylight, strong top/side, low fill | Intercutting multiple timelines, ticking, long scenes with escalating music |
| **Wong Kar-wai / Christopher Doyle** | 18–28 mm wide, close, step-printed 12–16 fps, undercranked/slow shutter | Handheld, whip, step-printed motion blur | Off-center, obstructed (foreground bars, frames), close crowded, tilted | Saturated neon: green, red, teal, amber | Practical neon, mixed colors, high contrast | Fragmented, languid + ecstatic jump |
| **Spielberg** | 21–35 mm, low angle, 1.85/2.39 | Elegant long takes; dolly in on faces (the "Spielberg face"), oners with blocking in depth | Staged in depth with FG/MG/BG; reflections; light as divine (backlit shafts, lens flare) | Warm-cool filmic | Strong backlight, haze, silhouettes | Classical continuity, motivated moves |
| **Edgar Wright** | 18–35 mm, extreme CU inserts | Fast zooms, whip pans, snap-zoom | Action-synced edits, repeated visual gags, symmetrical | Bright & punchy | Neutral | Rhythm-cut to music, 0.3–1 s shots for montages, sound-synced |
| **Terrence Malick / Lubezki** | Ultra-wide 14–21 mm, natural light only | Floating steadicam, circling, upward tilts to sun/trees | Low angle, backlit nature, fragments; incomplete faces | Golden/magic hour, natural | Only natural light, magic hour, lens flare | Voice-over poetic, elliptical editing |
| **Ridley Scott** | Multi-camera long lens (4–6 cameras, 50–135 mm), anamorphic | Dolly with smoky shafts, sweeping | Layered depth, painterly, backlit, smoke | Cold steel with amber highlights | Hard backlight through smoke/rain/fans, shafts, practical-lit | Epic, texture heavy |
| **Makoto Shinkai** (anim) | 'Photographic' lens simulation: long lens bokeh, lens flare, bloom | Slow pan/tilt, parallax drifting, dolly | Dramatic skies, thin lines, trains, wires, rain | Saturated gradient skies, cyan/magenta/orange, glowing | Strong backlight, rim, volumetric clouds, specular rain | Lyric montage with pop song |
| **Commercial tech/product** | 50–100 mm macro | Slow orbit, slider, push-through | Centered hero on gradient, macro details | Brand colors + black/white | strip lights, rim | 0.5–1.5 s cuts to beat |
| **Music video (glossy)** | 14–35 mm anamorphic | Gimbal orbit, whips, jump cuts, speed ramps | Symmetry, bold color, wide dancer FS | Neon, gel color | hard backlight, strobe, haze | cuts on beat (BPM), 1–2 beats per shot |
| **Documentary** | 35–50 mm + 85 | Handheld subtle, static interview | Thirds, lead room, B-roll cutaways | Natural | Window light | ASL 4–6 s |

---

## 12. DIRECTING ANIMATION, 3D & MOTION GRAPHICS

- **Staging (Disney principle):** Present one idea at a time, clearly. Use silhouette: the key action reads in black-and-white thumbnail; avoid overlapping limbs; hands in open space.
- **Layout (Pixar-style):** Layout = virtual camera + blocking + staging in the 3D set. Rough: thumbnails → 3D blockout "previs" with camera → approved layout → animation. Choose lens (Pixar typical: 27–50 mm equivalents for characters, long lens for intimacy), camera height at character eye level, avoid wide-angle faces.
- **Camera in 3D/Blender:** Set focal length (sensor 36 mm), DOF using f-stop and focus object, camera path with Bezier/ease (default Blender easing "Bezier" or "Ease in-out"); motion blur shutter 0.5 (180°); 24 fps cinematic, 30 for web/UI, 60 for sports/gaming; grade in linear → Filmic/AgX.
- **2D / 2.5D virtual camera (After Effects/Remotion):** Separate layers (FG, MG, BG, sky); apply Z-depth translations with parallax: BG moves ~20–40 % of FG; subtle scale (1.00→1.08 over 4 s) + slight drift; add depth blur (Gaussian 0–10 px by depth), atmospheric haze, light leak, grain overlay. Use 3D camera in AE for dolly parallax. For Remotion, use `interpolate()` with `Easing.bezier(0.4,0,0.2,1)` on `scale` and `translateX`.
- **Motion graphics rules:** Hierarchy: 1 hero element per beat; 3–5 s per concept; text holds ≥1.5 s; ease everything (ease-out arrivals ~300–500 ms, ease-in departures ~200–300 ms); stagger 2–4 frames between elements (50–100 ms); anticipation + overshoot (5–10 %) for liveliness; consistent motion language (all slides same direction); overlap & follow-through; avoid linear motion; sync hits to audio beats (±1 frame). Grid-based composition with safe margins (5 % action safe, 10 % title safe).
- **Readability:** Min text size: 5 % of frame height for body, ≥7 % for titles on 1080p ( ≥ 54 px titles / ≥ 36–40 px body mobile). Contrast ratio ≥ 4.5:1.
- **Transitions in motion design:** Match-cut via shape/color, wipe along motion direction, scale-through; avoid cheesy transitions (spins, page curls).

---

## 13. TRANSLATING DIRECTION INTO AI VIDEO PROMPTS

### 13.1 What the vendors say (verified)
- **Google Veo (Vertex prompt guide, fetched):** Elements: subject, action, scene/context, camera angles, camera movements, lens & optical effects, visual style, temporal elements, audio, cinematic terms (match cut, jump cut, montage, split diopter), negative prompts. Camera motion terms: static, pan, tilt, dolly, truck, pedestal, zoom, crane, aerial/drone, handheld, whip pan, arc. Angles: eye-level, low, high, bird's-eye, worm's-eye, dutch, CU/ECU/MS/FS/wide/OTS/POV. Lens: wide-angle, telephoto, shallow/deep DOF, lens flare, rack focus, fisheye, vertigo. Lighting: natural/artificial/cinematic (Rembrandt, noir, high/low-key), volumetric, backlighting, golden hour. Audio: say explicitly, put audio in separate sentences, specify SFX/ambient/dialogue with tone & accent. Use negative prompt field with nouns ("wall, frame") rather than "no walls". "Some advanced camera angles and lenses aren't officially supported." Subtle evolution works best in short clips.
- **Third-party Veo 3.1 guides:** 7-layer formula [Camera & Lens]+[Subject]+[Action & Physics]+[Environment]+[Lighting]+[Style & Texture]+[Audio]; e.g. "locked at eye level, MCU on a 35mm lens". Recommended length 100–200 words (single-source, unverified).
- **Runway Gen-4 / 4.5:** Start simple then iterate adding detail; formula [Camera Movement] + [Scene] + [Action] + [Details]; negative phrasing not supported and can produce opposite results — say "the camera remains still"; camera motion + motionless subject conflict, so describe camera and subject separately; image-to-video: describe motion only, not the image content.
- **Sora 2 (third-party summaries of OpenAI cookbook; unverified directly):** shot-list style: scene description, Cinematography block (shot type, lens, movement, lighting source/direction/quality/color temperature, palette), action beats, dialogue lines; one action per shot; multi-shot prompts as separate blocks; 80–150 words concise.
- **Kling/Luma:** No fetched official source; practitioners report camera terms (pan, tilt, zoom, orbit, tracking) in text plus camera-control presets/parameters; verify per-version. [L]

### 13.2 Universal prompt template
```
[SHOT SIZE + ANGLE], [LENS mm, aperture/DOF], [CAMERA MOVE + speed + start→end].
[SUBJECT: specific descriptors, wardrobe, 1 identity anchor] [ONE ACTION, present tense, with physical detail].
[ENVIRONMENT, time of day, weather, art direction.]
[LIGHTING: source, direction, quality, ratio, Kelvin]. [PALETTE: 3 colors]. [STYLE/FILM STOCK/TEXTURE].
Audio: [ambience]. [SFX]. [Dialogue "..." with tone].
Negative (separate field): [text, watermark, extra fingers, warped faces, jitter]
```
Example: "Medium close-up, eye level, 85mm lens at f/2, slow push-in over 6 seconds. A woman in a mustard wool coat watches rain run down a train window, her breath fogging the glass. Dusk, blue-hour exterior with warm amber station lamps behind her. Soft cool key from the window camera-left, warm rim from the lamps, 3:1 contrast. Palette: teal, amber, charcoal. Shot on 35mm film, fine grain, subtle halation. Audio: rain on glass, distant announcement, low string drone."

### 13.3 Best practices
- Camera token first (models weight early tokens).
- Name speed explicitly ("very slow", "over 6 seconds").
- Ask for *one* camera move; state the movement's *endpoint*.
- Describe physical motion & cause (cloth, hair, steam) for realism.
- Anchor identity with consistent descriptor + reference image; keep lens/lighting vocabulary identical across a sequence.
- Use start-frame/end-frame (first/last frame) features for controlled moves & clean transitions.
- Duration: generate 5–8 s; trim to 2–5 s of the best portion; models degrade near the end.
- Avoid: text in frame, complex hands, crowds with distinct faces, rapid cuts within a clip (models make unmotivated cuts), too many adjectives, contradictory instructions ("static but sweeping").
- For long scenes, plan shots as separate clips + editorial cuts; use "match cut" prompting only on first/last frame workflows.
- Physics: describe weight; avoid "floaty" with "slow motion" misuse (slow-mo makes AI look floaty — specify "real-time speed" unless needed).
- 9:16 and 16:9 native flags; re-describe composition for vertical.

### 13.4 SHOT SPEC JSON SCHEMA
```json
{
  "shot_id": "S03_04",
  "sequence": "S03",
  "intent": "viewer realizes she is being watched; dread rising",
  "duration_s": 4.0,
  "fps": 24,
  "aspect": "2.39:1",
  "size": "MCU",
  "angle": {"type": "high", "degrees": 20},
  "lens": {"focal_mm": 85, "aperture": "f/2.0", "dof": "shallow", "look": "anamorphic-oval-bokeh"},
  "movement": {"type": "push_in", "speed": "very_slow", "start_framing": "MCU", "end_framing": "CU", "easing": "ease_in_out", "duration_s": 4.0},
  "composition": {"grid": "thirds_left", "lead_room": "right", "layers": {"fg": "rain-streaked glass", "mg": "subject", "bg": "blurred platform lights"}, "screen_direction": "subject faces screen-right", "axis_side": "camera-left of table"},
  "subject": {"id": "ELENA", "descriptor_lock": "mid-30s woman, short black bob, mustard wool coat", "action": "turns her head slowly toward camera-right, eyes widening", "performance": "controlled fear, stillness, breath held"},
  "environment": "empty night train platform, wet concrete, fog",
  "lighting": {"key": "cool window light from camera-left, soft", "fill": "minimal", "back": "warm amber rim from platform lamps", "ratio": "4:1", "kelvin": {"key": 7000, "rim": 3000}, "mood": "low-key"},
  "palette": ["#1B2A33", "#E0A458", "#8FB8C9"],
  "style": "35mm film, fine grain, subtle halation",
  "mood": "dread",
  "transition_in": {"type": "cut", "on": "match_action_head_turn"},
  "transition_out": {"type": "cut", "to": "S03_05 POV reveal"},
  "audio": {"ambience": "rain, distant train hum", "sfx": ["single footstep echo at 2.5s"], "music": "low drone, rising", "dialogue": null, "vo": null},
  "continuity": {"props": ["umbrella in left hand"], "wardrobe": "same coat", "time": "blue hour", "prev_shot_axis": "same"},
  "negative": ["text", "watermark", "warped hands", "extra people"],
  "generation": {"model": "veo|sora|runway|kling|blender|remotion", "mode": "i2v", "ref_images": ["style_frame_02.png"], "seed": null, "takes": 3},
  "qa": {"status": "pending", "notes": ""}
}
```
Second example (motion-graphics/Remotion): `{"shot_id":"M02","duration_s":3.5,"type":"kinetic_title","text":"Faster by design","font_size_pct":8,"layout":"center","camera":{"type":"scale","from":1.0,"to":1.08,"easing":"easeInOutSine"},"in":{"type":"slide_up","ms":400,"easing":"easeOutCubic"},"out":{"type":"fade","ms":250},"palette":["#0B0F1A","#FFFFFF","#FF5A36"],"audio":{"hit_at_s":0.4}}`

Third example (Blender): camera `lens=50, sensor=36, f_stop=2.8, focus_object=Hero, keyframes: frame1 loc(0,-6,1.4), frame 144 loc(0,-4,1.4) interpolation=BEZIER, rotation fixed, shutter 0.5, fps 24`.

---

## 14. STORYBOARDS & ANIMATICS WITH AI

**Workflow (fast):**
1. Write beat sheet (8–25 beats) with intent per beat.
2. For each shot, generate 1–3 boards with an image model using the same style prefix & character reference (consistent seed/ref image/LoRA). Prompt: "storyboard panel, [size], [angle], [subject/action], pencil/gray-marker, 16:9". For final-look "style frame" use the target look instead.
3. Assemble in ffmpeg/Remotion timeline at the target duration; add temp VO (TTS), temp music, SFX placeholders; add simple Ken Burns push for camera moves.
4. Review with checklist; adjust shot durations, order, sizes.
5. Lock picture (animatic approved) → generate final clips; replace boards.

**What the animatic validates:** (1) total runtime & pacing (ASL), (2) clarity of story (can a stranger summarize it?), (3) continuity (axis, screen direction, eyeline), (4) shot-size variety & escalation, (5) VO/text readable and in sync, (6) music/sound structure, (7) cost (number of shots that need video generation vs reuse).

ffmpeg animatic sketch: `ffmpeg -loop 1 -t 3 -i s01.png ...` concat with `zoompan=z='min(zoom+0.0008,1.12)':d=72:s=1920x1080` for push-ins.

---

## 15. DIRECTING PERFORMANCES (VO, ACTORS, AI AVATARS)

- Direct with **action verbs / intentions** ("to reassure her", "to hide that he's hurt"), **obstacle** ("but he can't say it"), **stakes**, and **sense memory/specifics**, not result adjectives ("sadder").
- **VO artists / TTS:** specify pace in words per minute — conversational 150–160 wpm, explainer 140–160, trailer 110–130, ad/energetic 170–190, audiobook 150; pitch (low/warm vs bright), smile in voice, pauses (beat = 0.4–0.8 s; breath), emphasis words, energy 1–10, character of listener ("talking to a friend across a kitchen table"), what to avoid ("no announcer voice"). For TTS APIs (e.g. ElevenLabs-style), use punctuation/ellipses/SSML `<break time="500ms"/>`, per-sentence generation and stitching, and stability/style sliders; regenerate 3 takes and pick.
- **Actors/AI avatars:** Provide a single emotional beat per take; describe micro-behaviors (a held breath, looking away then back); eyeline target; physical business with props; reaction timing; ask for "lower intensity" — AI avatars default to over-expressive/"announcer" smiles. For facial animation use "subtle", "restrained", "micro-expression".
- Direction cycle: **Tell the objective → one adjustment per take → keep the good take as reference.**
- Lip-sync: keep shot ≥2 s, frontal or 3/4, mouth in frame, no heavy occlusion.

---

## 16. FAILURE MODES (AMATEUR & AI)

| Failure | Fix |
|---|---|
| Everything in medium shot; no variety | Plan sizes in shot list; enforce ≥2-step changes |
| Constant camera movement/"floaty drift" | Locked default; move only when motivated |
| Random zooms/pans per clip | Specify "camera remains still"/one move |
| Center-everything or edge-crowding | Intentional grid; lead room |
| Flat lighting, no direction, no separation | Specify key direction, rim, ratio, practicals |
| Inconsistent color/grade between shots | Palette hex list, same style frame, final grade pass |
| Crossing the axis | State camera side and screen direction in spec |
| Overstylized prompt soup | 1 look; 1 idea per shot |
| AI: morphing hands/faces, identity drift | Tighter framing, i2v with ref, short durations, regenerate |
| AI: unmotivated cuts inside clips | "single continuous shot" |
| AI: slow-mo floaty physics | "real-time speed", describe weight |
| AI: text gibberish | Add text in post (Remotion) |
| AI: too-perfect symmetrical smiles/over-acting | micro-expression direction |
| Dutch angle/handheld overuse | rare, intentional |
| Titles too small/too fast | min size/reading-time rules |
| Wide-angle close-ups distorting faces | ≥50 mm for CU |
| Jump cuts (similar sizes) | 30° / 2-size rule |
| Over-sharpened, plastic "AI sheen" | add grain, halation, lower clarity, film LUT, imperfection |

---

## 17. REVIEW CHECKLISTS

### Shot-level (score 0/1)
1. Intent: Is the single intended feeling/information obvious in 1 s?
2. Subject readable (silhouette, contrast, position)?
3. Size/angle/lens match the intent (§2.3)?
4. Composition: thirds/center deliberate, headroom/lead room, layers, no tangents, no cropped joints.
5. Camera move motivated, smooth, ends on composed frame, right speed.
6. Lighting: direction, ratio, motivation, color temp, catchlights.
7. Color: palette adherence; skin natural.
8. Continuity: screen direction, eyeline, wardrobe/props, time of day, axis.
9. Technical: no artifacts (hands, faces, text, flicker, morph), resolution, DOF plausible, motion blur plausible.
10. Duration right (not too long) and head/tail handles ≥ 0.5 s.
11. Audio plan matches.

### Sequence-level
1. Does the sequence tell its story muted (visual only)? Does it work with sound only?
2. Intensity curve visible: sizes tighten/rhythm quickens at climax.
3. Variety: no 3 consecutive same sizes; alternate angle/direction.
4. 180°/30° compliance; match cuts; eye-trace.
5. ASL as targeted; rhythm; breathing room after peaks.
6. Visual rule consistent; contrast used purposefully.
7. Color/grade/lens family consistent.
8. Transitions motivated, consistent.
9. First 3 s hook (for social), last 3 s payoff/CTA.
10. Safe zones and aspect-specific composition.
11. Audio/VO sync and mix (VO −12 to −16 LUFS-peak relationships; music under VO by 12–18 dB; final −14 LUFS for web).

---

## 18. QUICK-REFERENCE TABLES

**Shot duration cheatsheet** (24–30 fps): EWS 4–6 s | WS 3–5 | MS 2–5 | CU 1.5–4 | ECU/insert 0.5–2 | reaction 1–2 | action cuts 0.5–1.5 | music montage 1–2 beats | hero product 3–5 | title card 2–4.

**ASL by genre:** drama 4–8 s; thriller 2.5–4; action 1–2.5; music video 1–3; documentary interview 5–10 (b-roll 3–5); contemplative 8–20 s; Social ads 1.5–3 s.

**Camera speed cheatsheet:** slow push 10–25 % over 4–8 s; creep 5–10 % over 20–30 s; pan 10–20°/s; walking follow 1.3 m/s; crane 5–10 s; orbit 90°/5 s; whip 4–8 frames; crash zoom 6–12 frames; dolly zoom 3–5 s.

**Prompt vocabulary:** Sizes: extreme wide, wide, full, medium, medium close-up, close-up, extreme close-up, over-the-shoulder, POV, insert. Angles: eye-level, low-angle, high-angle, overhead, dutch. Moves: static/locked-off, slow push-in, pull-back, pan, tilt, truck, pedestal, crane up, orbit/arc, tracking, handheld, Steadicam, drone, whip pan, rack focus, dolly zoom. Lens: 24/35/50/85/135 mm, anamorphic, shallow/deep DOF, bokeh, macro. Light: golden hour, blue hour, overcast, Rembrandt, high/low-key, rim, backlit, volumetric/haze, neon, practicals, hard/soft. Look: 35 mm film, grain, halation, Kodak Vision3, teal-orange, desaturated, pastel.

**Ratios:** key:fill → stops: 1:1=0, 2:1=1, 4:1=2, 8:1=3, 16:1=4.

---

## 19. AGENT INSTRUCTIONS: PROCEDURE FOR AN AI DIRECTOR

1. **Brief intake.** Extract: goal, audience, platform, aspect, duration, tone, brand constraints, assets, budget (clips/credits). Ask for missing critical items only.
2. **Intent & arc.** Write logline and emotion curve with beats and time stamps (0–100 %).
3. **Visual concept & rule.** Pick ONE contrast component (Block) + affinity components. Write treatment (§2.2) incl. look, lens family, movement language, palette (3–5 hex), lighting ratio/Kelvin, references, avoid-list.
4. **Series bible.** Characters (descriptor lock + ref image), locations, wardrobe, props, palette, lens/light snippets reused verbatim in every prompt.
5. **Style frames.** Generate 3–6 stills; critique vs treatment; revise until approved. Freeze.
6. **Shot list.** Break beats into shots; choose size/angle/lens/move from §2.3; ensure variety, axis, screen direction; set durations; write shot-spec JSON (§13.4) for each shot with intent.
7. **Boards & animatic.** Generate board stills; build animatic with temp VO/music; run sequence checklist; fix pacing and clarity. Lock.
8. **Choose the tool per shot.** Photoreal/organic = AI video (i2v from style frame); precise geometry/camera/products = Blender; text/graphics/data = Remotion; stitching/grade = ffmpeg. Use AI video for ≤8 s clips, one action, one move.
9. **Prompt compilation.** Convert each JSON to the model-specific prompt (§13.2); camera first; positive phrasing; audio sentences separate; negative field separate; add reference frames; generate 2–4 takes.
10. **Shot review.** Run shot checklist (§17); pick best take; regenerate with ONE change at a time (diagnose: composition? motion? identity? lighting?). Max 3 retries then restage simpler (tighter size, static camera, fewer elements).
11. **Assemble.** Cut on action, trim to the best 2–5 s, apply consistent grade (palette LUT, grain), add speed ramps only if designed.
12. **Sound & type.** Generate VO (direction in §15), music, SFX, mix; add titles/graphics in Remotion with safe zones.
13. **Sequence review** (§17) → revisions → final export (aspect variants; vertical recompose rather than crop).
14. **Log.** Save treatment, bible, shot specs, takes, decisions, and failures to improve prompts.

---

## 21. DIRECTOR-TO-AI TRANSLATION

Principle: every director decision has three renderings: (a) a prompt phrase for an AI video model, (b) a numeric camera setup in Blender, (c) fields in `templates/shot.schema.json`. Use the same decision once, then compile to the three targets. Vocabulary is stable [E4·V1]; model syntax is volatile [V3, re-verify every 90 days].

### 21.1 Per-model syntax (verified Dec 2026)

| Aspect | Veo 3.1 [E2·V3·2026-12] | Kling [E2·V3 official / E5·V3 for 3.0] | Seedance 2.0 [E5·V3] |
|---|---|---|---|
| Formula | Cinematography + Subject + Action + Context + Style&Ambiance | Subject + Subject Movement + Scene + (Camera Language + Lighting + Atmosphere); subject movement sized for 5 s | 8 ordered elements: subject, action, scene, light/color, camera movement, style, quality, constraints; connected sentences, not keyword lists |
| Camera first? | Yes (cinematography leads) | No, camera is the optional last layer (official); third parties put it first | Camera movement is element 5, inside each shot: order = camera, subject action, spatial change, audio |
| Multi-shot | Timestamp blocks `[00:00-00:02] ...` in one 8 s clip | Up to 6 shots per output (3.0), numbered prompts with duration each | "Shot 1 / Shot 2" labels, primary action first; let model set pacing |
| Audio syntax | `SFX:` / `Ambient noise:` prefixes, dialogue in quotes | Dialogue tags `[Character A: Driver, hesitant voice]: "..."`, "Immediately" for turn changes | `{dialogue}` `(music)` `<sfx>` bracket markers |
| Negatives | Describe what should be there, or use negative-prompt field | Not stated | Positive description, constraints last ("no logo, no watermark") |
| Duration | 4/6/8 s | 5 or 10 s (official); up to 15 s (3.0) | up to 15 s (2.5: 30 s) |
| Aspect | 16:9, 9:16 | 16:9, 9:16, 1:1 | 21:9 to 9:16 |
| Reference | First/Last frame; Ingredients (reference images per role) | I2V: describe only what changes | @Image/@Video/@Audio labels, 4-5 assets best |
| One-move rule | via docs examples | "simple words, simple sentences" | "one movement type per shot" |

Also: Sora 2 cookbook [E2·V3] = prose + Cinematography block + one action beat per line + Dialogue block; Runway [E2·V3] = size, angle, move + speed, subject, lens, light; Luma Ray-2 [E2·V3] = camera in plain language ("camera orbit left") plus `concepts` (e.g. `dolly_zoom`) and `frame0/frame1` keyframes.

### 21.2 Decision -> prompt phrase -> Blender -> schema

Blender: sensor 36 mm, `sensor_fit` AUTO (landscape => horizontal) [E2·V2]. hFOV values from C-02-001..005 [T]. Subject distance for a given framing: distance = subject_height * f / (frame_height_fraction * sensor_h) approximately, so for a standing 1.7 m person filling the 16:9 frame height on 50 mm (sensor_h = 20.25 mm): d = 1.7*50/20.25 = 4.2 m [K·V1; formula standard thin-lens, not run].

| Director decision | AI prompt phrase (all models) | Blender (`bpy`) | shot.schema.json fields |
|---|---|---|---|
| EWS, tiny subject | "extreme wide shot, subject small in vast landscape, 24 mm" | lens 24 (hFOV 73.7 deg), camera 4-8 m up, f/8 | `framing.size="EWS"`, `lens_mm=24`, `fstop=8` |
| MS dialogue | "medium shot, eye level, 35 mm, locked-off" | lens 35 (54.4 deg), d ~ 2.5-3 m, camera z=1.5 m | `size="MS"`, `angle="eye"`, `lens_mm=35`, `camera_move.type="static"` |
| CU emotion | "close-up, 85 mm, shallow depth of field, f/2" | lens 85 (23.9 deg), d ~ 1.5 m, `dof.use_dof=True`, `dof.aperture_fstop=2.0`, `dof.focus_object`=eye | `size="CU"`, `lens_mm=85`, `fstop=2.0` |
| Power (low angle) | "low angle looking up, 24 mm" | camera z 0.4 m, rotate x ~ 80-85 deg, lens 24 | `angle="low"`, `lens_mm=24` |
| Slow push-in | "very slow dolly push-in over 5 seconds, camera ends in close-up" | keyframe y over 5 s: 15 % size growth from 3 m = 0.39 m = 0.078 m/s [T], Bezier ease | `camera_move.type="push_in"`, `distance_or_angle="0.4 m"`, `speed_note="~0.08 m/s"`, `easing` |
| Orbit | "slow 90 degree orbit around the product over 5 seconds" | Empty at subject, camera parented, rotate empty 90 deg over 120 frames (24 fps) = 18 deg/s [K] | `type="orbit"`, `distance_or_angle="90 deg"` |
| Handheld | "subtle handheld, natural micro-shake" | Noise modifier on location F-curve, amp 1-3 cm, freq ~1 Hz [K] | `type="handheld"` |
| Rack focus | "rack focus from foreground glass to the face" | keyframe `dof.focus_distance` or switch `focus_object`, 12-24 frames [K] | `framing.depth_layers`, `subject_action` note |
| Whip pan | "whip pan right, heavy motion blur" | rotate z 60-90 deg in 4-8 frames, `render.use_motion_blur`, shutter 0.5 [K] | `type="whip"`, `transition_out="whip"` |
| Key light 4:1 warm | "warm low sun from camera left, soft cool fill, high contrast" | Area light key; fill at 1/4 power (2 stops down => 4:1) [E4 ratio]; sun color 3600 K (blackbody node) | `lighting.key`, `lighting.ratio="4:1"` |
| 180 deg shutter | "natural motion blur" | `render.motion_blur_shutter = 0.5` (1/48 s at 24 fps) [T math] | `fps` |
| Vertical 9:16 | "vertical 9:16 composition, subject in center, space at top for caption" | resolution 1080x1920, `sensor_fit='VERTICAL'` or AUTO (portrait => vertical, so a given lens is a narrower hFOV: rethink mm) | `aspect="9:16"` plus text-safe note in `composition` |

Notes: in vertical orientation with AUTO fit the 36 mm sensor width maps to the longer side, so FOV along the long axis is the table value; keep this in mind when matching an AI prompt "35 mm" to a CG camera [K, untested in bpy]. Schema gaps (suggest adding): `intent`, `axis_side`, `screen_direction`, `eyeline`, `ratio_measured`, `kelvin`, `camera_height_m`, `shot_role` (master/OTS/insert).

### 21.3 Compile procedure
1. Read spec.json. 2. Build prompt = [size, angle, lens, move + speed] + [subject + one action] + [scene] + [light from `lighting`] + [palette from `palette_ref`] + [audio]. 3. Model order per table 21.1. 4. If `method=blender`, derive lens/fstop/keyframes from `framing`/`camera_move`. 5. Run `acceptance` list. 6. Keep one camera move; drop the move if the subject action is complex.

---

## 22. SHOT-LIST GRAMMAR

### 22.1 Coverage patterns [E4·V1 conceptual; numbers K unless tagged]
- **Scene skeleton:** establishing (EWS/WS, 3-5 s) -> master/two-shot (WS/MS, 3-6 s) -> MS singles -> CU on the emotional turn -> insert (object/hand, 0.8-1.5 s) -> reaction -> cut-out wide (2-3 s). Mascelli's five Cs map to this (angle, continuity, cutting, close-up, composition) [E5·V1].
- **Dialogue:** master, OTS A, OTS B, CU A, CU B, insert; shot-reverse-shot uses matched lens and eye height; singles 2-5 s (cut when the line ends or on the listener's reaction) [K].
- **Minimum viable AI coverage:** 1 master + 2 singles + 1 insert; generate singles from one start frame with the same lens token [K].
- **Action:** WS geography -> MS action -> CU detail -> POV -> reaction; cut on the second or third frame of movement [K].
- **Mascelli close-up taxonomy** [E5·V1]: MCU, head-and-shoulders, head CU, choker CU (eyes to lips), ECU; pick the tightest size the moment affords.
- **Cut criteria priority** (Murch) [E4·V1]: emotion 51 > story 23 > rhythm 10 > eye-trace 7 > 2D plane 5 > 3D space 4. Rule: never sacrifice a higher item for a lower one; continuity errors (bottom two = 9 %) are the cheapest to forgive.
- **Size/angle change at each cut:** at least two size steps or ~30 deg [K, classic 30-degree rule].

### 22.2 Visual rhythm with numbers
- Hollywood feature mean shot length ~10 s in 1930s-40s, <4 s after 2000 (n=160, r=-.75) [E1·V1]; extremes 26.2 s and 2.2 s [E1]. A feature is therefore a distribution, not a constant: target the median and vary (1/f-like structure appears in later films, with action closest) [E1·V1]. Salt: same ASL can hide very different distributions; log median and range [E5·V1].
- Short-form defaults (AI-video/promo) [K, derived; A/B test]: hook 0-3 s with a cut or movement every 1.5-3 s; explainer 3-6 s per concept; cinematic mood piece 4-8 s per shot; montage on beat 0.5-1.5 s; dialogue singles 2-5 s; insert 0.8-1.5 s; hold text >=1.5 s or (words/3.3)+0.5 s [K].
- Intensity graph recipe (Block) [E4·V1]: rate each beat 1-10; map to shot length (shorter = higher) and component contrast; check a thumbnail contact sheet for a visible ramp, peak, release.
- Alternation: no more than 3 consecutive shots of the same size; alternate L/R screen direction only with motivation [K].
- Reserve the longest shot of the piece for the emotional peak or the reveal; reserve the shortest burst for the transition into it [K].

### 22.3 Scene blocking for explainers
- One idea per screen; hero element at a third, secondary element opposite, text in the negative space; depth layers FG/MG/BG with parallax for 2.5D [K].
- Camera language per beat: problem = static/wide with negative space; mechanism = push-in or lateral truck revealing parts; proof = macro/insert; payoff = pull-out to reveal context [K].
- Reveal order: context -> subject -> detail -> consequence; return to the establishing frame for the CTA.
- Vertical (9:16): keep key content between 108 px and 1600 px of 1920 (TikTok bottom margin 320) and between 60 and 960 px horizontally (right margin 120) [E5·V3·2026-12]; for Reels use the stricter 220 top / 420 bottom [E5·V3]. Microdrama practice: CU/MCU/two-shot dominant, 3-5 setups per scene, key info in upper frame [E5·V3·2026-12].

---

## 23. WORKED SHOT-SPEC EXAMPLES (schema-conformant; reasoning per shot)

Method: these are design proposals [K]; numbers derive from sections 5-6, 21, and C-02 claims. Fields follow `templates/shot.schema.json`; `reasoning` is added for the director log (not a schema field).

### 23.1 Cinematic product reveal, 36 s, 16:9, 24 fps (headphones)
```json
[
{"shot_id":"P01","beat_id":"B01","duration_s":5,"fps":24,"aspect":"16:9","method":"blender",
 "framing":{"size":"EWS","angle":"eye","lens_mm":24,"fstop":8,"composition":"dark studio, product a small glint at center-right third, lots of negative space","depth_layers":["FG: floor reflection","MG: product on plinth","BG: gradient"]},
 "camera_move":{"type":"push_in","distance_or_angle":"0.9 m","easing":"cubic-bezier(0.4,0,0.2,1)","speed_note":"very slow ~0.18 m/s"},
 "lighting":{"key":"single soft strip from camera-right","ratio":"8:1","mood":"mysterious, low-key"},
 "transition_in":"cut","transition_out":"cut",
 "reasoning":"Open dark and wide = anticipation (8:1 low-key, affinity of tone). Slow push promises a reveal."},
{"shot_id":"P02","beat_id":"B02","duration_s":4,"fps":24,"aspect":"16:9","method":"blender",
 "framing":{"size":"MS","angle":"low","lens_mm":50,"fstop":4,"composition":"product centered, rim edge on contour","depth_layers":["MG: product","BG: soft glow"]},
 "camera_move":{"type":"orbit","distance_or_angle":"60 deg","easing":"ease-in-out","speed_note":"15 deg/s"},
 "lighting":{"key":"rim strips both sides","ratio":"4:1","mood":"premium"},
 "reasoning":"Low angle = stature; orbit sells form via parallax. Lens 50 avoids distortion."},
{"shot_id":"P03","beat_id":"B03","duration_s":3,"fps":24,"aspect":"16:9","method":"blender",
 "framing":{"size":"ECU","angle":"eye","lens_mm":85,"fstop":2.8,"composition":"texture of ear cushion fills frame, focus on stitching","depth_layers":["FG: blur edge","MG: texture"]},
 "camera_move":{"type":"truck","distance_or_angle":"0.15 m","easing":"linear-ease","speed_note":"0.05 m/s"},
 "lighting":{"key":"raking light 20 deg for texture","ratio":"4:1","mood":"tactile"},
 "reasoning":"Insert detail = craft claim; raking light reveals texture; shortest shot in the sequence for rhythm."},
{"shot_id":"P04","beat_id":"B04","duration_s":4,"fps":24,"aspect":"16:9","method":"ai_video",
 "framing":{"size":"MCU","angle":"eye","lens_mm":85,"fstop":2,"composition":"person in profile on left third, headphones on, looking right into negative space","depth_layers":["FG: out-of-focus plant","MG: person","BG: city bokeh"]},
 "camera_move":{"type":"push_in","distance_or_angle":"15 percent","easing":"ease-in-out","speed_note":"slow over 4 s"},
 "lighting":{"key":"warm 3600K window low camera-left, cool fill","ratio":"3:1","mood":"warm, intimate"},
 "reasoning":"Switch from CG product to human payoff: emotion beat. Looking room right. Warm/cool contrast is the one Block contrast used."},
{"shot_id":"P05","beat_id":"B05","duration_s":5,"fps":24,"aspect":"16:9","method":"blender",
 "framing":{"size":"MS","angle":"eye","lens_mm":35,"fstop":5.6,"composition":"product centered symmetrical, logo space below","depth_layers":["MG: product","BG: gradient"]},
 "camera_move":{"type":"static","distance_or_angle":"0","easing":"none","speed_note":"locked"},
 "lighting":{"key":"high-key softbox","ratio":"2:1","mood":"resolved, clean"},
 "reasoning":"Ratio relaxes from 8:1 to 2:1 across the piece: visible intensity graph, release at the end. Locked-off = confidence for CTA."}
]
```
Durations sum to 21 s here; extend with two 4-5 s feature shots and a 5 s end card for 36 s. ASL ~4 s (feature-like, [E1] for the benchmark).

### 23.2 Documentary opening, 40 s, 16:9 (a fishing village at dawn)
Shots (compact): D01 EWS aerial/drone-like rise, 24 mm, 8 s, dawn 3500-4500 K golden hour [K]; D02 WS eye level, 35 mm, 5 s, boats at shore, static; D03 MS handheld subtle, 35 mm, 4 s, fisherman mending net, available light, window-soft 2:1; D04 ECU hands + rope, 85 mm, 2.5 s, rack focus from rope to face; D05 CU interview-style portrait, 85 mm f/2, 6 s, slow push-in 10 %; D06 insert water ripples, 100 mm, 2 s; D07 MS group walking left to right, 50 mm, 4 s; D08 WS title over horizon, 35 mm, 8.5 s, crane-down feel.
Reasoning: Establish geography in 13 s (D01-D02) then enter human scale; handheld only in D03 (rule: one handheld beat), cut on action D03->D04; rack focus transfers attention from craft to person; D05 is the longest human shot (emotional anchor); D07 left-to-right = progress, held in D08. Reference style: natural light, Dune-style day exteriors with bounce fill and backlight separation [E5·V1].
Schema mapping: D01 `method=ai_video` or `blender`, `camera_move.type="crane"`; D03 `type="handheld"`; D04 `type="static"` with rack focus noted in `subject_action`.

### 23.3 Emotional character beat, 30 s, 9:16 (vertical microdrama / short)
Shots: V01 CU, 85 mm f/2, eye level, 4 s, woman reads a message, face in upper-middle third, TikTok-safe (nothing in bottom 320 px) [E5·V3]; V02 ECU phone screen, 3 s (text composited in code, not generated); V03 MCU, 50 mm, 5 s, slow push-in 10 %, breath stops; V04 insert hand lets phone slip, 2 s, 100 mm; V05 CU reaction, 85 mm, 6 s, locked-off, single tear, key 4:1 from window camera-left with cool 6500 K fill and warm practical 2700 K behind [K]; V06 high-angle MS, 35 mm, 6 s, she is small in the apartment (vulnerability), slow pull-out; V07 freeze on face, 4 s (cliffhanger end-frame, per microdrama practice that the last image decides retention [E5·V3]).
Reasoning: tight sizes dominate vertical; size escalates (CU->ECU->MCU->CU), then releases by high-angle pull-out; the longest hold (6 s) is the face. Direction: give the performer an action verb ("to hold back from calling him") not an adjective (section 15).

---

## 20. SOURCES

**Fetched / searched this session (Dec 2026):**
- Google Cloud, Veo on Vertex AI video generation prompt guide — https://docs.cloud.google.com/vertex-ai/generative-ai/docs/video/video-gen-prompt-guide (fetched)
- Google DeepMind Veo prompt guide — https://deepmind.google/models/veo/prompt-guide/
- Google Cloud blog, Ultimate prompting guide for Veo 3.1 — https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-veo-3-1
- DreamHost Veo 3.1 prompt guide — https://www.dreamhost.com/blog/veo-3-1-prompt-guide/
- Replicate, Get the most from Google Veo 3 — https://replicate.com/blog/veo-3
- fal.ai Veo 3 prompt guide — https://fal.ai/learn/devs/veo3-prompt-guide-master-google-video-generation
- Runway, AI camera prompts / camera control — https://runway.com/resources/ai-camera-prompts ; https://runway.com/resources/ai-camera-control
- Runway Academy prompt guide — https://academy.runwayml.com/prompt-guide
- Runway AI video prompting guide — https://runwayml.com/resources/ai-video-prompting-guide
- Runware Gen-4.5 directing motion — https://runware.ai/docs/models/runway-gen-4-5/guides/directing-motion
- ImagineArt Gen-4.5 prompt guide — https://www.imagine.art/blogs/runway-gen-4-5-prompt-guide
- OpenAI Sora 2 prompting guide (referenced via summaries; verify) — https://cookbook.openai.com/examples/sora/sora2_prompting_guide
- Sora 2 summaries: https://fal.ai/learn/devs/how-to-write-prompts-sora-2 ; https://higgsfield.ai/blog/SORA-2-Prompt-Guide-How-to-Create-Viral-Videos-Like-a-Pro ; https://artlist.io/blog/sora-2-prompting/ ; https://wavespeed.ai/blog/posts/sora-2-prompting-tips-better-videos-2026
- JSON prompting for Veo 3.1 — https://dev.to/yigit-konur/best-practices-of-json-prompting-for-video-generation-models-examples-for-veo-31-1mc0

**Canonical references relied on from prior knowledge (not re-fetched; confidence [M]):** Bruce Block, *The Visual Story*; Joseph Mascelli, *The Five C's of Cinematography*; Steven Katz, *Film Directing Shot by Shot*; Gustavo Mercado, *The Filmmaker's Eye*; Blain Brown, *Cinematography: Theory and Practice*; Walter Murch, *In the Blink of an Eye*; StudioBinder shot-size/lighting-ratio/camera-movement guides (studiobinder.com); No Film School; American Cinematographer interviews (Deakins, Hoyte van Hoytema, Lubezki, Doyle); Disney's 12 principles (Thomas & Johnston); Pixar in a Box layout lessons (Khan Academy).

Gaps: Kling and Luma official prompt guides not retrieved; per-director parameter sets and several numeric heuristics ([L]) should be validated with A/B generations before being hard-coded into skills.


**Pass-2 sources actually fetched or searched (Dec 2026):**
- StudioBinder: https://www.studiobinder.com/blog/ultimate-guide-to-camera-shots/ ; https://www.studiobinder.com/blog/different-types-of-camera-movements-in-film/ ; https://www.studiobinder.com/blog/focal-length-camera-lenses-explained/ ; https://www.studiobinder.com/blog/lighting-ratios/ ; https://www.studiobinder.com/blog/how-to-film-short-drama-clips/ ; https://studiobinder.com/blog/walter-murch-rule-of-six
- Official AI docs: https://developers.openai.com/cookbook/examples/sora/sora2_prompting_guide ; https://kling.ai/quickstart/text-to-video-prompt-guide ; https://docs.lumalabs.ai/docs/video-generation ; https://runway.com/resources/ai-camera-prompts ; https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-veo-3-1 ; https://docs.cloud.google.com/vertex-ai/generative-ai/docs/video/video-gen-prompt-guide ; https://docs.blender.org/api/5.3/bpy.types.Camera.html (search result)
- Third-party AI guides: https://runway.com/resources/seedance-2-0-prompt-guide ; https://blog.fal.ai/kling-3-0-prompting-guide ; https://docs.byteplus.com/docs/en/modelark/seedance-2-0-prompt-guide.md (retrieved text was images only)
- Research on shot length: https://pmc.ncbi.nlm.nih.gov/articles/PMC3485803 ; https://pmc.ncbi.nlm.nih.gov/articles/PMC5849648 ; https://www.psychologicalscience.org/observer/the-science-of-hollywood-blockbusters-2 ; Cinemetrics (Salt) https://cinemetrics.uchicago.edu/article/5dcb488e-0f5c-4a5c-824b-a052518861ba (search only; cinemetrics.lv page returned 503)
- DP/crafts: https://arri.com/news-en/lighting-blade-runner-2049- ; https://blog.frame.io/2024/04/15/the-cinematography-of-dune-2-part-two-greig-fraser/ ; https://www.motionpictures.org/2014/12/2014-in-review-dp-robert-yeoman-on-the-grand-budapest-hotel/ ; https://www.nofilmschool.com/grand-budapest-hotel-aspect-ratios ; https://nofilmschool.com/what-close-ups-are-for ; https://nofilmschool.com/2017/05/understanding-lighting-ratios-what-are-they-and-why-do-they-matter ; https://nofilmschool.com/jeff-cronenweth-lessons (little technical content) ; https://www.cined.com/emotional-close-ups-of-oppenheimer-conversation-with-cinematographer-hoyte-van-hoytema/ (partial)
- Search-only (snippets): ASC Blade Runner 2049 / Dune / Oppenheimer articles (theasc.com), Filmmaker Magazine Deakins and Cronenweth (403 on fetch), ARRI 1917 pages, Petapixel Oppenheimer, Britannica lighting (403), Block (O'Reilly, UT Austin wiki), Mascelli summaries.
- Platform/vertical: https://www.ignitesocialmedia.com/content-creation/what-are-the-safe-zones-for-tiktoks-and-instagram-reels/ ; https://filmthreat.com/features/what-are-the-characteristics-of-vertical-micro-dramas-key-insights-on-length-and-format/ ; https://www.kapwing.com/resources/how-to-create-a-high-quality-micro-drama/ (search only)

---

## Gaps & unverified

- Per-genre ASL: Cutting et al. give only trend and r values in text; genre means live in figures/supplements not retrievable here. Cinemetrics.lv database returned 503. Numbers for "drama 4-8 s / action 1-2.5 s" in section 18 remain K.
- Blain Brown's "Cinematography: Theory and Practice": no excerpt retrieved; Kelvin table (section 10.2) beyond the 3,200-3,400 K film-light range is K, as are the 2:1-to-comedy / 8:1-to-noir moods beyond StudioBinder's wording.
- Bruce Block: only secondary summaries and the UT wiki principle; the "intensity graph" recipe is my operationalisation (K).
- ASC primary interviews (Deakins BR2049/1917, Fraser, Hoyte van Hoytema, Cronenweth, Yeoman) were blocked or truncated (403/empty); director/DP parameter sets in section 11 are K except the items cited in C-02-034..039. Fincher "no handheld / level horizon" and Kubrick, Wong Kar-wai, Malick, Ridley Scott, Shinkai, Edgar Wright rows were not re-verified.
- Official Seedance (BytePlus) and Kling 3.0 pages not read directly (images only / third-party). Luma Ray-3/newer models not checked. All AI-model facts V3: re-verify by 2027-03.
- Blender: `aperture_fstop`, `focus_distance`, motion-blur shutter, and orbit/noise recipes were not executed (bpy not installed in this container); mapped from API docs and repo code. Portrait `sensor_fit` behavior untested.
- Platform safe zones are third-party (not official organic specs) and change 3-5 times a year; Shorts figures missing.
- Eyeline/headroom percentages (5-10 % headroom, camera speeds, orbit deg/s, push-in %) are practitioner heuristics (K / E5), not sourced from a measured study.
- Section 23 examples are un-rendered design proposals; no generation was run to test model compliance.
- Pass-1 body numbers without inline tags default to K as stated at the top; a full line-by-line re-tag of sections 1-19 was not completed.
