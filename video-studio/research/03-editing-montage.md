# 03 — Editing / Montage: Theory, Craft, Pacing, Automation

Audience: an AI director (Claude Code) that assembles video programmatically (ffmpeg, Remotion, Resolve scripting, Whisper, librosa). Everything below is written as operational rules. Confidence tags: [H] high (multiple concordant sources / primary text), [M] medium (practitioner consensus, numbers vary), [L] low (single source or my synthesis; treat as a starting default and A/B it).

Research note: web search in this session was limited (the Cutting/PMC data and auto-editor docs were confirmed; most other numbers are from primary texts I know well — Murch, Dmytryk, Cutting, Cinemetrics — and widely repeated practitioner consensus). Anything tagged [L] is a tunable default, not a law.

---

## 1. TL;DR OPERATING RULES (22)

1. **Emotion first.** Murch's Rule of Six, weighted: Emotion 51 / Story 23 / Rhythm 10 / Eye-trace 7 / 2D plane 5 / 3D space 4 [H]. When rules conflict, sacrifice from the bottom up: break 3D continuity before 2D, 2D before eye-trace, ... never sacrifice emotion for continuity.
2. **Cut when the new information is needed, not when the old is exhausted.** Every cut needs a motivation: new information, emotional shift, rhythm, or attention reset. No motivation = no cut.
3. **Cut on the blink / thought boundary.** People blink at end of thought; cut at sentence ends and just before/after the speaker's blink, not mid-word. Default cut point on speech = 2–4 frames before the next word's onset (at 24–30 fps), leaving the breath outside the cut.
4. **Cut on action**: place the cut at 30–70% through a movement (peak velocity), matching direction and screen position; overlap the action by 1–3 frames on the incoming shot if it feels like it "hiccups" [H/M].
5. **J-cut / L-cut by default for dialogue and VO**: lead audio 6–24 frames (0.25–1.0 s) at 24–30 fps; 12 frames (0.5 s) is the standard starting point [M].
6. **Shot-length target by intent (modern):** action/trailer 1–2.5 s; YouTube retention-edit talking head 2–5 s between visual changes; documentary/essay 4–8 s; contemplative/drama 6–15 s; TikTok/Reels 1.2–3 s per visual change [M]. Vary: never more than 3 consecutive shots within ±15% of the same length unless deliberately metric.
7. **Pattern interrupt every 3–7 s on talking-head YouTube and every 1.5–4 s on Shorts** (cut, punch-in, B-roll, text, SFX, zoom change). A *visual change* beats a *cut* — it can be a 110–125% punch-in [M].
8. **Punch-in zoom values:** 105–112% for subtle emphasis alternation (A/B angle), 115–130% for emphasis/punchline, up to 150% only when source is 4K→1080p. Never upscale beyond source pixels. Alternate wide / punched-in on successive sentences [M].
9. **Ease zoom moves** (ease-in-out or fast-out-slow-in), 6–12 frames for a "snap" zoom, 2–6 s for a slow push. Linear zoom reads as amateur [M].
10. **Remove dead air with measured margins:** silence threshold −30 to −35 dBFS (≈3–5% in auto-editor), min silence to cut 0.25–0.35 s, keep 0.10–0.20 s margin each side. Keep natural sentence pauses of 0.3–0.5 s and paragraph pauses 0.6–1.0 s; zero-pause delivery fatigues [M].
11. **Cut to music on beat; land visual accents on downbeats of bars 1, 5, 9 (phrase starts) and drops.** Cut *on* the beat for hard hits; cut 1–3 frames *before* the beat for a "feels on-beat" result because audio perception lags visual (picture slightly early) [M].
12. **BPM→frames:** frames_per_beat = fps × 60 / BPM. 120 BPM @24 = 12; @30 = 15; @60 = 30. Quantize cuts to the nearest frame, accumulate in float time (do not round per beat → drift) [H].
13. **SFX on every meaningful visual change** (whoosh on whip/zoom, hit on text, riser into reveal). Place SFX 2–4 frames before the visual hit for impact feel. Don't SFX every single cut at the same loudness [M].
14. **Transitions:** hard cut is 90%+ of all transitions. Dissolve = time passage/ lyrical mood (12–24 frames typical, up to 2 s); dip to black = chapter end; whip/swish 4–8 frames with motion blur; wipes only if motivated by an object [H/M].
15. **Never cut across a jump-cut-sized change (<30° or <~25% size change, same angle) unless it's a deliberate jump-cut style.** Real fix: change shot size by ≥1 step (WS→MS) or angle ≥30°, or punch in ≥ 10–15% [H].
16. **Audio never lies about quality:** viewers forgive soft focus, not bad audio. Fix audio pops with 2–6 ms (≈ 96–288 samples @48 kHz) micro-fades on every audio cut; crossfade room tone across edits [H].
17. **Loudness targets:** −14 LUFS integrated for YouTube/streaming social (−1 dBTP ceiling), dialogue ≈ −16 to −12 LUFS short-term, music under VO at −18 to −24 dB relative (duck 12–18 dB), −16 LUFS for podcasts/mobile-first, −23/−24 LKFS for broadcast [H].
18. **Captions:** 1–3 words per phrase on Shorts (big, 0.25–0.6 s per word chunk), ≤ 2 lines × 42 chars on long-form; every on-screen text must be readable: min duration = max(1.0 s, 0.3 s + words × 0.25 s) (≈ 4 words/s reading ceiling for short titles) [M].
19. **Over-editing hurts:** jump-cutting every sentence, 15+ effects/minute, stacked zooms + SFX + captions on emotional/tutorial content raises fatigue and drops trust. Match density to content: tutorials/essays can't sustain Shorts-level density [M].
20. **Color order:** normalize exposure/white balance → balance/match shots → contrast → saturation → look/LUT last (or LUT first only if it's a camera-log technical transform, then grade after). Skin tone sits on the vectorscope skin-tone line (~123° / "I-line"), regardless of ethnicity (luma varies) [H].
21. **Picture lock before sound mix/color/VFX.** Version files `ProjectName_v###_YYYYMMDD`; after lock, only trims of ≤ 0 net duration.
22. **QA every render automatically:** detect black frames, freeze frames, silence gaps, clipping, flash frames (<3 frames shots), loudness; then spot check frame-by-frame at every transition (section 8 checklist).

---

## 2. THEORY MADE OPERATIONAL

### 2.1 Murch's Rule of Six [H]
From *In the Blink of an Eye* (Murch, 1995/2001). Ideal cut satisfies all six; priorities:

| Criterion | Weight | Operational test for an AI/programmatic editor |
|---|---|---|
| Emotion | 51% | Does the cut reinforce what the viewer should *feel* now? Choose the take/shot with the best performance, not the best continuity. For VO-driven: choose the B-roll whose mood (color, motion, music key) matches the sentence sentiment. |
| Story | 23% | Does the cut advance the narrative / argument? Each shot must carry new information. Test: delete shot; if nothing is lost, delete it. |
| Rhythm | 10% | Is the cut at a point that feels rhythmically right (beat, breath, phrase end)? Quantizable: align to word boundaries, beats, or existing cut cadence. |
| Eye-trace | 7% | Where is the viewer's eye in shot A (use saliency/face box), and is the focal point of shot B near it? Keep focal points within ~⅓ frame of each other on fast cuts; or deliberately jump across for impact. |
| Two-dimensional plane of screen | 5% | Screen direction/left–right consistency, graphic composition continuity. |
| Three-dimensional space | 4% | Actual spatial continuity (180° rule, matching geography). First thing to break. |

Practical: if a 3D continuity error exists but emotion/story/rhythm are right, keep the cut. Audiences notice emotional falseness, not eyeline mismatches of a few degrees. A "perfect-continuity" cut that is emotionally flat loses.

### 2.2 Blink theory [H/M]
Murch: cut where the actor (or listener) would blink — blinks mark the end of a thought. Operational: cut at end of an utterance, or at the speaker's gaze shift; avoid cutting mid-thought. Also: *"Cut when the viewer's next question forms."* Humans blink ~15–20×/min at rest, less when attentive. Murch's other heuristic: the duration of a shot should relate to how long it takes viewers to absorb the information (read the frame); a new, complex frame needs ≥ 1 s + (visual complexity).

### 2.3 Kuleshov effect [H]
Meaning arises from juxtaposition: same neutral face + soup / coffin / child → different perceived emotion. (Replications are mixed — Prince & Hensley 1992 failed to replicate the strongest claims; modern studies find a moderate effect, esp. on valence.) Operational: choose the cutaway/B-roll **to color the interpretation** of the preceding speaker line; never place a shot after a line unless it's congruent with the intended emotion. For AI-generated B-roll: after a negative statement place cool/desaturated/slow shots; after triumph place warm/wide/fast.

### 2.4 Eisenstein's five methods [H]
1. **Metric:** cuts by absolute length per a scheme (e.g., every 2 s / 48 frames), regardless of content. Use: ticking-clock tension, "machine" rhythm, beat-grid montage.
2. **Rhythmic:** cuts follow the content within the shot (movement in shot dictates length); continuity of motion/cut on motion.
3. **Tonal:** edit by emotional tone/the dominant "feel" (light, color, mood) — fits the Kuleshov approach; used in song montages / mood sequences.
4. **Overtonal (associative):** cumulative combination of metric+rhythmic+tonal; secondary tones resonate. Practically: layered sequences where cut cadence, color, and sound motif all progress together (a trailer's final build).
5. **Intellectual:** shots collide to create an abstract idea (Eisenstein's *October* god-statues). In YouTube essays: metaphorical B-roll ("market crash" → toppling dominoes). Use sparingly; one per 60–90 s [L].

Decision mapping: **explainer/essay → rhythmic + intellectual; hype/montage → metric + tonal; trailers → overtonal; vlog → rhythmic.**

### 2.5 Continuity / invisible editing (Dmytryk, Hollywood style) [H]
- Master-shot → coverage; 180° rule; 30° rule (move ≥30° between consecutive shots of same subject); match on action; match eyelines; matching screen direction; consistent props/hand positions.
- Dmytryk's rules ("On Film Editing"): never cut without positive motivation; whenever possible cut *to* a new shot at a moment of movement; prefer a *cut* over a *dissolve*; every cut should contain new information; the "cut" is hidden when audio leads or continues; cut away *before* the audience gets bored (leave them wanting).
- Shot-size grammar: WS (establish) → MS (relate) → CU (emotion) → ECU (peak) → reverse for "release". Sequence progression 'WS→CU' accelerates intimacy.

### 2.6 Cutting on action, eye-trace, direction
- Cut mid-movement; match speed and direction; hide the cut inside the motion blur (esp. whip pans).
- Eye-trace: viewer's gaze shifts ≈ 150–300 ms after a cut to the new salient point. Keep faces' eyes in the same screen area on conversational cuts (reduces saccades), or deliberately alternate.
- Screen direction: movement left→right continues left→right unless a neutral shot (head-on) intervenes.

---

## 3. CUT & TRANSITION TAXONOMY WITH FRAME-LEVEL SPECIFICS

Frame values given at 24 fps (multiply by fps/24 for others).

| Transition | What | When to use | Frame specifics | Amateur tell |
|---|---|---|---|---|
| **Hard cut** | Instant change | Default; ~90–95% of cuts | Cut on motion peak or just before next word onset (2–4 f) | Cutting mid-word; random timing |
| **J-cut** | Next shot's audio begins before its picture | Introduce new scene/speaker, smooth dialogue; VO leading to B-roll | Audio lead 6–24 f (0.25–1 s); 12 f default; longer (36–48 f) for scene-ambience lead-ins | Lead too short (<4 f = reads as a mistake); lead cuts off previous sentence |
| **L-cut** | Previous audio continues over next picture | Reaction shots; B-roll over speaker's sentence; keep conversation flowing | Audio tail 12–36 f; the speaker's line should resolve before the picture returns | Showing B-roll while speaker's key word's lip-sync is visible |
| **Match cut (graphic)** | Shape/color/position of subject matches across cut | Time/space jumps with thematic link (2001 bone→satellite) | Align the matching element to within ~2–3% of frame position; hold 0 transition | Shapes not aligned; scale mismatch |
| **Match cut (action)** | Movement continues across different location/shot | Door open→ different place; cutting on action | Cut at 30–70% of movement; overlap or trim so velocity is continuous (no double-step) | Repeated or skipped movement frames (1–2 f of repeated pose) |
| **Match cut (sound)** | Sound bridges (scream→train whistle) | Transitions between scenes with shock | Sound overlaps 0–6 f over the cut | — |
| **Smash cut** | Abrupt cut from quiet/calm to loud/intense (or reverse) | Comedic/ shock; hard topic pivot | Audio goes 0→100% on frame 1 of new shot; preceding silence/fade 12–24 f | Overusing; no preceding setup |
| **Jump cut** | Same subject, same framing, time elided | Talking head tightening; retention style | Needs ≥ 10–15% scale change (punch-in) to read as intentional "snap"; otherwise 0 change = "glitch" | Pure repeat framing w/ head position jump; inconsistent audio room tone |
| **Cross-cutting / parallel** | Alternate two scenes | Simultaneity, tension, comparison | Shortening alternation: e.g., 8 s / 6 s / 4 s / 2 s accelerating; alternate on thematic rhyme | No visual hook linking the two |
| **Montage sequence** | Series of short shots condensing time | Training, journey, process, hype | 8–16 shots, 0.5–2 s each (metric: 12–24 f); on beat; progressive escalation in size or intensity | Random order; same shot size/color repeating |
| **Cutaway** | Shot of something else cut away from main action | Cover edits, add info, tighten | 1.5–4 s; return to main on beat | Cutaway unrelated to current line |
| **Insert** | Close-up detail of element in scene | Show product/screen/object | 1–3 s; match screen content; add subtle motion (1–5% push) | Static frozen screenshot for >4 s w/o motion |
| **Whip pan / swish** | Fast pan blurs out, next shot whips in | Energetic location/topic changes | Blur frame(s) 3–6 f total at 24 fps (±2 f each side); both whips same direction; add whoosh 3 f before the blur | Whip too long (>8 f) or directions opposite |
| **Invisible transitions (object/mask wipe)** | Foreground object (arm, door, pillar, dark frame) covers lens/frame, cut hidden behind it | Seamless scene-to-scene "one take" feel; "oner" TikToks | Cut at the frame the object fully occludes (≥ 90% coverage); 2–8 f window; match movement velocities | Visible cut line, speed mismatch |
| **Dissolve (cross-fade)** | Blend A→B | Time passage; dreamlike; emotional lyrical montage; ending | 12–24 f typical; 36–72 f for slow; never for mid-sentence in dialogue or high-energy YouTube | Default "cross dissolve" between every clip |
| **Fade to/from black** | Dip | Beginning/end, chapter breaks | 12–24 f out; hold black 6–12 f; also audio fade | Fade in middle of a sentence |
| **Speed ramp** | Time remap variable speed | Emphasis; action beats; transitions on beat | Ramp over 6–12 f; 100%→ 20–40% → 100%; ramp *into* hit; use optical flow or ≥120fps source; sync ramp apex to beat | Ramp w/ 24 fps source & frame-blend ghosting |
| **Freeze frame** | Hold a single frame | Emphasis, text label, comedic beat, end of scene | 12–48 f; add white flash 1–2 f / SFX; freeze at peak expression; avoid freeze with video noise being static (add 1–3% slow scale) | Frozen with moving grain/overlay mismatch |
| **Split screen** | Multiple panes | Simultaneity, comparison, reaction, call | Pane sizes grid-aligned; animate in 8–12 f ease; each pane has a clear focal point | Different color grade/black levels per pane |
| **Flash / strobe frame** | 1–2 f white | Impact beat | ≤2 f; once per impact | Unintentional flash frame (single stray 1 f from another clip) |
| **Zoom transition / push** | Scale up exits A; next shot scaling down | Energetic YouTube; match on scale | 8–12 f; ease; motion blur on | Overused on every cut |

**Dialogue cutting formulae (24/25/30 fps)** [M]:
- Cut at end of an utterance: leave 0.15–0.25 s (4–6 f) tail after last phoneme before cut for natural; trim to 2–3 f for retention style.
- Start next clip 2–4 f before first phoneme for natural; 0–1 f for "tight".
- Reaction shot inserted into conversation: 0.5–1.5 s (12–36 f).
- Sentence-to-sentence silence: standard 6–12 f (0.25–0.5 s); paragraph/topic change 15–30 f (0.6–1.25 s); dramatic beat 36–72 f.

---

## 4. PACING SCIENCE

### 4.1 ASL (average shot length) data
Confirmed/anchored sources: Cutting, DeLong & Nothelfer (2010) *Attention and the evolution of Hollywood film* (Psych Science) — 150 films 1935–2005 sampled; ASL fell from ~15 s to ~2.5 s in many genres per popular summaries; fractal-like (1/f) structure of shot-length sequences emerged, mimicking attention fluctuations [H]. Cutting, Brunick, DeLong 2011/2014 reanalysis: 160 films, significant release-year and shot-number effects; the decline is not linear (quadratic) and variance within years is large [H]. Sound-era caveat: some studies argue mean misleads, use *median* (shot length distribution is right-skewed lognormal) [H].

Approximate ASL figures (seconds) [M — compiled from Cinemetrics/Salt/Cutting; treat ±30%]:

| Context | ASL |
|---|---|
| Hollywood late 1920s–30s | 10–15 (early sound) |
| Hollywood 1960s | 8–10 |
| Hollywood 1980s | 5–6 |
| Hollywood 2000–2010 (all genres) | 3–4 (Cutting 2005 sample ≈ 3–4; median lower ≈ 2.5–3) |
| Modern action (Bourne Ultimatum ≈ 1.5–2; Quantum of Solace ≈ 1.7) | 1.5–2.5 |
| Typical dialog drama (modern) | 4–7 |
| Slow cinema (Tarkovsky/Tarr/etc.) | 20–60+ (Béla Tarr ≈ 100+) |
| Theatrical trailers | 1.5–2.5 (final act 0.5–1) |
| Music videos | 1.5–3 |
| TV news packages | 3–5 |
| Documentary (observational / Netflix-style) | 5–10 |
| YouTube long-form talking-head retention edit (Ali Abdaal-type) | 2.5–5 (visual change interval ~3–4 s) [M/L] |
| MrBeast-style videos | visual change every ~1–3 s on average; many 5–8 f micro-cuts; (practitioner-reported; widely cited "cut every 2 seconds") [M] |
| Johnny Harris / Vox-style explainer | 3–6 s shots with constant animated maps/inserts; ≥ 1 new visual per sentence [M] |
| TikTok/Reels/Shorts | 1.2–3 s [M/L] |

Rule: **choose the target ASL by genre first, then add variance** (±40% sd; lognormal; occasional 2× longer breather shots every 6–10 shots).

### 4.2 Pacing → emotion mapping [M]
- Short shots + increasing cut frequency = tension/excitement/panic; long shots = contemplation/dread/intimacy.
- **Accelerating sequence:** geometric shortening e.g. 4.0, 3.0, 2.2, 1.6, 1.2, 0.8 s (ratio ≈ 0.75). Peak → hard stop (smash cut/silence 12–24 f) → long shot as release.
- **Decelerating:** reverse ratio 1.25 — for winding down/closure.
- **Breathing room:** after every 20–40 s of high density insert a 3–6 s lower-density beat (wide establishing, held shot, silence in music, music drop-out). Trailers: "silence before the hit" 6–12 f.
- Information density: a new shot with complex information needs ≥ 1.5–2 s; titles/screens with text need reading time; ≤1 s shots only for already-known/simple visuals or rhythmic flicker.
- 1/f structure: Cutting finding that shot lengths in good films exhibit long-range correlations (fractal). Operationalize: don't randomize i.i.d.; generate sequences with *clusters* of short shots followed by clusters of long ones (e.g., generate fractional Gaussian noise with Hurst H≈0.7–0.9 and map through exp() to lognormal ASL) [M/L].

### 4.3 Retention-edit consensus (YouTube) [M]
Sources: practitioner talks, r/NewTubers, r/editors, MrBeast leaked production doc (2023 "How to Succeed in MrBeast Production" – emphasizes retention graph reviews, "every second must be earning its keep", cut anything that dips), editor interviews. Consensus:
- **First 30 seconds:** hook within 0–5 s; visual change at least every 1–2 s in first 15 s; promise + stakes + preview payoff. Remove all intros/logos. Retention at 30 s is the key metric; typical good long-form: 70%+ at 30 s [L].
- **Pattern-interrupt frequency:** talking head: change every 3–5 s (zoom, cut, insert, text, graphic); screen recordings: cut/zoom every 4–8 s; b-roll montage: every 1–3 s.
- **B-roll density:** 40–70% of runtime in explainer/essay format covered by b-roll (A-roll audio continues); 20–40% for personality vlog; ≥1 insert per ~6 s.
- **On-screen text:** key-phrase emphasis ≈ every 10–20 s; kinetic captions on Shorts continuous.
- **SFX:** whoosh/hit/pop on text pop-ins, zooms, transitions; also ambient bed under B-roll; music bed −20 to −26 dB below voice.
- **Dead air:** remove pauses >0.4 s except purposeful; remove "um/uh/like" when ≥ 80 ms and not disfluency-as-character; keep 1 breath per ~3 sentences to sound human (see §6).
- **"Jump cut every sentence" vs cinematic:** the fast style raises average view duration for entertainment/commentary audiences (younger), but cinematic/slow style wins for travel, documentary, premium-brand. Over-editing symptoms: viewer fatigue, retention flat then drop at "relief" points, comments saying "too fast/ADHD". Mitigation: alternate fast and slow sections; use the "retention graph" to find dips and fix the segment (cut, reorder, add visual) not globally accelerate.
- Retention graph reading: sharp drop in first 5 s = hook/packaging mismatch; slope after minute 1 = pacing/relevance; spikes = replays (reuse that style); dips at sponsor reads = move sponsor placement/shorten to <45 s.
- Data points to treat cautiously [L]: Wistia/other studies: engagement drops fastest in first 10 s; videos under 2 min hold ~70% avg; 10+ min ~ 40–50% [typical].

---

## 5. MUSIC EDITING

### 5.1 BPM → frame math
frames_per_beat = fps·60/BPM; seconds_per_beat = 60/BPM; bar(4/4) = 4 beats; phrase = 4 or 8 bars.

| BPM | 24 fps beat (f) | 25 | 30 | 60 | bar @24 (f) | 8 bars (s) |
|---|---|---|---|---|---|---|
| 80 | 18.0 | 18.75 | 22.5 | 45 | 72 | 24.0 |
| 90 | 16.0 | 16.67 | 20.0 | 40 | 64 | 21.3 |
| 100 | 14.4 | 15.0 | 18.0 | 36 | 57.6 | 19.2 |
| 110 | 13.09 | 13.64 | 16.36 | 32.7 | 52.4 | 17.45 |
| 120 | 12.0 | 12.5 | 15.0 | 30 | 48 | 16.0 |
| 128 | 11.25 | 11.72 | 14.06 | 28.1 | 45 | 15.0 |
| 140 | 10.29 | 10.71 | 12.86 | 25.7 | 41.1 | 13.7 |
| 150 | 9.6 | 10.0 | 12.0 | 24 | 38.4 | 12.8 |
| 174 | 8.28 | 8.62 | 10.34 | 20.7 | 33.1 | 11.0 |

Non-integer values: compute cut times in seconds from the beat grid, then round **once** to the nearest frame — never round per-beat step (drift). At 23.976/29.97 fps use fps = 24000/1001 etc.

### 5.2 Where to cut [M]
- **Downbeat/bar 1 of phrase (every 4 or 8 bars):** scene changes, new section, title cards.
- **Beats 1 & 3 (strong):** primary cuts; **offbeats/8ths:** fast montage flicker.
- **Beat-rate rule:** slow section: one cut per 1–2 bars; verse: per bar or per 2 beats; chorus/drop: per beat or per ½ beat. Never cut every beat for >8 bars (fatigue) unless trailer climax.
- **Accent hits (snare roll, drop, crash):** put the biggest visual change (zoom, flash 1–2 f, freeze, text) *on* the hit; riser → cut 1 beat before drop to black (6–12 f of silence/blackout) → full hit on downbeat.
- Visual leads by 1–3 f (perceptual sync); For music with slow attack (strings) cut ~3–6 f before the transient peak.
- Cutting **to** music vs **music to** picture: for VO/explainer, *music follows picture* (edit music to length); for montage/music video, *picture follows music*.

### 5.3 Editing music to length
1. Detect beats/downbeats (librosa/madmom; or use track metadata/stems).
2. Choose the target length L. Find section boundaries (librosa `segment.agglomerative` on chroma/MFCC, or `librosa.segment.recurrence_matrix`) at bar boundaries.
3. Loop-point search: pick two downbeat positions A<B (≥ 1 bar, prefer phrase multiples) maximizing similarity of the 1–2 bars before A and B (cosine on beat-synchronous chroma+MFCC); crossfade 1/8–1/2 beat (equal-power, ~30–120 ms) at the beat boundary; or cut at the zero-crossing.
4. Ending: end on a downbeat with the track's natural outro (use final 1–2 bars), or tail-reverb decay; else fade 1.5–3 s (music fade ≥ 2 s sounds intentional; <1 s abrupt).
5. Stems (if available, e.g., Demucs/Suno stems): keep drums+bass through loop, fade melodic stems; duck melody under VO via sidechain (see ffmpeg `sidechaincompress`).
6. Ducking: music −18 to −24 dB under speech; attack 20–50 ms; release 300–600 ms; return to −10 to −14 dB in b-roll-only gaps. Add a 1–2 dB dip with an EQ (cut 1–4 kHz by 3–4 dB on music) for intelligibility.
7. Verify: no click at the splice (check waveform at 100× zoom, crossfade zero-crossing), phase coherent.

---

## 6. DIALOGUE / VO EDITING

- **Breath removal:** Remove loud inhalations (>−35 dB RMS over 80–250 ms) before sentence starts in tight styles; retain or attenuate by −10 to −15 dB (reduces without abruptness) in natural styles. Never remove all breaths in long VO (uncanny) [M].
- **Pause lengths (24–30 fps)** [M]:
  - intra-sentence comma: 4–8 f (0.15–0.3 s)
  - sentence boundary: 8–14 f (0.3–0.5 s)
  - paragraph/topic: 18–30 f (0.6–1.0 s)
  - dramatic: 36–72 f (1.5–3 s)
  - Retention-tight VO: sentence boundary 4–8 f; paragraph 10–15 f.
- **Pacing tightening ratio:** a raw talking-head cut typically reduces to 70–85% of raw length through silence + retakes removal; heavy retention edit 50–65% [M]. Global time-stretch of speech limited to ≤ ±5–8% (pitch-preserving, e.g. rubberband / `atempo` 1.05–1.08) before artifacts audible; 1.1–1.25 is audible but acceptable for fast-paced explainers.
- **Speech rate targets:** English VO 150–170 wpm (documentary ~140–155; YouTube energetic 170–200; Shorts 180–220). Convert: wpm→ words/s = wpm/60. Duration estimate = words/ (wpm/60).
- **Room tone:** record/clone 10–30 s per location; fill every gap (since cut silence = dead digital silence = obvious edit). Crossfade audio edits 2–6 ms minimum (hard), 10–30 ms for noisy rooms, 50–150 ms to cross room tone changes. Keep noise floor consistent: −55 to −60 dBFS target for clean VO; denoise light (≤ 6–10 dB reduction).
- **VO + visual sync:** each sentence ≈ 1 visual idea; B-roll start 3–6 f *before* the key noun is spoken (anticipation) [M]; text appears on the word it highlights (±2 f).
- **Mouth-noise/de-click:** remove clicks (1–3 ms) via spectral repair/de-click; de-ess at 5–8 kHz, 3–6 dB gain reduction.
- **Compression/EQ chain (VO):** HPF 80 Hz → de-noise → EQ (−2 dB at 250–400 Hz mud, +2–3 dB at 3–5 kHz presence, +1–2 dB air 10 kHz) → compressor 3:1, 3–6 dB GR → de-ess → limiter −1 dBTP → normalize −16 LUFS (VO stem) then final mix −14 LUFS.

---

## 7. WORKFLOW STAGES

| Stage | Deliverable | Rules |
|---|---|---|
| 1 Ingest/organize | Proxies + metadata + checksums | Folder: `01_RAW/ 02_AUDIO/ 03_MUSIC/ 04_GFX/ 05_PROJECT/ 06_EXPORTS/`; rename `YYYYMMDD_Scene_Take`; make proxies (1280×720 ProRes Proxy or H.264 low-bitrate all-intra) for edit; link to originals for online; verify fps/resolution consistent (conform to project fps). |
| 2 Selects | Marked best takes; transcript with timestamps | Transcribe (Whisper), tag by topic/emotion, rate takes 1–5. |
| 3 Assembly | Everything in script order | Ignore timing; get structure correct; script beats → timeline markers. |
| 4 Rough cut | ~110–130% of target runtime | Story clarity; remove obvious dead air. |
| 5 Fine cut | Target runtime | Rhythm; J/L cuts; b-roll; punch-ins; pacing curve; cut 10% from each pass ("every pass, 5–10% shorter"). |
| 6 Picture lock | Frozen EDL/XML/OTIO | After lock: version-tag; no ripple changes. |
| 7 Sound | Dialogue clean → SFX → music → mix | Loudness −14 LUFS. |
| 8 Color | Primary → secondary → look | See below. |
| 9 VFX/graphics/titles | Overlays | Safe areas: title-safe 90%, action-safe 93%; vertical captions keep within central 80% and away from bottom 18–20% (UI overlay) on Shorts/Reels/TikTok. |
| 10 Online/conform | Full-res relink | |
| 11 Delivery | Master + platform encodes | YouTube: H.264/H.265 High, 1080p 8–12 Mbps SDR 30fps (or 4K 35–45 Mbps), AAC 384 kbps, `-movflags +faststart`; Shorts: 1080×1920, ≤ 60 s (up to 3 min now), 9:16, 30 fps. |

Versioning: never overwrite; `v001` → increment per round; keep a change log; save OTIO after each stage.

### 7.1 Color correction vs grading [H]
- **Correction** = make footage technically correct and consistent; **grading** = creative look.
- Order: (1) input transform/LUT (log→Rec.709, technical) → (2) exposure/contrast (set black ≈ 0–2 IRE / 16 in 8-bit legal; white 90–100 IRE; skin ≈ 60–70 IRE for fair skin, 40–55 for deeper skin; diffuse white ~ 80–90 IRE) → (3) white balance (neutral grey/white sits at center of vectorscope; RGB parade levels balanced) → (4) match shot-to-shot (use a reference frame, split-screen, compare waveform/parade) → (5) skin tone onto the I-line (≈ 123° on vectorscope; between Yl and R) → (6) saturation (vectorscope vectors inside target boxes; avoid >~ 80% for chroma peaks) → (7) creative grade/ look / LUT (at 30–100% opacity) → (8) vignette/grain/halation/ sharpening (final) → (9) output transform/legalizer (clip to broadcast legal 0–100 IRE; for YouTube full range ok but keep within legal).
- **Scopes:** waveform (luma distribution), RGB parade (channel balance), vectorscope (hue/saturation), histogram (clipping), false color (exposure zones). Check: no clipping at 0/100 except speculars; keep highlight roll-off.
- **Contrast targets** [M/L]: for SDR delivery: blacks 2–5 IRE (lift slightly for "film" look, but ≥ 0), whites 90–95 IRE, midtone contrast S-curve with pivot at 18% grey (≈ 40–45 IRE in Rec.709 gamma 2.4).
- **Matching shots:** match skin first (it is the anchor), then neutral tones; use same lighting direction; correct exposure by gain not lift; use Resolve "shot match" as starter only, refine manually.
- **LUT usage:** apply technical LUT (camera → Rec.709) first via color management, creative LUT after correction on a *separate node* at 50–100% intensity; never stack two creative LUTs; check LUT input colorspace (S-Log3 LUT on Rec.709 footage = broken).
- **HDR/SDR:** deliver SDR unless required; if HDR, tone-map correctly (`zscale`+`tonemap` in ffmpeg).

---

## 8. AUTOMATION RECIPES

### 8.1 Transcript with word timestamps (WhisperX)
```bash
pip install whisperx
# CLI
whisperx vo.wav --model large-v3 --language en --compute_type float16 \
  --align_model WAV2VEC2_ASR_LARGE_LV60K_960H --output_format json --diarize --hf_token $HF
```
```python
import whisperx, json
dev="cuda"
model = whisperx.load_model("large-v3", dev, compute_type="float16")
audio = whisperx.load_audio("vo.wav")
res = model.transcribe(audio, batch_size=16)
align, meta = whisperx.load_align_model(language_code=res["language"], device=dev)
res = whisperx.align(res["segments"], align, meta, audio, dev)
words = [w for s in res["segments"] for w in s["words"] if "start" in w]  # {word,start,end,score}
json.dump(words, open("words.json","w"))
```
Notes: word timestamps ±20–50 ms (wav2vec2 alignment); pad cut points by 2–4 frames; low `score` (<0.5) words = re-check. Alternatives: `faster-whisper` with `word_timestamps=True`, `whisper-timestamped`, stable-ts (`stable_whisper`) — good for subtitle regroups [M].

### 8.2 Transcript-based editing logic (delete words → cut list)
```python
def keep_ranges(words, delete_idx, pad=0.06, merge_gap=0.12):
    keep=[]; cur=None
    for i,w in enumerate(words):
        if i in delete_idx: 
            if cur: keep.append(cur); cur=None
            continue
        s,e=max(0,w["start"]-pad), w["end"]+pad
        if cur and s-cur[1] <= merge_gap: cur[1]=e
        else:
            if cur: keep.append(cur)
            cur=[s,e]
    if cur: keep.append(cur)
    return keep
```
Filler detection: tokens in {um, uh, er, ah, hmm}; "like/you know" only when preceded and followed by pause >150 ms. Retake detection: consecutive segments with high text similarity (rapidfuzz ratio >85) → keep the later one.

### 8.3 Silence removal
```bash
# auto-editor (v2x-30s; options evolve — verify with `auto-editor --help`)
auto-editor in.mp4 --edit audio:threshold=-32dB --margin 0.15s,0.2s --export premiere
auto-editor in.mp4 --edit "audio:threshold=4%" --margin 0.2sec -o out.mp4     # defaults: 4% thresh, 0.2s margin
auto-editor in.mp4 --edit "audio:threshold=-30dB,stream=0" --when-silent cut --export resolve
# older versions: --silent-threshold 0.04 --frame-margin 6
# ffmpeg only
ffmpeg -i in.wav -af "silenceremove=start_periods=1:start_threshold=-35dB:stop_periods=-1:stop_duration=0.35:stop_threshold=-35dB:stop_silence=0.15" out.wav
# detect only (get timestamps)
ffmpeg -i in.wav -af silencedetect=noise=-35dB:d=0.3 -f null - 2>&1 | grep silence_
```
Defaults to start from: threshold −32 dB, min silence 0.3 s, margin 0.15–0.2 s each side, mincut ~0.1 s (don't keep fragments < 3 frames). Tune threshold by measuring room-noise floor: threshold = noise_floor_dB + 8–10 dB [M].

### 8.4 Scene detection (PySceneDetect)
```bash
pip install scenedetect[opencv]
scenedetect -i in.mp4 detect-content -t 27 -m 15 list-scenes   # ContentDetector default threshold 27, min-scene-len 15 f
scenedetect -i in.mp4 detect-adaptive -t 3.0 split-video -c   # AdaptiveDetector, adaptive threshold 3.0 (better for camera motion)
scenedetect -i in.mp4 detect-threshold -t 12 list-scenes      # fade in/out to black
```
```python
from scenedetect import detect, AdaptiveDetector, ContentDetector
scenes = detect("in.mp4", AdaptiveDetector(adaptive_threshold=3.0, min_scene_len=15))
cuts = [(s.get_seconds(), e.get_seconds()) for s,e in scenes]
```
Tuning: threshold 27 default; lower (18–22) for soft cuts, raise (32–40) for flashy content/strobes; dissolves need `detect-adaptive` or `luma_only` / lower threshold with `min_scene_len` larger. Verify output by sampling the mid frame per scene. For AI-gen clips (Runway/Kling/Veo), run on each clip to find hidden mid-clip cuts/glitches and trim to a single scene [M].

### 8.5 Beat detection (librosa / madmom)
```python
import librosa, numpy as np
y, sr = librosa.load("music.mp3", sr=None, mono=True)
tempo, beats = librosa.beat.beat_track(y=y, sr=sr, units="time", trim=False)   # tempo may be float/array in newer versions
oenv = librosa.onset.onset_strength(y=y, sr=sr)
# downbeats via madmom (more reliable):
from madmom.features.downbeats import RNNDownBeatProcessor, DBNDownBeatTrackingProcessor
act = RNNDownBeatProcessor()("music.mp3")
db = DBNDownBeatTrackingProcessor(beats_per_bar=[3,4], fps=100)(act)   # [[time, beat_in_bar],...]
downbeats = [t for t,b in db if b==1]
def snap(t, fps): return round(t*fps)/fps
```
Issues: librosa often returns half/double tempo; if BPM <70 or >180 consider doubling/halving; check by overlaying clicks (`librosa.clicks`) and listen; or `beat_this` (2024 transformer beat tracker) / `allin1` for beats+downbeats+sections [M]. Use onset-strength peaks for accents (snares/crashes): `librosa.onset.onset_detect(..., backtrack=False, units='time')`.

### 8.6 Auto-reframe vertical (16:9→9:16)
```bash
# Center crop (baseline)
ffmpeg -i in.mp4 -vf "crop=ih*9/16:ih,scale=1080:1920" -c:a copy out_v.mp4
# Blurred-background fit
ffmpeg -i in.mp4 -filter_complex "[0:v]scale=1080:1920,boxblur=30:5[bg];[0:v]scale=1080:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2" out_v.mp4
```
Smart reframe: detect face/subject per frame (MediaPipe / YOLO / RetinaFace), compute target crop-x = subject center; smooth with a Kalman filter or EMA (alpha 0.05–0.15) + dead-zone of ±5% frame width so camera doesn't jitter; limit pan speed to ≤ 3% of width per second except at scene cuts (reset on scene boundary from PySceneDetect). Keep headroom: eyes at upper third (≈ 33–40% from top). Opus Clip/ Resolve "Smart Reframe" / Premiere "Auto Reframe" are alternates. Captions placed in lower-middle safe zone (y 60–75%).

### 8.7 Interchange: EDL / FCPXML / OTIO
- **OpenTimelineIO** (`pip install opentimelineio`) — canonical for programmatic timelines. Adapters: `cmx_3600` (EDL), `fcpx_xml`, `fcp_xml`, `aaf` (plugin), `otio-resolve`? (Resolve imports OTIO natively in v18+ via File → Import Timeline).
```python
import opentimelineio as otio
tl = otio.schema.Timeline(name="edit_v001")
tr = otio.schema.Track(name="V1", kind=otio.schema.TrackKind.Video)
tl.tracks.append(tr)
FPS = 30
def rt(sec): return otio.opentime.RationalTime(round(sec*FPS), FPS)
for src, a, b in cuts:   # (path, in_sec, out_sec)
    clip = otio.schema.Clip(name=src.split("/")[-1],
        media_reference=otio.schema.ExternalReference(target_url=src),
        source_range=otio.opentime.TimeRange(rt(a), rt(b-a)))
    tr.append(clip)
otio.adapters.write_to_file(tl, "edit_v001.otio")
otio.adapters.write_to_file(tl, "edit_v001.edl", adapter_name="cmx_3600")
```
- EDL (CMX3600) limits: single video track, no effects, 8-char reel names; good for conform only.
- FCPXML 1.9–1.11 (Resolve/FCP/Premiere via XtoCC) — keeps transitions, markers.
- Marker-based handoff: write script beats as timeline markers (OTIO `Marker`) for human review.

### 8.8 DaVinci Resolve scripting API (Python; Studio required for external scripting)
```python
import sys; sys.path.append("/opt/resolve/Developer/Scripting/Modules")  # win: %PROGRAMDATA%\Blackmagic Design\DaVinci Resolve\Support\Developer\Scripting\Modules
import DaVinciResolveScript as dvr
resolve = dvr.scriptapp("Resolve"); pm = resolve.GetProjectManager()
proj = pm.CreateProject("auto_edit_v001"); mp = proj.GetMediaPool()
proj.SetSetting("timelineFrameRate","30"); proj.SetSetting("timelineResolutionWidth","1920"); proj.SetSetting("timelineResolutionHeight","1080")
clips = mp.ImportMedia(["/path/vo.wav","/path/a.mp4"])
tl = mp.CreateTimelineFromClips("main", clips)         # or mp.ImportTimelineFromFile("edit.otio") / .fcpxml / .edl
# frame-accurate append with ranges:
mp.AppendToTimeline([{"mediaPoolItem": clips[1], "startFrame": 0, "endFrame": 89, "mediaType":1, "trackIndex":1, "recordFrame": 0}])
proj.SetCurrentTimeline(tl); tl.AddMarker(120,"Blue","beat","hook",1)
proj.SetRenderSettings({"TargetDir":"/out","CustomName":"v001","FormatWidth":1920,"FormatHeight":1080,"FrameRate":"30"})
proj.AddRenderJob(); proj.StartRendering()
```
Notes: API verbs differ across versions (check README.txt in Developer/Scripting); Free version allows scripting only from console inside Resolve (external requires Studio) [M]. Effects/transform properties via `TimelineItem.SetProperty("ZoomX",1.15)`, `"ZoomY"`, `"Pan"`, `"Tilt"`, `"Opacity"`.

### 8.9 ffmpeg filtergraph recipes
**Frame-accurate trim & concat (re-encode for accuracy):**
```bash
ffmpeg -ss 12.480 -to 17.200 -i in.mp4 -c:v libx264 -crf 18 -preset medium -c:a aac -b:a 192k -af "afade=t=in:d=0.004,afade=t=out:st=4.716:d=0.004" clip1.mp4
printf "file 'clip1.mp4'\nfile 'clip2.mp4'\n" > list.txt && ffmpeg -f concat -safe 0 -i list.txt -c copy out.mp4   # needs identical codec params
```
**Crossfade (xfade/acrossfade)** — offset = len(A) − duration:
```bash
ffmpeg -i a.mp4 -i b.mp4 -filter_complex \
"[0:v][1:v]xfade=transition=fade:duration=0.5:offset=4.5[v];[0:a][1:a]acrossfade=d=0.5[a]" -map "[v]" -map "[a]" out.mp4
# transitions: fade, fadeblack, wipeleft, slideleft, circleopen, dissolve, pixelize, zoomin, smoothleft, radial, ...
```
Chaining N clips: each subsequent offset = cumulative_length_so_far − (i·dur); frames must share fps/resolution/timebase (`fps=30,settb=AVTB,format=yuv420p`).
**Punch-in (static or animated) with eased zoompan** (zoompan outputs at `fps=` and is slow; for video prefer `scale+crop` with expressions):
```bash
# animated punch-in 100%→120% over 12 frames starting at t=2s, eased, via crop/scale
ffmpeg -i in.mp4 -vf "scale=w='iw*(1+0.2*min(1,max(0,(t-2)/0.4)))':h=-2:eval=frame,crop=1920:1080" out.mp4
# zoompan (image or video): 1.0→1.3 over 90 frames, centered
ffmpeg -i in.mp4 -vf "zoompan=z='min(zoom+0.0033,1.3)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1920x1080:fps=30" out.mp4
```
(Upscale input first, e.g. `scale=3840:-2`, to avoid zoompan jitter; eased: z='1+0.2*(1-cos(PI*min(on/12,1)))/2'.)
**Speed ramp:** constant `setpts=0.5*PTS` (2×), `atempo=2.0`; variable ramp by piecewise segments:
```bash
ffmpeg -i in.mp4 -filter_complex "[0:v]trim=0:2,setpts=PTS-STARTPTS[a];[0:v]trim=2:2.5,setpts=(PTS-STARTPTS)*3[b];[0:v]trim=2.5:6,setpts=PTS-STARTPTS[c];[a][b][c]concat=n=3:v=1:a=0,minterpolate=fps=60:mi_mode=mci[v]" -map "[v]" out.mp4
```
Better: shoot/generate at 60–120 fps, or use RIFE interpolation; minterpolate is slow/artifact-prone. For smooth ramp use many small segments (e.g., 8 steps of 1–2 f each with factors 1→0.3).
**Freeze frame:** `-vf "tpad=stop_mode=clone:stop_duration=1"` or `select`+`loop`.
**Flash/dip:** `fade=t=out:st=..:d=0.1:color=white`.
**Whoosh/SFX mix at timestamps:** `adelay=12480|12480` + `amix=normalize=0`.
**Sidechain duck music under voice:**
```bash
ffmpeg -i vo.wav -i music.wav -filter_complex "[1:a]volume=-6dB[m];[m][0:a]sidechaincompress=threshold=0.05:ratio=8:attack=30:release=500[duck];[0:a][duck]amix=inputs=2:normalize=0[a]" ...
```
**Loudness:** two-pass `loudnorm=I=-14:TP=-1.0:LRA=11:measured_I=..:measured_LRA=..:measured_TP=..:measured_thresh=..:linear=true`.
**QA detectors:**
```bash
ffmpeg -i out.mp4 -vf "blackdetect=d=0.05:pix_th=0.10,freezedetect=n=-60dB:d=0.5" -af "silencedetect=n=-50dB:d=0.3" -f null -
ffmpeg -i out.mp4 -af ebur128=peak=true -f null -
ffmpeg -i out.mp4 -vf "select='gt(scene,0.4)',showinfo" -vsync vfr -f null -     # cut list, find flash frames
```
**Burn captions (ASS):** build from word timestamps; `-vf ass=captions.ass`; or use `subtitles=`.

### 8.10 Remotion as a timeline
- Use `<Sequence from={frame} durationInFrames={n}>` per shot; `<OffthreadVideo startFrom endAt>` for clips; `<Audio>` with `volume={(f)=>...}` for ducking; `@remotion/transitions` (`TransitionSeries`, `fade()`, `slide()`, `wipe()`; `linearTiming`/`springTiming`) — transitions overlap, so total duration = sum(clips) − sum(transitions).
- Drive from JSON edit decision list (EDL-JSON) via `calculateMetadata` for dynamic duration; captions via `@remotion/captions` (`createTikTokStyleCaptions` groups words ~ every 800–1200 ms combine) and `@remotion/install-whisper-cpp`.
- Punch-in: `interpolate(frame,[s,s+8],[1,1.2],{easing:Easing.bezier(.2,.8,.2,1),extrapolateRight:'clamp'})`.
- Render: `npx remotion render Main out.mp4 --props=edl.json --codec=h264 --crf=18 --concurrency=...`. Keep all times in frames (integers) internally; convert seconds→frames once with Math.round(sec*fps).
- Remotion pro: deterministic, scriptable, great for graphics/captions/overlay; con: slower than ffmpeg for plain cuts — hybrid: ffmpeg does base cut, Remotion does overlay layer, ffmpeg composites.

### 8.11 Blender (VSE via Python) — minor option
`bpy.context.scene.sequence_editor.sequences.new_movie(...)`; use for 3D shots rendered with `bpy.ops.render.render(animation=True)`; assemble in ffmpeg/Remotion instead; keep Blender for 3D inserts rendered at the project fps with alpha (PNG/EXR → ProRes 4444).

---

## 9. THE EDIT-DECISION ALGORITHM (given VO audio, script beats, b-roll library, music)

**Inputs:** `vo.wav`, `script.json` (beats: id, text, intent∈{hook,claim,evidence,example,turn,cta}, emotion, key_terms), `broll/` (each item: path, duration, tags, mood, motion, shot_size, embedding), `music.mp3`, target format (long/short), fps.

**Step 0 – Parameters** (preset table §10): target ASL, visual-change interval, zoom pool, pause targets, music ducking.

**Step 1 – Clean VO.** Transcribe (WhisperX) → words. Remove fillers/retakes/dead air (§8.2–8.3). Re-export VO with 4 ms micro-crossfades and room-tone fill. Rebuild word timestamps against the cleaned audio (map via keep_ranges, or re-transcribe).

**Step 2 – Align beats to words.** Fuzzy-match script beat text to transcript (forced alignment or rapidfuzz sliding window) → each beat has `t_start`, `t_end`; sentences from punctuation + pause gaps ≥ 0.25 s.

**Step 3 – Music grid.** Detect beats/downbeats; choose tempo-matched track section; compute loop/edit to VO length (§5.3); snap candidates.

**Step 4 – Build the visual-change schedule.** For each beat, set interval Δ from preset with jitter (lognormal, σ≈0.35) and intent modifiers: hook ×0.6 (faster), evidence ×1.0, turn/emotional ×1.4 (breathe), CTA ×0.8. Generate candidate change times t_i by walking through the VO; snap each t_i to the **nearest sentence/clause boundary within ±0.5 s**; else the nearest word onset (cut 2–3 f early). If a music downbeat lies within ±0.25 s of a candidate, snap to it (nudge VO-aligned time not VO itself; the visual may lead by 1–3 f). Enforce min shot len = 0.8 s (long-form) / 0.5 s (short) except trailer climax; max shot len = 2.0×Δ.

**Step 5 – Choose visual per slot.** Score each b-roll candidate: `score = 0.4·semantic_sim(beat text, tags/embedding) + 0.2·mood_match(emotion) + 0.15·novelty (not used in last 30 s; penalize reuse) + 0.1·shot-size variety (differs from previous by ≥ 1 step) + 0.1·motion fit (energy ≈ intensity) + 0.05·color continuity`. Pick the top; if score < threshold → fall back to A-roll punch-in, text card, or generate new asset (AI image/video) from the beat prompt. Never use the same asset twice within 45 s; at most 2 uses total.
- Slot types: A-roll (talking head) with alternate framing (100% / 115% / 125%, alternating, not repeating same zoom twice in succession); B-roll cover (VO continues: L/J-cut audio untouched); on-screen graphic; text emphasis.
- Trim B-roll with ease-in motion: begin at a moment of motion; avoid first/last 6–10 frames of AI-generated clips (artifacts) [M].

**Step 6 – Transitions.** Default hard cut. Rules: topic change (beat boundary where intent changes) → whoosh/zoom/whip 6–8 f or 12 f dissolve in calm styles; chapter → dip-to-black 18 f + title; emphasis → punch-in snap (6 f) + hit SFX; reveal → riser 1–2 s + cut on downbeat; time ellipsis → dissolve 12–24 f. Limit non-hard transitions to ≤ 20% of cuts and ≤ 2 in a row.

**Step 7 – Text/captions.** Key phrase overlays on emphasized words (detect via prosody energy, pitch peaks, or LLM key-term); display `max(1.0, 0.3+0.25·words)` s; start at word onset −2 f; animate in 6–8 f; exit 4–6 f. Captions chunk 2–4 words (Shorts) or sentence lines (≤ 42 chars × 2 lines, ≤ 17 cps).

**Step 8 – SFX & music mix.** SFX list at each non-hard transition and emphasis (−3 to −10 dB relative to VO depending on type; whooshes −12 dB peak under VO); music bed ducking (§5.3); drops aligned to biggest beat; stinger on CTA. Loudness normalize.

**Step 9 – Pacing audit.** Compute shot-length series: ASL, median, % <0.5 s, longest run of same length (±15%), autocorrelation; check against preset; ensure at least one low-density "breath" every 20–40 s; check retention-trap: no segment >8 s without visual change (long) / >4 s (short). Adjust by splitting (punch-in, insert) or merging. 

**Step 10 – Render preview (proxy) → automated QA (§11) → fix → final render.** Emit EDL JSON + OTIO for human override.

Pseudocode skeleton:
```python
t=0; slots=[]
while t < vo_end:
    beat = beat_at(t); dt = lognormal(mean=P.asl*beat.mult, sigma=0.35)
    cand = t+dt
    cand = snap_to(cand, sentence_boundaries, 0.5) or snap_to(cand, word_onsets, 0.2)-2/fps
    cand = snap_to(cand, downbeats, 0.25, bias_early=2/fps) if P.music_sync else cand
    cand = clamp(cand, t+P.min_len, t+P.max_len)
    slots.append((t,cand)); t=cand
```

---

## 10. PRESETS (starting parameters) [M/L]

| Param | Long-form YouTube talk/explainer | Documentary/essay (cinematic) | Shorts/TikTok | Trailer/hype |
|---|---|---|---|---|
| Visual change interval | 3–5 s (first 30 s: 1.5–3 s) | 4–8 s | 1.2–3 s | 1–2 s → 0.4 s |
| Min shot | 0.8 s | 1.5 s | 0.5 s | 0.25 s |
| Punch-in alternation | 100/112/125% | 100/105% slow push | 100/120/135% | n/a |
| B-roll coverage | 40–70% | 60–80% | 50–90% | 100% |
| Transitions (non-hard) | ≤ 15% | ≤ 25% (dissolves) | ≤ 20% (whip/zoom) | impact-based |
| Pause between sentences | 4–10 f | 12–24 f | 2–6 f | n/a |
| Music level under VO | −20 to −24 dB | −18 to −22 | −16 to −20 | music dominant |
| Caption style | key phrases only (+ optional full) | subtitles optional | word-by-word, 2–4 words | titles |
| Loudness | −14 LUFS | −14 / −23 broadcast | −14 LUFS | −14 / theatrical |
| SFX | whoosh/pop on changes | sparse, ambient | dense | heavy hits/risers |

---

## 11. AMATEUR MISTAKES & FRAME-BY-FRAME QA CHECKLIST

### 11.1 Amateur tells (and fixes)
1. Cutting mid-word or mid-breath → cut at word boundaries, keep 2–4 f of pre-roll.
2. Jump cuts with no size change → add ≥10–15% punch-in/alternate framing.
3. Cross dissolve between everything / flashy transition packs → hard cut by default.
4. Zoom with linear motion or constant speed → ease curves.
5. Audio pops/clicks at cuts → 2–6 ms fades, room-tone fill, crossfade.
6. Music too loud / not ducked; music fading in mid-sentence; abrupt music end.
7. Flash frames (1–2 stray frames of another clip) → run scene-detection/ select on output to find shots <3 f.
8. Mismatched color/exposure between adjacent shots; skin tone drift; AI clips each with different grade → apply a shared look + per-shot trim.
9. Text on screen too short (<1 s or <0.25 s per word) or too small (<4% of frame height for mobile); text covering faces; in UI-unsafe zones.
10. B-roll that illustrates nothing (stock filler); same B-roll reused; B-roll over mouth of speaker when lip sync matters.
11. Over-use of effects (shake/glitch/whoosh each cut); "template" feel.
12. Inconsistent pacing: all shots same length (metronomic) or random chaos with no breathing room.
13. Not leaving time for visual absorption of complex frames/graphics.
14. Frame rate mismatch (24 clips in 30 timeline → judder); mixed resolution; letterbox/pillarbox mistakes; interlacing.
15. Dead-silence gaps after silence removal (no room tone) → unnatural.
16. Audio sync drift (VFR sources!) → convert VFR phone footage to CFR first: `ffmpeg -i in.mp4 -vsync cfr -r 30 ...` (use `-fps_mode cfr` in new ffmpeg).
17. Ending: abrupt end / endless outro; CTA buried; hook delayed by intro.
18. Overlong pre-roll: logo stings or "hey guys" intro.
19. AI artifacts: warped hands/text, morphing faces in b-roll (reject), flicker between frames, first/last frames pop.
20. Crossing the 180° line or mismatched eyelines in dialogue/coverage.

### 11.2 Automated QA (run on final render)
- [ ] Duration matches target ±1%; fps/resolution/pixel format/codec correct; audio sample rate 48 kHz.
- [ ] `blackdetect`: no unintended black >2 frames (apart from intentional dips).
- [ ] `freezedetect`: no unintended freezes ≥0.5 s.
- [ ] `silencedetect`: no gaps >0.6 s of digital silence (<-60 dBFS); noise floor continuous.
- [ ] `ebur128`: integrated −14 ±1 LUFS; true peak ≤ −1 dBTP; LRA ≤ 12 LU (≤ 8 for shorts).
- [ ] Shot list from scene detection: no shot <3 frames unless intentional (flash frames); histogram of shot lengths vs preset.
- [ ] No cut within 2 frames of another cut (double cut) unless a flash.
- [ ] Audio waveform: no discontinuity spikes at cut points (sample diff > 0.3 full-scale within 1 ms).
- [ ] Captions: no overlap of 2 caption blocks; max 17 chars/s (long) ; none in unsafe zone; spelled correctly (compare with transcript).
- [ ] Text overlays on-screen ≥ computed minimum.
- [ ] Color: compare mean luma/chroma between adjacent shots (ΔL <8 IRE, Δhue <6° unless intentional).

### 11.3 Manual / frame-by-frame spot checks (at each cut, step ±3 frames)
- [ ] First frame after cut shows new subject cleanly (no leftover frame of old clip).
- [ ] Last frame before cut has no blink/half-open mouth/awkward gesture or head turn.
- [ ] Speech: no clipped consonant at start/end; breath not cut in half.
- [ ] Action continuity: velocity/direction match; no duplicated/skipped frames.
- [ ] J/L cuts: audio lead present, no double-voice, ambience continuous.
- [ ] Transition effect frames: no black flash, no clip-ends exposing media handles.
- [ ] Zoom end frames: not beyond source resolution (no softness/pixelation).
- [ ] Beat sync: hits visually land on the transient (check with waveform overlay ±2 f).
- [ ] Opening 5 s and closing 5 s re-watched at 100% on phone-size playback.
- [ ] Watch whole video at 1.5× for pacing sag; watch once with no sound (visual story) and once audio only (sound story).

---

## 12. DISAGREEMENTS & CONFIDENCE NOTES
- **Murch percentages** are Murch's own heuristic, not empirical; use as priority ordering.
- **ASL numbers** differ by corpus (Cinemetrics user-submitted, Salt, Cutting). Medians ≪ means. Don't use a single ASL as a pass/fail; use the distribution.
- **Kuleshov** replicability is contested; effect size modest. Use as design principle, not guaranteed.
- **YouTube retention numbers** (cut every 2–3 s, zoom 110–130%) are practitioner consensus without public controlled studies; YouTube's own guidance is about retention graph analysis, not cut frequency. A/B via retention graph.
- **Beat sync early/late**: some editors cut exactly on the beat; I recommend 1–3 f early for perceived sync — tune by listening.
- **Silence thresholds**: auto-editor defaults moved (older `--silent-threshold 0.04 / --frame-margin 6`; newer `--edit audio:threshold=4%` / `--margin 0.2s`); verify per installed version.
- **Over-editing**: Evidence mostly anecdotal/audience-segment dependent; younger/entertainment audiences tolerate higher density.

---

## 13. QUICK-REFERENCE TABLES

### Frames ↔ seconds
| Frames | 24 fps | 25 | 30 | 60 |
|---|---|---|---|---|
| 2 | 0.083 | 0.08 | 0.067 | 0.033 |
| 4 | 0.167 | 0.16 | 0.133 | 0.067 |
| 6 | 0.25 | 0.24 | 0.2 | 0.1 |
| 12 | 0.5 | 0.48 | 0.4 | 0.2 |
| 24 | 1.0 | 0.96 | 0.8 | 0.4 |
| 48 | 2.0 | 1.92 | 1.6 | 0.8 |

### Which cut when (decision table)
| Situation | Use |
|---|---|
| Speaker finishes sentence | hard cut at breath boundary, B-roll L-cut |
| New topic/section | J-cut audio lead 12 f + whip/zoom/dip |
| Emphasis on a word/phrase | punch-in 115–125% snap 6 f + SFX hit |
| Same shot too long (>5 s talking head) | alternate framing / insert / text |
| Need compress time | jump cut w/ punch-in, or dissolve 12–24 f |
| Strong emotional moment | hold longer shot (4–8 s), reduce music/SFX, slow push 3–5% |
| Reveal/drop | riser → 6–12 f silence/black → hit + flash 1–2 f |
| Two things happen simultaneously | cross-cut or split screen |
| Unrelated clips need linking | match cut (shape/motion/color) or sound bridge |

### Time estimates
- Words ↔ time: 160 wpm = 2.67 w/s; a 5-s shot ≈ 13 words VO.
- Reading speed for on-screen text: ≈ 3–4 words/s (≈ 15–17 cps captions) + 0.3 s reaction.

---

## 14. AGENT INSTRUCTIONS (distilled SKILL text)

1. **Always start from the audio.** VO/dialogue is the spine; clean it first (silence, fillers, retakes; room tone) and obtain word timestamps. All picture edits snap to words/sentences, then to the music grid.
2. **Pick a preset** (§10) from the video's genre; state the target ASL, visual-change interval, transition budget, loudness.
3. **Plan before cutting:** produce an edit plan JSON: beats → time ranges → slot type → asset → transition → text → SFX. Validate with rules: min/max shot length, no repeats, transition budget, 1 visual idea per sentence, breathing room every 20–40 s.
4. **Prefer hard cuts, J/L cuts.** Non-hard transitions ≤ 20% of cuts, each motivated (topic change, time jump, emphasis).
5. **Always use integer frames** in the final timeline; compute from seconds with a single rounding; store both.
6. **Audio hygiene on every cut:** 4 ms fades, room tone, crossfade; loudness normalize to −14 LUFS/−1 dBTP; duck music 18–24 dB under VO.
7. **Quality gate:** run the automated QA (§11.2) on every render; fix and re-render; never deliver on first render without it. Check the first 5 seconds personally (frames at 0, 12, 24, 48, 120) by extracting thumbnails and inspecting.
8. **If an AI-generated clip has artifacts, trim 6–10 f from head/tail, or regenerate; never keep warped hands/text.**
9. **When in doubt:** emotion > story > rhythm > eye-trace > 2D > 3D. Cut the shot that isn't earning its time.
10. **Log decisions** (OTIO + JSON with reasons) so humans can override; keep each version immutable.
11. **Tools mapping:** transcription → WhisperX; silence → auto-editor/ffmpeg silencedetect; scene QA → PySceneDetect; beats → madmom/librosa; assembly → OTIO → Resolve or Remotion; overlays/captions → Remotion; compositing/encode/QA → ffmpeg.
12. **Avoid over-editing:** match density to content and audience; use retention analytics to adjust, not blanket acceleration.

---

## 15. SOURCES
Verified in session (search results):
- Cutting, DeLong, Nothelfer — Attention and the evolution of Hollywood film: https://pmc.ncbi.nlm.nih.gov/articles/PMC3485803
- Cutting et al. shot-length / reanalysis: https://pmc.ncbi.nlm.nih.gov/articles/PMC5849648 ; https://rd.springer.com/content/pdf/10.1186/s41235-018-0091-x.pdf
- Cinemetrics database: https://cinemetrics.uchicago.edu/ (and https://cinemetrics.lv)
- Cornell release on shot-pattern research: https://news.cornell.edu/index.php/node/271563
- FlowingData "Evolution of movies": https://flowingdata.com/2014/09/22/evolution-of-movies/
- auto-editor: https://github.com/wyattblue/auto-editor ; https://pypi.org/project/auto-editor ; options reference https://auto-editor.com/ref/options ; discussions https://www.github.com/WyattBlue/auto-editor/discussions/398 and /438

Primary / canonical works relied on from knowledge (not re-fetched this session; confidence per tags):
- Walter Murch, *In the Blink of an Eye* (Silman-James, 2nd ed. 2001) — Rule of Six, blink theory.
- Edward Dmytryk, *On Film Editing* (1984).
- Karel Reisz & Gavin Millar, *The Technique of Film Editing*.
- Sergei Eisenstein, *Film Form* (1949), "Methods of Montage".
- Lev Kuleshov experiments; Prince & Hensley (1992) "The Kuleshov Effect: Recreating the Classic Experiment", Cinema Journal.
- Barry Salt, *Film Style and Technology*; Cinemetrics ASL tables.
- Pearlman, *Cutting Rhythms*.
- Frame.io Insider editing articles; Blackmagic DaVinci Resolve Developer README; OpenTimelineIO docs https://opentimelineio.readthedocs.io ; PySceneDetect docs https://www.scenedetect.com ; librosa https://librosa.org ; madmom https://madmom.readthedocs.io ; WhisperX https://github.com/m-bain/whisperX ; FFmpeg filters https://ffmpeg.org/ffmpeg-filters.html ; Remotion docs https://www.remotion.dev/docs ; EBU R128 / YouTube loudness guidance.
- Practitioner/Reddit/YouTube-editor consensus (r/editors, r/NewTubers, r/PartneredYoutube; MrBeast production document leak 2023; editor interviews) — numbers tagged [M]/[L].
