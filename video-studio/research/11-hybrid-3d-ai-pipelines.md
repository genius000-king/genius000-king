# 11 - Hybrid 3D (Blender) Previz/Blockout -> AI Video, and AI -> 3D Assets

Research date: December 2026. Author role: specialist researcher #11 of 17 for the AI-orchestrated video studio (Claude Code directs Blender via bpy + AI models via API).

Confidence legend used throughout: **[H]** = multiple independent sources or vendor docs fetched; **[M]** = one good source or consistent community reports; **[L]** = single/marketing source or my own extrapolation, must be tested before relying on it; **[T]** = code/recipe I composed from API knowledge, untested in this research session (the agent must smoke-test it).

Honesty note: most "case study" material in this niche is self-reported by creators and tool vendors. No independently audited production case study was found. Model names move fast (Seedance 2.0 -> 2.5, Kling O1 -> O3 / 3.0, Aleph -> Aleph 2, Wan 2.1 -> 2.2 -> 2.5/3.0 mentioned in sources); the agent must re-check model IDs and prices at run time.

---

## 1. TL;DR operating rules

1. **Geometry is the prompt.** A text-only generation is a slot machine; a Blender blockout fixes layout, camera, timing and rough motion. The AI only "renders" it. The best one-line summary from a 2026 Claude+Blender demo: "the ninja only emerged once the proxy had a humanoid silhouette and a katana" [M].
2. **Pick the control channel by what you must lock:**
   - Camera + layout + timing, style free -> **depth** control video (Wan 2.2 VACE / Fun Control, LTX-2.x depth IC-LoRA) or **reference-video** conditioning in a commercial model (Seedance 2.x "@video1", Runway Aleph, Luma Modify, Kling O3 edit).
   - Character body motion -> **OpenPose/DWPose skeleton** video (open) or motion-reference video (Kling 3.0 Motion Control, Wan 2.2 Animate, Runway Act-Two).
   - Silhouettes / graphic style -> **canny/lineart** (LTX IC-LoRA Canny, VACE canny).
   - Object identity per region -> **flat-colour ID "clay" render** plus a colour key written into the prompt (Scenario's "previs to picture" method) [M].
3. **Always provide a styled first frame.** Render first frame in Blender -> restyle it with an image model (Nano Banana / GPT Image / Flux Kontext / Qwen Image Edit) with the instruction "keep camera, composition and pose unchanged" -> feed as reference/first frame to the video model. This is the single most repeated tip across Flick, the DEV.to Blender script, Scenario and Beacon workflows [H].
4. **Blockout detail: silhouette + scale + ground + camera; nothing else.** Over-detailed blockouts confuse the model and get copied literally (robotic motion, CG look leaks through). Grey primitives are enough. Use flat distinct colours when different objects must become different things [M].
5. **Keep Blender export constants identical to the model's native settings:** Wan 2.1/2.2 VACE/Fun: 16 fps, 81 frames (4n+1), width/height divisible by 16 (832x480 or 1280x720); render at the model's fps, then interpolate (RIFE/FILM) to 24 afterwards [H].
6. **Depth convention:** near = white, far = black (Depth-Anything / ControlNet-depth convention), linear map between chosen NEAR and FAR (e.g. 0.5 m -> 30 m), black world, Standard view transform, no denoise, no AA tricks that create grey halos [M].
7. **Clips are short.** Open models: ~5 s per window (81 frames @16 fps); long shots via context windows / chained windows / "extend previous clip" with overlap. Commercial: Seedance 2.x up to ~15-30 s per pass (reported), Aleph 2 up to ~30 s (third-party claim, [L]), Aleph (v1) 5 s, Kling 3.0 Motion Control 3-30 s reference [M].
8. **Cost reality (Dec 2026):** fal Wan 2.2 VACE Fun A14B depth: $0.05/s (480p), $0.075/s (580p), $0.10/s (720p) of video, billed at 16 fps [H]. Claude+Higgsfield demo: ~$4 total for a 30-second ninja shot incl. six $0.20 tests [M]. Seedance 2.5 15 s 1080p ~2,042 credits on Scenario [M]. Runway Aleph 2: 28 credits/s (~$0.28/s) with 56-credit minimum [M]. Luma Modify ~ $2.16/10 s at 720p, Kling O3 Edit ~ $1.26/10 s on fal (blog figures, [L]).
9. **Test cheap, finish expensive.** Iterate at 480p/16 steps or on 2-3 s segments, lock seed, then run the final pass at 720p+ and upscale (SeedVR2 / Topaz). Archive workflow JSON + seed + model versions with every delivered clip [M].
10. **Verify with numbers, not eyes.** Compare AI output vs. blockout via depth re-estimation, optical-flow correlation, frame-count check (Seedance returned 361 frames for a 360 request, drift of up to a frame late in the shot) [M].
11. **Identity is not controlled by a blockout.** Faces/costumes need reference images/character sheets/LoRAs; The Beacon's hero came out "cartoonish" and could not be fixed post-generation [M].
12. **Fully deterministic alternative exists:** AI-generate *assets* (textures via StableGen / projection, meshes via Hunyuan3D / Tripo, skyboxes) and render in Blender normally. Zero temporal flicker; lower photoreal ceiling [M].

---

## 2. Method taxonomy and comparison

### 2.1 Methods (a)-(g)

**(a) Video-to-video restyle of a rough Blender render (commercial).**
Models: Runway Aleph / Aleph 2, Luma Modify Video (Ray3.x Modify), Kling O1/O3 Edit, Seedance 2.x with reference video, Higgsfield tools, Wan VACE (open). Input = Blender beauty/clay render mp4 + text (+ optional style image). The model keeps motion/timing/camera of the source and re-skins it. Aleph = broadest edit tool; Luma = whole-shot restyle preserving performance; Kling = cheaper local edits, keeps audio [M, from comparison blogs]. Limits: whole-frame restyle tends to preserve the *CG look* if the input has shading (Scenario: Seedance 2.0 kept faceted low-poly bushes, scoring 4/10 photorealism vs 8/10 for 2.5) [M]. Prompt must explicitly say "ignore the CG appearance of @video1; it defines timing, layout and motion only".

**(b) Control-signal conditioning with render passes (open models).**
Depth / canny / pose / normal / mask passes into Wan 2.1/2.2 VACE, Wan 2.2 Fun Control (A14B), LTX-2 / 2.3 IC-LoRAs (depth, pose, canny, union), HunyuanVideo/CogVideoX control variants (older, less used in 2026). Highest layout fidelity per dollar, full parameter control, deterministic given seed. Limits: 720p max typical, short windows, look quality below top commercial models, needs ComfyUI/fal expertise.

**(c) Keyframe approach.** Render key frames in Blender -> stylise each with image model (img2img + depth ControlNet, or instruction-edit models like Nano Banana/GPT Image/Qwen Image Edit/Flux Kontext) -> image-to-video with first+last frame (Veo 3.1, Kling, Seedance, Wan FLF, VACE first/last frame inputs). Best style control and character look; weakest on in-between camera/motion fidelity (the video model decides the path between keyframes). Combine with (a)/(b) for motion: keyframes for look + control video for motion.

**(d) Camera-path transfer.** ReCamMaster (arXiv 2503.11647: re-render a source video along a new camera trajectory; trained on UE5 data), Uni3C (arXiv 2504.14899: PCDController using unprojected point clouds from monocular depth, on Wan 2.1 backbone, supports camera + human-motion control), CameraCtrl/MotionCtrl (older, SD/SVD-era), Kling/Runway/Luma camera presets (not exact). Blender camera export to these formats: no documented Blender exporter found [L]; the agent must write extrinsics (world-to-camera 4x4 per frame + intrinsics from focal length/sensor) per each project's README. In practice 2026 users skip this and let depth/reference-video carry the camera (the camera is "baked" into the depth parallax).

**(e) Motion transfer from rigs/mocap.** Wan 2.2 Animate (Move = animate reference character with driver video motion; Mix = replace a character in a video), Wan Animate 2 (consumes driving video directly, no skeleton extraction), Kling 3.0 Motion Control (image + 3-30 s reference video; `character_orientation` = "video" up to 30 s follows reference orientation incl. camera movement; "image" up to 10 s keeps image orientation) [M], Runway Act-Two (performance capture, mostly face/upper body from a driving video), Viggle (meme-grade, low control). A rendered Blender mannequin as driver works in principle (pose estimators run on renders), but I found no verified write-ups of Blender mannequin -> Kling motion control [L].

**(f) AI-textured 3D, rendered normally.** StableGen (Blender add-on; ComfyUI backend; multi-view projection texturing of entire scenes from camera viewpoints; v0.4.0 Oct 2026: new panel, Masked Edit, SkinTokens auto-rigging, Qwen Image 2.1 support, reworked projection with depth/part boundary guard) [M]; Dream Textures (older SD, in-Blender), AI Render (benrugg, img2img of render via ControlNet, SD-era), Texturaizer, Scenario Patina Material (PBR maps), Hunyuan3D/Tripo for meshes + part segmentation (33 parts for a car in Scenario test) [M]. Fully deterministic camera, lighting, motion; AI contributes only textures/meshes. Limits: projection seams, baked-in lighting, not photoreal-grade shading without PBR work.

**(g) Gaussian splats.** For *scene capture* (real location -> splat -> fly a Blender/viewer camera path -> use as depth/clay or as photoreal background plate). Splat rendering in Blender needs add-ons (KIRI 3DGS render, others) [L - not researched in depth]. Use case here: scan a real set, render camera move to RGB+depth, feed to Wan VACE/Aleph for relighting/restyle. Also ReCamMaster-style re-camera of generated clips. Moderate difficulty; limited by capture quality. I did not find verified 2026 production use in AI previz [L].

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

## 3. Blender export recipes (with bpy)

Everything here is [T] unless marked: composed from Blender API knowledge plus the verified settings in the DEV.to script (832x480, 16 fps, frames 1-81, Cycles 1 sample, Standard view transform, black world, View Z Depth -> Map Range -> Emission override, NEAR 0.5/FAR 30, near = white) [M]. Blender 5.x changed compositor API (`scene.node_tree` -> node-group based `scene.compositing_node_group`) and removed `action.fcurves` (Claude+Higgsfield demo hit this on 5.2) [M]. Therefore **prefer material-override rendering (version-stable) over the compositor**, and wrap API-version-sensitive code in try/except with a version check. Always run `blender -b shot.blend -P script.py -- args` headless.

### 3.1 What to render per method

| Target | Passes | Res | fps | Frames |
|---|---|---|---|---|
| Wan 2.1/2.2 VACE / Fun Control | depth (+ pose if humans; + canny optional) + beauty first frame PNG | 832x480 test, 1280x720 final (multiples of 16) | 16 | 81 (4n+1; up to 241 on fal) |
| LTX-2 / 2.3 IC-LoRA | depth OR pose OR canny, one at a time | multiples of 32 (LTX requirement is typically 32; check docs) [L] | 24-25 | 8n+1 (e.g. 121, 241) [L] |
| Seedance 2.x ref-video | clay/beauty mp4 (colour-coded) + depth optional + 2 style stills | 720p source | 24 | up to 360 for 15 s |
| Aleph / Luma Modify / Kling edit | beauty or clay mp4 | 720p-1080p | 24 | <=5 s (Aleph v1), more on v2 |
| Kling 3.0 Motion Control | mannequin render of motion, 3-30 s, full body in frame | 720p | 24-30 | -- |
| Keyframes | beauty + depth stills at key frames | 1024-2048 | -- | -- |

### 3.2 Common scene setup

```python
# render_common.py  [T] - import from other scripts or paste in
import bpy, sys, os, math

def argv_after_dd():
    a = sys.argv
    return a[a.index("--")+1:] if "--" in a else []

def setup_output(scene, w=832, h=480, fps=16, start=1, end=81, engine="CYCLES"):
    scene.render.resolution_x, scene.render.resolution_y = w, h
    scene.render.resolution_percentage = 100
    scene.render.fps = fps
    scene.frame_start, scene.frame_end = start, end
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.color_depth = "8"   # use 16 for 16-bit depth if the model/preprocessor accepts it
    scene.view_settings.view_transform = "Standard"  # keeps values linear -> predictable depth
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0
    scene.view_settings.gamma = 1.0
    scene.display_settings.display_device = "sRGB"
    if engine == "CYCLES":
        scene.render.engine = "CYCLES"
        scene.cycles.samples = 1
        scene.cycles.use_denoising = False
        scene.cycles.use_adaptive_sampling = False
        scene.cycles.filter_width = 0.01   # near-aliased edges: crisp, avoids grey halo blends in ID/depth
    else:
        # Blender 4.2+ EEVEE Next id is "BLENDER_EEVEE_NEXT"; 5.x renamed back to "BLENDER_EEVEE" [L] - try both
        for e in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
            try: scene.render.engine = e; break
            except TypeError: continue

def black_world(scene):
    if scene.world is None: scene.world = bpy.data.worlds.new("W")
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (0,0,0,1); bg.inputs[1].default_value = 0.0

def render_with_override(scene, mat, out_dir, prefix):
    """Render full animation with a single override material on every mesh (view-layer material override is stable across versions)."""
    vl = scene.view_layers[0]
    old = vl.material_override
    vl.material_override = mat
    scene.render.filepath = os.path.join(out_dir, prefix + "_")  # -> prefix_0001.png
    bpy.ops.render.render(animation=True)
    vl.material_override = old
```

### 3.3 Depth pass (near = white), view-layer material override

```python
# render_depth.py  -- blender -b shot.blend -P render_depth.py -- ./out 0.5 30
import bpy, os
exec(open(os.path.join(os.path.dirname(bpy.data.filepath), "render_common.py")).read())  # or inline

def make_depth_material(near, far, gamma=1.0):
    m = bpy.data.materials.new("DEPTH_OVR"); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    cam = nt.nodes.new("ShaderNodeCameraData")            # 'View Z Depth' = distance along camera Z (planar depth)
    mr  = nt.nodes.new("ShaderNodeMapRange")
    mr.clamp = True
    mr.inputs["From Min"].default_value = near
    mr.inputs["From Max"].default_value = far
    mr.inputs["To Min"].default_value   = 1.0              # near -> white
    mr.inputs["To Max"].default_value   = 0.0              # far  -> black
    em  = nt.nodes.new("ShaderNodeEmission")
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(cam.outputs["View Z Depth"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m

out_dir, near, far = argv_after_dd()[0], float(argv_after_dd()[1]), float(argv_after_dd()[2])
os.makedirs(out_dir, exist_ok=True)
sc = bpy.context.scene
setup_output(sc, 832, 480, 16, 1, 81)
black_world(sc)
render_with_override(sc, make_depth_material(near, far), out_dir, "depth")
```

Notes:
- **Choosing NEAR/FAR:** set NEAR = closest relevant surface (~0.9 x min distance camera->subject), FAR = farthest meaningful geometry (ground plane to horizon is infinite; clip at ~1.5x subject distance if you want subject separation, otherwise background goes flat black). Real depth estimators produce *relative inverse-ish* depth (disparity-like, high contrast near, compressed far). To mimic, apply an inverse mapping: `value = clamp((1/z - 1/far) / (1/near - 1/far))`. This often looks closer to Depth-Anything output and gives models more foreground contrast [M/L]. Implement with Math nodes (Divide 1/z, then Map Range). Test both on a 480p run and compare.
- **Constant NEAR/FAR across the whole shot** (never per-frame auto-normalise) or the model sees pumping depth = flicker. Same constants for every shot of a scene.
- Sky/world = black = farthest. Mist/volumes: disable.
- Thin objects (railings) alias to grey: render at 2x and downscale with ffmpeg `-vf scale=832:480:flags=area`.
- If model wants a 3-channel 8-bit mp4: `ffmpeg -framerate 16 -i out/depth_%04d.png -c:v libx264 -crf 12 -pix_fmt yuv420p depth.mp4` (crf low; compression noise in depth is amplified by the model). Prefer feeding PNG sequences (ComfyUI LoadImage batch) when possible. Verified in source: this exact ffmpeg command [M].

### 3.4 Normal pass (camera-space), clay and ID masks

```python
# normals: Geometry.Normal -> Vector Transform(world->camera) -> *0.5+0.5 -> Emission
def make_normal_material():
    m = bpy.data.materials.new("NORMAL_OVR"); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    vt  = nt.nodes.new("ShaderNodeVectorTransform"); vt.vector_type="NORMAL"; vt.convert_from="WORLD"; vt.convert_to="CAMERA"
    mp  = nt.nodes.new("ShaderNodeVectorMath"); mp.operation="MULTIPLY_ADD"
    mp.inputs[1].default_value=(0.5,0.5,0.5); mp.inputs[2].default_value=(0.5,0.5,0.5)
    em  = nt.nodes.new("ShaderNodeEmission"); out=nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(geo.outputs["Normal"], vt.inputs["Vector"])
    nt.links.new(vt.outputs["Vector"], mp.inputs[0])
    nt.links.new(mp.outputs["Vector"], em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m
# ControlNet/most normal models expect OpenGL-style: R=x right, G=y up, B=z toward camera -> this matches.
```

```python
# clay: uniform grey diffuse + soft light (EEVEE ok); "the most useful single pass" per Mixar [M]
def make_clay_material(grey=0.55):
    m = bpy.data.materials.new("CLAY_OVR"); m.use_nodes=True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(grey,grey,grey,1); b.inputs["Roughness"].default_value=0.9
    return m
# use a simple sun + world light 0.3 and Filmic/AgX -> Standard; keep contrast moderate

# flat colour ID/semantic render: assign per-object colour from a dict; emission shader => exact RGB, no shading
SEMANTIC = {"hero":(1,0,0), "villain":(0,0,1), "ground":(0.45,0.3,0.1), "building":(0.6,0.6,0.6), "sky":(0.4,0.7,1.0)}
def apply_flat_colors(objs_map):
    for obj, rgb in objs_map.items():
        m = bpy.data.materials.new("ID_"+obj.name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
        em=nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value=(*rgb,1)
        out=nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], out.inputs["Surface"])
        obj.data.materials.clear(); obj.data.materials.append(m)
# IMPORTANT: Standard view transform + 'filter_width' 0.01 + 8-bit PNG -> exact colours. The colour key goes IN THE PROMPT
# ("red capsule = a soldier in grey armour; brown plane = wet asphalt"), as Scenario did [M].
# Cryptomatte / Object Index passes need the compositor (API differs in 5.x); the override approach avoids it.
```

### 3.5 Line art (Freestyle) / Grease Pencil

```python
# Freestyle lineart: black lines on white (or inverted white-on-black for LTX/ControlNet-canny style)
def enable_lineart(sc, thickness=2.0, invert=False):
    sc.render.use_freestyle = True
    vl = sc.view_layers[0]; vl.use_freestyle = True
    ls = vl.freestyle_settings.linesets[0] if vl.freestyle_settings.linesets else vl.freestyle_settings.linesets.new("L")
    ls.select_silhouette = ls.select_border = ls.select_crease = True
    ls.linestyle.thickness = thickness
    ls.linestyle.color = (1,1,1) if invert else (0,0,0)
    sc.render.line_thickness_mode = "ABSOLUTE"; sc.render.line_thickness = thickness
# For a white background, use film_transparent=False and a white world; for canny (white on black) set the world black,
# all materials black emission (use an override material with black emission) and white lines.
# Alternative [M]: render clay then run Canny/HED/Lineart preprocessors inside ComfyUI (comfyui_controlnet_aux) - simpler and
# produces the exact edge style the model was trained on. Freestyle only needed when you want clean CAD-like silhouettes.
```
Grease Pencil "Line Art" modifier on a collection is the alternative with better temporal stability on animated meshes; requires GP object per source collection (Blender 4.3+ has GP v3; the API names shifted - verify) [L].

### 3.6 OpenPose skeleton from a Blender armature

Existing tooling: MPFB (MakeHuman) exports OpenPose poses for A1111/ComfyUI (requires MPFB "default"/"default no toes" rig) [M]; toyxyz's *openpose_attach* (Gumroad) attaches an OpenPose rig to any rig and exports png/json + normal/depth/canny sets, incl. face and finger bones [M]; a GitHub gist add-on exports all animation frames from multiple armatures [L]; Rentry "Posing in Blender for ControlNet" [L]. For an agent, writing the exporter is more reliable. Method: map your armature's bones to the 18 COCO keypoints (named empties or bone-head/tail positions), project with `world_to_camera_view`, draw with OpenCV using the standard OpenPose colours, black background, same resolution as the depth video.

```python
# export_openpose.py [T]  blender -b shot.blend -P export_openpose.py -- ./out ArmatureName
import bpy, os, sys, numpy as np, cv2
from bpy_extras.object_utils import world_to_camera_view
out_dir, arm_name = sys.argv[sys.argv.index("--")+1:][:2]
os.makedirs(out_dir, exist_ok=True)
sc, cam = bpy.context.scene, bpy.context.scene.camera
W, H = sc.render.resolution_x, sc.render.resolution_y
arm = bpy.data.objects[arm_name]

# COCO-18 order: 0 nose,1 neck,2 Rsho,3 Relb,4 Rwri,5 Lsho,6 Lelb,7 Lwri,8 Rhip,9 Rkne,10 Rank,11 Lhip,12 Lkne,13 Lank,14 Reye,15 Leye,16 Rear,17 Lear
# MAP: keypoint -> (bone name, 'head'|'tail')  *** EDIT for your rig (example = Rigify-ish names) ***
KP = {0:("head","tail"), 1:("neck","head"), 2:("upper_arm.R","head"), 3:("forearm.R","head"), 4:("forearm.R","tail"),
      5:("upper_arm.L","head"), 6:("forearm.L","head"), 7:("forearm.L","tail"),
      8:("thigh.R","head"), 9:("shin.R","head"), 10:("shin.R","tail"),
      11:("thigh.L","head"), 12:("shin.L","head"), 13:("shin.L","tail")}
# eyes/ears: add small empties parented to the head bone (face_R_eye etc.) and map them; if absent, skip limbs involving 14-17 (nose-neck still drawn)
LIMBS = [(1,2),(1,5),(2,3),(3,4),(5,6),(6,7),(1,8),(8,9),(9,10),(1,11),(11,12),(12,13),(1,0),(0,14),(14,16),(0,15),(15,17)]
COL = [(255,0,0),(255,85,0),(255,170,0),(255,255,0),(170,255,0),(85,255,0),(0,255,0),(0,255,85),(0,255,170),
       (0,255,255),(0,170,255),(0,85,255),(0,0,255),(85,0,255),(170,0,255),(255,0,255),(255,0,170),(255,0,85)]

def kp2d(frame):
    sc.frame_set(frame)
    pts = {}
    mw = arm.matrix_world
    for k,(bn,end) in KP.items():
        pb = arm.pose.bones.get(bn)
        if pb is None: continue
        p = mw @ (pb.head if end=="head" else pb.tail)
        v = world_to_camera_view(sc, cam, p)           # x,y in 0..1 (y up), z = depth (negative = behind camera)
        if v.z > 0: pts[k] = (v.x*W, (1-v.y)*H)
    return pts

for f in range(sc.frame_start, sc.frame_end+1):
    img = np.zeros((H,W,3), np.uint8); pts = kp2d(f)
    s = max(2, int(H/120))                              # stick thickness scales with resolution
    for i,(a,b) in enumerate(LIMBS):
        if a in pts and b in pts:
            (x1,y1),(x2,y2) = pts[a], pts[b]
            cx, cy = (x1+x2)/2, (y1+y2)/2
            L = ((x1-x2)**2+(y1-y2)**2)**0.5; ang = np.degrees(np.arctan2(y1-y2, x1-x2))
            poly = cv2.ellipse2Poly((int(cx),int(cy)), (int(L/2), s), int(ang), 0, 360, 1)
            cv2.fillConvexPoly(img, poly, tuple(int(c*0.6) for c in COL[i][::-1]))  # OpenPose draws limbs at 0.6 alpha
    for k,(x,y) in pts.items():
        cv2.circle(img, (int(x),int(y)), s, COL[k][::-1], -1)   # cv2 is BGR
    cv2.imwrite(os.path.join(out_dir, f"pose_{f:04d}.png"), img)
```
Gotchas: (1) OpenPose "left/right" is the *subject's* left/right as in the COCO convention - get it wrong and ControlNet flips the body; (2) occluded keypoints: drop limb rather than draw (preprocessors do the same); (3) for VACE/Fun Control pose video, the model was trained on DWPose-style renders (body + hands + face); body-only skeletons work but hands/face wobble [M/L]; (4) alternative that avoids drawing: render the clay mannequin and run the DWPose/OpenPose preprocessor node in ComfyUI (works on stylised mannequins if proportions are human; fails on cones/capsules) [L]; (5) mixed depth + pose: VACE takes one control video, so either composite pose lines over depth (works in practice, [L]) or run separate nodes with per-map strengths (fal's ComfyUI-fal-API Wan 2.2 VACE node exposes pose/depth/canny with per-map strength [M]).

