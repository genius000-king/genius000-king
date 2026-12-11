# Reference teardown: turn "I like this" into numbers and rules

The user's reference is the spec. Teardown answers two questions: **what exactly makes it look and feel this way**, and **where can we beat it**.

## 1. Measure (2 minutes)
```bash
mkdir -p work/ref && python3 -I skills/3d-studio/scripts/teardown.py REF.mp4 work/ref [--hero-hue 170 8]
```
- **Hero hue band** is in OpenCV hue (0–180). Red is `170 8`, which wraps. Orange ≈ `8 22`, yellow `22 35`, green `35 85`, blue `95 130`, purple `130 160`.
- **View `contact.jpg`.** Flicker or flash shots can show up as two "cuts". Merge them by eye.

## 2. Watch it, frame by frame, at the places that matter
- Extract frames around every cut and every big onset:
  `ffmpeg -ss T -i REF -frames:v 12 -vf fps=24 out_%02d.png`
- Look at:
  - how a whip starts and ends (how many frames of blur);
  - how long a hold lasts;
  - which body part moves first;
  - when the face changes relative to the beat.

## 3. Write the notes in this order
This is the structure that produced a useful analysis (example: `projects/product-character-ad/reference_analysis.md`):
1. **Structure and edit.** A shot table with in/out, length, content and purpose. Name the rhythm pattern, e.g. *one-take hook with whips → one cut per beat → one cut per bar → music-drop gag → payoff → end card*.
2. **Music and sound.**
   - BPM, loudness and where the energy drops.
   - Which cuts land on onsets (within 1–2 frames?).
   - The arrangement *is* the edit plan.
3. **Light.**
   - The key's source, height, colour temperature and hardness.
   - The gobo (blinds or leaves).
   - The fill's colour and level (p5).
   - How highlights roll off (p95).
4. **Texture and design.**
   - Hero colour (RGB) and its share of the frame.
   - The neutral world materials.
   - Micro-detail: seams, holes, bevels, sheen.
5. **Camera.** Lens feel, depth of field, angles (table-level, dutch, top-down), handheld, whips, where the camera is locked.
6. **Why it works.** 3–5 principles, e.g. product = character, one colour = recall, light sells reality, a story beat inside an ad.
7. **Critique: where we beat it.** Dead air, a late brand, a flat middle, no character sound. This is where an original piece earns "better than the reference".
8. **Rules we keep.** A short list that the rest of the pipeline obeys.

## 4. Numbers from the desk-robot reference, as a sanity scale
| Measure | Value |
|---|---|
| Format | 720×1280, 30 fps, 35.4 s |
| Shots | 18 |
| Median shot | 0.52 s |
| Tempo | 143.6 BPM |
| Loudness | −13.7 LUFS, TP +0.1 |
| Day shots | p5 80–105, p50 160–210, p95 231–250, bg sat 46–80 |
| Hero red (sRGB) | ≈ (171–196, 17–43, 39–56); 6–28 % of frame |
| Warmth (R−B) | 37–47 |

## Originality line
Keep:
- pacing patterns;
- lighting logic;
- material quality;
- camera grammar.

Replace with your own:
- the character or product design;
- the brand and logo;
- the music (compose it);
- any specific gag staging.
