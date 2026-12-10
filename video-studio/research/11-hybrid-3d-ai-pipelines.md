# 11 - Hybrid 3D (Blender) Previz/Blockout -> AI Video, and AI -> 3D Assets

Research date: December 2026. Author role: specialist researcher #11 of 17 for the AI-orchestrated video studio (Claude Code directs Blender via bpy + AI models via API).

Tag format per `/home/user/genius000-king/video-studio/00-methodology/RESEARCH-METHOD.md` §2: **[T·V2·bpy5.3.1]** = tested locally; **[E2·V3·2026-12]** = official/primary page or source code read this session; **[E4·V3]** = several consistent practitioner sources; **[E5·V3]** = single creator/vendor/blog claim (default only, never a hard rule); **[K·V3]** = background knowledge or unverified extrapolation - test before relying on it. Old tags mapped as H->E4, M->E5, L/K->K, TESTED->T.

Honesty note: most "case study" material in this niche is self-reported by creators and tool vendors. No independently audited production case study was found. Model names move fast (Seedance 2.0 -> 2.5, Kling O1 -> O3 / 3.0, Aleph -> Aleph 2, Wan 2.1 -> 2.2 -> 2.5/3.0 mentioned in sources); the agent must re-check model IDs and prices at run time.

---

## Key claims (decision-relevant, quantitative)

| ID | Claim | Value | Evidence | Source |
|---|---|---|---|---|
| C-11-001 | fal Wan 2.2 VACE Fun A14B depth price | $0.05/$0.075/$0.10 per video second at 480p/580p/720p, billed at 16 fps | [E2·V3·2026-12] | https://fal.ai/models/fal-ai/wan-22-vace-fun-a14b/depth/llms.txt |
| C-11-002 | fal VACE Fun defaults | 81 frames (17-241), 16 fps, 30 steps, guidance 5, shift 5, sampler unipc, preprocess false | [E2·V3·2026-12] | https://fal.ai/models/fal-ai/wan-22-vace-fun-a14b/depth/llms.txt |
| C-11-003 | fal Wan 2.2 Fun Control price | $0.10 per video second at 16 fps; `preprocess_type` depth/pose | [E2·V3·2026-12] | https://fal.ai/models/fal-ai/wan-fun-control/llms.txt |
| C-11-004 | Wan VACE native window | 832x480, 16 fps, 81 frames, dims divisible by 16 | [E5·V3] | https://dev.to/neeraj_sharma_757fbb49aa7/make-ai-video-follow-your-camera-a-tested-blender-script-for-depth-guided-video-models-5890 |
| C-11-005 | Depth convention for control videos | near=white, far=black, constant NEAR/FAR (e.g. 0.5/30 m), black world | [E5·V3] | https://dev.to/neeraj_sharma_757fbb49aa7/make-ai-video-follow-your-camera-a-tested-blender-script-for-depth-guided-video-models-5890 |
| C-11-006 | Blender Standard transform is not linear | emission 0.5 -> 187/255 (Standard) vs 127/255 (Raw) in 8-bit PNG | [T·V2·bpy5.3.1] | tools/blender/ai_passes.py (test vt.py) |
| C-11-007 | Blender 5.3.1 compositor API | `scene.node_tree` absent; use `compositing_node_group` or avoid via material_override | [T·V2·bpy5.3.1] | local test |
| C-11-008 | Blender 5.3.1 engine ids / actions | only BLENDER_EEVEE; `action.fcurves` removed; `use_nodes` deprecated (6.0) | [T·V2·bpy5.3.1] | local test |
| C-11-009 | Freestyle in 5.3.1 | new lineset has `linestyle=None`; must create one; works with Cycles | [T·V2·bpy5.3.1] | local test |
| C-11-010 | Camera export correctness | K@w2c_opencv reprojects to world_to_camera_view within 0.01 px | [T·V2·bpy5.3.1] | local test (chk.py) |
| C-11-011 | WanVideoWrapper Fun-camera pose format | RealEstate10K-style: idx, fx fy cx cy (normalised), 3x4 w2c; first frame becomes origin; frames 1 mod 4 | [E2·V3·2026-12] | https://huggingface.co/aliensmn/ComfyUI-WanVideoWrapper/blob/main/fun_camera/nodes.py |
| C-11-012 | ReCamMaster camera input | 10 presets via --cam_type; 81 frames; 832x480 training; schema of camera_extrinsics.json undocumented | [E2·V3·2026-12] | https://github.com/KwaiVGI/ReCamMaster |
| C-11-013 | Uni3C camera input | parametric d_r/d_theta/d_phi/offsets/focal_length, traj_type custom/free/swing/orbit; no pose-file format documented | [E2·V3·2026-12] | https://github.com/alibaba-damo-academy/Uni3C |
| C-11-014 | Claude+Higgsfield+Wan VACE demo cost | ~$4 total (6 tests x $0.20, $2.40 full, $0.40 splice) for a 30 s shot | [E5·V3] | https://github.com/az9713/claude-higgsfield-blender-demo |
| C-11-015 | Seedance 2.0 vs 2.5 realism on identical blockout | 4/10 vs 8/10 (asset analyser score); 2.0 kept faceted low-poly look | [E5·V3] | https://www.scenario.com/explorations/previs-to-picture/ |
| C-11-016 | Seedance layout/camera fidelity | 9-9.5/10 across sampled frames; returned 361 frames for 360 requested | [E5·V3] | https://www.scenario.com/explorations/previs-to-picture/ |
| C-11-017 | Scenario previs-to-picture cost | 4,198 credits total, 2,042 for the Seedance 2.5 15 s 1080p pass | [E5·V3] | https://www.scenario.com/explorations/previs-to-picture/ |
| C-11-018 | The Beacon (7-min film) budget/time | ~7 days, ~$300-400 own spend, 53 blockouts, 720p Seedance 2.5, hero face needed fixes | [E5·V3] | https://news.hamidun.com/en/news/16515/a-seven-minute-ai-film-in-7-days-for-300-400-blender-blockou |
| C-11-019 | Runway Aleph pricing | v1: 15 credits/s, 5 s max; aleph2 API: 28 credits/s, 56 min, ~$0.01/credit | [E2·V3·2026-12] | https://docs.dev.runwayml.com/guides/pricing/ |
| C-11-020 | Aleph 2 max length | 30 s / 1080p (third-party only) | [E5·V3] | https://www.atlascloud.ai/blog/tips/runway-aleph |
| C-11-021 | Kling 3.0 Motion Control limits | reference video 3-10 s (orientation=image) or 3-30 s (orientation=video) | [E2·V3·2026-12] | https://docs.comfy.org/built-in-nodes/KlingMotionControl |
| C-11-022 | Wan 2.2 Animate windows | 77-frame windows chained 77+76; verified to 4 windows (305 frames) by one author | [E5·V3] | https://gist.github.com/yangdafish/36bbe0d3277cd66875eee1b2215ee95b |
| C-11-023 | LTX IC-LoRA usage | one control mode at a time (VRAM); strength 1.0 start; depth/pose/canny/union for LTX-2/2.3 | [E2·V3·2026-12] | https://docs.ltx.video/open-source-model/usage-guides/ic-lo-ra |
| C-11-024 | Wan VACE VRAM | 1.3B runs on 6 GB laptop GPU; 14B/video ~24 GB or cloud | [E5·V3] | https://flick.art/blog/blender-ai-filmmaking |
| C-11-025 | Blender 5.3 native Gaussian splats | PLY/SPZ/USD import; Workbench/EEVEE/Cycles; no export; colour handling incomplete | [E5·V3] | https://digitalproduction.com/2026/09/22/blender-5-3-brings-gaussian-splats-home/ |
| C-11-026 | Asteria hybrid pipeline | 3D-tracked animatics + CGI renders condition custom LoRAs; logos re-comped from clean 3D renders | [E5·V3] | https://www.topazlabs.com/news/asteria-is-building-the-future-of-filmmaking-with-hybrid-ai-workflows-and-topaz-video |
| C-11-027 | Marey pose transfer price | $2.00 per request, human performances only | [E5·V3] | https://fal.ai/models/moonvalley/marey/pose-transfer |
| C-11-028 | Over-detailed blockouts hurt | rough shapes usually enough; CG look leaks; blockout does not fix identity | [E4·V3] | https://flick.art/blog/blender-ai-filmmaking ; https://www.mixar.app/blog/blender-blockout-to-video |

---

## 1. TL;DR operating rules