### 3.7 Camera export (JSON) for camera-control models or QA

```python
# export_camera.py [T]
import bpy, json, sys
sc, cam = bpy.context.scene, bpy.context.scene.camera
W,H = sc.render.resolution_x, sc.render.resolution_y
d = cam.data; sw = d.sensor_width; f_mm = d.lens
fx = f_mm / sw * W; fy = fx; cx, cy = W/2, H/2          # assumes sensor_fit AUTO + landscape
frames=[]
for f in range(sc.frame_start, sc.frame_end+1):
    sc.frame_set(f)
    c2w = cam.matrix_world.copy()                        # Blender cam looks down -Z, up +Y
    # convert to OpenCV convention (x right, y down, z forward): flip Y and Z
    import mathutils
    flip = mathutils.Matrix(((1,0,0,0),(0,-1,0,0),(0,0,-1,0),(0,0,0,1)))
    c2w_cv = c2w @ flip
    w2c = c2w_cv.inverted()
    frames.append({"frame":f, "w2c":[list(r) for r in w2c], "c2w":[list(r) for r in c2w_cv]})
json.dump({"W":W,"H":H,"K":[[fx,0,cx],[0,fy,cy],[0,0,1]], "frames":frames}, open(sys.argv[-1],"w"))
```
Consumers: Uni3C / ReCamMaster expect their own extrinsic conventions and relative-to-first-frame normalisation (RealEstate10K-style rows) [L - read each README]. Also reuse for QA (section 7) and to convert to fSpy-style matching.

