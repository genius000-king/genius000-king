# Look-dev: colour, materials and detail until the numbers match

## Loop
1. Render **one hero still** at the final aspect: 50 % size, 64–96 spp.
2. Score it:
   `python3 -I scripts/look_metrics.py --ref ref_a.jpg ref_b.jpg --ours hero.png`
   Use 2–4 reference frames of the same kind of shot (day, medium).
3. Make a **labelled side-by-side** (reference | ours) and view it. The user judges side by side, so you should too.
4. Change **one group**: light → materials → camera/composition. Re-score.
5. Stop when every metric is in its band **and** the side-by-side holds up on the 7 axes in SKILL.md.
   Our robot took 6 iterations, look1 → look6. Budget for that.

## Colour management (the first thing that broke)
- **View transform.** For saturated product colours use **"Khronos PBR Neutral"**. AgX desaturates and shifts hot saturated reds toward pink and orange: our red came out (225, 91, 79). Under Neutral it came out (181, 33, 47) against the reference's (176–196, 17–43, 39–56).
- **Exposure.** Set it with `view_settings.exposure`; −0.45 was right for a sun-key scene. Never dim lights to fix exposure.
- **Base colour.** Linear and darker and bluer than you expect: red `(0.46, 0.008, 0.034)` renders as about sRGB (184, 26, 41).
- **Subsurface on a hard plastic** pinks it. Leave it off.
- **Measure warmth (R−B).** It drifts as you add warm lights. Our final renders came out 48–55 against the reference's 37–47.

## Material recipes that read as real
| Surface | Recipe |
|---|---|
| Satin moulded plastic (ABS) | rough 0.40 ± 0.04 noise; coat 0.12 at coat roughness 0.22; Specular IOR Level 0.5; **orange-peel**: noise scale 3200 → Bump strength 0.025, distance 0.3 mm |
| Metal caps / axles | metallic 1, base 0.10, rough 0.38 ± 0.08 |
| Oiled oak worktop | Poly Haven `white_oak_veneer`; object-space mapping with tile 0.55 m rotated 90° so the grain runs along the top; hue 0.48, sat 1.3, val 1.05; **Gamma 1.35 for grain contrast**; rough 0.30–0.50; coat 0.18 / 0.28; normal 0.35 |
| Painted plaster wall | `painted_plaster_wall`, tile 1.4 m, sat 0.08, val 1.36, tint (1, .97, .93): near-white and warm; normal 0.18 |
| Emissive display dots | emission colour (1, .95, .90) × 14, driven per cell by an image (Closest, Non-Color) |
| Shadow-only casters | any dark material; set `visible_camera=False` and `visible_glossy=False` on the object |

Why each choice:
- **Object-space mapping** (`TexCoord.Object`) gives real-scale texture without UV unwraps, and scale stays consistent across objects.
- **Gamma, not BrightContrast.** BrightContrast on a tinted wood shifted it red. Gamma is hue-safe.
- **Scanned textures beat procedurals for wood and plaster.** The user compares grain and pores, not "is it brown". Source: `tools/polyhaven.py` (CC0, cache, log the licence).
- **The world stays neutral** (bg saturation in the reference band), so the hero colour is the only saturated thing: the "one-colour rule".

## Model detail ladder (what moves "primitive" → "product")
1. **Bevel everything**, 2–4 segments. A sharp CG edge catches no light.
2. **Panel logic.**
   - Split shells into front and back with a **dark parting seam** about 1.2 mm wide.
   - Add grooves on drums.
   - Add a foot ring and a collar.
3. **Real holes.** The grille is real geometry: a 16-gon hole per cell, bridged to the cell square, welded, then Solidify. Booleans on a curved, bevelled shell destroyed the head. A painted hole has no depth, so it gets no shadow and no specular rim.
4. **Small functional parts.** Screw caps, a sensor, a status LED, axle caps. Mix materials: plastic, gunmetal, dark rubber.
5. **Proportions as a designer toy.** The head is a panel (112 × 34 × 112 mm), not a cube. The display sits in the top third of the frame.
6. **Bevel on the mesh after scale is applied.** `sb.box` bakes location into the mesh. Build at the origin, then place it. Otherwise the origin and pivots end up wrong.

## Composition of the set
- Use **real scale in metres**: worktop 35 mm thick, the wall 20 cm behind the hero.
- Two neutral, out-of-focus props at 0.3 m to the sides (a vase, a pot). They give depth and scale without stealing colour.
- Check every camera angle for **seeing past the set** (sky or void at the edges). If it does, move it to a 3/4 angle with the wall behind, or extend the set.