1. **Geometry is the prompt.** A text-only generation is a slot machine; a Blender blockout fixes layout, camera, timing and rough motion. The AI only "renders" it. The best one-line summary from a 2026 Claude+Blender demo: "the ninja only emerged once the proxy had a humanoid silhouette and a katana" [E5·V3].
2. **Pick the control channel by what you must lock:**
   - Camera + layout + timing, style free -> **depth** control video (Wan 2.2 VACE / Fun Control, LTX-2.x depth IC-LoRA) or **reference-video** conditioning in a commercial model (Seedance 2.x "@video1", Runway Aleph, Luma Modify, Kling O3 edit).
   - Character body motion -> **OpenPose/DWPose skeleton** video (open) or motion-reference video (Kling 3.0 Motion Control, Wan 2.2 Animate, Runway Act-Two).
   - Silhouettes / graphic style -> **canny/lineart** (LTX IC-LoRA Canny, VACE canny).
   - Object identity per region -> **flat-colour ID "clay" render** plus a colour key written into the prompt (Scenario's "previs to picture" method) [E5·V3].
3. **Always provide a styled first frame.** Render first frame in Blender -> restyle it with an image model (Nano Banana / GPT Image / Flux Kontext / Qwen Image Edit) with the instruction "keep camera, composition and pose unchanged" -> feed as reference/first frame to the video model. This is the single most repeated tip across Flick, the DEV.to Blender script, Scenario and Beacon workflows [E4·V3].
4. **Blockout detail: silhouette + scale + ground + camera; nothing else.** Over-detailed blockouts confuse the model and get copied literally (robotic motion, CG look leaks through). Grey primitives are enough. Use flat distinct colours when different objects must become different things [E5·V3].
5. **Keep Blender export constants identical to the model's native settings:** Wan 2.1/2.2 VACE/Fun: 16 fps, 81 frames (4n+1), width/height divisible by 16 (832x480 or 1280x720); render at the model's fps, then interpolate (RIFE/FILM) to 24 afterwards [E4·V3].
6. **Depth convention:** near = white, far = black (Depth-Anything / ControlNet-depth convention), linear map between chosen NEAR and FAR (e.g. 0.5 m -> 30 m), black world, **Raw** view transform (Standard applies the sRGB curve: 0.5 -> 187/255, tested), no denoise, filter_width 0.01 to avoid grey edge halos [T·V2·bpy5.3.1].
7. **Clips are short.** Open models: ~5 s per window (81 frames @16 fps); long shots via context windows / chained windows / "extend previous clip" with overlap. Commercial: Seedance 2.x up to ~15-30 s per pass (reported), Aleph 2 up to ~30 s (third-party claim, [K·V3]), Aleph (v1) 5 s, Kling 3.0 Motion Control 3-30 s reference [E5·V3].
8. **Cost reality (Dec 2026):** fal Wan 2.2 VACE Fun A14B depth: $0.05/s (480p), $0.075/s (580p), $0.10/s (720p) of video, billed at 16 fps [E2·V3·2026-12]. Claude+Higgsfield demo: ~$4 total for a 30-second ninja shot incl. six $0.20 tests [E5·V3]. Seedance 2.5 15 s 1080p ~2,042 credits on Scenario [E5·V3]. Runway Aleph 2: 28 credits/s (~$0.28/s) with 56-credit minimum [E5·V3]. Luma Modify ~ $2.16/10 s at 720p, Kling O3 Edit ~ $1.26/10 s on fal (blog figures, [K·V3]).
9. **Test cheap, finish expensive.** Iterate at 480p/16 steps or on 2-3 s segments, lock seed, then run the final pass at 720p+ and upscale (SeedVR2 / Topaz). Archive workflow JSON + seed + model versions with every delivered clip [E5·V3].
10. **Verify with numbers, not eyes.** Compare AI output vs. blockout via depth re-estimation, optical-flow correlation, frame-count check (Seedance returned 361 frames for a 360 request, drift of up to a frame late in the shot) [E5·V3].
11. **Identity is not controlled by a blockout.** Faces/costumes need reference images/character sheets/LoRAs; The Beacon's hero came out "cartoonish" and could not be fixed post-generation [E5·V3].
12. **Fully deterministic alternative exists:** AI-generate *assets* (textures via StableGen / projection, meshes via Hunyuan3D / Tripo, skyboxes) and render in Blender normally. Zero temporal flicker; lower photoreal ceiling [E5·V3].

---

## 2. Method taxonomy and comparison

### 2.1 Methods (a)-(g)

**(a) Video-to-video restyle of a rough Blender render (commercial).**
Models: Runway Aleph / Aleph 2, Luma Modify Video (Ray3.x Modify), Kling O1/O3 Edit, Seedance 2.x with reference video, Higgsfield tools, Wan VACE (open). Input = Blender beauty/clay render mp4 + text (+ optional style image). The model keeps motion/timing/camera of the source and re-skins it. Aleph = broadest edit tool; Luma = whole-shot restyle preserving performance; Kling = cheaper local edits, keeps audio [E5·V3, from comparison blogs]. Limits: whole-frame restyle tends to preserve the *CG look* if the input has shading (Scenario: Seedance 2.0 kept faceted low-poly bushes, scoring 4/10 photorealism vs 8/10 for 2.5) [E5·V3]. Prompt must explicitly say "ignore the CG appearance of @video1; it defines timing, layout and motion only".

**(b) Control-signal conditioning with render passes (open models).**
Depth / canny / pose / normal / mask passes into Wan 2.1/2.2 VACE, Wan 2.2 Fun Control (A14B), LTX-2 / 2.3 IC-LoRAs (depth, pose, canny, union), HunyuanVideo/CogVideoX control variants (older, less used in 2026). Highest layout fidelity per dollar, full parameter control, deterministic given seed. Limits: 720p max typical, short windows, look quality below top commercial models, needs ComfyUI/fal expertise.

**(c) Keyframe approach.** Render key frames in Blender -> stylise each with image model (img2img + depth ControlNet, or instruction-edit models like Nano Banana/GPT Image/Qwen Image Edit/Flux Kontext) -> image-to-video with first+last frame (Veo 3.1, Kling, Seedance, Wan FLF, VACE first/last frame inputs). Best style control and character look; weakest on in-between camera/motion fidelity (the video model decides the path between keyframes). Combine with (a)/(b) for motion: keyframes for look + control video for motion.

**(d) Camera-path transfer.** ReCamMaster (arXiv 2503.11647: re-render a source video along a new camera trajectory; trained on UE5 data), Uni3C (arXiv 2504.14899: PCDController using unprojected point clouds from monocular depth, on Wan 2.1 backbone, supports camera + human-motion control), CameraCtrl/MotionCtrl (older, SD/SVD-era), Kling/Runway/Luma camera presets (not exact). Blender camera export: ReCamMaster's README documents only 10 preset trajectories (`--cam_type 1-10`) and an undocumented-schema `camera_extrinsics.json`; Uni3C's CLI takes parametric orbit/offset arguments, not a pose file [E2·V3·2026-12]. A concrete, documented pose-file path exists for ComfyUI-WanVideoWrapper Fun-camera (RealEstate10K-style 3x4 w2c + normalised intrinsics), which `ai_passes.py` exports as `camera_re10k.txt` (format verified from source; model run untested) [E2·V3·2026-12]. In practice 2026 users skip this and let depth/reference-video carry the camera (the camera is "baked" into the depth parallax).

**(e) Motion transfer from rigs/mocap.** Wan 2.2 Animate (Move = animate reference character with driver video motion; Mix = replace a character in a video), Wan Animate 2 (consumes driving video directly, no skeleton extraction), Kling 3.0 Motion Control (image + 3-30 s reference video; `character_orientation` = "video" up to 30 s follows reference orientation incl. camera movement; "image" up to 10 s keeps image orientation) [E5·V3], Runway Act-Two (performance capture, mostly face/upper body from a driving video), Viggle (meme-grade, low control). A rendered Blender mannequin as driver works in principle (pose estimators run on renders), but I found no verified write-ups of Blender mannequin -> Kling motion control [K·V3].

**(f) AI-textured 3D, rendered normally.** StableGen (Blender add-on; ComfyUI backend; multi-view projection texturing of entire scenes from camera viewpoints; v0.4.0 Oct 2026: new panel, Masked Edit, SkinTokens auto-rigging, Qwen Image 2.1 support, reworked projection with depth/part boundary guard) [E5·V3]; Dream Textures (older SD, in-Blender), AI Render (benrugg, img2img of render via ControlNet, SD-era), Texturaizer, Scenario Patina Material (PBR maps), Hunyuan3D/Tripo for meshes + part segmentation (33 parts for a car in Scenario test) [E5·V3]. Fully deterministic camera, lighting, motion; AI contributes only textures/meshes. Limits: projection seams, baked-in lighting, not photoreal-grade shading without PBR work.

**(g) Gaussian splats.** For *scene capture* (real location -> splat -> fly a Blender camera path -> render RGB/depth/clay -> feed to Wan VACE/Aleph/Seedance for restyle, or use as plate). Status Dec 2026: **Blender 5.3 has native splat import** (PLY, SPZ up to v4, USD `UsdVolParticleField3DGaussianSplat`; renders in Workbench/EEVEE/Cycles with an emissive shader, relightable by swapping in a BSDF; Geometry Nodes import nodes; limits: no export, performance, sRGB/linear colour handling not fully correct, Apply Transform incomplete; depth passes and Python API not documented in the source I read) [E5·V3, DigitalProduction 2026-09 on the 5.3 alpha]. Add-ons: KIRI Engine *3DGS Render* (free; 5.0 release adds proxy-mesh deformation transfer), KIRI *Better Gaussian Splat Importer* for 5.3 (SOG, SPLAT, KSPLAT, compressed PLY, XGRIDS LCC/LCC2), SplatPort (splat sequences, clean PLY export) [E5·V3, search snippets]. Splat renders produce no clean z-depth by default (emissive points): for depth passes, test whether the material override trick of section 3.2 works on splat point clouds before relying on it [K·V3]. No verified 2026 AI-previz production using splats was found [K·V3].

### 2.2 Comparison table

| Method | Layout/camera fidelity | Motion fidelity | Temporal consistency | Style control | Res / duration | Cost | Difficulty | Best use |
|---|---|---|---|---|---|---|---|---|
| (a) Commercial V2V (Aleph/Luma/Kling/Seedance ref-video) | High (Seedance/Aleph) to medium | High (source timing kept) | High in-clip, drift across shots | Text + style image; CG look can leak | 720p-1080p, 5-30 s/clip | $0.12-0.30/s | Low | Fast photoreal/stylised finals; agent-friendly |
| (b) Open control (VACE/Fun/LTX IC-LoRA) | Very high (depth pins geometry) | High if pose/depth sequence | Medium; windows seam | Prompt + ref image + LoRA | 480-720p, 81-241 fr | $0.05-0.10/s fal; free local | Medium-High | Exact camera/layout, budget, LoRA'd looks |
| (c) Keyframes + I2V | Keyframes exact; between-frames loose | Low-medium | Good (I2V is coherent) | Best (image-model quality) | model-native (up to 1080p) | image $0.04-0.2 + I2V | Low-Medium | Character-driven, stylised, no hard camera path |
| (d) Camera-path transfer | Camera medium-high | n/a (source video) | Good | Source video decides | 480-720p | GPU hosting | High (format glue) | Re-camera an existing clip; research-grade |
| (e) Motion transfer (Kling MC, Animate, Act-Two) | Character motion high; camera varies | High | Good (Kling) | Image-defined identity | up to 30 s (Kling) | ~$0.1-0.3/s | Low-Medium | Character acting from mocap/previz rig |
| (f) AI-textured 3D | Perfect (it is 3D) | Perfect | Perfect | Moderate (texture look only) | Any (Blender) | GPU-min per texture | Medium | Hero environments, repeatable multi-shot continuity |
| (g) Gaussian splats | Perfect for captured space | Camera only | Perfect | Real-world look | Any | capture + GPU | High | Real-location plates; set extension |

---

## 3. Blender export recipes (TESTED Blender 5.3.1)

**Everything in this section was executed headless with `bpy` 5.3.1 (Cycles CPU) on a test scene (ground, building, animated sphere, simple 14-bone armature, tracked moving camera, 24 frames, 512x288) and frames were visually inspected. [T·V2·bpy5.3.1]** The full, runnable implementation is the module `/home/user/genius000-king/video-studio/tools/blender/ai_passes.py`:

```
python ai_passes.py scene.blend --out DIR --passes depth,normal,clay,lineart,mask,camera[,pose,beauty_first] \
    [--res 832x480] [--fps 16] [--start 1 --end 81] [--near 0.5 --far 30] [--depth-mode linear|inverse] \
    [--engine CYCLES|BLENDER_EEVEE] [--armature Rig --pose-map map.json] [--line-invert] [--no-mp4]
# or inside Blender: blender -b scene.blend -P ai_passes.py -- --out DIR --passes depth,camera
```
Outputs: `DIR/<pass>/<pass>_0001.png...`, `DIR/<pass>.mp4` (ffmpeg libx264 crf 12 yuv420p at the scene fps, verified: 24 frames, 16 fps), `mask_legend.json`, `camera.json`, `camera_re10k.txt`, `passport.json`. Test result for all 8 passes: all ran; depth min/max 0..215 (clipped near/far behave as intended); camera JSON re-projection of a known object matched `world_to_camera_view` to 0.01 px at frames 1/12/24 [T·V2·bpy5.3.1].

### 3.0 Blender 5.x API breakages and gotchas actually hit or probed [T·V2·bpy5.3.1]
| Item | Finding |
|---|---|
| Compositor | `scene.node_tree` no longer exists on `Scene` in 5.3.1 (`hasattr` False); the compositor is now `scene.compositing_node_group`. **Avoid the compositor entirely**: all passes use `view_layer.material_override` (stable). |
| Engine ids | Only `'BLENDER_EEVEE'` exists (no `BLENDER_EEVEE_NEXT`). Cycles needs `addon_utils.enable("cycles")` in the bpy module before `scene.render.engine='CYCLES'`. |
| Actions | `action.fcurves` is gone (`hasattr` False) - use the slotted/layered action API or the `keyframe_insert` route; do not iterate `action.fcurves`. |
| `Material.use_nodes` | DeprecationWarning ("expected to be removed in Blender 6.0") but still works in 5.3.1; every script emits the warning. Plan for 6.0. |
| Freestyle | New `linesets.new()` in 5.3.1 gives a lineset with `linestyle is None` -> `AttributeError` on `.color`. Fix: `ls.linestyle = bpy.data.linestyles.new("X")`. |
| Colour management | **`view_transform='Standard'` applies the sRGB curve**: an emission of 0.5 renders as 187/255 in 8-bit PNG; `'Raw'` gives 127. (This corrects my first-pass claim that Standard keeps values linear.) For depth/normal/ID passes use **Raw**; for clay/beauty use Standard. Verified by test render. |
| `world.use_nodes` | Also deprecated-warning; world is rebuilt from scratch in `_world()` (Background node) to be safe. |
| EEVEE headless | Not tested here (no GPU); Cycles CPU is the safe agent path (depth/normal/mask at 1 spp: 24 frames in a few seconds). |

### 3.1 What to render per target
| Target | Passes | Res | fps | Frames |
|---|---|---|---|---|
| Wan 2.1/2.2 VACE / Fun Control | depth (+pose if humans; canny optional) + styled first frame | 832x480 test, 1280x720 final (mult. of 16) | 16 | 81 (4n+1; up to 241 on fal) |
| LTX-2 / 2.3 IC-LoRA | depth OR pose OR canny, one at a time | multiples of 32 [K·V3] | 24-25 | 8n+1 [K·V3] |
| Seedance 2.x ref-video | clay or colour-ID mp4 + 2 style stills (+ depth optional) | 720p source | 24 | up to 360 (15 s) |
| Aleph / Luma Modify / Kling edit | clay or beauty mp4 | 720p-1080p | 24 | <=5 s (Aleph v1) |
| Kling 3.0 Motion Control | mannequin/pose render 3-30 s, full body in frame | 720p | 24-30 | - |
| Camera-control models (Wan Fun-camera / WanVideoWrapper) | `camera_re10k.txt` | model res | model fps | 81 |

### 3.2 Depth (near = white), `--depth-mode linear|inverse` [T·V2·bpy5.3.1]
Material override: Camera Data `View Z Depth` -> Map Range (clamp; From NEAR..FAR -> To 1..0) -> Emission. Black world (so sky = far = black), Cycles 1 spp, denoise off, `filter_width=0.01` (crisp edges), Raw view transform.
```python
def make_depth_material(near, far, mode="linear"):
    m = bpy.data.materials.new("AIP_DEPTH"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    cam = nt.nodes.new("ShaderNodeCameraData"); mr = nt.nodes.new("ShaderNodeMapRange"); mr.clamp = True
    em = nt.nodes.new("ShaderNodeEmission"); out = nt.nodes.new("ShaderNodeOutputMaterial")
    src = cam.outputs["View Z Depth"]
    if mode == "inverse":                       # disparity-like (1/z) ~ Depth-Anything look: more contrast up close
        inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "DIVIDE"; inv.inputs[0].default_value = 1.0
        nt.links.new(src, inv.inputs[1]); src = inv.outputs[0]
        mr.inputs["From Min"].default_value = 1/far; mr.inputs["From Max"].default_value = 1/near
        mr.inputs["To Min"].default_value = 0.0;     mr.inputs["To Max"].default_value = 1.0
    else:
        mr.inputs["From Min"].default_value = near; mr.inputs["From Max"].default_value = far
        mr.inputs["To Min"].default_value = 1.0;    mr.inputs["To Max"].default_value = 0.0
    nt.links.new(src, mr.inputs["Value"]); nt.links.new(mr.outputs["Result"], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"]); return m
# render: view_layer.material_override = m ; scene.view_settings.view_transform = "Raw" ; bpy.ops.render.render(animation=True)
```
Rules: constant NEAR/FAR for the whole shot and scene (never per-frame auto-normalise: pumping depth -> flicker); NEAR ~0.9x min subject distance, FAR ~1.5x farthest relevant geometry; ground plane fades smoothly to black (seen in test frame); thin objects alias to grey -> render at 2x and downscale (`ffmpeg -vf scale=W:H:flags=area`); keep CRF <= 14 or send PNG sequences. Visual check: ground gradient white (near) -> black (far), sky black, sphere and building mid-grey (test frame 12) [T·V2·bpy5.3.1]. Whether `inverse` or `linear` gives better downstream results in Wan VACE is **not tested** (needs GPU model) [K·V3].

### 3.3 Normal (camera space, OpenGL), clay, ID mask [T·V2·bpy5.3.1]
- **Normal:** `Geometry.Normal` -> `VectorTransform(NORMAL, WORLD->CAMERA)` -> `VectorMath MULTIPLY_ADD (0.5, 0.5)` -> Emission, Raw transform, world colour (0.5,0.5,1.0) so empty background = +Z facing camera. Test frame: ground (0.5,1,0.5) green = +Y up, building faces olive/teal, sky flat purple-blue - correct for OpenGL convention (x right, y up, z toward camera).
- **Clay:** override with Principled grey 0.6 / roughness 0.9, world grey 0.8, Cycles 16 spp + denoise, Standard transform (soft shadows from scene lights kept). Mixar calls clay "the most useful single pass" [E5·V3].
- **ID mask:** per-object flat emission colour from a 14-colour palette (sorted by object name; legend written to `mask_legend.json`), original material slots saved and restored afterwards (objects with no slots get a temporary one and are cleaned). Raw transform + filter_width 0.01 -> exact colours (test: ball (255,0,0), building (0,153,255), ground (0,255,0), sky black). Put the colour key in the prompt for Seedance-type models.
```python
def render_mask(scene, out, mp4):   # excerpt
    objs = sorted([o for o in scene.objects if o.type in ("MESH","CURVE","SURFACE","META","FONT") and not o.hide_render], key=lambda o:o.name)
    for i,o in enumerate(objs):
        rgb = PALETTE[i % len(PALETTE)]; legend[o.name] = [round(c*255) for c in rgb]
        saved[o] = [s.material for s in o.material_slots]; mat = _emission_mat("AIP_ID_"+o.name, rgb)
        for s in o.material_slots: s.material = mat      # (no slots -> o.data.materials.append(mat))
    ... render ...; restore saved materials in a finally block
```

### 3.4 Line art (Freestyle) [T·V2·bpy5.3.1]
Freestyle works in Cycles 5.3.1. Recipe: enable `render.use_freestyle` + `view_layer.use_freestyle`; lineset with silhouette/border/crease; **create the linestyle if None**; material override = emission in the background colour so only lines remain; default black lines on white, `--line-invert` gives white on black (canny-style input for LTX Canny IC-LoRA / VACE canny). Test frame: clean silhouettes of sphere and building, ground horizon line. Caveats: Freestyle draws only geometry edges (no texture detail; the building's vertical crease lines show) and at 512x288 `thickness=1.5` gave ~2 px lines; scale thickness with resolution. Alternative: run Canny/HED/Lineart preprocessors in ComfyUI on the clay render (identical to the model's training edges) [E5·V3]. Grease Pencil Line Art modifier not tested [K·V3].

### 3.5 Camera trajectory export [T·V2·bpy5.3.1]
`export_camera()` writes `camera.json`: per-frame `K` (pixels; fx = lens/sensor_width*W for horizontal fit, shift_x/y honoured), `c2w_opencv`, `w2c_opencv`, `c2w_blender`, `location`, `euler_xyz_deg`, plus fps/size. **Conversion:** Blender camera looks down -Z with +Y up; OpenCV is x right, y down, z forward, so `c2w_cv = matrix_world @ diag(1,-1,-1,1)`, `w2c = c2w_cv.inverted()`. Verified: projecting the ball with K @ w2c matches `world_to_camera_view` to 0.01 px at frames 1, 12, 24.
```python
flip = mathutils.Matrix(((1,0,0,0),(0,-1,0,0),(0,0,-1,0),(0,0,0,1)))
for f in range(scene.frame_start, scene.frame_end+1):
    scene.frame_set(f); c2w = cam.matrix_world @ flip; w2c = c2w.inverted()
```
It also writes **`camera_re10k.txt`** in RealEstate10K/CameraCtrl text format (`idx fx fy cx cy 0 0 <3x4 w2c row-major>`, intrinsics normalised by W/H) - the layout that ComfyUI-WanVideoWrapper's Fun-camera code consumes: index 0 frame, 1-4 `fx fy cx cy` normalised (multiplied back by width/height), 7-18 flattened 3x4 w2c; it makes frame 0 the origin itself and builds a 6-channel Plucker ray embedding; frame counts should be 1 mod 4 [E2·V3·2026-12, read from `fun_camera/nodes.py` source]. **Not tested against the actual model** (no GPU) [K·V3]. ReCamMaster's own README gives no extrinsics schema (preset `--cam_type 1-10`, `camera_extrinsics.json` in the dataset without documented convention; 81 frames, 832x480 training) and Uni3C's CLI takes only parametric orbit/offset arguments (`d_r, d_theta, d_phi, x/y/z_offset, focal_length`, `traj_type custom|free1-5|swing|orbit`), not a file [E2·V3·2026-12]. So for these two the practical path is parametric presets; exact Blender-camera replay is only verified-possible via the WanVideoWrapper Fun-camera route (format known, untested).

### 3.6 OpenPose-style skeleton from an armature [T·V2·bpy5.3.1]
Bones (head/tail positions in the evaluated pose) and optional empties parented to the head bone (`eyeR/eyeL/earR/earL`) are mapped to the 18 COCO keypoints through a JSON map (`DEFAULT_POSE_MAP`, bone names `head, neck, upper_arm.R/L, forearm.R/L, thigh.R/L, shin.R/L`), projected with `world_to_camera_view`, and drawn with OpenCV in the standard OpenPose colours (limb ellipses at 0.6 intensity, joint circles) on black. Test on a generated 14-bone armature with an animated raised arm and leg: skeleton rendered at the right place, colours correct, face points present (frame 12 inspected). Needs `opencv-python-headless` + numpy in the bpy venv (not installed by default; `pip install opencv-python-headless`). **For other rigs, edit the JSON map** (Rigify: `upper_arm.L`, `forearm.L`, `thigh.L`, `shin.L`, `spine.006`/`face` bones; check names). Left/right follow the subject's side (COCO "R" = subject's right); drop occluded points rather than drawing them. Not verified: that Wan Fun Control/VACE accept this body-only skeleton as well as DWPose renders with hands/face [K·V3].
```python
for k,(bone,which) in pose_map.items():
    p = arm.matrix_world @ (pb.head if which=="head" else pb.tail)       # or an empty's world translation for ["eyeR","obj"]
    v = world_to_camera_view(scene, cam, p);  pts[k] = (v.x*W, (1-v.y)*H) if v.z > 0
# limbs: cv2.ellipse2Poly + fillConvexPoly colour*0.6 ; joints: cv2.circle ; BGR order for cv2
```
Prebuilt alternatives: MPFB OpenPose export [E5·V3], toyxyz *openpose_attach* [E5·V3].

