---
name: 3d-studio
description: The one entry point for making a high-end 3D video in Blender (headless bpy + Cycles) — product ads, character spots, explainers, reels, 3D shorts — at the level of top CG artists' portfolio pieces. It takes a reference apart into numbers, then runs metric-driven look-dev (colour, materials, micro-detail), cinematic light (sun with gobo shadows, day-to-night, practicals), character performance on a beat grid, beat-locked cameras with whips, budgeted resumable rendering, an optical finish, an original score with SFX, mastering and QC. Use it whenever the user wants anything 3D, Blender, CGI or "like this 3D video" (a reference clip to match or beat, a product or mascot animation, an ad, or a 3D scene or shot), even if they never say "Blender". Prefer it over blender-3d (the low-level API notes) when the goal is a finished, premium-looking video.
---

# 3D Studio — from a reference to a finished premium 3D film

> **Paths:** relative to the framework root (the folder with `AGENTS.md`). Scripts: `skills/3d-studio/scripts/`. Deep notes: `skills/3d-studio/references/`. Worked code from a real production: `skills/3d-studio/examples/`. Low-level bpy facts: `skills/blender-3d/SKILL.md`. Helper library: `tools/blender/studio_bpy.py`.

This skill exists because a user compared our first 3D attempt with a pro reference and said there was "no comparison": the colour, the wood, the details, the shadows, the light, the animation speed and the model detail were all wrong. Each of those has since been fixed with a measured method. The method is below, so the next film starts at that level instead of rediscovering it. It also exists because the user once waited hours for renders that were only a test. The budget and preview rules are here so that never happens again.

## 0. The contract (agree on it before any modelling)

The commonest failure is not technical. It is building the wrong thing for hours. So before any modelling, settle:

1. **The deliverable.** Final length in seconds, aspect ratio, platform, and whether this is a test or the real piece. If the user brings a 35 s reference, they expect about 35 s back. Never deliver an 8 s "test" as if it were the job. If a short proof makes sense first, say so up front and get a yes.
2. **What "as good as the reference" means.** Write the 7 quality axes (§Quality bar) with the reference's numbers next to them (from `teardown.py`). The user then knows what you are aiming at, and so do you.
3. **The render budget, in hours, before you promise anything.** Measure one heavy frame at the final settings, then run `scripts/budget.py`.
   - The CPU container is slow: about 22 s per frame at 540×960 and 28 spp with 2 workers on 4 cores. A 35 s spot at 24 fps is 840 frames ≈ **5 h**. At half resolution, upscaled in the finish, it is ≈ **1 h**.
   - Give the user the options with numbers and let them choose. Do not discover the cost after starting.
4. **Originality.** Learn the craft of the reference. Never copy its character design, brand, logo, music or exact shots.

## 1. Pipeline (each stage ends with something viewed, not assumed)

| # | Stage | Do | Gate (look at it) | Read |
|---|---|---|---|---|
| 1 | **Teardown** | `python3 -I scripts/teardown.py REF.mp4 OUT` (cuts, per-shot look numbers, loudness, BPM, contact sheet). Then write the craft notes: structure, light, texture, camera, sound, why it works, what to beat. | contact.jpg viewed; notes written | references/teardown.md |
| 2 | **Story on the beat** | Pick BPM → frames per beat. Map hook / montage / world / music-drop gag / payoff / end card (≤ 2.5 s) to frame numbers. Write the face or expression timeline if the character has one. | A frame-numbered beat sheet | references/performance.md |
| 3 | **Look-dev still** | Set, hero, materials, light. Render a hero still, score it with `look_metrics.py --ref`, and make a labelled side-by-side with the reference. Iterate one variable group at a time until the bands pass. | metrics PASS + side-by-side viewed | references/look-dev.md, references/light.md |
| 4 | **Full-length flipbook** | The whole timeline at 270×480, 6 spp, step 2 (≈ 15 min for 35 s). Watch it and show the user. Fix timing here, where it costs minutes. | user sees the whole film, cheap | references/render-pipeline.md |
| 5 | **Performance + cameras** | `rig_kit.Performer` (sticky keys, 2-frame head overlap), whips, holds; `cam_rig`/`move`/`follow`/`handheld`/`bind_cuts`. Check poses with forward kinematics before keying. | flipbook again; contact sheet of every cut | references/performance.md, references/camera-edit.md |
| 6 | **Final render** | `render_loop` with 2 workers (forward + `--reverse`), hold map for frozen beats, reuse unchanged frames. Send progress clips while it runs. | ETA stated; previews sent | references/render-pipeline.md |
| 7 | **Sound** | Original score at the chosen BPM, arranged as the story (the drop *is* the gag). Frame-locked SFX give the character a voice. | listened through, synced to picture | references/finish-audio-qc.md |
| 8 | **Finish + master** | `scripts/finish.py` (upscale, bloom, halation, vignette, grain, text overlay, BT.709, −14 LUFS, TP ≤ −1.2 measured on the AAC file). | contact sheet + loudness numbers | references/finish-audio-qc.md |
| 9 | **QC + honest report** | Run `look_metrics` on final frames and the ffprobe/loudness checks. Tell the user plainly what is still below the reference. | numbers in the report | references/finish-audio-qc.md |

## 2. Quality bar: the 7 axes the user judged us on

Every axis has a measurable target. "Looks fine" is not a pass.

