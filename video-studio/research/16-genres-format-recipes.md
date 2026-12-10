# 16 — Genres & Format Recipes for an AI-Orchestrated Video Studio

Status: Dec 2026 (second pass 2026-12-10). Tags follow `00-methodology/RESEARCH-METHOD.md`: `[E#·V#·date]` = evidence level (E2 official, E3 large data, E4 expert consensus, E5 single source/estimate, K unverified background, T locally tested) x volatility (V1 stable, V2 slow, V3 fast). Legacy tags were converted: published-but-secondary -> `[E5·V2·2026-12]`, observation estimate / heuristic -> `[E5·V2]`. Untagged numbers in sections 4–5 (live-action fundamentals, agent rules) are **K** (background knowledge, verify before critical use) unless a tag is given. No E1 or E3 sources were found for any format metric; all ASL/WPM/graphics-density figures are E5 estimates.

---

## 1. TL;DR — Operating Rules

1. **Format first, tools second.** Every genre below has a fixed "contract" with the viewer (promise, pacing, VO register, visual grammar). Pick one recipe, copy its beat map and density numbers, then vary topic, not grammar.
2. **VO is the master clock.** In every explainer/doc format the locked VO track drives the edit (Kurzgesagt's own process page: narration gives the animators their timing). Script -> VO -> animatic -> visuals. Never animate before VO is locked.
3. **Script is the bottleneck, not rendering.** Kurzgesagt ~1,200 hours per video (stated by the studio, 2020; 2–3 animators, ~8–10 weeks) [E5·V2·2026-12]; Johnny Harris describes multi-month cycles per major video [E5·V2·2026-12]. An AI studio wins by compressing visual production, not by skipping research/script quality.
4. **Hook in the first 5–15 s, re-hook every 60–180 s.** MrBeast's leaked guide: re-engagement point roughly every ~3 min of runtime within long videos, and the three metrics are CTR, AVD, AVP [E5·V2·2026-12]. Documentary channels re-hook with a "but" / open-loop at each chapter.
5. **Something changes on screen every 2–6 s** in long-form explainers (ASL 2.5–5 s), every 0.8–2.5 s in shorts and retention-editing formats. Static > 6 s needs a reason (slow push-in, text reveal, human face talking).
6. **Premium = restraint + texture + sound.** Cheap-looking AI video fails on: inconsistent characters, floating motion, zero sound design, generic stock music, uniform pacing. Premium comes from a consistent palette, grain/texture overlay, layered SFX (whooshes, risers, room tone), music ducked 12–18 dB under VO, and deliberate silences.
7. **Faceless AI channels mostly fail** because of (a) no unique angle/information gain, (b) repetitive template pacing, (c) synthetic voice with flat prosody, (d) stock/AI imagery that doesn't match the claim, (e) YouTube's "inauthentic/mass-produced content" monetization policy tightening (July 2025 update) [E5·V3·2026-12]. Survivors add original research, a human-sounding narrator, custom graphics, and real sources.
8. **Arabic needs its own recipe.** Use Modern Standard Arabic lightly mixed with the target dialect (Gulf/Egyptian/Levantine) for edutainment; MSA or soft Gulf-neutral for documentary. RTL typography, Arabic kinetic type with proper letter-joining (no letter-by-letter animation that breaks ligatures!), diacritics only when needed.
9. **Aspect ratio per delivery:** 16:9 long-form, 9:16 shorts/ads/UGC, 1:1/4:5 feed ads. Design safe zones for 9:16 (keep key content out of the bottom ~20% and top ~12%, right-side ~10%).
10. **AI automates:** research collation, script drafts, VO (cloned/licensed voices), maps, motion-graphic templates, captions, B-roll generation, stock sourcing, rough cuts, sound-sync, resizes. **Humans/live input required:** original reporting, interviews, product hands-on, real faces/trust moments, taste decisions, legal clearance, final QC.
11. **Loudness:** deliver -14 LUFS integrated (YouTube/social), true peak -1 dBTP; broadcast -23/-24 LUFS. VO sits around -16 to -12 dBFS peaks, music bed at -26 to -22 LUFS under VO.
12. **Always compute and log** per video: ASL, VO WPM, graphics density, A/B-roll mix. Compare against the recipe card. Deviation > 25% needs a reason.

---

## 2. Format Recipe Cards

Conventions: runtimes in mm:ss; beat % = share of runtime; WPM = words per minute of VO (English unless stated; Arabic runs ~10–15% fewer words per minute for equal duration because words are longer, typical 120–150 WPM Arabic); ASL = average shot length; "graphics density" = on-screen text/graphic overlays per minute (GPM).

### 2.1 Video Essay / Documentary — Johnny Harris style

- **Purpose & audience:** Explain geopolitics/maps/society to curious 18–40s; builds authority and curiosity. Global/English; adaptable to Arabic regional topics.
- **Length:** 12–25 min main videos; 3–8 min "shorts-style" companions.
- **Structure (beats):** Cold-open hook with human/scene or provocative question 0–3%; stakes + "why you should care" + roadmap-less promise 3–8%; Chapter 1 context/history 8–30%; Chapter 2 complication ("but") 30–55%; Chapter 3 escalation/counter-argument 55–80%; synthesis/so-what 80–93%; personal reflection + soft CTA/sponsor-integration 93–100%. Sponsor read mid-roll ~25–35% (ad ~60–90 s, tied into narrative).
- **VO style:** First person ("I"), conversational, 150–170 WPM English [E5·V2], on-camera A-roll pieces to camera plus VO-over-B-roll; tone = curious guide, short sentences, rhetorical questions, occasional dry humour. Pauses of 0.3–0.6 s before reveals.
- **Visual grammar [E5·V2]:** ~30–35% on-camera/A-roll (walk-and-talk, desk, location), ~25% B-roll (stock/archival/footage), ~25% motion graphics + maps (After Effects; map animation tool GEOlayers is reported in his workflow [E5·V2·2026-12]), ~10% archival/news clips, ~5% screen recordings/documents. Lower-third use is sparse.
- **ASL:** 2.5–4 s [E5·V2]. One tutorial breakdown measured a ~1 minute scene with 18 clips = ~3.3 s/clip [E5·V2·2026-12].
- **Graphics density:** 6–12 overlay events/min (text callouts, stat cards, map labels).
- **Music:** Understated ambient/electronic underscore, 80–110 BPM, loops changing every 2–4 min at chapter shifts; hard stops (silence) 0.5–1.5 s before key reveals. Music ducked ~-24 LUFS under VO.
- **SFX density:** high for a doc: 10–20 SFX/min (map whooshes, paper slaps, UI ticks, impact hits on stats).
- **Color/look:** Warm-contrast grade, textured overlays: film burn, light leak, grain, dust, "bad TV" glitch for archival [E5·V2·2026-12]. Paper/map textures, cream and navy palette.
- **Typography:** Clean grotesque sans for labels + a serif or condensed bold for headlines; maps with hand-drawn line animation.
- **Camera/lens (live):** Mirrorless full-frame, 24–35 mm for walk-and-talk, 50–85 mm for desk interviews; gimbal; shallow DOF f/2–2.8; 24 fps 1/50.
- **Transitions:** Mostly hard cuts, match-cuts via map zoom-ins (zoom-through-into-a-map), paper-wipe, whip pans; few dissolves.
- **Hook pattern:** (a) cold open with a vivid contradiction ("This border doesn't exist on maps, but..."), (b) a question the viewer can't resolve, (c) promise of a "what actually happened" reveal. First 10 s contains the thesis tension.
- **Ending/CTA:** Return to opening image with new meaning; one-line moral; soft CTA (subscribe/next video); sponsor/own-product plug.
- **Pipeline & effort:** Idea -> pitch -> research (dozens of sources, interviews) -> script (3–6 drafts) -> record VO + A-roll -> assembly edit -> maps/graphics -> sound -> grade. Real cycle: weeks to ~4 months per major video [E5·V2·2026-12]; team 5–15 people. Effort ~15–40 human-hours per finished minute at full quality [E5·V2].
- **Tools:** Premiere/Final Cut/DaVinci, After Effects, GEOlayers/Mapbox/QGIS, Figma, Artlist/Storyblocks/Getty/archive.org.
- **AI-automatable:** research summaries, script draft, map renders (GeoJSON -> animated lines via Remotion/Manim/Mapbox), stat cards, caption/lower thirds, B-roll search + gen, sound-sync. **Needs human:** thesis, interviews, fact check, on-location footage, on-camera performance (AI studio substitution: strong VO-only + AI visuals "faceless doc" variant).
- **Signature premium techniques:** Layered texture/grain on everything; photo "2.5D parallax" on archival stills; map camera moves that travel *through* the story; counter-argument beat ("Here's what critics say"); on-screen source citations; physical props (paper cut-outs, pins/strings).
- **Common failures:** Maps with wrong borders (legal/political sensitivity), wall-of-stock B-roll that doesn't match claims, narration monotony, no counter-argument, too many chapters without a re-hook.

### 2.2 Animated Explainer — Kurzgesagt style

- **Purpose & audience:** Big science/philosophy questions told with optimistic-nihilist warmth to broad 13–40 audience; high rewatch value; child-safe-ish.
- **Length:** 7–14 min; shorts 30–55 s.
- **Structure:** Hook question + stakes 0–5%; "let's start at the beginning" setup 5–20%; escalating numbers/scale 20–60%; twist/complication 60–80%; resolution + emotional/optimistic landing 80–95%; CTA/sponsor/Patreon-plug (merch, book) 95–100% (sponsor mid-roll ~40%).
- **VO style:** Third person with "we/us", calm, authoritative, mildly wry; one narrator (English Steve Taylor); ~150–165 WPM [E5·V2]; sentences short, concrete numbers, quantification by analogy.
- **Visual grammar:** ~100% animation: flat vector characters (bird mascots, blobs), scale-comparison diagrams, isometric/geometric diagrams, scene transitions by zooming/morphing. 0% A-roll. Archival rare.
- **ASL:** 3–6 s per shot with continuous internal motion (parallax, character loop) [E5·V2]. Scenes 10–25 s.
- **Graphics density:** Low text (2–6 labels/min) — meaning carried by shapes; numbers in big display type.
- **Music:** Ambient-electronic/orchestral-synth beds (Epic Mountain), 70–100 BPM, builds through a 3-act arc; crescendo at the scale reveal; silence on existential beats.
- **SFX:** Moderate, 8–15/min: soft whooshes, pops, tonal UI, impacts; rich room-tones.
- **Color/look:** Saturated gradient backgrounds (deep blue->magenta/teal), high-contrast silhouettes, bloom/glow, subtle noise; limited palette per video (3–5 hues + accent).
- **Typography:** Clean geometric sans (e.g., Prompt/Poppins-like) in white; sparse.
- **Transitions:** Morph/zoom-out reveals, push through, "camera" dolly in 2.5D; no cross-dissolves.
- **Hook:** A big question or provocative statement ("What if the Sun disappeared?"); a number; a mini-story; hook accompanied by iconic visual.
- **Ending:** Hopeful or humbling reflection + one-line callback; ends 1–3 s of held tableau; CTA lightly.
- **Pipeline:** Research (months, scientist-reviewed, sources doc public) -> script -> storyboard -> VO -> animatic -> 2–3 animators for ~8–10 weeks -> sound/music. ~1,200 hours total per video [E5·V2·2026-12]. Effort per finished minute ~100+ human-hours.
- **Tools:** Illustrator/Photoshop, After Effects, Cinema 4D/Blender for occasional 3D, Premiere; for the AI studio: SVG + Remotion/Motion Canvas/Lottie/Rive, Blender, vector generation + manual cleanup.
- **AI-automatable:** Character sheet consistency via templated vector rigs, parametric scale diagrams, auto-parallax, SFX placement. **Human:** the *idea* and the scientific accuracy; visual metaphor design; art direction.
- **Premium techniques:** Strict design system (shape language, palette, icon library), scale-jump sequences (zoom from cell to galaxy), numeric comparison with consistent units, character acting loops, sound-sync of every motion.
- **Failures:** Generic stock-vector look, inconsistent characters, VO outpacing animation, too many labels, no emotional landing.

### 2.3 Data / News Explainer — Vox style

- **Purpose:** Explain a news-adjacent system ("why X costs so much") with charts and reporting.
- **Length:** 6–15 min (Vox core 8–12); shorts 45–60 s.
- **Structure:** Hook (anomaly/question) 0–6%; "what's going on" 6–25%; "how it got here"/history 25–55%; "why it's stuck" (incentives) 55–80%; implications/what-next 80–95%; outro 95–100%.
- **VO:** Third person, neutral-authoritative journalist; 160–175 WPM [E5·V2]; expert soundbites interleaved; strong declarative thesis lines.
- **Visual grammar [E5·V2]:** 35% charts/data viz/animated infographics, 25% B-roll footage, 15% archival clips, 10% interview A-roll, 10% maps, 5% screen-recorded docs.
- **ASL:** 3–5 s; charts hold 4–7 s with progressive reveal.
- **Graphics density:** high, 10–20 per minute (labels, callouts, sources). Source tags bottom-left.
- **Music:** Light pulse-driven underscore 90–110 BPM, pizzicato/electronic, repeating motif; changes at chapter shifts; small stingers on reveals.
- **SFX:** moderate, 6–12/min.
- **Look:** Clean, flat brand palette (Vox yellow/ black/ red accent), neutral grade, consistent chart style.
- **Typography:** Bold sans headlines; thin labels; tabular numerals in charts.
- **Transitions:** Wipes through chart panels, cuts on beat, "paper" tears for archival.
- **Hook:** "The reason X is Y is not what you think." A surprising chart.
- **Ending:** Concluding reframing question; credit to sources.
- **Pipeline:** Reporter-producer, researcher, editor, animator; ~2–6 weeks per episode [E5·V2]. 10–25 human-hours per finished minute [E5·V2].
- **Tools:** After Effects, Flourish/Datawrapper, D3/Plotly for AI studio, Mapbox.
- **Automatable:** chart generation from CSV (D3/Remotion), source tags, animated numbers, captions. **Human:** reporting, interviews, expert verification.
- **Premium:** Every chart answers exactly one claim; consistent axis style; annotated "so what"; cite sources on-screen; highlight the single bar that matters.
- **Failures:** chart soup, unsourced data, misleading axes, overlong intro.

### 2.4 Science / Engineering — Veritasium & Real Engineering

- **Purpose:** Explain surprising scientific/engineering truth; mix experiments and animation.
- **Length:** 10–25 min (Veritasium deep dives 15–30).
- **Structure:** Cold open with misconception/puzzle (viewer prediction) 0–5%; test the audience's intuition (street interviews / poll) 5–15%; build correct model 15–55%; experiment/demo 55–75%; twist/deeper level 75–90%; takeaway + sponsor/CTA 90–100%.
- **VO/A-roll:** First person host to camera (Veritasium) or pure VO (Real Engineering, ~150–165 WPM [E5·V2]); curious, precise, humble ("I was wrong").
- **Visual grammar [E5·V2]:** Veritasium: ~40% host on camera in set/lab, 25% experiments/B-roll, 20% animation/diagrams, 10% archival, 5% screen text. Real Engineering: ~60% 3D/2D animation+diagrams, 25% archival/stock, 15% footage.
- **ASL:** 3–5 s; A-roll monologue segments can run 8–15 s with punch-in jump cuts.
- **Graphics density:** 4–10/min; equation reveals; whiteboards.
- **Music:** Soft ambient; 80–100 BPM; rarely vocal; dips for punchlines.
- **Look:** Clean, high-key, natural; deep-blue/teal accents; blackboard/whiteboard.
- **Typography:** Sans (Helvetica-like), equation typesetting via LaTeX/Manim.
- **Transitions:** Hard cuts; match-cuts on motion; "prediction -> reveal" freeze frames.
- **Hook:** A counterintuitive test ("Which falls first?"), question posed to strangers, or a paradox.
- **Ending:** Callback to the opening misconception; invitation to think; related-video end-screen.
- **Pipeline:** Research with physicists, experiment build/shoot (days–weeks), script, edit, animation. Veritasium ~ several weeks to months per video [E5·V2]. 20–50 human hours/min [E5·V2].
- **Tools:** Blender/Manim/After Effects, DaVinci, high-speed (Phantom) cameras, microphones.
- **Automatable:** Manim/diagram animation, equation animations, captions, b-roll gen. **Human:** real experiments, expert interviews.
- **Premium:** Real experiment on camera; prediction hooks; slow-motion hero shots (240–1000 fps); clearly titled misconceptions.
- **Failures:** Showing equations without intuition; clickbait mismatch; skipping the experiment.

### 2.5 Mystery / Internet-History Doc — Lemmino style

- **Purpose:** Slow-burn, atmospheric storytelling of mysteries, disasters, internet lore; faceless.
- **Length:** 20–60 min.
- **Structure:** Cold open image + eerie question 0–2%; background establishing 2–15%; incident chronology in escalating "chapters" 15–70% (each ends on an open loop); investigations/theories 70–90%; unresolved reflection 90–100%. No ads except end sponsor.
- **VO:** Single deep, restrained, slightly detached narrator (Australian/English accents typical); 140–155 WPM [E5·V2]; precise dates, minimal adjectives, understated dread; sentences end with downward cadence; long pauses (0.8–1.5 s) after revelations.
- **Visual grammar [E5·V2]:** 45% Google Earth/Street View/maps, 25% archival stills with slow Ken Burns, 15% on-screen document text, 10% stock footage, 5% 3D/CG recreations. Zero face.
- **ASL:** 4–8 s; slow push-ins; dissolves.
- **Graphics density:** 3–8/min (dates, place names, document highlights).
- **Music:** Dark ambient drones, minimal piano, 60–80 BPM; long sustains; swells at climax; silence at the worst moment.
- **SFX:** Subtle foley, room tones, radio static, distant wind; 5–10/min.
- **Look:** Desaturated, cool, vignetted, grainy; slight sepia in archival; Street View filtering.
- **Typography:** Typewriter/mono for documents; minimal sans for captions.
- **Transitions:** Slow cross-dissolves and fades to black between chapters.
- **Hook:** Evocative single question or the final image; "On [date], [place], something unexplainable happened."
- **Ending:** Unresolved; quiet; slow fade; subscribe-light.
- **Pipeline:** Heavy research of primary documents/court records; script 3–6 weeks; narration; assembly 2–4 weeks [E5·V2]. 30–60 hrs per finished minute for top tier [E5·V2]; AI-studio could do ~5–10 hrs.
- **Tools:** Premiere/Resolve, Google Earth Studio, Blender, Photoshop, archive.org.
- **Automatable:** nearly everything: maps (Earth Studio), archival retrieval, 2.5D motion, music beds, ambient SFX. **Human:** source verification, defamation/legal care (real-person crimes), narration taste.
- **Premium:** Earth Studio flyovers synchronised to VO, document-reveal highlighting, layered ambient sound.
- **Failures:** Sensationalism/unverified claims, monotone with no tension variance, images mismatched to location.

### 2.6 Business / Finance Faceless Doc — Business Casual / Magnates style

- **Purpose:** Company stories, rises and falls, economic explainers; high-RPM niche.
- **Length:** 10–25 min.
- **Structure:** Hook with a stat ("a $40B company that...") 0–4%; founding story 4–25%; growth/pivots 25–55%; crisis 55–75%; current state + analysis 75–92%; lesson + CTA/sponsor 92–100%.
- **VO:** Upbeat, quick, narrated third person; 165–185 WPM [E5·V2]; punchy, jokes, numbers; "Here's the thing" signposts.
- **Visual grammar [E5·V2]:** 40% stock/B-roll footage, 25% stock photos/news screenshots, 20% motion-graphics (charts, logo timelines), 10% screen recordings/products, 5% memes/reaction inserts (Business Casual) or cinematic stylised (Magnates).
- **ASL:** 2–3.5 s (fast).
- **Graphics density:** 12–20 per minute.
- **Music:** Upbeat corporate-electronic, 100–120 BPM, continuous bed; swaps per chapter; whoosh transitions.
- **SFX:** 15–25/min (cash-register, UI, bass hits).
- **Look:** Flat navy/gold or brand-colour; dark mode; neon highlights.
- **Typography:** Heavy sans (Montserrat/Poppins/Inter Bold), keywords highlighted in colour.
- **Transitions:** Whip pans, zoom-ins, slide wipes.
- **Hook:** Paradox of scale ("Worth $0, then $1B") or a dramatic collapse.
- **Ending:** "What can we learn" + hook for next video.
- **Pipeline:** Script from 20–50 sources, VO, stock sourcing, template motion graphics; 1–2 weeks per video (small team) [E5·V2]; ~3–8 hrs per finished minute [E5·V2]. Highly automatable.
- **Tools:** Premiere/CapCut/DaVinci, After Effects templates, Storyblocks, Flourish.
- **Automatable:** ~80%. **Human:** fact check, judgement on claims about living people/companies.
- **Premium:** Logo animations in consistent frame; real data; documentary-quality stock; chapter title cards.
- **Failures:** Inaccurate numbers, repetitive stock, AI-voice monotony, copy of Wikipedia (policy risk).

### 2.7 Tech Review — MKBHD style

- **Purpose:** Evaluate products with authority; affiliate/sponsor conversion.
- **Length:** 8–18 min; shorts 45–60 s.
- **Structure:** Hook (verdict tease or hero shot) 0–4%; design/build 4–20%; display/performance 20–45%; camera/battery/features 45–80%; verdict + who-should-buy 80–95%; outro 95–100%.
- **VO/A-roll:** First-person host on camera + VO over B-roll, calm, measured; 150–165 WPM [E5·V2]; opinion with hedging; "pros/cons" list.
- **Visual grammar [E5·V2]:** 55–65% macro/hero B-roll of the product (slider, push-ins, rack-focus), 20% host A-roll, 10% screen recordings/benchmarks, 5% graphics.
- **ASL:** 2–3.5 s; beauty shots 2–4 s.
- **Graphics:** 4–8/min (spec callouts, benchmark bars).
- **Music:** Slick electronic/downtempo (stock sync e.g. Epidemic), 90–110 BPM, low.
- **Look:** Studio, dark/neutral backdrop with accent red; 4K/8K sharp, high contrast, red/black.
- **Camera:** RED/Sony cine bodies, 50–100 mm macro, motorised sliders, controlled light with large soft key plus rim; 24 or 30 fps, 1/50–1/60.
- **Transitions:** Hard cuts + matched speed-ramp, light wipe.
- **Hook:** Strongest opinion in one line or a striking hero shot.
- **Ending:** Concise verdict + question to comments.
- **Pipeline:** Weeks of use, shoot day, edit 2–3 days; ~6–15 human-hours per finished minute [E5·V2].
- **AI automation:** spec graphics, script structure, captions, thumbnails. **Must be human/live:** hands-on testing, real footage, genuine opinion (AI cannot fabricate review experience; disclosure/FTC).
- **Premium:** Macro product B-roll with controlled reflections; consistent spec cards; speed ramps; clean audio; transparency about sponsorship.
- **Failures:** Reviews without ownership, spec-sheet reading, bad reflections/dust, no verdict.

### 2.8 High-Retention Entertainment — MrBeast style

- **Purpose:** Maximise watch time with high-stakes challenges.
- **Length:** 10–25 min (typical 12–20); Shorts 30–60 s.
- **Structure:** Hook with the full premise + peak stake in first 5–15 s 0–2%; rules/setup 2–8%; Act 1 escalation 8–35%; mid-video "bigger" reset/re-engagement ~every 3 min [E5·V2·2026-12]; Act 2 twist 35–70%; climax 70–92%; payoff/emotional beat + CTA 92–100%.
- **VO:** On-camera host + reactions; fast, high-energy; ~180–200 WPM during action [E5·V2]; promises ("by the end...").
- **Visual grammar [E5·V2]:** 80% live action multi-cam, 10% graphics/text callouts, 5% B-roll/drone, 5% memes/SFX. Almost no cutaway longer than 3 s.
- **ASL:** 1.0–2.5 s [E5·V2]; cuts cut slow stretches; every cut brings new info/visual.
- **Graphics:** 15–30/min (amounts, timers, name tags); on-screen counters.
- **Music:** Fast, cinematic-percussive, 120–140 BPM, builds to climax; constant bed; changes on act shifts.
- **SFX:** very high, 30–60/min (stingers, whooshes, vine booms).
- **Look:** Saturated, high contrast, bright; 4K, many cameras; blue/yellow; thumbnails are life-or-death.
- **Typography:** Bold rounded sans with outline/shadow in white/yellow.
- **Camera:** Multi-camera (Sony FX/Venice, drones, GoPros), wide 16–35 mm, fast shutter for action.
- **Transitions:** Hard cuts, zoom punches, whip.
- **Hook:** "I gave 100 people..."; most extreme moment first; no intro.
- **Ending:** Sudden emotional or monetary payoff; instant CTA to the next video; no long goodbye.
- **Pipeline:** Concept testing (thumbnail/title first), logistics, shoot days–weeks, edit 4–8 weeks; budgets $1M+ [E5·V2·2026-12]. Not feasible for AI-only studio. AI role: scripting, edit prep, captions, thumbnail concept testing, shorts cutting.
- **Failures:** Copying format without real stakes, slow setup, boredom dips, dishonest thumbnails.

### 2.9 Educational Talking-Head with Motion Graphics — Ali Abdaal style

- **Purpose:** Productivity/learning advice with personal authority; courses/newsletters funnel.
- **Length:** 8–16 min.
- **Structure:** Hook promise ("3 things I wish I knew") 0–5%; credibility/story 5–12%; numbered points 12–85% (each ~3–4 min: claim-> example -> action step); recap 85–93%; CTA (newsletter/course/sponsor) 93–100%.
- **VO:** On-camera, friendly, ~170–190 WPM [E5·V2], jump-cut tight, direct address, casual humour.
- **Visual grammar [E5·V2]:** 65% talking head (two angles) with jump cuts, 20% motion graphics (animated text, icons, whiteboard), 10% B-roll, 5% screen recordings.
- **ASL:** 3–6 s (jump cuts within a take every 2–4 s with punch-in/zoom alternation).
- **Graphics:** 8–15/min (key phrases, emoji, arrows).
- **Music:** Light lo-fi/uplifting indie 90–110 BPM, ducked; changes per segment.
- **SFX:** 8–15/min (pops, dings).
- **Look:** Warm natural, bookshelves/plants, soft window key; colourful accent cards.
- **Typography:** Rounded sans (Poppins/DM Sans), colour highlights.
- **Camera:** 24–35 mm at 24/25 fps, f/2–2.8; lav + shotgun backup.
- **Hook:** Promise + credibility + stakes ("I read 100 books..."); tease best tip.
- **Ending:** "Go to link / newsletter," next-video suggestion.
- **Pipeline:** Script bullets -> shoot 1 day -> edit team 1–3 days; ~2–6 hrs per finished minute [E5·V2].
- **AI automation:** jump-cut/silence removal, zoom punch-ins, kinetic type, captions, B-roll, shorts cuts. **Human:** face, voice, personal story.
- **Premium:** Rhythm of zooms, tight silence removal, sparing animated text; clean audio.
- **Failures:** Over-effects, advice generic, long intros, bad audio.

### 2.10 Product Launch Film — Apple style

- **Purpose:** Make the product feel inevitable and desirable.
- **Length:** 45–120 s teasers; 60–90 min live keynotes (not covered); product films 60–180 s.
- **Structure:** Hero reveal 0–10%; single-feature vignettes 10–80% (each 8–15 s, one idea per shot sequence); emotional/closing line 80–95%; end card with product name + tagline + date 95–100%.
- **VO:** Calm, short sentences (often ~100–130 WPM [E5·V2]); or no VO; benefit-led; Jony Ive-style whisper-quiet confidence.
- **Visual grammar [E5·V2]:** 85% macro/product beauty shots (CG or studio), 10% human use shots, 5% minimal text (single keywords).
- **ASL:** 1.5–4 s with fluid camera moves; long continuous 6–10 s hero moves.
- **Graphics:** 1–4 text events per film; large type.
- **Music:** Sparse electronic/ambient or modern pop; 100–120 BPM; synced to cuts; silence for reveals.
- **SFX:** Subtle, precise (material taps, glass clinks, whoosh-less), foley-driven.
- **Look:** White/black/gradient studio, extreme specular control, shallow DOF macros; vibrant brand colours in product.
- **Typography:** SF Pro Display, tight tracking, centred.
- **Camera:** Cinema cameras, macro probe lenses, motion control, 24 fps 1/48, 120–240 fps slow-mo.
- **Transitions:** Match cuts through shape/colour, light sweeps; no dissolves.
- **Hook:** Pure object reveal with sound design.
- **Ending:** Product name + one-line tagline + date + logo.
- **Pipeline:** Weeks to months; CG + practical; $100k–$1M+ [E5·V2].
- **AI automation:** moodboards, previs, 3D scene variants, B-roll, simple CG, resizes. **Human:** physical product shots, art direction.
- **Premium:** Reflection control, one idea per shot, perfect motion-curve easing, sound design with real foley.
- **Failures:** Feature lists, busy frames, AI-product that doesn't match the real item.

### 2.11 Brand Commercial 30/60 s

- **Purpose:** Brand awareness/consideration; broadcast/OTT/social.
- **Length:** 15/30/60 s.
- **Structure (30 s):** Hook/problem 0–15% (0–4.5 s); product intro 15–35%; benefit demonstration 35–75%; social proof/emotional payoff 75–90%; logo+CTA 90–100% (last 3–4 s). 60 s adds a mini story arc, with a mid-point turn at ~45%.
- **VO:** 130–160 WPM [E5·V2], warm conversational or celebrity; ≤ 75 words per 30 s.
- **Visual grammar:** 70% live/CG hero scenes, 15% product shots, 10% text supers, 5% logo; always one human face in first 3 s.
- **ASL:** 1.5–3 s (30 s spot has ~10–18 shots) [E5·V2].
- **Graphics:** 2–5 supers per spot (offer, claim, legal).
- **Music:** licensed/custom, matched to emotion; 90–130 BPM; one rise and a button ending.
- **Look:** Brand-aligned grade; cinematic 2.39:1 or 16:9; lens flares only if on-brand.
- **Hook:** Visual surprise or relatable problem; recognised icon.
- **Ending:** Logo + tagline + CTA with 2–3 s hold.
- **Pipeline:** Brief -> concept -> board -> shoot (1–3 days) -> edit/VFX/colour/sound; 4–10 weeks; cost $50k–$500k+ [E5·V2].
- **AI automation:** treatments, storyboards, previs, animatics, variants/localisations (Arabic + English), resizes, subtitles, music search. **Human:** talent, product truth, legal claims, final approvals.
- **Failures:** Too many messages, logo too late/short, VO too fast, legal text unreadable.

### 2.12 UGC / Performance Ad

- **Purpose:** Direct-response (CPA/ROAS) on TikTok/Reels/Meta/YouTube Shorts.
- **Length:** 15–45 s; most winners 20–35 s.
- **Structure:** Hook (0–3 s, ~10%): pain point/pattern interrupt; problem agitation 10–30%; product reveal/demo 30–65%; proof (before/after, review, numbers) 65–85%; offer + CTA 85–100%.
- **VO/on-camera:** Authentic creator speaking to phone selfie lens; 170–200 WPM [E5·V2]; casual, imperfect; first person ("I tried...").
- **Visual grammar:** 70% talking-to-camera/selfie, 20% product demo close-ups, 10% text overlays/captions. 9:16.
- **ASL:** 1.5–3 s; jump cuts.
- **Graphics:** Captions on 100% of speech; 3–6 callouts; sticker emojis; progress bar optional.
- **Music:** Trending sound low or none; 0–1 tracks.
- **SFX:** light pops/swipe.
- **Look:** Natural window light, unfiltered; slightly imperfect; phone native camera.
- **Hook patterns:** "Stop scrolling if...", "I can't believe this only costs...", "POV:", negative hook ("Don't buy X until..."), question, result-first.
- **Ending:** Direct ask + urgency (code/offer) + arrow to button.
- **Pipeline:** Brief -> script variations (5–20 hooks x 3 bodies) -> creator shoots 15–30 min -> edit 1–2 hrs -> test; cost $50–300 per asset [E5·V2].
- **AI automation:** hook/script variants, AI-avatar UGC (HeyGen/Arcads-style) with disclosure, captions, A/B versioning, localisation to Arabic dialects. **Human:** real testimonials (authentic claims), product handling; AI avatars risk platform disclosure rules and trust loss.
- **Premium:** Hook testing methodology (change the first 3 s only), consistent captions style, real demonstration, native feel.
- **Failures:** Too polished, no hook, claims not substantiated, missing disclosure.

### 2.13 SaaS Explainer / Product Demo

- **Purpose:** Explain what software does and drive trial sign-ups.
- **Length:** 60–120 s landing-page; 2–5 min deep demo.
- **Structure:** Problem 0–15%; solution/introduction 15–30%; 3 key features walk-through (each 15–20% in UI with benefit overlay) 30–85%; social proof/logos 85–92%; CTA 92–100%.
- **VO:** Clear, friendly, 140–160 WPM [E5·V2], second person ("you"); outcome-first language.
- **Visual grammar:** 50% UI screen recording (cursor motion, zooms), 30% motion-graphic abstractions/illustrations, 10% logos/proof, 10% human or product-in-use.
- **ASL:** 2.5–5 s; UI zoom pans.
- **Graphics:** 8–15/min callouts/highlight boxes.
- **Music:** Light upbeat electronic/acoustic 100–120 BPM; low.
- **Look:** Brand palette, soft shadows, rounded UI frames, device mockups; 16:9 + 1:1.
- **Typography:** Brand sans.
- **Transitions:** Smooth morphs between UI and illustration; zoom into UI.
- **Hook:** Pain statement or surprising stat.
- **Ending:** Tagline + URL + free trial CTA.
- **Pipeline:** Script -> storyboard -> UI capture at 4K/60 with cleaned data -> animation -> VO; 1–3 weeks; $3k–$20k agency [E5·V2].
- **AI automation:** ~85% — scripts, VO, screen capture automation (Playwright/Puppeteer), motion templates (Remotion), localisation. **Human:** product truth, brand approval.
- **Premium:** Smooth cursor paths, auto-zoom to active region, easing, clean sample data.
- **Failures:** Feature dumping, jargon, tiny UI text, no CTA.

### 2.14 Music Video

- **Purpose:** Visual identity for a track; discovery and fandom.
- **Length:** 2:30–4:30 (equal to track).
- **Structure:** Follows song: intro 0–8%; verse 8–30%; chorus 30–45% (most dynamic visual); verse 2 45–60%; bridge 60–72% (visual shift); final chorus 72–92%; outro 92–100%.
- **VO:** none; lip-sync performance shots optional (Arabic/English).
- **Visual grammar:** 30–50% performance, 30–40% narrative/conceptual, 10–20% abstract/VFX; consistent motif.
- **ASL:** 1.5–4 s for mid-tempo; cuts on downbeat; ~0.5–1.5 s in climaxes [E5·V2]. At 120 BPM a bar = 2 s: cut every 1, 2 or 4 beats (0.5/1/2 s).
- **Graphics:** low; lyric type optional.
- **Music:** The track.
- **Look:** Strong stylised grade/LUT, grain, anamorphic flares; 24 fps with 180°; slow-mo 48–120 fps in chorus.
- **Camera:** Gimbal/Steadicam, wide 24–35 mm, anamorphic option; handheld.
- **Transitions:** Cut-on-beat, match cut, speed ramp, glitch.
- **Hook:** Striking image/concept in first 5 s.
- **Ending:** Hold final frame, title card.
- **Pipeline:** Treatment -> storyboard -> shoot 1–3 days -> edit 1–2 weeks -> grade; indie $2k–$30k [E5·V2].
- **AI automation:** treatments, visual concept, AI-generated cinematics, lyric videos, beat-synced edits (beat detection -> cut list). **Human:** artist performance, real emotion.
- **Failures:** Cutting off-beat, AI morphing artifacts, no concept.

### 2.15 Movie Trailer & Teaser

- **Purpose:** Sell a story in 90–150 s without spoiling.
- **Length:** Teaser 30–90 s; trailer 2:00–2:30; TV spot 15–30 s.
- **Structure (trailer):** Cold open/status quo 0–10%; inciting incident 10–25%; world/cast build 25–50%; escalation montage with accelerating cuts and rising music 50–85%; "button" (joke/shock) 85–90%; title card + date 90–100%. Three-act template with a "sound-drop" silence ~at 45–55% and a final stinger.
- **VO:** Minimal; either narrator-lite lines or character dialogue (sound-bites 4–8 words); older "In a world..." style obsolete.
- **Visual grammar:** 95% film clips, 5% title/credits cards; 2.39:1 letterbox.
- **ASL:** 3–5 s opening -> 0.5–1.2 s in climax montage [E5·V2]; ASL overall ~1.8–2.5 s.
- **Graphics:** sparse white-text title cards (3–6) in serif or wide-tracked sans; release date.
- **Music:** Slow build (piano/strings) -> braam/hits -> hybrid percussion; 70 BPM -> 140 BPM effect through cut rate; licensed "trailer music" or custom; use of a pop-cover; silence beats.
- **SFX:** very high design: risers, hits, braams, whooshes, reverse cymbals; 30–60/min.
- **Look:** Teal/orange or film-specific grade; heavy contrast; vignette.
- **Transitions:** cut to black, flash frames, dip to white; match cuts.
- **Hook:** Strong first image/line; pattern interrupt.
- **Ending:** Title -> sting -> date.
- **Pipeline:** Specialised trailer houses; 2–6 weeks; for AI studio: concept trailers for brands/books/games; 1–3 days.
- **AI automation:** temp music, script (beats), AI shot generation, sound design. **Human:** actual footage rights, VO/talent.
- **Failures:** Spoilers, flat build, no silence, inconsistent AI character faces.

### 2.16 Cinematic Travel / Brand Film

- **Purpose:** Emotional destination/brand storytelling; tourism boards, hospitality, personal channels.
- **Length:** 1–5 min (brand film 60–180 s).
- **Structure:** Arrival/establishing 0–10%; sensory exploration montage 10–60%; human moment/local story 60–80%; climax scene 80–92%; end title/logo 92–100%.
- **VO:** Poetic first-person or none; 100–120 WPM [E5·V2]; or ambient dialogue.
- **Visual grammar:** 60% wide/establishing/drone, 25% detail/texture B-roll, 15% people/POV. No graphics except title.
- **ASL:** 2.5–5 s; slow movement; speed ramp in transitions.
- **Music:** Cinematic uplifting acoustic/electronic hybrid 90–120 BPM; edits on beat; swells.
- **SFX:** natural ambience (waves, markets) and whoosh transitions (transitions "sound-based").
- **Look:** Log shot (S-Log3/C-Log/V-Log) graded warm skin + teal shadows; film grain; 2.39:1 crop optional.
- **Camera:** 24 fps (180° 1/48), 60/120 fps for slow-mo; 16–35 mm gimbal, 70–200 mm compression, drone 4K; ND filters; golden-hour.
- **Transitions:** Match/whip/object wipe, speed-ramp, mask transitions; sparing.
- **Hook:** Most awe-inspiring shot + sound.
- **Ending:** Calm final shot; title card/location.
- **Pipeline:** Plan shot list; shoot 2–7 days; edit 3–7 days; $3k–$50k.
- **AI automation:** moodboards, shot list, AI establishing shots (labelled), music edit, grade matching. **Human:** actual travel/shoot, drone licences, locals.
- **Failures:** Aimless montage, overuse of drone, no human element, inconsistent grade.

### 2.17 Podcast Clips (Shorts)

- **Purpose:** Discovery + funnel to full episode; 15–60 s.
- **Structure:** Hook line (first 2 s) 0–6%; setup 6–25%; core insight/story 25–85%; punchline/payoff 85–95%; end loop/CTA 95–100% (loopable ending).
- **VO:** Original conversational audio; trim to 150–190 WPM energy; remove ums.
- **Visual grammar:** 9:16 split or auto-reframed speaker-tracking cut, 60–80% speaker faces, 20% B-roll/emoji/graphics; waveform optional.
- **ASL:** 2–4 s with alternate-speaker cuts; zoom punch-in every 4–6 s.
- **Graphics:** Burned-in captions (word-by-word highlight), 1–2 key-word emphasis per line, title hook at top.
- **Music:** none or very low bed; avoid fighting with speech.
- **Look:** Brand template with colour frame, host names, progress bar.
- **Pipeline:** Transcript -> LLM picks 5–10 candidate moments (self-contained, with emotional/contrarian claim) -> auto-reframe -> captions -> manual 5-min QC. 10–20 min per clip human; AI-automatable ~90%.
- **Tools:** Descript, Opus-like clippers, Resolve auto-reframe, whisper/word timestamps, FFmpeg.
- **Premium:** Choosing moments with a complete mini-arc; hook title adds curiosity; loopable ending.
- **Failures:** Clips without context, wrong speaker crop, captions covering face, boring first 2 s.

### 2.18 Short-Form Edu (30–60 s)

- **Structure:** Hook question/claim 0–10% (0–3 s); 1 idea in 2–3 steps 10–85%; mini-payoff + loop 85–100%.
- **VO:** 170–200 WPM [E5·V2], energetic, 80–150 words total; text mirrors key words.
- **Visual:** 9:16; 40% animation/diagrams, 30% B-roll/stock/AI shots, 20% host, 10% captions emphasising numbers. ASL 1.2–2.5 s; no shot > 3 s without motion.
- **Graphics:** 15–30 overlay events/min; every number animated.
- **Music:** Trending low bed 100–130 BPM or none; strong SFX (pops, whoosh).
- **Look:** High contrast, saturated, subtitle safe zone; large type (≥ 60 px on 1080x1920).
- **Hook patterns:** "Did you know...", counterintuitive stat, "Here's why X is wrong", "3 things".
- **Ending:** Question/loop into first frame; "follow for part 2".
- **Pipeline:** Script (idea -> 100 words) -> VO -> template video; ~20–60 min per video with automation.
- **Failures:** Too many facts, caption lag, stock mismatch, no retention loop.

### 2.19 Short-Form Storytelling / Storytime

- **Structure:** Hook with the most shocking line 0–5%; setup 5–25%; escalating twist(s) 25–80%; reveal 80–95%; kicker/cliffhanger/part-2 95–100%.
- **VO:** First-person, expressive human-like TTS or real voice; 160–190 WPM [E5·V2]; breath, emphasis, pauses before twists (0.4 s).
- **Visual:** gameplay loop (Minecraft/Subway) as background (low-effort, saturating), or AI illustrations/comic panels, or stock B-roll; captions are the main visual: word-by-word, 2–4 words on screen.
- **ASL:** 1–2.5 s image changes; caption changes every 0.3–0.6 s.
- **Music:** low lo-fi/tension bed; riser on twist.
- **Look:** Dark, high-contrast; yellow/white caption with black stroke.
- **Pipeline:** Script (150–250 words) -> VO -> captions -> bg loop -> auto-edit; 10–30 min.
- **Failures:** Fake-sounding stories (platform spam rules), monotone TTS, repeated format saturation, copyright on gameplay.
- **Better version:** original fictional/serial stories with clear disclosure, AI-illustrated consistent characters, branded series.

### 2.20 "Satisfying" Process / Before-After

- **Structure:** Before state (hook) 0–15%; process montage 15–80% (macro, ASMR sound); reveal/after 80–95%; loop 95–100%.
- **VO:** none or minimal text; ASMR natural audio, foley emphasised.
- **ASL:** 1–2.5 s; match-cut across process steps; smooth slow-mo; time-lapse.
- **Graphics:** 0–3 text overlays (before/after labels, time stamp).
- **Music:** none or soft; sound = star (clicks, scrapes, pours).
- **Look:** Clean macro, uniform lighting, bright, saturated colour; top-down 90°.
- **Pipeline:** real live action or high-quality 3D (Blender fluid/cloth sims) with ASMR sound; AI automation moderate (3D procedural loops in Blender, sound foley libraries). 
- **Failures:** Uncanny AI physics, no real sound, slow hook.

### 2.21 Kids / Cartoon Content

- **Purpose:** Educational/entertainment for ages 2–8; parents co-view.
- **Length:** 3–10 min episodes; compilations 30–60 min.
- **Structure:** Familiar hook/song 0–5%; problem 5–25%; repetition-based attempts (rule of three) 25–75%; resolution 75–92%; repeat song/CTA 92–100%.
- **VO:** Slow, clear, 110–130 WPM [E5·V2], high pitch/friendly, songs with repeated lyrics; native-language, correct pronunciation, positive moral.
- **Visual:** 100% 2D/3D animation, bright flat colours, big expressive characters; ASL 2–4 s; simple backgrounds; text minimal (letters/numbers when teaching).
- **Music:** Original songs 100–120 BPM with simple melodies; loops; SFX playful.
- **Look:** High saturation but no flicker/strobe; safe contrast; character consistency.
- **Compliance:** YouTube "Made for Kids" (COPPA) limits comments/ads; avoid violent/odd content ("Elsagate"); AI-slop kids content is heavily demonetised; verify the content is genuinely educational.
- **Pipeline:** Character design -> rigged assets (Blender/Cartoon Animator/Toon Boom) -> scenes reused; 5–20 hrs per minute original; reuse reduces to 2–6.
- **AI automation:** character sheets, backgrounds, songs (with human review), lip-sync; consistent rigs. **Human:** child-safety review, voice artists (Arabic children's dialect).
- **Failures:** inconsistent characters, nonsense AI content, bad Arabic pronunciation, over-stimulation.

### 2.22 Arabic Edutainment — Al Daheeh (الدحيح) style

- **Purpose:** Fast, funny, informal explanations of science/history/culture for Arabic youth 16–35; Egyptian-flavoured colloquial blended with MSA terms. Part of Thmanyah network (Thmanyah's main channel ~5.3M subs per vidIQ/Social Blade, undated; Al Daheeh's own channel count not verified here) [E5·V2·2026-12].
- **Length:** 15–35 min flagship episodes; clips 1–3 min.
- **Structure:** Cold-open joke/hook about daily life or myth 0–4%; question + premise 4–10%; chaptered explanation with escalating comedic analogies 10–80% (re-hook "but wait" each 2–3 min); synthesis with "what we learned" 80–93%; callback joke + sign-off catchphrase + CTA 93–100%.
- **VO / host style:** Host on camera (Ahmed Al-Ghandour as Al-Daheeh) in animated-feel studio; first person plural ("we"), rapid dialect-heavy delivery, 160–190 WPM Arabic-colloquial [E5·V2], character voices, meme references, rhetorical asides; sound design synchronous with jokes.
- **Visual grammar [E5·V2]:** 45% host/A-roll in stylised set with green-screen/composited graphics, 30% 2D motion graphics/cutout animation, 15% archival/stock/film clips (comic), 10% on-screen text/memes.
- **ASL:** 2–3.5 s; host jump cuts; graphics every 2–3 s.
- **Graphics density:** 15–25/min incl. Arabic kinetic type, stickers, meme overlays.
- **Music:** Playful upbeat jazzy/electronic 100–125 BPM; stingers per joke; silence for deadpan beats.
- **SFX:** very high (30–50/min), comedic.
- **Look:** Bright, colourful, saturated, textured paper/cutout look.
- **Typography:** Bold Arabic display typefaces (e.g., Cairo/Tajawal-class or custom calligraphic), RTL, subtitles in English optional.
- **Transitions:** Jump cuts, cutout swipes, zoom punches.
- **Hook:** Everyday relatable question ("Why does X..."), meme-based; quickly states why it matters to the viewer.
- **Ending:** Humorous recap, catchphrase, CTA.
- **Pipeline:** Researcher -> writer (comedic writer) -> host performance -> editor/animator team; 2–4 weeks [E5·V2]; 10–30 hrs per finished minute [E5·V2].
- **AI automation:** research briefs, first-draft outline, translation, cut-out character animation, kinetic Arabic type, SFX. **Human:** comedy writing, native dialect performance, cultural sensitivity (religion/politics), humour timing.
- **Premium:** Humour as structure (a joke every 15–20 s), repeated gags, high info density with simple analogies, perfect Arabic typography.
- **Failures:** Machine-translated jokes, MSA-only stiffness, letter-by-letter RTL animation breaking joins, ignoring regional sensitivities.

### 2.23 Arabic Documentary — Thmanyah (ثمانية) style

- **Purpose:** High-production Gulf-centred documentaries, sports/culture/business stories; prestige and authority.
- **Length:** 25–60 min; series of episodes; podcast-style interviews 60–180 min.
- **Structure:** Cinematic cold open with archival/voice-of-subject 0–4%; title card; chapters following protagonists chronologically 4–85% with interviews, reconstructions; closing reflection 85–98%; credits 98–100%.
- **VO:** Calm, deep MSA or soft Gulf-neutral narrator, 120–140 WPM Arabic [E5·V2]; poetic; interviews in dialect with Arabic subtitles for accessibility.
- **Visual grammar [E5·V2]:** 40% interview A-roll (two cameras, 50/85 mm), 30% cinematic B-roll/recreations, 20% archival, 10% graphics/maps/stats.
- **ASL:** 4–7 s; slow dolly/gimbal; interviews cut every 6–12 s.
- **Graphics:** 2–6/min; lower-thirds with names (Arabic + English), elegant stats.
- **Music:** Original score, orchestral-electronic, 60–90 BPM; motifs per character; silence for emotional beats.
- **SFX:** natural ambience, low.
- **Look:** Cinematic filmic grade, warm desert/gold tones, anamorphic aspect optional, 24 fps.
- **Typography:** Refined Arabic Naskh/Kufi-modern fonts; generous spacing; subtle fades.
- **Transitions:** Dissolves, fades, match-cuts.
- **Hook:** An emotional statement from a subject or striking image.
- **Ending:** Reflective; documentary-style credits.
- **Pipeline:** Pre-production (research, access) months; shoot weeks; edit 4–10 weeks; budgets high [E5·V2].
- **AI automation:** transcription/translation, archive search, script outline, music temp, graphics/maps, Arabic subtitles. **Human:** interviews and access, cinematography, narrator, cultural/legal review.
- **Premium:** Rich interview lighting (Rembrandt, practical backgrounds), bilingual subtitle craft, original music, archival integration.
- **Failures:** Flat interviews, cheap stock, mismatch between formal MSA text and spoken dialect, poor RTL subtitle timing.

### 2.24 AI Short Film / AI Music Video

- **Purpose:** Showcase cinematic stories/visuals via generative video (Veo/Kling/Sora/Runway/Seedance-class tools); festival/social/brand.
- **Length:** 1–5 min short; AI music video 2–4 min.
- **Structure:** As screenplay: hook image 0–5%; world/character 5–20%; conflict 20–60%; climax 60–85%; resolution 85–97%; title 97–100%. Music video follows song structure.
- **VO:** Optional narration; character dialogue synthesised (lip-sync); 110–150 WPM [E5·V2].
- **Visual grammar:** 95% generated shots; 5% graphics/title; shots of 3–6 s because models hold coherence best at 4–8 s clips [E5·V2].
- **ASL:** 2.5–5 s (generative clips are generally 5–10 s; cut earlier to hide drift) [E5·V2].
- **Music:** Custom (Suno/Udio-class or composer), cinematic; BPM matched to cut rhythm.
- **Look:** Unified LUT + grain + subtle halation over all clips to mask model inconsistency; 24 fps; letterbox 2.39:1.
- **Consistency toolkit:** character reference images/LoRA/"ingredients", fixed seed families, first-frame/last-frame chaining, style reference, same lens description, colour script.
- **Pipeline:** Script -> shot list (30–60 shots/min of final) -> keyframe generation (image models) -> image-to-video -> upscale/interpolate -> edit -> sound design -> grade; 15–40 gens per final shot (rule of thumb) [E5·V2]; 8–25 human-hours per finished minute [E5·V2].
- **Tools:** Image-gen (Midjourney/Flux/Imagen-class), video-gen (Veo/Kling/Runway/Luma/Seedance), ElevenLabs-style voice, Suno-style music, DaVinci/After Effects, Topaz upscaling, Magnific.
- **Human required:** direction, selection, consistency QA, sound design, ethical labelling/disclosure, rights.
- **Premium:** Locked colour script, cinematic camera grammar (shot-reverse-shot, motivated moves), real sound design, human-written story, restrained use of morphing, practical grain/halation.
- **Common failures:** Character drift, hands/text artifacts, floaty motion, dream-logic cuts, music-video without beat sync, no story, "AI slop" sameness.

### 2.25 Faceless AI Channels — why most fail (diagnostic card)

- **Typical recipe:** Reddit/Wikipedia script -> TTS -> stock/AI images -> template captions -> 8-min upload daily.
- **Failure causes:** (1) no information gain; (2) repetitive pacing flagged as "repetitious/mass-produced" under YouTube monetization policy updates (2025); (3) synthetic voice fatigue; (4) visuals not tied to claims; (5) no brand voice, no community; (6) topic saturation; (7) hallucinated facts -> trust collapse; (8) thumbnails/titles generic.
- **Survival pattern:** Narrow niche + original synthesis/data + distinct narrator voice + custom visual system + disclosure + human review + series identity + Arabic/underserved language niche (less competition).

---

## 3. Comparison Table (ASL in seconds; [E5·V2] estimates)

| Format | Length | ASL | VO WPM | A-roll % | B-roll/stock % | Graphics/Anim % | Overlays/min | Music BPM | SFX/min |
|---|---|---|---|---|---|---|---|---|---|
| Johnny Harris essay | 12–25m | 2.5–4 | 150–170 | 30–35 | 25–35 | 25–30 | 6–12 | 80–110 | 10–20 |
| Kurzgesagt | 7–14m | 3–6 | 150–165 | 0 | 0 | 100 | 2–6 | 70–100 | 8–15 |
| Vox | 6–15m | 3–5 | 160–175 | 10 | 40 | 35–45 | 10–20 | 90–110 | 6–12 |
| Veritasium / Real Eng. | 10–25m | 3–5 | 150–165 | 0–40 | 25 | 20–60 | 4–10 | 80–100 | 5–10 |
| Lemmino | 20–60m | 4–8 | 140–155 | 0 | 35 | 25 (maps+docs) | 3–8 | 60–80 | 5–10 |
| Business faceless | 10–25m | 2–3.5 | 165–185 | 0 | 65 | 25 | 12–20 | 100–120 | 15–25 |
| MKBHD | 8–18m | 2–3.5 | 150–165 | 20 | 60 | 10 | 4–8 | 90–110 | 5–10 |
| MrBeast | 10–25m | 1–2.5 | 180–200 | 80+ | 5 | 10 | 15–30 | 120–140 | 30–60 |
| Ali Abdaal | 8–16m | 3–6 | 170–190 | 65 | 10 | 20 | 8–15 | 90–110 | 8–15 |
| Apple product film | 1–2m | 1.5–4 | 100–130 | 10 | 85 | 5 | 1–4 | 100–120 | precise |
| Brand 30/60 | 0.5–1m | 1.5–3 | 130–160 | 70 live | 15 | 5 | 4–8 | 90–130 | 10–20 |
| UGC ad | 15–45s | 1.5–3 | 170–200 | 70 | 20 | 10 | caption 100% | trending/low | low |
| SaaS explainer | 1–2m | 2.5–5 | 140–160 | 0–10 | 10 | 80 UI/anim | 8–15 | 100–120 | 5–10 |
| Music video | 3–4m | 1.5–4 | n/a | perf 30–50 | – | VFX 10–20 | 0–2 | track | n/a |
| Trailer | 2–2.5m | 3→0.5 | minimal | – | 95 clips | 5 | 3–6 | build 70→140 | 30–60 |
| Cinematic travel | 1–5m | 2.5–5 | 100–120/none | 15 | 80 | 0–5 | 0–1 | 90–120 | ambience |
| Podcast clip | 15–60s | 2–4 | source | 60–80 | 10–20 | caps 100% | 10–20 | none/low | low |
| Short edu | 30–60s | 1.2–2.5 | 170–200 | 0–20 | 30 | 40–50 | 15–30 | 100–130 | high |
| Storytime short | 30–90s | 1–2.5 | 160–190 | 0 | 90 bg | captions | caps | low | low |
| Kids cartoon | 3–10m | 2–4 | 110–130 | 0 | 0 | 100 | low | 100–120 | playful |
| Al Daheeh style | 15–35m | 2–3.5 | 160–190 (AR) | 45 | 15 | 40 | 15–25 | 100–125 | 30–50 |
| Thmanyah documentary | 25–60m | 4–7 | 120–140 (AR) | 40 interviews | 50 | 10 | 2–6 | 60–90 | low |
| AI short film | 1–5m | 2.5–5 | 110–150 | 0 | 95 gen | 5 | 0–2 | custom | designed |

Effort per finished minute (human hours, [E5·V2]): Kurzgesagt ~100+; Johnny Harris-tier 15–40; Vox 10–25; Lemmino 30–60 (human) / 5–10 (AI-assisted); Business faceless 3–8; MKBHD 6–15; Ali Abdaal 2–6; UGC 1–2 per asset; short edu 0.5–1.

---

## 4. Live-Action Fundamentals

### 4.1 Frame rate & shutter
- **24 fps** cinematic default; **25 fps** in PAL regions (Middle East largely 25/50 Hz mains—match to avoid lighting flicker; Gulf 50 Hz => shutter multiples of 1/50 for artificial light: 1/50 or 1/100); **30 fps** social/talk; **60 fps** smooth action/screen; **120/240 fps** slow-motion (conform to 24/25 for 5x/10x slow).
- **180° rule:** shutter speed = 1/(2 x fps): 24 -> 1/48 (use 1/50), 25 -> 1/50, 30 -> 1/60, 60 -> 1/120, 120 -> 1/240. Fast action may use 90° (1/96) for crisp "Saving Private Ryan" look; dreamy 270° for slow blur.
- Exposure is then controlled by ISO, aperture and **ND filters** (not shutter). Outdoors sunny at 1/50, f/2.8, ISO 100 needs ~ND 8–10 stops variable ND (ND64–ND1000 for wide aperture).
- Avoid mixing 24 and 30 in one timeline without conforming; export at project frame rate.

### 4.2 Exposure / ISO
- Use base ISO (native): e.g., Sony S-Log3 ISO 800/2000 (dual base) or 640/3200 for FX/A7S III; Canon C-Log3 ISO 800; Panasonic V-Log 640/2500; iPhone Apple Log ~ ISO 55–2000 (lowest preferable).
- **Expose log by 1/3 to 1 stop over** (ETTR) for clean shadows; skin sits ~ 40–50 IRE in Rec.709 (i.e., around 55–60% in log depending on profile); use zebras at 100 for Rec.709 or 70% for skin in Rec709 view; waveform/histogram over LCD.
- Keep ISO ≤ 3200 on APS-C/FF for clean talking heads; ≤ 1600 on 1-inch/phone sensors.
- Aperture: f/2–2.8 for interviews (shoulders in focus); f/4–5.6 for run-and-gun and two-person; f/8 for product macro on tripod with focus stacking.

### 4.3 Log profiles & LUTs
- Shoot log (S-Log3/S-Cinetone alternative, C-Log3, V-Log, Apple Log, Log-C) when dynamic range matters and you have time to grade; shoot standard/flat Rec.709 (S-Cinetone, Cine-like D) for quick turnaround talking-head content.
- Workflow: transform to working space (DaVinci Wide Gamut / ACES), apply technical LUT (camera -> Rec.709), then creative LUT at 30–60% strength; match shots using waveform + vectorscope (skin tone line).
- 10-bit 4:2:2 minimum for log; 8-bit log will band.
- Include 18% grey card and ColorChecker at the start of each setup for matching.
- iPhone 15 Pro+ Apple Log (ProRes, 10-bit) works well with external SSD; 4K30/60 ProRes ~ 6 GB/min in 4K30 ProRes HQ? (approx. 1.7 GB/min HEVC vs 6 GB/min ProRes 4K30 [E5·V2]).

### 4.4 Lens choice
- Wide 16–24 mm: environments, vlog (arm's length), travel establishing; distortion near faces.
- 35 mm: documentary/B-roll default; 24–35 for walk-and-talks.
- 50 mm: natural perspective, interviews at ~1.5–2 m.
- 85 mm: flattering portraits/interview (2.5–3.5 m); compress background.
- 100–200 mm: detail, long lens travel compression, sports.
- Macro 90–105 mm for products/food.
- Anamorphic (1.33x/1.5x/2x) for cinematic flares, 2.39:1.
- Prime f/1.4–1.8 for low light; zoom f/2.8 constant for run-and-gun (24–70, 70–200).
- Cropped sensors: multiply focal length by crop (1.5x APS-C, 2x MFT) for equivalent field of view.

### 4.5 Talking-head lighting (three-point + practicals)
- **Key:** large soft source (softbox 90–120 cm, or 120 cm parabolic with diffusion; ~100–200 W LED COB) 45° to side, ~30° above eye level, 1–1.5 m from subject. Larger + closer = softer.
- **Fill:** 1–2 stops under key (ratio 2:1–4:1 for drama) — reflector or low-power panel opposite at 1.5–2.5 m; or ratio 1.5:1 for beauty/corporate.
- **Hair/Rim light:** behind, 45° opposite key, higher than head, 1–1.5 m; power ~ 1/2 key; a thin edge separation.
- **Background light:** 1–2 stops below subject, practicals (LED tube/lamp) 2–3 m behind subject, subject-to-wall distance ≥ 1.5–2 m to separate and blur background; colour accent 2700–3200K background vs 5600K key for pleasing contrast.
- **Colour temperature:** consistent 5600K daylight or 3200K tungsten; don't mix unless intentional; CRI/TLCI ≥ 95; use CTO/CTB gel for windows.
- **Window light:** key = window 45° to face, fill with white foam board, flag bright side; avoid direct sun; shoot with window to side not behind.
- **Eye light:** catchlight at 10–11 o'clock.
- **Kit (budget):** 2x 60 W–100 W COB LEDs + softboxes, 1 LED tube RGB (hair/background), 5-in-1 reflector, 2 light stands, 1 boom. Typical total $400–$900.
- **Distances (rule-of-thumb):** subject–camera 2–3 m with 50–85 mm; subject–key 1–1.5 m; subject–background ≥ 1.5 m.

### 4.6 Audio capture
- Audio is 50% of the video; target peak -12 dBFS (speech average -20 to -18 LUFS pre-mix), never clip; record 24-bit/48 kHz.
- **Lavalier** (wired Sennheiser ME2/Rode Lavalier II or wireless Rode Wireless Pro/DJI Mic 2/Hollyland): mic 15–20 cm below chin on sternum, hide under clothing with tape loops; excellent for interviews, walk-and-talk, noisy rooms; 32-bit float recording eliminates gain-staging errors.
- **Shotgun** (Rode NTG5/Sennheiser MKH 416): 20–40 cm above frame (boom, hypercardioid, 30–50 cm from mouth) pointing at mouth for room-quality; needs treated rooms.
- **Large-diaphragm condenser/dynamic** (Shure SM7B, Rode PodMic) for VO: 5–10 cm from mouth, pop filter, treat room with blankets (dead booth).
- Always record **room tone** (30–60 s), a **backup** channel at -12 dB lower gain, slate/clap for sync; use dual-system when cameras are far.
- Noise: record away from AC/fridge; 50/60 Hz hum -> ground-lift; clean with RX/Resolve Fairlight/Adobe Enhance as last resort.
- Wind: dead cat + low-cut at 80–100 Hz outdoors.
- Arabic VO tip: record with consistent mic distance; avoid breath pops on "ب/ت"; keep the narrator hydrated; record per paragraph with 3 takes.

### 4.7 B-roll shooting checklist (5-shot rule + extras)
1. Close-up of hands/action.
2. Close-up of face/eyes.
3. Wide shot (establishing, 24 mm).
4. Medium/over-the-shoulder.
5. Creative angle (low, high, through foreground, reflection, shallow DOF).
- Extras: insert/detail (texture, signs), cutaway of crowd/environment, movement (push-in, slider, gimbal walk), time-lapse/slow-motion (60/120 fps), clean plates and "walk through frame" for transitions, 10 s minimum clip length with head and tail handles, hold each shot 10–15 s still before and after move, record natural ambient audio 30 s per location.
- Shoot at least 3x the needed B-roll for the intended runtime; one hero shot per scene; vary shot size sequence (wide -> medium -> close).
- Avoid: shaky unplanned moves, mixed frame rates, visible logos if no clearance, shooting everything from eye level.

### 4.8 Phone filming best practices (iPhone/Android pro settings, 2025–2026)
- **Lock** exposure/focus (AE/AF lock) and white balance (use Pro apps — Blackmagic Camera, Filmic/Final Cut Camera, Apple's built-in "Cinematic"/"Action" modes, Samsung Expert RAW/Pro Video).
- **Resolution/fps:** 4K 24/25/30 fps for narrative; 4K60 for smoothness; 1080p120/240 for slow-mo; set shutter to 1/(2 x fps) (use ND filter outdoors, Moment/Freewell variable ND or ND8–ND64 fixed).
- **Codec:** iPhone 15 Pro/16 Pro/17 Pro class: Apple Log (ProRes) to external SSD via USB-C (4K60 ProRes ~ 400 Mbps+); otherwise HEVC 10-bit HDR Dolby Vision off for editing consistency (turn off HDR unless delivering HDR).
- **Lens:** use the main (1x, 24 mm equiv.) for best quality; 2x/5x telephoto for flattering portraits (48/120 mm equiv.); avoid ultra-wide (0.5x) in low light; avoid digital zoom.
- **Exposure:** tap-hold to lock; lower exposure -0.3 to -0.7 to protect highlights; use a clean lens (wipe!) to avoid glare; use 1-inch/large sensor flagships (Xperia, Pixel, Galaxy Ultra) for low-light.
- **Stabilisation:** Use gimbal (DJI Osmo Mobile) or handhold with elbows in; turn off Action mode only for tripod.
- **Audio:** never use phone mic beyond 1 m; use wireless mics (DJI Mic/Rode Wireless Go) plugged into USB-C/Lightning; monitor with headphones.
- **Light:** the single biggest upgrade; shoot near a window or use LED panel; turn off auto night mode for video consistency; screen-bright mode.
- **Vertical vs. horizontal:** shoot vertical 9:16 for shorts/ads at 4K to allow reframing to 16:9/1:1 from 4K horizontal in a pinch; safe-zone guides.
- **Storage:** 4K ProRes eats ~6 GB/min [E5·V2]; use 256 GB+ or external SSD.
- **Front camera** is fine for UGC but main camera is higher quality: use a mirror/monitor or a second phone as monitor.
- **Android:** use manual mode locks of ISO/shutter/WB/focus; avoid beauty filters; turn off "Auto framing", "AI scene optimiser", or "HDR video"; shoot 10-bit LOG when available (Xiaomi, Samsung, Pixel with Blackmagic app).

---

## 5. Agent Instructions: How to Pick and Execute a Format

### 5.1 Selection decision tree
1. **What is the goal?** Education/authority -> essay/explainer (2.1–2.6, 2.9). Sales -> UGC (2.12), brand 30/60 (2.11), SaaS explainer (2.13), product film (2.10). Entertainment/awareness -> MrBeast-like (needs live budget), short storytelling (2.19), AI short film (2.24). Arabic audience -> 2.22/2.23 recipes.
2. **What input is available?** No live footage -> faceless formats: animated explainer, business doc, Lemmino-style, SaaS, AI short film. Host available -> Ali-Abdaal, tech review, Al-Daheeh. Product available -> tech review/product film/UGC.
3. **What delivery?** 16:9 long-form vs 9:16 short; always plan a short-form derivative per long-form (cut 3–5 shorts).
4. **Quality tier:** T1 (fully automated, templated), T2 (AI-assisted with human script + approval), T3 (hybrid with live shoot). Default T2.

### 5.2 Execution pipeline (Claude Code as director)
1. **Brief file** (`brief.json`): audience, language/dialect, format id, length, goal, CTA, constraints, sources, compliance flags.
2. **Research** -> `research.md` with source URLs and claims table (claim, source, confidence). Min. 5 primary sources for docs; flag anything unverified.
3. **Script**: beat map from the recipe card (% runtime -> word counts: words = target_minutes x WPM x beat%). Write hook at 3 variants; choose strongest. Include per-line visual cue and sound cue.
4. **Fact/legal check**: names of living people, border maps, medical/financial claims, religion (Arabic audiences), copyright of clips/music.
5. **VO**: generate/record; check WPM (target ± 8%), pronunciation (Arabic diacritics/pronunciation dictionary), breath/pause markers; produce word-level timestamps (Whisper).
6. **Animatic/shot list** auto-generated from timestamps: each shot = start, end, type (A-roll/B-roll/graphic/map/AI), asset query, motion (push-in %, direction), overlay text. Enforce ASL within recipe range; no shot > 1.5x recipe max.
7. **Asset production**: maps (GeoJSON), charts (D3/Remotion), vector scenes (Rive/Lottie/SVG), AI shots (keyframes -> video), stock search; label provenance + license in `assets.csv`.
8. **Assembly** (Remotion/FFmpeg/DaVinci API): timeline with VO, music bed ducked, SFX layer (auto-place on cuts/overlays), captions, transitions per recipe.
9. **Sound mix**: VO normalise -16 LUFS short-term, bed -26 to -22 LUFS under VO, final -14 LUFS int, -1 dBTP; run loudness check.
10. **QC checklist**: first 5 s hook present; re-hook every 60–180 s; no static > 6 s; overlay legibility at mobile size (text ≥ 5% of frame height); 9:16 safe zones; subtitle accuracy (Arabic RTL, ligatures); no unlicensed music; AI disclosure when required; consistent colour; audio clipping; mute test (video understandable without sound for shorts) and eyes-closed test (audio understandable).
11. **Package**: 3 titles, 3 thumbnails concepts (face/emotion, contrast, 3 words max), description with chapters, tags, pinned comment, shorts cuts, Arabic + English metadata.
12. **Feedback loop**: after 48 h record CTR, AVD, AVP, retention drop-offs; log vs recipe; update numbers in recipe (store in `metrics/`).

### 5.3 Rules of thumb for budgets (AI-studio)
- 10-min faceless doc: script 3–5 h, VO 1 h, assets 6–10 h, assembly 3–5 h, QC 1 h = ~15–25 h human-equivalent supervision (Claude automates most of the labour).
- 45 s short: 20–40 min.
- 30 s UGC ad variant set (10 hooks): 2–3 h incl. creator shoot.
- Never skip: hook testing, fact check, sound design.

### 5.4 Arabic-specific execution
- Pick dialect per market (Gulf: Saudi-Khaleeji neutral; Egypt: Masri for comedy; Levant for lifestyle; MSA for documentaries/news). State in brief.
- VO: use native speakers or licensed high-quality Arabic TTS; verify tashkeel on ambiguous words; avoid literal translations of English idioms.
- Typography: RTL, use Arabic-native fonts (e.g., IBM Plex Sans Arabic, Cairo, Tajawal, Noto Naskh/Kufi, Almarai, Readex Pro); never letter-space Arabic; do not animate letter-by-letter (break ligatures), animate by word/line; for numerals choose Western (0–9) or Eastern Arabic (٠–٩) consistently per market (Gulf/Egypt commonly use Western in digital).
- Subtitle in English as secondary for global reach; mirror layouts (progress indicators flow right-to-left).
- Cultural compliance: religion, politics, alcohol, dress, music in religious periods, maps of disputed areas (e.g., use neutral/UN-convention labels or localise per market).
- Platform: Arabic audiences skew mobile and 9:16 heavy (Saudi/UAE top TikTok/Snapchat/YouTube markets); Snapchat Spotlight and TikTok are essential distribution.

### 5.5 Anti-patterns to block automatically
- Wall-to-wall TTS with no breathing room (>25 s without pause).
- Same transition on every cut.
- Music louder than -20 LUFS under VO.
- Stock/AI visuals that contradict the VO.
- More than 7 words per overlay in shorts.
- Unverified statistics.
- Generic "Top 10" faceless content without unique angle.

---

## 6. Sources

Fetched/searched in this pass (secondary unless noted):
1. Kottke — How to Make a Kurzgesagt Video (1200 hours): https://also.kottke.org/20/02/how-to-make-a-kurzgesagt-video-in-just-1200-hours
2. Kurzgesagt — Our video process: https://kurzgesagt.org/youtube/
3. Gigazine — Kurzgesagt 1200 hours summary: https://www.gigazine.net/gsc_news/en/20200217-science-animation-making/
4. Motion Array — Edit Documentaries in Premiere Pro, 3 Johnny Harris Style Tips: https://motionarray.com/learn/premiere-pro/edit-documentary-in-premiere-pro/
5. aescripts — How Johnny Harris makes maps: https://aescripts.com/learn/how-johnny-harris-makes-maps
6. Medium — How Johnny Harris mastered visual storytelling: https://medium.com/@LMK_writing/how-johnny-harris-mastered-visual-storytelling-on-youtube-343ddf9160ec
7. Recapio — Edit documentary like Johnny Harris in CapCut: https://recapio.com/digest/how-i-edit-documentary-video-like-johnny-harris-in-capcut-part-1-by-byl
8. Recapio — Why every Johnny Harris video goes viral (David Perell): https://recapio.com/digest/why-every-johnny-harris-video-goes-viral-by-david-perell
9. Tubefilter — MrBeast leaked production guide key points: https://www.tubefilter.com/2024/09/17/mrbeast-internal-production-guide-leaked-key-points/
10. Fortune — MrBeast leaked handbook: https://fortune.com/2024/09/26/youtube-mrbeast-jimmy-donaldson-leaked-business-handbook-advice/
11. Sherwood News — MrBeast leaked document: https://www.sherwood.news/culture/mrbeast-youtube-leaked-internal-success-document
12. Gigazine — MrBeast production manual: https://gigazine.net/gsc_news/en/20240917-mrbeast-youtube-production
13. vidIQ — Thmanyah channel stats: https://vidiq.com/youtube-stats/channel/@thmanyahpodcasts/
14. Social Blade — Thmanyah: https://socialblade.com/youtube/handle/thmanyahpodcasts/achievements
15. vidIQ — Al Daheeh related channel stats: https://vidiq.com/youtube-stats/channel/@doc20/

Background knowledge (not re-fetched; verify before citing publicly): Colin and Samir creator-economy interviews; Film Riot and StudioBinder lighting/shot-length guides; Cinemetrics (cinemetrics.uchicago.edu) ASL methodology; Thinkmedia; r/NewTubers, r/videography, r/Filmmakers threads on retention editing and faceless-channel monetization; YouTube Partner Program "inauthentic content" policy update (July 2025); Apple product-film analyses; Sony/Canon/Panasonic native ISO documentation; EBU R128 / YouTube loudness norms (-14 LUFS).

Caveat: All figures tagged [E5·V2] are estimates from observation/practice, not published measurements. Recommended follow-up: run PySceneDetect on 3 recent videos per reference channel and a WPM count from transcripts to replace estimates with measured ranges.