### 3.7 Framing audit and driver [E5·V3 for the demo's finding; code excerpt K·V3]
The Claude + Higgsfield demo numerically audited every frame (head inside frame, distance >= 1 m) and treated rendered frames as ground truth [E5·V3]. Use `world_to_camera_view` margins on keypoints/bboxes the same way (not part of ai_passes.py yet). Batch driver: a single `ai_passes.py` call as above; Blender work on CPU is cheap (test scene, 8 passes x 24 frames at 512x288 ~1 minute total on the sandbox CPU incl. 16-spp clay; depth/normal/mask only a few seconds each).

---

## 4. ComfyUI / API recipes

### 4.1 Model landscape for control (Dec 2026)

| Model | Control types | Native | Notes |
|---|---|---|---|
| Wan 2.1 VACE (1.3B / 14B) | depth, pose, canny, scribble, flow, layout, masks, reference, first/last frame, inpaint/outpaint/extend | 480p (1.3B), 720p (14B); 16 fps; 81 fr | One unified control video + reference images + masks; `WanVaceToVideo` node [E4·V3] |
| Wan 2.2 VACE Fun A14B | depth/pose/inpaint/outpaint variants; ref images; first/last frame | up to 720p, 17-241 fr | fal endpoints per task [E2·V3·2026-12] |
| Wan 2.2 Fun Control (A14B) | pose/depth/canny control video | 16 fps | ComfyUI template: Workflow -> Browse Templates -> Video; fp8 high+low-noise models; fal `fal-ai/wan-fun-control`, $0.10 per video second [E2·V3·2026-12] |
| Wan 2.2 Animate | motion/identity transfer; Move / Mix | 77-frame context windows chained 77+76 (verified to 4 windows = 305 fr by one author) [E5·V3] | Silhouette-matched ref outfit works best [E5·V3] |
| LTX-2 / LTX-2.3 IC-LoRA (Lightricks) | depth, pose, canny, union | 19B; run one IC-LoRA mode at a time (VRAM) [E5·V3]; strength 1.0 start | docs.ltx.video IC-LoRA guide; depth control is explicitly pitched for "3D scene depth renders -> photoreal" |
| Kling 3.0 Motion Control | reference motion video + image | 3-30 s | via fal/Replicate/Comfy node `KlingMotionControl` [E2·V3·2026-12] |
| Seedance 2.0/2.5 | reference video (@video1), reference images, first/last frames | 720p-1080p, up to ~15-30 s | Best reported fidelity-to-blockout in commercial; used in The Beacon and Scenario tests [E5·V3] |
| ReCamMaster / Uni3C | camera trajectory | Wan-based | Research code; hard to operate [E5·V3] |
| HunyuanVideo / CogVideoX control, AnimateDiff+ControlNet | depth/canny/pose | legacy | Largely superseded; use only if already set up [E5·V3] |