### 3.8 Framing audit (previz hygiene learned from Claude+Higgsfield demo) [M]
Before rendering, numerically check every frame: projected head/feet inside frame (`world_to_camera_view` 0..1 with safe margin), camera-to-subject distance >= 1.0 m, no occluded subject. The demo's audits caught a head clipped twice and a camera path 0.56 m from the character, and treated *rendered* frames (not viewport) as ground truth. Use a Track-To constraint on an aim empty to keep the hero framed. Idempotent rebuild scripts (delete-and-recreate by name) make retries safe.

### 3.9 Complete export driver (agent calls one command)
```
blender -b shot.blend -P render_depth.py   -- out/depth 0.5 30
blender -b shot.blend -P render_clay.py    -- out/clay
blender -b shot.blend -P export_openpose.py -- out/pose Armature
blender -b shot.blend -P export_camera.py  -- out/cam.json
# first frame, beauty, 64+ samples (or EEVEE), plus a clay still for the image-edit step
ffmpeg -framerate 16 -i out/depth/depth_%04d.png -c:v libx264 -crf 12 -pix_fmt yuv420p out/depth.mp4
```
Blender is cheap: 81 depth frames ~6 s on a cloud CPU [M]. Agents without a GPU can do the whole Blender side on CPU.

---

## 4. ComfyUI / API recipes

