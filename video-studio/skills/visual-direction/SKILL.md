---
name: visual-direction
description: Direct the image — turn script beats into shot specs (size, angle, lens, move, light, composition, continuity, rhythm) and compile them into AI-video prompts, Blender camera parameters or Remotion layouts. Use when writing shot.json files, building a shot list/animatic, choosing coverage, or reviewing cinematography of any shot.
---

# Visual Direction & Cinematography

> **Paths:** every path in this skill is relative to the framework root (the folder that holds `AGENTS.md`; this file is at `skills/<name>/SKILL.md` there; if you reached it through a symlink or plugin cache, resolve it with `realpath` first). Project files live in the user's workspace under `projects/<slug>/`.

> Evidence: `research/02-directing-cinematography.md` (C-02-001…043). The pass-1 body (§1–19) is mostly **K/E4** and was not re-tagged line by line. Treat body numbers without a tag as defaults, not law.

## Scope
- IN: shot intention, shot size/angle/lens/DOF, camera movement with speeds, composition (16:9 and 9:16), continuity grammar, Bruce Block's visual structure, lighting ratios and Kelvin, coverage, rhythm, and translating the spec to AI / Blender / schema.
- OUT: cut decisions and assembly → `editing-assembly`; palette, grading and text → `color-typography`; model-specific generation → `ai-video-generation`; Blender scene building → `blender-3d`.

## Inputs → Outputs
- Inputs: `script.yaml` (beats with `visual`, `method_hint`), `bible/style.md`, `brand.json`.
- Outputs:
  - `shots/<id>/shot.json` — conforms to `templates/shot.schema.json`. Also fill `intent`, `axis_side`, `screen_direction` and `kelvin` in the notes until the schema adds them.
  - `shotlist.md` — a table with an intensity graph.
  - `animatic/` — stills plus temp VO with timing.

## Procedure
1. **Intention per shot.** Write one sentence: "the viewer should feel / understand / want ___ next." No sentence means no shot. (→ 02§1 r1)
2. **Visual rule for the sequence** (Block). Pick ONE component to carry the contrast (space, line, shape, tone, color, movement or rhythm), keep the others in affinity, and plot intensity 1–10 per beat. Contrast raises intensity; affinity lowers it. (→ C-02-043) [E4]
3. **Coverage.** Use the skeleton: establishing (EWS/WS) → master (WS/MS) → singles (MS) → CU on the emotional turn → insert → reaction → wide cut-out. Minimum viable AI coverage is 1 master + 2 singles + 1 insert, all generated from one start frame with the same lens token. (→ 02§22.1)
4. **Choose size, angle, lens, move and light** from the emotion table (Decision rules). Each move gets a speed and a duration.
5. **Continuity notes per shot:** axis side (180°), screen direction, eyeline, time of day, props state. AI generators ignore continuity unless it is written into every spec. (→ 02§1 r10) [E4]
6. **Compile.** `method_hint` = ai → prompt in the model's order (table below); blender → lens, f-stop and keyframes via `studio_bpy.camera/animate_move`; code → a layout grid with the hero at a third and text in the negative space.
7. **Style frames first.** Make the image keyframe, then image-to-video. Pure text-to-video for every shot drifts in identity, palette and lens. (→ 02§1 r15) [E4]
8. **Animatic before any video credits.** Stills plus temp VO plus timing. Check clarity, continuity and rhythm, then go to gate G4. (→ 02§1 r17)
9. **Review** each shot against the shot checklist, then the whole sequence (rhythm, escalation, contrast, payoff).

## Rules (MUST)
- One shot = one idea = one primary action = **one camera move**. Sora, Veo, Kling and Seedance all degrade with simultaneous actions or moves. (→ C-02-023, C-02-028) [E2·V3]
- Pair every AI camera move with a speed or a duration, e.g. "slow dolly push-in over 4 seconds". There is no default speed. (→ C-02-030) [E2·V3]
- Phrase constraints positively ("the camera remains still"), or put them in the negative-prompt field where the API has one. (→ C-02-025) [E2·V3]
- Veo audio goes in its own sentences (`SFX:`, `Ambient noise:`), with dialogue in quotes. (→ C-02-024) [E2·V3]
- Lens → FOV on a 36 mm sensor (horizontal): 14 mm 104.3° · 24 mm 73.7° · 35 mm 54.4° · 50 mm 39.6° · 85 mm 23.9° · 135 mm 15.2°. Vertical on 16:9 for 24/35/50/85 mm: 45.7 / 32.3 / 22.9 / 13.6°. (→ C-02-001…005) [T]
- 180° shutter = 1/(2·fps), e.g. 1/48 s at 24 fps. Blender: `render.motion_blur_shutter = 0.5`. (→ C-02-008) [T]
- Push-in math: 15 % apparent growth from 3.0 m = 0.39 m of travel, i.e. 0.078 m/s over 5 s. The general form is travel = d·(1 − 1/(1+g)). (→ C-02-041) [T]
- Lighting ratio: 1 stop = 2:1, 2 stops = 4:1, 3 stops = 8:1. (→ C-02-009) [E4]
- Cut priority (Murch): emotion 51 > story 23 > rhythm 10 > eye-trace 7 > 2D plane 5 > 3D space 4. Never trade a higher item for a lower one. (→ C-02-017) [E4]
- Shot length is a **distribution**, not a constant. Hollywood went from ~10 s (1930s–40s) to < 4 s (post-2000). Log the median and the range, not just the ASL. (→ C-02-011, C-02-016) [E1/E5]