### 4.2 Recipe A - Wan VACE depth restyle (local ComfyUI) [E5·V3, assembled from DEV.to + ComfyUI docs + 3dart.it]
1. Inputs: `depth.mp4` (or PNG sequence), `first_frame_styled.png` (reference), prompt describing **look only** (camera/layout come from depth).
2. Nodes (core ComfyUI): `UNETLoader` (Wan 2.1 VACE 14B or 1.3B; or Wan2.2 VACE/Fun fp8), `CLIPLoader` (umt5_xxl), `VAELoader` (wan_2.1_vae), `LoadVideo`/`VHS_LoadVideo` -> `GetVideoComponents`, `LoadImage` (reference), `CLIPTextEncode` x2, `WanVaceToVideo` (width 832, height 480, length 81, batch 1, `strength` 1.0 default; lower e.g. 0.6-0.8 to loosen structure; inputs `control_video`, `reference_image`), `KSampler` (euler or uni_pc; steps 20-30 normal, 4-8 with LightX2V/CausVid lightning LoRA; cfg 5-6 normal, 1.0 with lightning; shift ~5 via `ModelSamplingSD3`; `fal` default sampler unipc steps 30 cfg 5 shift 5 [E2·V3·2026-12]), `TrimVideoLatent` (needed after VACE when reference image is prepended - drop the first latent frames), `VAEDecode`, `SaveVideo`.
3. Dimensions divisible by 16 (docs error otherwise) [E4·V3]. If OOM: reduce width/height/length first [E4·V3].
4. Hardware: Wan VACE 1.3B runs on 6 GB VRAM laptops (blender-wan-6gb project) [E5·V3]; 14B fp8 comfortable on 24 GB; the Flick guide says ~16 GB for image work, ~24 GB or cloud GPU for Wan video [E5·V3]. LTX-2 19B: 24 GB+ preferred [K·V3].
5. Long shots: TiledWan custom nodes, VACE extend (feed last N frames as first-frame control + remaining grey frames with mask), or Wan Animate windowing; check seams at boundaries [K·V3].

