# Camera and edit inside Blender

## Rig (rig_kit.cam_rig)
- Root empty with TRACK_TO to an aim empty.
- The camera is a child of the root, with local z roll = dutch.
- Keys go on root and aim locations (`move`). The aim makes framing intentional; the roll is independent.
- **Follow.** `follow(aim, head, [(f, 0), (f + 5, 1)])` blends the aim onto the moving head. Use it for every tele (≥ 85 mm) shot: without it, the macro framing cut the head off as soon as the character moved.
- **Handheld.** `handheld(cam, 0.004, 10)`: 0.002–0.006 rad, a 6–12 frame period. Never on the locked story-beat shot.
- **Cuts.** `bind_cuts([(1, camA), (85, camM0), ...])`. Timeline markers switch cameras, so the edit renders straight out of one scene. Lighting can be cheated per marker with CONSTANT keys.

## Shot grammar that matched the reference
| Shot | Lens | f-stop | Position idea |
|---|---|---|---|
| Hero medium | 50 mm | 2.8 | table height, 1 m out, wall behind |
| Face macro | 85 mm | 2.0–2.2 | 0.3–0.4 m, follow the head |
| Low macro | 28 mm | 2.8 | 3–4 cm above the table looking up, dutch 10–15° |
| Top-down insert | 50 mm | 2.2 | straight down from 0.6 m |
| Low 3/4 tele | 85 mm | 2.2 | wall behind, never sky |
| Wide world | 24–35 mm | 4 | locked, for scale and story beats |

- **Each cut changes angle by > 45°** and changes size. Two similar angles in a row read as a jump cut.
- **Whip as transition.** Move the camera 25–40 cm and swing the aim within **5 frames**, landing on the beat. Motion blur shutter 0.5. Ease the neighbour keys so start and end are soft and the middle is violent.
- **Lens animation** (50 → 85 during a whip) hides the change of size. Key `cam.data.lens`.
- **9:16 composition.** The display or face sits in the top third, and there is room for an overlay in the upper wall area or the lower third. Recompose for vertical; never crop a 16:9 render.
- **Depth of field.** Focus object = the head. Shallow on tele, deeper on wide. Seven aperture blades for the bokeh shape.
- **The first frame matters.** The opening (sleeping) pose must sit inside the frame. Check frame 1 of every shot in the flipbook contact sheet.

## Edit checks (on the flipbook)
- Cut frames equal beat frames (± 0).
- No shot under 8 frames unless it is part of a deliberate per-beat montage.
- Stillness is used once, for the story beat.
- End card ≤ 2.5 s, on the product, with the brand composited (not modelled text).