### 4.1 Model landscape for control (Dec 2026)

| Model | Control types | Native | Notes |
|---|---|---|---|
| Wan 2.1 VACE (1.3B / 14B) | depth, pose, canny, scribble, flow, layout, masks, reference, first/last frame, inpaint/outpaint/extend | 480p (1.3B), 720p (14B); 16 fps; 81 fr | One unified control video + reference images + masks; `WanVaceToVideo` node [H] |
| Wan 2.2 VACE Fun A14B | depth/pose/inpaint/outpaint variants; ref images; first/last frame | up to 720p, 17-241 fr | fal endpoints per task [H] |
| Wan 2.2 Fun Control (A14B) | pose/depth/canny control video | 16 fps | ComfyUI template: Workflow -> Browse Templates -> Video; fp8 high+low-noise models; fal `fal-ai/wan-fun-control`, $0.10 per video second [H] |
| Wan 2.2 Animate | motion/identity transfer; Move / Mix | 77-frame context windows chained 77+76 (verified to 4 windows = 305 fr by one author) [M] | Silhouette-matched ref outfit works best [M] |
| LTX-2 / LTX-2.3 IC-LoRA (Lightricks) | depth, pose, canny, union | 19B; run one IC-LoRA mode at a time (VRAM) [M]; strength 1.0 start | docs.ltx.video IC-LoRA guide; depth control is explicitly pitched for "3D scene depth renders -> photoreal" |
| Kling 3.0 Motion Control | reference motion video + image | 3-30 s | via fal/Replicate/Comfy node `KlingMotionControl` [H] |
| Seedance 2.0/2.5 | reference video (@video1), reference images, first/last frames | 720p-1080p, up to ~15-30 s | Best reported fidelity-to-blockout in commercial; used in The Beacon and Scenario tests [M] |
| ReCamMaster / Uni3C | camera trajectory | Wan-based | Research code; hard to operate [M] |
| HunyuanVideo / CogVideoX control, AnimateDiff+ControlNet | depth/canny/pose | legacy | Largely superseded; use only if already set up [M] |