Parameter effects [K·V3]: `strength` of control up -> geometry sticks, textures get flatter/CG; down -> hallucinated layout drift. `denoise` = 1.0 in V2V VACE (it re-generates from noise guided by control; true "denoise strength" exists only for the low-denoise "VACE inpaint/video2video from beauty" trick: feed beauty frames as `reference` and denoise 0.4-0.6 to retain colour/lighting but lose CG shading). `guidance_scale` 5 default; 3-4 for photoreal softness, 7+ for prompt adherence but artifacts. `shift` 5 (higher = more structure-first).

### 4.3 Recipe B - fal.ai API (agent-friendly, no GPU) [E2·V3·2026-12]
Endpoint: `fal-ai/wan-22-vace-fun-a14b/depth` (also /pose, /inpainting, /outpainting variants exist per same family [E5·V3]); older `fal-ai/wan-vace-14b/depth` used by the Claude+Higgsfield demo [E5·V3].
Required: `prompt`, `video_url`. Useful optional: `ref_image_urls[]`, `first_frame_url`, `last_frame_url`, `num_frames` (default 81, 17-241), `match_input_num_frames`, `frames_per_second` (default 16, 5-30), `match_input_frames_per_second`, `resolution` (auto/240p/360p/480p/580p/720p), `aspect_ratio`, `num_inference_steps` (30, 2-50), `guidance_scale` (5), `sampler` (unipc/dpm++/euler), `shift` (5), `seed`, `acceleration` (none/low/regular), `video_quality`, `enable_prompt_expansion` (false), `preprocess` (false; set true only if you pass a *beauty* video and want fal to compute depth itself), `num_interpolated_frames`, `interpolator_model` (film/rife), `return_frames_zip`. Price: 480p $0.05 / 580p $0.075 / 720p $0.10 per second at 16 fps.
```python
import fal_client
r = fal_client.subscribe("fal-ai/wan-22-vace-fun-a14b/depth", arguments={
  "prompt": "photoreal 35mm film, rainy neon alley at night, a ninja in black suit sprinting toward camera ...",
  "video_url": depth_mp4_url, "ref_image_urls":[styled_first_frame_url], "first_frame_url": styled_first_frame_url,
  "num_frames":81, "frames_per_second":16, "resolution":"720p", "aspect_ratio":"16:9",
  "num_inference_steps":30, "guidance_scale":5, "shift":5, "seed":1234, "preprocess": False,
  "match_input_num_frames": True, "match_input_frames_per_second": True, "return_frames_zip": True})
```
Set `preprocess=False` when your input already IS a depth map (double-depth otherwise) [E5·V3, inference from param description]. Upload files with `fal_client.upload_file`. Cheap iteration loop: 480p/81 frames = $0.065; 720p = $0.13.
Other: `fal-ai/wan-fun-control` (`preprocess_type` depth/pose, `control_video_url`) [E2·V3·2026-12]; Kling 3.0 Motion Control on fal/Replicate (`character_orientation` image|video) [E2·V3·2026-12]; Replicate `kwaivgi/kling-v3-motion-control` [E2·V3·2026-12]; Runway API `aleph2` (28 credits/s) [E5·V3]; ComfyUI-fal-API custom nodes let a local ComfyUI graph call fal [E5·V3].

### 4.4 Recipe C - Seedance 2.x "blockout as reference video" (Scenario's previs-to-picture) [E5·V3]
- Blender: flat, distinct colours (never grey), 1280x720, 24 fps, 15 s, 28 mm lens, camera verified numerically.
- Style frames: take previs frames at key moments, edit with GPT Image 2 / Nano Banana ("make photoreal, keep composition, lens and positions identical").
- Prompt skeleton (roles explicit): "@video1 is a previs: it controls timing, layout, camera and motion. IGNORE its CG appearance. @image1 defines the look of the first half, @image2 the look of the reveal. Colour key: yellow blobs = flowering gorse, red-white bands = lighthouse, ... Follow the framing of @video1, not of the images."
- Settings: 1080p, 16:9, 15 s, native audio off. Result: layout/camera fidelity scored 9-9.5/10 by an asset analyser across frames; depth maps of previs vs picture matched; artefacts: road texture swimming, wheel spokes warping, jittery guard rail, flicker lantern; 361 frames returned for 360 requested. 4,198 credits total, 2,042 for the Seedance pass.
- Mixar's Blockout app (Seedance 2.0 profile): sends MP4 + depth pass + stills at marks, "conservative" adherence = hold keyframe framing, "expressive" = loose anchors; reference budget 9 stills + 3 clips; 480p/720p output [E5·V3]. Open-source: wassermanproductions/blockout [K·V3].
- Flick recipe: Blender clip as video reference + Nano-Banana-restyled first frame as start frame; prompt: "Reference the character's actions and camera language from @Video." [E5·V3]

