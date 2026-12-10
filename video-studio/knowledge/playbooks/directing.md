# Directing playbook — camera, staging, composition, light as story, editing rhythm

> Scope: how a director/DP/editor turns a script beat into staging, shot size, angle, lens, move, light and cut — in 3D (Blender), 2D motion graphics with a virtual camera, and live action. Produced with `00-methodology/EXPERTISE-PROTOCOL.md` on 2026-12. Consumers: studio-director, visual-direction, cinematography, blender-3d, motion-design-code, hybrid-previz-to-ai, editing-assembly, qc-review, video-scriptwriting (intake).

## 0. Phase A — decision map (written before search)

### 0.1 Application contexts
- 3D animation / CG (Blender): camera is free and weightless by default → the job is to give it a motive, an operator and physics.
- 2D motion graphics with a virtual camera (Remotion/AE): flat layers → the job is depth (multiplane parallax), motivated pushes, impact shake, on-model framing.
- Live action: camera has weight already → the job is choosing when to move, staging, coverage, light.
- AI video (generative shots): the model defaults to a slow drift push-in → the job is to specify one motivated move with speed and end frame.
- Vertical 9:16 deliverables: restage, not crop.

### 0.2 Decision questions (grouped by branch; answered in §3–§6)
A. Grammar
- DQ1 Given a beat (emotion + event), how do I pick shot size, angle, lens and move? (procedure)
- DQ2 When is a wide shot needed, and when is "establishing" a waste?
- DQ3 Which lens for which feeling (wide intimate vs long voyeur), and how far is the camera from the subject?
- DQ4 How do I use depth of field to direct attention, and when does shallow DoF become a cliché?
- DQ5 Whose POV is the scene in, and how does it set camera height and proximity?
- DQ6 How do I keep screen direction and eyelines readable across cuts; when may I cross the line?
B. Movement
- DQ7 When must the camera move and when must it hold? What motivates each move?
- DQ8 What does each move (push, pull, truck, crane, pan/tilt, orbit, handheld) do to the viewer?
- DQ9 How fast, and with what ease curve, should a camera move start and stop?
- DQ10 How do I make a CG camera feel operated: weight, lag, overshoot, imperfect framing, noise?
- DQ11 When to combine moves, and how to avoid a "roller-coaster" camera?
- DQ12 What camera personality (observer / participant / omniscient) fits the piece, and how do I keep it consistent?
- DQ13 How do I use the move to reveal (what must be hidden first)?
C. Staging
- DQ14 Move the subject or move the camera?
- DQ15 How do I stage in depth (FG/MG/BG) and use foreground elements?
- DQ16 How do I stage a crowd/swarm (flying books) so the eye has one subject?
- DQ17 How do I give an object (a book, a page, a flame) character and intention without a face?
D. Composition
- DQ18 How do I use Block's contrast/affinity to build intensity?
- DQ19 How do I plan eye-trace across cuts (where the subject sits at the end of A and start of B)?
- DQ20 When is a centred frame right and when is it the amateur default?
- DQ21 How do I plan an intensity curve over a 30–60 s piece?
E. Light
- DQ22 How do I motivate light and change it as a story beat?
- DQ23 Which key:fill ratio and separation for which mood; how do I avoid flat CG light?
F. Coverage / sequence
- DQ24 How do I build a sequence: establish, develop, climax, release; progression of scale?
- DQ25 How do I set a pattern and break it for the climax?
- DQ26 How many shots / which sizes for a 30 s piece?
G. Editing
- DQ27 When do I cut, and when do I move the camera instead?
- DQ28 Where exactly to cut (action, look, sound) and how many frames?
- DQ29 How long to hold a shot; how does shot length change across a piece?
- DQ30 Which transitions are acceptable; why are most cheap?
- DQ31 J/L-cuts, match cuts, smash cuts — when each?
- DQ32 How to end a piece (which frame, how long to hold)?
H. Virtual camera 2D
- DQ33 How do I make a 2D explainer cinematic and not slides?
- DQ34 Multiplane parallax ratios and push timing?
- DQ35 Camera shake as impact: amplitude, decay, when?
I. Camera in 3D
- DQ36 Which rig (aim/track, follow path, parented) for which shot?
- DQ37 Lens/sensor/focus settings; how and when to rack focus?
- DQ38 How to avoid the floaty CG camera (linear interpolation, perfect paths, constant speed)?
J. Delivery / intake
- DQ39 Vertical 9:16: reframe or restage?
- DQ40 What directing problems are visible in a script/shot list before production?

### 0.3 How to read this file
- Tags follow `00-methodology/RESEARCH-METHOD.md` §2. `T` = measured in this repo with a script (bpy 5.3.1 headless, numpy). Source keys in [brackets] resolve in the Appendix.
- **MUST** rules carry E4 or better (or E1/E2/T). **DEFAULT** rules are tunable starting points (E5/K).
- Numbers are operating parameters with their reason. Lens figures assume a 36 mm-wide (full-frame) sensor, Blender's default.

## 1. Taxonomy
Practitioners divide directing by the decision being made, not by tool. Leaf = what job it solves.

1. **Beat grammar (what the frame says)**
   - Shot size: how much of the subject the viewer must read — space/relation (wide), body/action (medium), face/intent (close), detail/clue (insert).
   - Angle and height: power and POV — eye level = equal; low = subject dominates or viewer is small; high = subject diminished or viewer omniscient; subject's eye level for a non-human hero (toy, book) = we live in its world.
   - Lens / camera distance: perspective is set by distance, framing by focal length — near + wide = participant, intimate, exaggerated approach; far + long = observer, compressed, voyeur.
   - Depth of field: a second framing inside the frame — selects the subject when the frame cannot.
   - Screen direction and the line: keeps a geography the viewer does not have to rebuild after each cut.
   - Eyelines and gaze: point the viewer's attention across the cut.
   - Point of view: whose experience the camera shares; sets height, proximity, what is withheld.
2. **Camera movement**
   - Kinds: pan/tilt (attention turns), dolly/truck (body travels, parallax), crane/boom (scale, status, revelation from above/below), push-in/pull-out (closing on / leaving an idea), orbit/arc (changing the relation between subject and background), handheld (a body in the scene), Steadicam/gimbal (a floating body that follows), drone (geography, omniscience).
   - Functions: follow (subject moves), reveal (information enters), escalate (tension rises), release (tension drains), relate (connect two things without a cut), reframe (keep composition as blocking changes).
   - Speed curve and inertia: how the move starts, cruises, lands; operator reaction and overshoot.
   - Personality: observer (tripod, distance, late), participant (handheld, close, reacting), omniscient (crane/drone, ahead of the action, knows where to be).
   - Secondary motion: breathing, handheld noise, parallax.
3. **Staging and blocking**: move the subject or move the camera; depth staging FG/MG/BG; entrances/exits; crowds and swarms with a hero hierarchy; directing non-human subjects (objects, pages, flames) so they have intention.
4. **Composition**: Block's seven components (space, line, shape, tone, colour, movement, rhythm) under contrast/affinity; the centre of interest; eye-trace within and across cuts; negative space; frames within frames; centred vs off-centre.
5. **Light as directing**: motivation (a source the story owns), key:fill ratio as mood, separation of subject from ground, practicals, light changes as beats, the colour script.
6. **Coverage and sequence design**: establish → develop → climax → release; scale progression; pattern and pattern-break; withholding.
7. **Editing and rhythm**: cut points (action, look, sound, blink); continuity cues; J/L, match, smash cuts; shot-length shape across the piece; holds; transitions.
8. **Virtual camera in 2D/motion graphics**: multiplane parallax, pushes on flat art, impact shake, explainer "camera", staying on-model.
9. **The camera in 3D**: rig hierarchy (path → pan/tilt head → camera), aim/track constraints, operator simulation (lag, overshoot, noise), lens/sensor/DoF, rack focus, physical plausibility, motion blur.
10. **Delivery framing**: 16:9 vs 9:16 restaging, safe areas; AI-video camera direction (one motivated move, speed and end frame stated).

## 2. Principles (≤12)
P1. **Every camera state is a decision with a motive.** Holding is a choice; moving is a choice. A move needs one of four motives: (a) the subject moves, (b) a character's attention or POV moves, (c) information must be revealed or hidden, (d) the emotional state changes. Therefore no default drift, no move "for production value", and no hold that is only inertia. [DEAK-H] "If the camera moves it's got to be for a reason"; [DEAK-HTTYD] "But why? Whose perspective are you following?" [E4]
P2. **One principal subject per moment.** Viewers' gaze synchronises on faces, speakers, sudden motion onsets and the single moving thing; when the target vanishes, gaze scatters [SMITH12][SMITH-TWBB, E1]. Therefore every frame has one hero; all else is subordinate in motion, tone, size, focus and timing. A swarm without a hero is a frame without a subject.
P3. **Intensity is contrast; calm is affinity.** Each visual component (space, line, shape, tone, colour, movement, rhythm) can be pushed to contrast (more intense) or held in affinity (less intense) [BLOCK, E4]. Therefore the climax is defined by what changes relative to before — including the camera's own movement: still → moving, slow → fast, smooth → handheld.
P4. **The camera has a person behind it.** A human camera has mass (it accelerates and settles), a reaction time (it follows what it sees, a beat late), intent (it chooses), and physical limits (no walls passed through, no 4x scaled Steadicam). [LK-ASC][IO-LIN][R1] [E4] Therefore a CG camera is built as a rig with lag, overshoot, low-frequency wander and human focus, inside physical limits.
P5. **Attention is handed across a cut, not reset.** A cue (motion onset, gaze, sound, pointing) sends attention; the cut delivers the target at the expected screen place and direction [SMITH12, SH08, E1]. Therefore cut on a cue, match the centre of interest across the cut, keep screen direction.
P6. **Scale carries the arc.** Within a scene shots go wide → close → pull back at the end [CUTTING16, E1]; close-ups are withheld until they mean something [IO-LIN, E5]. Therefore the biggest change of size (or the first close-up) is spent on the biggest beat.
P7. **Light is the second camera.** The eye goes to the brightest/most contrasting area after motion and faces [BLOCK][SMITH12]; a light change is a story event. Therefore light chooses the subject inside the frame and marks the turns of the story.
P8. **Set a pattern so that you can break it.** A camera language established early (locked, slow, symmetric) makes its violation at the climax legible [IO-LIN: two camera languages that swap and finally merge; BLOCK]. Therefore declare the rule per act before shooting.
P9. **Plausible beats possible.** "Doing impossible things gives your audience an excuse to disengage" [DEAK-HTTYD]; a fixed sun across shots "is something you would only see in a CG movie" [LK-ASC]. [E4] Therefore CG cameras respect a real rig's reach, speed and lens.
P10. **Rhythm is the shape of change over time.** Shots lengthen in setup, shorten and gain motion at the climax, calm in the epilogue [CUTTING16, E1]. Therefore plan shot length and motion as a curve, not a constant.
P11. **End on affinity.** The last image is the thesis: the simplest, stillest frame of the piece, held long enough to be read. Therefore never end on the busiest frame or on a move that has not landed.

## 3. Decision procedures

