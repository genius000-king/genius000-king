---
name: blender-3d
description: Build, light, animate and render production-quality 3D scenes headlessly with Blender Python (bpy) — CC0 asset sourcing (Poly Haven), PBR materials with imperfection, bevels, sky/HDRI lighting, cameras and moves, 3D style recipes (product, pastel, clay, toon, neon, glass, abstract loops, 3D type), AI-conditioning passes. Use for any shot whose method is Blender, for previz blockouts, and for 3D style frames.
---

# Blender 3D (headless, "no cubes" doctrine)

> **Paths:** every path in this skill is relative to the framework root (the folder that holds `AGENTS.md`; this file is at `skills/<name>/SKILL.md` there; if you reached it through a symlink or plugin cache, resolve it with `realpath` first). Project files live in the user's workspace under `projects/<slug>/`.

> Evidence: `research/10-blender-pipeline.md` (C-10-001…028, many **[T·bpy5.3.1]**) and `research/17-3d-cgi-styles.md` (style cards and premium principles). Tested library: `tools/blender/studio_bpy.py`. Proof scene: `tools/blender/examples/reading_nook.py`.

## Scope
- IN: environment probe, asset sourcing, finishing (bevel, subsurf, normals), PBR and procedural materials, lighting, cameras and moves, keyframe/loop animation, Cycles render settings, passes, preview/verify loop, 3D style recipes.
- OUT: depth/normal/lineart passes that drive AI video → `hybrid-previz-to-ai` (uses `tools/blender/ai_passes.py`); toon cartoon characters → `cartoon-animation`; shot design → `visual-direction`; grading → `color-typography`.

## Inputs → Outputs
- **Inputs:** `shots/<id>/shot.json` (framing, lens, move, lighting, palette, duration) and `bible/look.json` (style card, materials, light rig).
- **Outputs, all in `shots/<id>/vNNN/`:**
  - Scene scripts by stage: `stage_01_layout.py`, then lighting, then anim. Each stage script writes a `.blend` checkpoint.
  - Previews: `preview_*.png` and a contact sheet.
  - Frames: `frames/####.png` (PNG16) or multilayer EXR.
  - `render_log.json`: version, settings, timings, and the licence of every asset.
  - `assets_manifest.json`.

## Procedure
1. **Probe.** Print `bpy.app.version`, the engine enums, available devices and importers, and whether `api.polyhaven.com` is reachable. Never assume names that differ between 4.x and 5.x. (→ 10§17 r1) [T]
2. **Look bible.** Choose the style from the decision matrix. Write `look.json` with: palette (hex and linear), Principled values, light rig (type, size, W, Kelvin, position), camera (lens, f-stop, path), motion (ease, duration, loop), render (engine, spp, view), post.
3. **Assets.** Order: local cache → Poly Haven (`tools/polyhaven.py`) → ambientCG → Sketchfab (CC0/BY only, needs a token) → procedural/hand-modelled → AI image-to-3D.
   - Validate every download (import OK, sane bbox scale, textures resolved) and cache it by id.
   - Log the licence.
   - Use real-world scale in metres.
4. **Layout stage.**
   - Import with `S.import_gltf` (handles gltf/glb/fbx/blend).
   - Place with `S.place_on_surface` / `drop_to_floor`. Nothing floats or intersects.
   - Build three depth layers (FG/MG/BG).
   - Vary repeated instances in rotation, scale and tint.
5. **Finish every object.** `S.finish_hard_surface` = Bevel (harden normals) + optional Subsurf + WeightedNormal + smooth-by-angle. Never leave a raw primitive.
6. **Materials.** `S.principled`/`S.preset`/`S.pbr_from_maps`, always with roughness variation. Add imperfection (smudges, edge wear, dust) at around 5 %, not 40 %.
7. **Lighting.** Follow the lighting decision tree. Expose with AgX, not by blowing out lights. Add haze outdoors.
8. **Camera.** `S.camera(lens, fstop, focus_obj)`, then `S.animate_move` (Bezier ease + track-to), then optionally `S.handheld`. One move per shot (→ `visual-direction`).
9. **Look test.** Render a still at 50 % resolution and 32 spp and **view the PNG**. Check:
   - silhouette (squint test);
   - edge highlights;
   - contact shadows;
   - noise and fireflies;
   - colour restraint;
   - negative space.

   Fix one variable group at a time (light → material → camera). **At most 3 loops.**
