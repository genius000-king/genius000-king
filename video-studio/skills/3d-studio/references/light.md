# Light: one motivated key, gobo shadows, lifted cool fill, and how to change time of day

## The daylight interior rig (what matched the reference)
- **Sun lamp (the key).** Elevation 22°, azimuth −44° (front-right; math angle CCW from +X), strength 9, angle 0.9° (crisp but not razor), 4700 K. Aim with `sb.aim_sun(sun, elev, az)`.
- **Sky (the fill).** `sb.world_sky(..., strength=0.14)` with `sky.sun_disc=False` (the lamp does the sun). Low strength gives cool, lifted shadows.
- **Room bounce.** One area light behind the camera: (−0.4, −1.8, 0.5), 16 W, 3800 K, size 2.4. It warms the shadow side slightly.
  - Removing the ceiling bounce and dimming this one is what restored contrast. The first version had flat light because the bounces overpowered the sun.
- **Gobo.**
  - Venetian blinds: 17 slats, 2.6 × 0.045 m, at 0.17 m spacing. They hang 1.4 m up-sun of the subject (`d * 1.4`, with d the unit vector to the sun), rolled 22°.
  - A real plant model 1.5 m up-sun, aimed so its leaf shadow lands top-right on the wall.
  - Both are **invisible to camera and to glossy rays**: only their shadows exist.
  - A big plant in the wrong place blocks the sun everywhere. Scale it down and aim its shadow at a free wall area.
- **Targets measured on the hero.** key:fill (p90/p10 of hero luma) ≈ 2.1–2.6; p5 80–105; p95 240–250.

## Light rules
- **Exposure is set by the camera**, not by dimming lights.
- **One key.** Every other light fills less than the key. Measure, don't guess.
- **Practicals must emit.** Displays and lamps light their surroundings. Small emitters are noisy, so add a point light 2–3 cm in front of a glowing face, parented to it, with energy keyed to how much of the face is lit.
- **Glossy visibility** of casters matters: hidden slats still showed up in the robot's coat reflections until `visible_glossy=False`.

## Time of day and light changes
- **Sun sweep (time-lapse).** Keep the blinds and plant **fixed** and key only the sun's rotation; the stripes then sweep across the wall the way they really would. If the blinds are parented to a pivot at the subject and the pivot rotates, the stripe pattern stays centred and barely moves.
- **Sunset.** Elevation → 2–6°, colour → 2400–2700 K, strength fading to 0. World background strength 0.14 → 0.02.
- **Night.**
  - Moon: a second sun at 9000 K and 0.5–1 W/m² from the same window, so blue stripes stay.
  - Practicals at 1900–2900 K. The character's face as the key.
  - Room bounce down to about 10 %.
- **Snaps** (a light switch, a per-shot cheat at a cut): key the value with **CONSTANT** interpolation (`rig_kit.snap` / `key_value(..., "CONSTANT")`).
  - For lights, key on the frame of the switch.
  - For transforms, put the jump half a frame from a sampled frame, or motion blur will smear old and new together.
- **Cheat per shot.** Re-aim the sun at a cut so each angle gets the best shadow (the pyramid film did this). Audiences never track the sun across a cut.

## Failure → fix log
| Symptom | Cause | Fix |
|---|---|---|
| Flat, no shadow shape | bounces too strong vs the sun | remove the ceiling bounce, room bounce 16 W, sky 0.14, sun 9 |
| Concrete-grey wall | wrong texture or value | near-white painted plaster, val 1.36 |
| Red turned pink | AgX + SSS | Khronos PBR Neutral, no SSS, darker and bluer base |
| Sky visible past the set | camera at a side angle | 3/4 angles with the wall behind; extend the set |
| Leaf shadow covers everything | plant too big and too central | scale 1.0, aim at the top-right of the wall |