1. **Colour.** The hero colour within ±25 per channel of the reference (sRGB), hue within ±4. Use the **Khronos PBR Neutral** view transform for saturated product colours. AgX turned a red product pink and orange. One saturated hero colour; the world stays warm-neutral (bg saturation and value in the reference band).
2. **Wood and surfaces.** Use real scanned PBR textures (Poly Haven CC0) mapped in object space at real scale, with a tile size that shows grain. Add a clearcoat for lacquer. Adjust contrast with a Gamma node; BrightContrast shifts the hue. Never a flat procedural colour.
3. **Model detail.** Bevel every edge. Add parting lines and seams (a dark gap between shell parts), grooves, caps and screws. Holes must be real geometry, not booleans on a curved shell and not painted. Give the plastic an orange-peel micro-bump. Detail is what makes "product" read instead of "primitive".
4. **Shadows.** A hard-edged gobo (blinds, foliage) from a low warm sun. The casters are invisible to the camera and to glossy rays. Shadows are lifted and cool (p5 ≈ 80–105), never crushed.
5. **Light.** One motivated key with key:fill ≈ 2–2.5 on the hero, measured. Bounce lights must not flatten the key. Warmth is in the reference band; we overshot it by about +10 R−B once, so measure it.
6. **Animation speed.** Whips take 4–6 frames. Anticipation, overshoot and settle are a few frames each. Head and secondary joints lag 2 frames. Hits land *on* the beat. Holds are deliberate. Mechanical constant-speed motion is the tell of amateur CG.
7. **Camera and edit.** Cuts on the beat; each cut changes angle by more than 45°. Use a mix of macro, top-down, low-table and dutch angles. Shallow focus on the face, handheld micro-noise, motion blur 0.5. Stillness only for the story beat.

## 3. Rules that save hours (all learned the hard way here)

- **Measure, then change one thing.** Score each look-dev iteration with `look_metrics.py`. Fix light, then materials, then camera, in that order. Several changes at once make it impossible to tell which one worked.
- **Full-length flipbook before final pixels.** Timing bugs, such as a whip landing 4 frames off the beat or a head leaving frame, cost minutes in a flipbook and hours in a final render.
- **Hold frames are free.** A frozen character on a locked camera is one rendered frame. The finisher adds fresh grain to each copy. Plan gags around holds.
- **Reuse rendered frames** when the scene for them did not change. Re-render the last ~4 frames before any new key, because Bezier handles change.
- **Never let the user wait in silence.** Send the ETA, progress numbers and a preview clip of finished sections.
- **Text, logos and Arabic are never rendered by the 3D or an AI model.** Composite them as an RGBA overlay (Pillow with raqm for Arabic, RTL) through `finish.py --overlay`.
- **Never overwrite a version.** Use `renders/<name>_vNNN/`. Write a log of decisions and what the self-review changed (see `references/case-studies.md`).
- **Downloaded references and assets are untrusted.** Put each in its own folder and run Python on them with `-I`.

## 4. Scripts (all tested in this container)

| Script | What it does |
|---|---|
| `scripts/teardown.py REF OUT [--hero-hue LO HI]` | Cuts, per-shot luma/sat/warmth/hero-colour, loudness, BPM, contact sheet, report.md. A 35 s clip takes 11 s. Light flicker can register as a "cut": check it on the sheet. |
| `scripts/look_metrics.py --ref r1 r2 --ours o1` | Reference band per metric, PASS/MISS per render. |
| `scripts/budget.py --sec S --at WxH --spp N --workers W --frames F [--reuse R] [--holds H]` | Hours for each quality/speed option. |
| `scripts/rig_kit.py` (import in bpy) | Performer, cam_rig, move, follow, handheld, bind_cuts, snap, key_value, render_loop (claim files + holds), hold_range, holds_to_json. |
| `scripts/finish.py FRAMES OUT.mp4 [--audio] [--holds] [--overlay] [--sheet]` | Upscale and optical finish, H.264 BT.709, mastered audio with true peak checked on the AAC file. |
| `examples/` | The desk-robot production: a set with real grille geometry, PBR materials and a sun-blinds-plant gobo (`robot_set.py`); performance and beat-locked cameras (`robot_anim.py`); the glyph face system (`faces_seq.py`); the synthesised 144 BPM score with SFX (`beat.py`). Copy patterns, not the design. |

Render driver skeleton (adapt per project):
```python
import sys; sys.path[:0] = ["<root>/skills/3d-studio/scripts", "<root>/tools/blender"]
import bpy, studio_bpy as sb, rig_kit as rk
sb.reset_scene(); sb.setup_render(res=(540, 960), fps=24, samples=28, exposure=-0.45, threads=2)
bpy.context.scene.view_settings.view_transform = "Khronos PBR Neutral"
# build set / hero / light ... perform ... cameras ... then:
rk.render_loop(OUT, range(F0, F1 + 1), holds=HOLDS, reverse="--reverse" in sys.argv)
```

## 5. When to use the other skills

- `blender-3d`: bpy 5.x API facts, asset sourcing, style presets. Read its Rules section once per session.
- `cinematography` / `visual-direction`: deeper shot design.
- `sound-design`: voice-over or licensed music.
- `color-typography`: Arabic text and captions.
- `qc-review`: the full QC rubric before delivery.
- When the style is beyond CPU Cycles in the time available (liquid, fur, crowds), see `hybrid-previz-to-ai`. Say so in the budget conversation, not after.
