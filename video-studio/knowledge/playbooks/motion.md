# Motion playbook — animation, motion design, 3D feel, visual explanation

> Scope: how to make shapes, type, objects, characters and cameras move with weight and intention, and how to turn an abstract idea into a teaching sequence; expressed as parameters for Remotion and Blender 5 Python. Produced with `00-methodology/EXPERTISE-PROTOCOL.md` on 2026-12. Consumers: `motion-design-code`, `blender-3d`, `cartoon-animation`, `visual-direction`, `studio-director` (intake), `qc-review`.

## 1. Taxonomy

Practitioners divide the work by **what is moving** and **what the motion must do for the viewer**. Every leaf states the job it solves.

**A. Motion fundamentals (apply to everything below)**
- A1 Timing — how many frames an action takes; sets weight, mood and readability.
- A2 Spacing / easing — how the frames are distributed inside that time; sets acceleration, i.e. physics and personality.
- A3 Holds and stillness — where nothing moves; gives the eye time to read and makes the next move matter.
- A4 Anticipation → action → follow-through/settle — the three-part structure of any intentional move.
- A5 Arcs and paths — what makes a move read as organic instead of mechanical.
- A6 Overlap, offset and stagger — how a group or a multi-part object moves as one idea instead of N copies.
- A7 Rhythm and musicality — how the beats of motion sit against VO, music and cuts.

**B. Weight and physics feel**
- B1 Mass by acceleration — heavy = slow start, fast stop; light = quick start, long drift.
- B2 Drag, secondary motion, overlapping action — parts that lag the driver; sells material and mass.
- B3 Squash & stretch — volume-preserving deformation; amount sets realistic ↔ cartoon.
- B4 Air / medium — paper, cloth, feathers: motion driven by air resistance (flutter, tumble, drift).
- B5 Noise — life (small, slow, art-directed) vs jitter (uniform, fast, random).

**C. 2D motion-design styles (each for a message type)**
- C1 Flat/vector explainer — clarity of a process or system.
- C2 Kinetic typography — the words ARE the image; quotes, manifestos, hooks.
- C3 Shape-language / abstract — mood, brand, concepts without literal objects.
- C4 Collage / mixed media — texture, history, culture, editorial voice.
- C5 Editorial / infographic / data — a number or comparison must land.
- C6 UI / product motion — show a feature working; spatial model of an interface.
- C7 2.5D parallax — give depth to stills/photos/illustrations.
- C8 Cel / frame-by-frame — handmade warmth, character, impossible deformation.
- C9 Liquid / morph / transition-heavy — brand idents, continuity showcases; short only.

**D. Transitions and continuity**
- D1 Cut (no transition) — default.
- D2 Match transitions (shape, colour, motion-direction, graphic match).
- D3 Carrier transitions (an object or shape carries the eye into the next scene).
- D4 Masks / reveals / wipes with motivation.
- D5 Transition system — a small grammar for a whole piece.

**E. Explaining visually (explainers)**
- E1 Metaphor selection — mapping an abstract structure onto a concrete visual one.
- E2 Progressive disclosure / segmenting — one idea per beat, built cumulatively.
- E3 Signalling — motion, colour and highlight that direct the eye to the relevant part.
- E4 Narration ↔ visual synchrony (temporal contiguity) and avoiding redundant on-screen text.
- E5 Building a diagram over time — persistent canvas, transformations instead of replacements.
- E6 Coherence — cutting decoration that competes with the idea.

**F. Character and object acting**
- F1 Intention before motion (thought → anticipation → act).
- F2 Pose-to-pose vs straight-ahead.
- F3 Moving hold / settle.
- F4 Object personality (books, pages, props, logos) — giving a prop a body and a want.
- F5 Eyes / lead body part — what moves first tells what the character thinks.

**G. 3D animation feel**
- G1 Graph-editor curves — tangent/handle shape as the feel control.
- G2 Keyed vs procedural vs simulated — which to use when.
- G3 Crowds / swarms — breaking uniformity, leaders & followers, a hero.
- G4 Camera animation — weight, ease, follow-through of the camera itself.
- G5 Motion blur and shutter.
- G6 Anti-floatiness — contact, gravity-correct timing, settle.

**H. Translating craft into code**
- H1 Remotion: `interpolate` + `Easing.bezier`, `spring` (mass/stiffness/damping), stagger helpers, `@remotion/noise`.
- H2 Blender 5 Python: keyframe interpolation and handle types, easing modes, F-curve modifiers (Noise, Cycles), drivers, per-object randomization.
- H3 Feel library — one named feel = one curve in both tools, with frame counts at 24/30 fps.

### Decision questions (Phase A, written before searching; ids are referenced by rules and procedures)

- **Fundamentals / timing:** Q1 Given a beat and an emotion, which timing and easing? (feel → curve → frames at 24/30 fps) · Q2 When do I use a spring vs a bezier curve? · Q3 How long must a hold be so the viewer can read what just arrived? · Q4 How big is anticipation and overshoot for a given object size/mass/tone? · Q5 How do I stagger a group so it reads as one gesture and not N copies? What offset, what order? · Q6 How do I lock motion to VO and music without making it mechanical "on every beat"? · Q7 Entrances vs exits: what's different about their easing and duration? · Q8 Animate on 1s vs 2s — when does stepping help?
- **Weight / physics:** Q9 How do I show mass (heavy book vs sheet of paper) purely through timing and spacing? · Q10 How much squash & stretch for "realistic", "stylised", "cartoon"? · Q11 How do I make paper and pages move believably: flutter, curl, drift, ignite? · Q12 When is noise life and when is it jitter? Amplitude/frequency limits? · Q13 What is overlapping action on a non-character (card, logo, book)?
- **2D styles:** Q14 Which motion-design style fits which message, and what craft does each demand? · Q15 What does a premium motion piece have that a template does not? · Q16 How do I animate kinetic type so it reads (and when NOT to animate every word)? · Q17 How do I animate Arabic text expressively without breaking it? · Q18 How do I make a data/number beat land?
- **Transitions:** Q19 How do I design a transition system for a piece so it is consistent and meaningful? · Q20 When is a plain cut better than any transition? · Q21 How do I build a match/carrier transition between two unrelated scenes?
- **Explaining visually:** Q22 How do I turn an abstract principle into a visual explanation sequence? (procedure) · Q23 How do I choose (and test) a visual metaphor? · Q24 How much goes on screen per beat; how is a diagram built over time? · Q25 How do I signal the eye with motion without decorating? · Q26 On-screen text vs narration: when to show words, when not? · Q27 How much motion is too much? When do I hold still?
- **Acting:** Q28 How do I give an object (book, page, prop) personality and intention? · Q29 What moves first in a gesture, and why does that read as "thought"? · Q30 Pose-to-pose vs straight-ahead vs procedural — which for which shot?
- **3D:** Q31 How do I make 400 flying objects feel organic, not a uniform particle system, and still have a hero? · Q32 Keyed vs procedural vs simulated — decision rule? · Q33 What F-curve shapes cause CG floatiness, and how do I fix them in the graph editor? · Q34 Motion blur: shutter angle for which feel; when to turn it off? · Q35 How should a 3D camera move to feel operated, not mechanical?
- **Code translation:** Q36 What Remotion spring config / bezier and Blender handle setup reproduce each named feel? · Q37 How do I randomize per-instance in code reproducibly (seeded) so renders are deterministic? · Q38 Which defaults in Remotion/Blender produce "mechanical" motion out of the box?
- **Documentary 3D (added when the next job was known):** Q39 How do I reveal an interior without losing the exterior? · Q40 How does an exploded/disassembly view explain instead of decorate? · Q41 How do I show what is known vs hypothesised in a reconstruction?

**Application contexts** where this must transfer: 2D motion graphics (Remotion), 3D (Blender), AI-video plates composited with code motion, UI/product promos, social verticals (9:16, sound-off), identity/logo animation, Arabic/RTL kinetic type, print-to-motion (animating editorial layouts).

## 2. Principles (≤12)