### 4.2 Recipe A - Wan VACE depth restyle (local ComfyUI) [M, assembled from DEV.to + ComfyUI docs + 3dart.it]
1. Inputs: `depth.mp4` (or PNG sequence), `first_frame_styled.png` (reference), prompt describing **look only** (camera/layout come from depth).
2. Nodes (core ComfyUI): `UNETLoader` (Wan 2.1 VACE 14B or 1.3B; or Wan2.2 VACE/Fun fp8), `CLIPLoader` (umt5_xxl), `VAELoader` (wan_2.1_vae), `LoadVideo`/`VHS_LoadVideo` -> `GetVideoComponents`, `LoadImage` (reference), `CLIPTextEncode` x2, `WanVaceToVideo` (width 832, height 480, length 81, batch 1, `strength` 1.0 default; lower e.g. 0.6-0.8 to loosen structure; inputs `control_video`, `reference_image`), `KSampler` (euler or uni_pc; steps 20-30 normal, 4-8 with LightX2V/CausVid lightning LoRA; cfg 5-6 normal, 1.0 with lightning; shift ~5 via `ModelSamplingSD3`; `fal` default sampler unipc steps 30 cfg 5 shift 5 [H]), `TrimVideoLatent` (needed after VACE when reference image is prepended - drop the first latent frames), `VAEDecode`, `SaveVideo`.
3. Dimensions divisible by 16 (docs error otherwise) [H]. If OOM: reduce width/height/length first [H].
4. Hardware: Wan VACE 1.3B runs on 6 GB VRAM laptops (blender-wan-6gb project) [M]; 14B fp8 comfortable on 24 GB; the Flick guide says ~16 GB for image work, ~24 GB or cloud GPU for Wan video [M]. LTX-2 19B: 24 GB+ preferred [L].
5. Long shots: TiledWan custom nodes, VACE extend (feed last N frames as first-frame control + remaining grey frames with mask), or Wan Animate windowing; check seams at boundaries [M/L].

