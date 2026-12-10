---
name: hybrid-previz-to-ai
description: Builds a deterministic Blender blockout/previz (layout, camera, timing, poses) and turns it into final photoreal or stylized video with AI models via control passes (depth, pose, lineart, clay/ID) or reference-video conditioning. Use for shots that need exact composition/camera but an AI-rendered look (shot method=hybrid), or to AI-texture a Blender set.
---

# Hybrid: Blender previz → AI render

> **Paths:** every path in this skill is relative to the framework root (the folder that holds `AGENTS.md`; this file is at `skills/<name>/SKILL.md` there; if you reached it through a symlink or plugin cache, resolve it with `realpath` first). Project files live in the user's workspace under `projects/<slug>/`.

**Geometry is the prompt** (→ 11§1.1). Text-only generation is a slot machine; a blockout pins layout,
camera and timing, and the AI only "renders" it. Identity is NOT controlled by geometry — faces/costumes
need reference sheets/LoRAs (→ 11§1.11).

## Scope
- IN: Blender blockout for layout/camera/timing, scene passport, control-pass export, first-frame styling, control-conditioned or reference-video AI generation, numeric fidelity QA.
- OUT: final full-CG renders → `blender-3d`; model choice and prompt craft → `ai-video-generation`; character identity → `ai-image-generation` / `cartoon-animation`.

## Inputs → Outputs
- In: `shots/<id>/spec.json`, `bible/` (character sheet, look refs), budget.
- Out: `shots/<id>/vNNN/` → `scene_passport.json`, passes (`depth.mp4`, `clay.mp4`, `pose.mp4`, `camera.json`…),
  `first_frame_styled.png`, generated takes, selected take, `receipt.json` (model, params, seed, cost).

## Procedure
1. **Passport**: write `scene_passport.json` (units, fps, lens, frames, NEAR/FAR) before building. (→ 11§10.1)
2. **Blockout** in bpy (`tools/blender/studio_bpy.py`): primitives at correct scale + ground + horizon +
   hero proxy (capsule, or rigged mannequin if body acting matters) + animated camera. Use a **color dictionary**
   for semantic IDs when objects must become different things. Detail beyond silhouette+scale+camera hurts. (→ 11§5)
3. **Audit before paying**: render 3 contact frames at 1 spp, look at them; frame count and dims fit the target model. (→ 11§10.3)
4. **Export passes**: `python tools/blender/ai_passes.py scene.blend --out passes/ --passes depth,clay,camera[,pose,lineart,mask] --res 832x480 --fps 16 --start 1 --end 81 --near 0.5 --far 30` [T·bpy5.3.1]
5. **Style the first frame**: clay/beauty still + character sheet → image-edit model, instruction *"keep camera, composition and pose unchanged"*. Most repeated pro tip. (E4 → 11§1.3)
6. **Draft** at lowest res with a fixed seed → QA (step 8) → max two tweaks → escalate model only then.
7. **Final** at 720p+ → post: frame-count trim → deflicker → color-match to hero shot → upscale → shared grain (remove artifacts BEFORE upscaling).
8. **QA with numbers** (→ 11§7): re-estimate depth on output and correlate with blockout depth; optical-flow correlation; frame count; look at contact sheet.
9. **Archive**: params JSON + seed + model version + prompt + .blend hash.

## Choose the control channel by what must be locked (→ 11§1.2, §2.2)
| Must lock | Channel | Models (V3 — re-verify at run time, research/07) |
|---|---|---|
| Camera + layout + timing | **depth** video | Wan 2.2 VACE/Fun (open, fal `fal-ai/wan-22-vace-fun-a14b/depth`), LTX depth IC-LoRA |
| Same, commercial quality | **reference video** (clay/color-ID mp4) | Seedance 2.x `@video1`, Runway Aleph, Luma Modify, Kling edit |
| Character body motion | **pose** skeleton / mannequin render | Wan Animate, Kling Motion Control, Runway Act-Two |
| Graphic silhouettes | **canny/lineart** | VACE canny, LTX canny |
| Object identity per region | **flat-color ID clay** + color key in prompt | Seedance ref-video |
| Total determinism, zero flicker | **AI-texture the 3D set** and render in Blender | StableGen, Hunyuan3D/Tripo assets |