10. **Motion test.** Render every 2nd frame at 33 % resolution and low spp, encode, and watch it. Make a contact sheet of frames [1, N/4, N/2, 3N/4, N]. For a loop, frame 1 must equal frame N+1.
11. **Final render.**
    - Set the budget from the preview timing (measured: ~3 min/frame at 960×540, 64 spp, with volume on 4 CPU cores [T]).
    - Render image sequences, never a video file directly.
    - Split frame ranges across workers.
    - Encode with ffmpeg using bt709 tags (see `color-typography`).
12. **Report.** Write `scene_report` output (tris, missing images, objects without materials, lights, camera) and `render_log.json`. List the placeholders.

## Rules (MUST) — headless 5.x facts are tested
- In the pip `bpy` module, call `addon_utils.enable("cycles")` before touching `scene.cycles`. (→ 10§2.8) [T]
- **EEVEE aborts the process** (exit 134) without EGL/GL. In GPU-less containers Cycles CPU + OIDN is the only guaranteed engine. Probe EEVEE in a *subprocess*. (→ C-10-004) [T]
- Set `scene.render.compositor_device = 'CPU'` whenever a compositor group exists, because the GPU default aborts. (→ C-10-005) [T]
- Compositor 5.3: `scene.compositing_node_group` (deprecated in 6.0), ending in `NodeGroupOutput`. `scene.node_tree` and `CompositorNodeComposite` are gone. (→ C-10-011) [T]
- Sky: `MULTIPLE_SCATTERING` (default), SINGLE_SCATTERING, PREETHAM, HOSEK_WILKIE. There is **no NISHITA**. `dust_density` is now `aerosol_density`. `sun_elevation` is in radians. (→ C-10-007/008) [T]
- AgX looks need the prefix (`"AgX - Punchy"`, `"AgX - Medium High Contrast"`). Assign them directly, because `bl_rna` enumeration only returns NONE. (→ C-10-009) [T]
- Actions are layered: `action.layers[].strips[].channelbags[].fcurves`; `action.fcurves` is removed. (→ C-10-010) [E2+T]
- GN modifier inputs: `mod.properties.inputs[id] = v` (`mod[id]` fails). Passing a populated Collection as a modifier input **hangs** the depsgraph, so bake it into the Collection Info node, one group per scatter. (→ C-10-012/013) [T]
- The pip bpy build cannot import Draco/MeshOpt-compressed GLBs. Prefer the non-compressed gltf from Poly Haven. (→ C-10-023) [T]
- Principled 4.x+ sockets: `Subsurface Weight`, `Specular IOR Level`, `Coat Weight`, `Sheen Weight`, `Transmission Weight`, `Emission Color`. (→ C-10-019) [T]
- Poly Haven assets are CC0. Credit "Powered by Poly Haven" for live-API products. Send a User-Agent and keep concurrency ≤ 4. (→ C-10-016) [E2]
- Every hard edge gets a bevel. Roughness is never constant. Never ship default lights or a white world. (→ 17§1 r2–3, 10§1 r3–4) [E4 practice + T in the nook scene]
- No UI-context operators: use the data API, or `context.temp_override` where an op needs context. No `mesh.use_auto_smooth` (removed in 4.1). No Musgrave node (removed in 4.1; use Noise fBM). (→ 10§17 r12) [E2]
- Never put AI-generated text or logos into 3D. Typography stays in code (Remotion or Blender text objects). (→ 17§5 r12–13)