### DP1 — Beat → shot (size, angle, lens, move, light, cut)
Input: one script beat written as *event + emotion + whose experience*.
1. **Name the beat in one line**: "X happens; viewer feels Y; we are with Z." If Z is empty, choose a POV now (character, object, or omniscient narrator) — it decides height and distance.
2. **What must the viewer read?** Space/relation → wide. Body action → medium/full. Intent, decision, reaction → close (face, or the object's "face": the page edge, the flame). A clue → insert. Read only one thing per shot (P2).
3. **Angle/height from POV and power.** With Z at Z's eye level (for a book on a shelf: shelf height). Dominance → lower than subject. Vulnerability/overview → higher. Omniscience → overhead/crane. Keep height constant inside an act unless power shifts.
4. **Lens from intended relation** (distance first, focal length second): participant = close and wide-normal (24–35 mm); neutral = 35–50 mm; observer/voyeur/isolating = 65–135 mm from further away. Close-ups: ~40 mm is a comfortable default unless deliberately "intensely close" [DEAK-ARRI, E5]; avoid wide lenses on faces unless distortion is the point.
5. **Move or hold** → DP2. If move, pick the motive (table below) and the landing frame before the start frame.
6. **Light**: decide where the brightest/most contrasty point is (it must be the subject) and whether this beat changes the light (→ R-LT-03).
7. **Cut in/out**: name the cue that carries attention into this shot (motion, look, sound) and the cue that leads out (→ DP3).
Output: one shot line: `SIZE · ANGLE/HEIGHT · LENS/DISTANCE · MOVE(motive, start→land, duration) · LIGHT(subject key, change?) · IN-CUE / OUT-CUE`.

Motive → move table [E4 synthesis of DEAK-H, KATZ ToC, IO-LIN, SMITH12; numbers are defaults]:
| Motive | Move | Speed character | Lands when |
|---|---|---|---|
| Subject walks/flies | follow: pan, truck, Steadicam; camera starts a beat after the subject | matches subject, lags 4–6 frames | subject stops (overshoot + settle) |
| Character notices something | pan/tilt or push toward the object of attention | reactive: quick start | the object is framed |
| Information must arrive | reveal: truck past a foreground wipe, crane up/down, pull-out | slow enough to read | the new information is composed |
| Tension rising, nothing visible changes | slow push-in on the subject | barely perceptible, steady | at the decision/realisation (or cut before landing) |
| Isolation, aftermath, consequence | pull-out / crane up | slow | subject small in space |
| Chaos/loss of control | handheld participant | irregular, late | never quite settles |
| Relationship between two things | arc or truck that changes overlap of FG/BG | moderate | the two are aligned in one composition |

### DP2 — Move or hold?
1. Is there a motive from the table? No → **hold** (locked, or "breathing" handheld if the camera language is human). Stop.
2. Would a cut do the job with less attention cost? (the new information is in a different place or scale ≥ ~2 sizes away) → **cut** (DP3).
3. Is the beat a stillness beat (dread, aftermath, awe, a held breath)? → **hold**; the hold is the contrast against moving shots around it (P3). Deakins: tension built "just by holding a shot" [DEAK-H].
4. Is the next/previous shot moving? Two adjacent moving shots with different directions or speeds cost eye-trace; prefer moving→moving cuts when direction/speed match (Dmytryk: begin and end with continuing action) or moving→hold as punctuation.
5. If moving: one primary move per shot (combined moves only when the combination is one gesture, e.g. crane-up + pan that follows one rising object). AI video: one camera move per shot is also the vendor guidance [research/02 C-02-023, C-02-030, E2].

### DP3 — Cut or move the camera?
- **Cut** when: the new view is a different scale/angle step (≥30° or ≥ one shot-size step — smaller reads as a jump [NESKY][K continuity convention, E4]); time is skipped; a cue (look, sound, motion onset) sends attention off-screen; rhythm needs acceleration.
- **Move** when: the connection between two things in one space is the point (cause and effect in one frame is more credible than across a cut); the subject's path is the event; you want the viewer to feel continuous time (dread, discovery); the long take is the pattern you will break at the climax.
- **Staging instead of either** when the actors/objects can bring the new subject to the camera (Bordwell: staging can shift focus just as cutting does) [BORDWELL, E4 with SMITH-TWBB].

### DP4 — Lens and distance (full-frame 36 mm; horizontal FOV computed [T, research/02 C-02-001..005])
| Job | Focal length | H-FOV | Camera distance logic |
|---|---|---|---|
| Geography, interior wide, participant in space | 20–28 mm | 84°–66° | close to FG objects so depth layers separate; keep verticals straight (camera level) or the room leans |
| Standard / medium, "the room as a person sees it" | 32–40 mm | 59°–48° | conversational distance; Deakins-style standard 32–35 [E5] |
| Close-up, emotional | 40–65 mm (40 default) | 48°–31° | close enough that the face/object fills; longer if isolating |
| Isolate, compress, voyeur, telephoto pursuit | 85–135 mm | 24°–15° | far away; background flattens into tone; camera shake magnifies ∝ focal length |
| Insert / macro detail | 50–100 mm | 40°–20° | DoF very thin at close focus — plan the focus plane |
Rule of thumb: perspective (how big FG is relative to BG) is chosen by distance; then the focal length frames it. Changing lens without moving the camera only crops.

### DP5 — Camera personality per piece/act
Choose one per act and write it down: **observer** (locked or tripod pans, distance, late reframes, symmetrical affinity), **participant** (handheld or Steadicam close, reacting late, imperfect focus), **omniscient** (crane/drone, ahead of the action, perfect focus, smooth). Change personality only at an act boundary or for the climax (P8). Pixar's *Inside Out*: real-world camera = imperfect (lens distortion, focus mistakes, handheld/Steadicam); mind-world camera = perfect studio dolly/crane; Act II real-world camera loses spatial movement (tripod pans only) as the girl withdraws; Act III the languages swap; resolution blends them (Steadicam into crane) [IO-LIN, E5→E4 with WOL].

### DP6 — Intensity curve for a 30–60 s piece
1. Draw story intensity 0–10 per beat (setup low, rising, peak at ~70–85 % of runtime, drop at the end).
2. Assign each Block component a contrast/affinity plan per act (table). At minimum: movement (camera still → moving → still), rhythm (shot length long → short → long), tone (contrast low → high → lower), space (flat/deep), colour.
3. Map shot length: setup shots longest; shortest shots in the first part of the climax; epilogue lengthens again [CUTTING16, E1]. Darkest point just before the climax, brightening through it [CUTTING16, E1] (for fire stories the "brightening" is the fire itself).
4. Spend the strongest contrasts once: the first handheld, the first close-up, the first fast cut, the first move toward camera.
5. Check: plot the planned values; the visual curve should track (or deliberately counterpoint) the story curve; a flat line anywhere > 25 % of runtime needs a reason.

### DP7 — Staging a swarm/crowd (flying books, birds, debris, particles)
1. Choose the hero (one object) and give it a story function (it causes the next beat).
2. Build a hierarchy: hero (1) → lieutenants (3–7, near the hero, follow it) → mass (everything else).
3. Make the mass coherent (common direction = one group) and make the hero differ in **one** strong dimension at a time: direction, speed, colour/value, size, focus, or light. Motion-direction difference is selected pre-attentively [MOTION-POP, E1]; only one common-fate group is easily attended at a time [MOTION-POP, E1].
4. Camera follows the hero (P4 lag); the mass passes the lens as FG/BG layers.
5. Progression: one → few → many → shape (vortex/ring) → hero acts → collapse. Each step gets its own shot or its own moment.
→ Recipe R3.

### DP8 — Transition choice
Default = straight cut. Choose another only if its meaning is wanted:
- Dissolve = time passes / thoughts link; its length suggests the time [ADOBE-TT, E5]. "When you can't solve it, dissolve it" is the editing-room warning against using it as a patch [MACMILLAN, E5].
- Fade to/from black = chapter boundary, end.
- Match cut = two things are equated (shape/motion/sound match) — use once or twice per piece.
- Smash cut = contrast of intensity (loud→silent, chaos→still) — the cut itself is the beat.
- Whip pan / zoom / glitch transitions: only when the camera language is already whippy (participant, comedy, music video). A whip pan scatters gaze (optokinetic reflex) while a match-action cut deposits attention in place [SMITH12, E1].

### DP9 — 9:16: reframe or restage?
1. Is the shot a single subject whose action is vertical or static (a face, a standing figure, a flame, shelves)? → **reframe** (new camera on same blocking; recompose headroom and lead room).
2. Is the action lateral (walk across, two-shot side by side, horizontal flight)? → **restage**: turn lateral relations into depth relations (one in FG, one in BG along the lens axis), turn trucks into cranes/tilts, turn pans into tilts.
3. Is it a wide geography shot? → design a vertical wide (verticals, stairs, shelves, sky), or replace with two vertical shots.
4. Keep subject size roughly equal across both versions [PANAVISION, E5]; compose inside platform safe zones [research/02 C-02-031..032, E5·V3].
→ Recipe R6.

### DP10 — Making a CG camera feel operated (summary; parameters in R2)
1. Build the rig as a real one: `root` (dolly/crane path) → `head` (pan/tilt; aim constraint lives here) → `camera` (operator noise and lens). Never put noise on the same object as a Track To/Damped Track constraint [T2].
2. Animate the motivating action first; then animate the camera *reacting* to it: start 4–6 frames after the cue, accelerate over 8–16 frames, land with 2–5 % overshoot and a 8–16 frame settle.
3. Aim at a target that is the subject delayed (reaction lag), not the subject itself.
4. Add low-frequency wander matched to the operator type (tripod, handheld still, walking, running) using measured values (R2 table).
5. Pull focus by hand-like keys: start after the cue, ease, land before the line/beat peaks.
6. Keep within physical rig speed/reach; enable motion blur (shutter 0.5 = 180°).

## 4. Rules
Format per protocol. **MUST** = E4 or better. **DEFAULT** = tunable starting point.

### 4.1 Beat grammar (GR)

RULE GR-01 [MUST]: Fix whose experience each scene is in, and set camera height and distance from that POV.
  Cue: shot list says "WIDE", "MCU" with no "we are with…"; camera heights vary shot to shot with no change of power.
  Action: write the POV per scene (character / object / omniscient). Camera height = POV's eye height (a book's hero shots at shelf or desk height; a child's at 1.0 m; omniscient = above). Change height only when power or POV changes.
  Why: the viewer's body is placed by the camera; a consistent POV lets the viewer feel with someone instead of surveying a set.
  Boundary: montage, title sequences and pure spectacle inserts may be omniscient; say so explicitly.
  Contrast: ✓ *How to Train Your Dragon* — Deakins kept asking "But why? Whose perspective are you following?" / ✗ library-burn v1: six heights (0.4–1.5 m) chosen per shot for view, none tied to a subject.
  Check: Can the reviewer name, for each scene, whose experience the camera shares?
  Source: [E4] DEAK-HTTYD (DeBlois quoting Deakins); IO-LIN (camera language per world/character); KATZ (POV chapter, ToC only).

RULE GR-02 [MUST]: Read one thing per shot, and size the shot by that thing.
  Cue: a frame where two subjects of equal size, brightness and motion compete; a wide shot carrying a small but crucial action.
  Action: name the one thing to read; choose the size where it is the largest/most contrasting element (insert for a clue, close for intent, medium for action, wide for relation). Screen size ∝ importance at that instant.
  Why: viewers' gaze converges on one principal action (attentional synchrony); a second equal candidate splits the audience [SMITH-TWBB].
  Boundary: deliberate search shots (the viewer is meant to hunt, e.g. a Where's-Waldo beat) — then hold longer.
  Contrast: ✓ the original script's S2 insert: the one page lifting / ✗ a wide in which the first book slides out 1 cm at 20 mm lens — invisible.
  Check: Can you point to the single subject of each frame within 1 s?
  Source: [E1] SMITH12, SMITH-TWBB; [E4] T&J staging "one idea at a time"; HITCH (image size vs importance, E5).

RULE GR-03 [DEFAULT]: Choose distance for the relation, then the focal length for the framing; default close-up ≈ 40 mm.
  Cue: a close-up made with a 20–24 mm lens from 0.5 m (nose/edge balloons), or a "big" wide made by pulling far back on 85 mm (space flattens).
  Action: participant: 24–35 mm close to subject and FG; neutral 35–50 mm; isolate/observe 85–135 mm from far. Close-ups 40–65 mm. Use DP4 table.
  Why: perspective (relative size of near and far) depends on distance only; focal length only crops.
  Boundary: deliberate distortion (horror, comedy, subjective panic) or a POV that is physically close (a book seen from the next book).
  Contrast: ✓ Deakins: "A 40 mm is very comfortable… for a close-up, unless you're going intensely close"; "I don't like shooting close-ups of people on wide lenses" / ✗ AI stills of faces with phone-selfie perspective.
  Check: Is the lens choice explainable as "near/far relation", not "to fit more in"?
  Source: [E5] DEAK-ARRI; LK-ASC (needed to get close to animals, not only long lenses); computed FOVs [T].

RULE GR-04 [MUST]: Keep screen direction and eyelines across cuts; cross the line only on screen or on purpose.
  Cue: a flight left→right, cut, same flight right→left; two characters both looking screen-left in their singles.
  Action: draw the line of action per scene; keep all setups on one side. To cross: move the camera across the line within a shot, cut to a neutral (on-axis) shot, or let the subject change direction on screen.
  Why: viewers keep only "where things are relative to each other"; a reversed direction forces a corrective saccade against the covert shift the eyeline created [SMITH12].
  Boundary: intentional disorientation (the moment the world breaks) — once, and signalled.
  Contrast: ✓ Blade Runner owl exit/entry keeps direction; *Inside Out* keeps Riley and Joy looking the same way across world-cuts (the opposite version was tested and dropped) / ✗ Requiem for a Dream crosses the line in the first close-up (eyelines don't match).
  Check: Does every moving subject keep its screen direction across each cut in a sequence?
  Source: [E1] SMITH12; [E5] IO-LIN (Collider).

RULE GR-05 [DEFAULT]: Use depth of field to select the subject only when staging and light cannot; pull focus only on a cue.
  Cue: every shot at f/1.4 "for cinematic"; or a crowded frame where the subject is not separable by value or position.
  Action: set f-stop per shot: wides f/4–f/8 (space readable), mediums f/2.8–4, close-ups/inserts f/2–2.8. Rack focus only when attention must move between depths and a cue (look, sound, motion) motivates it.
  Why: DoF is a second frame; overused it flattens all shots into the same look and hides the space you built.
  Boundary: vertical 9:16 where the frame cannot exclude — DoF does more work there [PANAVISION].
  Contrast: ✓ rack from the page to the lamp flame as the page drifts toward it / ✗ constant shallow bokeh on wides of a library whose shelves are the setting.
  Check: Does each shallow-focus shot have a reason other than "looks cinematic"?
  Source: [E5] PANAVISION; BB; [K] optics.

### 4.2 Camera movement (MV)

RULE MV-01 [MUST]: Write the motive and the landing frame for every move before animating it.
  Cue: shot list moves written as "slow dolly in 1.2 m", "orbit 40°" with no "because".
  Action: for each move write `motive (subject moves / attention moves / reveal / emotional shift) → start frame → landing composition → duration`. No motive → hold.
  Why: an unmotivated move is noticed as a camera move; a motivated move is felt as attention. Deakins: "If the camera moves it's got to be for a reason"; he dreads hearing that someone liked a move, because it means it was noticed.
  Boundary: title/abstract pieces where the camera *is* the subject; still, write its motive (rhythm, music).
  Contrast: ✓ the camera tilts up because the books burst upward / ✗ library-burn v1: S1 drifts 1.2 m, S2 5 cm, S5 11 cm, S7 33 cm — none tied to an event.
  Check: Can each move be justified in one clause starting with "because"?
  Source: [E4] DEAK-H; DEAK-HTTYD; NFS-DEAKINS (one practitioner, three venues) + IO-LIN (independent: every camera choice derived from story structure); KATZ ToC (moving camera chapters).

RULE MV-02 [MUST]: A following camera starts after the subject and catches up; it never anticipates unless it is omniscient.
  Cue: subject and camera start on the same frame, or the camera starts first; subject perfectly centred during the whole move.
  Action: start the camera 4–6 frames (24 fps) after the subject's motion onset; let framing error grow during acceleration (subject drifts toward the frame edge), then recover; land with overshoot (CG-03).
  Why: viewers' (and operators') attention moves to a new event ~200 ms after its onset [SMITH12]; a camera synced to the frame reads as motion control, i.e. as computer.
  Boundary: omniscient language (crane ahead of the action, drone establishing), motion-control VFX plates, and planned reveals where the camera leads into a space the subject will enter.
  Contrast: ✓ *The Lion King* (2019): a real dolly grip and focus puller operated the virtual camera because a computer dolly "never felt right" / ✗ a CG follow-cam parented to the subject: zero error, zero life.
  Check: In a follow shot, does the subject move before the camera does?
  Source: [E4] LK-ASC; IO-LIN ("capture it instead of just programming it"); [E1] SMITH12 (≈200 ms attention latency).

RULE MV-03 [DEFAULT]: Spend the slow push-in on a realisation, at most once or twice per sequence.
  Cue: three or more consecutive shots that slowly push in (or drift) with no event.
  Action: hold or use a different motive for most shots; reserve the push-in for the one beat where a character/object "understands" or the threat grows unseen; land it or cut before it lands at the beat.
  Why: contrast/affinity — a push used everywhere becomes affinity (no intensity); a single push against still shots carries the beat. Constant slow drift is also the default of generative video, so it reads as AI.
  Boundary: documentary/explainer pieces with a deliberate "breathing" language (very slow, constant) — then breathing is the pattern and a hold is the break.
  Contrast: ✓ a push on the lamp as the page approaches / ✗ AI clips that "slowly push in" on every subject, even when prompted to stay still.
  Check: Do fewer than a third of the shots push in, and is each push tied to a named beat?
  Source: [E4] BLOCK (contrast/affinity); [E5] DESCRIPT-FB, HN-AICAM (unprompted drift); DEAK-SKYFALL (slow moves to raise tension).

RULE MV-04 [MUST]: Keep pans and fast lateral moves below the judder limit, or make them true whips with motion blur.
  Cue: a 24 fps pan/orbit where vertical edges (shelves!) stutter.
  Action: at 24 fps with 180° shutter, take ≥ ~7 s for an object to cross the full frame width. Faster: turn on motion blur (CG: shutter 0.5) and commit to a whip (≤ ~8–12 frames) whose start and end frames are composed.
  Why: frame-rate sampling of high-contrast edges produces judder; detail-rich verticals (shelves, columns) are worst.
  Boundary: higher frame rates, low-contrast scenes, heavy motion blur, tracking a subject that stays fixed in frame (background blurs, subject stays sharp).
  Contrast: ✓ slow lateral truck along shelves taking 8 s / ✗ a 40° orbit in 6 s around high-contrast shelves on 28 mm.
  Check: Does any non-whip move push an edge across the frame in under ~7 s?
  Source: [E4] RED; SONY; PREMIUMBEAT (≥8 s) — three practitioner/vendor sources agree within 5–8 s.

RULE MV-05 [DEFAULT]: Orbit only to change the relation between subject and background; never as a turntable.
  Cue: an orbit around something that does not change meaning as the background changes.
  Action: use an arc when (a) the subject must be shown surrounded, (b) the background must change from one meaning to another (safety → threat), (c) two subjects must come into alignment. Keep arc speed under MV-04, give it a follow motive (orbit because the subject circles) and land.
  Why: an orbit is the product-render default; it displays the model instead of telling the beat.
  Boundary: product and object-reveal films where showing form is the brief.
  Contrast: ✓ camera circles with the fire ring as it closes around the desk / ✗ v1 S6: 40° orbit + 1 m rise while the flock does its own thing.
  Check: Does the background at the end of the arc mean something different from the start?
  Source: [E5] CREATIVEBLOQ ("impossible shot" tell); [K] common product-render convention.

RULE MV-06 [MUST]: Keep CG moves inside what a real rig could do.
  Cue: camera passes through shelves/walls; a "handheld" travelling 5 m/s; a crane rising 10 m in a second; a Steadicam whose small movements are scaled up 4×.
  Action: pick the rig the shot would use (tripod, dolly, crane, Steadicam, handheld, drone, car) and keep its speed, reach and height. Clear obstacles the way a crew would (go around, or remove the wall/"wild" the set between setups — never pass through visibly).
  Why: impossible moves remind the viewer they are watching CG; Deakins: impossible things "give your audience an excuse to disengage".
  Boundary: stylised/magical cameras declared as a language (the mind-world in *Inside Out*), or POV of a flying hero.
  Contrast: ✓ *The Lion King* drone pilot kept a wide berth around a tree "as a real aircraft would"; Steadicam scaled 1 ft→4 ft "didn't feel right" so they used a dolly "magic carpet" / ✗ camera threading between books in mid-flight at 3 m/s with no shake.
  Check: Could a named real rig and crew have made this move?
  Source: [E4] LK-ASC; DEAK-HTTYD; CREATIVEBLOQ.

RULE MV-07 [DEFAULT]: Use handheld for a character's instability, not for generic "energy".
  Cue: handheld on every action shot; or handheld appearing in a still, safe moment.
  Action: tie handheld to a state (being unsupported, panic, surprise, presence in the room). Introduce it at a turn and keep it until the state resolves.
  Why: handheld is a body in the scene; used as a state it is a language that can be broken (P8).
  Boundary: films whose whole language is vérité (*Rogue One*, *Battlestar Galactica*) — then the lock-off is the break.
  Contrast: ✓ *Inside Out*: handheld only when Riley runs away on the bus, "she doesn't feel supported" / ✗ handheld noise on a slow, contemplative library aisle.
  Check: Is every handheld shot tied to a named state change?
  Source: [E5] IO-LIN; WOL (snippet); R1 (handheld as a deliberate whole-film language).

RULE MV-08 [DEFAULT]: Combine moves only when they are one gesture.
  Cue: dolly + orbit + rise + zoom in one shot with separate timings.
  Action: one primary move; secondary axes only to keep the primary subject composed (a pan that keeps a rising object in frame during a crane). Stagger: the secondary axis starts 2–6 frames after the primary.
  Why: multiple independent curves read as a programmed path; an operator thinks in one intention.
  Boundary: long oners where the camera travels through several staging positions — then each segment has one primary.
  Contrast: ✓ crane up + tilt down to keep the open book in frame as the camera rises / ✗ orbit + rise + aim drift with three unrelated eases.
  Check: Can the move be described as one verb?
  Source: [E5] R-AI-vendor guidance one move per shot (research/02 C-02-023/030, E2 for AI only); [K].

### 4.3 The camera in 3D (CG)

RULE CG-01 [MUST]: Build the CG camera as a rig and never put operator noise on an object that carries an aim constraint.
  Cue: a camera with a Track To / Damped Track constraint and Noise modifiers on its own rotation F-curves.
  Action: hierarchy `cam_root` (location: dolly/crane path) → `cam_head` (Damped Track/Track To to an `aim` empty) → `camera` (local rotation noise, lens, focus). Noise on `camera.rotation_euler`, aim on `cam_head`.
  Why: the constraint overwrites the object's rotation; measured: Track To + rotation noise of Strength 0.05 → yaw variation 0.0°; same noise on a child of the tracking empty → 1.66° p-p.
  Boundary: noise on *location* survives a Track To, but translation noise alone reads as vibration, not as an operator's head.
  Contrast: ✓ rig hierarchy (R2) / ✗ library-burn S3 "slight handheld": noise (Strength 0.003) on a Track-To camera — it had no effect at all.
  Check: Does any constrained camera object carry rotation noise?
  Source: [T·V2·bpy5.3.1] scratchpad track_test.py (this repo, 2026-12).

RULE CG-02 [MUST]: Calibrate camera noise to measured human motion — mostly slow wander, little jitter.
  Cue: noise with Scale < 6 frames (buzzing), the same noise on every shot, or amplitudes far below/above a real operator.
  Action: use the R2 table (from captured real handheld). Blender Noise modifier on a rotation F-curve (radians): RMS ≈ 7.0° × Strength, peak-to-peak ≈ 38° × Strength; spectral centroid ≈ fps / (1.6 × Scale) Hz. Still handheld close-up: Strength 0.02–0.04, Scale 25–35 (≈0.3–0.5 Hz), plus a jitter layer Strength 0.004–0.006, Scale 5–7. Different phase per axis.
  Why: in captured handheld the energy below 1 Hz (breathing, balance) is 5–15× larger than the energy above 1 Hz for a standing operator; vibration-like high-frequency noise reads as a broken rig, not a person.
  Boundary: running, vehicle, impact: energy moves to 1.5–3 Hz (R2 table). Tripod shots: Strength ≤ 0.01 or none.
  Contrast: ✓ Camera Shakify-style captured motion / ✗ Strength 0.003 (0.02° RMS: ten times quieter than the calmest captured handheld) or Scale 2 (3–6 Hz buzz).
  Check: Is the noise's dominant period longer than ~1 s for a standing operator?
  Source: [T·V2·bpy5.3.1] noise_test.py calibration; [T·V1] spectral analysis of CC0 captured shakes in Camera Shakify (SHAKIFY).

RULE CG-03 [DEFAULT]: Give reactive moves lag, acceleration, overshoot and settle.
  Cue: camera starts at full speed or stops dead; or two-key Bezier with symmetric ease on a move that reacts to an event.
  Action: start 4–6 frames after the cue; accelerate over 8–16 frames; overshoot the landing by 2–5 % of the move (pan: 1–2° on a 40° pan); return over 8–16 frames with a smaller counter-swing (≤ 1/4 of the overshoot). For planned (dolly-track) moves: no overshoot, but ease-out longer than ease-in.
  Why: mass and reaction make a camera human; the overshoot is the operator correcting — it signals that someone is "finding" the frame.
  Boundary: omniscient/mechanical languages (motion control, the "mind world") — symmetric ease, no overshoot, on purpose.
  Contrast: ✓ tested rig: 4-frame lag, 1.65° overshoot on a ~41° pan, settle 16 frames, max framing error 4.6° during the move / ✗ default 2-key auto-clamped Bezier: perfect, symmetric, "floaty".
  Check: In reactive moves, is there a visible catch-up and a small settle?
  Source: [T·V2·bpy5.3.1] operated_cam.py (values are defaults [E5]); [E1] SMITH12 (≈200 ms reaction); [E5] ANIM-MENTOR (overshoot hold, moving hold).

RULE CG-04 [MUST]: Never animate a camera with linear interpolation or with one uniform ease curve for every move.
  Cue: constant speed with abrupt start/stop; every move in a film with the identical speed profile.
  Action: Bezier with hand-shaped handles per move; vary ease length with the motive (reactive: short start, long settle; reveal: long start, short land into a hold; follow: speed-matched cruise). If a cut lands mid-move, the move should be at cruise speed at the cut (no ease visible).
  Why: a camera without ramping "starts and stops abruptly, without any of the natural ramping up and down that would occur with a human cameraperson"; identical eases are the fingerprint of a template.
  Boundary: intentionally robotic POVs (a machine's camera).
  Contrast: ✓ S4 tilt-up that starts late and fast, settles slowly at the top / ✗ seven shots each with the same two-key ease from frame 1 to the last frame.
  Check: Do moves differ in speed profile according to their motive, and are cut-through moves at speed at the cut?
  Source: [E4] DIGITAL-MATTE (O'Reilly excerpt); TOONBOOM-DOC (constant pace, abrupt stop); CREATIVEBLOQ / NFS-ROBOTS ("too smooth and calculated").

RULE CG-05 [MUST]: Pull focus like a focus puller, not like an autofocus.
  Cue: focus locked to an object (perfect at all times) or focus interpolated linearly in metres.
  Action: key `dof.focus_distance` by hand: start 2–4 frames after the cue (look, line, motion), take 8–24 frames (slow brooding = long, alarm = short), land just before the beat peaks. Interpolate in diopters (1/distance): add one middle key at d_mid = 2/(1/d1 + 1/d2) so the visible blur changes evenly. Allow a slight lag behind a moving subject (≈ 1–3 frames soft) in participant shots.
  Why: blur ∝ |1/d − 1/s|; a linear-in-metres pull spends most of its time near the far focus. *Lion King*: computer focus "never felt right" — they brought the DP's real 1st AC to pull by hand.
  Boundary: omniscient/mechanical language; inserts where the focus must be perfect for legibility.
  Contrast: ✓ rack from foreground page (1.2 m) to the lamp (4 m) in 14 frames after the page starts to drift / ✗ `focus_object` locked on the page for the whole shot.
  Check: Does every focus change start after a visible cue and ease in/out?
  Source: [E4] LK-ASC; BB ("closer focus → pull faster", speed matched to scene); IO-LIN (focus-pulling mistakes as language); [K] thin-lens optics for the diopter interpolation.

RULE CG-06 [MUST]: Turn on motion blur for every moving CG camera (shutter 0.5 = 180° unless a look demands otherwise).
  Cue: crisp strobing edges during pans, especially shelves, text, particles.
  Action: Cycles/EEVEE motion blur on, shutter 0.5; keep camera blur on (not only object blur).
  Why: without blur, movement at 24 fps strobes (MV-04); *Spider-Verse* had to invent other solutions because removing blur constrains camera moves.
  Boundary: stylised stepped animation where strobing is the style — then restrict moves.
  Contrast: ✓ blurred whip into the vortex / ✗ razor-sharp shelves stepping across frame.
  Check: Is motion blur enabled on every shot with camera motion?
  Source: [E4] RED; CB-SPIDERVERSE; research/02 C-02-008.

RULE CG-07 [MUST]: Cheat light per shot like a DP; never leave one global sun for every setup.
  Cue: identical key direction relative to the world in every shot, regardless of camera direction; faces/heroes in their own shadow in reverse angles.
  Action: per shot, rotate/raise the key (sun, moon shafts, practical position) a few degrees to model the subject and keep the background shaped; keep the motivated direction plausible across cuts.
  Why: Legato: a fixed sun across shots "is something you would only see in a computer-generated movie"; live-action DPs relight each setup.
  Boundary: continuous long takes; time-lapse/sun-path stories.
  Contrast: ✓ *The Lion King* moved the sun on virtually every shot / ✗ one moon light chosen for the master wide and reused for inserts where it backlights the hero page into a silhouette.
  Check: Has each shot's key been checked for the subject's modelling in that camera?
  Source: [E4] LK-ASC; DEAK-CB (imitate the stylised light of a set, not "natural" light).

### 4.4 Staging and blocking (ST)

RULE ST-01 [MUST]: Move the subject before you move the camera; let the camera reframe the blocking.
  Cue: static subjects with a travelling camera providing all the motion.
  Action: block the subject's path first (entrances, exits, approaches to camera, crosses); then decide whether the camera holds, pans, or follows. Prefer actions toward/away from the lens (depth) over across the frame.
  Why: a subject moving through a still frame is the strongest attention cue; camera movement without subject movement reads as display.
  Boundary: inanimate reveal shots (landscape, set establish) — the move is the only motion; give it a reveal motive.
  Contrast: ✓ Spielberg's "oners": restrained camera, active blocking that changes shot size without a cut / ✗ library-burn S1: nothing moves except dust; camera drifts.
  Check: In each shot, does something in the scene move before or more than the camera?
  Source: [E4] ZHOU (S4 via NFS summaries); BORDWELL; SMITH-TWBB (staging alone steered gaze in a static long take).

RULE ST-02 [MUST]: Stage in depth: at least two planes between camera and background in every wide, and use foreground to sell scale and parallax.
  Cue: wides of empty floor or air between camera and subject; CG camera "floating" in space.
  Action: place FG (out-of-focus shelf edge, chair back, a book on the desk, a hanging lamp), MG (subject), BG (shaped by light). Move the camera relative to FG so parallax appears. Use FG as a natural wipe for reveals.
  Why: depth cues (overlap, parallax, size change, aerial perspective) make a deep space; deep space with movement is more intense than flat space [BLOCK].
  Boundary: deliberately flat compositions (symmetry, tableau, graphic 2D) used as a contrast to deep shots.
  Contrast: ✓ a desk-lamp in soft FG with the aisle and window behind / ✗ a wide from the middle of an empty aisle.
  Check: Does every wide have a FG element within the nearest third of the depth?
  Source: [E4] BLOCK (deep vs flat space) + mechanism (overlap and motion parallax are depth cues); WILLAMETTE (FG/MG/BG terms after Block); LK-ASC (DP altered terrain/trees to improve the shot). The principle is MUST; "nearest third" is a DEFAULT parameter [K].

RULE ST-03 [MUST]: In a crowd or swarm, give the eye one hero and subordinate the mass.
  Cue: hundreds of equal objects with random directions and equal brightness; the viewer's eye "swims".
  Action: DP7: hero + 3–7 lieutenants + coherent mass. Mass: one dominant direction (common fate), lower contrast/value, motion blur, less saturation, often out of focus. Hero: differs on one strong axis (direction/speed/value/colour/size/focus/light) and is what the camera follows. Background members "move little enough to be alive… but not so as to be distracting".
  Why: when one thing moves differently, all viewers look at it; motion direction is selected pre-attentively; viewers attend one common-fate group at a time.
  Boundary: a beat whose meaning is overwhelm ("the world is chaos") — hold it short, then return to the hero.
  Contrast: ✓ one red-bound book banking against the flow while the brown mass wheels / ✗ library-burn v1 S4/S6: "one undifferentiated swarm".
  Check: Can a first-time viewer point to the same object in the swarm within 1 s?
  Source: [E1] SMITH-TWBB ("if there is only one point of motion… all viewers will look at the motion"); MOTION-POP (McLeod et al. 1991; Levinthal & Franconeri 2011); [E4] HALAS (multiple-character scenes); T&J.

RULE ST-04 [DEFAULT]: Give an object intention: anticipation, hesitation, look, reaction.
  Cue: objects that move from A to B with no change of speed and no "decision".
  Action: animate the object as a character: anticipation (a counter-move before the move), hesitation (a hold before commitment), orientation as gaze (the leading edge "looks"), and a reaction to the event (recoil from heat). The camera treats its leading edge as a face (frame its "look room").
  Why: the viewer reads intent from timing changes; uniform motion reads as physics, not as a beat.
  Boundary: pure physics shots (debris, ash) — let them be physical so the hero's intention contrasts.
  Contrast: ✓ the script's page "lifts, hesitates, turns" / ✗ books leaving shelves on a uniform delay ripple with identical arcs.
  Check: Does the hero object hold or change speed at least once at a decision point?
  Source: [E5] ANIM-MENTOR; T&J (staging, anticipation; via SIGGRAPH education page); [K].

### 4.5 Composition and eye-trace (CP)

RULE CP-01 [MUST]: Plan where the eye is at each cut: put the next shot's centre of interest where the eye already is, or cue it to where it will be.
  Cue: centre of interest jumping corner to corner across cuts without a cue; viewers "searching" after cuts.
  Action: mark the centre of interest on the last frame of A and first frame of B; align them (same screen region), or deliberately cue the jump (a look, a motion exiting toward the new location, a sound). Use the cut's location jump as an intensity tool: small jumps = affinity (calm), large jumps = contrast (agitation).
  Why: attention is carried across the cut; when the expectation is met within a few frames, continuity is perceived without effort; otherwise the viewer switches to effortful reconstruction.
  Boundary: shock cuts that want disorientation (pattern break at the climax).
  Contrast: ✓ Blade Runner: Deckard's descent → Rachael's face in the same screen location / ✗ subject top-left in A, bottom-right in B, no cue.
  Check: For each cut, is the B subject within ~1/6 of the frame of where the eye was (or explicitly cued)?
  Source: [E1] SMITH12 (citing Block's centres of interest across cuts); [E4] BLOCK; MURCH (eye-trace in the rule of six).

RULE CP-02 [MUST]: Plan contrast and affinity per visual component per act, and spend maximum contrast at the climax.
  Cue: every shot equally busy, equally contrasty, equally coloured; no difference between act 1 and act 3 frames in a contact sheet.
  Action: table rows = space, line, shape, tone, colour, movement, rhythm; columns = acts. Mark A (affinity) or C (contrast) and the means (e.g. line: horizontals act 1 → diagonals act 3; tone: low contrast → high; movement: still camera → handheld). Check the contact sheet against the table.
  Why: contrast increases visual intensity; affinity decreases it; the curve of visual intensity can support or counterpoint the story curve.
  Boundary: deliberate counterpoint (calm visuals over horror) — still planned.
  Contrast: ✓ *Inside Out*: Minnesota framed by horizontals (open); San Francisco by verticals that tighten as emotional intensity rises / ✗ library-burn v1: high contrast from the first frame to the last.
  Check: Does the contact sheet show a visible difference in at least three components between setup and climax?
  Source: [E4] BLOCK (book + course pages); IO-LIN (scale progression via line).

RULE CP-03 [DEFAULT]: Compose off-centre with lead room toward the look or motion; centre only with intent.
  Cue: every subject dead centre (the result of aim constraints pointed at the subject).
  Action: aim at an offset empty (subject at a third, lead room in the direction of gaze/travel). Use centred symmetry for iconic, confrontational or final frames, where stillness is the point.
  Why: centred-by-default is the signature of auto-aimed cameras and generative images; off-centre placement creates direction and tension.
  Boundary: Anderson-style symmetric worlds, vertical 9:16 single subjects (centre is often correct), the final thesis frame.
  Contrast: ✓ S7 original fix: book at −13° below centre (lower third) / ✗ Track To pointed at the hero's pivot in every shot.
  Check: Is each centred frame centred for a reason?
  Source: [E5] [K]; observed in library-burn log (S7 fix).

### 4.6 Light as directing (LT)

RULE LT-01 [MUST]: Make the subject the brightest or most contrasting area; remove competing highlights.
  Cue: a practical, window or fire brighter than the hero and away from it; burnt-out white core drawing the eye away from the hero.
  Action: build value hierarchy per frame: subject = peak contrast; secondary = mid; rest falls off (vignette, flag, darker BG). If a hot source must be in frame, put the subject next to it or against it.
  Why: bottom-up salience (bright lights, sudden onsets) competes with top-down interest; when the subject leaves or weakens, gaze goes to the bright lamp.
  Boundary: a cue light that is meant to draw the eye before the subject arrives.
  Contrast: ✓ the open book lit by the lamp's warm pool / ✗ v1 S6 burn core "near-white" pulling the eye off the flock and off any hero.
  Check: In a squint/blur test, is the brightest blob the subject?
  Source: [E1] SMITH12 / SMITH-TWBB (bright light vs faces); [E4] BLOCK (tone); KATATIKARN ToC ("directing the viewer's eye").

RULE LT-02 [MUST]: Give every light a story source and use light changes as beats.
  Cue: fill light from nowhere; light constant while the story turns.
  Action: list sources the story owns (moon, lamp, candles, fire). Plan light events: a source dies (candles snuffed: fear), a new source takes over (fire: loss of control), a source returns (the lamp pool in the aftermath: survival). Darken toward the moment before the climax.
  Why: viewers read light change as time/emotion change; popular films darken across complication/development and brighten through the climax.
  Boundary: stylised graphic pieces with abstract light.
  Contrast: ✓ library-burn v1 had a good one: wind snuffs the sconces in S4 so fire becomes the only warm light / ✗ constant moon-bounce fill everywhere "so it isn't dark".
  Check: Can the light plan be told as a sequence of story events?
  Source: [E4] LK-ASC (time of day, location, mood per scene); DEAK-CB; [E1] CUTTING16 (luminance arc).

RULE LT-03 [DEFAULT]: Darker and more contrasty than feels safe in CG, as long as the hero reads.
  Cue: CG frames with fill ≥ key, no black anywhere, shadows lifted to grey.
  Action: start key:fill at 4:1 (2 stops) for drama, 8:1 (3 stops) for night/threat, 2:1 for neutral; keep the hero's face/edge readable with a rim or a value step.
  Why: Deakins: animation tends to be over-lit; he asked for darker lighting on *Dragon* (animators worry about faces in shadow — solve with the hero's local key, not global fill).
  Boundary: comedy, children's explainer, brand pieces with a bright look by brief.
  Contrast: ✓ moonlit hall with one warm lamp pool / ✗ v1 first pass "+0.8 exposure, moon-bounce fill" to fix darkness globally.
  Check: Is there true dark in each night frame, with the hero still readable?
  Source: [E4] research/02 C-02-009 (ratios); [E5] DEAK-CB.

### 4.7 Coverage and sequence (SQ)

RULE SQ-01 [MUST]: Progress scale within a scene (wide → closer → pull back at the end) and withhold the closest size for the key beat.
  Cue: all wides; or close-ups from the first shot; or the same size repeated three times in a row.
  Action: map shot sizes per scene; the closest framing goes to the decisive beat (ignition, decision); end the scene by widening (consequence) or by the held close (if the thesis is intimate).
  Why: within scenes, popular films start wide, move in toward faces and pull back at the end; withholding a size gives it value when it arrives.
  Boundary: mystery openings that start on a detail and withhold geography.
  Contrast: ✓ *Inside Out*: Joy's tight close-ups withheld until late ("those close-ups represent adults… It's too close. Let's back off.") / ✗ three consecutive "WIDE" shots of the same space.
  Check: Is the tightest shot in each scene on its key beat?
  Source: [E1] CUTTING16; [E5] IO-LIN (Collider).

RULE SQ-02 [MUST]: Shape shot length over the piece: long in setup, shortest early in the climax, long again in the epilogue.
  Cue: equal shot lengths throughout; or the longest shot at the climax with nothing else changing.
  Action: plan a duration curve (R5). Climax: shorter shots + more motion; epilogue: calm, longer shots. A long take at the climax is allowed only if it is the pattern break (everything before was cut fast) and motion inside it peaks.
  Why: across 150+ films, shot durations increase and motion decreases through the setup; durations drop and motion rises in the first part of the climax; the end returns to calm.
  Boundary: one-shot films; deliberately counterpointed pieces.
  Contrast: ✓ 4.5 s → 3 s → 2.5 s → 1.5 s … → 6 s held ending / ✗ v1's "chaos (6 s hero)" as one long orbit while shots before were 3 s.
  Check: Is the median shot length of the climax the shortest of the piece?
  Source: [E1] CUTTING16; CUTTING-PACE (follow-up, 180 films).

RULE SQ-03 [MUST]: Establish a camera pattern early and break it once, at the climax.
  Cue: no declared language; or the language changing every shot.
  Action: write per act: personality (DP5), allowed moves, lens range, height. Break exactly one or two of these at the climax (locked → handheld; eye level → low; long lens → wide; still → whip). Resolve into a third state (or the first) in the epilogue.
  Why: a rule's violation is only felt if the rule was felt; Pixar built two languages that swap in Act III and merge in the resolution.
  Boundary: very short (< 15 s) pieces may have only one state and rely on cutting rhythm.
  Contrast: ✓ *Inside Out* camera structure / ✗ a piece where every shot uses a different move.
  Check: Can the camera rule of act 1 be written in one sentence, and is it broken at the climax?
  Source: [E4] IO-LIN; BLOCK.

RULE SQ-04 [DEFAULT]: Open on geography only if the next beat needs it; otherwise open on the hero or the anomaly.
  Cue: shot 1 = "WIDE establishing" by habit.
  Action: ask "does the viewer need the room's layout to understand shot 3?" If yes: wide, but with a hero placed in it and something moving. If no: open on the hero (the page), reveal the room later as a release/consequence.
  Why: an establishing wide with no subject is a frame without a subject (GR-02).
  Boundary: location-as-character films where the place is the hero.
  Contrast: ✓ open on the open book in the lamp pool, then reveal the infinite shelves / ✗ establishing aisle with dust motes and nothing to read.
  Check: Does the first shot contain the hero or the first anomaly?
  Source: [E5] [K].

### 4.8 Editing and rhythm (ED)

RULE ED-01 [MUST]: Never cut without a reason; cut "in movement".
  Cue: cuts at fixed intervals, on bar lines, or when the shot "runs out".
  Action: every cut either adds information, emphasises, re-establishes, compresses/expands time, or answers a cue. Prefer cuts during motion so the motion carries the eye; scenes begin and end with continuing action.
  Why: cutting in movement hides the cut (the motion captures attention and continues after it); a reasonless cut is noticed.
  Boundary: deliberate metric montage (music videos, trailers) where the rhythm is the reason.
  Contrast: ✓ cut as the first book leaves its shelf → wide where books burst / ✗ cut on silence between two static frames.
  Check: Can each cut's reason be named?
  Source: [E4] DMYTRYK (rules 1, 3, 5 via SDSU slides); MURCH.

RULE ED-02 [MUST]: Match-action cuts: cut at the onset of the action and keep it in the same screen location.
  Cue: a cut after the action is finished; or the action jumping screen position.
  Action: cut 1–3 frames after the motion begins in A; in B, the action continues at the same screen location and direction (overlap no more than the frames needed — avoid repeating the action).
  Why: match-action cuts are the hardest cuts to detect — a third were missed in feature clips; motion onset captures attention and the continuation guides it across.
  Boundary: jump cuts and repetition as style (impact repeats in action films).
  Contrast: ✓ page sweeps toward the lamp → cut on the sweep to the close of the chimney with the page entering same side / ✗ page reaches lamp, stops, cut.
  Check: Does each action cut land in motion, with the action at the same screen place?
  Source: [E1] SH08; SMITH12.

RULE ED-03 [MUST]: Cut on cues — look, sound, pointing — and deliver the target where the cue pointed.
  Cue: reaction cuts before the cue; cuts to sources the viewer did not hear or see referenced.
  Action: let the cue happen (a glance off-screen, a sound onset, a flame lean), cut 4–8 frames after it begins (24 fps), and place the target on the side the cue indicated. Lead sound across cuts (J-cut: next shot's sound 6–24 frames early; L-cut: previous sound continues).
  Why: viewers start shifting attention to a new speaker's location ~200 ms after speech onset; off-screen sound and gaze create the expectation that the cut fulfils.
  Boundary: surprise/shock cuts that must not be pre-cued.
  Contrast: ✓ the crackle of ignition precedes the cut to the flame / ✗ cut to the lamp, then the sound starts.
  Check: For each cut, is there a cue that predicts the next shot's subject and side?
  Source: [E1] SMITH12; [E5] frame counts are defaults.

RULE ED-04 [DEFAULT]: When undecided between two frames, cut long; shorten only for impact.
  Cue: shots trimmed to the bone so actions don't finish; or shots shorter than ~12 frames that carry information.
  Action: give a shot at least 2–3 fixations for its one subject (≈ 0.6–1.5 s) unless it is an impact flash; inserts with text/detail need longer.
  Why: fixations last ~200–500 ms; a shot shorter than that delivers one glance; Dmytryk: cut long rather than short when undecided.
  Boundary: chaos montage at the climax where incompleteness is the feeling — keep the hero's beats readable around it.
  Contrast: ✓ 1.2 s hits of embers between readable hero shots / ✗ 8-frame shots of new spaces at the climax.
  Check: Does every information-bearing shot last at least ~0.6 s?
  Source: [E4] DMYTRYK; [E1] SMITH12 (fixation 200–500 ms).

RULE ED-05 [MUST]: Use straight cuts by default; any other transition must carry a meaning.
  Cue: dissolves, whips, zooms, glitches, light leaks between most scenes.
  Action: apply DP8. Dissolve = time; fade = chapter/end; match cut = equation; smash cut = intensity contrast. Whip transitions only inside a whippy camera language.
  Why: flashy transitions used repeatedly draw attention to the editing; whip pans scatter gaze (OKR) unlike match-action cuts that deposit attention.
  Boundary: genre conventions (trailers, comedy, music video) — still once per idea, not per cut.
  Contrast: ✓ smash cut from the fire's roar to the silent ash shot / ✗ zoom-blur transition between every shot of a 30 s piece.
  Check: Is every non-cut transition justified by its meaning?
  Source: [E1] SMITH12 (whip pan vs match action); [E4] MACMILLAN (textbook), ADOBE-TT (dissolve = time; E5 vendor).

RULE ED-06 [DEFAULT]: Hold the ending: the last shot is the stillest, simplest, and at least ~2× the piece's median shot length.
  Cue: final shot is the busiest frame, or is cut away before the move lands, or fades during action.
  Action: end on affinity — locked or barely moving camera, one subject, low contrast; let the sound tail end inside the hold; fade only after the image has been read.
  Why: the epilogue returns to calm with longer shots; the last frame is what is remembered.
  Boundary: cliff-hanger endings (social teasers) that cut on the peak by design.
  Contrast: ✓ ash falling on the untouched book, held 5–6 s / ✗ ending on the fire peak with a fade.
  Check: Is the last shot the calmest of the piece and long enough to be read?
  Source: [E1] CUTTING16 (epilogue calm); [E5] [K].

### 4.9 Virtual camera in 2D/motion graphics (2D)

RULE 2D-01 [MUST]: Move a camera through layers (multiplane parallax), never scale a flat picture.
  Cue: Ken Burns-style uniform zoom/pan on a flat illustration or photo.
  Action: split art into 4–6 depth layers; place them at depths; move a camera. For a truck by T, a layer at depth d shifts ∝ T/d. For a push by Δ, a layer at d scales by d/(d−Δ): with layers at 1, 2, 4, 8 units and Δ = 0.5, scales are 2.0, 1.33, 1.14, 1.07 — near layers grow, far ones barely move.
  Why: differential motion (motion parallax) is a primary depth cue; uniform scale is a zoom, which carries no depth and reads as a slideshow.
  Boundary: deliberately flat graphic styles (paper-cut, UI) where flatness is the look — then animate elements, not a fake camera.
  Contrast: ✓ multiplane push with FG foliage passing the lens / ✗ every slide pushing 100 % → 110 % over 4 s.
  Check: Do different layers move at different rates?
  Source: [T computed geometry] a uniform scale is optically a zoom and carries zero parallax, while a dolly scales layers by d/(d−Δ); [E4] mechanism (motion parallax as depth cue) + ADOBE-AE (3D layers + camera for parallax).

RULE 2D-02 [DEFAULT]: Tie explainer camera moves to the voice: start on the stressed word, land before the next idea, hold while it is read.
  Cue: camera moving continuously under VO; moves unrelated to what is being said.
  Action: per VO phrase: hold while the viewer reads the new element; move (push/truck) to the next element starting on the stressed word that names it; land ≥ 0.5 s before the next phrase. Max one move per phrase.
  Why: the move is attention: it should go where the narration sends attention (same logic as ED-03).
  Boundary: ambient/mood intros with no narration.
  Contrast: ✓ "…and the cell divides" — push lands on the dividing cell / ✗ constant 4 s drifts on every card.
  Check: Does each move begin on a word that names its destination?
  Source: [E5] [K]; mechanism from SMITH12 (sound cues attention).

RULE 2D-03 [DEFAULT]: Shake only on impact, with a fast peak and a decaying tail, built on smooth noise.
  Cue: constant shake as "energy"; random per-frame jitter.
  Action: trauma model: an impact adds trauma (0–1); shake amplitude = trauma²; trauma decays to 0 over ~8–20 frames (24 fps); offsets from smooth noise (Perlin), not per-frame random. Rotation ≤ 1–2°, translation ≤ 1–2 % of frame width at trauma 1.
  Why: squaring keeps small hits subtle and big hits big; smooth noise reads as a physical camera, random per-frame reads as a glitch.
  Boundary: earthquake/vehicle sustained shakes — use captured vehicle profiles (R2).
  Contrast: ✓ one hard jolt when the fire ring closes, gone in under a second / ✗ every word of a title shaking.
  Check: Does each shake coincide with an impact event and decay within a second?
  Source: [E5] EISERLOH (via BEVY implementation).

### 4.10 Delivery framing and AI video (VT/AI)

RULE VT-01 [MUST]: For 9:16, restage lateral action into depth instead of cropping a 16:9 composition.
  Cue: "vertical version = centre crop" of shots with lateral action, two-shots or wide geography.
  Action: DP9; build separate vertical cameras; keep subject size roughly equal across versions; stage relations along the lens axis; turn lateral moves into vertical ones.
  Why: a 16:9 wide or two-shot loses its framing when the phone rotates ("all your careful framing goes out of the window"); a 16:9→9:16 crop keeps about one third of the view and forces wider lenses.
  Boundary: single static subjects, faces, vertical action — a reframe is enough.
  Contrast: ✓ Quibi "Dummy": framed both versions in a shared square, kept subject size equal / ✗ library-burn v1 9:16: 16:9 frame over a blurred copy.
  Check: Does each vertical shot have its own composed camera?
  Source: [E4] PANAVISION (Goldschmidt); TVTECH (Mears: crop forces wider lenses).

RULE AI-01 [MUST]: In AI-video prompts, specify one move with speed, duration and end frame — or "locked-off, no camera movement" — and reject drift.
  Cue: prompts with "cinematic camera" or no camera instruction; outputs that drift although "static" was asked.
  Action: one camera setup + one move + speed word/duration ("slow dolly push-in over 4 seconds, ending on the flame"); for holds use first/last-frame conditioning or a still-camera keyword and select takes with no drift; reject takes whose camera moves without a motive.
  Why: vendors' own guidance: one clear camera move per shot; pair every move with a speed or timing; models otherwise choose a drift.
  Boundary: model-specific syntax changes monthly (V3).
  Contrast: ✓ "locked-off medium shot, the page drifts toward the lamp" / ✗ "epic cinematic shot of flying books".
  Check: Does the prompt state exactly one camera instruction with speed and end?
  Source: [E2·V3·2026-12] research/02 C-02-023 (Sora cookbook), C-02-030 (Runway); [E5] DESCRIPT-FB.

## 5. Anti-patterns and the AI-tell catalogue

### 5.1 Amateur directing anti-patterns
Record: Symptom / Cause / Fix / Check / Source.

AP-01 Locked-off camera in every shot
  Symptom: a sequence of still tableaux; action happens "inside" frames; the film feels like a slideshow of renders.
  Cause: no camera language chosen; fear of motion artefacts; moves never motivated so none are made.
  Fix: DP2 per shot; identify the 1–3 motives in the sequence (subject moves, attention moves, reveal) and give those shots a move; keep holds as deliberate contrast.
  Check: Is each hold's reason written down (stillness beat / pattern)?
  Source: [E4] DEAK-H (move for a reason, hold builds tension); BLOCK.

AP-02 Constant slow drift / push-in on everything
  Symptom: every shot creeps 2–10 % closer; nothing is ever still; no move lands.
  Cause: "add a little move so it's not static" as a rule; generative-video defaults.
  Fix: MV-03: holds for most shots, one motivated push per sequence; drift only as a declared "breathing" language.
  Check: Are fewer than a third of shots pushes, each tied to a beat?
  Source: [E4] BLOCK; [E5] DESCRIPT-FB, HN-AICAM.

AP-03 Floaty CG camera
  Symptom: weightless glide, perfect horizon, symmetric ease from first to last frame, subject perfectly centred during the move.
  Cause: two keyframes with auto-clamped Bezier (or linear); aim constraint pointed at the subject; no lag, no overshoot, no noise or noise on the wrong object.
  Fix: CG-01..05, recipe R2.
  Check: Does the move start after the cue, overshoot slightly and carry low-frequency wander?
  Source: [T] operated_cam.py; [E4] LK-ASC, DIGITAL-MATTE, TOONBOOM-DOC.

AP-04 Orbit for no reason (turntable)
  Symptom: camera circles the subject while the meaning stays the same.
  Cause: product-render habit; "make it dynamic".
  Fix: MV-05: orbit only to change subject–background relation; otherwise follow, reveal, or hold.
  Check: Does the background mean something else at the end of the arc?
  Source: [E5] CREATIVEBLOQ.

AP-05 Everything centred
  Symptom: subject on the frame centre in every shot; no lead room; compositions symmetric by accident.
  Cause: aim constraints on the subject's pivot; AI image defaults.
  Fix: CP-03: aim at an offset empty; centre only for meaning.
  Check: Is each centred frame centred on purpose?
  Source: [K]/[E5].

AP-06 No foreground
  Symptom: camera floating in air; flat space; moves have no parallax; scale unreadable.
  Cause: camera placed in the open for a "clean" view.
  Fix: ST-02; slide the camera behind a shelf end, desk edge, chair, hanging lamp; use FG wipes for reveals.
  Check: Does each wide have an FG element?
  Source: [E4] BLOCK; WILLAMETTE.

AP-07 Flat light / global fill
  Symptom: no true dark; subject not brighter than surroundings; light identical across shots.
  Cause: fixing a dark render with exposure and fill instead of shaping; one global sun.
  Fix: LT-01..03, CG-07: value hierarchy per shot, cheated key per setup, motivated sources.
  Check: Squint test — does the subject read first?
  Source: [E4] LK-ASC, DEAK-CB; [E1] SMITH12.

AP-08 Same shot size repeated / "WIDE ESTABLISHING" ×N
  Symptom: three wides in a row; no change of scale at the key beat.
  Cause: shot list written as camera positions, not beats.
  Fix: SQ-01; one step of size change per cut at least; closest shot on the key beat.
  Check: Do consecutive shots differ by ≥ one size step or ≥ 30° angle?
  Source: [E1] CUTTING16; [E4] NESKY (30° rule).

AP-09 Cutting on nothing
  Symptom: cuts at fixed durations; actions cut before onset or after completion; no cue.
  Cause: timing set in the script table (every shot "4 s") rather than by action.
  Fix: ED-01..03: cut in movement, on cues, match action positions.
  Check: Does each cut have a cue and land in motion?
  Source: [E1] SH08, SMITH12; [E4] DMYTRYK.

AP-10 Transition effects between scenes
  Symptom: whip, zoom-blur, glitch, light-leak transitions between most shots.
  Cause: transitions used to create energy that the staging and cutting did not.
  Fix: ED-05/DP8; put the energy in the motion inside shots and in the cut timing.
  Check: Is every non-cut transition justified by meaning?
  Source: [E1] SMITH12; [E4] MACMILLAN.

AP-11 Shaky cam that is just noise
  Symptom: high-frequency vibration on every shot, constant amplitude, same pattern in every shot, even on calm beats.
  Cause: Noise modifier with small Scale (< 6) and one setting copied everywhere.
  Fix: CG-02 table per operator type; noise tied to a state (MV-07); vary phase per shot; ramp it with blend in/out when the state changes.
  Check: Is the noise's dominant period ≥ ~1 s for a standing operator, and is noise absent where the language is tripod?
  Source: [T] SHAKIFY analysis, noise_test.py.

AP-12 Swarm with no hero
  Symptom: hundreds of equal objects, random directions, uniform brightness; eye swims; "impressive but I don't know what to look at".
  Cause: particle/flock system art-directed as a whole, not as a cast.
  Fix: ST-03, DP7, recipe R3.
  Check: Do three viewers point to the same object within 1 s?
  Source: [E1] SMITH-TWBB, MOTION-POP; [E4] HALAS.

AP-13 Spectacle without beat structure
  Symptom: the effect starts at maximum and stays there; no "one → few → many"; no causal hero action; peak with no setup.
  Cause: the brief describes an image ("books fly and burn"), not events.
  Fix: break the spectacle into a chain of beats with a cause (DP7 progression); give each beat a shot or a moment; plan the intensity curve (DP6).
  Check: Can the spectacle be told as 4–6 causal beats?
  Source: [E4] BLOCK (intensity curve); [E1] CUTTING16 (climax structure).

AP-14 Slideshow with Ken Burns moves
  Symptom: flat images scaled/panned uniformly, same direction and speed every slide.
  Cause: no depth layers; camera as decoration.
  Fix: 2D-01 multiplane; 2D-02 moves tied to VO; holds while reading.
  Check: Do layers move at different rates, and does each move begin on a word?
  Source: [E4] mechanism + ADOBE-AE.

AP-15 Ending on the busiest frame
  Symptom: last shot is the peak of chaos, or a fade during action, or the move is cut before landing.
  Cause: running out of time; believing the peak is the most "impressive" end.
  Fix: ED-06: epilogue of affinity, still camera, held.
  Check: Is the final shot the calmest of the piece?
  Source: [E1] CUTTING16; [E5].

AP-16 Impossible camera
  Symptom: camera passes through walls/objects; travels at speeds no rig could; scaled handheld; physically impossible framing heights.
  Cause: the CG camera has no body.
  Fix: MV-06: name the rig; respect reach and speed.
  Check: Could a named rig and crew have done it?
  Source: [E4] LK-ASC, DEAK-HTTYD, CREATIVEBLOQ.

AP-17 Unmotivated rack focus / permanent perfect focus
  Symptom: focus jumps without a cue, or is computer-perfect on the subject through every move.
  Cause: `focus_object` locked; or linear focus keys.
  Fix: CG-05.
  Check: Is every focus change cued, eased and imperfect in participant shots?
  Source: [E4] LK-ASC, BB.

AP-18 Shallow depth of field on everything
  Symptom: f/1.4 bokeh in wides; the set is never seen.
  Cause: shallow DoF equated with "cinematic".
  Fix: GR-05 f-stop by size; use light and staging to select first.
  Check: Do wides keep the space legible?
  Source: [E5] PANAVISION; [K].

### 5.2 AI-tell catalogue (generative video, templates, default CG)
Why each reads as cheap is the point: it is a default nobody chose.
| # | Tell | Looks like | Why it reads as cheap / AI | Fix |
|---|---|---|---|---|
| T1 | **Drift push-in** | every clip creeps forward (or sways) even when "static" was asked | the model's default motion; no decision, no landing | AI-01: lock or one stated move with end frame; reject drifting takes [E2/E5] |
| T2 | **Floaty linear CG camera** | constant-speed glide, abrupt start/stop or identical symmetric ease | no mass, no reaction — "too clinically perfect" | R2 rig: lag, ease shaped per motive, overshoot, wander [T] |
| T3 | **Auto-aimed centre** | subject pinned dead centre through every move | aim constraint on the subject; nobody operates | offset aim target + reaction lag (MV-02) |
| T4 | **Turntable orbit** | 30–90° arc around the hero for "dynamism" | product-render habit; background change means nothing | MV-05 |
| T5 | **Swarm with no hero** | thousands of identical particles/objects, random directions | simulation shown as a whole; no cast | ST-03/R3 |
| T6 | **Vibrating noise** | high-frequency buzz, same amplitude everywhere | noise preset, wrong frequency band (real handheld energy is < 1 Hz) | CG-02 table [T] |
| T7 | **Fixed sun / global light** | the same key direction in every reverse angle; heroes silhouetted by accident | one world light, never cheated | CG-07 |
| T8 | **Over-lit no-black frame** | shadows lifted to grey, everything visible | exposure/fill fixes instead of shaping | LT-03 |
| T9 | **Bokeh everywhere** | f/1.4 look on every shot including wides | "cinematic" preset | GR-05 |
| T10 | **Spectacle-only beat** | the effect at maximum for the whole shot | brief describes an image, not events | AP-13, DP7 |
| T11 | **Morphing parallax / warping faces in AI push-ins** | background geometry bends, faces distort as camera moves | generative models are weak on consistent geometry under camera motion | prefer locked or lateral moves on AI shots; push-ins on faces done in comp (crop on a locked plate) [E5 invideo, GeCo] |
| T12 | **Transition stack** | whip/zoom/glitch between every shot | template packs | ED-05 |
| T13 | **Ken Burns slideshow** | uniform zoom on flat stills | no depth | 2D-01 |
| T14 | **Every shot the same length** | 4 s, 4 s, 4 s… | timeline grid as the rhythm | SQ-02/R5 |
| T15 | **Dutch tilt / low angle as "drama" stamp** | random canted or worm's-eye frames | angle without POV or power shift | GR-01 |
| T16 | **Camera moves before the subject** | camera anticipates the action it could not know | keyframed to the animation's keys, not to perception | MV-02 lag |

### 5.3 Diagnosis of our own failure (library-burn v001), as a worked example
Read from `projects/library-burn/blender/library_anim.py` and `log.md`:
- Every camera = two location keys with default auto-clamped Bezier + Track To aim → symmetric float, subject centred, no reaction (T2, T3).
- Move sizes over 3–6 s: S1 1.2 m, S2 ≈ 5 cm, S3 ≈ 16 cm, S4 ≈ 40 cm + tilt, S5 ≈ 11 cm, S6 40° orbit + 1 m rise, S7 ≈ 33 cm. Five of seven are drifts too small to read as a decision and too large to read as stillness (T1, AP-02).
- S3 "slight handheld": Noise Strength 0.003 on rotation of a Track-To camera → cancelled by the constraint (0.0° measured); even unconstrained it would be ≈ 0.02° RMS, ten times below calm real handheld (CG-01, CG-02).
- S4/S6 flock: no hero (AP-12); S6 orbit not tied to the flock's motion (AP-04); S6 burn core near-white steals the eye (LT-01).
- Rhythm: script plans "chaos (6 s hero)" — the climax is the longest shot, against SQ-02.
- What was right: the sconces snuffed by the wind (LT-02); S7 book placed off-centre by angle maths (CP-03); S5's 6 frames of silence before ignition (ED-03, smash).

## 6. Recipes

### R1 — Shot plan for a 7-shot dramatic 3D short ("ما تبقّى" v002, 30 s at 24 fps)
Inputs: script (library, page, flock, fire, ash, surviving book); 720 frames; Blender Cycles.
Decisions before shots:
- **Hero**: the *page* of the open book — white, the brightest object in a moonlit blue room (LT-01 works even when it is small); it causes every beat (turns → tears loose → wakes the shelves → rides the flock → meets the lamp → leads the fire ring); its absence is visible in S7 (the open book is missing one page). **Lieutenant**: one red-bound book (the first to move) leads the flock's direction in wides.
- **POV**: the desk/the open book (camera heights 0.9–1.1 m in acts 1 and 4; floor 0.4 m when the room rises in act 2; inside the ring in act 3).
- **Camera language**: Act 1 observer, locked (affinity). Act 2 the room wakes: first handheld (S3), participant surprised (S4). Act 3: dead lock (S5) then participant chaos (S6) — maximum contrast. Act 4: still, omniscient release (S7).
- **Light plan**: moon + lamp → sconces snuffed in S4 → fire only (darkest moment just before ignition in S5) → lamp pool returns + grey ash in S7.

| # | Time (frames) | Size · lens · height | Move and motive | Blender parameters | In-cue / out-cue |
|---|---|---|---|---|---|
| S1 | 0–120 (5.0 s) | WIDE · 28 mm f/5.6 · 1.0 m, from behind a shelf end (FG soft, left third) | **Hold** (pattern: stillness). Only motion: dust in moon shafts; at f96 the lamp flame leans and the page lifts 1 cm (first anomaly). | locked rig; camera noise Strength 0.006 Scale 10 (tripod breathing) or none; page bright in lamp pool at right third | in: room tone · out: page flutter + wind rise (sound leads cut by 8 f, J-cut) |
| S2 | 120–192 (3.0 s) | INSERT · 50 mm f/2.8 · desk height, 30° down | **Hold**, then a late reaction: the page turns, hesitates, tears free and lifts out of frame; camera tilts up 6° starting 5 f after the tear, too late — the page exits top-left. | tilt keys: f168 0°, f176 +5°, f182 +6.3° (overshoot), f190 +6°; noise Strength 0.02 Scale 28 from f168 (blend_in 6 f) | out: page exits frame left (matched exit) |
| S3 | 192–252 (2.5 s) | MCU shelf · 65 mm f/2 · 1.2 m | **Handheld still** (the room is alive). The loose page drifts through soft FG (enters right, matching S2 exit direction); rack focus page→books; the red book lurches out 3 cm first, then the row shivers. | rig noise: Strength 0.03 Scale 28 + jitter 0.005 Scale 6; focus 0.6 m→1.8 m f204–218 with diopter mid-key 0.9 m | out: cut on the red book's lurch (motion onset) |
| S4 | 252–336 (3.5 s) | WIDE low · 20 mm f/4 · 0.4 m | **Participant, surprised**: cut in mid-burst; the red book leads, the mass ripples from it (4–12 f delays); camera tilts up late and fast to find the forming vortex, overshoots, settles; sconces snuff in sequence. | tilt: starts f258 (6 f after burst), 0°→38° by f276, overshoot 39.5° at f280, settle 38° by f292; startled standing-handheld noise ×2 (Strength 0.06, Scale 20) ramped in over 12 f; motion blur 0.5 | out: the flock's flow carries the page toward screen right |
| S5 | 336–384 (2.0 s) | CLOSE lamp · 65 mm f/2.2 · lamp height | **Dead lock** (contrast after S4). The page enters on the side the flock flowed; its edge glows; 6 frames of silence; ignition. One impact jolt. | no noise; focus fixed on chimney; jolt at ignition: rotation trauma 0.3 → peak ≈ 0.5°, decays over 10 f (2D-03 logic on the camera) | out: smash cut on the ignition crack |
| S6 | 384–480 (4.0 s) | MEDIUM-WIDE · 24 mm f/2.8 · 1.0 m inside the ring | **Participant chaos**, following the burning page (now the brightest point) as it leads the fire ring around the desk; at f444 the ring closes and the camera whips 70° to find the desk; overshoot 4°. | aim = page path delayed 5 f; running noise Strength 0.2 Scale 6 (blend_in 10 f); whip f444–454 with motion blur; overshoot to 74° f456, settle 70° by f468; fire core kept ≤ 1 stop above the page | out: smash cut from roar to near-silence |
| S7 | 480–648 (7.0 s) + title 648–720 | CU→WIDE · 40 mm f/4 · desk height rising to 2.5 m | **Hold 2 s** on the open book (one page missing; ash lands on it; lamp pool warm), then **slow crane up and back** 1.5 m over 4 s (consequence: the burned room revealed around the untouched book), lands and holds 1 s; fade. | crane keys f528→f624, ease-in 40 f, ease-out 24 f into hold; no noise (omniscient release); haze + char on shelves; light: lamp pool + grey moonlight | out: hold, fade to black under the clock tick; title |
Expected result: shot lengths 5.0 / 3.0 / 2.5 / 3.5 / 2.0 / 4.0 / 7.0 s — long setup, shortest in the climax run (S3–S5), long epilogue; camera states still → late reaction → handheld → surprised → lock → chaos → still. Verify with the R5 plot and the §8 rubric. If budget allows nine shots, split S6 into 1.5 + 1.0 + 1.5 s (page / ring closing / desk) — closer to SQ-02.

### R2 — Human-operated 3D camera (Blender 4.2+/5.x; tested on bpy 5.3.1)
Inputs: subject animation; shot motive; operator type.
Steps:
1. **Rig**: `cam_root` (Empty; location keys = dolly/crane path) → `cam_head` (Empty, child; Damped Track or Track To → `aim`) → `camera` (child of head; rotation noise, lens, DoF). Never noise on the constrained object [T2].
2. **Aim with reaction**: `aim` copies the subject's key motion delayed by 4–6 frames; add overshoot 2–5 % at stops and a settle over 8–16 frames. Offset the aim from the subject's centre for composition (lead room).
3. **Path keys**: shape Bezier handles per motive (reactive: short start, longer settle; reveal: long ease-in, short ease-out into a hold; follow: cruise speed matched to subject). If the shot is cut mid-move, key the move to be at cruise speed at the cut frame (start the move before the shot's first frame).
4. **Operator noise** on `camera.rotation_euler` (each axis different phase; the quietest axis ≈ 0.6× the others). Values from measured captured handheld (CC0 data in Camera Shakify), converted with the measured modifier calibration: RMS(°) ≈ 7.0 × Strength; p-p(°) ≈ 38 × Strength; centroid (Hz) ≈ fps / (1.6 × Scale); depth 1–2 lowers RMS by ~25–35 % and raises frequency.

| Operator type (measured real motion) | Rotation RMS / dominant band | Noise layer 1 (wander) | Layer 2 (jitter) | Location noise |
|---|---|---|---|---|
| Tripod / fluid head "breathing" | 0.05–0.09° / 1.4–1.9 Hz | Strength 0.008–0.012, Scale 9–10 | none | none |
| Handheld, operator standing (close-up) | 0.13–0.27° / 0.4–0.9 Hz; >1 Hz part only 0.02–0.05° | Strength 0.02–0.04, Scale 25–35 | Strength 0.004–0.006, Scale 5–7 | Strength 0.01–0.015 m, Scale 30 (p-p 6–11 mm) |
| Handheld walking / searching | 0.6–0.75° / ≈1 Hz (step bob) | Strength 0.085–0.11, Scale 14–16 | Strength 0.01, Scale 6 | Strength 0.06–0.12 m, Scale 15 |
| Handheld running | 1.2–2.2° / 2.3–2.8 Hz | Strength 0.18–0.3, Scale 5–7 | — | Strength 0.08 m, Scale 6 |
| Vehicle / out-of-window | 0.17–0.8° / 1.3–2.5 Hz | Strength 0.03–0.11, Scale 6–11 | Strength 0.005, Scale 3 | small |
(at 24 fps; at 30 fps multiply Scale by 1.25 to keep the same Hz)
5. **Switch states** inside a shot with the modifier's restricted frame range + `blend_in`/`blend_out` (e.g. tripod → handheld over 12 frames at the burst).
6. **Focus**: `dof.focus_distance` keys: hold → start 2–4 frames after cue → land in 8–24 frames, with a diopter mid-key `d_mid = 2/(1/d1 + 1/d2)`; f-stop per GR-05.
7. **Lens**: from DP4; sensor 36 mm; never animate focal length as a "zoom" unless the language is documentary/zoom-era (then zoom slowly with ease and noise).
8. **Motion blur** on, shutter 0.5; pans under the judder limit or true whips (MV-04).
Code (tested headless; prints measurements):
```python
import bpy
scn = bpy.context.scene
def empty(name, loc=(0,0,0), parent=None):
    o = bpy.data.objects.new(name, None); scn.collection.objects.link(o); o.location = loc
    if parent: o.parent = parent
    return o
def fcurves(obj, path):   # Blender 4.4+/5.x layered actions
    out = []
    for layer in obj.animation_data.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                out += [f for f in bag.fcurves if f.data_path == path]
    return sorted(out, key=lambda f: f.array_index)
aim  = empty("aim", (0, 4, 1.5))          # key = subject keys shifted +LAG frames, + overshoot at stops
root = empty("cam_root", (0, 0, 1.5))     # dolly/crane path keys go here
head = empty("cam_head", parent=root)
c = head.constraints.new("DAMPED_TRACK"); c.target = aim; c.track_axis = "TRACK_NEGATIVE_Z"
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); scn.collection.objects.link(cam)
cam.parent = head; cam.data.lens = 40; cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 2.8
cam.keyframe_insert("rotation_euler", frame=scn.frame_start)
for i, fc in enumerate(fcurves(cam, "rotation_euler")):      # standing handheld
    k = (1.0, 1.0, 0.6)[i]
    m = fc.modifiers.new("NOISE"); m.strength = 0.032*k; m.scale = 28; m.phase = 11 + 7*i; m.depth = 0
    j = fc.modifiers.new("NOISE"); j.strength = 0.005*k; j.scale = 6;  j.phase = 31 + 5*i; j.depth = 1
for f, d in [(1, 1.2), (23, 1.2), (30, 1.85), (37, 4.0)]:    # rack 1.2 m -> 4 m, diopter mid-key 1.85 m
    cam.data.dof.focus_distance = d; cam.data.dof.keyframe_insert("focus_distance", frame=f)
scn.render.use_motion_blur = True; scn.render.motion_blur_shutter = 0.5
```
Expected result (measured in the test scene: subject crosses 3 m at 4 m distance; LAG 4 f): max framing error during the move 4.6°, overshoot 1.65° past the final heading, then settles; operator wander continues after the settle.
Verify: (a) scrub at 25 %: the subject should lead the camera at move starts; (b) graph editor: no linear segments on root/aim; (c) render a 2-s flipbook of the hold: motion visible as slow drift, not buzz; (d) no rotation noise on a constrained object.

### R3 — Swarm/chaos sequence with a hero and a readable progression
Inputs: a flock/particle system (books, birds, debris); the story function of the swarm.
1. **Cast**: hero (1), lieutenants (3–7), mass (rest). Hero = object with the causal role (the page). Lieutenant = the "leader" whose direction the mass copies (red book).
2. **Hero paths first**: draw the hero's path as a spline with story beats on it (departure, hesitation, approach to the lamp). Then lieutenants: same path offset 0.3–0.8 m, delayed 4–12 frames. Then mass: a vortex/flow field with ONE rotation sense (common fate), speed ~0.7–0.9× the hero's angular speed so the hero visibly overtakes.
3. **Differentiate the hero on one axis per shot** (do not stack all): value (+1 stop over the mass or self-lit), colour/saturation (mass −30 % saturation), direction (hero banks against the flow at its decision beat), size (closest to camera), focus (mass soft), light (rim). Keep a clearance hole around the hero of ~2× its size so its silhouette reads.
4. **Subordinate the mass**: lower contrast, motion blur, no secondary motion that competes (small flaps, no spins); "move little enough to be alive… not so as to be distracting".
5. **Progression** across shots: one (a single book trembles) → few (a row shivers) → many (burst, ripple outward from the lieutenant) → shape (vortex/ring) → hero acts (the page meets the flame) → transformation (ring of fire led by the burning page) → collapse (ash). One beat per shot or per 1–2 s.
6. **Camera**: follow the hero (aim = hero delayed 4–6 f), mass passes as FG/BG layers; wides keep the hero in the brightest zone; never cut to a shot where the hero is not findable within 1 s.
7. **Light**: the hero carries or meets the key (page in lamp pool; burning page as the brightest flame); cap the fire core so the hero outshines the mass.
Verify: (1) the 1-second point test with 3 people on the contact sheet; (2) blur/squint test: brightest blob = hero; (3) the progression can be told as 6 causal sentences; (4) mass direction is one rotation sense in each shot.

### R4 — Cinematic 2D explainer (virtual camera, parallax, push timing)
Inputs: illustrated scenes; VO with word timestamps; Remotion/AE.
1. Split each scene into 4–6 layers: FG frame elements (plants, edges, desk), subject layer, mid set, BG, sky/texture. Assign depths (units): FG 1, subject 2–3, mid 4, BG 8, sky ∞ (fixed).
2. Camera moves only by motives: follow the subject, reveal the next element, push for emphasis. Truck: layer offset ∝ 1/d. Push by Δ: scale_d = d/(d−Δ) (layers at 1/2/4/8 with Δ = 0.5 → 2.0/1.33/1.14/1.07). Keep Δ < 0.6 × nearest layer depth or the FG explodes past the lens (use that deliberately as an FG wipe).
3. Timing per VO phrase: hold while the new element is read (≥ 0.8–1.5 s); move starts on the stressed word that names the next element; ease-in 8–12 f, ease-out 12–18 f; land ≥ 12 f before the next phrase; one move per phrase.
4. Scene changes: cut on the VO's sentence boundary or match-cut shapes (circle → circle); avoid generic wipes (ED-05).
5. Impact shake only on impacts (2D-03); rack blur on BG when a FG element speaks/acts.
6. On-model: never push beyond the art's resolution (≤ 1.0 px per screen px at the closest frame); never rotate cards enough to show their edges; keep line weights consistent by scaling art in vector or rendering at the final scale.
Verify: contact sheet at each VO stress word shows the named element as the subject; layers move at different rates; no two consecutive scenes use the same move.

### R5 — Cutting a 30 s piece to an intensity curve
Inputs: beats with story intensity 0–10; shots with handles; sound design.
1. Draw story intensity per second. Typical 30 s: setup 0–8 s (2→3), rise 8–17 s (3→7), climax 17–24 s (8→10), drop 24–30 s (→2).
2. Target shot lengths (median per section): setup 3.5–5 s; rise 2–3 s; climax 0.8–2 s (shortest early in the climax); epilogue 5–8 s. Never below ~0.6 s for information shots (ED-04).
3. Motion per section: low → rising → peak → still. Camera states follow (DP5).
4. Cut points: in movement and on cues (ED-01..03); sound leads cuts by 6–24 f in the rise (J-cuts), cuts become hard and on impacts in the climax; one smash cut from peak to stillness at the drop.
5. Luminance: darkest just before the climax, brightening through it (fire does it), calm grey/warm in the epilogue.
6. Plot: x = time, y1 = planned intensity, y2 = 1/shot length, y3 = motion estimate (optical flow mean from ffmpeg/opencv). The three should rise and fall together (or deliberately counterpoint).
Verify: the climax has the shortest median shot length and highest motion; the last shot is the longest or second longest; no flat stretch > 25 % of runtime.

### R6 — Restaging for 9:16
Inputs: the 16:9 shot list; platform safe zones (research/02 C-02-031/032).
1. Classify each shot (DP9): A reframe (single vertical/static subject), B restage (lateral action, two-shot), C redesign (geography wide).
2. In 3D: duplicate the camera per shot; resolution 1080×1920; sensor_fit AUTO (36 mm along the long side) keeps the same long-axis FOV for the same lens — subject size on the long axis stays similar; re-aim with a new offset target.
3. B shots: turn lateral relations into depth (FG/BG along the lens axis); trucks → cranes/tilts; horizontal flock flow → spiral/vertical column (the library's shelves and the flock-as-column suit vertical).
4. C shots: build a vertical wide (shelves up to the window, lamp pool at bottom third, moon shafts diagonal) or replace with two vertical shots.
5. Keep the hero inside the safe area (top ~110–220 px and bottom ~320–420 px of 1920 are UI-covered on TikTok/Reels); captions/title above the bottom UI.
6. Keep subject sizes roughly equal between versions; re-check eye-trace across cuts (CP-01) — vertical cuts tolerate less lateral jump.
Verify: every vertical shot has its own camera and composition; no hero in UI zones; no lateral action that exits the frame within 1 s.
Measured on the snippet above (bpy 5.3.1, 240 frames): camera pitch RMS 0.24° — inside the 0.13–0.27° band of real standing handheld [T].

## 7. Transfer across contexts
What stays the same everywhere: motive for every camera state (P1), one subject per moment (P2), contrast/affinity planning (P3), attention handed across cuts (P5), scale and rhythm curves (P6, P10), end on affinity (P11).
| Context | What changes | What to watch |
|---|---|---|
| **3D (Blender/Unreal)** | The camera has no body: you must add one (R2), add physical limits (MV-06), cheat light per shot (CG-07), and enable motion blur | Track To cancelling noise; default Bezier float; "impossible" paths; global sun |
| **Live action** | Weight, lag and imperfection come free; the risk is coverage without intent ("multiple cameras on zoom lenses" — Deakins) | Plan the pattern and break (SQ-03); block before placing the camera (ST-01) |
| **2D motion graphics / explainer** | Camera = multiplane parallax over flat art; motives come from the VO (2D-02) | Ken Burns uniform scale; moving under every sentence; shake as decoration |
| **AI video** | You cannot operate the camera; you can only specify and select | One move + speed + end frame, or locked (AI-01); reject drift; do face push-ins in comp on a locked plate (T11) |
| **Social vertical 9:16** | Less lateral room; depth and vertical moves replace lateral ones; UI covers top/bottom | Restage (VT-01, R6); hero outside UI zones; shorter hold tolerance at the start (hook) but still land moves |
| **UI / product promos** | The "camera" is scroll, zoom and focus on interface elements; motives = the user's task | Push on the element the VO names; one focus at a time; no turntable orbits of devices without a reveal motive |
| **Identity / print / stills** | No time axis: movement becomes implied direction (line, gaze, diagonals); the cut becomes the page turn | Eye-trace across spreads mirrors CP-01; contrast/affinity still governs intensity |
| **Arabic / RTL pieces** | Reading direction right→left shifts the "natural" entry side and lead room for text-led frames; screen-direction conventions for motion (left→right = forward) are cultural and weaker than the 180° geography rule | Keep the line rule (GR-04) unchanged; for text-led motion graphics let elements enter from the right and the camera truck right→left with the reading; for pure action keep the story's established direction. [K — untested; flag as open question] |

## 8. Critique rubric (QC, ordered by impact)
Answer yes/no from the shot list, a contact sheet (one frame per 0.5 s) and one playthrough. Any "no" in 1–6 blocks the gate.
1. Can you name, per shot, the one subject a viewer reads within 1 s? (GR-02, ST-03)
2. Does every camera move have a written motive and a composed landing (or intentional mid-move cut)? (MV-01)
3. Is there a declared camera language per act, broken once at the climax? (SQ-03, DP5)
4. In swarm/crowd shots, do three viewers point to the same hero within 1 s? (ST-03, R3)
5. Is the subject the brightest/most contrasting area in a squint test? (LT-01)
6. Does the climax have the shortest median shot length and the most motion, and the ending the calmest, longest shot? (SQ-02, ED-06)
7. In follow shots, does the subject move before the camera, with a catch-up and settle? (MV-02, CG-03)
8. Is operator noise on an unconstrained camera child, with a dominant period ≥ ~1 s for a standing operator, and absent where the language is tripod? (CG-01, CG-02)
9. Does each cut have a cue (motion, look, sound) and land in motion with the subject near the eye's position? (ED-01..03, CP-01)
10. Do consecutive shots differ by ≥ one size step or ≥ 30°, with the tightest size on the key beat? (SQ-01, AP-08)
11. Does every moving subject keep screen direction across cuts? (GR-04)
12. Does every wide have a foreground element and at least two depth planes? (ST-02)
13. Are pans/orbits below ~7 s per frame width unless they are blurred whips? Is motion blur on? (MV-04, CG-06)
14. Are focus pulls cued, eased and (in participant shots) human-imperfect? (CG-05)
15. Is the light motivated, cheated per shot, and are light changes tied to beats? (LT-02, CG-07)
16. Are all non-cut transitions justified by meaning? (ED-05)
17. Are fewer than a third of shots push-ins, each tied to a beat? (MV-03)
18. Could a named real rig have performed each CG move? (MV-06)
19. (Vertical) Does each 9:16 shot have its own composed camera and keep the hero out of UI zones? (VT-01)
20. (AI) Does each AI shot have exactly one camera instruction with speed/end, and was any drifting take rejected? (AI-01)

## 9. Intake diagnostics (detectable in a brief, script or shot list before production)
| Signal in the text | Rule broken | One sentence for the client | Three alternatives to offer |
|---|---|---|---|
| Every shot labelled "WIDE" / "establishing"; ≥ 3 wides in a row | SQ-01, GR-02 | "The viewer is shown the room three times but never told where to look." | (a) open on the hero detail, reveal the room later; (b) keep one wide and give it a moving subject; (c) replace wides with a single crane reveal at the consequence beat |
| Spectacle described as an image ("all the books fly and burn") with no sequence of events | AP-13, DP7 | "This is one picture; a film needs it to happen step by step, caused by something." | (a) a hero object whose actions cause each step; (b) a one→few→many→shape→act→collapse progression; (c) shorten the spectacle and spend the time on the before/after |
| No POV character or hero (objects or crowds only) | GR-01, ST-03 | "We don't know whose eyes we're in, so the camera has nowhere to stand." | (a) make an object the protagonist (the page); (b) an observer POV with a fixed height (the desk); (c) an omniscient narrator camera, declared and consistent |
| Camera column filled with moves for every shot ("slow dolly in", "orbit", "push in") and no reasons | MV-01, MV-03 | "Every shot moves, so no move will mean anything." | (a) holds as the base, 2–3 motivated moves; (b) moves only where the subject moves; (c) one long take that is the climax's pattern break |
| Camera column says "static" for every shot | AP-01 | "A camera that never reacts makes the film feel like a slideshow of renders." | (a) handheld from the moment the world wakes; (b) a late reactive tilt at the first event; (c) a crane reveal at the consequence |
| Equal shot durations in the timing table (4 s, 4 s, 4 s…) or the climax is the longest shot | SQ-02, T14 | "The rhythm doesn't accelerate into the climax, so it won't feel like one." | (a) R5 curve: long → short → long; (b) split the climax shot into 3; (c) keep one long climax take but cut faster before it so it reads as a break |
| "Ends on the explosion / peak / logo slam" | ED-06, AP-15 | "We'll remember the noise, not the meaning; the last image should be the thesis." | (a) aftermath hold; (b) cut from peak to a still detail (smash cut); (c) end on the hero's survival image |
| "Cinematic transitions between scenes" / whip and zoom transitions requested | ED-05 | "Transitions add motion between shots; the energy should be inside the shots." | (a) match cuts on shape/motion (once or twice); (b) J-cuts with sound leading; (c) one smash cut at the turn |
| Swarm/crowd/particles with no named hero ("a flock of books") | ST-03 | "Hundreds of equal things give the eye nothing to follow." | (a) a hero with a story role; (b) a leader the flock follows; (c) a lit hero (brightest object) even when small |
| "Vertical version = crop of the horizontal" | VT-01 | "Cropping keeps a third of the frame and loses the composition." | (a) separate vertical cameras (3D); (b) shared-square framing for both (live action); (c) a vertical-only restage of the 3–4 key shots |
| Light described only as "dark and moody" or "bright and clean", no sources | LT-02 | "Light should come from things in the story and change when the story changes." | (a) list sources the story owns; (b) plan one light event per act; (c) a colour script with a darkest point before the climax |
| AI-video shots with "epic cinematic camera" | AI-01, T1 | "The model will pick a drift; we need to tell it one move, how fast, ending where." | (a) locked-off + subject action; (b) one stated move with end frame; (c) generate a locked plate and add the move in comp |
Worked example (library-burn script): rows 1 (S1 wide establishing + S4 + S6 wides), 2 (flock), 3 (no POV), 4 (every shot "slow dolly/tilt/orbit"), 6 ("chaos (6 s hero)") would all have been flagged at G2.

## 10. Open questions and contradictions
1. **Cut moving→moving vs land every move.** Dmytryk: scenes begin and end with continuing action (cut in movement). Animation/layout habit: moves ease into a composed hold before the cut. Decision: reactive and follow moves are cut at cruise speed (no visible ease) unless the landing composition is itself the beat (reveal, ending), which then gets a hold of ≥ 12 frames. [E4 Dmytryk vs K practice]
2. **Climax as long take vs shortest shots.** Cutting's data: shortest shots early in the climax [E1]. Long-take climaxes exist (oners). Decision: default to shortest shots; a long-take climax is allowed only as the pattern break and with peak internal motion (SQ-02 boundary). R1 keeps a 4 s S6 under the seven-shot constraint and offers a split.
3. **S7 push-in (original script) vs pull-back (R1).** Push-in = closing on the thesis (intimate); pull-back = consequence/scale of loss. Decision: pull-back after a 2 s hold, because the push-in would be the fourth push of the film (MV-03) and the loss is the context the survivor needs. Push-in remains valid if the earlier shots do not push.
4. **Deakins on wide lenses.** Secondary sources say he shoots singles on wide lenses close to actors; the ARRI interview says he dislikes wide lenses for close-ups and finds 40 mm comfortable. Decision: wide-normal (32–40 mm) close to the subject for intimacy; no 20–24 mm faces unless distortion is meant. [E5 both]
5. **Pan judder threshold.** RED/Sony ≥ 7 s per frame width; PremiumBeat 8 s; a forum recollection of the ASC table 5–8 s. Decision: 7 s default; CG motion blur relaxes it. The ASC Manual's critical panning table itself was not read. [E4]
6. **Handheld noise data representativeness.** The measured table comes from 9 captured shakes in one CC0 dataset (one or few operators, unknown lenses). Rotation values are lens-independent, but operator style varies. Treat bands as defaults [T for the measurement, E5 for generality].
7. **Reaction lag 4–6 frames.** Derived from the ≈200 ms attention-shift latency after a speech onset (eye-tracking) and the tested rig; no direct measurement of camera-operator lag was found. Default only.
8. **Overshoot 2–5 %, settle 8–16 frames.** From animation practice (moving hold/overshoot) and the test rig; no published operator measurements. Default only.
9. **Common-fate attention.** Levinthal & Franconeri (one common-fate group at a time) vs McLeod et al. (a motion filter selects moving/direction-specific items). Both support "one coherent mass + one differently moving hero"; the exact mechanism is contested. Decision unaffected.
10. **Block's book not read directly** (publisher pages 403). Principles taken from publisher description, a review, two course handouts and Smith's citation; finer Block procedures (the story-intensity graph's exact form) are written from background knowledge [K] and kept as procedure, not as MUST.
11. **Murch's percentages** (51/23/10/7/5/4) are widely repeated as priorities, not measurements; used only as an ordering (emotion > story > rhythm > eye-trace > 2D plane > 3D space).
12. **Gaps:** no fetched primary text from Katz, Mercado, Van Sijll, Mascelli, Brown; Pixar *Win or Lose* paper (redirected; only a search snippet); no Spider-Verse layout primary; no eye-tracking data on swarms; no tested AI-video drift rate; Arabic/RTL screen-direction effects untested (§7). Next pass: read Katz chapters on tracking-shot choreography, the ASC Manual panning table, and a Disney/Pixar layout talk with numbers.

### 10.1 Phase E red-team log (what was cut or downgraded)
- Deleted from draft: "use contrast", "keep the camera interesting", "move with purpose" without cue/action — replaced by MV-01's written motive + landing.
- Downgraded to DEFAULT: reaction lag, overshoot %, settle frames, focus-pull durations, 2D shake parameters, explainer push timing, 9:16 safe-zone pixels (V3), Deakins lens figures — single-practitioner or test-only support.
- MV-01 support was one practitioner (Deakins) in three venues; kept MUST only with Pixar's independent structure-driven camera (IO-LIN).
- ST-02 and 2D-01 rest on Block/mechanism/geometry rather than two practice sources; their numeric parameters are marked DEFAULT.
- R1 S4 originally used "walking" noise for a standing operator — corrected to standing-handheld ×2 (startle), consistent with the R2 table.
- Checked our own output for AI patterns: no shot in R1 uses an unmotivated push or orbit; the ending is a hold; every move names a motive. R1 S7 is a deliberate departure from the original push-in (contradiction 3).
- Remaining risk: the R2 table bands come from one dataset; the playbook uses them as starting points and asks for a flipbook check (R2 verify c).

## Appendix: search log

### A.1 Method
Phase A (taxonomy + 40 DQs) written before searching. Query families per branch: practitioner ("motivated camera movement", "virtual camera dolly grip", "rack focus timing"), failure ("CG camera looks fake", "AI video drift", "swarm no focal point", "transitions amateur"), mechanism ("attentional synchrony", "edit blindness", "common fate pop-out", "panning judder"). 38 web searches, 31 page reads/downloads (several 403/empty), 5 local tests. Saturation: reached for motivated movement (Deakins/Pixar/Lion King repeat the same idea), CG-camera realism (Lion King, Inside Out, Rogue One, critique pieces agree: human operation + imperfection + physical limits), and cut/attention (Smith's papers subsume the rest). Not reached for: swarm staging (no practitioner primary), Block's procedures, numeric operator kinematics (filled with tests).

### A.2 Local tests [T]
- T1 `noise_test.py` (bpy 5.3.1): Noise modifier on rotation F-curve: RMS(°) = 7.04 × Strength (linear 0.005–0.05); p-p ≈ 38 × Strength; centroid ≈ 2.90/1.53/0.75/0.37/0.18 Hz at Scale 5/10/20/40/80 (24 fps) → fps/(1.6·Scale); depth 1/2 → RMS ×0.77/×0.67.
- T2 `track_test.py`: Track To and Damped Track cancel rotation noise on the same object (0.0° yaw); noise on a child of a tracking empty → 1.66° p-p.
- T3 `shake.py`: spectra of the 9 CC0 captured shakes in Camera Shakify `shake_data.py` (parsed with ast, not executed) → table in R2.
- T4 `operated_cam.py`: rig with 4-frame lag, overshoot and two noise layers → framing error 4.6°, overshoot 1.65°, focus keys verified.
- T5 R2 snippet executed: pitch RMS 0.24°.
- Code-reading of `projects/library-burn/blender/library_anim.py` (camera keys, Track To, handheld call) and `tools/blender/studio_bpy.py: handheld()`.

### A.3 Sources kept
S1 canon
- BLOCK — Bruce Block, *The Visual Story* (Routledge 3rd ed. page; review betterposters.blogspot.com 2022; UT RTF318 wiki "Graphing Visual Structure"; Willamette DesignComponents handout). Contrast/affinity, seven components, FG/MG/BG. (Publisher chapter on O'Reilly: 403.)
- MURCH — Walter Murch, *In the Blink of an Eye* (via SDSU TFM327 "When to Cut" slides; NoFilmSchool/StudioBinder summaries). Rule-of-six ordering.
- DMYTRYK — Edward Dmytryk, *On Film Editing* (via SDSU slides; ProVideoCoalition; NYFA). Cut with a reason, in movement, long rather than short.
- HALAS — Halas & Whitaker, *Timing for Animation*, "Multiple character scenes" (Taylor & Francis chapter, via search excerpt). Background characters move little enough to be alive.
- T&J — Thomas & Johnston staging principle (SIGGRAPH education HyperGraph page).
- KATZ — Steven Katz, *Film Directing Shot by Shot* (ToC only: depth of frame, POV, moving camera chapters). Weak use.
- HITCH — *Hitchcock/Truffaut* image size vs emotional importance (Truffaut *Rope* extract, snippet). E5.
- DIGITAL-MATTE — *The Digital Matte Painting Handbook* (O'Reilly excerpt "Easing out, easing in"): CG cameras start/stop without human ramping.
- MACMILLAN — *Filmmaking* textbook (Macmillan, ch.12 transitions and cuts).
- KATATIKARN — Katatikarn & Tanzillo, *Lighting for Animation* (ToC: directing the viewer's eye). Weak use.
S2 practice
- LK-ASC — American Cinematographer, "To Be King: Making The Lion King" (Deschanel, Legato): real dolly grip and 1st AC on the virtual camera, computer focus "never felt right", sun moved per shot, physical limits, 1 ft→4 ft scaling rejected.
- IO-LIN — Patrick Lin (Pixar DP): Pluralsight write-up of FMX talk on *Inside Out* camera structure; Collider interview (capture vs program, screen direction across worlds, close-ups withheld).
- WOL — Pixar *Win or Lose* cinematography paper (search snippet: unlocked/handheld, constant motion for the real world). Snippet only.
- R1 — Jutan & Ellis, SIGGRAPH 2017 Talk, "Director-centric virtual camera production tools for Rogue One" (PDF read): CG shots match the director's handheld operating.
- DEAK-H — Hazlitt interview with Roger Deakins ("If the camera moves it's got to be for a reason").
- DEAK-ARRI — ARRI interview (40 mm close-ups; no wide-lens close-ups).
- DEAK-HTTYD — SyFy/Variety/IBC coverage of Deakins on the *Dragon* films (DeBlois: "Whose perspective are you following?"; impossible things → disengagement; restraint).
- DEAK-CB — Cartoon Brew, Deakins on animation (over-lit animation; imitate stylised set light).
- NFS-DEAKINS — NoFilmSchool "If they notice the shot, you screwed it up" (Deakins). DEAK-SKYFALL — BAFTA interview (slow moves to raise tension).
- RED — RED 101 "Camera panning speed"; SONY — Sony lens support article (7 s); PREMIUMBEAT — 24 fps panning (8 s).
- BB — The Black and Blue (focus pullers' blog), "Focus pulling mistakes".
- NESKY — John Nesky, GDC 2014 "50 Camera Mistakes" (Habr write-up).
- EISERLOH — Squirrel Eiserloh, GDC 2016 "Juicing your cameras with math" (via Bevy screen-shake example and GDC Vault listing). E5.
- PANAVISION — Panavision "Smart solutions for Quibi's Dummy" (dual 16:9/9:16 framing). TVTECH — TV Technology "Going vertical" (Mears).
- SHAKIFY — Camera Shakify (Eat the Future) CC0 captured shake data, GitHub.
- ANIM-MENTOR — Animation Mentor, "Why all animators need to master the moving hold" (Shawn Kelly).
- CB-SPIDERVERSE — Cartoon Brew on *Spider-Verse* (no motion blur constrains camera moves).
- TOONBOOM-DOC — Toon Boom Storyboard Pro docs (constant pace then abrupt stop without ease). E2 for software behaviour.
- ADOBE-AE — Adobe "Animate a picture" (3D layers + camera for parallax). ADOBE-TT — Adobe "Types of film transitions" (E5, vendor).
- research/02 (this repo) — vendor AI-video guidance (C-02-023 Sora cookbook, C-02-030 Runway), lighting ratios (C-02-009), safe zones (C-02-031/032), FOV computations (C-02-001..005).
S3 science
- SMITH12 — Tim J. Smith (2012) "The Attentional Theory of Cinematic Continuity", *Projections* 6(1) — full text read (UAL repository PDF).
- SH08 — Smith & Henderson (2008), "Edit blindness", *Journal of Eye Movement Research* 2(2) (abstract/summary).
- SMITH-TWBB — Smith on Bordwell's blog, "Watching you watch There Will Be Blood" (2011) — read.
- CUTTING16 — Cutting (2016) "Narrative theory and the dynamics of popular movies", *Psychonomic Bulletin & Review* (PMC5133278) — read (first half). CUTTING-PACE — Cutting (2016/17) "The evolution of pace in popular movies" (summary).
- MOTION-POP — McLeod, Driver, Dienes & Crisp (1991) motion filter in visual search; Levinthal & Franconeri (2011) common fate and selection (abstracts).
S4 critique
- BORDWELL — David Bordwell blog (staging vs cutting; Kazan; "the cross").
- ZHOU — Tony Zhou / Every Frame a Painting "Spielberg oner" (via NoFilmSchool summaries).
- CREATIVEBLOQ — "Behind the virtual lens" ("impossible shot" as the CG tell); NFS-ROBOTS — NoFilmSchool on dancing-robot videos ("too smooth and calculated").
- HN-AICAM — HackerNoon "Stop letting the model pick the camera" (E5); DESCRIPT-FB — Descript feedback thread (locked prompt still drifts) (E5); invideo FAQ (faces warp on push-ins) (E5); GeCo arXiv 2512.22274 (geometric inconsistency in generated video).

### A.4 Sources rejected (reason)
- imagine.art "50 AI camera movement prompts", gigwise "40 cinematic moves", higgsfield blog, vidu blog, capcut "AI motion physics" — vendor/listicle, no decision logic.
- aibrary.ai summary of Katz — AI-generated summary.
- scriptreader.ai Block guide — unverifiable claims (e.g. "Ti" model); used for nothing.
- playbooks.com / skills.sh "staging-mastery" — AI-generated skill pages.
- ponderworthy, ranker, hsedesign pages on Harry Potter flying keys — fan/low-quality; no production detail.
- 3dsense, wavemotioncannon, Medium staging posts — beginner restatements of the 12 principles.
- tutsplus/premiumbeat/obsidian parallax tutorials — button-level how-to (kept only Adobe for the mechanism pointer).
- Korean wikidocs camera pages, irc.pcper.com, espinoinsurance mirror — unattributed mirrors.
- Superhive "Camera Toolkit"/"MS Camera Shake" product pages — vendor claims.
- Failed fetches (not used): Pixar WinOrLose PDF (301 to library index), vdoc.pub and Scribd copies of SIGGRAPH '96 "Pixel Cinematography" (redirect/JS), ASC Toy Story 4 and ASC "Shot craft: camera movement" (empty), IBC Toy Story 4 (wrong page), O'Reilly Block chapter (403), yourstory Calahan talk (403).