## Rules (MUST)
- Depth convention: **near = white**, linear NEAR→FAR fixed per shot (logged), black world, **Raw** view transform (Standard applies sRGB: 0.5→187/255), no denoise, filter_width 0.01. Never auto-normalize per frame. [T·bpy5.3.1 → 11§1.6, §3.2]
- Wan VACE/Fun natives: **16 fps, 81 frames (4n+1), W/H divisible by 16** (832×480 test, 1280×720 final). Render at model fps; interpolate to 24 afterwards. (E4·V3 → 11§1.5)
- Control videos lossless or CRF ≤ 14; never mix fps. (→ 11§10.9)
- fal depth input: `preprocess=False` when you already send depth (else depth-of-depth). (→ 11§4.3)
- For commercial V2V, state each reference's role and write *"ignore the CG appearance of @video1; it defines timing, layout and motion only"*. (→ 11§2.1a)
- Don't describe the camera in the prompt when depth defines it (except reinforcing words that match). (→ 11§10.7)
- Text, logos, contact physics, faces the model can't hold → composite in post / render in Blender / LoRA. (→ 11§10.10)

## Defaults (tunable)
| Param | Default | Effect | Ref |
|---|---|---|---|
| VACE control `strength` | 1.0; 0.6–0.8 if CG look leaks | ↑ geometry sticks but flatter; ↓ layout drift | 11§4.2 |
| steps / cfg / shift | 30 / 5 / 5 (lightning LoRA: 4–8 / 1.0) | — | 11§4.2 |
| Draft → final | 480p (~$0.065/81f on fal) → 720p (~$0.13) | — | 11§4.3 (E2·V3) |
| Character LoRA weight | 0.7–1.0 | identity | 11§6 (K) |
| Clip length | ~5 s/window open; chain with overlap + seam QA | — | 11§1.7 |

## Decision tree (→ 11§9.2)
```
exact camera/layout needed? no → keyframe image-to-video (cheapest)
yes → budget: local GPU/<$1 → Wan VACE ComfyUI · <$5 no GPU → fal Wan VACE depth · quality-first $5–30 → Seedance ref-video
style: photoreal → clay/depth input + strong styled first frame + newest model
       stylized → depth/lineart + style ref or LoRA, flat-shaded input
       toon 3D → render toon in Blender; low-strength V2V or none
acting matters → pose/mannequin motion ref (identity from image)
many shots same set → AI-texture once, master .blend, restyle only if needed
>10 s → Seedance ref-video or chained windows
```

## Quality gate
- [ ] `scene_passport.json` written before building; frame count and dimensions fit the target model.
- [ ] 3 contact frames of the blockout viewed before any paid generation.
- [ ] Styled first frame keeps camera, composition and pose of the clay frame (side-by-side viewed).
- [ ] Output depth re-estimated and correlated with the blockout depth; optical-flow correlation and frame count checked (thresholds in 11§7).
- [ ] Archive complete: params JSON, seed, model version, prompt, .blend hash.

## Failure modes → fixes
| Symptom | Fix |
|---|---|
| Output copies low-poly CG look | depth instead of beauty; lower strength; clay input; newer model (2.0→2.5: 4/10→8/10 photoreal, E5) |
| Layout drifts | raise control strength; add depth if only ref-video used |
| Hero face/costume wrong | character sheet refs + styled first frame per shot; LoRA |
| Seams in long shots | overlap windows; QA boundary frames |
| Frame count off by one | trim to expected count (Seedance returned 361 for 360) |
| Upscaler invents detail on faces/text | verify after upscale; composite text in post |

## References
research/11 (all) · 10 (Blender) · 07 (model routing, prices — V3) · 08§4 (consistency) · 15§5 (QC)