Source keys used throughout: **LAS** Lasseter 1987 SIGGRAPH (carries Thomas & Johnston's canon) · **MAY** Mayer 2021 review of multimedia principles · **TV** Tversky, Morrison & Betrancourt 2002 · **APW** Andersen, Pesavento & Wang 2005 (falling plates) · **APL** Apple WWDC23 "Animate with springs" · **M1/MDC** Material Design 1 duration/easing + Material Components Android motion doc · **GAR** A. Garcia, physics of animation · **SAK** Sakurai hitstop column · **REY** Reynolds 1987 boids · **KUM** Disney "Populating Kumandra" SIGGRAPH 2021 · **3B1B** 3Blue1Brown FAQ · **VIC** Bret Victor, Ladder of Abstraction · **GEN** Gentner structure-mapping · **KURZ** Kurzgesagt process page · **SOM** School of Motion transitions/match cuts · **BLD** Blender 5.0 API docs · **REM** Remotion docs · **T** = measured in this repo (remotion 4.0.549, `measureSpring`). Full list in the appendix.

**P1 — One subject per moment.** At any instant the viewer must know where to look; motion is the strongest pointer there is. LAS: "only one idea be seen by the audience at a time"; in Luxo Jr. "only Dad or Jr. was doing an important action at any one time, never both." MAY: signalling and coherence. *Therefore:* every beat has one hero move; supporting moves are smaller, softer and later; the rest of the frame is still or near-still. A frame where five things move equally has no subject.

**P2 — Weight is spacing, not drawing.** "The way an object behaves on the screen, the effect of weight that it gives, depend entirely on the spacing of the poses and not on the poses themselves" (LAS citing T&J). *Therefore:* pick the acceleration profile from mass and force first; render quality cannot rescue wrong spacing. A photoreal book that eases in and out like a UI card is a UI card.

**P3 — Prepare, act, resolve.** Every intentional move has anticipation, action, follow-through (LAS). The faster the action, the more preparation the audience needs: "if they are not properly prepared for a very fast action, they may miss it completely." *Therefore:* size anticipation to speed and surprise, and never end on a dead stop.

**P4 — Parts lead and drag; groups are not copies.** Loose parts drag "directly proportional to their weight"; "an action should never be brought to a complete stop before starting another" (LAS). Identical limbs are "twins" — "stiff, wooden" (LAS). *Therefore:* every multi-part or multi-object move needs a leader, followers, and varied offsets.

**P5 — Asymmetry reads as alive, symmetry as machine.** M1: "asymmetric acceleration and deceleration feel more natural." LAS: one side of a face "should never mirror the other." *Therefore:* break symmetry on every axis — ease in ≠ ease out, stagger ≠ constant, amplitude ≠ equal, paths ≠ straight, order ≠ index order. Symmetry is allowed only when you want "machine".

**P6 — Stillness is a tool.** "In a still scene, the eye will be attracted to movement. In a very busy scene, the eye will be attracted to something that is still" (LAS). 3B1B: "Every movement on the screen should be deliberate, with an identifiable purpose." *Therefore:* every move must answer "what does this tell the viewer?"; holds are designed, not leftovers.

**P7 — Picture and voice say the same thing at the same time, in different forms.** Temporal contiguity is the largest effect in the multimedia set (d = 1.31, 8/8 tests); duplicating narration as on-screen text adds nothing (redundancy d = 0.10) (MAY). *Therefore:* the visual change lands on the word it illustrates, and the screen shows what words cannot (structure, change, relation), not the words.

**P8 — Concrete before abstract, and congruent with the idea's structure.** 3B1B: "Concrete before abstract. Give examples before general frameworks." TV: the graphic's structure must correspond to the concept's structure (Congruence). GEN: a good analogy maps *relations*, not surface looks. *Therefore:* explainers start on one specific case, then climb to the rule; a metaphor is chosen by whether its causal structure matches.

**P9 — If they cannot perceive it, it did not happen.** TV's Apprehension Principle: animations "are often too complex or too fast to be accurately perceived"; LAS: "the action must not be so fast that the audience cannot read it." *Therefore:* speed and simultaneity are capped by readability; schematic beats realistic for teaching.

**P10 — Pick the motion generator by the job, then art-direct it.** KUM runs "art-directed, simulated, and procedural approaches" and "promotes" crowd characters to Animation when they need a performance. *Therefore:* keyed for acting and heroes, procedural for systems and many, simulated for chaotic physical detail — and no generator ships without a pass of directed timing.

**P11 — A transition states a relationship.** MDC: container transform when one element becomes another; shared axis for spatial/navigational relation; fade-through when there is no relationship. SOM: the hard cut is the default for pace. *Therefore:* if you cannot name the relationship a transition expresses, cut.

**P12 — Spend effects like currency; frequency demands restraint.** M1: frequent transitions must be short. APL: "be cautious about using values higher than around 0.4" bounce. SAK: hitstop has a hard cap no attack exceeds. *Therefore:* bounce, shake, hitstop, glow and particles are used at most once per beat, on the hero, and less often the more frequently the moment recurs.

## 3. Decision procedures

### DP1 — Choose a feel (timing + curve) for any move  (answers Q1, Q4, Q9, Q36)
Inputs: object (mass, size, material), the action (arrive / leave / travel / transform / impact), the emotion of the beat, how often this move recurs, fps.
1. **What is it physically?** Heavy (book stack, furniture, slab, camera rig) → acceleration-limited (go to 2a). Light (card, label, icon) → drag-limited (2b). Air-driven (paper, leaf, cloth) → not a curve; use a flutter/drift model (Recipe R3). Machine/data → constant velocity or stepped (2c).
2. a. Heavy: long ease-in (inertia), short hard stop at contact, small settle. Bezier start ≈ `(0.6,0,0.25,1)` for pushes, `(0.32,0,0.67,0)`→contact for falls. Never a plain spring for a heavy start (a spring starts with maximum acceleration — see COD-02).
   b. Light: short or no ease-in, long ease-out; spring with ζ 0.8–1.0, or `(0.2,0,0,1)`.
   c. Mechanical: linear middle with 2–3-frame ease at each end, or stepped holds.
3. **Duration from distance and size:** bigger travel or bigger area ⇒ longer (M1, MDC). Start at the feel library's frames (R1) and scale by `√(distance ratio)` for long travels (physics: time to cover d at constant acceleration ∝ √d) [E4: GAR odd rule + M1].
4. **Emotion adjusts the same physics:** urgent/angry ⇒ fewer frames, sharper ease; calm/sad ⇒ more frames, softer ease; playful ⇒ allow overshoot 5–15 %; authoritative/luxury ⇒ zero overshoot, longer decel (LAS inbetween table: the same two poses mean "hit by a force" at 0 inbetweens and "appraises thoughtfully" at 9).
5. **Recurrence:** a move seen 20 times (captions, list items) gets the quick, quiet version; a once-per-film hero move may take the long, expressive version (P12).
6. **Check perceptual length, not nominal:** read t90 (time to 90 % of travel) from R1; an `outExpo` of 30 frames is perceptually a 10-frame move plus a 20-frame creep (T).

### DP2 — Spring or bezier?  (Q2)
- Use a **spring** when: the element *arrives* and settles (UI cards, labels, camera catching a subject); the move may be retargeted mid-flight (spring preserves velocity — APL); you want different properties to finish at different times naturally.
- Use a **bezier/interpolate** when: the move needs a real ease-*in* (heavy start, exits, falls); the duration must hit a VO word or music frame exactly; the curve must be reproduced identically in Blender; or the property is opacity/colour (springs on opacity overshoot past 1 or creep).
- Use **physics formulas** (gravity, flutter, decay) when: the audience knows the motion from life (falling, bouncing, paper).
- Use **noise** only for: life on otherwise held objects, handheld camera, fire/flicker — never as the main move.

### DP3 — How much motion? When to hold?  (Q3, Q27)
1. List what moves in the beat. If more than one thing makes a *primary* move, demote all but one (P1).
2. Each new piece of on-screen information gets a read hold after it settles: **0.5 s + 0.3 s per word** of new text, minimum **1.0 s** for a new graphic idea (reading rate 160–180 wpm, BBC/Ofcom) [E2·V2].
3. Between two *ideas* (segments) insert a visible boundary: a 0.5–1.5 s hold, a camera reframe, or a colour/scale reset (MAY segmenting, adapted to system-paced video) [E5 for the numbers].
4. Ambient motion (drift, noise, particles) is allowed only if it (a) belongs to the world (dust in light, a breathing character), (b) is ≤ 2 % of the frame in amplitude, (c) stops or calms while text is being read.
5. If the director asks "make it more dynamic", increase **contrast** (stillness vs one sharp move, scale changes, cut rhythm), not the count of moving things.

### DP4 — Turn an abstract principle into a teaching sequence  (Q22, Q24)
1. **State the principle as a causal sentence** with a subject, a mechanism and an outcome: "Small daily inputs compound because each new input connects to all previous ones." If you cannot, the script is not ready (intake flag D2).
2. **Find one concrete instance** the audience already knows (3B1B, VIC). One person, one object, one number.
3. **Extract the relational structure** of the principle: what are the entities, what relation, what changes over time (GEN). Draw it as boxes and arrows on paper first.
4. **Pick the metaphor/diagram by structure match** (DP5). Discrete process ⇒ step frames; continuous change ⇒ continuous animation (TV).
5. **Pre-train the vocabulary**: introduce each element once, alone, named (label next to it), before it takes part in the mechanism (MAY pre-training d = 0.78).
6. **Disclose one relation per beat** on a persistent canvas: each beat adds or transforms exactly one thing; existing elements keep position and colour (P1, EXP-08).
7. **Signal the changing part** with one cue per beat (colour shift, isolation by dimming others to ~30–40 % opacity, or a move) — never all three at once (MAY: signalling works "when used sparingly").
8. **Climb the ladder**: after the concrete case works, repeat the mechanism with abstract tokens or many instances (zoom out, multiply, graph it) (VIC).
9. **Contrast case**: show the alternative (no compounding / the wrong model) side by side; alignable differences become visible (GEN).
10. **Land and hold**: final state = the whole diagram, every element earned, held ≥ 2 s with the summary line spoken, not written in full.
Output: a beat sheet with, per beat, the VO phrase, the single visual change, the signal, the hold length (template in R4).

### DP5 — Test a visual metaphor  (Q23)
Score each candidate 0/1 on five questions; keep only 4–5/5.
1. **Relation match:** do the metaphor's parts relate the way the concept's parts do (cause, proportion, direction, time)? (GEN systematicity) — mandatory.
2. **Inference safety:** if the viewer reasons inside the metaphor, do they reach true conclusions? (A "pipeline" for learning implies one-way flow; wrong if feedback matters.)
3. **Animatable change:** does the key change of the concept correspond to a visible change in the metaphor (grow, connect, break, fill)? (TV congruence)
4. **Familiar without cliché:** known to the audience, but not a stock icon (lightbulb, gears, rocket, mountain summit = AI-tell list).
5. **Extends:** can the same metaphor carry the next 3 beats without being swapped? Metaphor swapping every beat destroys the persistent canvas.

### DP6 — Design a transition system  (Q19, Q20, Q21)
1. List every scene change; label the relationship: (a) same thing, new view/scale; (b) next step in a sequence; (c) part ↔ whole (zoom); (d) new topic, unrelated; (e) time passing; (f) contrast/before-after.
2. Assign one move per relationship, max 4 moves in the piece: (a) container transform / morph of the shared element; (b) shared-axis push in the reading direction; (c) scale through a sub-frame (infinite zoom); (d) **hard cut** (or fade-through ≤ 8 frames); (e) dissolve; (f) split/wipe on the comparison axis (MDC, SOM).
3. Fix the parameters once per piece: duration (12–18 f @24 for pushes, 6–8 f for fades), one easing (`inOutQuint`-class for pushes), one direction convention.
4. For match/carrier cuts: put the cut at the fastest frame of the motion and keep the attention point at the same screen position across the cut (SOM).
5. Anything left over is a cut. Count: if more than ~1/3 of scene changes are non-cut transitions in a piece over 60 s, justify each.

### DP7 — Keyed, procedural or simulated?  (Q30, Q32)
| Need | Generator | Then |
|---|---|---|
| A performance, intention, a reaction, the hero | keyed (pose-to-pose) | polish spacing in the graph editor |
| Many similar agents following rules (swarm, rain of pages, data points) | procedural (seeded random + rules) | pick and promote 1–3 heroes to keyed |
| Chaotic physical detail (cloth, fire, collapse, splashes) | simulation | art-direct initial conditions, retime, cut to the best take |
| Exact repeatable machine motion | procedural/linear | add one imperfection only if it must feel built by hand |
(LAS straight-ahead vs pose-to-pose; KUM promotion; P10.)

### DP8 — A crowd/swarm with a hero  (Q31)  → full parameters in R2
1. Decide the *story* of the swarm in one line ("the books leave the shelf and form a path for the reader").
2. Choose 1 hero, 3–7 lieutenants, the rest flock. The hero is keyed; lieutenants are keyed loosely or offset copies of the hero; the flock is procedural.
3. Give the flock structure: a path (spline) or a field, density gradient (dense near the hero, sparse at edges), and the three boid rules (separation, alignment, cohesion — REY).
4. Vary per instance: start offset, speed, scale, rotation phase, flap/flutter frequency (see R2 ranges). Never the same value twice in a row.
5. Stage: the hero is the only element that changes direction on the story beat; the flock reacts 4–12 frames later (follow-through at group scale).
6. Check from a contact sheet that the hero is findable in every frame within 1 s.

### DP9 — Which style for which message?  (Q14)
| Message | Style | What it demands | Fails when |
|---|---|---|---|
| How a process/system works | flat/vector explainer (C1), schematic | persistent canvas, consistent shape vocabulary, one move per beat | decoration, scene swaps every line |
| The words *are* the message (quote, manifesto, hook) | kinetic type (C2) | type hierarchy, phrase-level timing to VO stress, reading holds | every word animated, letters scattered |
| Mood, brand, concept without literal objects | shape language / abstract (C3) | a defined shape grammar (round = soft, angular = tension), strong rhythm | random blobs, no grammar |
| Culture, history, opinion, editorial voice | collage / mixed media (C4) | real textures, hand-cut edges, stepped (on twos) motion, deliberate imperfection | clean vector motion on collage assets |
| A number or comparison must land | editorial/infographic (C5) | baseline first, one comparison per beat, labels at the data | 3D pies, count-ups everywhere |
| A feature works / a UI flow | UI/product motion (C6) | spatial model, container transforms, cursor-led attention | random spins, glass on glass |
| Depth for stills/photos | 2.5D parallax (C7) | 3–5 depth layers, matched lens motion, small amplitude | cardboard-cutout layers, big swings |
| Handmade warmth, character | cel / frame-by-frame (C8) | on twos, boiling line held still on holds, strong poses | tweened puppet with no arcs |
| Idents, brand reveals, transitions | liquid / morph (C9) | shapes that are the same idea, short (≤ 1–2 s) | morph used as filler between unrelated scenes |
[E4: assembled from LAS staging/appeal, MAY coherence, TV schematic, MDC patterns, KURZ; the table itself is a synthesis — treat cells as defaults.]

### DP10 — Stagger a group  (Q5)
1. **Order by meaning**, not by array index: reading order (right→left for Arabic layouts), from the cause outward, or from the hero outward.
2. **Offset:** 1–2 frames between parts of *one* object (overlap), 2–4 frames between siblings of a group of ≤ 8, compress to 1 frame or to groups-of-3 for > 12 items (LAS Wally B feet "one or two frames apart"; UX-in-Motion "offset & delay") [E4].
3. **Total cascade ≤ the hero move's duration;** a cascade longer than the move reads as a slow wave, not a gesture.
4. **Ease the delays:** distribute delays along an ease-out curve (first items close together, last items spread) or from the centre; add ±1 frame seeded jitter.
5. **Vary amplitude**: the first/hero item travels farthest; followers 70–90 %.
6. **One cascade per beat.**

### DP11 — What a premium piece has that a template does not  (Q15)
Run as a pass/fail list on the animatic; a template typically fails 5+.
1. A decided subject per beat and designed stillness (P1, P6) — templates move everything.
2. At least three distinct feels tied to mass/role (R1) — templates use one ease or one spring.
3. Motion designed in the boards: each panel states its change and hand-off (STY-01) — templates bolt motion on.
4. A transition grammar of ≤ 4 moves with meaning (TRN-02) — templates rotate presets.
5. Overlap, lead/follow and varied stagger (TIM-08, TIM-09, ACT-02) — templates use `i × delay` and twins.
6. Physical honesty where the audience knows physics (gravity, contact, paper) (WGT-02/03/08).
7. Palette, shapes and metaphors derived from the subject, none of T1–T20 (§5.2).
8. Restraint: effects (bounce, shake, glow, particles) spent once, on the hero (P12).

## 4. Rules

Format: `RULE <id> [MUST|DEFAULT]`. MUST = E4 or better; DEFAULT = tunable starting point. Frame counts are given as `@24 / @30`.

### 4.1 Timing and spacing (A1–A7)

RULE TIM-01 [MUST]: Derive timing from mass, force and meaning — never accept a tool's default duration.
  Cue: every element in a piece moves in the same number of frames (e.g. all 20 f or all 0.5 s); heavy and light things arrive the same way.
  Action: assign each moving thing a mass class (light / medium / heavy / air-driven / machine) and a meaning (hit, order, reveal, ponder); pick frames from R1 per class, then shift ±30 % for emotion (DP1 step 4).
  Why: "Two objects, identical in size and shape, can appear to be two vastly different weights by manipulating timing alone"; the same two head poses read as "hit by a tremendous force" with 0 inbetweens and "appraises, considering thoughtfully" with 9 (LAS citing T&J).
  Boundary: a deliberate system (UI kit, data ticker) may share one timing for consistency — that is a choice of "machine", not a default.
  Contrast: ✓ a heavy book lands in 8 f of fall + 2 f squash + 6 f settle while a loose page drifts for 2 s / ✗ book, page and title all ease in over 15 f.
  Check: Do at least two different mass classes in the shot have visibly different timing?
  Source: [E4·V1] LAS §2.2 (S1, Thomas & Johnston table); GAR (S2); M1 "scale duration to distance, velocity and surface change" (E2).

RULE TIM-02 [DEFAULT]: Judge a curve by its perceptual length (t90), not its nominal duration.
  Cue: arrivals "take forever to finish" or the next beat starts while the last element still creeps.
  Action: read t90 from R1: `outExpo (0.16,1,0.3,1)` reaches 90 % at 33 % of its duration, `outQuart` at 44 %, M3 standard `(0.2,0,0,1)` at 54 %, `(0.4,0,0.2,1)` at 63 %, AE "easy ease" `(0.33,0,0.67,1)` at 81 %. Set durations so t90 lands on the cue word; trim the creep tail or let the next move overlap it.
  Why: the eye registers the move as done near the end of the visible displacement; a long sub-pixel tail is invisible but still blocks timing decisions. APL makes the same split: "perceptual duration" vs "settling duration".
  Boundary: very large travels (full-frame pushes) show the tail; keep it there for weight.
  Contrast: ✓ 24 f `outExpo` scheduled so 90 % lands on the stressed syllable at f8 / ✗ 24 f `outExpo` started on the syllable, read by the viewer as an 8 f snap followed by drift during the next sentence.
  Check: Does each arrival reach ~90 % of its travel on (or within 2 frames of) its cue?
  Source: [T·V2·remotion4.0.549] bezier/spring measurements in this repo; [E2] APL.

RULE TIM-03 [MUST]: Ease asymmetrically — arrivals decelerate long, exits accelerate away, and exits are shorter.
  Cue: in and out moves are mirror images; things leave as slowly as they arrived.
  Action: arrivals: decelerate curve (`(0,0,0.2,1)` M1 / `(0.05,0.7,0.1,1)` M3 emphasized decelerate / spring ζ 0.8–1). Exits: accelerate (`(0.4,0,1,1)` M1 / `(0.3,0,0.8,0.15)` M3) and shorter (M1: enter 225 ms vs exit 195 ms ≈ 13 %; up to ~35 % for exits that never return — E5). On-screen moves A→B: short accel, long decel `(0.4,0,0.2,1)` or `(0.2,0,0,1)`.
  Why: "Elements leaving the screen require less attention" (M1); asymmetric acceleration/deceleration "feel more natural" (M1); exits that decelerate pull the eye back to what is leaving.
  Boundary: heavy objects start slowly (TIM-01, WGT-01) — their arrival curve has a real ease-in; camera moves use near-symmetric in/out (3D-06).
  Contrast: ✓ card arrives with emphasized-decelerate over 12 f, leaves with accelerate over 8 f / ✗ both use `ease-in-out` 15 f.
  Check: Are exits faster than entrances and accelerating out?
  Source: [E2·V2] M1 duration & easing; MDC motion tokens; [E4] LAS slow-in/slow-out.

RULE TIM-04 [MUST]: No linear spatial interpolation on anything with mass, except where constant velocity is the point.
  Cue: objects start and stop with a "click"; velocity jumps at keys; motion looks like a slideshow being dragged.
  Action: every spatial key that starts or ends a move gets an ease; allowed linear: continuous rotation (wheels, planets), crawls/tickers at constant speed, the middle of a long camera travel, machine/robot motion by design, mechanical stepping (stepped keys).
  Why: linear motion has "a sharp corner and a jump in velocity" (APL); real masses cannot change velocity instantly (LAS: "a heavy body is slower to accelerate and decelerate").
  Boundary: impacts *end* with near-linear (maximum) velocity into contact — that is an ease-in, not linear (WGT-03).
  Contrast: ✓ a turntable rotates linearly forever, the camera eases into and out of its orbit / ✗ an icon slides in linearly and stops dead.
  Check: Does any non-mechanical element start or stop at full speed?
  Source: [E4·V1] LAS §2.7; APL (E2); M1 (E2); Blender default is BEZIER + AUTO_CLAMPED (BLD), so linear only appears when someone chose it.

RULE TIM-05 [MUST]: Hold every new piece of information long enough to read: 0.5 s + 0.3 s per new word, ≥ 1 s per new graphic idea, measured from settle.
  Cue: text or diagram arrives and the next move starts immediately; viewers rewind.
  Action: compute `hold = max(1.0, 0.5 + 0.3 × words)` seconds after the element settles (t90 + settle); during the hold nothing else makes a primary move; ambient motion calms.
  Why: comfortable reading for on-screen text is 160–180 words/min (~0.33–0.375 s per word; BBC/Ofcom subtitling); LAS: "enough time (but no more)… If too little time is spent, the movement may be finished before the audience notices it."
  Boundary: text that duplicates the VO verbatim is already a redundancy problem (EXP-03); a single stressed word synced to VO needs ~0.5–0.8 s; Shorts/Reels hooks can compress to 0.25 s/word for 2–3 word punches if the VO carries the same word.
  Contrast: ✓ 6-word label settles at f12 and holds 2.3 s / ✗ 6-word label arrives and starts flying away 10 frames later.
  Check: For each text/graphic arrival, is the held time ≥ 0.5 + 0.3 × words seconds?
  Source: [E2·V2] BBC/Ofcom subtitle rate (via secondary summaries — verify original guideline); [E4] LAS §2.2; [T] `holdSeconds()` in tools/motion/motion-tokens.ts.

RULE TIM-06 [MUST]: Size anticipation to the speed and surprise of the action; a fast action needs a readable wind-up.
  Cue: a fast move (≤ 4 frames) happens with no preparation and the viewer misses it; or a slow move has a big wind-up that wastes time.
  Action: for a snap/zip action of 2–4 f, give 6–12 f @24 (8–15 @30) of anticipation moving 5–15 % of the travel in the opposite direction, plus a 2–3 f hold at the extreme; for slow actions, drop anticipation to ≤ 3 % or none. For heavy lifts, exaggerate the anticipation (dip lower, longer).
  Why: "If they are not properly prepared for a very fast action, they may miss it completely; the anticipation must be made larger or the action slower. In a slow action the anticipation is often minimized" — Wally B's zip-off is "only 3 or 4 frames long" but anticipated "long enough for the audience to know exactly what is coming" (LAS). Anticipation also directs attention to where the action will happen.
  Boundary: UI micro-interactions and reading text never wind up backwards (it reads as a glitch); use a brightness/scale "breath" instead.
  Contrast: ✓ book tilts back 4° over 8 f, holds 2 f, flies off in 3 f with stretch / ✗ book teleports off-frame in 3 f with no tell.
  Check: Is every action faster than ~6 frames preceded by a visible preparation in the opposite direction?
  Source: [E4·V1] LAS §2.3 (T&J); SAK (game feel: freeze/wind-up to emphasise); frame counts [E5].

RULE TIM-07 [MUST]: Budget overshoot by tone — brand/UI ≤ ~5 %, playful 5–15 %, cartoon 20–35 %; never bounce on text being read.
  Cue: every arrival wobbles; a serious subject bounces like a toy.
  Action: express overshoot as Apple "bounce" or damping ratio ζ: bounce 0 (ζ 1) for authority; 0.15 (≈ 0.6 % overshoot) "brisk"; 0.3 (≈ 4.5 %) "noticeably bouncy"; 0.4 (≈ 9 %) = upper limit for UI; ζ ≈ 0.34 (≈ 33 %) only for cartoon hero moments (Remotion configs in R1). Overshoot once on the hero, not on every sibling.
  Why: APL: 0.15 "doesn't feel very bouncy yet"; 0.3 "noticeable"; caution above 0.4 "too exaggerated for a UI element"; "when you're not sure, use… bounce 0." The measured overshoot per bounce value is in R1 (T).
  Boundary: impacts with physical rebound use rebound physics (WGT-03), not a spring wobble.
  Contrast: ✓ headline settles with bounce 0, only the logo mark lands with bounce 0.3 / ✗ headline, subhead, 6 icons and button all land with 16 % overshoot (Remotion default).
  Check: Is overshoot present on more than one element per beat, or on body text?
  Source: [E2·V2] APL; [T·remotion4.0.549] overshoot measurements.

RULE TIM-08 [MUST]: Stagger groups with varied, meaningful offsets — never constant index × N.
  Cue: list items/icons/words arrive at perfectly equal intervals like a metronome; or 40 items cascade for 3 s.
  Action: follow DP10: order by meaning; 1–2 f overlap within an object, 2–4 f between siblings (≤ 8), compress for > 12; distribute delays on an ease-out; ±1 f seeded jitter; leader travels farthest; whole cascade ≤ hero move duration.
  Why: parts of a moving thing "are not simultaneous: some part must initiate the move… This is called the lead"; Wally B's feet left "one or two frames apart… the action as a whole more interesting" (LAS); equal offsets are temporal "twins" (LAS §2.11). UX in Motion lists "offset & delay" as a core usability principle (relationships read through timing).
  Boundary: data visualisations where order = value can use strictly uniform stagger *if* the order encodes data (time series); call it out as intentional.
  Contrast: ✓ 5 cards: delays 0, 2, 3, 5, 6 f (eased), first card travels 100 %, last 80 % / ✗ delays 0, 4, 8, 12, 16 f, identical travel, identical spring.
  Check: Are sibling delays non-uniform and is total cascade ≤ the hero move duration?
  Source: [E4·V1] LAS §2.5, §2.11; Willenskomer "UX in Motion Manifesto" (S2); numbers [E5].

RULE TIM-09 [MUST]: Overlap consecutive actions — start the next before the previous fully settles.
  Cue: move, full stop, move, full stop: a slideshow cadence.
  Action: begin the next action when the current one reaches 70–90 % (t70–t90); let the settle tail of A run under the start of B; for a sequence of beats on one element, chain springs or retarget instead of restarting from rest.
  Why: "An action should never be brought to a complete stop before starting another action, and the second action should overlap the first. Overlapping maintains a continual flow" (LAS, quoting Disney's door-lock example). Retargeted springs keep velocity (APL).
  Boundary: a deliberate hold for reading (TIM-05) or a dramatic pause is a *designed* stop — the overlap rule applies to actions within one thought.
  Contrast: ✓ the arrow finishes pointing as the label already fades in / ✗ arrow arrives, 12 f of nothing, label arrives, 12 f of nothing.
  Check: Within one idea, does each action begin before the previous has fully settled?
  Source: [E4·V1] LAS §2.5; [E2] APL retargeting.

RULE TIM-10 [DEFAULT]: Lock accents to the VO's stressed words and to musical downbeats selectively — not to every beat.
  Cue: either motion ignores the soundtrack, or everything pulses on every beat like a visualizer.
  Action: mark VO stresses (word timestamps) and music downbeats; place *hero* hits on stressed words that carry the idea; place cuts/transitions on bar lines or phrase changes; leave at least one in two beats empty. Frames per beat = fps × 60 / BPM (e.g. 120 BPM @24 = 12 f).
  Why: temporal contiguity (MAY d = 1.31) requires the visual to coincide with its words; verbal signalling via vocal stress works (MAY); KURZ: "his voiceover provides the timing for the animation team." Hitting every beat removes contrast (P12).
  Boundary: music-video/lyric pieces may sync more densely by design.
  Contrast: ✓ the graph snaps up on "doubles"; the cut lands on the bar line after the sentence / ✗ 32 elements pulse on every kick drum under a narrated explanation.
  Check: Does each hero move coincide (±2 f) with the stressed word it illustrates, and are some beats left empty?
  Source: [E1] MAY temporal contiguity & verbal signalling; [E2] KURZ; [E5] "not every beat".

RULE TIM-11 [DEFAULT]: Step (on twos) handmade styles; keep camera moves, fast travel and motion-blurred elements on ones.
  Cue: collage/cel pieces look like smooth vector tweens; or a stepped character slides on a smooth camera so it jitters.
  Action: collage, paper cut-out, cel, stop-motion looks: hold each pose 2 frames (`Math.floor(frame/2)*2` in Remotion; Blender `Stepped` F-modifier, step 2); fast actions, camera moves, parallax and anything with motion blur stay on ones.
  Why: stepping reveals the drawing/poses and gives a handmade cadence; on a fast pan, stepping doubles the per-frame displacement and strobes (LAS §2.1 strobing mechanism).
  Boundary: never step text that is being read; never step camera while the subject is on ones unless the whole frame is stepped.
  Contrast: ✓ cut-paper bird flaps on twos while the camera glides on ones and the bird's position is on ones / ✗ entire collage shot is silky 60 fps-style interpolation.
  Check: Does the step rate match the style, and is any fast camera move stepped?
  Source: [E5·V1] Williams' "ones and twos" chapter (not read in full this cycle); LAS strobing mechanism [E4].

### 4.2 Weight and physics (B1–B5)

RULE WGT-01 [MUST]: Show mass through acceleration: heavy = slow to start and slow to change; light = instant start, quick to slow by drag.
  Cue: a "heavy" book and a "light" sheet share the same curve; the client says "no weight".
  Action: heavy start: ease-in ≥ 40 % of the move (`(0.6,0,0.25,1)` or longer anticipation), stop with a short hard decel or impact; light: ease-in ≤ 10 %, long decel/drift (`(0.05,0.7,0.1,1)` or spring ζ 0.8–1); giant scale → everything slower; tiny → quicker.
  Why: "It takes a large force to get a cannonball moving, but once moving, it tends to keep moving… The flick of a finger is enough to make a balloon accelerate quickly away… the friction of the air quickly slows it up"; scale: "a giant… moves more slowly" (LAS).
  Boundary: a heavy object *thrown by something strong* can start fast — show the thrower's effort (anticipation) instead.
  Contrast: ✓ the stack of books grinds into motion over 10 f, then thuds / ✗ the stack springs into place like a toast notification.
  Check: Does the heaviest object in the shot take visibly longer to get moving than the lightest?
  Source: [E4·V1] LAS §2.2; GAR.

RULE WGT-02 [MUST]: Time falls and arcs with gravity: spacing 1:3:5:7 from the apex, frames = fps × √(2h / 9.81).
  Cue: falling objects descend at constant speed or ease into the ground; arcs float; scale feels wrong (a 2 m drop takes 2 s).
  Action: choose a scene scale (1 unit = 1 m). Drop frames @24 / @30: 0.1 m 3 / 4, 0.3 m 6 / 7, 0.5 m 8 / 10, 1 m 11 / 14, 2 m 15 / 19, 5 m 24 / 30. Vertical spacing grows by odd numbers from the apex; horizontal spacing constant in flight; breakdown between apex and landing sits a quarter of the way down at half the time ("fourth down at half time").
  Why: constant force gives x = ½gt²; the "Odd Rule… is as mathematically precise as x = ½at²" (GAR). Wrong fall time is the fastest way to make CG look floaty or miniature.
  Boundary: stylised slow-motion is a deliberate time scale — slow everything equally, including secondary motion, or it reads as low gravity.
  Contrast: ✓ a book knocked off a 0.8 m desk hits the floor in ~10 f @24 / ✗ it takes 30 f and eases in, like a feather.
  Check: Is fall duration within ±20 % of fps × √(2h/9.81) for the scene scale?
  Source: [E1·V1] Newtonian mechanics; [E4] GAR "Odd Rule", "Fourth down at half time" (S2).

RULE WGT-03 [MUST]: Make contact a hard event: maximum velocity into contact, instant stop or squash, then a short settle.
  Cue: objects ease into the floor (slow-in at contact) and look like they are landing on a cushion; or they pass through the floor before landing.
  Action: at a contact key, the incoming tangent keeps full velocity (Blender: `handle_left_type='VECTOR'` or FREE handle aligned to the incoming slope; Remotion: `inCubic`/gravity into the contact frame); on contact 1–2 f compression; settle with 1 rebound ≤ 3–8 % of drop height (heavy) or 2 diminishing rebounds (light/rigid); then a flat key. Lock stationary sections with duplicate keys so the spline cannot dip below the floor.
  Why: in Luxo Jr. the auto spline made the base "move down under the surface of the floor just before and after the jump"; the fix was extra keys equal to the stationary values, "breaking the spline… This gave the desired feeling of weight" (LAS). Downbeats (impacts, foot plants) need a clear change of speed or they read weightless.
  Boundary: soft materials (cushion, jelly) do decelerate into contact — that is the material, show it with deformation.
  Contrast: ✓ book lands at full speed, compresses 3 % for 2 f, rocks 1° and settles in 6 f / ✗ book eases to the table over 15 f with an auto-clamped curve.
  Check: On the graph, is the velocity into each contact at its maximum (no flattening at the contact key)?
  Source: [E4·V1] LAS §2.7 (Luxo spline fix); [E2] BLD Keyframe handle types.

RULE WGT-04 [DEFAULT]: Squash and stretch with constant volume along the path — 0–5 % realistic, 5–15 % stylised, 20–40 % cartoon.
  Cue: rigid CG with zero deformation at high speed strobes; or squash that changes the object's volume (it inflates).
  Action: scale along the motion direction by s and across by 1/√s (3D) or 1/s (2D); peak stretch at max velocity, squash on contact for 1–2 f; orient the stretch axis to the velocity (rotate the object or a parent). When motion blur is off and per-frame displacement exceeds the object's own length, stretch until successive frames overlap.
  Why: "No matter how squashed or stretched… its volume remains constant"; "when scaling up in Z, the object should be scaled down in X and Y"; stretch relieves strobing when "the object does not overlap from frame to frame" (LAS).
  Boundary: realistic product/books/props: ≤ 3 % or replace with motion blur; never squash type or logos (brand integrity) — use scale only on non-text shapes.
  Contrast: ✓ a paper ball stretches 15 % on the throw, squashes 20 % on the wall / ✗ a corporate logo squashes 30 % on landing.
  Check: Is volume preserved, and is the deformation amount consistent with the style tier across the piece?
  Source: [E4·V1] LAS §2.1 (mechanism); percentage tiers [E5].

RULE WGT-05 [MUST]: Give loose parts drag and follow-through proportional to their weight and flexibility.
  Cue: covers, pages, ribbons, cables, labels move rigidly with the body and stop instantly.
  Action: secondary parts lag the driver by 1–4 f (light & stiff: 1 f, small amplitude; heavy & flexible: 3–6 f, larger amplitude, longer settle); they overshoot past the stop and settle over 6–20 f. In Remotion, drive the part with the driver's value delayed `d` frames and a softer spring (ζ 0.4–0.6); in Blender, a damped-track/spring bone or a NOISE-free delayed driver, or key it offset by `d` frames.
  Why: "The degree that the appendages drag behind and the time it takes for them to stop is directly proportional to their weight… the heavier they are the farther behind they drag." Wally B's antennae, steel stinger and water-balloon feet each had a different follow-through rate (LAS).
  Boundary: rigid single-piece objects have no follow-through of their own — give the *rotation* a slight overshoot instead.
  Contrast: ✓ book opens: cover leads, page block follows 2 f later, the bookmark ribbon swings for 15 f / ✗ book and ribbon move as one mesh.
  Check: Does every loose part keep moving after the main body stops, by an amount that matches its material?
  Source: [E4·V1] LAS §2.5, §2.10.

RULE WGT-06 [DEFAULT]: Counteract acceleration with soft parts: when the body accelerates up, soft parts go down; decelerating, they swing on.
  Cue: hair, cloth, page corners, ribbons move in the same direction as the body at the same time.
  Action: map soft-part offset to −(body acceleration) × k (Remotion: compute acceleration as the second difference of the driver value; Blender: driver reading the parent's frame-difference velocity) with a 1–3 f delay.
  Why: Williams' "counteraction" — "when a character accelerates up, the drapery or hair or soft bits go down"; effective weight rises when speeding up upward or slowing downward (GAR).
  Boundary: zero-gravity or underwater scenes change the rule — drag dominates, delays get longer.
  Contrast: ✓ book lifts fast, its loose pages sag for 3 f then flick up at the top / ✗ pages rise in lock-step with the cover.
  Check: Do soft parts lag opposite to the direction of acceleration?
  Source: [E4·V1] GAR (S2) citing Williams; LAS §2.5.

RULE WGT-07 [DEFAULT]: Noise is life only when small, slow, decorrelated and motivated; otherwise it is jitter.
  Cue: everything bobs/floats constantly "to feel alive"; noise frequency is so high it shimmers; all objects share the same phase.
  Action: amplitude ≤ 1–2 % of the object's size in position and ≤ 1–2° in rotation; period ≥ 1–3 s (Blender NOISE `scale` 30–90 frames, `strength` small, unique `phase` per object; Remotion `noise2D(seed, frame/80, i)`); fade noise down (`influence` / `blend_in`/`blend_out`) during reading holds and contacts; handheld camera 0.002–0.006 m position noise (tools/blender/studio_bpy.py `handheld`).
  Why: life in nature has a source (breath, air, hand tremor); uniform random motion with no source reads as a screensaver, and motion pulls attention away from the subject (P1, LAS staging).
  Boundary: things that are *supposed* to be nervous (alarm, glitch, fire) can use faster noise.
  Contrast: ✓ held book "breathes" 0.6 % scale with a 2.5 s period, others still / ✗ all 12 cards bob ±12 px at the same frequency forever.
  Check: Is any element moving with no physical or narrative source, or in sync with its neighbours?
  Source: [E5·V1] practitioner default; Blender NOISE parameters [E2] BLD; camera amplitudes [K] (repo tool comment, untested by measurement).

RULE WGT-08 [MUST]: Paper falls by gliding, pitching up, briefly rising at the turn, and gliding back — not by sliding down a sine wave.
  Cue: pages descend along a smooth zig-zag at constant speed with constant tilt, or spin like coins.
  Action: use the measured flutter trajectory: `x(t) = (V1/Ω)·sin(Ωt)`, `y(t) = −V2·t − (V3/2Ω)·cos(2Ωt)` (vertical term at **twice** the swing frequency ⇒ the sheet slows and lifts slightly at each end of the swing); tilt follows the glide direction (bank into the swing, pitch up approaching the turn, rotate fast through the cusp). Thicker/heavier cards tumble (continuous rotation with alternating long and short glides). See R3 for numbers.
  Why: in experiments plates "oscillate from side to side… with alternating gliding at low angle of attack and fast rotational motion at the turning points. The centre of mass elevates at the turning points, and the turning points are cusp-like" (APW); lift depends on rotation, not translation alone.
  Boundary: crumpled paper falls like a light ball (drag-limited, little glide); very small confetti is mostly tumble + random drift.
  Contrast: ✓ a page swings 1.5 widths left, rises 2 % at the turn, flips edge-on, glides back / ✗ a page slides down a perfect sine with a constant 20° tilt.
  Check: Does each falling sheet slow, lift slightly and rotate quickly at the ends of its swings?
  Source: [E1·V1] APW (JFM 2005); Cornell press summary (secondary).

RULE WGT-09 [DEFAULT]: Sell a big impact with a short freeze and a decaying shake — capped, and once per beat.
  Cue: impacts feel weak even with big particles; or every impact shakes the whole screen.
  Action: on the hero impact frame: hold both colliding elements 2–4 f @24 (3–5 @30); during the freeze, shake the struck element (or camera) ±1–2 % of frame width, decaying to zero across the freeze; then release into recoil/settle. Scale freeze length to importance but cap it (≤ 6 f @24). Add a lingering trace (dust, dent, crack) that persists — "permanence".
  Why: hitstop: "both parties momentarily freeze, emphasizing the power of impact"; vibration "starts large and shrinks by the end of the freeze"; a maximum that no attack exceeds (SAK). Nijman's "Art of Screenshake" adds hit pause, recoil and permanence as layered feedback.
  Boundary: never on explanatory diagrams or text; once per beat; corporate tone may use the freeze without the shake.
  Contrast: ✓ the final book slams onto the stack: 3 f freeze, decaying shake, a dust puff that lingers / ✗ every one of 20 books triggers a screen shake.
  Check: Is there at most one freeze/shake per beat, and does the shake decay to zero?
  Source: [E4·V1] SAK (S2), Nijman 2013 talk (S2, via recreation), Jonasson & Purho GDC Europe 2012 (S2, listing only); frame numbers [E5].

### 4.3 2D motion-design styles (C1–C9)

RULE STY-01 [MUST]: Design the motion idea into the style frame — what moves, from where, what transforms into what — before any animation.
  Cue: style frames are beautiful stills with no arrows, no "before/after", no notion of what changes; animators invent motion afterwards and default to fade/scale-pop.
  Action: each board states (a) the one change of the beat, (b) the element that carries the eye into the next board, (c) the start and end state. Kurzgesagt fixes "visual metaphors and an idea for each scene" in sketching before illustration; schematic drawings first.
  Why: motion that is not designed defaults to the tool's presets (fade, scale, bounce) = template look; TV: clear understanding "is a prerequisite to including only the information essential."
  Boundary: pure abstract loops/idents may be discovered in animation tests — still decide the shape grammar first.
  Contrast: ✓ board 4 shows the bar chart's tallest bar becoming the building in board 5 / ✗ boards 4 and 5 unrelated, "transition TBD".
  Check: Does every storyboard panel state its single change and its hand-off to the next panel?
  Source: [E4·V1] KURZ process page (S2); 3B1B "Always ask what picture or visual you could use"; TV §4.

RULE STY-02 [MUST]: Kinetic type animates phrases and stressed words, then lets the text sit still to be read.
  Cue: every word flies in from a different direction; letters scatter; text is still moving while the VO has moved on.
  Action: unit of animation = word or phrase (line for body text); animate in reading order; only the 1–2 stressed words per line get a distinct move (scale 1.0→1.08–1.15, weight/colour change, or a hold-then-snap); others arrive with one shared, quiet move; text fully at rest during its read hold (TIM-05); use custom curves, not presets.
  Why: signalling works when sparse (MAY); motion on everything removes hierarchy (P1); a 2024 study found elaborate custom bézier interpolation gave better information retention than simple presets for kinetic text (small sample — supporting only).
  Boundary: lyric videos/abstract type-as-image pieces may treat letters as shapes where reading is not the goal — not for Arabic (STY-03).
  Contrast: ✓ "NOT a cost. An *investment*." — first phrase settles, "investment" lands 6 f later with weight change / ✗ each of 5 words spins in, letters stagger 1 f, glow pulse.
  Check: Is every text element stationary during its reading window, and are ≤ 2 words per line given special motion?
  Source: [E4·V1] MAY signalling; LAS staging; [E5] Zagreb 2024 kinetic-type study; BBC read rate (TIM-05).

RULE STY-03 [MUST]: Animate Arabic by word or line, right-to-left, with intact shaping — never per letter, never by tracking/letter-spacing.
  Cue: Arabic letters appear one by one (joins break, wrong isolated forms flash); tracking animations stretch gaps between joined letters; reveal wipes go left→right.
  Action: split on spaces only; order reveals from the rightmost word; masks/wipes travel right→left; scale/rotate each word around its own baseline centre; never insert or animate kashida (tatweel) programmatically — use a font's designed stretch only in static compositions; set `dir="rtl"` and render a canary frame before the full render. Expressiveness comes from weight/size contrast between words, timing, and baseline-anchored moves.
  Why: Arabic letters change form by joining context; splitting a word into separate elements breaks the shaping engine's context (forms revert to isolated), and letter-spacing breaks the connected stroke.
  Boundary: a calligraphic "writing" animation that reveals strokes with a mask over an intact, pre-shaped word is allowed (stroke order follows the pen, right→left).
  Contrast: ✓ «المعرفة قوّة» — «المعرفة» slides in from the right with a soft mask, «قوّة» lands 8 f later heavier and larger / ✗ letters of «المعرفة» drop in one by one, shown disconnected.
  Check: In a canary frame mid-animation, are all Arabic words fully joined and does the reveal travel right-to-left?
  Source: [E4·V1] contextual-joining mechanism of Arabic shaping (Unicode/OpenType, E2-class) + repo hard rule (AGENTS.md); Framer "Shape-Safe Text Kit" note that per-letter animation "breaks Arabic" (E5). No S1 practitioner source found (§10).

RULE STY-04 [DEFAULT]: Make a number land: baseline first, one comparison per beat, count-up only when the change is the story, final value held.
  Cue: dashboards of animated numbers, pie charts spinning in, count-ups on every figure.
  Action: show the reference (axis, "before" bar, 100 % frame) first and still; animate only the new quantity growing *from the baseline* with a decelerate curve (reading the endpoint matters more than the start); count-ups: ≤ 1.5 s, decelerating so last digits are readable, then hold ≥ 1 s; label sits at the data (spatial contiguity).
  Why: spatial contiguity d = 0.82 (labels near the graphic); signalling (MAY); comparisons are read against a stable reference — moving references destroy the comparison (TV apprehension).
  Boundary: a ticker or live counter where continuous change is the message.
  Contrast: ✓ grey 2020 bar stands; the orange 2025 bar grows to 3× in 18 f, label "3×" at its top / ✗ both bars, axis and title animate at once with bounce.
  Check: Is the comparison reference static while the new value animates?
  Source: [E1] MAY spatial contiguity & signalling; TV apprehension [E1]; parameters [E5].

RULE STY-05 [MUST]: In UI/product motion, motion explains the spatial model — use container transform, shared axis or fade-through according to the relationship.
  Cue: screens swap with random slides, spins or glass zooms; the viewer loses where they are in the product.
  Action: element becomes the next screen ⇒ container transform (the card grows into the page); steps/hierarchy ⇒ shared-axis slide/scale in a consistent direction; unrelated destinations ⇒ fade-through; overlays ⇒ fade/scale from their origin. A cursor or finger leads attention 4–8 f before each state change.
  Why: MDC defines each pattern by the relationship between elements; consistent spatial direction reinforces navigation.
  Boundary: brand films about the product mood can break UI realism for 1–2 hero shots.
  Contrast: ✓ tapped card expands into the detail view / ✗ the detail view flies in rotating from the corner.
  Check: Can you name the relationship each UI transition expresses?
  Source: [E2·V2] MDC Motion.md transition patterns; M1.

RULE STY-06 [DEFAULT]: 2.5D parallax: 3–5 depth layers, layer speed ∝ 1/distance, small travel, and atmospheric separation — or don't parallax.
  Cue: a cut-out photo slides over a background like cardboard; edges of the cut-out visible; huge sweeps.
  Action: split the image into 3–5 depth planes (fg, subject, mid, bg, sky); move a *camera* (not the layers independently) by ≤ 5–10 % of frame width over 3–6 s; foreground moves most; add slight scale (push) and 2–5 % haze/desaturation on far layers; inpaint behind the subject.
  Why: parallax is read as depth only when speed differences match a single camera; independent layer motions break the illusion.
  Boundary: archival photos in serious documentary: a slow push without parallax is often more respectful.
  Contrast: ✓ 4 s dolly-in, fg leaves 8 %, bg 2 % / ✗ person slides left while the city slides right.
  Check: Are layer speeds monotonic with depth and driven by one camera move?
  Source: [E5·V1] practitioner default; geometry of motion parallax [E1 mechanism, K].

RULE STY-07 [MUST]: Use morph/liquid transitions only between shapes that are the same idea; keep them short.
  Cue: blobs and liquid wipes between every scene; morphs between unrelated objects (a coin morphs into a tree).
  Action: morph only when the source and target are conceptually one thing in two states (seed → tree, dot → map pin, card → page); ≤ 0.5–1.2 s; constrain vertex correspondences so the silhouette reads at the midpoint; otherwise cut.
  Why: a transform claims identity between two states (MDC container transform: one element becomes another); a morph between unrelated things asserts a false relationship (P11, GEN).
  Boundary: logo idents where the morph *is* the content.
  Contrast: ✓ the "1 %" text block morphs into a thin bar that then grows / ✗ a purple blob morphs into the next scene's background.
  Check: For each morph, are the start and end the same entity?
  Source: [E4·V1] MDC; SOM (morph "particularly prevalent in logo animations"); GEN.

### 4.4 Transitions and continuity (D1–D5)

RULE TRN-01 [MUST]: Default to the cut; every non-cut transition must express a nameable relationship.
  Cue: wipes, zooms, glitches and spins between every scene; "slideshow with transitions".
  Action: run DP6; anything whose relationship you cannot name becomes a hard cut (or a ≤ 8 f fade-through if the sound needs a breath).
  Why: SOM puts the hard cut first ("Simplicity is the ultimate sophistication"; for fast action and music); MDC uses fade-through precisely for "no strong relationship". Random transitions spend attention on the seam instead of the content (MAY coherence).
  Boundary: montage sequences may use dissolves for time passing (SOM).
  Contrast: ✓ 40 scene changes: 31 cuts, 6 shared-axis pushes, 3 container transforms / ✗ 40 scene changes, 40 different transitions.
  Check: Is every non-cut transition mapped to one of the piece's declared relationship types?
  Source: [E4·V2] SOM six essential transitions (S2); MDC (E2); MAY coherence (E1).

RULE TRN-02 [MUST]: Fix a transition grammar of 2–4 moves per piece with one duration, one easing and one direction convention.
  Cue: the same relationship (next step) is shown with a slide right in one place and a zoom in another.
  Action: write the grammar in the style bible: e.g. "next step = shared-axis push in the reading direction (LTR: new content enters from the right; RTL/Arabic: from the left — see §7), 14 f @24, `(0.83,0,0.17,1)`; zoom into detail = scale through sub-frame, 18 f; new chapter = cut to black 6 f; same object new state = container transform 12 f". Reuse exactly.
  Why: consistency lets the viewer learn the grammar (pre-training effect, MAY) and makes the transition itself carry meaning; MDC requires consistent axis for shared-axis patterns.
  Boundary: one deliberate break (the climax) can violate the grammar — once.
  Contrast: ✓ every "next step" in a 3-min explainer is the same 14 f push / ✗ each step uses whatever preset looked fun.
  Check: Does the same relationship always use the same move and timing?
  Source: [E4·V2] MDC (E2); SOM; MAY pre-training (E1).

RULE TRN-03 [MUST]: For match and carrier transitions, cut at the fastest frame and keep the attention point on the same screen position.
  Cue: match cuts feel like jumps; the eye has to search after the cut.
  Action: identify the attention point (centroid of the moving element) in the outgoing shot; place the incoming matching element within ~5 % of frame width of the same position, same direction of motion, similar scale; cut on the frame of peak velocity (motion masks the seam); carriers (an object flying across) keep velocity through the cut.
  Why: SOM's match-cut example cuts the logo shapes "at their fastest movement"; match cuts rely on "what humans believe to be a natural continuation of the movement, framing, and sound."
  Boundary: graphic matches on still images (shape-to-shape) can cut on a hold if the shapes overlap exactly.
  Contrast: ✓ a spinning coin cuts at max spin to a spinning planet at the same spot / ✗ the coin stops, then a planet appears elsewhere.
  Check: Does the attention point stay within ~5 % of frame width across each match cut?
  Source: [E4·V1] SOM match cuts & six transitions (S2), editing convention "cut on action"; the 5 % attention-point tolerance is [E5].

### 4.5 Explaining visually (E1–E6)

RULE EXP-01 [MUST]: One idea per beat, staged alone; segment the explanation with visible boundaries.
  Cue: a single shot introduces two or more new concepts; diagram elements arrive while the narration explains something else.
  Action: split the script so each beat = one new relation/element; dim or remove what is not part of the beat; insert segment boundaries (hold, reframe, chapter card) between ideas (DP3).
  Why: LAS: "only one idea be seen by the audience at a time… The animator is saying… 'Look at this, now look at this, and now look at this.'" MAY: segmenting d = 0.67 (7/7), coherence d = 0.86; boundary: strongest when material is complex and fast-paced — exactly the explainer case.
  Boundary: recap beats deliberately show everything at once — after each part was introduced alone.
  Contrast: ✓ beat 3 adds only the arrow "connects to"; everything else dimmed / ✗ beat 3 adds arrow, counter, new character and a background change.
  Check: Does each beat introduce exactly one new element or relation?
  Source: [E1·V1] MAY (segmenting, coherence); [E4] LAS §2.4 staging.

RULE EXP-02 [MUST]: The visual change lands on the word that names it — not a sentence before, not a sentence after.
  Cue: the animation shows the mechanism while the VO is still on the previous idea, or the diagram completes and then the VO explains it.
  Action: build from VO word timestamps; key the hero change so its t90 lands on the stressed word (±2 f); if the visual needs time to unfold, start it on the noun and finish by the end of the clause.
  Why: temporal contiguity d = 1.31 (8/8 tests) — the largest effect in Mayer's set; strongest in system-paced lessons (video).
  Boundary: a deliberate "show then tell" puzzle beat (viewer predicts) can lead by ≤ 1–2 s if the VO then confirms.
  Contrast: ✓ "…and each new book *connects* to all the others" — lines draw on "connects" / ✗ lines draw during the previous sentence about reading habits.
  Check: Is each hero visual change within ±2 frames of its referent word?
  Source: [E1·V1] MAY temporal contiguity; KURZ (VO drives animation timing).

RULE EXP-03 [MUST]: Don't put the narration on screen; use short labels placed at the thing.
  Cue: full sentences of the VO appear as titles; captions of the script inside the explainer frame (separate from accessibility captions).
  Action: on-screen text = labels (1–4 words), numbers, and terms the viewer must spell/remember; place labels next to the part they name; keep accessibility captions as a separate, optional layer.
  Why: redundancy (VO + identical on-screen text) gives no gain (d = 0.10) while spatial contiguity (labels near parts) gives d = 0.82 (MAY).
  Boundary: redundancy flips to helpful when text is short/reworded, the audience reads in a second language, the pace is slow, or there is no graphic (MAY) — e.g. Arabic VO with an English term label; sound-off social feeds need captions.
  Contrast: ✓ diagram with labels "input", "connection", "×2" / ✗ the sentence "Each new input connects to all previous inputs" typed out under the diagram while spoken.
  Check: Is any on-screen sentence a verbatim copy of the VO (outside the accessibility caption track)?
  Source: [E1·V1] MAY redundancy & spatial contiguity with boundary conditions.

RULE EXP-04 [MUST]: Signal sparingly: one cue per beat to the part that matters.
  Cue: highlights, arrows, glows and zooms on everything; or no cue at all on a complex diagram.
  Action: pick one cue per beat: isolate (dim others to ~30–40 %), colour shift of the active part, a pointer/arrow, or a camera push. Retire the cue when the beat ends.
  Why: visual signalling (arrows, flashing, spotlighting, pointing) d = 0.71; works most "when visual and verbal signals are used sparingly" and for complex material (MAY).
  Boundary: high-knowledge audiences need less signalling.
  Contrast: ✓ the one node being discussed turns accent colour; others grey / ✗ all nodes pulse, arrows wiggle, camera shakes.
  Check: Is there exactly one attention cue per beat?
  Source: [E1·V1] MAY signalling.

RULE EXP-05 [MUST]: Cut decoration that competes with the idea (particles, floating blobs, background loops, seductive details).
  Cue: ambient particles, rotating background shapes, gradient blobs, irrelevant icons around the diagram.
  Action: remove every moving element that is not part of the idea; if the frame feels empty, add *texture or composition*, not motion.
  Why: coherence d = 0.86 (18/19); strongest when the extraneous material is highly interesting (MAY). TV: schematic beats realistic.
  Boundary: brand films whose goal is mood, not learning.
  Contrast: ✓ diagram on a calm textured ground / ✗ diagram under drifting bokeh particles and a slowly rotating gradient.
  Check: Does any moving element exist that the narration never refers to and the idea doesn't need?
  Source: [E1·V1] MAY coherence; TV §4.

RULE EXP-06 [MUST]: Start concrete, then generalise; never open on the definition.
  Cue: the script opens with "X is defined as…" over abstract shapes.
  Action: open with one specific case (a person, a number, an object), animate the mechanism on it, then generalise by multiplying, abstracting to tokens, or graphing (DP4 step 8).
  Why: 3B1B: "Concrete before abstract"; "topic definitions should not be seen as a starting point, but an ending point"; VIC: understanding comes from moving between the concrete and the abstract levels.
  Boundary: expert audiences on a known topic may start one level up.
  Contrast: ✓ "Sara reads 20 pages a day…" then 100 Saras, then the curve / ✗ "Compounding is the process whereby…" over a glowing graph.
  Check: Does the first beat show a concrete instance before any general statement?
  Source: [E4·V1] 3B1B FAQ (S2); VIC (S2); Mayer pre-training (E1) as related mechanism.

RULE EXP-07 [MUST]: Choose metaphors by relational structure, not by looks — and keep one metaphor across beats.
  Cue: metaphors chosen because they look nice (rocket for growth, mountain for success, lightbulb for idea), swapped every few lines.
  Action: run DP5; reject metaphors failing "relation match" or "inference safety"; carry the winning metaphor through the sequence; when it must be dropped, show the hand-off explicitly.
  Why: analogy conveys "that a system of relations carries over"; soundness tracks structural overlap, not surface similarity (GEN); congruence between graphic structure and concept structure (TV).
  Boundary: a light visual joke can be off-metaphor if it doesn't carry the explanation.
  Contrast: ✓ knowledge as a network where each new node links to existing nodes (link count grows faster than node count) / ✗ knowledge as a staircase (implies linear, one-at-a-time growth — the wrong model).
  Check: Can you list which part of the metaphor stands for which part of the concept, and what relation is preserved?
  Source: [E1·V1] GEN (structure-mapping; read via review summaries); TV congruence.

RULE EXP-08 [MUST]: Build the explanation on a persistent canvas; transform existing elements instead of replacing scenes; introduce the vocabulary first.
  Cue: every sentence gets a new illustration; the viewer never sees how parts relate; terms used before shown.
  Action: establish elements once (named, isolated — pre-training), fix their positions and colours as vocabulary for the piece; each beat transforms or connects them; zoom/reframe instead of cutting away; return to the master view at segment ends.
  Why: pre-training d = 0.78 (names and characteristics of components first); TV: diagrams allow comparison and reinspection; continuity keeps relations visible.
  Boundary: chapters can open new canvases — once per chapter, with a clear segment boundary.
  Contrast: ✓ the same three nodes persist for 40 s and accumulate links / ✗ 12 unrelated illustrations in 40 s.
  Check: Do established elements keep position and colour across beats within a segment?
  Source: [E1·V1] MAY pre-training; TV §3.2; 3Blue1Brown practice [E4].

RULE EXP-09 [MUST]: Discrete processes in discrete steps; continuous change as continuous animation; schematic over realistic.
  Cue: a step-by-step procedure shown as one long smooth animation; or a continuous growth shown as a slideshow; photoreal rendering of a mechanism.
  Action: steps → each step a held state (arrows show the transition, numbered); continuous processes (growth, flow, rotation) → continuous motion slow enough to follow; simplify shapes to the parts that matter.
  Why: people conceive many events "as sequences of discrete steps… the natural way of conveying it is to portray it in discrete steps"; animations "should lean toward the schematic and away from the realistic"; must be "slow and clear enough" (TV).
  Boundary: emotional/brand beats can be realistic; the explanatory beats stay schematic.
  Contrast: ✓ "how a loan compounds" as 4 held yearly states with arrows, then a continuous curve for the 30-year view / ✗ a photoreal coin pile morphing continuously for 20 s.
  Check: Does the representation (stepped vs continuous) match how the process is conceived?
  Source: [E1·V1] TV §3–4.

RULE EXP-10 [DEFAULT]: Show the contrast case side by side to make the principle visible.
  Cue: the principle is shown only in its "right" version; the viewer can't see what difference it makes.
  Action: split frame or before/after on the same canvas with the same vocabulary; animate only the differing variable; align the two so differences line up (same axis, same scale).
  Why: structural alignment makes "alignable differences" stand out (GEN).
  Boundary: when the wrong version is a strawman nobody believes, skip it.
  Contrast: ✓ linear reader (staircase of 1 link per book) vs compounding reader (network) built in parallel, same pace / ✗ only the network shown.
  Check: Is the key variable the only thing differing between the two compared states?
  Source: [E4·V1] GEN alignable differences (S3 via review); TV.

RULE EXP-11 [MUST]: Explode a structure along its canonical axes, outermost-first, by the minimum distance that reveals the target — then collapse in reverse.
  Cue: disassembly views where blocks fly off in random directions, spin, or drift far away; the viewer can no longer reconstruct the whole.
  Action: (1) define the structure's canonical frame (for a pyramid: vertical axis + the four face normals); (2) group parts into a hierarchy (casing → core courses → chamber assemblies → passages); (3) separate higher-level groups first, then explode inside a group; (4) move each part only along unblocked canonical directions; (5) offset just enough that every part of interest is visible (compactness); (6) animate outermost → innermost, one hierarchy level per beat, collapse in the opposite order; (7) split containers with a plane through the centre and pull the halves apart along the shortest separating direction to expose what they contain.
  Why: illustrators "explode only along these canonical axes. Restricting the number of explosion directions makes it easier for the viewer to interpret how each part… has moved"; parts move "in unblocked directions"; offsets chosen for visibility; "minimize the distance parts are moved… to make it easier for the viewer to mentally reconstruct the model"; the system "expands parts in reverse topological order (i.e., outermost to innermost)… collapses parts in the opposite order"; containers are split "through the centre" with the plane that minimises separation (Li, Agrawala et al. SIGGRAPH 2008, distilled from technical-illustration corpora incl. Biesty).
  Boundary: a deliberately chaotic "it all falls apart" beat (destruction) is not an exploded view — label it as drama, not explanation.
  Contrast: ✓ casing lifts straight up 15 % of the height as one shell, then the core separates into horizontal tiers along the vertical axis, chamber block slides out along the north–south axis / ✗ 2.3 million stones fly radially outward and tumble.
  Check: Does every part move along one of ≤ 3 canonical directions, by a compact offset, in outer-to-inner order?
  Source: [E4·V1] Li, Agrawala, Curless & Salesin 2008 "Automated generation of interactive 3D exploded view diagrams" (S2/S3, conventions distilled from illustration corpus); Agrawala et al. 2003 assembly-instructions work (cited therein); TV (apprehension).

RULE EXP-12 [MUST]: Enter an interior with a cut that keeps context — window, wedge or inset cut, or ghosted shell — not by flying blind through a narrow hole.
  Cue: the camera "enters" a building by flying into a dark tunnel; the viewer loses where the interior sits inside the whole; or the outer shell vanishes entirely.
  Action: (1) choose a viewpoint that centres the target and minimises occluders (illustrators' viewpoint convention); (2) cut a window in the enclosing shell (edges following the surface, a jagged edge if technical), or a wedge for radially symmetric forms; (3) inset deeper layers progressively so occluding layers form terraces; (4) keep 40–70 % of the exterior silhouette visible as context (or ghost it at ~15–30 % opacity with edges); (5) only then push the camera in along the passage axis; (6) darken a thin band along cut edges (edge shadow) to separate cut surface from interior.
  Why: cuts "should respect the geometry of the parts being cut"; viewpoint "centers the target parts… minimizes the number of occluding structures… leaving more of the surrounding structures intact for context"; insetting "organiz[es] the structures into a series of terraces that accentuate the layering"; edge shadows "pull the near surface closer… while pushing back the far surface" (Li et al. SIGGRAPH 2007 cutaways, distilled from anatomy atlases, technical manuals and Biesty).
  Boundary: an emotional POV "walk-through" beat (torchlight in the passage) after the viewer already knows where they are — establish with the cutaway first, then go POV.
  Contrast: ✓ wide aerial → a wedge is cut from the north face, the Grand Gallery and King's Chamber glow inside the remaining silhouette → push in along the gallery axis / ✗ camera dives into the entrance hole and the next 20 s are corridors with no map.
  Check: At the moment the interior is first shown, can the viewer still see where it sits within the whole exterior?
  Source: [E4·V1] Li, Ritter, Agrawala, Curless & Salesin 2007 "Interactive cutaway illustrations of complex 3D models" (S2/S3); Feiner & Seligmann 1992 ghosting (cited, not read).

RULE EXP-13 [DEFAULT — editorial requirement, see §10]: Encode certainty in the rendering: photoreal only for what is established; stylised/transparent/flagged for hypotheses.
  Cue: a documentary reconstruction renders contested elements (construction ramps, unexplored voids, original appearance) with the same photoreal confidence as measured facts.
  Action: define a 3-level legend in the style bible — measured/established (full material), reconstructed with good evidence (material at reduced saturation or clay), hypothesis (wireframe/ghost/dashed outline, distinct accent colour) — and keep it constant; the VO marks hypotheses verbally at the same time (temporal contiguity); optionally show the model's genesis (build-up from survey data) once to establish credibility.
  Why: viewers read 3D reconstructions as more truthful than drawings; heritage-visualisation practice reserves "photo-realistic renders" for "completely credible data/contexts" and uses "clay render, NPR, transparency" or colour scales tied to source credibility (Internet Archaeology 72; London Charter tradition).
  Boundary: purely fictional/dramatised segments must still be framed as such (title card or style shift).
  Contrast: ✓ known chambers rendered in limestone/granite materials; a hypothesised internal ramp shown as a translucent amber ghost with "one theory" in VO / ✗ the ramp rendered as photoreal fact.
  Check: Is every hypothetical element visually distinguishable from established ones by a consistent legend?
  Source: [E5·V2] Internet Archaeology issue 72 case study (S2, design framework, untested); thesis note on perceived truthfulness (S3, via summary) — evidence is E5, so this is a DEFAULT by the protocol; the director may promote it to a project MUST on editorial (documentary-ethics) grounds.

### 4.6 Character and object acting (F1–F5)

RULE ACT-01 [MUST]: Thought precedes action: the leading part (eyes, face side, front edge) moves first, then the body.
  Cue: objects travel without ever "looking" where they go; characters turn as a rigid block.
  Action: lead with the sense organ or front edge 3–8 f before the main travel (eyes → head → torso; for a book: the spine/cover tilts toward the target, then the body travels); the rest follows in overlap (TIM-08).
  Why: "the eyes will usually lead the head in an action"; "most large body actions start in the hips… the wrist will lead the fingers" (LAS) — the lead reveals intention.
  Boundary: reflex actions (being hit) start at the point of impact, not the eyes.
  Contrast: ✓ the hero book tilts toward the reader for 6 f, pauses 2 f, then glides / ✗ the book translates sideways without rotating.
  Check: Does the leading part change before the body moves on each intentional action?
  Source: [E4·V1] LAS §2.5.

RULE ACT-02 [MUST]: No twins — never let two limbs, two sides or two sibling objects do identical motion.
  Cue: mirrored poses, both arms raised equally, two books flipping in perfect sync, a row of icons rotating identically.
  Action: vary timing (1–3 f), amplitude (10–30 %), angle and order between paired parts and siblings; add asymmetry to holds as well.
  Why: twins give a "stiff, wooden, unappealing quality… If each part… varies in some way from its corresponding part, the character will look more natural" (LAS).
  Boundary: synchronised motion is a deliberate effect (marching, machinery, choreography) — use it as a statement, not by accident.
  Contrast: ✓ two hands open a book: left leads by 2 f, right opens 15° wider / ✗ both covers swing open in perfect mirror.
  Check: Are any two comparable parts moving identically at the same time without a reason?
  Source: [E4·V1] LAS §2.11.

RULE ACT-03 [MUST]: Use moving holds: after a pose is reached, keep a slow drift into the final position instead of freezing.
  Cue: in CG the character/object hits its pose and becomes a still image (dead hold); or drifts so much it looks floaty.
  Action: reach ~97–98 % of the pose on the key, then drift the last 2–3 % over 8–24 f with an ease-out (or settle from a 2–5 % overshoot); keep eyes/small parts alive; for 2D objects add a 0.5–1 % scale or 0.5° rotation drift. Lock the drift so the silhouette doesn't change.
  Why: CG is on ones by default and a perfect freeze reads dead; Animation Mentor's moving-hold guidance: avoid both "too floaty a CG feel" and freezing, ease into the hold, "overshoot is your friend"; LAS: actions "very rarely come to a sudden and complete stop."
  Boundary: graphic design holds of text/diagrams for reading stay perfectly still (TIM-05).
  Contrast: ✓ the hero book lands, rocks 1°, then drifts 1 % over 16 f / ✗ the book snaps to its pose and is frozen for 3 s.
  Check: Do character/object holds longer than ~12 f contain a small, slowing drift?
  Source: [E4·V1] LAS §2.5; Animation Mentor (S. Kelly) moving-hold article (S2, read via summary — page refused fetch).

RULE ACT-04 [DEFAULT]: Give a prop a body and a want: material decides physics, want decides timing.
  Cue: books, pages, coins behave like generic sprites; no difference between the hero prop and others.
  Action: write a one-line spec per hero prop: material (hardcover = stiff, heavy covers; paperback = flexible; page = air-driven), want ("wants to be opened", "is reluctant"), and attitude expressed by lead-direction and the LAS timing scale (eager = fewer frames + overshoot; reluctant = long anticipation, slow start, early stop). Only the hero gets a want; extras get physics only.
  Why: emotion "can be defined more by its movement than by its appearance… the varying speed of those movements indicates whether the character is lethargic, excited, nervous or relaxed" (LAS).
  Boundary: product shots where anthropomorphism would cheapen the brand.
  Contrast: ✓ the old book hesitates (tilts, stops, tilts again) before joining the network / ✗ all books fly in like icons.
  Check: Does the hero prop's timing communicate an attitude that differs from the extras?
  Source: [E4·V1] LAS §2.2, §2.11; [E5] spec format.

RULE ACT-05 [MUST]: Change expression or state before or after a big move — never in the middle of it.
  Cue: a colour change, label swap or facial change happens during a fast travel and nobody sees it.
  Action: schedule state changes in holds: change → hold ≥ 6–8 f → move, or move → settle → change.
  Why: "A change in the middle of a major move will go unnoticed, and value intended will be lost. It must also be staged to be obvious, though secondary" (LAS).
  Boundary: a morph that *is* the move (container transform) changes state during motion by design.
  Contrast: ✓ the node turns green, holds 8 f, then flies to its slot / ✗ the node turns green mid-flight.
  Check: Do state changes occur during holds rather than during fast moves?
  Source: [E4·V1] LAS §2.10.

RULE ACT-06 [MUST]: Stage actions in silhouette/profile and pick pose-to-pose for clarity, straight-ahead/procedural for chaos.
  Cue: important actions happen in front of the body/object (lost in silhouette); explainers animated straight-ahead drift off model.
  Action: turn the action to the side so its shape reads in silhouette; plan key poses for every acting/explainer beat (pose-to-pose), reserve straight-ahead/simulation for fire, water, debris, swarms.
  Why: "it is always better to show an action in silhouette"; Andre scratches his *side*, not his stomach (LAS). Straight-ahead suits "wild, scrambling actions where spontaneity" matters (LAS).
  Boundary: first-person/POV shots.
  Contrast: ✓ the hand turning the page seen from the side / ✗ the page turn hidden behind the hand, facing camera.
  Check: Would the key action read as a black silhouette?
  Source: [E4·V1] LAS §2.4, §2.6.

### 4.7 3D animation feel (G1–G6)

RULE 3D-01 [MUST]: Read and shape the graph editor; never ship the default auto-clamped ease on every key.
  Cue: every key in Blender eases in and out identically (Blender's defaults are BEZIER interpolation + AUTO_CLAMPED handles); objects "float" between poses; impacts are soft.
  Action: per key decide: departure (ease-out from rest), passing (no flattening — auto/aligned), contact (VECTOR or FREE handle continuing the incoming slope), hold (two keys of identical value, flat handles). Apply CSS-equivalent curves with `tools/motion/bezier_to_blender.py` (`apply_css_bezier`). Inspect the velocity (slope) — no flat spots where the object should be fast.
  Why: the default makes every segment a symmetric slow-in/slow-out (TIM-03, TIM-04 violated everywhere); LAS: splines "overshooting at extremes… the value will shoot in the wrong direction" — the fix is explicit keys/broken tangents.
  Boundary: gentle camera drifts and breathing loops can stay on auto-clamped.
  Contrast: ✓ the book's Z curve: steep line into the table key with a broken tangent, then a small bump and flat / ✗ a smooth S-curve into the table.
  Check: Does each contact/impact key have a non-flat incoming tangent, and each hold two identical flat keys?
  Source: [E4·V1] LAS §2.7; [E2·V2] BLD `PreferencesEdit.keyframe_new_interpolation_type='BEZIER'`, `keyframe_new_handle_type='AUTO_CLAMPED'`.

RULE 3D-02 [MUST]: Keep fast arcs arced — key the path (breakdowns or a curve path) separately from the timing.
  Cue: fast moves cut straight lines between keys; arcs flatten as speed increases.
  Action: add breakdown keys at the arc's top (location on the arc, not the midpoint of the line) or drive position along a curve (`Follow Path` constraint / Remotion: evaluate a quadratic/cubic bézier path at `t = ease(progress)`), and time the progress separately with the feel curve.
  Why: in spline keyframing "when the action is fast, the arc flattens out… Straight inbetweens can completely kill the essence of an action"; "the spline that defines the path of action should be separate from the spline that defines the timing" (LAS).
  Boundary: mechanical straight-line moves (pistons, sliders).
  Contrast: ✓ a book thrown from shelf to table follows a parabola with odd-rule vertical spacing / ✗ it travels on a straight diagonal.
  Check: Do organic moves trace arcs (check with motion-path display / onion skin)?
  Source: [E4·V1] LAS §2.8.

RULE 3D-03 [MUST]: Choose keyed vs procedural vs simulated per element (DP7), then art-direct and promote heroes.
  Cue: everything simulated (physics bodies tumbling arbitrarily) or everything procedural (uniform math); no element has a performance.
  Action: keyed for the hero and any acting beat; procedural (seeded) for many agents; simulation for chaotic detail — then retime (Time Remap / NLA scale), pick the best seed, and promote 1–3 agents to hand-keyed.
  Why: production crowd pipelines combine "art-directed, simulated, and procedural approaches" and let characters be "promoted" to Animation (KUM).
  Boundary: a pure abstract simulation piece where the simulation is the art.
  Contrast: ✓ rigid-body books cascade off a shelf (sim), the hero book is keyed to fly out of the chaos toward camera / ✗ 400 books ragdoll with no focus.
  Check: Is there at least one keyed, directed element in every simulated/procedural shot?
  Source: [E4·V1] KUM (S2); LAS straight-ahead vs pose-to-pose (S1).

RULE 3D-04 [MUST]: A swarm needs structure (path, flock rules, density gradient), per-instance variation, and a hero.
  Cue: 400 objects move at the same speed, scale, rotation rate and phase ("uniform particle system"); the eye has nowhere to land.
  Action: R2 — path or field; separation/alignment/cohesion; per-instance seeded variation of start offset (0–40 f), speed (±15–25 %), scale (±10–20 % with a few outliers), rotation/flutter rate (±30 %), phase (random); density highest near the hero; the hero keyed with its own arc and timing; lieutenants offset copies.
  Why: flocking arises from local rules (REY); production crowds randomise "character type… cycle index, frame offset, speed" per agent (Golaem/Playmobil case); identical agents are "twins" at scale (LAS); P1 needs a subject.
  Boundary: deliberately uniform formations (marching, data grids) as a statement of order — usually *before* breaking it.
  Contrast: ✓ books stream like a murmuration along an S-path, one red-spined book breaks out and turns to camera / ✗ a grid of books all spin at 90°/s toward camera.
  Check: From a contact sheet, is the hero findable within 1 s in every frame, and do no two neighbours share timing?
  Source: [E4·V1] REY (S1/S3); LAS twins; KUM; Golaem Playmobil case (S2 vendor, via search summary).

RULE 3D-05 [MUST]: Set motion blur deliberately: 180° (Blender shutter 0.5 frame) by default; 45–90° for crisp/staccato; off or stretched for graphic clarity.
  Cue: CG renders with no motion blur strobe on fast moves; or a heavy 360° blur smears text and UI.
  Action: Blender `scene.render.use_motion_blur=True`, `motion_blur_shutter=0.5` (= 180°, the default value); action/impact sequences 0.25 (90°) or 0.125 (45°) for a hard, staccato look; Remotion: `@remotion/motion-blur` `<CameraMotionBlur shutterAngle={180} samples={10}>` for fast moves only (component and props verified present in 4.0.549); text/UI: no blur, or stretch (WGT-04) to avoid strobing.
  Why: 180° is the cinema convention audiences read as natural; narrower angles give "less blur and a staccato quality"; without blur, fast objects strobe when positions do not overlap frame to frame (LAS).
  Boundary: stepped (on twos) styles normally use no blur.
  Contrast: ✓ flying books at 180° blur, title card crisp / ✗ title card smeared by global 360° blur.
  Check: Does the shutter setting match the intended feel, and is reading text free of motion blur?
  Source: [E4·V1] film convention (RED shutter-angle tutorial and others, S2); [E2] BLD `RenderSettings.motion_blur_shutter` default 0.5; LAS strobing.

RULE 3D-06 [DEFAULT]: Move the camera like an operated object: ease into and out of moves, move camera OR subject per beat, add only operator-scale noise.
  Cue: camera glides linearly; or it orbits while the subject also performs (two primary moves); or robotic perfect smoothness.
  Action: camera moves get near-symmetric slow-in/out over ≥ 1–2 s (`(0.45,0.05,0.25,1)` soft or spring mass 2 / stiffness 60 / damping 22, t90 18/22 f); on the subject's big action, hold or slow the camera; let the camera *react* 3–8 f after the subject (follow-through); handheld noise 0.002–0.006 m.
  Why: a camera has mass and an operator; P1 (one primary move); camera lagging the subject reads as "following".
  Boundary: impact shake (WGT-09) and deliberate locked-off shots.
  Contrast: ✓ subject lands, camera finishes its push 6 f later and settles / ✗ camera and subject both swing at once.
  Check: Is the camera move timed so it doesn't compete with the subject's primary action?
  Source: [E5·V1] practitioner default; LAS staging (E4) for "one idea at a time"; camera noise amplitudes [K].

RULE 3D-07 [MUST]: Kill floatiness: correct gravity timing for the scene scale, hard contacts, no symmetric eases on falls, and settles that stop.
  Cue: the client says "mechanical" or "floaty": objects hang at apexes, ease into the floor, and keep micro-drifting.
  Action: check every fall against WGT-02; every contact against WGT-03; every apex: hang time comes from the odd-rule spacing (dense near apex), not from an added hold; settles end on a flat key within 6–12 f.
  Why: floaty CG = slow-in at contacts + wrong gravity + undirected drift (LAS spline overshoot; GAR odd rule; Animation Mentor: avoid "too floaty a CG feel").
  Boundary: underwater/space/dream sequences — then make *all* motion consistent with that medium.
  Contrast: ✓ book flips off the shelf, apex 3 f dense, falls 1 m in 11 f @24, thud / ✗ book drifts down for 40 f.
  Check: Do falls, apexes and contacts match the scene's gravity scale?
  Source: [E4·V1] LAS; GAR; Animation Mentor (S2).

### 4.8 Translating craft into code (H1–H3)

RULE COD-01 [MUST]: Never call Remotion `spring()` without an explicit config — the default bounces 16 %.
  Cue: `spring({frame, fps})` with no config anywhere in the codebase; everything wobbles.
  Action: always pass a named feel from R1 (or `tools/remotion-kit/src/lib/tokens.ts`); default to ζ ≥ 0.8 for anything that isn't a cartoon hero.
  Why: Remotion's default config is mass 1, stiffness 100, damping 10 ⇒ ζ = 0.5 ⇒ 16.2 % overshoot, settle 23 f @24 / 28 f @30 (measured) — the "pop" look the client rejected.
  Boundary: none for production; prototypes only.
  Contrast: ✓ `spring({frame, fps, config: FEEL.snappy})` / ✗ `spring({frame, fps})`.
  Check: Does any `spring(` call lack a `config`?
  Source: [T·V2·remotion4.0.549] measured with `measureSpring`; [E2] REM spring docs (defaults).

RULE COD-02 [MUST]: Use springs for arrivals; use bezier `interpolate` when the move needs a real ease-in, an exact end frame, or a Blender twin.
  Cue: heavy objects start too eagerly; a spring finishes "around" the VO word; the Blender version of a shot doesn't match the Remotion version.
  Action: spring (released from rest) → arrivals, settles, retargets; `interpolate(frame,[a,b],[v0,v1],{easing: Easing.bezier(...), extrapolateLeft:'clamp', extrapolateRight:'clamp'})` → heavy starts, exits, falls, beats locked to words, anything that must match Blender (same bezier via `bezier_to_blender.py`). Opacity: bezier, never an underdamped spring (it overshoots past 1 / creeps).
  Why: a spring released from rest has its maximum acceleration at t = 0 — it cannot ease in; APL: springs keep velocity continuity under interruption, curves cannot carry initial velocity.
  Boundary: `spring({durationInFrames})` stretches the spring to an exact length (REM) — acceptable for exact end frames on arrivals.
  Contrast: ✓ heavy book push: `Easing.bezier(0.6,0,0.25,1)` over 18 f; label arrival: spring snappy / ✗ heavy push: spring default.
  Check: Is every heavy start / exit animated with a curve that has a non-zero ease-in?
  Source: [E2·V2] APL; REM; [E1] spring dynamics (mechanism).

RULE COD-03 [DEFAULT]: Specify feels as (duration, bounce) and convert: mass 1, stiffness = (2π/d)², damping = 4π(1−b)/d.
  Cue: designers argue about "stiffness 180 vs 200"; nobody can predict a spring's look.
  Action: pick perceptual duration d (s) and bounce b (0–0.4 UI, ≤ 0.7 cartoon); convert with `fromDurationBounce(d, b)` in `tools/motion/motion-tokens.ts` (ζ = 1 − b). Measured: d 0.5, b 0 ⇒ {1, 157.9, 25.1}: t90 8/10 f, settle 15/18 f; d 0.5, b 0.3 ⇒ {1, 157.9, 17.6}: 4.5 % overshoot; d 0.5, b 0.4 ⇒ 9.1 %.
  Why: APL's model exposes exactly two perceptual knobs (duration for pace, bounce for character); damping ratio ζ = c / (2√(km)) sets overshoot = exp(−πζ/√(1−ζ²)).
  Boundary: Remotion's overdamped branch (ζ ≫ 1, e.g. `{damping: 200}`) does not follow textbook physics (settles 18/23 f) — measure, don't predict.
  Contrast: ✓ "snappy = d 0.35, b 0" in the style bible / ✗ "make it a bit springier".
  Check: Is every spring in the project defined from a named (d, b) or a named feel?
  Source: [E2·V2] APL (parameters; the transcript's damping formula is garbled, the conversion here is the standard damped-oscillator relation); [T] measurements.

RULE COD-04 [MUST]: Randomise per instance with seeded functions so every render is identical.
  Cue: `Math.random()` in a component; Blender scripts using `random()` without a seed; swarm shots differ between preview and final.
  Action: Remotion: `random(`book-${i}-speed`)` and `noise2D(seed, x, y)` from `@remotion/noise`; Blender: `rng = random.Random(seed + i)`, unique `FModifierNoise.phase` per object; store seeds in the shot spec.
  Why: Remotion renders frames in parallel across processes; non-seeded randomness changes per frame/process and causes flicker; reproducibility is needed for review notes.
  Boundary: none.
  Contrast: ✓ `const speed = 1 + 0.2*(random('b'+i)-0.5)` / ✗ `Math.random()` inside render.
  Check: Does any render path call an unseeded random function?
  Source: [E2·V2] REM `random()` and `@remotion/noise` APIs (present in remotion 4.0.549 — verified exports locally) [T].

RULE COD-05 [MUST]: In Blender 5, reach F-curves through the action's channelbag and set interpolation, easing and handles explicitly.
  Cue: scripts use `action.fcurves` (removed in 5.0) and silently fail, or leave defaults.
  Action: use `tools/motion/bezier_to_blender.fcurves_of(obj)` (layers → strips → `channelbag(slot).fcurves`); per keyframe set `interpolation` ('BEZIER','LINEAR','CONSTANT', or 'SINE'…'BACK','ELASTIC','BOUNCE'), `easing` ('AUTO','EASE_IN','EASE_OUT','EASE_IN_OUT'), `back` (overshoot amount for BACK), `amplitude`/`period` (ELASTIC), and `handle_left_type/handle_right_type` ('FREE','ALIGNED','VECTOR','AUTO','AUTO_CLAMPED'). Noise: `fc.modifiers.new('NOISE')` with `scale` (time scale, frames), `strength`, `phase` (seed), `depth`, and `use_restricted_range` + `blend_in/blend_out` to fade it around holds. Stepping: `modifiers.new('STEPPED')`.
  Why: Blender 5.0 removed `Action.fcurves`/`groups`/`id_root`; layered/slotted actions are the only model (BLD change log).
  Boundary: Blender ≤ 4.3 uses the legacy path (the helper falls back).
  Contrast: ✓ `for fc in fcurves_of(book): fc.keyframe_points[-1].handle_left_type='VECTOR'` / ✗ `book.animation_data.action.fcurves[0]` → AttributeError in 5.x.
  Check: Does the script run on Blender 5.x without touching `action.fcurves`?
  Source: [E2·V2·2026-12] BLD 5.0 API (Keyframe, FModifierNoise, change log); [T] tools/motion/bezier_to_blender.py self-test (bpy 5.3.1, per its header).

## 5. Anti-patterns and the AI-tell catalogue

### 5.1 Anti-patterns (craft failures)

ANTI AP-01: Linear interpolation on things with mass.
  Symptom: elements start and stop at full speed; corners in the speed graph; "PowerPoint" feel.
  Cause: tool default (linear tweens in many code libraries, `interpolate()` without `easing`), or keys added without tangent edits.
  Fix: TIM-04; every `interpolate` on position/scale/rotation gets an `easing`; Blender: explicit interpolation per key.
  Check: Does any `interpolate(` on a spatial property lack an `easing`?  Source: [E4] LAS, APL, M1.

ANTI AP-02: Everything eases the same way (the "easy-ease everywhere" look).
  Symptom: every move is a symmetric S-curve of the same length; arrivals and exits identical; the whole piece has one tempo.
  Cause: AE Easy Ease `(0.33,0,0.67,1)` / Blender AUTO_CLAMPED default / one global `ease` token reused.
  Fix: TIM-01, TIM-03; at least three feels per piece (arrive, exit, heavy/hero); asymmetric curves.
  Check: Are entrance and exit curves different and do mass classes differ?  Source: [E4] M1, LAS; BLD defaults [E2].

ANTI AP-03: Everything moves at once.
  Symptom: on a beat, 5–20 elements start on the same frame; the eye can't pick a subject.
  Cause: one `Sequence from={x}` for a whole group; no hierarchy decided.
  Fix: P1, EXP-01, TIM-08: one hero, staggered supporters, still background.
  Check: How many elements start a primary move within the same 3-frame window? (≤ 1 hero + a staggered group)  Source: [E4] LAS staging; [E1] MAY.

ANTI AP-04: Uniform stagger (metronome cascade).
  Symptom: `delay = i * 4` — perfectly even ripple, identical motion per item.
  Cause: index-based loop.
  Fix: TIM-08 / DP10 (meaningful order, eased delays, jitter, amplitude falloff).
  Check: Are sibling delays non-uniform?  Source: [E4] LAS twins/overlap.

ANTI AP-05: Bounce on everything ("scale-pop").
  Symptom: every icon/card/word scales 0→1 with an overshoot (often `outBack` or Remotion's default spring), several per second.
  Cause: `spring()` without config (16 % overshoot, COD-01), `outBack` used as a universal entrance, templates.
  Fix: TIM-07 overshoot budget; entrances by *position/mask/reveal* rather than scale-from-zero; scale-from-zero only for things that genuinely grow (a seed, a dot); bounce once per beat on the hero at most.
  Check: More than one overshooting element per beat? Any text overshooting?  Source: [E2] APL; [T] Remotion defaults.

ANTI AP-06: No anticipation and no settle (dead starts, dead stops).
  Symptom: objects teleport into motion and freeze on arrival.
  Fix: TIM-06, ACT-03, WGT-03.  Check: Do fast actions have a tell and do holds drift/settle?  Source: [E4] LAS.

ANTI AP-07: Constant floating/bobbing "to feel alive".
  Symptom: all cards/icons hover up and down forever, same frequency, often in sync; text bobs while being read.
  Cause: a `Math.sin(frame/20)` added globally as "life".
  Fix: WGT-07 (motivated, small, slow, decorrelated, paused during reads); or stillness (P6).
  Check: Does anything move continuously with no physical or narrative reason?  Source: [E5] + LAS staging [E4].

ANTI AP-08: The over-transitioned slideshow.
  Symptom: a different wipe/zoom/glitch/whip between every scene; transitions longer than 20 f; the seam gets more attention than the content.
  Cause: transitions used to hide that scenes are unrelated.
  Fix: TRN-01, TRN-02, DP6; fix the script's continuity (persistent canvas, EXP-08).
  Check: Is ≥ 2/3 of scene changes a cut, and does each non-cut map to a relationship?  Source: [E4] SOM, MDC.

ANTI AP-09: Particles and blobs as decoration.
  Symptom: drifting bokeh, dust, sparkles, gradient blobs in every scene, unrelated to the story.
  Fix: EXP-05 (coherence); use particles only as *matter* in the story (dust from an impact, sparks of an idea literally hitting).
  Check: Does any particle system exist that the VO/idea never references?  Source: [E1] MAY coherence.

ANTI AP-10: The swarm with no structure, no hero.
  Symptom: hundreds of identical objects drift or spin uniformly; nothing to look at; "screensaver".
  Fix: 3D-04, DP8, R2.  Check: Is the hero findable within 1 s in every frame?  Source: [E4] REY, KUM, LAS.

ANTI AP-11: Simulation shipped raw.
  Symptom: physics bodies tumble arbitrarily, objects jitter at rest, the "money shot" happens off-centre or behind something.
  Fix: 3D-03: pick seeds, retime, damp resting jitter (deactivate/sleep thresholds), key the hero, frame the hero moment.
  Check: Is the key event of the sim staged in the frame's focus area at its readable speed?  Source: [E4] KUM, LAS staging.

ANTI AP-12: Weightless objects (floaty CG).
  Symptom: falls too slow, apexes hang, contacts eased, everything drifts after stopping.
  Fix: 3D-07, WGT-02, WGT-03.  Check: Fall time within ±20 % of physics for scene scale; contacts with broken tangents.  Source: [E4] LAS, GAR.

ANTI AP-13: The explainer that shows the text the narrator is saying.
  Symptom: sentence-length titles duplicating the VO; bullet lists building up; the visuals are a teleprompter.
  Cause: script written as a list; no visual idea per beat.
  Fix: EXP-03, DP4; turn each line into "what changes on screen"; labels only.
  Check: Any on-screen sentence that is a verbatim copy of VO (outside the caption track)?  Source: [E1] MAY redundancy/modality.

ANTI AP-14: Metaphor salad.
  Symptom: each sentence has a new stock metaphor (rocket, lightbulb, puzzle, mountain, gears).
  Fix: EXP-07, DP5; one structural metaphor carried through.  Check: How many distinct metaphors per minute? (target ≤ 1–2)  Source: [E1] GEN, TV.

ANTI AP-15: Camera and subject both performing.
  Symptom: orbiting camera while the subject also animates big; viewers feel seasick, miss the action.
  Fix: 3D-06, P1.  Check: Is the camera calm during the subject's primary action?  Source: [E4] LAS staging.

ANTI AP-16: Explosion chaos in an explanatory disassembly.
  Symptom: parts fly radially, spin, travel far; viewer cannot reconstruct.
  Fix: EXP-11.  Check: canonical axes, compact offsets, outer→inner order?  Source: [E4] Li et al. 2008.

ANTI AP-17: Judder from fast camera pans on 24 fps.
  Symptom: aerial pans and orbits of a large structure strobe/judder.
  Fix: at 24 fps with 180° shutter, keep a pan slower than ~1 frame width per 7 s, or track a subject, add motion blur, or move the camera (dolly) instead of panning; for orbits, reduce angular speed or lengthen the lens.
  Check: Does any pan cross a full frame width in under ~7 s?  Source: [E4·V2] RED "Panning Speed Best Practices" (manufacturer guidance, E2-class) + forum consensus 5–8 s (E5).

### 5.2 AI-tell / template-tell catalogue (motion graphics and 3D)
The default look of generative models and template packs. Each reads as cheap because **nobody chose it for this message** — it is the statistical average, so it could belong to any video (S4 critiques: "colors, effects, illustrations and icons that nobody chose on purpose"; "it could belong to anything").

| # | Tell | What it looks like | Why it reads cheap | Replace with |
|---|---|---|---|---|
| T1 | Purple/indigo→teal/pink gradient field | full-frame gradient behind everything | the single most-cited AI default; carries no brand or meaning | palette derived from the subject (see color playbook); flat ground + one accent |
| T2 | Glass inside glass | frosted cards on frosted panels on blurred blobs, glow borders | "surface trick, no purpose"; stacks of transparency kill contrast and hierarchy | one material per layer; solid cards; depth from value contrast and scale |
| T3 | Generic 2D mountains / rolling hills / sunrise | flat layered hills with a sun, "journey" imagery | stock metaphor for "progress/journey"; fails DP5 relation test | a metaphor whose structure matches the concept (EXP-07) |
| T4 | Icon scale-pop with bounce | icons scale 0→110→100 % one after another | template entrance (AP-05); bounce without mass | position/mask reveal with feel matched to mass; one hero bounce max |
| T5 | Every word animated | each word flies/blurs/bounces in | removes hierarchy; reading fights motion | STY-02 phrase-level, stressed words only |
| T6 | Floating 3D blobs/abstract spheres | chrome/iridescent blobs orbiting | decoration, no referent (AP-09) | objects from the story world |
| T7 | Gradient-orb "AI brain"/neural glow | glowing network sphere, light streaks | cliché for "technology/AI/ideas" | the actual mechanism, schematic (EXP-09) |
| T8 | Centred everything | every element centre-frame, symmetrical | symmetry = machine (P5); no compositional tension | asymmetric layouts, rule-based grid, directional reading flow |
| T9 | Perpetual slow zoom (Ken Burns on all) | every still slowly pushing in | motion with no meaning; numbs the push when it matters | hold stills; push only on emphasis beats |
| T10 | Lens flares, light sweeps, shimmer passes | sweep across every title | template "premium" finish; effect without cause | light that comes from the scene; one sweep per piece if brand demands |
| T11 | Uniform particle swarm | many identical objects, same speed/spin | no hero, no structure (AP-10) | R2 |
| T12 | Liquid/blob transitions between all scenes | morphing goo wipes | false identity between unrelated scenes (STY-07) | cut / transition grammar |
| T13 | Sync-to-every-beat pulsing | elements scale on every kick | no contrast (P12) | TIM-10 selective accents |
| T14 | Infinite bobbing UI mockups | phones and cards hovering, tilted 15°, slowly rotating | "dribbble shot" default; no product story | UI motion that explains a flow (STY-05) |
| T15 | Stock "success" props | rockets, trophies, lightbulbs, puzzle pieces, gears turning | cliché metaphors; zero inference value | DP5 metaphor test |
| T16 | Over-clean CG with no wear | spotless, uniformly lit, no contact shadows, objects float above ground | simulation/"render demo" look | contact shadows, imperfection, grounded contacts (WGT-03) |
| T17 | Camera that never stops | constant drone-like drift in every shot | no stillness (P6) | locked-off holds between purposeful moves |
| T18 | Count-up on every number | all numbers roll from 0 | signal inflation | STY-04 |
| T19 | Motion-blur smear on text | text whip-zooms with heavy blur | unreadable, generic "energy" | crisp text, move the frame around it |
| T20 | AI-video "morph drift" in plates | objects melting, books merging, inconsistent page counts | generative temporal inconsistency | keyed/Blender hero objects; AI only for backgrounds with lock-off; composite text in code |
[Evidence: T1–T2 [E5·V3] S4 practitioner critiques (Built In; uxdesign.cc essay; practitioner catalogues) — informal, no survey; T3–T20 [E4] each follows from a rule above (cited per row) and the client's own rejection notes.]

## 6. Recipes

All Remotion snippets assume `import {spring, interpolate, Easing, random, useCurrentFrame, useVideoConfig} from 'remotion'` and `import {noise2D} from '@remotion/noise'` (APIs verified present in remotion 4.0.549 in `tools/remotion-kit`). Blender snippets assume `tools/motion/bezier_to_blender.py` (`b2b`) on the path and Blender 5.x layered actions (COD-05).

### R1 — Feel library (Q1, Q36)
Measured in this repo with `measureSpring` (threshold 0.5 %) and a bezier solver [T·remotion4.0.549]. t90 = frame where 90 % of travel is reached (perceptual arrival). Frames given **@24 / @30**.

| Feel | Use for | Remotion | Overshoot | t90 | Settle / duration | Blender equivalent |
|---|---|---|---|---|---|---|
| **Snappy** | labels, UI cards, small icons, caption blocks | `spring` `{mass:1, stiffness:320, damping:34}` (≈ Apple d 0.35, b 0) — or `Easing.bezier(0.2,0,0,1)` over 10 / 12 f | 0 % | 5 / 7 | 9 / 11 | `b2b.apply_css_bezier(obj,"location",f0,f0+10,(0.2,0,0,1))` |
| **Crisp settle** | brand marks, buttons, a hero label that should "click" | `{mass:1, stiffness:260, damping:26}` | 1.4 % | 5 / 6 | 11 / 14 | bake spring (code below) or `interpolation='BACK'`, `easing='EASE_OUT'`, `back=0.5` (≈ 0.8 %) |
| **Arrival (neutral)** | default arrival of medium objects | `{mass:1, stiffness:158, damping:25}` (d 0.5, b 0) | 0 % | 8 / 10 | 15 / 18 | bezier `(0.05,0.7,0.1,1)` over 16 / 20 f |
| **Gentle / authoritative** | documentary titles, luxury, calm explainer moves | `{mass:1, stiffness:70, damping:17}` — or `Easing.bezier(0.45,0.05,0.25,1)` 18–24 / 22–30 f | 0 % | 12 / 14 | 22 / 27 | `apply_css_bezier(...,(0.45,0.05,0.25,1))` |
| **Heavy push** | a heavy object pushed/slid, stone blocks, furniture | **bezier only**: `Easing.bezier(0.6,0,0.25,1)`, 18–24 / 22–30 f (t50 at 44 % of duration) | 0 % | — | as set | `apply_css_bezier(...,(0.6,0,0.25,1))` |
| **Heavy landing** | heavy thing arriving into place with no fall (block seats into a slot) | `{mass:3, stiffness:180, damping:42}` | 0.1 % | 11 / 14 | 18 / 22 | bake spring; or bezier `(0.25,1,0.5,1)` + 2-frame 1 % compression key |
| **Fall + impact** | anything dropped | gravity: `y = h·(t/T)²` with `T = fps·√(2h/9.81)` → `Easing.in(Easing.quad)` (exactly gravity) into contact; contact squash 1–2 f; optional hitstop 2–3 / 3–4 f; rebound 3–8 % of h over 4–6 / 5–7 f; flat | 0 (rebound is physics) | — | 0.5 m: 8 / 10; 1 m: 11 / 14 | fall keys with `interpolation='QUAD'`, `easing='EASE_IN'`; contact key `handle_left_type='VECTOR'`; then 2 keys for rebound, last key flat |
| **Floaty paper** | sheets, leaves, feathers | not a curve — flutter model (R3) | — | — | period 0.8–1.6 s per swing | per-frame keys from the R3 function |
| **Playful pop (hero only)** | one logo/mascot moment per scene | `{mass:1, stiffness:158, damping:17.6}` (d 0.5, b 0.3) | 4.5 % | 6 / 7 | 14 / 17 | `BACK` `EASE_OUT` `back=1.0` (≈ 3.7 %) or bake |
| **Elastic / cartoon** | cartoon impacts, jelly, springs | `{mass:1, stiffness:180, damping:9}` (ζ 0.34) | 33 % | 4 / 5 | 27 / 33 | bake spring, or `interpolation='ELASTIC'` with `amplitude`/`period` tuned by eye |
| **Mechanical-precise** | machines, scanners, robots, data tickers | `Easing.linear` middle; servo steps: `Easing.bezier(0.65,0,0.35,1)` 6–10 / 8–12 f per step + 6–12 f holds; or stepped `Math.floor(frame/s)*s` | 0 % | — | as set | `interpolation='LINEAR'` or `'CONSTANT'`; `modifiers.new('STEPPED')` |
| **Impact (hit)** | collisions, slams, stamps | approach `Easing.bezier(0.7,0,0.84,0)` (in-expo) 4–8 / 5–10 f → contact → hitstop 2–4 / 3–5 f with decaying shake → recoil `{mass:1, stiffness:200, damping:14}` | recoil ~10 % | — | total ≈ 0.6–1 s | in-expo bezier into a VECTOR-handle contact key; shake = NOISE modifier with `use_restricted_range` and `blend_out` = freeze length |
| **Camera weighty** | camera catching a subject, push-ins | `{mass:2, stiffness:60, damping:22}` — or `Easing.bezier(0.45,0.05,0.25,1)` 48–120 f | 0 % | 18 / 22 | 33 / 41 | `apply_css_bezier(cam,"location",...,(0.45,0.05,0.25,1))` |
| **Monumental aerial** | aerials/orbits of huge structures | `Easing.bezier(0.37,0,0.63,1)` (in-out sine) over 6–12 s; linear middle allowed | 0 % | — | 6–12 s | same bezier; obey the 7-s-per-frame-width pan limit (AP-17) |

Reference measurements: Remotion default `{}` = 16.2 % overshoot, settle 23 / 28 f (COD-01). Apple bounce → overshoot (d 0.5): b 0.15 → 0.6 %, b 0.3 → 4.5 %, b 0.4 → 9.1 % [T]. Bezier t90 as fraction of duration: outExpo 0.33, outQuart 0.44, M3 standard `(0.2,0,0,1)` 0.54, `(0.4,0,0.2,1)` 0.63, soft `(0.45,0.05,0.25,1)` 0.65, heavy push 0.67, AE easy-ease 0.81 [T]. Blender `BACK` overshoot uses Penner's formula: back 0.5 → 0.8 %, 1.0 → 3.7 %, 1.70158 → 10 % [T for the formula; equivalence to Blender's implementation K — verify with a one-key render].

Remotion helper (one source of truth for both tools):
```ts
export const FEEL = {
  snappy:      {mass: 1, stiffness: 320, damping: 34},
  crisp:       {mass: 1, stiffness: 260, damping: 26},
  arrive:      {mass: 1, stiffness: 158, damping: 25},
  gentle:      {mass: 1, stiffness: 70,  damping: 17},
  heavyLand:   {mass: 3, stiffness: 180, damping: 42},
  playful:     {mass: 1, stiffness: 158, damping: 17.6},
  elastic:     {mass: 1, stiffness: 180, damping: 9},
  camera:      {mass: 2, stiffness: 60,  damping: 22},
} as const;
export const CURVE = {
  heavyPush: Easing.bezier(0.6, 0, 0.25, 1), enter: Easing.bezier(0.05, 0.7, 0.1, 1),
  exit: Easing.bezier(0.3, 0, 0.8, 0.15),   move: Easing.bezier(0.2, 0, 0, 1),
  gentle: Easing.bezier(0.45, 0.05, 0.25, 1), impactIn: Easing.bezier(0.7, 0, 0.84, 0),
  gravity: Easing.in(Easing.quad),          aerial: Easing.bezier(0.37, 0, 0.63, 1),
};
const p = spring({frame: frame - start, fps, config: FEEL.snappy});           // arrivals
const x = interpolate(frame, [s, s + 20], [0, 400], {easing: CURVE.heavyPush,
          extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});             // heavy start
const fallFrames = Math.round(fps * Math.sqrt(2 * hMeters / 9.81));           // WGT-02
```
Blender spring bake (for crisp/playful/elastic/heavyLand when the shot is 3D):
```python
import math
def spring01(t, d=0.5, bounce=0.0):          # Apple-style (duration, bounce); mass 1
    z = 1 - bounce if bounce >= 0 else 1 / (1 + bounce)
    w = 2 * math.pi / d
    if z < 1:
        wd = w * math.sqrt(1 - z * z)
        return 1 - math.exp(-z * w * t) * (math.cos(wd * t) + z * w / wd * math.sin(wd * t))
    return 1 - (1 + w * t) * math.exp(-w * t)          # critically damped
def bake_spring(obj, path, index, f0, v0, v1, d=0.5, bounce=0.0, fps=24, length=None):
    n = length or int(fps * d * 2.5)
    for k in range(n + 1):
        val = v0 + (v1 - v0) * spring01(k / fps, d, bounce)
        vec = list(getattr(obj, path)); vec[index] = val; setattr(obj, path, vec)
        obj.keyframe_insert(path, index=index, frame=f0 + k)
    for fc in b2b.find_fcurves(obj, path, index):
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
```
Verify: render a 2-object test (Remotion vs Blender) of the same feel and overlay frame numbers of t90 — they must match ±1 frame.

### R2 — A swarm of 400 objects with a hero (Q31)
Inputs: object kit (6–10 mesh/sprite variants: thickness, colour, size), a story line ("the books leave the shelves and stream toward the reader; one book breaks out"), shot length (e.g. 8 s @24 = 192 f).
Steps:
1. **Path:** one S-shaped spline from source to destination crossing ≤ 2/3 of frame; the hero's arc is a separate spline that diverges at the story beat (f ≈ 60 % of the shot).
2. **Distribution:** each agent i gets a lane offset inside a tube around the path: radius `r = R·|N(0,σ)|` with σ = 0.15 near the hero's position, 0.4 elsewhere (dense core, sparse fringe); 3–5 % of agents placed near camera at 1.3–1.5× scale (depth layering), 5 % far at 0.6×.
3. **Per-instance seeded variation** (COD-04): start offset 0–40 f (not uniform: draw from an ease-out distribution so the stream "thickens"), speed factor 0.8–1.2, scale 0.85–1.15, spin/flap rate ±30 %, flap/flutter phase random, roll noise amplitude 2–6° with period 1–2 s.
4. **Flock rules (cheap version):** advance along the path parameter `u_i(t) = (t − start_i)·speed_i / L`; add lateral noise `noise2D(seed_i, t/60, 0)·0.3R`; separation: if two agents' centres are < 1.2× object size, push laterally (in Blender Geometry Nodes or precomputed in Python). Alignment comes for free from the path tangent; orient each agent to the tangent + flutter.
5. **Leaders and followers:** 5 lieutenants within 2× object size of the hero, each delayed 4, 6, 8, 10, 12 f behind the hero's path and 10–20 % less amplitude on turns (follow-through at group scale).
6. **Story beat reaction:** when the hero breaks out (keyed: anticipation tilt 6–8 f against the turn, 2 f hold, then the new arc), the flock reacts as a wave: agent delay = 4 f + distance-to-hero / (wave speed ≈ 1 frame width per 20 f); amplitude of the reaction falls off with distance.
7. **Hero acting:** keyed pose-to-pose (ACT-01, ACT-04): lead with the spine/cover toward the target; covers flap with drag (WGT-05); at the end, moving hold (ACT-03).
8. **Lighting/colour hierarchy:** hero gets the only saturated accent (e.g. red spine) and the key light; flock 20–30 % lower contrast; motion blur 180° on the flock, the hero can be slightly sharper (shutter 0.35) only if it doesn't read as an error.
9. **Camera:** follow the hero with the camera spring (`FEEL.camera`) after the break-out, lagging 6–8 f.
Blender sketch:
```python
import bpy, random, math
rng_global = 1234
def agent_params(i):
    r = random.Random(rng_global + i)
    return dict(start=int(40 * (1 - (1 - r.random()) ** 2)), speed=r.uniform(0.8, 1.2),
                scale=r.uniform(0.85, 1.15), flap=r.uniform(0.7, 1.3), phase=r.uniform(0, 6.283),
                lane=abs(r.gauss(0, 0.4)), side=r.choice((-1, 1)), roll=r.uniform(2, 6))
# for each agent: sample the path at u(t), offset by lane*R*side along the path normal,
# key location every 2 frames (BEZIER auto), rotation = tangent + flap*sin(phase+t*2π/14),
# then add NOISE on rotation_euler[1] with phase=17*i, scale=36, strength=radians(roll).
```
Expected result: a readable stream with a thick core and loose edges; the hero visible within 1 s in every frame. Verify: contact sheet at 4 f intervals; histogram of start offsets/speeds is not flat; no two adjacent agents with the same flap phase (sample 20 neighbours); no intersections in 10 random frames.

### R3 — Paper flight and burn (Q11)
**Flight (flutter)** — per sheet of width W (scene units):
```ts
// t in seconds. Phase chosen so descent is fastest mid-swing and slowest (with a slight rise) at the
// turning points, as measured by Andersen-Pesavento-Wang 2005 (their printed form uses another phase).
const flutter = (t: number, s: {A: number; T: number; V2: number; V3: number; tiltMax: number}) => {
  const W = (2 * Math.PI) / s.T;                       // swing angular frequency
  const x = s.A * Math.sin(W * t);                     // side-to-side
  const y = -s.V2 * t - (s.V3 / (2 * W)) * Math.sin(2 * W * t); // vertical at 2× frequency
  const c = Math.cos(W * t);                           // 0 at the turning points
  const tilt = s.tiltMax * Math.sign(c) * Math.pow(Math.abs(c), 0.35); // flips fast at the cusp
  return {x, y, tilt};
};
```
Parameters [E5 — start values from observation; the trajectory form is E1]: A = 1–2.5 W; swing period T = 0.8–1.6 s (larger sheets slower); V2 (mean descent) chosen so a sheet falls ~2 m in 3–5 s at real scale; V3 = 1.1–1.3 × V2 for a visible lift at each turn (V3 < V2 = heavier card, no lift); tiltMax 25–45°. Per sheet vary T ±20 %, A ±30 %, start phase random; add slow yaw drift 5–20°/s and roll noise 3–8°. Thicker or stiffer cards: switch to **tumble** — continuous rotation with alternating long and short glides (period-two), drift steadily to one side. First 0.3–0.6 s after release: transient (the sheet slips edge-first before the swing establishes).
**Curl:** bend toward the side opposite the motion (counteraction, WGT-06): Blender `Simple Deform` (Bend) angle driven by lateral velocity (±10–30°), leading edge lags 2–3 f; at the turning point the bend reverses. Remotion 2D: fake flip with `scaleX = cos(tilt)` (foreshortening) and swap front/back texture when it crosses 0; curl = a skew of 5–15° following velocity.
**Burn** (staging order and speeds):
1. Pre-ignition 8–16 f: a brown scorch spot grows at the ignition edge/corner; a smoke wisp rises.
2. Ignition at an **edge or corner**, never the centre of a flat sheet.
3. Burn front: an irregular boundary (noise-displaced distance field) advancing from the ignition point; it moves **fastest upward** and roughly half as fast downward/sideways (thin-material flame spread: vertical upward highest, e.g. 5.9 vs 2.6 mm/s up vs down in an FAA test on thin film).
4. Bands from unburnt → burnt: unburnt paper | 2–4 % width browning band | thin glowing ember line (emissive orange, flicker) | black char that curls toward the flame side and lifts off the plane | char flakes detaching and rising on the hot air with slow tumble.
5. Flames: short-lived tongues anchored on the front; tip flicker period 2–4 f; height ≈ 0.5–1.5 W of local front length (art-directed).
6. Time: real spread is a few mm/s (an A4 sheet ≈ a minute); compress 5–15× for the story but keep the ratio up:down ≈ 2:1 and keep the front irregular.
Remotion mask: `burnt(p) = dist(p, ignition) * dirFactor(p) + noise2D('burn', p.x*4, p.y*4) * 0.08 < front(t)`; ember band `front − 0.015 < … < front`; char band `< front − 0.015`. Blender: shader mix driven by an animated threshold on (gradient distance + noise texture); emission for the ember band; Simple Deform curl on char pieces; particle flakes with upward force.
Verify: the front is never a perfect circle; upward spread is visibly faster; no flame starts in the middle of the sheet; char curls and lifts; frames at 1 s intervals show monotonic progress.

### R4 — 60 s explainer of an abstract principle (Q22)
Template: one row per beat; VO words drive timing (EXP-02); one change + one signal per beat; holds per TIM-05.
Worked example — principle: "Knowledge compounds: each new book connects to everything you already know." Metaphor (passed DP5): **a network** — books = nodes, understanding = links; links grow faster than nodes (relation match: compounding = connections to all prior items). Rejected: staircase (linear), mountain (cliché, wrong structure).

| # | t (s) | VO (stressed word) | Single visual change | Signal | Motion / feel | Hold |
|---|---|---|---|---|---|---|
| 1 | 0–5 | "Sara reads *one* book." | one book on a calm ground; it opens (cover leads, pages drag) | none (only element) | heavy-ish arrival, gentle | 1.5 s |
| 2 | 5–11 | "It becomes an *idea*." | the book collapses into a node (container transform: book → dot) | node accent colour | morph 14 f (STY-07: same entity) | 1 s |
| 3 | 11–18 | "Second book: *one* connection." | second node arrives, one line draws between them on "one" | the new line | snappy arrival; line draw 10 f `(0.2,0,0,1)` | 1.5 s |
| 4 | 18–26 | "Third: *two* new links. Fourth: *three*." | nodes 3 and 4, links drawing on "two"/"three"; counter label "links: 6" at the network | only new links bright, rest 35 % | stagger links 3 f, eased delays | 1.5 s |
| 5 | 26–34 | "Compare a reader who *doesn't connect*." | split: left = same books on a shelf (no links), right = network | the gap between counts | contrast case (EXP-10), same pace both sides | 2 s |
| 6 | 34–44 | "After *twenty* books…" | camera pulls back (camera feel); 20 nodes, 190 links fill in as a wave from the centre | the dense core | procedural cascade ≤ 2 s, wave ordering | 1.5 s |
| 7 | 44–52 | "…understanding grows *faster* than reading." | network becomes a curve: nodes slide to x = books, y = links; the curve draws | curve vs straight reference line | transform on persistent canvas (EXP-08) | 2 s |
| 8 | 52–60 | "So read *a little*, *every day*." | back to Sara's one book, now with faint links behind it | the one book | gentle settle, moving hold | 3 s |
Checks: each beat introduces one new thing; every hero change within ±2 f of its stressed word; no sentence on screen; one metaphor throughout; segment boundaries at beats 5 and 7.

### R5 — 3D documentary explainer of a monument (Great Pyramid): aerial → push-in → interior → exploded view → chambers
Use with the cinematography playbook for lens/light. Architectural facts below are **[K — verify with the script research]**; the motion grammar is what this recipe supplies.
**Style bible decisions (before any shot):** (a) canonical frame = vertical axis + the north–south meridian plane (the passages lie in/near this plane, so the classic section view is the canonical view — EXP-12); (b) certainty legend (EXP-13): measured = stone materials; reconstructed = desaturated clay; hypothesis/undetermined voids = amber ghost with dashed edges; (c) transition grammar (TRN-02): exterior→interior = cutaway (never a blind fly-in); part→detail = shared-axis push along the passage axis; new chapter = cut; (d) one accent colour for "the thing being explained now".
**Beat plan (≈ 3 min, 24 fps, 180° shutter):**
| # | Shot | Motion parameters | Signal / text | Hold |
|---|---|---|---|---|
| 1 | Aerial establishing, low raking sun | slow orbit ≤ 10–15° over 8–10 s, `CURVE.aerial`; no pan faster than 1 frame width / 7 s (AP-17); tiny human figures/camels at the base for scale | none; VO names the place | 2 s at end |
| 2 | Push-in toward the north face | dolly 8–12 s, camera spring (`FEEL.camera`) arriving as the entrance fills ~1/3 frame; camera decelerates as it nears (weight) | entrance gets a faint accent on its name | 1 s |
| 3 | Cutaway reveal (instead of entering) | a cutting plane along the meridian sweeps through over 60–72 f, `CURVE.gentle`; the near half of the casing ghosts to 20 % with edge outline; inset cuts for inner layers; edge shadow along cut | interior passages light up outer → inner, 12–18 f apart | 2 s |
| 4 | Vocabulary (pre-training) | camera static; each element isolated in turn: others dim to 35 %; label at the element (spatial contiguity), 1–3 words | one label per 3–5 s, in descent order: descending passage, subterranean chamber, ascending passage, Grand Gallery, Queen's chamber, King's chamber, relieving chambers | 0.5 + 0.3 s/word each |
| 5 | Inside (POV) along ascending passage → Grand Gallery | only after beat 4; camera on the passage axis, constant speed middle (≈ walking pace at real scale, 1–1.5 m/s), eased ends; torchlight-style key; 3–6 s max, then cut back to section | none | — |
| 6 | Exploded view: shell | casing lifts straight up as one shell by 12–20 % of height, `CURVE.heavyPush` 36–48 f; zero overshoot (stone never bounces) | VO: what the casing was | 1.5 s |
| 7 | Exploded view: core tiers | core separates vertically into 4–6 tier bands, outer→inner and top→bottom, each 24–36 f, stagger 8–12 f, compact gaps (≈ 3–6 % of height) | the tier being named = accent | 1.5 s |
| 8 | Exploded view: King's chamber assembly | the chamber block slides out along the N–S axis (unblocked direction), then the relieving compartments separate vertically, 24 f each, stagger 10 f | load-path arrows (discrete steps, EXP-09): weight from above → diverted around the chamber, 3 held states | 2 s per state |
| 9 | Uncertainty | undetermined voids/hypotheses appear as amber ghost volumes, `CURVE.enter` opacity 0→0.6 over 18 f, dashed edges; VO says "detected / one theory" in sync | ghost style only | 2 s |
| 10 | Reassemble + pull-out | collapse in reverse order (inner → outer), exit curve `CURVE.exit`, faster than the explode (≈ 60–70 % duration); casing seats with heavyLand + 1 % compression on contact; pull back to aerial | none | 3 s final hold |
Blender exploded-view helper:
```python
def explode(groups, start, per=30, stagger=10, gap_axis_scale=1.0):
    """groups: list of levels (outer→inner); each level = list of (obj, direction_vector, distance).
    Directions must be canonical (±Z, ±Y for N–S, ±X for E–W) and unblocked."""
    f = start
    for level in groups:
        for k, (obj, d, dist) in enumerate(level):
            f0 = f + k * stagger
            obj.keyframe_insert("location", frame=f0)
            home = obj.location.copy()
            obj.location = home + d.normalized() * dist * gap_axis_scale
            obj.keyframe_insert("location", frame=f0 + per)
            b2b.apply_css_bezier(obj, "location", f0, f0 + per, (0.6, 0, 0.25, 1))   # heavy push
        f = f0 + per + 12                                   # next level after a 12-frame read beat
    return f
# collapse: iterate levels reversed (inner→outer) with (0.3,0,0.8,0.15) and per*0.65.
```
Verify: (1) every moving part uses ≤ 3 directions; (2) at each level's end, all parts of interest visible and gaps compact; (3) the exterior silhouette is readable whenever the interior is shown; (4) hypotheses visually distinct from measured parts; (5) no stone overshoots; (6) pans/orbits within judder limits; (7) labels within one label-width of their element.

### R6 — Transition system for a piece (Q19)
Deliverable in the style bible (example for a 3-min explainer, 24 fps):
```yaml
transitions:
  default: cut
  next_step:      {move: shared_axis_push, axis: reading_direction, frames: 14, easing: [0.83,0,0.17,1]}
  zoom_to_detail: {move: scale_through_subframe, frames: 18, easing: [0.83,0,0.17,1], carrier: element_being_detailed}
  same_entity:    {move: container_transform, frames: 12, easing: [0.2,0,0,1]}
  new_chapter:    {move: cut_to_ground_colour, hold_frames: 6}
  time_passes:    {move: dissolve, frames: 10}
rules: [cut_at_peak_velocity_for_matches, attention_point_within_5pct, max_one_break_of_grammar_at_climax]
```
Steps: label every scene change (DP6 step 1) → map to the table → anything unlabeled = cut → render a "transitions only" contact sheet (frames −2, 0, +2 around each change) → check the attention point position before/after.

### R7 — Kinetic Arabic headline (Q17)
Headline «المعرفة تتراكم» ("knowledge accumulates"), 1080p, 30 fps, VO stress on «تتراكم».
```tsx
const words = ['المعرفة', 'تتراكم'];                 // split on spaces only, never letters
export const ArabicHeadline: React.FC<{start: number}> = ({start}) => {
  const frame = useCurrentFrame(); const {fps} = useVideoConfig();
  return (
    <div dir="rtl" lang="ar" style={{display: 'flex', gap: '0.35em', fontFamily: 'var(--font-ar)',
         fontSize: 120, lineHeight: 1.4, justifyContent: 'center'}}>
      {words.map((w, i) => {
        const s = start + i * 9 + (i === 1 ? 4 : 0);   // RTL: first word (rightmost) first; stressed word later
        const p = spring({frame: frame - s, fps, config: FEEL.crisp});
        const reveal = interpolate(frame - s, [0, 14], [100, 0], {easing: CURVE.enter,
                         extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
        return (
          <span key={i} style={{display: 'inline-block', paddingInline: '0.05em',
                clipPath: `inset(0 0 0 ${reveal}%)`,       // mask opens right → left (clip from the left)
                transform: `translateY(${(1 - p) * 24}px) scale(${i === 1 ? 1 + 0.08 * p : 1})`,
                transformOrigin: '50% 80%',               // near the baseline, not the box centre
                fontWeight: i === 1 ? 800 : 500}}>{w}</span>);
      })}
    </div>);
};
```
Rules applied: word units, RTL order, right→left mask, baseline-anchored scale, no letter-spacing, no per-letter split, stressed word heavier and later, then the line holds still ≥ 0.5 + 0.3 × 2 = 1.1 s. Verify with a canary still at `start + 6` (mid-reveal): letters joined, no clipped diacritics (keep `lineHeight` ≥ 1.4 and padding so marks above/below aren't cut by `clipPath`).
## 7. Transfer across contexts
| Context | Stays the same | Changes |
|---|---|---|
| 2D motion graphics (Remotion) | P1–P12; feel library; holds; stagger; transition grammar | springs/beziers in code; stepping by `Math.floor`; no physics engine — fake follow-through with delayed copies |
| 3D (Blender) | same feels via bezier handles or baked springs; gravity timing | graph editor discipline (3D-01); arcs need explicit paths (3D-02); motion blur (3D-05); scene scale must be real for gravity |
| AI-video plates + code overlay | timing and hierarchy are set by the code layer | AI plates carry no reliable physics: keep hero objects keyed (Blender/code), use AI for atmosphere; text/labels never generated (AI-tell T20) |
| UI / product promos | asymmetric easing, container transforms, offsets | durations shorter (UI 150–400 ms) because viewers are *not* reading a story; in video, add read holds after each state |
| Social verticals (9:16, sound-off) | one subject per moment | larger type, labels may duplicate key words because sound is off (redundancy boundary, EXP-03); first 1–2 s must show the hero move; captions as a separate layer |
| Identity / logo animation | anticipation, settle, overshoot budget | the mark's geometry must never squash (WGT-04 boundary); morphs allowed because the mark is the content (STY-07 boundary) |
| Print-to-motion (editorial layouts) | grid, hierarchy, reading order | motion follows the reading path; holds per text length; parallax only with real depth layers |
| Arabic / RTL | all physics and timing rules | reading direction flips: cascades and "next step" pushes run right→left (new content enters from the left), masks open right→left, words never split (STY-03); time-axis graphs: decide once per piece whether time runs right→left (Arabic reading) or left→right (scientific convention) and keep it (§10) |
| Documentary 3D reconstruction | explanation rules (EXP) | certainty legend (EXP-13), canonical section views, slow monumental camera (R5) |

## 8. Critique rubric
Ordered by impact; each is answerable from frames, a contact sheet or the timeline.
1. Is there exactly one primary move per beat, and can a viewer name the subject of every shot within 1 s? (P1, EXP-01, AP-03)
2. Does each hero visual change land within ±2 frames of its VO referent word? (EXP-02)
3. Is any on-screen sentence a verbatim copy of the narration outside the caption track? (EXP-03 — fail if yes)
4. Do mass classes have visibly different timing, and do heavy objects start slowly and stop hard? (TIM-01, WGT-01)
5. Are falls within ±20 % of physical fall time for the scene scale, and are contacts hard (no eased landing)? (WGT-02, WGT-03, 3D-07)
6. Is overshoot used on ≤ 1 element per beat, never on body text, and does any `spring(` lack a config? (TIM-07, COD-01)
7. Is every text/graphic held ≥ 0.5 + 0.3 s/word after settling, and still while being read? (TIM-05, STY-02)
8. Are sibling staggers non-uniform, ordered by meaning, and shorter in total than the hero move? (TIM-08)
9. Is every non-cut transition mapped to a declared relationship in the grammar? (TRN-01/02)
10. Do match cuts keep the attention point within ~5 % of frame width? (TRN-03)
11. Is there any moving decoration the idea never refers to (particles, blobs, bobbing)? (EXP-05, WGT-07, AP-07/09)
12. Are any two comparable parts or objects moving identically without intent (twins)? (ACT-02)
13. In swarms, is the hero findable within 1 s in every frame and do neighbours differ in timing? (3D-04)
14. Do exploded views use ≤ 3 canonical directions, compact offsets, outer→inner order? Is the exterior context visible when the interior is first shown? (EXP-11, EXP-12)
15. Does each metaphor pass the relation test and persist across its beats? (EXP-07)
16. Are any AI-tells T1–T20 present? (§5.2 — each one is a note)
17. Do fast actions have an anticipation and do holds contain a slowing drift (characters/props) or perfect stillness (text)? (TIM-06, ACT-03)
18. Is Arabic text joined in a mid-animation canary frame and revealed right→left? (STY-03)
19. Does any pan/orbit cross a frame width in < 7 s at 24 fps? (AP-17)
20. Are hypotheses visually distinct from established facts in reconstructions? (EXP-13)

## 9. Intake diagnostics
Problems detectable in a request, brief or script before production.
| ID | Signal in the text | Rule broken | One-sentence explanation to the client | 3 alternatives to offer |
|---|---|---|---|---|
| D1 | "Make everything animated / dynamic / energetic", "nothing should be static" | P1, P6, DP3 | "When everything moves, nothing is the subject — energy comes from contrast between stillness and one decisive move." | (a) one hero move per beat + fast cutting rhythm; (b) bold scale/colour contrast with holds; (c) a single continuous camera move with still graphics inside it |
| D2 | The script is a list ("5 reasons…", bullets) with no causal links | EXP-01, DP4 | "A list gives us nothing to *show* changing; we need one mechanism the visuals can build." | (a) restructure into a cause→effect chain; (b) keep the list but give each item one concrete case and a shared canvas; (c) a countdown with a single recurring metaphor where each item changes it |
| D3 | An abstract principle with no image ("synergy", "resilience", "compounding") | EXP-06, EXP-07, DP5 | "Abstract words have no picture; we'll start from one concrete case and a metaphor whose structure matches." | (a) concrete person/case first; (b) structural metaphor (network, flow, lever) tested with DP5; (c) a diagram that literally plots the quantity |
| D4 | VO script and on-screen text are identical ("show the script on screen") | EXP-03 | "Text that repeats the voice competes with the picture; labels at the parts teach better." | (a) labels + keywords only; (b) separate caption track for accessibility; (c) for sound-off social, a kinetic-type cut with no VO |
| D5 | "Use cool transitions between every scene" | TRN-01, AP-08 | "Transitions should tell how scenes relate; random ones show the seams." | (a) a 3-move transition grammar; (b) match cuts designed in boards; (c) a persistent canvas with no scene changes |
| D6 | "Hundreds of X flying around" (books, coins, particles) with no story line | 3D-04, AP-10 | "A swarm needs a path and a hero, or it reads as a screensaver." | (a) swarm + hero (R2); (b) fewer, larger hero objects with acting; (c) a structured formation that breaks at the story beat |
| D7 | "Bouncy, playful, fun" on a serious/premium brand | TIM-07, P12 | "Bounce reads as toy-like; we'll put playfulness in timing and one hero moment." | (a) bounce 0–0.15 everywhere + one 0.3 moment; (b) playfulness through stagger rhythm; (c) character/prop acting instead of bounce |
| D8 | Reference board = trending AI aesthetics (purple gradient, glass cards, blobs, 3D icons) | §5.2 T1–T6 | "This look is the AI default — it will make the film interchangeable." | (a) palette and shapes derived from the subject; (b) editorial/collage treatment; (c) schematic diagram style with one accent |
| D9 | A long VO sentence must be "illustrated" in 2 s | TIM-05, EXP-01 | "There isn't time to show and read it; split the sentence or cut the visual load." | (a) split into two beats; (b) one visual for the sentence's key noun; (c) slow the VO / add a hold |
| D10 | "3D documentary — fly inside the monument" with no map shot | EXP-12, R5 | "Flying inside first loses the viewer; we reveal the interior in a cutaway, then go in." | (a) section cutaway → push-in; (b) ghosted exterior with lit interior; (c) a miniature model on a table that opens |
| D11 | "Show it falling apart / exploding to explain the parts" | EXP-11, AP-16 | "An explanatory exploded view moves parts along a few axes, in order, a short distance." | (a) canonical-axis exploded view; (b) layer-by-layer peel; (c) cut section + labels without explosion |
| D12 | Reconstructed or contested history presented as "show exactly how it was" | EXP-13 | "We'll show what's known as solid and what's theory as a ghost, so the film stays credible." | (a) certainty legend; (b) "one theory" visual tag + VO; (c) side-by-side competing theories |
| D13 | Arabic headline "letter by letter like the English version" | STY-03 | "Arabic letters change shape when joined; we animate words, not letters." | (a) word-by-word RTL reveal; (b) calligraphic stroke-mask reveal of intact words; (c) weight/scale contrast on the stressed word |
| D14 | "Sync everything to the music beat" under a narrated explainer | TIM-10, P12 | "If everything hits the beat, the beat stops meaning anything and competes with the voice." | (a) cuts on bar lines, hero hits on VO stresses; (b) music-led sections without VO; (c) beat-sync only in the hook/outro |
| D15 | Unrealistic duration for scale ("the pyramid assembles in 2 seconds", "explain 10 chambers in 20 s") | TIM-05, DP3 | "At this length each element gets under a second — nobody will read it; cut the count or add time." | (a) fewer elements, deeper; (b) chapters; (c) a summary shot + a link to a longer cut |

## 10. Open questions and contradictions
1. **UI durations vs video durations.** Material says transitions > 400 ms feel slow; motion-graphics explainers routinely use 0.5–1 s moves. *Decision:* UI numbers apply to interface-type elements in product demos; explanatory/cinematic moves follow the feel library and read holds — the viewer is watching, not operating (§7).
2. **Redundancy vs sound-off social.** Mayer's redundancy effect is small (d = 0.10) and reverses for short/reworded text, second-language viewers, slow pace. Social feeds are often watched muted. *Decision:* captions on a separate layer always; in-frame duplicated sentences only for sound-off-first deliverables, as keywords not full sentences.
3. **Overshoot numbers per style tier** (WGT-04 squash 0–5/5–15/20–40 %, TIM-07 tiers) rest on practitioner convention plus Apple's bounce guidance; no controlled source for squash percentages — treated as DEFAULTS [E5].
4. **Paper flutter parameters** (period, amplitude, descent speed) come from observation; the APW experiments are aluminium plates in water at Re ≈ 10³ ("typical for a leaf or business card falling in air") — the trajectory *form* is E1, the numbers in R3 are E5. The printed APW vertical term uses a phase convention that differs from R3's; R3 follows APW's observed behaviour (slowest/rising at turning points).
5. **Hitstop/freeze frame counts** for film (2–4 f @24) are extrapolated from game practice (Sakurai gives no numbers in the column) [E5].
6. **Arabic progression direction for timelines and "next" pushes** — no source found on whether Arabic viewers read time axes right→left in data graphics; scientific convention is left→right. *Decision:* pick one per piece and keep it; for "next step" pushes follow reading direction.
7. **Williams' *Animator's Survival Kit*** and **Whitaker & Halas** could not be read from legitimate sources this cycle (only pirated uploads were found and rejected). Rules that would cite them (TIM-11 stepping) are DEFAULTS; LAS (which carries Thomas & Johnston) is the canonical anchor.
8. **Material 3 Expressive spring tokens** could not be verified from Google's pages (JS-rendered); third-party values (e.g. stiffness 380/ζ 0.73) were rejected. Apple's (duration, bounce) model is used instead.
9. **Apple's spring damping formula** appears garbled in the transcript fetched; COD-03 uses the standard damped-oscillator relation (ζ = 1 − bounce), which reproduces Apple's described behaviour and the repo's `fromDurationBounce` [T].
10. **Blender `BACK` easing = Penner formula** — assumed, not verified by render this cycle.
11. **Camera noise amplitudes** (0.002–0.006 m) come from a repo tool comment, never measured against reference footage [K].
12. **Pyramid architecture facts** in R5 are background knowledge [K]; the script/research agent must verify names, dimensions and which voids are confirmed before production.
13. **Gap:** no strong source found on kinetic-type reading speed under motion beyond one small study; holds are derived from subtitle reading rates (static text), which likely *underestimate* the time needed for moving text — add 10–20 % if text is still moving when it appears.
14. **Gap:** collage, cel and liquid styles (C4, C8, C9) have thinner evidence than explainers and physics; their rules are mostly synthesis.
15. **Red-team record (Phase E).** Changes made after a hostile reread: EXP-13 downgraded from MUST to DEFAULT (evidence E5); STY-03 source line now states it rests on the shaping mechanism + house rule, not a practitioner canon; TRN-03's 5 % tolerance marked E5; TIM-03's exit-shortening corrected to the sourced 13 % (larger values marked E5); a dangling RTL note in TRN-02 resolved; template-marketplace tutorials removed from evidence; every MUST re-checked for an E4+ tag (script check: 0 MUSTs without E1/E2/E4/T, 0 rules missing a CTA field). Remaining weakest MUSTs: TIM-05 (subtitle rate cited via secondary summaries) and TIM-06 frame counts (rule E4, numbers E5).

## Appendix: search log

**Method.** Phase A (taxonomy + Q1–Q38) written before searching. 42 web searches (practitioner / failure / mechanism phrasings per question family), 24 successful source reads (PDFs extracted locally with `pdftotext` when the fetch tool returned binary), plus local tests in `tools/remotion-kit` (remotion 4.0.549): `measureSpring` and frame-sampled `spring()` for 14 configs, a cubic-bezier solver for 11 curves, Penner back-overshoot, gravity frame table. Scripts: scratchpad only (not committed).

**Query families used (examples).**
- Practitioner: "Timing for Animation spacing heavy light", "Survival Kit on twos ease", "moving hold CG", "graph editor value vs speed graph", "Material easing tokens", "WWDC Animate with springs", "Remotion spring config measureSpring", "Blender 5 channelbag fcurves", "crowd animation hero variation offset", "Arabic kinetic typography word-level", "match cut motion design", "exploded view conventions", "cutaway illustration conventions".
- Failure: "why motion graphics look amateur easy ease default", "AI slop purple gradient glassmorphism critique", "floaty animation fix", "Juice it or lose it / Don't juice it", "panning judder 24 fps".
- Mechanism: "Mayer multimedia principles effect sizes boundary", "Tversky animation can it facilitate congruence apprehension", "Gentner structure mapping", "falling paper flutter tumble aerodynamics", "physics of animation odd rule", "flame spread thin paper upward downward", "kinetic typography readability study", "subtitle reading rate wpm", "180-degree shutter".

**Sources kept (tier — why).**
- S1 — Lasseter 1987, *Principles of Traditional Animation Applied to 3D Computer Animation* (SIGGRAPH; full text read; carries Thomas & Johnston's canon with Pixar production examples) — backbone of TIM/WGT/ACT/3D rules.
- S1/S3 — Reynolds 1987, *Flocks, Herds, and Schools* (abstract-level via course copies and summaries) — flock rules.
- S2/E2 — Apple WWDC23 "Animate with springs" transcript — spring vs curve mechanism, bounce guidance.
- S2/E2 — Material Design 1 "Duration & easing" (fetched) and Material Components Android `Motion.md` (tokens, transition patterns).
- S2/E2 — Remotion docs (spring, measureSpring) + local API verification; Blender 5.0 Python API (Keyframe, FModifierNoise, PreferencesEdit, RenderSettings, change log).
- S2 — School of Motion: "Six essential motion design transitions", match-cuts article — transition grammar.
- S2 — 3Blue1Brown FAQ (Sanderson's own explainer advice); Kurzgesagt "Our video process"; Bret Victor "Up and Down the Ladder of Abstraction".
- S2 — A. Garcia (physics of animation: Animator Island article; SIGGRAPH 2012 course notes via summary — Odd Rule).
- S2 — Sakurai hitstop column (Source Gaming translation); Nijman "Art of Screenshake" (via a public step-by-step recreation); Jonasson & Purho GDC Europe 2012 (listing only).
- S2 — Disney "Populating the World of Kumandra" SIGGRAPH 2021 talk (full text); Golaem/ON Animation Playmobil case (search summary; vendor page redirected).
- S2 — Li, Ritter, Agrawala, Curless, Salesin 2007 (cutaways) and Li, Agrawala, Curless, Salesin 2008 (exploded views) — conventions distilled from technical illustration corpora (Biesty, anatomy atlases, manuals); full text read.
- S2 — RED "Panning Speed Best Practices" (7 s per frame width @24 fps, 180°) and shutter-angle tutorials.
- S2 (weak) — Animation Mentor (S. Kelly) moving-hold article (summary only; page returned 403); Willenskomer "UX in Motion" (via Adobe blog interview).
- S3 — Mayer 2021 review (UNH-hosted PDF; effect sizes and boundary conditions for coherence, signalling, redundancy, contiguity, segmenting, pre-training, modality).
- S3 — Tversky, Morrison & Betrancourt 2002, *Animation: can it facilitate?* (full text).
- S3 — Andersen, Pesavento & Wang 2005, *Unsteady aerodynamics of fluttering and tumbling plates* (JFM; full text) + Cornell press summary.
- S3 — Gentner structure-mapping (OECS 2025 entry and papers, via search summaries — not read in full).
- S3 (weak) — Zagreb 2024 kinetic-typography study (full text; small sample); FAA thin-material flame-spread report (via summary); Internet Archaeology 72 (uncertainty in reconstruction, design framework).
- E2 (via secondary) — BBC/Ofcom subtitle reading rate 160–180 wpm (original guideline not fetched).
- S4 (weak) — AI-slop critiques: Built In "AI makes bad design look good enough"; uxdesign.cc "AI design isn't ugly, it's fluent" (403 on fetch; search summary).

**Tally.** S1: 2 · S2 (incl. official docs): 20 · S3: 8 · S4: 2 · Local tests (T): 4 measurement sets.

**Rejected (reason).**
- Scribd uploads of *Timing for Animation*, *Animator's Survival Kit*, Lasseter, Garcia — unofficial/copyright uploads.
- archive.org text of *The Animator's Survival Kit* — pirated copy.
- motionarray.com, filmora, pixflow, nobledesktop, cursa.app, rebusfarm, linearity, digitalsilk, capcut, open-design.ai — template/vendor/SEO tutorials or AI-generated course pages; no mechanism.
- gamejuice.pages.dev summary — misattributes the "Juice it or lose it" talk.
- GitHub "anti-AI-slop ban lists" and npm slop catalogues — tooling prompts, not critique.
- Third-party Material 3 Expressive token packages — values not traceable to Google.
- Wikipedia/wikiwand/Fiveable/Medium listicles on the 12 principles — tertiary.
- Ordinary Folk/School of Motion interview landing page — no craft content in the accessible part.
- Apple HIG motion page and m2/m3.material.io pages — JS-rendered, no content retrievable (not cited for content).

**Saturation.** Reached for: timing/weight (Lasseter + Garcia + Apple + Material converge), explainer learning principles (Mayer + Tversky + 3B1B + Victor + Gentner converge; three further explainer-practice pages added nothing new), transitions (MDC + SoM). **Not reached** for: collage/cel/liquid style craft, kinetic-type reading under motion, Arabic kinetic typography practice, camera-feel numbers, paper-flutter parameters in air, film hitstop frame counts (see §10).