## Defaults (tunable; mostly K/E4 — calibrate)
| Parameter | Default | Ref |
|---|---|---|
| Lens psychology | 14–24 mm space, unease, energy · 35 natural/documentary · 50 neutral · 85 portrait, isolation · 135+ compression, surveillance | 02§1 r5, C-02-020 [E4] |
| Camera move default | locked-off or a very slow push-in; motion must be motivated | 02§1 r6 [E4] |
| Move speeds | slow push-in 3–8 s for 10–25 % size change; whip pan 4–8 frames; crash zoom 6–12 frames; orbit 90° in 5 s (18°/s); ease in/out | 02§1 r7, §21.2 [K] |
| Handheld (CG) | Noise modifier, amplitude 1–3 cm, about 1 Hz | 02§21.2 [K] |
| Rack focus | 12–24 frames | 02§21.2 [K] |
| Shot durations | establishing 3–6 s · dialogue MS/CU 2–5 · reaction 1–2 · action 0.5–2 · hero 3–5 · insert 0.8–1.5 · text hold ≥ max(1.5, words/3.3 + 0.5) s | 02§1 r18 [K] |
| Short-form rhythm | hook: a cut or move every 1.5–3 s; explainer 3–6 s per concept; mood piece 4–8 s; music montage 0.5–1.5 s | 02§22.2 [K] |
| Cut change | ≥ 2 size steps or ≥ 30° angle change; ≤ 3 consecutive shots of the same size | 02§1 r19 [K classic] |
| Longest shot | reserved for the peak or the reveal | 02§22.2 [K] |
| Depth | FG/MG/BG with ≥ 2 depth cues (overlap, size, haze, falloff, parallax) | 02§1 r8 [E4] |
| Placement | thirds by default; centre + symmetry for authority, comedy or dread; give lead room in the direction of gaze or motion | 02§1 r9 [E4] |
| Lighting ratio by mood | 1:1–2:1 comedy/commercial · 3:1–4:1 drama · ≥ 8:1 noir/horror | 02§1 r11 [E4] |
| Kelvin | tungsten 3200 · daylight 5600 · overcast/shade 6500–7500 · golden hour 3500–4500 · blue-hour sky 9000–12000 | 02§1 r12 [E4/E5] |
| Vertical 9:16 | faces and subject in the centre 60 %, MCU/CU-heavy, keep key content within y 108–1600 and x 60–960 (Reels: 220 top / 420 bottom) | C-02-031/032 [E5·V3] |
| Lens kit | one lens family, one palette and one movement language per sequence | 02§1 r24 [E4] |

## Decision rules: emotion → shot (→ 02§2.3) [E4 conceptual / numbers K]
| Intention | Size | Angle | Lens | Move | Light |
|---|---|---|---|---|---|
| Intimacy | CU/MCU | eye level | 50–85 mm f/1.8–2.8 | locked or very slow push-in | soft motivated key 2:1–3:1, warm |
| Power | MS–MCU | low 10–25° up | 24–35 | slow push or dolly with the subject | hard top/back light ≥ 4:1 |
| Vulnerability | WS/EWS | high 15–45° down | 24–35 | slow pull-out or static | flat/dim, cool |
| Unease | any | dutch 5–15° | 18–28 | handheld micro-drift | low-key 8:1, cyan/green cast |
| Isolation | EWS with negative space | eye or high | 24–35 wide or 135 compressed | static | muted |
| Surveillance | MS/WS | high or through an obstruction | 135–300 | locked, tiny drift | naturalistic |
| Awe/scale | EWS with a tiny human | low or aerial | 14–24 | crane or drone reveal over 6–10 s | golden hour, backlit haze |
| Energy | MS/CU rapid | varied | 24–35 | handheld, whip | contrasty, mixed colour |
| Revelation | tight → reveal | — | — | pull-out, pan or rack focus | a light change |
| Nostalgia | MCU, shallow | eye | 50–85 | slow truck or arc | 3500 K, haze, bloom |
| Comedy | static, symmetrical | eye | 28–40 | locked; whip for punchlines | high-key 2:1 |
| Product hero | ECU macro + MS | low 5–15° | 50–100 macro | slow orbit 30–90° over 4–6 s | strip-softbox rim, gradient background |
| Explainer beats | problem: static wide with negative space · mechanism: push-in or lateral truck · proof: macro insert · payoff: pull-out to context | | | | |

