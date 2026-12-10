---
name: cinematography
description: Director-of-photography craft for any medium (live action, Blender/CG, AI video, motion graphics) — shot size, angle, lens and FOV, depth of field, camera movement with numbers, composition and aspect ratio, continuity axis, lighting ratios/patterns/Kelvin, and Bruce Block visual-intensity planning. Use when filling the camera/lens/light fields of shot specs, setting Blender cameras and lights, translating a look into AI prompt phrases, or reviewing frames for optical/lighting quality.
---

# Cinematography — Lens, Light, Camera (DP craft)

> **Paths:** every path in this skill is relative to the framework root (the folder that holds `AGENTS.md`; this file is at `skills/<name>/SKILL.md` there; if you reached it through a symlink or plugin cache, resolve it with `realpath` first). Project files live in the user's workspace under `projects/<slug>/`.

> Evidence: `research/02-directing-cinematography.md` (C-02-001…043; §3–§11, §21–§23), lighting/camera in Blender `research/10-blender-pipeline.md`, style cards `research/17-3d-cgi-styles.md`. Numbers with no claim ID in research/02 §3–§19 are pass-1 **K**: they appear here only as DEFAULTS, never MUST.

## Scope
- IN: per-shot optical design (size, angle, height, focal length, f-stop, focus, move, speed, easing), composition and aspect, the 180°/30° axis, lighting design (ratio, pattern, hardness, Kelvin, motivation, atmosphere), and the visual-intensity plan (Block) across the sequence.
- OUT: palette, grade and LUT → `color-typography` (colorist). Pacing/cut points → `editing-assembly`. Model-specific prompt syntax → `ai-video-generation`. bpy implementation → `blender-3d`.

## Inputs → Outputs
- Inputs: `script/script.yaml` (beats + intensity), `bible/style.md`, `shots/<id>/spec.json` drafts.
- Outputs:
  - `bible/camera_light.md`: lens kit (≤ 3 focal lengths), base lighting ratio, Kelvin pair, movement vocabulary allowed, aspect ratio, and the **visual-intensity graph** (beat → intensity 1–10 → which Block component changes).
  - The camera/lens/light fields of each `spec.json` (schema: `templates/shot.schema.json`).
  - `bible/lighting/<setup>.md`: a top-down diagram (ASCII is fine) with key/fill/rim positions, ratio, Kelvin.

## Procedure
1. **Intensity curve first.** Score each beat 1–10. Define the baseline (affinity) look, then plan which ONE Block component contrasts at each rise and 2–3 at the climax (→ C-02-043).
2. **Lens kit.** Choose ≤ 3 focal lengths for the whole piece (e.g. 24 / 40 / 85). A restricted kit is what makes CG and AI look "shot", not generated.
3. **Per shot fill:** size → angle/height → focal length → f-stop/focus → move (type, distance or angle, duration, easing) → composition note → lighting setup id.
4. **Compute, don't guess.** FOV from focal length; push-in distance from desired size growth (`d_new = d / growth`); 180° shutter blur = 1/(2·fps) (→ C-02-001…005, 041, 008).
5. **Axis map** for every scene with ≥ 2 subjects or a motion vector: write which side the camera lives on and each subject's screen direction into every spec.
6. **Light every setup from a motivated source** (window, lamp, screen, sun, fire, neon), then set the ratio by the beat's intensity.
7. **Contact-sheet review.** Thumbnail the sequence; the intensity graph must be visible as change in space/tone/color/movement. If it isn't, the plan failed.

## Rules (MUST)
- FOV on a 36 mm-wide sensor: 24 mm = 73.7°, 35 mm = 54.4°, 50 mm = 39.6°, 85 mm = 23.9° horizontal; vertical on a 16:9 crop 45.7 / 32.3 / 22.9 / 13.6°. Blender's default `sensor_width` is 36 mm, so these map 1:1 to `cam.data.lens`. (→ C-02-001…006) [T]
- Push-in sizing: growth g from distance d means the camera travels d·(1 − 1/g). 15 % growth from 3.0 m = 0.39 m. (→ C-02-041) [T]
- 180° shutter = exposure 1/(2·fps); at 24 fps = 1/48 s. In Blender use motion blur `shutter = 0.5` for the same look. (→ C-02-008) [T]
- Lighting ratio is counted in stops of key over fill: 1 stop = 2:1, 2 = 4:1, 3 = 8:1. 1:1 is flat, 4:1 dramatic, 8:1 noir/horror. (→ C-02-009, C-02-010) [E4]
- Visual intensity is raised by **contrast** and lowered by **affinity** across seven components: space, line, shape, tone, color, movement, rhythm. (→ C-02-043) [E4]
- One primary camera move per AI shot; pair every move with a speed or duration word. (→ C-02-023, C-02-030) [E2·V3]
- Long lens compresses depth and flattens faces; wide lens exaggerates approach speed. Choose the lens for the emotion, then move the camera to fix the size. (→ C-02-020) [E4]
- Report shot-length statistics as **median + distribution**, not ASL alone. (→ C-02-016, C-02-011) [E1/E5]
- Never compose key content in platform UI zones: 9:16 TikTok margins top 108, bottom 320, left 60, right 120 px. (→ C-02-031) [E5·V3]