## Defaults (tunable)
| Parameter | Default | Ref |
|---|---|---|
| Bevel width | 0.3–1 % of object size for hard goods, 2–10 % for soft goods (or 0.5–2 % of the smallest dimension); 2–3 segments; angle limit 30°; harden normals | 17§3.1 [E4] |
| Roughness variation | ±0.05–0.15 around the base, driven by noise (`rough_range` in `pbr_from_maps`) | 17§1 r3 [E4] |
| Imperfection | smudges shift roughness 5–15 %; micro-scratches 2–4 % contrast; total effect around 5 % | 17§3.2 [E4] |
| Premium light | large area key at 3–5 m + narrow strip rim + HDRI fill 0.2–0.5; key:fill 3:1–5:1; rim 1–2 stops over key (2–3 on dark backgrounds) | 17§1 r4, §3.4 [E4] |
| Sun lamp | 3–6 W/m² under AgX (the nook uses 7 through a window) | C-10-024 [E4] |
| Fog density (/m) | haze 0.0005–0.002 … interior 0.01–0.03 … dense 0.1–0.2 | C-10-025 [K] |
| Albedo | dielectrics 0.02–0.9; diffuse white ≤ 0.95; black ≥ 0.01; skin SSS 0.1–0.3 | C-10-027, 17§3.12 [K] |
| Cycles ladder | draft 16 spp → preview 32 → standard 128 → hero 512; noise threshold 0.05 → 0.01 → 0.005; OIDN; clamp indirect 10 | 10§15, 17§1 r10 [E4/T] |
| Glass/caustics | 512–1024 spp | 17§1 r11 [E4] |
| Lens by use | environment/abstract 35 mm · product 50–85 (orbit 85–135) · macro 100 · architecture/FOOH 14–24 · establishing 24–28 at f/8 · character 50–85 at f/2.8 | 17§1 r8, 10§17 r6 [E4] |
| DOF | f/2.8–5.6, focus object set, 6–8 blades; no shallow DOF on wide lenses; rack focus 12–24 frames | 17§3.10 [E4] |
| Hero move | 4–8 s, Bezier ease (handles ~0.33/0.66), long deceleration; micro-drift 1–3 % scale over 6 s on "static" shots | 17§1 r9 [E4] |
| Handheld | rotation noise 0.002–0.006 rad (up to 0.012), period 20–60 frames; never on clean product shots | C-10-026, 17§3.8 [E5] |
| Motion blur | shutter 0.5 (180°); 0.75 for fast moves; 0.25–0.5 for 60 fps loops; never on stepped animation | 17§3.9 [E4] |
| Loops | 120–240 frames; periodic functions; LINEAR interpolation or a Cycles F-modifier | 17§1 r7 [E4] |
| Lens imperfection (post) | distortion 0.005–0.02, vignette 8–20 %, CA 0.001–0.006, grain 0.02–0.05 added after denoise | 17§3.8/3.11 [E4] |
| Composition | subject at 25–40 % of frame; 30–60 % negative space for hero shots | 17§3.7 [E4] |
| Scale (m) | human 1.7, door 2.05×0.9, ceiling 2.4–2.7, table 0.75, chair seat 0.45, mug 0.095 | 10§15 [E4] |
| Output | EXR16 multilayer or PNG16; ProRes 4444 `yuva444p10le` for alpha | 17§5 r7 |

## Decision rules
- **Lighting tree** (→ 10§17 r5):
  - exterior → sky or HDRI + matched sun lamp + fog;
  - interior day → sky through windows + portals + fill;
  - interior night → practicals (1900–2700 K) + cool moonlight from windows + haze;
  - product → 3 area lights on a seamless backdrop.
- **Engine:**
  - glass, liquid, chrome, SSS or photoreal → Cycles;
  - toon, low-poly, iso, voxel or HUD with > 300 frames → EEVEE, **only if GL exists**, otherwise Cycles with low spp + stronger post.
- **Brand → style** (→ 17§4.1):

  | Brand | Style |
  |---|---|
  | Luxury | photoreal product, chrome |
  | Tech | product, HUD |
  | SaaS | pastel, isometric, data 3D |
  | AI/crypto | abstract loops, chrome, space, neon |
  | Food | liquid, macro, clay |
  | Kids | clay, paper, toon |
  | Gaming | toon, neon, PS1, voxel |
  | Real estate | archviz, isometric |
  | Science | medical viz, glass |
  | Viral social | FOOH, satisfying loops, surreal |

- **Agent feasibility, easiest first** (→ 17§4.2):
  1. pastel icons
  2. abstract loops
  3. 3D type
  4. data 3D
  5. iso / low-poly
  6. HUD
  7. space / neon
  8. clay
  9. chrome / glass
  10. product

  Hard: liquid, archviz, nature, FOOH, Pixar characters. For hard styles use `hybrid-previz-to-ai` (Blender blockout → AI video) or AI plates.
- **Asset missing** → procedural primitive + displacement + bevel + material. A missing asset must never abort the render; log the substitution. (→ 10§17 r11)
- **Sim too slow** → fake it with keyframes, or AI video B-roll. (→ 17§5 r9)
- **Character needed** → pre-rigged asset + library animation + an extreme-pose test. Mixamo/Fab have no automation API. Lip-sync: Rhubarb → shape keys. (→ C-10-028, 10§8)
- **9:16** → recompose, never crop a 16:9 render. (→ 10§17 r6)