Parameter effects [M/L]: `strength` of control up -> geometry sticks, textures get flatter/CG; down -> hallucinated layout drift. `denoise` = 1.0 in V2V VACE (it re-generates from noise guided by control; true "denoise strength" exists only for the low-denoise "VACE inpaint/video2video from beauty" trick: feed beauty frames as `reference` and denoise 0.4-0.6 to retain colour/lighting but lose CG shading). `guidance_scale` 5 default; 3-4 for photoreal softness, 7+ for prompt adherence but artifacts. `shift` 5 (higher = more structure-first).

### 4.3 Recipe B - fal.ai API (agent-friendly, no GPU) [H for parameters]
Endpoint: `fal-ai/wan-22-vace-fun-a14b/depth` (also /pose, /inpainting, /outpainting variants exist per same family [M]); older `fal-ai/wan-vace-14b/depth` used by the Claude+Higgsfield demo [M].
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
Set `preprocess=False` when your input already IS a depth map (double-depth otherwise) [M, inference from param description]. Upload files with `fal_client.upload_file`. Cheap iteration loop: 480p/81 frames = $0.065; 720p = $0.13.
Other: `fal-ai/wan-fun-control` (`preprocess_type` depth/pose, `control_video_url`) [H]; Kling 3.0 Motion Control on fal/Replicate (`character_orientation` image|video) [H]; Replicate `kwaivgi/kling-v3-motion-control` [H]; Runway API `aleph2` (28 credits/s) [M]; ComfyUI-fal-API custom nodes let a local ComfyUI graph call fal [M].

### 4.4 Recipe C - Seedance 2.x "blockout as reference video" (Scenario's previs-to-picture) [M]
- Blender: flat, distinct colours (never grey), 1280x720, 24 fps, 15 s, 28 mm lens, camera verified numerically.
- Style frames: take previs frames at key moments, edit with GPT Image 2 / Nano Banana ("make photoreal, keep composition, lens and positions identical").
- Prompt skeleton (roles explicit): "@video1 is a previs: it controls timing, layout, camera and motion. IGNORE its CG appearance. @image1 defines the look of the first half, @image2 the look of the reveal. Colour key: yellow blobs = flowering gorse, red-white bands = lighthouse, ... Follow the framing of @video1, not of the images."
- Settings: 1080p, 16:9, 15 s, native audio off. Result: layout/camera fidelity scored 9-9.5/10 by an asset analyser across frames; depth maps of previs vs picture matched; artefacts: road texture swimming, wheel spokes warping, jittery guard rail, flicker lantern; 361 frames returned for 360 requested. 4,198 credits total, 2,042 for the Seedance pass.
- Mixar's Blockout app (Seedance 2.0 profile): sends MP4 + depth pass + stills at marks, "conservative" adherence = hold keyframe framing, "expressive" = loose anchors; reference budget 9 stills + 3 clips; 480p/720p output [M]. Open-source: wassermanproductions/blockout [L].
- Flick recipe: Blender clip as video reference + Nano-Banana-restyled first frame as start frame; prompt: "Reference the character's actions and camera language from @Video." [M]

