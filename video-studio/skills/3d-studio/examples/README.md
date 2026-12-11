# Worked example: original desk-robot product ad (9:16, 24 fps, 144 BPM)

Copied from `projects/product-character-ad/`. They run there, and the paths inside point to that project's `assets/` folder. Study and copy the **patterns**; do not reuse the robot design.

| File | Pattern worth copying |
|---|---|
| `robot_set.py` | `pbr_obj` (scanned PBR in object space with real tile size, hue-safe Gamma contrast, tint, coat) · satin plastic with orange-peel bump and no SSS · `grille_panel` (real perforated geometry: 16-gon holes bridged to cells, welded, Solidify) · dot-matrix display as an Array of emissive discs sampling a 22×22 PNG per cell in object space · rig made of empties (animation = rotation keys only) · two-part shell with a dark parting seam · sun + shadow-only blinds and plant (invisible to camera and glossy) · cool low-strength sky fill · dim warm room bounce |
| `robot_anim.py` | Sticky-key performer with the head lagging 2 f · wake → whip 1 → whip 2 one-take on a 10-frame beat grid · montage of 6 cameras, one per beat (cuts via timeline markers) · COPY_LOCATION follow so tele shots keep the face framed · handheld NOISE · image-sequence face driven by `frame_duration` |
| `faces_seq.py` | A glyph library (capsule eyes, blink, look, happy arcs, heart, ring sweep, equaliser bars) as numpy masks with hard LED edges → face_####.png per frame |
| `beat.py` | A fully synthesised, licence-free 144 BPM funk score (kick, clap-snare, swung hats, filter-swept bass riff, e-piano stabs, pad, riser) plus frame-locked SFX (boot chime, servo whines, whooshes on whips, blips on face changes) |

Measured cost: 540×960, 28 spp, 2 workers × 2 threads on 4 CPU cores ≈ 22.5 s per frame effective.