## Defaults (tunable; K unless tagged)
| Parameter | Default | Ref |
|---|---|---|
| Shot sizes by body cut | MWS knees · cowboy mid-thigh · MS waist · MCU chest · CU face | C-02-018 [E4] |
| Cutting between sizes | change ≥ 2 sizes or ≥ 30° of camera position | 02§3, §8 |
| Scene shape | open wide → tighten as emotion rises → wide for release | 02§3 |
| AI faces | MS or tighter; small faces in WS distort | 02§3 [E5] |
| Focal roles | 14–24 space/unease · 28–35 storyteller · 40–50 neutral dialogue · 65–85 portrait · 100–135 isolation/product macro · 200+ compression | 02§5 (boundaries disagree, C-02-019) |
| f-stop | f/2.8–4 cinematic default; f/1.4–2 dreamy (AI "bokeh blob" risk); f/5.6–8 groups; f/11–16 deep focus | 02§5 |
| Move speeds | pan 10–20°/s (reveal 30) · tilt 10–25°/s · push 3–8 s for 10–25 % growth · truck 0.5–1.5 m/s · gimbal walk 1.2–1.5 m/s · drone 3–5 m/s · orbit 90–360° in 4–10 s · whip 4–8 frames · rack 0.5–2 s | 02§6 |
| Ken Burns | scale 1.00→1.15 over 4–6 s (≤ 1.3 strong), ease `cubic-bezier(0.4,0,0.2,1)` | 02§6 |
| Camera height | eye 1.6 m · low 0.3–1 m · product counter 0.9 m | 02§4 |
| Dutch | 5–30°, sparingly; > 30° reads comic | 02§4 |
| Headroom MCU/CU | 5–10 % of frame height; look room on the facing side | 02§7 |
| Depth layers | dark out-of-focus FG 5–15 % of frame · subject MG · lit hazy BG | 02§7 |
| 9:16 subject zone | center 60 % width, 15–70 % height; native 9:16 generation, never crop 16:9 | 02§7 |
| Ratio by genre | comedy/commercial 1.5–2:1 · romance 2–3:1 · drama 4:1 · thriller/noir 8:1 · chiaroscuro 16:1 | 02§10.1, §10.3 |
| Kelvin | candle 1850 · tungsten 2700–3200 · golden hour 3500–4500 · midday 5200–5600 · overcast 6500–7000 · shade 7500–8000 · blue hour 9000–12000 apparent | 02§10.2 |
| Practicals | 2–3 kK warmer than key, dimmed below clipping | 02§10.1 |
| Cheapest "cinematic" | mixed temperature: warm practical vs cool ambient + haze for depth | 02§10.2 |

## Decision rules
- **Emotion → lens/move:** dread or realization → slow push on a wide-normal lens; isolation → pull-out or long lens with negative space; power → low angle 10–30° up; vulnerability → high angle 15–45° down; instability → handheld or dutch (never both, never whole film).
- **Light → genre:** high-key soft for explainer/product/comedy; low-key hard top/side for thriller; golden backlight + haze for romance/epic; neon rim cyan/magenta for sci-fi/music.
- **Key pattern:** Rembrandt (45° side, 45° up) default for drama; butterfly for beauty; split (90°) for duality; under-light only for horror; top light for menace.
- **Where the look lives by medium:**
  - Blender → real values (lens mm, `dof.aperture_fstop`, light watts/Kelvin via blackbody, volume scatter density).
  - AI video → words in fixed order: size, angle, move+speed, subject, lens, light (→ C-02-030). Lens numbers act as style tokens, not physics.
  - Motion graphics → simulate: parallax layers, 2.5D camera, blur by depth, light wraps and vignettes.
- **Aspect ratio:** 2.39 epic/landscape · 1.85 classic · 16:9 YouTube default · 4:3 nostalgic/intimate · 4:5 feed · 9:16 shorts. Changing ratio mid-piece must be a story event (→ C-02-038).
- **Reference DPs as parameters, never names in prompts:** translate a style (research/02 §11 table) into lens/move/composition/palette/light/pacing values.

## Quality gate
- [ ] `camera_light.md` has the intensity graph, lens kit (≤ 3), base ratio and Kelvin pair.
- [ ] Every spec has size, angle, focal length, f-stop, move with duration, and a lighting setup id.
- [ ] No consecutive same-subject shots within 30° and < 2 size steps (unless it is an intentional jump cut).
- [ ] Axis respected or the crossing is motivated (neutral shot / visible move / beat).
- [ ] Every frame has a motivated key, a separation light or tonal separation, and a catchlight on faces in CU.
- [ ] Contact sheet shows the planned intensity changes.

## Failure modes → fixes
| Symptom | Cause | Fix |
|---|---|---|
| CG looks like a screensaver | 18–35 mm everywhere, f/22-style everything sharp, constant orbit | lens kit 24/40/85, f/2.8–4, motivated moves with eased start/stop |
| Flat, "TV" image | 1:1 ratio, frontal key | key 45° off-axis, 4:1, rim or BG light, practicals |
| Dead CG faces | no catchlight | small specular light near camera axis |
| Viewer disoriented in dialogue | axis crossed | re-shoot with camera on one side; insert neutral shot |
| AI ignores camera move | two moves or no speed word | one move + duration ("slow push-in over 4 s") |
| Push feels too fast | wide lens near subject | longer lens from farther back, or smaller growth |
| Vertical shot feels empty | cropped 16:9 or wide shots | native 9:16, MCU/CU, tilts/pedestals |

## Tools & commands
- FOV / push math: `python3 -c "import math;f=40;print(2*math.degrees(math.atan(36/(2*f))))"`.
- Blender camera, DOF, lights, sky: `tools/blender/studio_bpy.py` (see `skills/blender-3d`). Easing curves into Blender keys: `tools/motion/bezier_to_blender.py`.
- Contact sheet for the intensity check: `python3 -I tools/qc/contact_sheet.py sheet IN.mp4 OUTDIR --every 2`.

## References
- research/02 §0 claims, §3 sizes, §4 angles, §5 lens/DOF, §6 moves, §7 composition/aspect/vertical, §8 continuity, §9 Block, §10 lighting, §11 DP parameter sets, §21 direction→AI translation, §22 shot-list grammar, §23 worked specs.