### 4.5 Recipe D - Runway Aleph / Luma Modify / Kling O3 edit (zero GPU) [M/L]
Input: Blender beauty or clay mp4 (720p), prompt = target look + "keep camera motion and timing", optional reference image. Aleph v1: 5 s max, 15 credits/s; Aleph 2: 28 credits/s (56 min), longer clips reported (30 s/1080p from third parties, [L]). Luma Modify: strongest for wholesale restyle preserving timing; has adherence levels (flex/adhere/reimagine in Luma's UI [L]). Kling O3 Edit ~ $1.26/10 s on fal [L]. Use clay-with-soft-lighting inputs (they carry shading cues the model can reinterpret) and add person/costume description to the prompt. Expected failure: faces/hands melt in wide shots; CG-look residue; unrequested camera jitter.

### 4.6 Recipe E - Keyframe pipeline (style-critical shots)
1. Blender: render beauty + depth stills at shot start/mid/end (and any pose-change moments).
2. Image model: Nano Banana (Pro) / GPT Image 2 / Qwen Image Edit / Flux Kontext with the clay still + reference images (character sheet, location photo): "Keep camera position 100% unchanged." For local: SDXL/Flux + depth ControlNet at strength 0.6-0.8, end_percent 0.7-0.8, + IP-Adapter/character LoRA [M]. fSpy can align a Blender camera to an existing generated frame (reverse direction: generate first, match camera later) [M].
3. Video: first+last frame I2V (Veo 3.1, Kling, Seedance, Wan FLF/VACE first_frame_url/last_frame_url) with Blender clay clip as motion reference where supported; otherwise describe the camera move in text.
4. QA: compare mid-clip depth vs Blender depth.

### 4.7 Recipe F - AI texturing and assets into Blender (deterministic)
- **StableGen** (github.com/sakalond/StableGen): Blender add-on + ComfyUI server (local or remote). Workflow: place several cameras around the scene -> it renders depth/normal control maps from Blender -> ComfyUI diffusion generates per-view images (SDXL/Flux/Qwen Image 2.1) -> projects back onto all meshes with blending; v0.4.0 (Oct 2026) adds Masked Edit, SkinTokens auto-rigging, projection with depth/part boundary guard; Blender 4.2-4.5 or 5.1+ [M]. Thesis-origin project, version info inconsistent across sources - check release notes [L]. Remote ComfyUI works, so an agent can point it to a cloud GPU.
- **Dream Textures / AI Render / Pallaidium / ComfyUI-BlenderAI-node (AIGODLIKE)**: older SD-era bridges; AIGODLIKE node add-on embeds ComfyUI node graphs inside Blender [M]; AI Render does img2img on the render with ControlNet [L, 2023-24 vintage]. Pallaidium (Blender VSE generative add-on) not re-verified [L].
- **Meshes:** GPT Image -> Hunyuan3D 3.1 Pro (textured mesh) -> Tripo Segmentation (33 parts, wheels rotate) [M]; Skybox generators (360 HDRI) rotated in Blender; PBR from Patina Material [M]. Reduce resolution if 2048 px material jobs fail (3 failed at 2048, reran at 1024) [M].
- Pipeline: generate textures at 2k-4k, bake to UV for hero assets (projection leaves seams/baked lighting), then normal Blender lighting + Cycles. Use this for **multi-shot continuity** of a set, then AI-restyle only if needed.

### 4.8 Gaussian splats (g)
Capture (phone video -> COLMAP/Nerfstudio/Postshot/Luma/Polycam) -> splat -> render camera path (viewer/Blender add-on) -> RGB+depth video -> VACE/Aleph restyle or direct use as plate. Works as "photoreal previz" of real locations. Not independently verified for this research [L]. Also: ReCamMaster/Uni3C reduce the need for splats when only camera change is needed.

### 4.9 Cloud GPU options for an agent without GPU
- **Blender side:** CPU-only (depth/clay in seconds; EEVEE needs GPU/software GL - Cycles 1 spp on CPU is the safe path) [M].
- **AI side:** fal.ai / Replicate (per-second billing, no ops), Runway/Luma/Kling APIs, Scenario, Higgsfield, RunComfy/ComfyUI Cloud (hosted ComfyUI with workflow import; RunComfy hosts a "Blender to ComfyUI AI Renderer 2.0" workflow [L]), RunPod/Vast/Modal for custom ComfyUI (24-48 GB cards for 14B/19B). Pin ComfyUI version + custom node commits per project [M].

---

## 5. How detailed must the blockout be?

| Element | AI respects | AI hallucinates / overrides |
|---|---|---|
| Camera path (parallax in depth) | Strongly (depth/ref-video) | Roll/FOV subtleties; speed ramps with text-only |
| Silhouette of hero | Strongly if proportion plausible | Face, hands, costume details (need reference/LoRA) |
| Scene scale/ground plane | Strongly | Horizon beyond FAR clip |
| Timing/blocking | Strongly with ref video; keyframes only loosely | Extra motion between sparse keyframes; robotic copying if every frame is pose-perfect (h3-studio idea: keep key poses, black out in-betweens - [L], GitHub 404'd on fetch) |
| Colour/ID | With colour key in prompt (Seedance) | Else colours ignored in depth-only methods |
| Texture/material | Not at all in depth; moderately in beauty V2V | CG shading can bleed into output: use clay/flat inputs |
| Fine props / text | Poorly | Text, small objects |
| Interactions (contact, hands) | Weak | Physics of contact; hand-object |
| Crowds | Low | Individuals merge |

Rules of thumb [M]: primitives + correct scale + ground + horizon + camera early; materials optional; "a human is a cone, a creature is an oval" worked for a 7-minute film but the hero's face needed character sheets; cartoon proxies produce cartoon results at low control strength. Textured vs untextured: for depth-only models texture is irrelevant (render depth), for V2V commercial models, provide *clay* (soft light) for photoreal targets, *flat colours* for semantic mapping, and *toon-ish textured beauty* if you want the model to keep the palette for stylised looks. Strength: if the output copies the blockout's low-poly/CG look -> lower control strength (VACE `strength` 0.6-0.8) or use depth instead of beauty, or upgrade the model (2.0 -> 2.5 changed 4/10 to 8/10 photorealism on identical input [M]).

---

## 6. Consistency across multiple shots

- **Style/character anchor:** one canonical reference sheet (front/side/3-4, neutral lighting, clean background - leftover smoke/debris in references carries into video [M]) passed as `ref_image_urls` / @image in every shot. Generate shot-specific first frames *from the sheet* with an image-edit model so identity is re-injected each shot.
- **Same seed** only helps for identical control-video structure; across shots it gives similar noise textures/grain (cheap win), not identity [L].
- **LoRAs:** train Wan/Flux character LoRA (15-30 images, via fal/Replicate trainers) for lead characters; apply in ComfyUI VACE graph at 0.7-1.0 [M/L].
- **Chaining:** extend previous clip so location, rain, faces stay consistent at cuts (The Beacon) [M]; use last frame of shot N as first frame reference of shot N+1 when cutting continuous action.
- **Same Blender world:** keep one master .blend, same lens set, same NEAR/FAR conventions, shot cameras as markers - the agent reuses the same props so layout is consistent between shots.
- **World bible:** text block (palette, time of day, lens, grain) prepended to every prompt [M].
- **Post:** colour-match each shot to a hero shot (ffmpeg/`colour-science`, OpenCV histogram matching in Lab; DaVinci node match), add shared film grain after upscaling; remove generation artefacts (grid patterns on wet ground) *before* upscaling because Topaz sharpens them [M]; upscale with SeedVR2/Topaz; verify faces/lettering since upscalers invent detail [M].

---

## 7. QA - verifying the AI output followed the layout, and detecting flicker

All [T] unless noted; the Scenario test already used "depth maps compared between previs and picture" and an analyser score [M].

1. **Frame/duration check:** `ffprobe` frame count, fps, resolution vs requested (Seedance returned N+1 frames; drop/trim to exact length).
2. **Depth similarity:** run Depth Anything V2 (or MiDaS) on every Nth AI frame; normalise both depth maps per frame (rank/affine-invariant alignment: least squares scale+shift) and compute Pearson/SSIM against Blender depth; flag frames < ~0.85 (empirical threshold [L]). Also compare *silhouette IoU*: segment hero (SAM2 / colour mask in the clay) vs generated segmentation.
3. **Layout (object bboxes):** project hero keypoints/bbox from Blender (`world_to_camera_view`) and detect hero in the AI frame (YOLO/GroundingDINO); IoU per frame; max drift pixels.
4. **Motion fidelity:** optical flow (RAFT/Farneback) between consecutive frames for both videos; compare mean flow vector direction/magnitude per grid cell (cosine similarity) -> low score = camera/subject motion not followed. Time-lag: cross-correlate global flow magnitude to detect the 1-frame drift seen in Seedance [M].
5. **Pose fidelity (if pose control):** run DWPose on AI output; compute PCK against Blender keypoints.
6. **Flicker/temporal consistency:** warp frame t to t+1 using RAFT flow, compute warp error (mean abs luminance diff after occlusion mask); spike detection with z-score over time; or frame-to-frame luminance/saturation variance after removing trend; LPIPS between consecutive warped frames; track global brightness mean per frame (flicker = high-frequency oscillation, FFT energy > threshold). Common artefacts to check manually on 3 sampled frames: texture swimming, warping spokes/thin parts, grid artefacts, face melt (face detector confidence drop), flicker in emissive lights [M].
7. **Seams:** compare frames at window boundaries (77/153/229 for Animate, 81 for VACE chains) for colour jumps (>5 delta E) and pose pops.
8. **Identity:** face embedding (InsightFace/ArcFace) cosine to reference across shots; threshold ~0.5 (empirical) [L].
9. **Visual review:** contact sheet (ffmpeg `tile=6x4`) of AI frames vs depth/clay side by side; the agent views 6-8 frames.
10. **Gate:** fail fast -> change one knob (control strength, reference image, prompt role text, model) -> retry at 480p.

Common failure -> fix table:
| Symptom | Fix |
|---|---|
| Output copies CG/low-poly look | Use depth not beauty; lower control strength; clay input; newer model; prompt "ignore CG appearance" |
| Subject drifts/moves differently | Add pose control; shorten shot; ref video + first frame; raise control strength |
| Camera ignores path | Ensure parallax visible in depth (near objects), render NEAR/FAR tighter; use reference-video model |
| Robotic motion | Fewer keyframes, slower ease, smoother curves; or key poses with gaps (h3-studio idea [L]) |
| Hero face wrong/cartoonish | Better reference/character LoRA; check profile views early |
| Flicker in thin parts | Render control at 2x; blur depth slightly (gauss 1 px); raise steps; deflicker (post) |
| Object colours ignored | Put colour key in prompt; lower detail |
| OOM | Lower res/length; 1.3B; fp8; tiled |

---

## 8. Case studies (2025-2026, self-reported unless noted)

1. **Claude + Higgsfield Bridge MCP + Blender (az9713 repo)** [M]: 30-second previz built by prompting Claude via ~170 typed tools + `bl_execute`; corridor, box person, camera follows 4 m behind; textured v2 with five-beat camera move; depth guides exported per frame -> `fal-ai/wan-vace-14b/depth` -> ninja shot. Costs ~$4 (six $0.20 tests + $2.40 full + $0.40 face splice). Worked: numeric audits, rendered frames as truth, "geometry is the prompt". Failed/needed fixes: head clipped out of frame (twice), path 0.56 m from character, viewport stale vs data, Blender 5.2 API change; proxy had to become humanoid-with-katana before output read as ninja. Closest existing analogue to our studio.
2. **Scenario "Previs to Picture" (cliff road, car)** [M]: colour-coded Blender previs (Python-built) -> GPT Image 2 style frames -> Seedance 2.5 V2V (@video1 + 2 images). Layout 9-9.5/10; depth matches; 2.0 vs 2.5 = 4/10 vs 8/10 photorealism; artefacts remained; 4,198 credits total; audio built from camera distance.
3. **"The Beacon" (Alexander Erokhin; 7-minute film, 7 days, $300-400 own money)** [M]: 53 Blender blockouts (human = cone), Claude wrote assembly scripts and rough edit, Seedream 5.0 Pro character sheets, Seedance 2.5 720p generation from blockout + character sheets + location + short action/emotion prompt; extend-previous-clip for continuity; Seedance native audio; Topaz 4K upscale in Higgsfield. Problems: grid artefact on wet ground sharpened by upscaler; cartoon hero; clean references needed. Lesson: control shots with blockouts rather than text prompts.
4. **Reddit noir short (3D clay blockout + Seedance 2)** [L] and community repo cheercheung/Awesome-Blender-Seedance-Workflow-Usecases (25 workflows) [L].
5. **Render Saga / 3dart.it Wan series** [M]: previs in Blender/C4D/Unreal -> Wan 2.2 Fun Control depth -> Wan-Alpha FX elements -> SeedVR2 upscale -> grade; per-shot template `[shot id] [subject+action], [camera move], [lighting], [style], control: depth, length 81, 1280x720`; archive workflow JSON, seed, models, freeze ComfyUI version.
6. **Flick in-house pipeline** [L]: Blender clip + Nano Banana first frame -> Seedance/Kling O3 omni reference; fSpy for camera matching.
7. Industry names listed in the brief (Corridor Digital, Paul Trillo, Asteria, Promise, Wonder, Kaiber): I did **not** verify specific 2025-2026 Blender-to-AI workflows from these within this research [L]; treat as unconfirmed. Corridor's known work is live-action green-screen + SD/AnimateDiff restyle (2023) and later reference-based tooling - not re-verified here.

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
12. Re-verify model names/prices/limits at run time (this field changes monthly); treat all [L] items here as hypotheses to test.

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
- Comparison blogs (secondary, treat as [L]): https://www.dualview.ai/blog/ai-tools/ai-video-editing-models.html ; https://jutsustudio.com/blog/runway-aleph-alternatives/ ; https://ltx.io/blog/open-source-runway-aleph-alternatives (vendor)
- Blender-OpenPose: MPFB docs https://static.makehumancommunity.org/mpfb/docs/openpose.html ; toyxyz openpose_attach https://toyxyz.gumroad.com/l/ciojz ; https://rentry.org/poseblender ; https://gist.github.com/mili-inch/dca1578bdfd0f30bb6cb10468600dfaf
- Seedance blockout ecosystem: https://github.com/wassermanproductions/blockout ; https://github.com/cheercheung/Awesome-Blender-Seedance-Workflow-Usecases ; https://cheerselfai.com/en/usecase/blender-workflow
- RunComfy Blender-to-ComfyUI AI Renderer 2.0 - https://www.runcomfy.com/comfyui-workflows/blender-to-comfyui-ai-renderer-2-0-workflow-cinematic-video-output ; https://github.com/mcanozkulekci/blender-unreal-comfyui-workflows
- h3-studio issue 948 (AI-built 3D previs; fetch returned 404, claims only from search snippet) - https://github.com/inkseq/h3-studio/issues/948

Gaps (not verified): Blender camera -> Uni3C/ReCamMaster format; Gaussian-splat Blender pipelines; Corridor/Trillo/Asteria/Promise/Wonder workflows; Wan 2.5/2.6/3.0 open-control status; Luma Modify API parameters; all bpy code (compose-tested only by reading API, not executed).