## Compile tables
**Per-model prompt order** (→ 02§21.1; details in `ai-video-generation`)
| Model | Order | Duration | Notes |
|---|---|---|---|
| Veo 3.1 | Cinematography → Subject → Action → Context → Style & Ambiance | 4/6/8 s | timestamp blocks `[00:00-00:02]`; `SFX:` lines |
| Kling | Subject → Movement → Scene → (Camera, Light, Atmosphere) | 5/10 s (3.0: ≤ 15 s, ≤ 6 shots) | I2V: describe only the change; simple sentences; numbers handled poorly |
| Seedance 2.x | subject, action, scene, light/colour, camera, style, quality, constraints | ≤ 15 s (2.5: 30 s) | `Shot 1/2` labels; one move type per shot; `@Image/@Video` references |
| Runway | size, angle, move + speed, subject, lens, light | — | speed word mandatory |
| Sora 2 (API removed 2026-09; app only) | prose + Cinematography block + one action per line | 4–20 s | — |

**Director decision → Blender** (→ 02§21.2). Use `studio_bpy.camera(lens, fstop, focus)` and `animate_move`:
- **Framing distance:** d ≈ subject_h · f / (frac · sensor_h). Sensor height on 16:9 = 20.25 mm, so a 1.7 m person filling the frame height at 50 mm sits ≈ 4.2 m away. [K, standard thin lens]
- **CU emotion:** lens 85, d ≈ 1.5 m, `dof.use_dof=True`, `aperture_fstop=2.0`, `focus_object` = the eye.
- **Low angle:** camera z ≈ 0.4 m, lens 24.
- **Orbit:** parent the camera to an Empty at the subject and rotate the Empty.
- **Key at 4:1:** fill at 1/4 of the key's power; key colour via a blackbody node, e.g. 3600 K.
- **Vertical:** 1080×1920. With `sensor_fit` AUTO the 36 mm maps to the long axis, so re-pick the focal length when matching an AI prompt's "35 mm".

## Quality gate (shot level, 0/1 each; → 02§17)
- [ ] Intention sentence present; the shot serves it.
- [ ] One action, one move with a speed; the duration fits the model's limits.
- [ ] Size or angle changes ≥ 2 steps / 30° from the neighbouring shots.
- [ ] Axis, screen direction and eyeline are consistent with the neighbours.
- [ ] ≥ 2 depth cues; lead room present; the subject reads as a silhouette at thumbnail size.
- [ ] Every light is motivated; the ratio and Kelvin are stated.
- [ ] 9:16: subject and text inside the safe box.
- [ ] Sequence: the intensity graph shows ramp → peak → release on the contact sheet; the longest shot sits at the peak.

## Failure modes → fixes
| Symptom | Cause | Fix |
|---|---|---|
| "AI look": floaty, aimless camera | unmotivated or unspecified move | lock off, or one motivated move with a speed |
| Identity, palette or lens drift across shots | text-to-video per shot | style frame → I2V; the same lens token and bible suffix in every prompt |
| Jump-cut feel | too little size/angle change | ≥ 2 steps or ≥ 30° |
| Flat, video-ish image | no depth layers, 1:1 light | add FG/BG, haze, a motivated key at 3:1–4:1 |
| Confusing geography | no establishing shot or axis crossed | add an establishing shot; keep the axis side in the spec |
| Monotone rhythm | constant shot length | plan a duration distribution from the intensity graph |
| AI model ignores the move | several moves or actions | split into two shots |

## References
- research/02 §0 claims, §1 rules, §2.3 emotion table, §3–10 vocabulary, §11 DP parameter sets (partly K), §13 AI prompts, §16 failure modes, §17 checklists, §21 AI translation, §22 shot-list grammar, §23 worked shot specs.
- templates/shot.schema.json; tools/blender/studio_bpy.py.