### 4.5 Recipe D - Runway Aleph / Luma Modify / Kling O3 edit (zero GPU) [K·V3]
Input: Blender beauty or clay mp4 (720p), prompt = target look + "keep camera motion and timing", optional reference image. Aleph v1: 5 s max, 15 credits/s; Aleph 2: 28 credits/s (56 min), longer clips reported (30 s/1080p from third parties, [K·V3]). Luma Modify: strongest for wholesale restyle preserving timing; has adherence levels (flex/adhere/reimagine in Luma's UI [K·V3]). Kling O3 Edit ~ $1.26/10 s on fal [K·V3]. Use clay-with-soft-lighting inputs (they carry shading cues the model can reinterpret) and add person/costume description to the prompt. Expected failure: faces/hands melt in wide shots; CG-look residue; unrequested camera jitter.

### 4.6 Recipe E - Keyframe pipeline (style-critical shots)
1. Blender: render beauty + depth stills at shot start/mid/end (and any pose-change moments).
2. Image model: Nano Banana (Pro) / GPT Image 2 / Qwen Image Edit / Flux Kontext with the clay still + reference images (character sheet, location photo): "Keep camera position 100% unchanged." For local: SDXL/Flux + depth ControlNet at strength 0.6-0.8, end_percent 0.7-0.8, + IP-Adapter/character LoRA [E5·V3]. fSpy can align a Blender camera to an existing generated frame (reverse direction: generate first, match camera later) [E5·V3].
3. Video: first+last frame I2V (Veo 3.1, Kling, Seedance, Wan FLF/VACE first_frame_url/last_frame_url) with Blender clay clip as motion reference where supported; otherwise describe the camera move in text.
4. QA: compare mid-clip depth vs Blender depth.

### 4.7 Recipe F - AI texturing and assets into Blender (deterministic)
- **StableGen** (github.com/sakalond/StableGen): Blender add-on + ComfyUI server (local or remote). Workflow: place several cameras around the scene -> it renders depth/normal control maps from Blender -> ComfyUI diffusion generates per-view images (SDXL/Flux/Qwen Image 2.1) -> projects back onto all meshes with blending; v0.4.0 (Oct 2026) adds Masked Edit, SkinTokens auto-rigging, projection with depth/part boundary guard; Blender 4.2-4.5 or 5.1+ [E5·V3]. Thesis-origin project, version info inconsistent across sources - check release notes [K·V3]. Remote ComfyUI works, so an agent can point it to a cloud GPU.
- **Dream Textures / AI Render / Pallaidium / ComfyUI-BlenderAI-node (AIGODLIKE)**: older SD-era bridges; AIGODLIKE node add-on embeds ComfyUI node graphs inside Blender [E5·V3]; AI Render does img2img on the render with ControlNet [K·V3, 2023-24 vintage]. Pallaidium (Blender VSE generative add-on) not re-verified [K·V3].
- **Meshes:** GPT Image -> Hunyuan3D 3.1 Pro (textured mesh) -> Tripo Segmentation (33 parts, wheels rotate) [E5·V3]; Skybox generators (360 HDRI) rotated in Blender; PBR from Patina Material [E5·V3]. Reduce resolution if 2048 px material jobs fail (3 failed at 2048, reran at 1024) [E5·V3].
- Pipeline: generate textures at 2k-4k, bake to UV for hero assets (projection leaves seams/baked lighting), then normal Blender lighting + Cycles. Use this for **multi-shot continuity** of a set, then AI-restyle only if needed.

### 4.8 Gaussian splats (g)
Capture (phone video -> COLMAP/Nerfstudio/Postshot/Luma/Polycam) -> splat -> render camera path (viewer/Blender add-on) -> RGB+depth video -> VACE/Aleph restyle or direct use as plate. Works as "photoreal previz" of real locations. Not independently verified for this research [K·V3]. Also: ReCamMaster/Uni3C reduce the need for splats when only camera change is needed.

### 4.9 Cloud GPU options for an agent without GPU
- **Blender side:** CPU-only (depth/clay in seconds; EEVEE needs GPU/software GL - Cycles 1 spp on CPU is the safe path) [E5·V3].
- **AI side:** fal.ai / Replicate (per-second billing, no ops), Runway/Luma/Kling APIs, Scenario, Higgsfield, RunComfy/ComfyUI Cloud (hosted ComfyUI with workflow import; RunComfy hosts a "Blender to ComfyUI AI Renderer 2.0" workflow [K·V3]), RunPod/Vast/Modal for custom ComfyUI (24-48 GB cards for 14B/19B). Pin ComfyUI version + custom node commits per project [E5·V3].

---

## 5. How detailed must the blockout be?

| Element | AI respects | AI hallucinates / overrides |
|---|---|---|
| Camera path (parallax in depth) | Strongly (depth/ref-video) | Roll/FOV subtleties; speed ramps with text-only |
| Silhouette of hero | Strongly if proportion plausible | Face, hands, costume details (need reference/LoRA) |
| Scene scale/ground plane | Strongly | Horizon beyond FAR clip |
| Timing/blocking | Strongly with ref video; keyframes only loosely | Extra motion between sparse keyframes; robotic copying if every frame is pose-perfect (h3-studio idea: keep key poses, black out in-betweens - [K·V3], GitHub 404'd on fetch) |
| Colour/ID | With colour key in prompt (Seedance) | Else colours ignored in depth-only methods |
| Texture/material | Not at all in depth; moderately in beauty V2V | CG shading can bleed into output: use clay/flat inputs |
| Fine props / text | Poorly | Text, small objects |
| Interactions (contact, hands) | Weak | Physics of contact; hand-object |
| Crowds | Low | Individuals merge |

Rules of thumb [E5·V3]: primitives + correct scale + ground + horizon + camera early; materials optional; "a human is a cone, a creature is an oval" worked for a 7-minute film but the hero's face needed character sheets; cartoon proxies produce cartoon results at low control strength. Textured vs untextured: for depth-only models texture is irrelevant (render depth), for V2V commercial models, provide *clay* (soft light) for photoreal targets, *flat colours* for semantic mapping, and *toon-ish textured beauty* if you want the model to keep the palette for stylised looks. Strength: if the output copies the blockout's low-poly/CG look -> lower control strength (VACE `strength` 0.6-0.8) or use depth instead of beauty, or upgrade the model (2.0 -> 2.5 changed 4/10 to 8/10 photorealism on identical input [E5·V3]).

---

## 6. Consistency across multiple shots

- **Style/character anchor:** one canonical reference sheet (front/side/3-4, neutral lighting, clean background - leftover smoke/debris in references carries into video [E5·V3]) passed as `ref_image_urls` / @image in every shot. Generate shot-specific first frames *from the sheet* with an image-edit model so identity is re-injected each shot.
- **Same seed** only helps for identical control-video structure; across shots it gives similar noise textures/grain (cheap win), not identity [K·V3].
- **LoRAs:** train Wan/Flux character LoRA (15-30 images, via fal/Replicate trainers) for lead characters; apply in ComfyUI VACE graph at 0.7-1.0 [K·V3].
- **Chaining:** extend previous clip so location, rain, faces stay consistent at cuts (The Beacon) [E5·V3]; use last frame of shot N as first frame reference of shot N+1 when cutting continuous action.
- **Same Blender world:** keep one master .blend, same lens set, same NEAR/FAR conventions, shot cameras as markers - the agent reuses the same props so layout is consistent between shots.
- **World bible:** text block (palette, time of day, lens, grain) prepended to every prompt [E5·V3].
- **Post:** colour-match each shot to a hero shot (ffmpeg/`colour-science`, OpenCV histogram matching in Lab; DaVinci node match), add shared film grain after upscaling; remove generation artefacts (grid patterns on wet ground) *before* upscaling because Topaz sharpens them [E5·V3]; upscale with SeedVR2/Topaz; verify faces/lettering since upscalers invent detail [E5·V3].

---

## 7. QA - verifying the AI output followed the layout, and detecting flicker

All checks below are untested designs [K·V3] (not run in this session) unless noted; the Scenario test already used "depth maps compared between previs and picture" and an analyser score [E5·V3].

1. **Frame/duration check:** `ffprobe` frame count, fps, resolution vs requested (Seedance returned N+1 frames; drop/trim to exact length).
2. **Depth similarity:** run Depth Anything V2 (or MiDaS) on every Nth AI frame; normalise both depth maps per frame (rank/affine-invariant alignment: least squares scale+shift) and compute Pearson/SSIM against Blender depth; flag frames < ~0.85 (empirical threshold [K·V3]). Also compare *silhouette IoU*: segment hero (SAM2 / colour mask in the clay) vs generated segmentation.
3. **Layout (object bboxes):** project hero keypoints/bbox from Blender (`world_to_camera_view`) and detect hero in the AI frame (YOLO/GroundingDINO); IoU per frame; max drift pixels.
4. **Motion fidelity:** optical flow (RAFT/Farneback) between consecutive frames for both videos; compare mean flow vector direction/magnitude per grid cell (cosine similarity) -> low score = camera/subject motion not followed. Time-lag: cross-correlate global flow magnitude to detect the 1-frame drift seen in Seedance [E5·V3].
5. **Pose fidelity (if pose control):** run DWPose on AI output; compute PCK against Blender keypoints.
6. **Flicker/temporal consistency:** warp frame t to t+1 using RAFT flow, compute warp error (mean abs luminance diff after occlusion mask); spike detection with z-score over time; or frame-to-frame luminance/saturation variance after removing trend; LPIPS between consecutive warped frames; track global brightness mean per frame (flicker = high-frequency oscillation, FFT energy > threshold). Common artefacts to check manually on 3 sampled frames: texture swimming, warping spokes/thin parts, grid artefacts, face melt (face detector confidence drop), flicker in emissive lights [E5·V3].
7. **Seams:** compare frames at window boundaries (77/153/229 for Animate, 81 for VACE chains) for colour jumps (>5 delta E) and pose pops.
8. **Identity:** face embedding (InsightFace/ArcFace) cosine to reference across shots; threshold ~0.5 (empirical) [K·V3].
9. **Visual review:** contact sheet (ffmpeg `tile=6x4`) of AI frames vs depth/clay side by side; the agent views 6-8 frames.
10. **Gate:** fail fast -> change one knob (control strength, reference image, prompt role text, model) -> retry at 480p.

Common failure -> fix table:
| Symptom | Fix |
|---|---|
| Output copies CG/low-poly look | Use depth not beauty; lower control strength; clay input; newer model; prompt "ignore CG appearance" |
| Subject drifts/moves differently | Add pose control; shorten shot; ref video + first frame; raise control strength |
| Camera ignores path | Ensure parallax visible in depth (near objects), render NEAR/FAR tighter; use reference-video model |
| Robotic motion | Fewer keyframes, slower ease, smoother curves; or key poses with gaps (h3-studio idea [K·V3]) |
| Hero face wrong/cartoonish | Better reference/character LoRA; check profile views early |
| Flicker in thin parts | Render control at 2x; blur depth slightly (gauss 1 px); raise steps; deflicker (post) |
| Object colours ignored | Put colour key in prompt; lower detail |
| OOM | Lower res/length; 1.3B; fp8; tiled |

---

## 8. Case studies (2025-2026, self-reported unless noted)

1. **Claude + Higgsfield Bridge MCP + Blender (az9713 repo)** [E5·V3]: 30-second previz built by prompting Claude via ~170 typed tools + `bl_execute`; corridor, box person, camera follows 4 m behind; textured v2 with five-beat camera move; depth guides exported per frame -> `fal-ai/wan-vace-14b/depth` -> ninja shot. Costs ~$4 (six $0.20 tests + $2.40 full + $0.40 face splice). Worked: numeric audits, rendered frames as truth, "geometry is the prompt". Failed/needed fixes: head clipped out of frame (twice), path 0.56 m from character, viewport stale vs data, Blender 5.2 API change; proxy had to become humanoid-with-katana before output read as ninja. Closest existing analogue to our studio.
2. **Scenario "Previs to Picture" (cliff road, car)** [E5·V3]: colour-coded Blender previs (Python-built) -> GPT Image 2 style frames -> Seedance 2.5 V2V (@video1 + 2 images). Layout 9-9.5/10; depth matches; 2.0 vs 2.5 = 4/10 vs 8/10 photorealism; artefacts remained; 4,198 credits total; audio built from camera distance.
3. **"The Beacon" (Alexander Erokhin; 7-minute film, 7 days, $300-400 own money)** [E5·V3]: 53 Blender blockouts (human = cone), Claude wrote assembly scripts and rough edit, Seedream 5.0 Pro character sheets, Seedance 2.5 720p generation from blockout + character sheets + location + short action/emotion prompt; extend-previous-clip for continuity; Seedance native audio; Topaz 4K upscale in Higgsfield. Problems: grid artefact on wet ground sharpened by upscaler; cartoon hero; clean references needed. Lesson: control shots with blockouts rather than text prompts.
4. **Reddit noir short (3D clay blockout + Seedance 2)** [K·V3] and community repo cheercheung/Awesome-Blender-Seedance-Workflow-Usecases (25 workflows) [K·V3].
5. **Render Saga / 3dart.it Wan series** [E5·V3]: previs in Blender/C4D/Unreal -> Wan 2.2 Fun Control depth -> Wan-Alpha FX elements -> SeedVR2 upscale -> grade; per-shot template `[shot id] [subject+action], [camera move], [lighting], [style], control: depth, length 81, 1280x720`; archive workflow JSON, seed, models, freeze ComfyUI version.
6. **Flick in-house pipeline** [K·V3]: Blender clip + Nano Banana first frame -> Seedance/Kling O3 omni reference; fSpy for camera matching.
7. **Asteria** (Topaz Labs write-up) [E5·V3]: previs via practical miniature shoots + 3D tracking -> animatics guiding AI elements; CGI renders and multi-layer 2D composites fix reflections/lighting/logos; per-production custom LoRAs interpolate between art-directed frames; *Etherea* used filmed dancers + depth data with custom models; **logos/branding re-introduced from clean 3D renders in comp because the AI could not hold exact placement**; Topaz Video/Astra upscaling. Deadline (June 2026) reports LTX becoming the generative engine of Asteria's production [E5·V3, snippet; page paywalled/redirected]. Takeaway: studios use 3D renders as conditioning + exact-placement elements re-comped, not pure generation.
8. **Moonvalley Marey** (licensed-data model) [E5·V3, fal listing/TechCrunch]: pose transfer (human performance -> new footage; fal `moonvalley/marey/pose-transfer`, $2.00 per request), camera control from 3D-aware scene representation (near-360 claimed), trajectory control, multi-reference. A "commercially safe" alternative when licence provenance matters; not tested.
9. **Corridor Digital**: 2026 public output found is CorridorKey (open-source neural green-screen keyer, Feb-Mar 2026) and a Nov 2026 PulseAugur item calling their AI-filmmaking effort underwhelming; no verified Blender-to-AI workflow [E5·V3]. **Promise** (Muse production environment) and **Wonder Project** (Luma partnership): only marketing-level info, no pipeline detail found [E5·V3]. Paul Trillo/Kaiber: not researched [K·V3].

---

## 9. Recommended end-to-end agent pipeline and decision tree

### 9.1 Stages
1. **Brief -> shot list** (duration, lens, camera move, subject action, style target, budget).
2. **Blockout build (bpy):** primitives, scale, ground, horizon, hero proxy (capsule or rigged mannequin if body acting matters), camera with keyframes/Track-To, markers for shots. Idempotent scripts, scene passport (list of objects/cameras/frames) saved as JSON.
3. **Numeric audit:** framing, distance, occlusion, fps/frames; render 3 contact-sheet frames (EEVEE/Workbench or Cycles 1spp) and *look* at them.
4. **Export passes** (section 3): depth (+pose/clay/ID/camera json) + first frame beauty/clay.
5. **Style frame:** image-edit model produces the styled first frame (+ last frame if needed) from clay still + character sheet + location reference.
6. **Draft generation** (480p / cheap model) -> QA (section 7) -> adjust.
7. **Final generation** (720p+/best model), optional extension.
8. **Post:** frame-count trim, deflicker, upscale (SeedVR2/Topaz), colour match, grain, audio.
9. **Archive** workflow JSON/params/seed/model versions/prompt/Blender file hash.

### 9.2 Decision tree
```
Need exact camera/layout?
 |- No -> text/image-to-video or keyframe I2V (method c). Cheapest.
 |- Yes -> Budget?
     |- <$1 per shot / local GPU available -> Wan VACE/Fun depth (+pose) via ComfyUI (b)
     |- <$5 per shot, no GPU -> fal Wan 2.2 VACE Fun A14B depth ($0.05-0.10/s) (b)
     |- Quality first, $5-30 per shot -> Seedance 2.x ref-video (colour-coded clay + style frames) (a/4.4);
     |     Aleph 2 / Luma Modify as alternates for restyle of an existing performance
     Style?
       |- Photoreal -> clay/depth input, strong reference frame, newest model; avoid textured CG beauty input
       |- Stylised (anime/illustration/painterly) -> depth or lineart + style ref image / LoRA; Wan VACE or LTX canny; keep flat-shaded input
       |- Cartoon/3D-toon -> render toon-shaded beauty (Freestyle outlines, flat colours) and low-strength V2V; or just render in Blender with AI-generated textures (f)
     Character acting important?
       |- Yes -> pose skeleton (open) or mannequin motion ref -> Kling 3.0 Motion Control / Wan Animate; image defines identity
     Many shots, same set?
       |- Yes -> AI-texture the set once (StableGen / Hunyuan3D assets), keep a master .blend, restyle only if necessary (f)
     Long shot (>10 s)?
       |- Seedance ref-video (15-30 s) or chained VACE windows with overlap + seam QA
```

---

## 10. Agent instructions (operational)

1. Start every project by creating `scene_passport.json` (units, fps, lens, shot list, NEAR/FAR per shot).
2. Build blockouts procedurally with named objects; use a colour dictionary for semantic IDs; never leave default grey where identity matters.
3. Before any paid call: run framing audit; render and view contact sheet; confirm frame count = 4n+1 for Wan (81 default); confirm width/height % 16 == 0.
4. Render depth with constants (NEAR/FAR) logged in the passport; verify depth image histogram is not clipped (>2% pixels at exactly 0 or 255 outside sky = adjust).
5. Use first-frame styling for every shot; store the styled frame.
6. Draft at lowest resolution; use fixed seed; log param JSON per request; compute QA metrics; escalate model only if QA fails after two tweaks.
7. Prompt hygiene: describe look, lighting, materials, subject identity; do not describe camera when depth defines it (except to reinforce: "static tripod"/"dolly in" matches). For commercial V2V, state roles of each reference and tell the model to ignore the CG appearance.
8. Budget guard: price table (fal Wan VACE $/s, Aleph 2 28 credits/s, etc.); refuse >$X without approval; always cache the control video and re-use the URL.
9. Never run auto-normalised depth per shot-frame; never mix fps; never feed compressed low-bitrate control videos (CRF <= 14 or PNG).
10. If a model cannot honour a requirement (face identity, text, contact physics), plan a fix: character LoRA/reference, composite text in post, or render that element in Blender.
11. Post-process: deflicker -> colour-match -> upscale -> grain; delete artefacts before upscale.
12. Re-verify model names/prices/limits at run time (this field changes monthly); treat all [K·V3] items here as hypotheses to test.

---

## 11. Sources (accessed Dec 2026; dates are page dates where known, otherwise "undated")

Fetched in full/part:
- DEV Community, "Make AI Video Follow Your Camera: A Tested Blender Script for Depth-Guided Video Models" - https://dev.to/neeraj_sharma_757fbb49aa7/make-ai-video-follow-your-camera-a-tested-blender-script-for-depth-guided-video-models-5890 (2026, undated)
- 3dart.it, "Wan in Production: From 3D Previs to Delivery..." - https://www.3dart.it/en/wan-tutorial-10-production/ (2026)
- fal.ai Wan 2.2 VACE Fun A14B Depth - https://fal.ai/models/fal-ai/wan-22-vace-fun-a14b/depth/llms.txt
- fal.ai Wan 2.2 Fun Control - https://fal.ai/models/fal-ai/wan-fun-control/llms.txt and https://fal.ai/models/fal-ai/wan-fun-control
- az9713/claude-higgsfield-blender-demo - https://github.com/az9713/claude-higgsfield-blender-demo (2026)
- Flick, "Blender for AI Filmmaking: The 2026 Guide" - https://flick.art/blog/blender-ai-filmmaking
- Scenario, "Previs to Picture - Restyle a blockout" - https://www.scenario.com/explorations/previs-to-picture/
- Hamidun News, "A Seven-Minute AI Film in 7 Days for $300-400: Blender Blockouts..." - https://news.hamidun.com/en/news/16515/a-seven-minute-ai-film-in-7-days-for-300-400-blender-blockou (Nov 2026)
- Mixar, "Blender Blockout to AI Video" - https://www.mixar.app/blog/blender-blockout-to-video

Search-result level (snippets, not fully read):
- ComfyUI docs Wan 2.2 Fun Control - https://docs.comfy.org/tutorials/video/wan/wan2-2-fun-control
- ComfyUI docs Wan 2.2 Animate - https://docs.comfy.org/tutorials/video/wan/wan2-2-animate ; community gist on windowing https://gist.github.com/yangdafish/36bbe0d3277cd66875eee1b2215ee95b
- ComfyUI docs Wan VACE - https://docs.comfy.org/tutorials/video/wan/vace ; TiledWan https://comfy.icu/extension/Baverne__comfyUI-TiledWan
- LTX IC-LoRA docs - https://docs.ltx.video/open-source-model/usage-guides/ic-lo-ra ; HF Lightricks/LTX-2-19b-IC-LoRA-Canny-Control ; ComfyUI hub LTX 2.3 IC-LoRA Union Control https://comfy.org/hub/workflows/ltx-2-3-ic-lora-union-control/ ; https://github.com/Lightricks/ComfyUI-LTXVideo
- StableGen - https://github.com/sakalond/StableGen ; ComfyUI Wiki news on v0.4.0 https://comfyui-wiki.com/en/news/2026-10-28-stablegen-0-4-0
- ReCamMaster arXiv 2503.11647 - https://arxiv.org/abs/2503.11647 ; Uni3C arXiv 2504.14899 - https://arxiv.org/abs/2504.14899 ; code https://github.com/alibaba-damo-academy/Uni3C
- Kling 3.0 Motion Control: ComfyUI node docs https://docs.comfy.org/built-in-nodes/KlingMotionControl ; Replicate https://replicate.com/kwaivgi/kling-v3-motion-control ; Kling guide https://kling.ai/quickstart/motion-control-user-guide ; Runway help article 50280558448147
- Runway API pricing - https://docs.dev.runwayml.com/guides/pricing/ ; Runway help center Aleph 43176400374419
- Comparison blogs (secondary, treat as [K·V3]): https://www.dualview.ai/blog/ai-tools/ai-video-editing-models.html ; https://jutsustudio.com/blog/runway-aleph-alternatives/ ; https://ltx.io/blog/open-source-runway-aleph-alternatives (vendor)
- Blender-OpenPose: MPFB docs https://static.makehumancommunity.org/mpfb/docs/openpose.html ; toyxyz openpose_attach https://toyxyz.gumroad.com/l/ciojz ; https://rentry.org/poseblender ; https://gist.github.com/mili-inch/dca1578bdfd0f30bb6cb10468600dfaf
- Seedance blockout ecosystem: https://github.com/wassermanproductions/blockout ; https://github.com/cheercheung/Awesome-Blender-Seedance-Workflow-Usecases ; https://cheerselfai.com/en/usecase/blender-workflow
- RunComfy Blender-to-ComfyUI AI Renderer 2.0 - https://www.runcomfy.com/comfyui-workflows/blender-to-comfyui-ai-renderer-2-0-workflow-cinematic-video-output ; https://github.com/mcanozkulekci/blender-unreal-comfyui-workflows
- h3-studio issue 948 (AI-built 3D previs; fetch returned 404, claims only from search snippet) - https://github.com/inkseq/h3-studio/issues/948

## Gaps & unverified (read before relying on this file)

- **No GPU in the research sandbox:** none of the AI-model recipes (VACE/Fun/LTX/Seedance/Aleph/Kling) were run; every parameter value is from vendor docs or creator write-ups. `depth-mode inverse` vs `linear`, VACE `strength` ranges, body-only skeletons vs DWPose, and `camera_re10k.txt` into Fun-camera are all untested against models [K·V3].
- **Untested bpy:** EEVEE headless, Grease Pencil Line Art, Cryptomatte, splat depth passes, Blender 4.x compatibility of `ai_passes.py` (written/tested only for 5.3.1).
- **Camera replay:** exact Blender-camera -> ReCamMaster/Uni3C has no documented path (presets/parametric only); Fun-camera route is documented but unrun.
- **Case studies** are self-reported (creators/vendors); Corridor, Promise, Wonder Project, Paul Trillo, Kaiber pipelines not verified; Deadline/Asteria-LTX page not readable (redirect/403).
- **Fast-moving facts (V3):** model names/prices/limits (Seedance 2.x, Aleph 2, Kling 3.0/O3, Wan 2.5+/3.0, LTX 2.3) must be re-checked every 90 days; Blender 5.3 splat support was read from an alpha-stage article (final 10 Nov 2026 expected).
- Wan 2.5/2.6/3.0 open-control status not researched.

Added in second pass (fetched): ReCamMaster https://github.com/KwaiVGI/ReCamMaster ; Uni3C https://github.com/alibaba-damo-academy/Uni3C ; WanVideoWrapper Fun-camera source https://huggingface.co/aliensmn/ComfyUI-WanVideoWrapper/blob/main/fun_camera/nodes.py ; Blender 5.3 splats https://digitalproduction.com/2026/09/22/blender-5-3-brings-gaussian-splats-home/ ; KIRI importer https://radiancefields.com/kiri-engine-releases-free-splat-importer-for-blender-5-3 ; Asteria/Topaz https://www.topazlabs.com/news/asteria-is-building-the-future-of-filmmaking-with-hybrid-ai-workflows-and-topaz-video ; Asteria x LTX https://deadline.com/2026/06/asteria-ltx-form-strategic-partnership-cinematic-ai-1236955140/ (redirected, not read) ; Moonvalley Marey https://fal.ai/models/moonvalley/marey/pose-transfer ; Corridor https://pulseaugur.com/cluster/358936-corridor-digital-s-ai-filmmaking-efforts-fall-short-of-expectations (403, snippet only).
Tested code: /home/user/genius000-king/video-studio/tools/blender/ai_passes.py (Blender 5.3.1).