## Style presets (starting points; → 17§5)
```python
PRESETS = {
 "pastel_icon": dict(engine="EEVEE", samples=64, view="Standard", key=dict(type="AREA",size=3,energy=700,kelvin=5000), fill=dict(energy=400,kelvin=7000), world=("#F7F4FF",0.9), lens=60, fstop=4),
 "product_dark": dict(engine="CYCLES", samples=256, view="AgX", key=dict(size=2,energy=1200,kelvin=5600), rim=dict(size=(0.4,2.5),energy=500,kelvin=8000), world=("#020203",1.0), lens=85, fstop=5.6),
 "clay": dict(engine="CYCLES", samples=128, view="AgX", key=dict(size=1.5,energy=800,kelvin=4000), lens=60, fstop=2.8, step=2, grain=0.07),
 "neon_city": dict(engine="CYCLES", samples=256, view="AgX", fog=0.02, bloom=(0.6,8), lens=28, fstop=2.8, ca=0.006),
 "hud": dict(engine="EEVEE", samples=64, view="Standard", emit=12, bloom=(0.8,7), lens=30, ca=0.008),
 "glass_chrome": dict(engine="CYCLES", samples=512, view="AgX", hdri="strips", lens=70, fstop=4, bloom=(0.9,7), ca=0.004),
 "toon": dict(engine="EEVEE", samples=32, view="Standard", outline=2.0, steps=2, shading_bands=3),
}
```
In GPU-less containers, replace `EEVEE` with `CYCLES` at 32–64 spp. Full per-style cards (24 styles): research/17 §2.

## Quality gate (before final render; → 10§16)
- [ ] Version recorded; engine valid for the version; device confirmed.
- [ ] Metric units, real scale, no unapplied non-uniform scale on bevelled objects.
- [ ] ≥ 3 depth layers and ≥ 5 distinct hero assets plus scatter, or ≥ 40 objects.
- [ ] `scene_report`: 0 missing images, 0 objects without material; colour textures in sRGB, data textures in Non-Color, normal maps GL.
- [ ] No faceted curves; bevels on all hard surfaces; nothing floating or intersecting.
- [ ] Shadow direction matches the sun/HDRI; practicals emit real light.
- [ ] Exposure: mean 0.15–0.5, clipped < 2 %.
- [ ] Preview viewed at 100 % crop in a dark/volume region: no fireflies.
- [ ] Motion test watched: no linear hero moves, no gimbal flip, focus held through the move, loop seamless.
- [ ] Licences logged; CC-BY attribution list ready.

## Failure modes → fixes (proven in the nook iterations v1→v4)
| Symptom | Cause | Fix |
|---|---|---|
| Flat grey light | open box with no ceiling, light leaking | close the room; light through the window |
| Floating props | bbox placement | `place_on_surface` + raycast |
| Wet, plastic floor | constant low roughness | `rough_range=(0.38,0.75)` |
| Noisy walls | normal map too strong | `normal_strength≈0.3` |
| Blown-out window | sky too hot in frame | sheer curtain (transmission 0.6), re-aim the camera |
| Fireflies | volume + transmission paths | `sample_clamp_indirect=10` |
| Asset tiny or huge | unit mismatch | `max_footprint` scale clamp, check the bbox |
| Process killed in a GPU-less container | EEVEE or the GPU compositor | Cycles; `compositor_device='CPU'` |
| "CG primitive" look | no bevels, constant roughness, default light | finishing stack + roughness noise + shaped lights |
| Centred, static composition | no intent | subject on a third, FG framing, one motivated move |

## Tools & commands
- `python3 tools/polyhaven.py search|get|hdri|texture ...` — CC0 downloads with retry and format fallback. [T]
- `import studio_bpy as S` (in `tools/blender/`) provides:
  - setup and render: `reset_scene, setup_render, enable_ai_passes, render_still, render_frames, scene_report`;
  - world and lights: `world_sky, world_hdri, area_light, point_light, volume_box`;
  - materials: `principled, preset, pbr_from_maps`;
  - geometry and placement: `finish_hard_surface, import_gltf, place_on_surface`;
  - camera and motion: `camera, animate_move, handheld`. [T]
- Reference scene: `python3 tools/blender/examples/reading_nook.py --out DIR [--preview] [--frames] [--step N] [--percent P] [--samples S]`. [T]
- Conditioning passes: `python ai_passes.py scene.blend --out DIR --passes depth,normal,clay,lineart,mask,camera`. [T]
- Encode: `ffmpeg -framerate 24 -i f_%04d.png -c:v libx264 -crf 16 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 out.mp4`

## References
- research/10 §1 rules, §2.8 headless gotchas, §3 assets/licences, §4 modelling, §5 materials, §6 lighting, §7 cameras, §8 characters, §9 verification, §11 passes, §12 code library, §16 QA, §17 agent rules, §19 gaps.
- research/17 §1 rules, §2 style cards (24), §3 premium principles, §4 decision matrix, §5 agent rules and presets.
