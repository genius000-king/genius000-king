# Case studies: what the user criticised, and what fixed it

## 1. Desk-robot product ad (9:16, vs a pro CG portfolio piece)

**Brief.** The user sent a 35 s reference and wanted to see whether we could reach that level in Blender: backgrounds, light, materials, texture, animation.

**Round 1: concepts rejected.** I offered 4 story concepts. All were rejected as "rubbish". The user wanted a **craft proof**, not ideas.
*Lesson:* when someone brings a reference and asks "can you do this?", the deliverable is matching quality on the same kind of shot. Build that first.

**Round 2: "no comparison… sky and earth"** against the first still. The 7 axes and their fixes:
| Axis | What was wrong | Fix that worked |
|---|---|---|
| Colour | AgX turned the red pink/orange (225, 91, 79) | Khronos PBR Neutral, base (0.46, .008, .034), no SSS → (181, 33, 47) |
| Wood | wild orange, no grain | scanned white oak, object space, tile 0.55, Gamma contrast, coat |
| Detail | cube head, boolean holes | panel head, real perforated grille, parting seam, grooves, caps, LED, orange peel |
| Shadows | soft and grey | sun + blinds + plant gobo, invisible casters |
| Light | flat (bounces overpowered the sun) | one sun key, sky 0.14 fill, dim warm bounce; key:fill measured at 2.2 |
| Wall | concrete grey | near-white painted plaster |
| Animation speed | floaty, even timing | 4–6 frame whips, 2-frame head lag, anticipation and overshoot, hits on a 10-frame beat |

The look was made measurable with `look_metrics.py`: 6 iterations to get inside the bands.

**Round 3: "where's the full video?"** I rendered an 8 s motion test (192 frames, about 1.5 h). The user expected the full 35–40 s piece. Then planning a 5 h render, after hours already spent, made the user stop the job.
*Lessons, now rules in SKILL.md §0:*
- Agree the deliverable length before any rendering.
- State the render budget in hours, with cheaper options (half res upscaled ≈ 1 h for 35 s).
- Show a full-length flipbook before the final pixels.
- Never present a test as if it were the work.

**What stayed below the reference** (told to the user):
- The motion was still more mechanical.
- Only one set.
- A synthesised score is below a produced track.
- The wood was slightly flatter.
- Our frames ran warmer (R−B 48–55 against 37–47).

## 2. «الهرم الأكبر» 3D explainer (16:9, 55 s), delivered v002, QC PASS
- **A world, not a diagram.** Real terrain, the neighbouring pyramids, 160 scanned boulders, and scale told through things people recognise.
- **Light cheated per shot** with CONSTANT sun keys at each cut.
- **Self-review caught:**
  - the wrong culture of a prop (a Chinese vase);
  - the sun placed in the north (compass vs math angle);
  - a section face that read as graph paper;
  - cartoon dust clouds → fbm-textured dust.
- **QC fail v001.** True peak −0.4 dBTP on the AAC file while the PCM read −1.9. Fixed by measuring the encoded file and looping the limiter (now built into `finish.py`).
- Render: 1280×720 at 10 spp + OIDN, two resumable workers, finished to 1080p.

## Pattern across both
The user judges by putting it **side by side with the best work they have seen**. Win on measured look first, then motion, then story. Always say what is still short; the user values honesty over hype.
