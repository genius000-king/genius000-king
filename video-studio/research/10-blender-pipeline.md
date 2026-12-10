# 10 — Professional 3D Scenes in Blender Driven by Code / AI Agents

Research date: December 2026. Target: Claude Code as director, driving Blender headlessly (`blender -b -P`, `pip install bpy`) and/or via Blender MCP, to produce real scenes (not cubes) and render stills / image sequences / conditioning passes for a video studio.

**Evidence tags (per `00-methodology/RESEARCH-METHOD.md` §2):** `[T·V2·bpy5.3.1]` = executed in this repo on bpy 5.3.1 (pip module, CPU); `[E2·Vn·2026-12]` = official docs/primary page seen this cycle; `[E1]` = peer-reviewed/arXiv; `[E5]` = vendor claim or single opinion; `[K·Vn]` = background knowledge, **unverified this cycle — probe before relying** (all `[K·V3]` items are 4.x→5.x API-drift risks and are written with runtime guards). Numeric render-time figures are engineering estimates `[E5·V3]`, not benchmarks.

## Key claims (decision-relevant, tagged per RESEARCH-METHOD §2)

| id | claim | value | tag | source |
|---|---|---|---|---|
| C-10-001 | Current Blender line, Dec 2026 | 5.0 (Nov 2025), 5.2 LTS (Jul 2026), 5.3 in dev; pip `bpy` 5.3.1 used here | `[T·V3·bpy5.3.1]` / `[E2·V3·2026-12]` | https://developer.blender.org/docs/release_notes/5.2/python_api/ |
| C-10-002 | pip `bpy` 5.0.0 targets CPython 3.11; old versions at download.blender.org/pypi/bpy | 3.11 (5.3.1 venv here = Python 3.13) | `[E2·V2·2026-12]` | https://pypi.org/project/bpy/ |
| C-10-003 | Engine id for EEVEE in 5.x | `BLENDER_EEVEE` (4.2-4.5: `BLENDER_EEVEE_NEXT`) | `[T·V2·bpy5.3.1]` | https://developer.blender.org/docs/release_notes/5.0/eevee/ |
| C-10-004 | EEVEE render without GL/EGL in container | process abort, exit 134 | `[T·V2·bpy5.3.1]` | local test (run13) |
| C-10-005 | Compositor GPU device default aborts headless w/o EGL; fix | `render.compositor_device='CPU'` | `[T·V2·bpy5.3.1]` | local test |
| C-10-006 | Cycles CPU+OIDN tiny-scene preview time | ~1.2 s at 320x180, 12 spp | `[T·V3·bpy5.3.1]` | local test |
| C-10-007 | Sky Texture types in 5.3.1 | SINGLE_SCATTERING, MULTIPLE_SCATTERING (default), PREETHAM, HOSEK_WILKIE; no NISHITA | `[T·V2·bpy5.3.1]` | local test |
| C-10-008 | Sky dust parameter rename | `dust_density` -> `aerosol_density` | `[T·V2·bpy5.3.1]` | local test |
| C-10-009 | AgX look names need prefix | `AgX - Punchy`, `AgX - Medium High Contrast` | `[T·V2·bpy5.3.1]` | local test |
| C-10-010 | Action API in 5.x | `action.fcurves` removed; use layers/strips/channelbags | `[E2·V2·2026-12]` + `[T]` | https://docs.blender.org/api/5.0/change_log.html |
| C-10-011 | Compositor API in 5.3 | `scene.node_tree` gone; `compositing_node_group` (deprecated for 6.0); no `CompositorNodeComposite` | `[T·V2·bpy5.3.1]` | local test |
| C-10-012 | GN modifier input access in 5.3 | `mod.properties.inputs[id]=v`; `mod[id]` fails | `[T·V2·bpy5.3.1]` | local test; https://developer.blender.org/docs/release_notes/5.2/python_api/ |
| C-10-013 | Collection passed via GN modifier input + populated collection | depsgraph eval hang (bug/limitation) | `[T·V3·bpy5.3.1]` | local test (run9/12) |
| C-10-014 | Cycles 5.0 volume algorithm | null-scattering, unbiased, default | `[E2·V2·2026-12]` | https://developer.blender.org/docs/release_notes/5.0/cycles/ |
| C-10-015 | 5.2 LTS headline features | node-based physics, online asset libraries, EEVEE raytracing overhaul | `[E2·V3·2026-12]` | https://digitalproduction.com/2026/07/21/blender-5-2-lts-lands-with-node-physics/ |
| C-10-016 | Poly Haven assets licence & API credit | CC0; "Powered by Poly Haven" asked for live-API products | `[E2·V2·2026-12]` | https://github.com/Poly-Haven/Public-API |
| C-10-017 | Poly Haven API host/spec | api.polyhaven.com; `/assets`, `/files/{id}`, swagger.json | `[E2·V2·2026-12]` | https://api.polyhaven.com/api-docs/swagger.json |
| C-10-018 | blender-mcp integrations | Poly Haven, Sketchfab, Hyper3D Rodin, Hunyuan3D; needs running Blender + add-on | `[E2·V3·2026-12]` | https://github.com/ahujasid/blender-mcp |
| C-10-019 | Principled 4.x+ socket names | `Subsurface Weight`, `Specular IOR Level`, `Coat Weight`, `Sheen Weight`, `Transmission Weight`, `Emission Color` | `[T·V2·bpy5.3.1]` (pbr_material/wear build OK) + `[K]` for full list | https://docs.blender.org/manual/en/latest/render/shader_nodes/shader/principled.html |
| C-10-020 | Hunyuan3D vs TRELLIS shape accuracy (CAD image-to-mesh) | IoU 0.692 vs 0.202 (Easy split) | `[E1·V3·2026-12]` (narrow task) | https://arxiv.org/pdf/2605.01171 |
| C-10-021 | Meshy-6 "63.8% preferred" | vendor benchmark | `[E5·V3·2026-12]` | https://www.meshy.ai/compare |
| C-10-022 | Tripo 2.5 variants removal date in one catalog | Dec 1, 2026 | `[E5·V3·2026-12]` | https://help.scenario.com/en/articles/comparing-generative-3d-models/ |
| C-10-023 | Draco/MeshOpt glTF extensions in pip bpy 5.3.1 | libs missing -> compressed GLBs won't import | `[T·V3·bpy5.3.1]` | local test (exporter log) |
| C-10-024 | Sun lamp starting strength (golden hour/noon) | 3-6 W/m2 under AgX | `[E4·V2]` practitioner default | https://www.blenderguru.com |
| C-10-025 | Fog density ranges (haze 0.0005-0.002 ... dense 0.1-0.2 /m) | table in §6.4 | `[K·V2]` (engineering estimates, tune by eye) | n/a |
| C-10-026 | Handheld noise (rot strength 0.004-0.012 rad, period 20-40 f) | default, overridable | `[E5·V2]`; mechanism `[T]` (noise modifiers attach on 5.3.1) | n/a |
| C-10-027 | Dielectric albedo range / skin SSS values | 0.02-0.9; SSS 0.1-0.3 | `[K·V1]` | https://docs.blender.org/manual/en/latest/ |
| C-10-028 | Fab/Megascans & Mixamo have no official automation API | no public API | `[K·V3]` | https://www.mixamo.com |

---

## 1. TL;DR — Operating Rules

1. **Version reality (Dec 2026):** Blender 5.0 shipped Nov 2025; **5.2 LTS** shipped July 2026 (node-based physics, online asset libraries, EEVEE screen-space raytracing overhaul, Geometry Nodes modifier property access changed); 5.3 is in development. PyPI `bpy` 5.0.0 exists (CPython 3.11); older versions (4.2.x LTS, 4.5.x LTS) are at `download.blender.org/pypi/bpy/`. **Always start the session by printing `bpy.app.version_string` and probing capabilities**, never assume.
2. **Prefer the real `blender` binary (`blender -b -P script.py -- args`) over `pip install bpy`** for production: official build, GPU backends (OptiX/CUDA/HIP/Metal) and bundled add-ons (Rigify, ANT Landscape, Sapling were moved to Extensions in 4.2 — see §3.6) behave as documented. `pip bpy` is great for unit-testing helper functions and for notebooks; PyPI wheels may not cover every platform/version (5.0.0 listing showed Windows/macOS wheels; check Linux availability `[E2·V2·2026-12]`).
3. **The "no cubes" doctrine:** every scene is built from three layers: (a) **downloaded CC0 assets** (Poly Haven models/HDRIs/textures, ambientCG materials, Kenney kits, Sketchfab CC0/CC-BY, AI-generated meshes), (b) **procedural fill** (Geometry Nodes scatter, terrain displacement, lathe/bevel/subdiv-modeled hero props), (c) **imperfection** (roughness variation, edge wear, dirt, noise on camera, asymmetry). If a scene has fewer than ~40 distinct objects or any default-grey material, it is not done.
4. **Lighting makes 80% of realism.** HDRI or Nishita/Multiple-Scattering sky + one key (sun/area) + subtle volumetric haze + AgX view transform + a little filmic contrast. Never ship the default white-world.
5. **Always use physically plausible scale** (metres; door 2.0 m, human 1.7 m, table 0.75 m). Wrong scale ruins DOF, bevels, SSS, fog density and light falloff.
6. **Every smooth surface gets: Subdivision (or enough segments) + Bevel/Weighted Normal + smooth shading by angle.** In 4.1+ `mesh.use_auto_smooth` is gone — use `bpy.ops.object.shade_auto_smooth()` / "Smooth by Angle" modifier `[K·V2]`.
7. **Verify by looking.** After each build stage: render 3 low-res (480p, 24–32 samples, denoised) previews from different cameras, make a contact sheet, inspect with vision, run the scene-stats checker (§9/§12), then iterate. Max 3 build→look→fix loops before final render.
8. **Final render path:** Cycles + OpenImageDenoise (OIDN) (GPU if available), AgX, 1080p/1440p, 128–512 samples with adaptive sampling, save lossless PNG sequence or multilayer EXR; ffmpeg to MP4. EEVEE is the fast path for previews, NPR/toon and bulk animation.
9. **Capture conditioning passes** (depth/mist, normal, object index/cryptomatte, line-art/Freestyle) from the same render when downstream AI video models need control signals. Multilayer EXR is the compatibility-safe way across 4.x/5.x (compositor API changed in 5.0).
10. **Never trust a network asset:** validate downloaded files (size, hash if provided, import succeeded, bounding box scale sane, textures resolved), cache by id in a local library directory, and record license + attribution per asset in a manifest (§5.4).
11. **Blender MCP is a convenience layer; pure bpy scripts are the engine.** For autonomous production, use scripts/`blender -b` for determinism, reproducibility (git-trackable `.py`), parallel render farms and no GUI dependency; use MCP when you need an interactive, long-lived scene with a human watching (§14).
12. **Idempotent scripts:** each stage script begins by loading the previous `.blend` (or builds from a clean `factory_settings`), writes `.blend` checkpoints (`stage_01_layout.blend`, `stage_02_lighting.blend`...), and never relies on UI context (`bpy.context.area`, selected objects) — use data API + `context.temp_override` when operators demand context.

---

## 2. Headless Blender Setup

### 2.1 Invocation patterns `[K·V2]`

```bash
# Run a script, no UI. Everything after "--" goes to the script (sys.argv).
blender -b --factory-startup -P build_scene.py -- --out /work/scene.blend --seed 7

# Render a still from an existing .blend, override engine & output
blender -b scene.blend -E CYCLES -o /work/out/frame_#### -F PNG -f 1

# Render an animation range
blender -b scene.blend -E CYCLES -o /work/out/frame_#### -F PNG -s 1 -e 240 -a

# Enable GPU for Cycles from CLI (backend: CUDA, OPTIX, HIP, ONEAPI, METAL)
blender -b scene.blend -E CYCLES -o //out/f_#### -a -- --cycles-device OPTIX

# Python console one-liner for probing
blender -b --python-expr "import bpy; print(bpy.app.version_string, bpy.app.build_options.openimagedenoise)"
```

Notes:
- `--factory-startup` avoids user prefs/startup file surprises (important for reproducibility).
- Argument order matters: scene file first, then render-affecting flags (`-E`, `-o`, `-F`, `-s`, `-e`), then `-a` / `-f` last.
- Use `-t N` to set CPU threads; in containers with CPU quotas set it to the quota, not host cores.
- `-noaudio` avoids audio init failures in containers.
- Parse script args: `argv = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []`.

### 2.2 `pip install bpy` `[E2·V2·2026-12]`

- `pip install bpy` installs Blender-as-a-Python-module; each Blender release supports exactly one CPython version (5.0 → 3.11). PyPI keeps only versions inside the LTS window; others live at `https://download.blender.org/pypi/bpy/`.
- The docs state it is equivalent to running a script in background mode (`-b`) with some differences (no UI, no startup file load unless you call `bpy.ops.wm.read_factory_settings(use_empty=True)`).
- Gotchas: you must call `bpy.ops.wm.read_factory_settings(use_empty=True)` for a clean scene; add-ons from Extensions are not auto-installed; large wheel (~300–400 MB); GPU support depends on wheel build (a community `bpy-optix` package exists; treat as unofficial).
- Use `pip bpy` for: fast unit tests of helpers, notebooks, agent sandboxes where you cannot install a Blender tarball. Use the tarball for production renders.

```python
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
print(bpy.app.version_string)
```

### 2.3 Containers: GPU vs CPU

| Scenario | Works? | Notes |
|---|---|---|
| Cycles CPU in Docker | Yes, always | Safe default. Use all cores. OIDN denoiser works on CPU. |
| Cycles OptiX/CUDA in Docker | Yes with NVIDIA Container Toolkit (`--gpus all`, `NVIDIA_DRIVER_CAPABILITIES=compute,utility`) | OptiX needs driver ≥ ~535 and `utility` capability; fall back to CUDA. Typically 5–20× faster than a many-core CPU for the same samples. |
| Cycles HIP (AMD), oneAPI (Intel), Metal | Possible | Out of scope for most cloud; code below handles generically. |
| EEVEE in headless container | **Hard-crashes without GL** `[T·V2·bpy5.3.1]`: in this GPU-less container `render.engine='BLENDER_EEVEE'` + `bpy.ops.render.render` aborts the process (exit 134, "Couldn't open libEGL.so.1", Vulkan init fails). Otherwise fragile: | EEVEE needs an OpenGL (or Vulkan in newer builds) context. Without GPU: Mesa llvmpipe via EGL/Xvfb (`xvfb-run -a blender -b ...`) works but is slow and sometimes crashes with raytracing/volumetrics. With NVIDIA GPU + EGL it works well. Probe early: render a 64×64 EEVEE frame; if it fails, use Cycles. |
| Workbench engine | Same GL requirement as EEVEE | Cheap depth/line-art style previews. |

Practical advice for a cloud agent with **no GPU** (like this research container): use **Cycles CPU** with low samples + OIDN for previews (e.g. 640×360, 16–32 samples ≈ 5–30 s for a medium scene on 4–8 cores), and render finals on a GPU worker if the pipeline has one.

### 2.4 Enable GPU in Cycles (robust across 4.x/5.x)

```python
import bpy

def enable_cycles_gpu(prefer=("OPTIX", "CUDA", "HIP", "ONEAPI", "METAL")):
    """Returns the backend enabled, or None -> CPU."""
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for backend in prefer:
        try:
            prefs.compute_device_type = backend
        except TypeError:
            continue  # backend not available in this build
        try:
            prefs.refresh_devices()            # 4.x/5.x
        except AttributeError:
            prefs.get_devices()
        gpus = [d for d in prefs.devices if d.type == backend]
        if gpus:
            for d in prefs.devices:
                d.use = (d.type == backend)    # GPUs on, CPU off (set True for hybrid)
            bpy.context.scene.cycles.device = "GPU"
            return backend
    bpy.context.scene.cycles.device = "CPU"
    return None
```

### 2.5 Render settings: preview vs final

Cycles (property paths `[K·V2]`):

| Setting | Preview (agent check) | Final 1080p | Hero/stills |
|---|---|---|---|
| Resolution | 640×360 (100% × 0.5 of 720p) | 1920×1080 | 3840×2160 |
| `cycles.samples` | 24–48 | 128–256 | 512–1024 |
| `cycles.use_adaptive_sampling` / `adaptive_threshold` | True / 0.05 | True / 0.01 | True / 0.005 |
| `cycles.use_denoising` / `denoiser` | True / `OPENIMAGEDENOISE` | same | same |
| `cycles.denoising_input_passes` | `RGB_ALBEDO_NORMAL` | same | same |
| `cycles.denoising_use_gpu` | True if GPU | True | True |
| Light paths `max_bounces` | 6 | 8–12 | 12 |
| `diffuse_bounces`/`glossy_bounces`/`transmission_bounces`/`volume_bounces` | 2/3/4/0–1 | 3/4/8/2 | 4/6/12/4 |
| `transparent_max_bounces` | 8 | 16 | 16 |
| `sample_clamp_indirect` | 10 | 10 | 5–10 (fireflies) |
| `sample_clamp_direct` | 0 | 0 | 0 |
| `caustics_reflective` / `caustics_refractive` | False | False | False (unless needed) |
| `use_light_tree` | True (4.x+ default) | True | True |
| Motion blur `render.use_motion_blur` | False | True for animation (shutter 0.5) | True |
| Film transparent | per need | per need | per need |
| Persistent data (`render.use_persistent_data`) | True for animation | True | — |
| Tile size | auto (4.x+ ignores) | | |

EEVEE (4.2+ "EEVEE Next"; engine id `BLENDER_EEVEE_NEXT` in 4.2–4.5, **`BLENDER_EEVEE` in 5.0+** `[E2·V2·2026-12]`):

| Setting | Preview | Final |
|---|---|---|
| `scene.eevee.taa_render_samples` | 16–32 | 64–128 |
| `scene.eevee.use_raytracing` | False | True (reflections/GI, costs time; 5.2 revamped) |
| `scene.eevee.ray_tracing_method` | `SCREEN` | `SCREEN` (or `PROBE`) |
| `scene.eevee.use_shadows` | True | True |
| `scene.eevee.shadow_ray_count` / `shadow_step_count` | 1/6 | 2/8 |
| `scene.eevee.volumetric_tile_size` | '4' | '2' |
| `scene.eevee.use_volumetric_shadows` | False | True |
| Light probes | add 1 Volume probe (irradiance) + sphere probe for interiors, bake via `bpy.ops.object.lightprobe_cache_bake` (needs context) |

Engine selection helper that survives renames:

```python
def set_engine(scene, want="CYCLES"):
    items = {i.identifier for i in scene.render.bl_rna.properties["engine"].enum_items}
    if want == "CYCLES":
        scene.render.engine = "CYCLES"
    else:  # EEVEE across 4.2 .. 5.x
        scene.render.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in items else "BLENDER_EEVEE_NEXT"
```

### 2.6 Color management

- View transform options (4.2+): `Standard`, `Khronos PBR Neutral` (good for product/albedo-faithful), `AgX` (default since 4.0; handles bright emissives/sun without clipping), `Filmic` (legacy), `ACES` only with OCIO config, `Raw`.
- Recommended: **AgX** with look `None` or a punchy look; looks are named `AgX - Punchy`, `AgX - Medium High Contrast`, etc. (prefix required) `[T·V2·bpy5.3.1]`; `bl_rna...enum_items` is NOT enumerable for these dynamic enums in 5.3 — assign and catch `TypeError`.
- Exposure: leave 0 and expose via lights/world strength; use ±1 `view_settings.exposure` only for time-of-day shifts. `gamma` 1.0.
- Display device `sRGB`; for HDR output formats use EXR (linear).
- Textures: colour maps `Color Space = sRGB`; roughness/metal/normal/AO/displacement `Non-Color`. Single biggest PBR bug.

```python
def set_color_management(scene, view="AgX", look=None, exposure=0.0):
    """look: e.g. "Punchy" -> tries "AgX - Punchy" then "Punchy". NB: bl_rna enum_items is empty/static
    for view_transform/look (dynamic enums) in 5.3 - do NOT enumerate it; assign and catch TypeError."""
    vs = scene.view_settings
    vs.view_transform = view
    if look:
        for cand in (f"{view} - {look}", look):
            try: vs.look = cand; break
            except TypeError: continue
    vs.exposure = exposure
    vs.gamma = 1.0
    scene.display_settings.display_device = "sRGB"
```

### 2.7 Output → video

```bash
# PNG sequence -> H.264 (yuv420p for compatibility), 24 fps
ffmpeg -y -framerate 24 -i out/frame_%04d.png -c:v libx264 -pix_fmt yuv420p -crf 16 -preset slow out.mp4
# 9:16 vertical: render 1080x1920 directly (don't crop landscape).
# ProRes 4444 for post: -c:v prores_ks -profile:v 4444 -pix_fmt yuva444p10le
```

Blender can encode itself (`render.image_settings.file_format='FFMPEG'`, `render.ffmpeg.format='MPEG4'`, `codec='H264'`), but **PNG/EXR sequences are safer** (resume after crash, re-encode freely). Note 5.x video-output API tweaks possible `[K·V3]`.

---

### 2.8 Headless gotchas found by running code on bpy 5.3.1 (GPU-less container) `[T·V2·bpy5.3.1]`

1. **Cycles must be enabled for the pip module:** `addon_utils.enable("cycles")` before touching `scene.cycles` (not needed for the `blender` binary).
2. **EEVEE aborts the interpreter** (SIGABRT, exit 134) when no EGL/GL: plan for Cycles CPU as the only guaranteed engine; probe EEVEE in a *subprocess*, never in the main agent process.
3. **The 5.x compositor defaults to GPU execution** and also aborts without EGL; set `scene.render.compositor_device = 'CPU'` whenever a compositing node group is present.
4. **Compositor API in 5.3:** `scene.node_tree` is gone; use `scene.compositing_node_group` (deprecated, "expected to be removed in 6.0"); `CompositorNodeComposite` no longer exists — terminate with `NodeGroupOutput` + interface socket `Image`.
5. **Sky Texture:** `NISHITA` removed (enum = `SINGLE_SCATTERING, MULTIPLE_SCATTERING, PREETHAM, HOSEK_WILKIE`); `dust_density` -> `aerosol_density`.
6. **Dynamic enums** (`view_settings.look`, `view_transform`) report only `NONE` via `bl_rna` — assign directly (`"AgX - Punchy"`).
7. **Geometry Nodes modifier inputs:** `mod[identifier]` raises "doesn't support IDProperties"; use `mod.properties.inputs[identifier] = value`. **Passing a populated Collection through a modifier input hung depsgraph evaluation** (reproducible, 5.3.1 pip) — bake the collection into the Collection Info node (`inputs["Collection"].default_value = coll`), one group per scatter job.
8. `bmesh.ops.spin` has no `use_merge/merge_dist`; weld with `remove_doubles`. `mathutils.noise` has no `types`; `noise.fractal(pos, H, lacunarity, octaves)`. `ParticleSettings` has no `seed` (use `particle_system.seed`).
9. Random Value node has one `Min`/`Max` socket **per data_type** — `inputs["Max"]` hits a disabled one; select the enabled socket (`_sock()` in §4.7).
10. Render time sanity (this container, CPU, 320x180, 12 spp, tiny scene, OIDN on): ~1.2 s `[T]`.
11. Tested helper library of the repo: `video-studio/tools/blender/studio_bpy.py` (verified on 5.3.1) — prefer importing it for sky/lights/materials/camera; this file's §12 code is the portable superset.

## 3. Asset Acquisition

### 3.1 Decision order for any object the scene needs

1. **Poly Haven** model (CC0, PBR, clean, high quality; ~hundreds of models; best for props/nature/furniture).
2. **Kenney / quaternius / other CC0 kits** (stylised, low-poly; good for games-look, not realism).
3. **Sketchfab** downloadable CC0/CC-BY (huge catalogue; needs API token; quality varies; check poly count and licence).
4. **BlenderKit** (large; add-on/API with account; licence mix; free tier limited).
5. **Procedural/hand-modelled** (§4) — for hero props that need specific shape, or when nothing fits.
6. **AI-generated** (Hunyuan3D/TRELLIS/Meshy/Tripo/Rodin) for distinctive one-offs viewed at medium distance.

### 3.2 Poly Haven API `[E2·V2·2026-12]` endpoints; response shapes `[K·V2]`

- Base: `https://api.polyhaven.com`. OpenAPI: `/api-docs/swagger.json`. Docs & ToS: `github.com/Poly-Haven/Public-API`.
- Requirements: send a descriptive `User-Agent` header; bulk scraping is discouraged; **assets are CC0 (no attribution required)**, but if you build a product on the live API the Public-API terms ask for a small "Powered by Poly Haven" credit and recommend supporting them on Patreon.
- Endpoints: `GET /assets?t=hdris|textures|models` (dict id → metadata incl. categories, tags), `GET /info/{id}`, `GET /files/{id}` (tree: for HDRIs `hdri[res]["hdr"|"exr"]`; for textures `map_name[res][format]` with `url`, `md5`, `size`; for models `gltf[res]["gltf"]` with `include` dict of dependent bin/textures, also `fbx`, `blend`), `GET /categories/{type}`, `GET /types`.
- Texture map names: `Diffuse` (or `diff`), `Rough`, `nor_gl`, `nor_dx`, `Displacement`, `AO`, `arm` (AO/Rough/Metal packed R/G/B), `Metal`, `Specular`(rare). Resolutions `1k,2k,4k,8k` (+ `16k` HDRIs); formats `jpg,png,exr`.
- Blender MCP's Poly Haven tools are a wrapper around exactly this.

```python
import os, json, urllib.request, hashlib, pathlib

UA = {"User-Agent": "video-studio-agent/1.0 (blender pipeline)"}
LIB = pathlib.Path(os.environ.get("ASSET_LIB", "/work/assetlib"))

def _get(url, as_json=True):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read()
    return json.loads(data) if as_json else data

def _download(url, dest, md5=None):
    dest = pathlib.Path(dest); dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and (md5 is None or hashlib.md5(dest.read_bytes()).hexdigest() == md5):
        return dest
    dest.write_bytes(_get(url, as_json=False))
    if md5 and hashlib.md5(dest.read_bytes()).hexdigest() != md5:
        raise IOError(f"md5 mismatch {dest}")
    return dest

def ph_search(kind="textures", category=None, q=None, limit=10):
    url = f"https://api.polyhaven.com/assets?t={kind}" + (f"&c={category}" if category else "")
    assets = _get(url)
    items = list(assets.items())
    if q:
        q = q.lower()
        items = [(k, v) for k, v in items if q in k.lower() or any(q in t.lower() for t in v.get("tags", []))]
    return [(k, v.get("name"), v.get("categories")) for k, v in items[:limit]]

def ph_hdri(asset_id, res="2k", fmt="hdr"):
    f = _get(f"https://api.polyhaven.com/files/{asset_id}")["hdri"][res][fmt]
    return _download(f["url"], LIB/"hdri"/f"{asset_id}_{res}.{fmt}", f.get("md5"))

def ph_texture(asset_id, res="2k", fmt="jpg"):
    files = _get(f"https://api.polyhaven.com/files/{asset_id}")
    out = {}
    for mp in ("Diffuse", "Rough", "nor_gl", "Displacement", "AO", "Metal", "arm"):
        if mp in files and res in files[mp] and fmt in files[mp][res]:
            f = files[mp][res][fmt]
            out[mp] = str(_download(f["url"], LIB/"tex"/asset_id/f"{asset_id}_{mp}_{res}.{fmt}", f.get("md5")))
    return out

def ph_model(asset_id, res="1k"):
    files = _get(f"https://api.polyhaven.com/files/{asset_id}")
    g = files["gltf"][res]["gltf"]
    base = LIB/"models"/asset_id
    main = _download(g["url"], base/f"{asset_id}.gltf", g.get("md5"))
    for rel, inc in g.get("include", {}).items():       # relative path -> {url, md5}
        _download(inc["url"], base/rel, inc.get("md5"))
    return main
```

### 3.3 ambientCG `[K·V2]`

- CC0. API v2: `https://ambientcg.com/api/v2/full_json?type=Material&q=wood&limit=10&include=downloadData` (also `type=HDRI|3DModel|Decal|Atlas`). Each asset: `assetId`, `downloadFolders.default.downloadFiletypeCategories.zip.downloads[]` with `attribute` such as `1K-JPG`, `2K-PNG`, `fullDownloadPath`.
- Direct pattern: `https://ambientcg.com/get?file=Bricks059_2K-JPG.zip`. Zip contains `{id}_{res}_Color.jpg`, `_NormalGL.jpg`, `_NormalDX.jpg`, `_Roughness.jpg`, `_Metalness.jpg`, `_AmbientOcclusion.jpg`, `_Displacement.jpg`, `_Opacity.jpg` (when relevant).
- Needs a User-Agent; be polite with rate.

```python
import zipfile, io
def acg_material(asset_id, res="2K", fmt="JPG"):
    dest = LIB/"acg"/asset_id
    if not dest.exists():
        blob = _get(f"https://ambientcg.com/get?file={asset_id}_{res}-{fmt}.zip", as_json=False)
        dest.mkdir(parents=True)
        zipfile.ZipFile(io.BytesIO(blob)).extractall(dest)
    pick = lambda suf: next((str(p) for p in dest.iterdir() if p.name.endswith(suf)), None)
    return {"Color": pick("_Color."+fmt.lower()), "Rough": pick("_Roughness."+fmt.lower()),
            "Metal": pick("_Metalness."+fmt.lower()), "nor_gl": pick("_NormalGL."+fmt.lower()),
            "Displacement": pick("_Displacement."+fmt.lower()), "AO": pick("_AmbientOcclusion."+fmt.lower()),
            "Opacity": pick("_Opacity."+fmt.lower())}
```

### 3.4 Sketchfab Download API `[K·V2]`

- Search: `GET https://api.sketchfab.com/v3/search?type=models&q=<q>&downloadable=true&archives_flavours=false&sort_by=-likeCount&license=cc0` (licence slugs: `cc0`, `by`, `by-sa`, `by-nd`, `by-nc`, `by-nc-sa`, `by-nc-nd`, `ed`, `st`).
- Download: `GET https://api.sketchfab.com/v3/models/{uid}/download` with header `Authorization: Token <API_TOKEN>` → JSON with `gltf.url` (temporary signed zip URL, expires in minutes), also `usdz`, `glb`. Download immediately.
- Licences: CC0/CC-BY allowed for commercial video with attribution for BY. **Reject** `by-nc*`, `by-nd` (if you modify), and "Standard"/store assets unless purchased.
- Quality check on import: face count (search result `faceCount`), `vertexCount`, `animated`.

```python
import zipfile
def sf_search(q, license="cc0", max_faces=150000, count=8, token=None):
    url = ("https://api.sketchfab.com/v3/search?type=models&downloadable=true&sort_by=-likeCount"
           f"&q={urllib.parse.quote(q)}&license={license}&count={count}")
    res = _get(url)["results"]
    return [(m["uid"], m["name"], m["faceCount"], m["license"]["slug"] if m.get("license") else None,
             m["user"]["username"]) for m in res if m.get("faceCount", 0) <= max_faces]

def sf_download(uid, token):
    req = urllib.request.Request(f"https://api.sketchfab.com/v3/models/{uid}/download",
                                 headers={**UA, "Authorization": f"Token {token}"})
    info = json.loads(urllib.request.urlopen(req, timeout=60).read())
    z = _get(info["gltf"]["url"], as_json=False)
    dest = LIB/"sketchfab"/uid; dest.mkdir(parents=True, exist_ok=True)
    zipfile.ZipFile(io.BytesIO(z)).extractall(dest)
    return next(dest.rglob("*.gltf"), None) or next(dest.rglob("*.glb"))
# (import urllib.parse at top)
```

### 3.5 Other sources

| Source | Access | Notes |
|---|---|---|
| **BlenderKit** | Add-on (Extensions) w/ account; REST API exists but ToS ties to add-on; free & full plan assets; licences Royalty Free or CC0 | Good materials/models/brushes/HDRIs. Automating headlessly is awkward (login). Blender MCP does not integrate it. Use only if user supplies account. |
| **Blender 5.2 online asset libraries** | Built into Blender (Preferences → Asset Libraries, online libraries) `[E2·V3·2026-12]` | Remote asset libs from Blender; UI-centric, scriptable via asset API (`bpy.ops.asset.*`) `[K·V3]` |
| **Kenney** | Direct zip downloads from kenney.nl/assets (CC0); no API | Stylised kits (city, nature, furniture, space, characters). Download list manually into a curated manifest. |
| **Quaternius** | Direct downloads, CC0 | Low-poly animated characters/animals, nature packs — useful rigged animated characters with CC0 licence. |
| **Fab (Quixel Megascans)** | Fab.com; login, per-asset licence; Megascans free for UE only unless licensed | **Not automatable/legal for Blender renders by default** — check Fab licence ("Standard" allows DCC use for many, but account-gated). Don't rely on it. |
| **Mixamo** | Adobe account; no official API; unofficial scripts use the web API with bearer token | See §8.2. Licence: free for personal/commercial use in projects (not for reselling the assets raw); ToS grey area on automation. |
| **Polyhaven models via Blender MCP** | `download_polyhaven_asset` | Same as §3.2. |
| **Smithsonian Open Access / NASA / Scan the World** | CC0 scans, heavy meshes | Need decimation. |
| **Texture sources** | Poly Haven, ambientCG (CC0), 3DTextures.me, cgbookcase (CC0) | |

### 3.6 Bundled generator add-ons (Blender 4.2+ Extensions)

As of 4.2, many former bundled add-ons (A.N.T. Landscape, Sapling Tree Gen, Add Curve Extra Objects, Add Mesh Extra Objects, Real Snow...) moved to the Extensions platform (extensions.blender.org); **Rigify, Node Wrangler, Import/Export FBX/glTF/USD** stayed bundled/core `[K·V2]`. Headless install: `blender -b --command extension install --enable ant_landscape` (needs network) `[K·V3]`. Because it is brittle, this doc recommends writing terrain and trees with **your own Geometry Nodes / bmesh code (§4)**, with Sapling/ANT as optional.

### 3.7 AI 3D generation

| Tool | How to run | Strengths | Weaknesses | Licence/cost notes |
|---|---|---|---|---|
| **Hunyuan3D (Tencent; 2.0/2.1/2.5 open weights; newer versions API/closed)** | Self-host (needs ≥ ~16–24 GB VRAM for shape+texture), Tencent Cloud API (Blender MCP supports it) | Strong geometry fidelity (a 2026 arXiv comparison found it far above TRELLIS on IoU for CAD-like shapes `[E1·V3·2026-12]`), PBR texture stage | Triangle soup topology, baked lighting sometimes; some versions deprecated in third-party catalogs (e.g. Hunyuan 3D 3.0 variants flagged deprecated in one catalog `[E2·V2·2026-12]`) | Open weights licence restricts some regions/large-scale commercial use — read the licence |
| **TRELLIS / TRELLIS.2 (Microsoft, open)** | Self-host, GPU 16–24 GB+ | Good with complex topologies and stylised characters `[E5·V3·2026-12]`, free | Needs GPU; texture baked, UVs from xatlas | MIT-style; check model licence |
| **Meshy (API)** | REST; image/text → 3D; has Remesh tool for polycount (separate step) `[E2·V2·2026-12]` | Good UX, auto-rig/animate add-ons, Blender plugin lists Poly Haven integration | Vendor benchmark claims (63.8% preference) are self-published — treat sceptically; clean topology only after Remesh | Paid credits |
| **Tripo (API)** | REST | Fast, "engine-ready" claims, rigging | Tripo 2.5 variants scheduled to be removed from at least one catalog on Dec 1, 2026 `[E2·V2·2026-12]` — pin to current model version | Paid |
| **Hyper3D Rodin (Deemos)** | API; free trial key in Blender MCP; fal.ai alternative | Good quads option, high detail | Rate limits on free key | Paid/trial |

Quality notes that matter for an agent:
- Outputs are usually **dense tri-meshes (50k–1M tris), baked albedo (sometimes with baked shadows), weak/none PBR maps** → fine for background/mid-ground hero props; not for macro close-ups with reflections.
- Fixes in code: (1) import GLB; (2) **Decimate** modifier (`ratio` 0.05–0.3, or `Planar` for hard-surface); (3) set shade smooth + Weighted Normal; (4) if material is baked vertex colours/albedo, route through Principled with roughness 0.5 constant + a roughness noise multiply; (5) normalise scale/origin (set origin to bottom-centre, scale to target height); (6) for animation/deformation use **Quad Remesh** (`bpy.ops.object.quadriflow_remesh(target_faces=8000)`) then re-project texture (bake) — expensive; skip unless rigging.
- Always **render a turntable thumbnail** of each generated asset and let vision approve before placing it.

### 3.8 Licensing table

| Source | Licence | Commercial video OK | Attribution | Redistribute raw asset |
|---|---|---|---|---|
| Poly Haven | CC0 | Yes | No (credit appreciated; "Powered by" if live-API product) | Yes |
| ambientCG | CC0 | Yes | No | Yes |
| Kenney | CC0 | Yes | No | Yes |
| Quaternius | CC0 | Yes | No | Yes |
| Sketchfab | per-asset (CC0 / CC-BY / CC-BY-SA / NC / ND / Standard) | CC0, BY, BY-SA yes (SA = share-alike of derivative assets); NC no | BY: required | Depends |
| BlenderKit | Royalty Free (custom) or CC0 | Yes (in renders) | No | No (don't resell raw) |
| Mixamo | Adobe free licence | Yes in projects | No | No |
| Fab / Megascans | Fab licence | Depends — check | Depends | No |
| AI-generated (Meshy/Tripo/Rodin) | Plan-dependent (free tiers may require attribution / disallow commercial) | Paid plans usually yes | Free tier yes | Plan-dependent |
| Hunyuan3D / TRELLIS (self-hosted) | Model licence | Mostly yes (read region/scale clauses) | No | — |

Keep `assets_manifest.json` with `{id, source, url, licence, author, attribution_required}` per used asset (code in §12).

---

## 4. Modeling From Code Beyond Primitives

### 4.1 The finishing stack (apply to every organic/rounded hard-surface object)

1. Model with enough edge loops, or use `bmesh` helpers.
2. `Bevel` modifier: `width=0.002–0.01` m, `segments=2–3`, `limit_method='ANGLE'` (30°) , `harden_normals=True` (needs custom normals; in 4.1+ no auto-smooth prerequisite).
3. `Weighted Normal` modifier (`keep_sharp=True`, `mode='FACE_AREA'`) — hard-surface shading without extra geometry.
4. `Subdivision Surface` (`levels=1`, `render_levels=2–3`) for organic forms; place **before** bevel only for organic; for hard-surface put **bevel after** a low-level subsurf or skip subsurf.
5. Shade smooth (`bpy.ops.object.shade_smooth()` or data API `mesh.polygons.foreach_set("use_smooth",[True]*n)`), plus **Smooth by Angle** (30–40°) `[K·V2]` `bpy.ops.object.shade_smooth_by_angle(angle=radians(35))` 4.1+.
6. Real-world dimension scaling; apply scale (`bpy.ops.object.transform_apply(scale=True)`) so bevel widths are uniform.

```python
import bpy, bmesh, math
from mathutils import Vector

def finish(obj, bevel=0.004, sub=1, angle=35, weighted=True):
    """Hard-surface-ish finishing; call after geometry is final."""
    ctx = bpy.context
    for m in list(obj.modifiers): pass
    b = obj.modifiers.new("Bevel", "BEVEL")
    b.width, b.segments, b.limit_method = bevel, 3, "ANGLE"
    b.angle_limit = math.radians(30)
    b.harden_normals = True
    if weighted:
        w = obj.modifiers.new("WeightedNormal", "WEIGHTED_NORMAL")
        w.keep_sharp = True; w.weight = 50
    if sub:
        s = obj.modifiers.new("Subsurf", "SUBSURF")
        s.levels, s.render_levels = sub, sub + 1
    with ctx.temp_override(object=obj, active_object=obj, selected_objects=[obj]):
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(angle))  # 4.1+
    return obj
```

### 4.2 Lathe/spin for vases, bottles, glasses, lamps (curves/profile → mesh)

```python
def lathe(name, profile_rz, segments=64, location=(0,0,0), solidify=0.0):
    """profile_rz: [(radius, z), ...] bottom->top, radius>=0. Returns smooth, bevelled revolved mesh."""
    bm = bmesh.new()
    verts = [bm.verts.new((r, 0, z)) for r, z in profile_rz]
    for a, b in zip(verts, verts[1:]): bm.edges.new((a, b))
    bmesh.ops.spin(bm, geom=bm.verts[:] + bm.edges[:], cent=(0,0,0), axis=(0,0,1),
                   angle=math.tau, steps=segments)          # 5.3: no use_merge/merge_dist kwargs
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)  # weld the seam instead
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); ob.location = location
    bpy.context.collection.objects.link(ob)
    if solidify:
        s = ob.modifiers.new("Solidify", "SOLIDIFY"); s.thickness = solidify; s.offset = -1
    s = ob.modifiers.new("Subsurf", "SUBSURF"); s.levels, s.render_levels = 1, 2
    for p in me.polygons: p.use_smooth = True
    return ob

# Wine bottle profile (metres)
bottle = lathe("Bottle", [(0,0),(0.04,0),(0.038,0.01),(0.037,0.15),(0.03,0.2),(0.012,0.26),(0.011,0.31),(0.0125,0.315),(0.011,0.318)],
               solidify=0.002)
```

Use a profile with 8–15 points, put a few extra points near corners so subsurf does not collapse the form. For glass use Solidify so there is real thickness (refraction needs it).

### 4.3 bmesh primitives with character

```python
def rounded_box(name, size=(1,1,1), radius=0.05, location=(0,0,0), seg=4):
    """Cube with real bevelled edges via bmesh (works headless, no ops)."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector((v.co.x*size[0], v.co.y*size[1], v.co.z*size[2]))
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=radius, segments=seg, profile=0.5, affect='EDGES')
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); ob.location = location
    bpy.context.collection.objects.link(ob)
    for p in me.polygons: p.use_smooth = True
    return ob
```

Useful `bmesh.ops`: `extrude_face_region`, `inset_individual`, `subdivide_edges`, `solidify`, `spin`, `bevel`, `dissolve_limit`, `triangulate`, `remove_doubles`, `recalc_face_normals`, `bisect_plane`, `create_icosphere` (rocks), `create_grid` (terrain), `create_cone`.

### 4.4 Rocks (displaced icosphere) — instant realism filler

```python
import random
def rock(name="Rock", radius=0.5, seed=0, location=(0,0,0)):
    random.seed(seed)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=4, radius=radius)
    for v in bm.verts:
        n = v.co.normalized()
        # layered noise via mathutils.noise
        from mathutils import noise
        d = noise.fractal(v.co*2.2 + Vector((seed*13.1, 0, 0)), 1.0, 2.0, 5)   # (pos, H, lacunarity, octaves)
        v.co = n * radius * (1 + 0.35*d) * Vector((1.0, 0.8+0.2*random.random(), 0.7+0.2*random.random()))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); ob.location = location
    bpy.context.collection.objects.link(ob)
    for p in me.polygons: p.use_smooth = True
    # sharpen facets slightly for stone look
    d = ob.modifiers.new("Displace", "DISPLACE")
    tex = bpy.data.textures.new(f"{name}_tex", "VORONOI"); tex.noise_scale = 0.25
    d.texture, d.strength, d.mid_level = tex, 0.04, 0.5
    return ob
```
(Simpler in practice: use Poly Haven rock models and scatter; the above is a fallback.)

### 4.5 Modifier cheat sheet

| Goal | Modifiers / values |
|---|---|
| Symmetric character/vehicle half | Mirror (`use_axis[0]=True`, `use_clip=True`, `use_mirror_merge`) |
| Rows of fence posts, tiles, windows | Array (`count`, `relative_offset_displace=(1.05,0,0)` or constant offset), `fit_type='FIT_LENGTH'` |
| Thick shells (glass, cloth, walls) | Solidify (`thickness` 0.002–0.02, `offset=-1/0/1`, `use_even_offset=True`) |
| Hard-surface smoothing | Bevel(harden normals) + WeightedNormal |
| Organic smoothing | Subsurf (levels 1/2), Corrective Smooth |
| Retopo/uniform mesh from scans | Remesh (`mode='VOXEL'`, `voxel_size=0.01`) or Decimate |
| Terrain/cloth wrinkles | Displace with Clouds/Voronoi texture, subdivided grid |
| Wear/edge rounding on arbitrary mesh | Bevel `limit_method='WEIGHT'` or angle |
| Booleans | Boolean (`solver='EXACT'`, `operand_type='OBJECT'`) → apply → `bmesh.ops.dissolve_limit`/`remove_doubles` → recalc normals; run on **final** geometry; for windows in walls: cut with a collection operand |

Boolean cleanup:
```python
def apply_boolean(target, cutter, op="DIFFERENCE", hide_cutter=True):
    m = target.modifiers.new("Bool", "BOOLEAN")
    m.object, m.operation, m.solver = cutter, op, "EXACT"
    dg = bpy.context.evaluated_depsgraph_get()
    me_new = bpy.data.meshes.new_from_object(target.evaluated_get(dg))
    target.modifiers.remove(m)
    target.data = me_new
    if hide_cutter: cutter.hide_render = True; cutter.display_type = "WIRE"
    bm = bmesh.new(); bm.from_mesh(target.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(1), verts=bm.verts, edges=bm.edges)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(target.data); bm.free()
```

### 4.6 Procedural terrain

Option A (data-driven, robust): subdivided grid + Displace modifier using Blender's Musgrave/Noise **texture** (legacy `bpy.data.textures`: types `CLOUDS`, `DISTORTED_NOISE`, `VORONOI`, ...) — note legacy Musgrave texture type was removed in 4.1 `[K·V2]`; use `CLOUDS` / `DISTORTED_NOISE` or do displacement with `mathutils.noise` in bmesh, or Geometry Nodes (`ShaderNodeTexNoise` in GN with `Noise Texture` fractal type FBM + `Set Position` along Z).

Option B (python height field with numpy — most controllable, enables roads/rivers/flat building pads):

```python
import numpy as np
from mathutils import noise as mnoise

def terrain(name="Terrain", size=200.0, res=256, height=18.0, seed=3, flat_radius=25.0, ridge=0.35):
    xs = np.linspace(-size/2, size/2, res)
    X, Y = np.meshgrid(xs, xs)
    H = np.zeros_like(X)
    amp, freq = 1.0, 1.0/90.0
    for o in range(6):                       # fBm octaves
        for i in range(res):
            pass
        break
    # vectorised via mathutils is slow; use a cheap numpy value noise instead
    rng = np.random.default_rng(seed)
    def vnoise(f):
        g = rng.random((int(size*f)+3, int(size*f)+3))
        u = (X + size/2)*f; v = (Y + size/2)*f
        iu, iv = u.astype(int), v.astype(int); fu, fv = u-iu, v-iv
        s = lambda t: t*t*(3-2*t)
        a, b = g[iv, iu], g[iv, iu+1]; c, d = g[iv+1, iu], g[iv+1, iu+1]
        return (a*(1-s(fu))+b*s(fu))*(1-s(fv)) + (c*(1-s(fu))+d*s(fu))*s(fv)
    amp, f = 1.0, 1/100.0
    for o in range(6):
        n = vnoise(f)
        H += amp * (1 - abs(2*n-1)*ridge*2 if o < 2 else n)   # ridged low octaves, smooth high
        amp *= 0.5; f *= 2.0
    H = (H - H.min())/(H.max()-H.min())
    r = np.sqrt(X**2+Y**2); mask = np.clip((r-flat_radius)/flat_radius, 0, 1)   # flat town centre
    mask = mask*mask*(3-2*mask)
    H = H*height*mask
    verts = np.stack([X, Y, H], axis=-1).reshape(-1, 3)
    faces = [(j*res+i, j*res+i+1, (j+1)*res+i+1, (j+1)*res+i) for j in range(res-1) for i in range(res-1)]
    me = bpy.data.meshes.new(name); me.from_pydata(verts.tolist(), [], faces); me.update()
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    for p in me.polygons: p.use_smooth = True
    return ob
```
Then a **height/slope-based material** (Geometry node "Position/Normal" → ColorRamp → mix rock/grass/sand textures; slope from `Normal.z` via Math/ColorRamp). `mesh.from_pydata` / `foreach_set` for speed on million-vertex grids.

### 4.7 Vegetation & scatter with Geometry Nodes (generated from Python)

Geometry Nodes API: create a node group, define interface sockets with `ng.interface.new_socket(...)` (4.0+), add nodes, link, attach via `GeometryNodes` modifier. In 5.2 modifier property access changed `[E2·V2·2026-12]` — set inputs through `mod["Socket_2"]` keys discovered at runtime from `ng.interface.items_tree`.

```python
def _sock(node, name, kind="inputs"):
    """First ENABLED socket called `name` (Random Value has several 'Min'/'Max' sockets, one per data_type)."""
    return next(s for s in getattr(node, kind) if s.name == name and s.enabled)

def make_scatter_group(name, instances_collection, realize=False):
    """One node group per scatter job. The Collection is baked into the Collection Info node: passing a Collection
    through the modifier input made depsgraph evaluation hang in bpy 5.3.1 (pip, background) [T]."""
    ng = bpy.data.node_groups.new(name, "GeometryNodeTree")
    I = ng.interface
    I.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    I.new_socket("Density", in_out="INPUT", socket_type="NodeSocketFloat").default_value = 1.0
    I.new_socket("ScaleMin", in_out="INPUT", socket_type="NodeSocketFloat").default_value = 0.7
    I.new_socket("ScaleMax", in_out="INPUT", socket_type="NodeSocketFloat").default_value = 1.3
    I.new_socket("Seed", in_out="INPUT", socket_type="NodeSocketInt")
    I.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N, L = ng.nodes, ng.links
    first = lambda n: next(o for o in n.outputs if o.enabled)
    gin, gout = N.new("NodeGroupInput"), N.new("NodeGroupOutput")
    dist = N.new("GeometryNodeDistributePointsOnFaces"); dist.distribute_method = "RANDOM"
    coll = N.new("GeometryNodeCollectionInfo"); coll.transform_space = "RELATIVE"
    coll.inputs["Separate Children"].default_value = True
    coll.inputs["Reset Children"].default_value = True
    inst = N.new("GeometryNodeInstanceOnPoints"); inst.inputs["Pick Instance"].default_value = True
    r_idx = N.new("FunctionNodeRandomValue"); r_idx.data_type = "INT"
    r_sc = N.new("FunctionNodeRandomValue"); r_sc.data_type = "FLOAT"
    r_rot = N.new("FunctionNodeRandomValue"); r_rot.data_type = "FLOAT"
    _sock(r_rot, "Max").default_value = math.tau
    sc3 = N.new("ShaderNodeCombineXYZ"); rot3 = N.new("ShaderNodeCombineXYZ")
    join = N.new("GeometryNodeJoinGeometry")
    L.new(gin.outputs["Geometry"], dist.inputs["Mesh"])
    L.new(gin.outputs["Density"], dist.inputs["Density"])
    L.new(gin.outputs["Seed"], dist.inputs["Seed"])
    coll.inputs["Collection"].default_value = instances_collection
    L.new(dist.outputs["Points"], inst.inputs["Points"])
    L.new(coll.outputs["Instances"], inst.inputs["Instance"])
    L.new(first(r_idx), inst.inputs["Instance Index"])
    L.new(gin.outputs["ScaleMin"], _sock(r_sc, "Min")); L.new(gin.outputs["ScaleMax"], _sock(r_sc, "Max"))
    for k in range(3): L.new(first(r_sc), sc3.inputs[k])
    L.new(sc3.outputs[0], inst.inputs["Scale"])
    L.new(first(r_rot), rot3.inputs["Z"]); L.new(rot3.outputs[0], inst.inputs["Rotation"])
    L.new(inst.outputs["Instances"], join.inputs[0]); L.new(gin.outputs["Geometry"], join.inputs[0])
    last = join.outputs[0]
    if realize:                      # realize only if you need real mesh (e.g. to apply); costs memory
        rz = N.new("GeometryNodeRealizeInstances"); L.new(last, rz.inputs[0]); last = rz.outputs[0]
    L.new(last, gout.inputs["Geometry"])
    return ng

def set_gn_input(mod, identifier, value):
    """5.2+/5.3: modifier inputs live in mod.properties.inputs[identifier]; <=5.1: mod[identifier]."""
    props = getattr(mod, "properties", None)
    if props is not None and hasattr(props, "inputs"):
        props.inputs[identifier] = value
    else:
        mod[identifier] = value

def scatter_on(ground, instances_collection, density=2.0, seed=1, name="Scatter", scale=(0.7, 1.3)):
    ng = make_scatter_group(f"{name}_{instances_collection.name}", instances_collection)
    mod = ground.modifiers.new(name, "NODES"); mod.node_group = ng
    vals = {"Density": density, "Seed": seed, "ScaleMin": scale[0], "ScaleMax": scale[1]}
    for it in ng.interface.items_tree:
        if it.item_type == "SOCKET" and it.in_out == "INPUT" and it.name in vals:
            set_gn_input(mod, it.identifier, vals[it.name])
    return mod
```
**Caveats (important for an agent):** (1) Node socket names/ordering of Random Value and Distribute Points changed across versions — the code resolves by name where possible and falls back to enabled output; run it once, assert `len(evaluated.vertices) > 0`, and look at a render. (2) Align to normal: Distribute outputs `Rotation` aligning Z to surface normal; for grass want that, for trees want upright → use only random Z rotation (as above). (3) For density control by slope/height, multiply `Density` via a `Selection` input (Position/Normal Z > 0.8). (4) Many instances is cheap: Cycles/EEVEE instance them (millions OK on GPU). (5) Alternative with no node-graph risk: **particle system** with `particle_system.settings.render_type='COLLECTION'`, `count=5000`, `instance_collection=...`, `use_rotation_instance`, still fully supported:

```python
def scatter_particles(ground, coll, count=3000, scale=1.0, scale_rand=0.4, seed=1):
    ps_mod = ground.modifiers.new("ScatterPS", "PARTICLE_SYSTEM")
    ps = ps_mod.particle_system; s = ps.settings
    s.type, s.count = "HAIR", count
    ps.seed = seed                       # seed lives on ParticleSystem, not ParticleSettings (5.3)
    s.use_advanced_hair = True
    s.render_type, s.instance_collection = "COLLECTION", coll
    s.use_collection_pick_random = True
    s.particle_size, s.size_random = scale, scale_rand
    s.use_rotation_instance = True; s.use_rotations = True; s.rotation_factor_random = 1.0
    s.hair_length = 1.0; s.display_percentage = 10
```

### 4.8 Trees

- **Best:** Poly Haven tree models / Kenney nature kit, instanced with variations (scale 0.8–1.2, Z rotation, slight lean).
- **Procedural:** Sapling Tree Gen add-on (Extension) `bpy.ops.curve.tree_add(...)` — workable but dated look; or your own Geometry Nodes branching (recursive via repeat zones in 4.x+) — heavy to author. For distant forest use cone+noise "impostor" shapes with proper bark/leaf materials.
- **Leaves:** alpha-clipped cards need `material.blend_method`→ in 4.2+ use `surface_render_method='DITHERED'` (EEVEE Next) with alpha texture; in Cycles use alpha in Principled.

### 4.9 Cities and buildings

- Build a **modular building generator** with bmesh: footprint rect → extrude N floors → window cuts via `bmesh.ops.inset_individual` + `extrude_discrete_faces` (negative depth) on wall faces → roof parapet → add AC units/props instanced. Apply a **facade material** with randomised per-object colour (Object Info → Random → ColorRamp) and emissive window lights at night (Object random drives which windows are lit).
- Roads: curves with `bevel_depth=0` + `Curve to Mesh` GN or a flat plane strips with asphalt PBR; lane markings as decals (plane with Opacity texture offset by 0.001 m or Shrinkwrap).
- City-scale: use the instance-on-points approach to scatter 20–200 modules on a grid with random choice from a "buildings" collection; add street furniture by sampling curve points.
- Existing generators (Extensions): "Building Tools" / "Archipack" / "Procedural City" — fragile in headless; prefer own code.
- **Infinigen (Princeton)**: procedural photoreal natural worlds (terrain, trees, creatures, weather, water, indoor scenes in Infinigen Indoors) built as a Blender-bpy pipeline; strong results but heavy: needs its own environment/build (pins a Blender version, long compile), hours per scene, gigabytes, GPU for some terrain steps. Use when you need a *photoreal wide landscape* (mountains, caves, forests, ocean) and can afford a separate worker; export assets/scene to .blend and compose with your own camera/lighting. Not for quick agent loops `[K·V2]`.

---

## 5. Materials

### 5.1 Principled BSDF reference (Blender 4.x/5.x socket names `[K·V2]`)

Socket names changed in 4.0: `Subsurface Weight`, `Specular IOR Level` (was Specular), `Coat Weight`, `Sheen Weight`, `Transmission Weight`, `Emission Color`, `Emission Strength`, `Anisotropic`. Use names, not indices.

| Material | Base Color (sRGB) | Metallic | Roughness | IOR | Other |
|---|---|---|---|---|---|
| Polished steel | (0.62,0.63,0.65) | 1 | 0.15–0.3 | – | add scratches: roughness noise ±0.1 |
| Brushed aluminium | (0.91,0.92,0.92) | 1 | 0.3–0.45 | – | `Anisotropic` 0.6, tangent from UV/radial |
| Gold | (1.0,0.78,0.34) | 1 | 0.2 | – | |
| Copper | (0.95,0.64,0.54) | 1 | 0.25 | – | patina via mask |
| Rusty iron | rust texture | 0.2–0.5 (mask) | 0.6–0.9 | – | edge-wear + dirt mask |
| Plastic (ABS glossy) | any | 0 | 0.25–0.4 | 1.45 | Specular IOR level 0.5; coat 0 |
| Rubber | (0.03,0.03,0.03) | 0 | 0.7–0.9 | 1.5 | |
| Car paint | colour | 0.0–0.3 | 0.25 | 1.5 | `Coat Weight` 1, `Coat Roughness` 0.03 |
| Glass (clear) | (1,1,1) | 0 | 0.0–0.05 | 1.45–1.5 | `Transmission Weight` 1; needs thickness; Cycles caustics off; EEVEE: `surface_render_method='BLENDED'` or raytraced refraction |
| Water | (1,1,1) | 0 | 0.0–0.02 | 1.333 | Transmission 1; volume absorption (0.1,0.3,0.4) density 0.5–2; ripples via Bump from Noise scale 8, strength 0.05–0.15 |
| Skin (Caucasian) | (0.80,0.55,0.45) | 0 | 0.45–0.55 | 1.4 | `Subsurface Weight` 0.1–0.3, radius (1.0,0.2,0.1) m×scale, `Subsurface Scale` 0.05–0.1; pores via bump |
| Skin (dark) | (0.25,0.12,0.08) | 0 | 0.4–0.5 | 1.4 | SSS weight 0.1, radius (1.0,0.25,0.15) |
| Fabric (cotton) | colour | 0 | 0.8–1.0 | 1.45 | `Sheen Weight` 0.5–1, `Sheen Roughness` 0.5, `Sheen Tint` colour-ish; fabric normal map |
| Velvet | dark colour | 0 | 0.6 | – | Sheen 1, tint bright |
| Wood (varnished) | texture | 0 | 0.35–0.55 | 1.45 | Coat 0.5 for varnish; grain via roughness map |
| Wood (raw) | texture | 0 | 0.7–0.85 | | |
| Concrete | (0.5,0.5,0.5) texture | 0 | 0.8–0.95 | | height/bump from texture; stains |
| Asphalt | (0.05,0.05,0.05) | 0 | 0.85 (wet 0.15) | | |
| Ceramic glazed | colour | 0 | 0.1–0.2 | 1.5 | Coat 0.3 |
| Paper | (0.9,0.9,0.85) | 0 | 0.9 | | `Subsurface Weight` 0.05; Translucent blend |
| Leaf | green tex | 0 | 0.5 | | `Subsurface Weight` 0.1–0.2 (green/yellow radius), Transmission via back-face colour |
| Emissive lamp | warm | | | | `Emission Color` (1.0,0.7,0.4), `Emission Strength` 5–50 (EEVEE) / 10–300 Cycles |
| Snow | (0.95,0.97,1.0) | 0 | 0.6 | | SSS weight 0.2, radius (0.5,0.7,1.0) |

Dielectric base colour sanity: albedo between 0.02 (charcoal) and 0.9 (fresh snow); avoid pure black/white; real surfaces 0.04–0.8.

### 5.2 PBR texture set wiring (generic function)

```python
def pbr_material(name, maps, scale=1.0, disp_scale=0.0, uv_scale=(1,1,1), use_arm=False):
    """maps: dict with keys Color/Diffuse, Rough, nor_gl|Normal, Metal, AO, Displacement, arm (paths).
       Creates tiling world-position-independent UV mapping with scale; AO multiplied into base colour."""
    mat = bpy.data.materials.new(name); mat.use_nodes = True
    nt = mat.node_tree; N, L = nt.nodes, nt.links
    for n in list(N): N.remove(n)
    out = N.new("ShaderNodeOutputMaterial"); out.location = (900, 0)
    bsdf = N.new("ShaderNodeBsdfPrincipled"); bsdf.location = (600, 0)
    L.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tc = N.new("ShaderNodeTexCoord"); tc.location = (-1200, 0)
    mp = N.new("ShaderNodeMapping"); mp.location = (-1000, 0)
    mp.inputs["Scale"].default_value = (scale*uv_scale[0], scale*uv_scale[1], scale*uv_scale[2])
    L.new(tc.outputs["UV"], mp.inputs["Vector"])

    def tex(path, nc, x, y):
        t = N.new("ShaderNodeTexImage"); t.location = (x, y)
        t.image = bpy.data.images.load(path, check_existing=True)
        t.image.colorspace_settings.name = "Non-Color" if nc else "sRGB"
        t.interpolation = "Smart" if False else "Linear"
        L.new(mp.outputs["Vector"], t.inputs["Vector"])
        return t
    col = maps.get("Color") or maps.get("Diffuse")
    base_out = None
    if col:
        t = tex(col, False, -700, 300); base_out = t.outputs["Color"]
        ao = maps.get("AO")
        if ao and not use_arm:
            ta = tex(ao, True, -700, 600)
            mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"; mix.location = (-300, 400)
            mix.inputs["Factor"].default_value = 1.0
            L.new(t.outputs["Color"], mix.inputs["A"]); L.new(ta.outputs["Color"], mix.inputs["B"])
            base_out = mix.outputs["Result"]
        L.new(base_out, bsdf.inputs["Base Color"])
    if use_arm and maps.get("arm"):
        ta = tex(maps["arm"], True, -700, 0)
        sep = N.new("ShaderNodeSeparateColor"); sep.location = (-400, 0)
        L.new(ta.outputs["Color"], sep.inputs["Color"])
        L.new(sep.outputs["Green"], bsdf.inputs["Roughness"])
        L.new(sep.outputs["Blue"], bsdf.inputs["Metallic"])
    else:
        if maps.get("Rough"):
            tr = tex(maps["Rough"], True, -700, 0); L.new(tr.outputs["Color"], bsdf.inputs["Roughness"])
        if maps.get("Metal"):
            tm = tex(maps["Metal"], True, -700, -300); L.new(tm.outputs["Color"], bsdf.inputs["Metallic"])
    nrm = maps.get("nor_gl") or maps.get("Normal")
    if nrm:
        tn = tex(nrm, True, -700, -600)
        nm = N.new("ShaderNodeNormalMap"); nm.location = (300, -400); nm.inputs["Strength"].default_value = 1.0
        L.new(tn.outputs["Color"], nm.inputs["Color"]); L.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    if maps.get("Displacement") and disp_scale:
        td = tex(maps["Displacement"], True, -700, -900)
        dn = N.new("ShaderNodeDisplacement"); dn.location = (600, -400)
        dn.inputs["Scale"].default_value = disp_scale; dn.inputs["Midlevel"].default_value = 0.5
        L.new(td.outputs["Color"], dn.inputs["Height"]); L.new(dn.outputs["Displacement"], out.inputs["Displacement"])
        mat.displacement_method = "BOTH" if hasattr(mat, "displacement_method") else None   # 4.2+
    return mat
```
Notes: (1) ambientCG gives `NormalGL` (OpenGL, Blender-correct) — **never use `NormalDX`**. (2) Real displacement requires Cycles with adaptive subdivision (`obj.cycles.use_adaptive_subdivision`, `scene.cycles.feature_set='EXPERIMENTAL'` — in 4.x+ the Adaptive Subdivision modifier flag; availability varies) or a subdivided mesh. Default: bump only (set `disp_scale=0`). (3) For large surfaces (terrain, floors) use **box/triplanar mapping** or world-space UVs + **texture-bombing/anti-tiling** (random rotate by Voronoi cells) to avoid visible repetition.

### 5.3 Procedural imperfection layers (realism from imperfection)

Everything should have: low-frequency roughness variation (±0.1–0.2), micro bump, edge wear (convex edges lighter/rougher/metal reveal), cavity dirt (AO-driven darker + rougher), stains (large-scale noise), dust on upward facing normals.

```python
def add_wear_layer(mat, wear_color=(0.55,0.5,0.45), dirt_color=(0.03,0.025,0.02),
                   edge_dist=0.04, noise_scale=6.0, dirt_strength=0.6, rough_var=0.2):
    """Adds roughness variation, cavity dirt (AO node), edge wear (Bevel-normal trick) onto an existing Principled material."""
    nt = mat.node_tree; N, L = nt.nodes, nt.links
    bsdf = next(n for n in N if n.type == "BSDF_PRINCIPLED")
    base_link = next((l for l in bsdf.inputs["Base Color"].links), None)
    rough_link = next((l for l in bsdf.inputs["Roughness"].links), None)
    base_src = base_link.from_socket if base_link else None
    rough_src = rough_link.from_socket if rough_link else None
    base_val = tuple(bsdf.inputs["Base Color"].default_value)

    noise = N.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = noise_scale
    noise.inputs["Detail"].default_value = 8; noise.inputs["Roughness"].default_value = 0.6
    ramp = N.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].position = 0.35; ramp.color_ramp.elements[1].position = 0.7
    L.new(noise.outputs["Fac"], ramp.inputs["Fac"])

    # roughness variation: rough' = rough + (noise-0.5)*rough_var
    sub = N.new("ShaderNodeMath"); sub.operation = "SUBTRACT"; sub.inputs[1].default_value = 0.5
    L.new(noise.outputs["Fac"], sub.inputs[0])
    mul = N.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = rough_var
    L.new(sub.outputs[0], mul.inputs[0])
    add = N.new("ShaderNodeMath"); add.operation = "ADD"; add.use_clamp = True
    L.new(mul.outputs[0], add.inputs[1])
    if rough_src: L.new(rough_src, add.inputs[0])
    else: add.inputs[0].default_value = bsdf.inputs["Roughness"].default_value
    L.new(add.outputs[0], bsdf.inputs["Roughness"])

    # cavity dirt via AO (Cycles + EEVEE); inside=False for convex/outside; only_local
    ao = N.new("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = edge_dist*5
    ao.only_local = True
    dirt_mix = N.new("ShaderNodeMix"); dirt_mix.data_type = "RGBA"
    dirt_mix.inputs["B"].default_value = (*dirt_color, 1)
    inv = N.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
    L.new(ao.outputs["AO"], inv.inputs[1])                       # 1-AO = cavity
    st = N.new("ShaderNodeMath"); st.operation = "MULTIPLY"; st.inputs[1].default_value = dirt_strength
    L.new(inv.outputs[0], st.inputs[0])
    L.new(st.outputs[0], dirt_mix.inputs["Factor"])
    if base_src: L.new(base_src, dirt_mix.inputs["A"])
    else: dirt_mix.inputs["A"].default_value = base_val
    L.new(dirt_mix.outputs["Result"], bsdf.inputs["Base Color"])

    # edge wear: Geometry->Pointiness (Cycles only) alternative: Bevel node dot Normal
    bev = N.new("ShaderNodeBevel"); bev.inputs["Radius"].default_value = edge_dist
    geo = N.new("ShaderNodeNewGeometry")
    dot = N.new("ShaderNodeVectorMath"); dot.operation = "DOT_PRODUCT"
    L.new(bev.outputs["Normal"], dot.inputs[0]); L.new(geo.outputs["Normal"], dot.inputs[1])
    edge = N.new("ShaderNodeMath"); edge.operation = "SUBTRACT"; edge.inputs[0].default_value = 1.0; edge.use_clamp = True
    L.new(dot.outputs["Value"], edge.inputs[1])
    edge_ramp = N.new("ShaderNodeValToRGB"); edge_ramp.color_ramp.elements[0].position = 0.0; edge_ramp.color_ramp.elements[1].position = 0.02
    L.new(edge.outputs[0], edge_ramp.inputs["Fac"])
    # (wire edge_ramp as factor into a wear-colour mix after the dirt mix if desired)
    return mat
```
Notes: The Bevel shader node is **Cycles-only** (EEVEE ignores it); for EEVEE use the baked curvature / vertex-colour approach: bake a "pointiness" via Geometry Nodes (`Edge Angle` → Store Named Attribute 'wear' on mesh) and read with Attribute node — works in both engines. Also *Pointiness* (Geometry node output) is Cycles-only and needs subdivided mesh.

More imperfections: fingerprints/smudges = roughness map (noise × stretched Voronoi) on glass/screens; scratches = anisotropic Voronoi/Wave noise in roughness; water streaks = stretched noise (Mapping scale (1,1,20)) in roughness; **object-level colour variation** via `ShaderNodeObjectInfo` Random → hue shift; slight random scale/rotation of instances; decals for stains.

### 5.4 Asset manifest & texture validation code → see §12 library.

### 5.5 Water / ocean

- Ocean: `Ocean` modifier (`bpy.ops.object.modifier_add(type='OCEAN')` or `modifiers.new('Ocean','OCEAN')`; `geometry_mode='GENERATE'`, `resolution=12`, `size=1`, `spatial_size=80`, `wave_scale=1.0`, `choppiness=1.2`, `wind_velocity=20`, `time` keyed, `use_foam=True`, `foam_coverage`) + Principled water (transmission 1, roughness 0.02–0.05, IOR 1.33, volume absorption) + Cycles. Lake/pond: flat plane + noise bump normal animated by Mapping `Location` keyed.
- Fluid with Mantaflow: heavy; bake a small domain (§10).

---

## 6. Lighting

### 6.1 HDRI world

```python
def set_hdri(scene, path, strength=1.0, rotation_deg=0.0, hide_from_camera=False, blur_bg=0.0):
    w = scene.world or bpy.data.worlds.new("World"); scene.world = w; w.use_nodes = True
    N, L = w.node_tree.nodes, w.node_tree.links; N.clear()
    out = N.new("ShaderNodeOutputWorld"); bg = N.new("ShaderNodeBackground"); env = N.new("ShaderNodeTexEnvironment")
    mp = N.new("ShaderNodeMapping"); tc = N.new("ShaderNodeTexCoord")
    env.image = bpy.data.images.load(path, check_existing=True)
    env.image.colorspace_settings.name = "Linear Rec.709" if path.lower().endswith((".exr",".hdr")) else "sRGB"
    mp.inputs["Rotation"].default_value[2] = math.radians(rotation_deg)
    bg.inputs["Strength"].default_value = strength
    L.new(tc.outputs["Generated"], mp.inputs["Vector"]); L.new(mp.outputs["Vector"], env.inputs["Vector"])
    L.new(env.outputs["Color"], bg.inputs["Color"]); L.new(bg.outputs["Background"], out.inputs["Surface"])
    return w
```
Tips: 2K HDRI is enough for lighting; use 4K–8K only if HDRI visible in background. Rotate to place the sun relative to the camera (back-/side-light looks best). If the HDRI sun is blown out, add a separate Sun light with matching direction for sharp shadows; HDRI-only lighting is soft. To hide the HDRI but keep lighting (e.g. you composite on custom backdrop) use a Light Path "Is Camera Ray" mix with a flat colour.

### 6.2 Procedural sky and time of day

Sky Texture (`ShaderNodeTexSky`): `sky_type` enum in 5.3.1 = `SINGLE_SCATTERING, MULTIPLE_SCATTERING (default), PREETHAM, HOSEK_WILKIE` — **`'NISHITA'` no longer exists** `[T·V2·bpy5.3.1]` (4.x code using it fails). Parameters (5.3.1, tested): `sun_elevation` (radians), `sun_rotation` (radians), `sun_size` (rad, ≈0.0092 = 0.53°), `sun_intensity`, `sun_disc`, `altitude` (m), `air_density`, **`aerosol_density`** (was `dust_density` in 4.x), `ozone_density`.

```python
def set_sky(scene, elevation_deg=45, azimuth_deg=120, strength=1.0, dust=1.0, air=1.0, sun_size_deg=0.53, sun_intensity=1.0):
    w = scene.world or bpy.data.worlds.new("World"); scene.world = w; w.use_nodes = True
    N, L = w.node_tree.nodes, w.node_tree.links; N.clear()
    out = N.new("ShaderNodeOutputWorld"); bg = N.new("ShaderNodeBackground"); sky = N.new("ShaderNodeTexSky")
    types = [i.identifier for i in sky.bl_rna.properties["sky_type"].enum_items]
    sky.sky_type = "MULTIPLE_SCATTERING" if "MULTIPLE_SCATTERING" in types else ("NISHITA" if "NISHITA" in types else types[0])
    for attr, val in (("sun_elevation", math.radians(elevation_deg)), ("sun_rotation", math.radians(azimuth_deg)),
                      ("aerosol_density", dust), ("dust_density", dust), ("air_density", air), ("sun_size", math.radians(sun_size_deg)),
                      ("sun_intensity", sun_intensity), ("altitude", 0.0)):
        if hasattr(sky, attr): setattr(sky, attr, val)
    bg.inputs["Strength"].default_value = strength
    L.new(sky.outputs[0], bg.inputs["Color"]); L.new(bg.outputs[0], out.inputs["Surface"])
    return sky

def sun_vector(elevation_deg, azimuth_deg):
    e, a = math.radians(elevation_deg), math.radians(azimuth_deg)
    # Blender: sky rotation 0 -> sun toward +Y? Verify with a test render; use this only for placing a matching Sun lamp.
    return Vector((math.cos(e)*math.sin(a), math.cos(e)*math.cos(a), math.sin(e)))
```
**Pitfall:** with the Sky Texture the sun disc lights the scene via Nishita sampling in Cycles (good); in EEVEE it lights via the world/sun extraction (4.2+ `Sun extraction` in World settings: `world.sun_threshold`, `world.use_sun_shadow`, `world.sun_angle`) `[K·V2]` — otherwise EEVEE shadows are soft/absent. Safer in EEVEE: add a matching Sun lamp.

Time-of-day presets (starting points; tune by eye):

| Time | Sun elevation | Sky strength | Sun lamp strength (W/m²) / colour | Notes |
|---|---|---|---|---|
| Dawn (pre-sunrise) | −2 … 2° | 0.4–0.7 | 1–3 / (1.0,0.7,0.5) | Pink-orange horizon, long shadows, add haze (fog density 0.01) |
| Sunrise/golden morning | 3–10° | 0.7 | 3–5 / (1.0,0.62,0.35) | warm key, cool fill from sky |
| Midmorning | 30° | 1.0 | 4 / (1.0,0.9,0.8) | |
| Noon | 60–80° | 1.0 | 3–4 / (1.0,0.97,0.92) | harsh top light, short shadows; avoid for portraits |
| Golden hour | 3–8° | 0.8 | 4–6 / (1.0,0.55,0.25) | best look; dust 2–3 for glow; fog 0.005–0.02 |
| Sunset | 0–3° | 0.6 | 2–4 / (1.0,0.4,0.2) | |
| Blue hour | −4…−8° | 0.2–0.5 | 0 (sun below horizon) | cool ambient (0.35,0.5,0.9); use practical lights (windows 2700 K) |
| Night (moon) | −20° or HDRI night | 0.01–0.05 | moon: Sun lamp 0.05–0.2, colour (0.6,0.7,1.0) | Needs practical lights; raise exposure +1; add subtle fog |
| Overcast | 40° | 1.0 (grey sky: HDRI overcast) | none | soft; very flat — add contrast |

Sun lamp physics: real sun ≈ 100 000 lux; Blender Sun strength in **W/m²** (irradiance) with ~3–6 giving good exposure under AgX at exposure 0. Sun `angle` = 0.526° real (set 0.5–2° for softer shadows). Sky `strength`~1.

### 6.3 Light recipes

```python
def add_light(kind, name, loc, energy, color=(1,1,1), size=1.0, rot=None, spot_deg=45, blend=0.15, temp=None):
    ld = bpy.data.lights.new(name, kind)       # 'POINT','SUN','SPOT','AREA'
    ld.energy = energy; ld.color = color
    if kind == "AREA": ld.shape = "RECTANGLE"; ld.size = size; ld.size_y = size*0.6
    elif kind in ("POINT", "SPOT"): ld.shadow_soft_size = size
    elif kind == "SUN": ld.angle = math.radians(size)
    if kind == "SPOT": ld.spot_size = math.radians(spot_deg); ld.spot_blend = blend
    ob = bpy.data.objects.new(name, ld); ob.location = loc
    if rot: ob.rotation_euler = [math.radians(a) for a in rot]
    bpy.context.collection.objects.link(ob); return ob

def aim(obj, target):
    d = (Vector(target) - obj.location)
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()

def three_point(subject_loc=(0,0,1), key_energy=800, scale=1.0):
    """Cinematic three-point with area lights; energies in Watts for ~3 m distance."""
    sl = Vector(subject_loc)
    key  = add_light("AREA", "Key",  sl + Vector((3,-3,3))*scale,  key_energy,      (1.0,0.93,0.85), size=2.0*scale)
    fill = add_light("AREA", "Fill", sl + Vector((-4,-2,1.5))*scale, key_energy*0.25, (0.8,0.88,1.0), size=3.0*scale)
    rim  = add_light("AREA", "Rim",  sl + Vector((-1,4,3))*scale,  key_energy*0.8,  (1.0,0.95,0.9), size=1.0*scale)
    for l in (key, fill, rim): aim(l, sl)
    return key, fill, rim
```
Energy guide: area/point lights are in Watts; a 1 m area light at 3 m needs ~500–1500 W for key under AgX; scale ∝ distance². Interiors: window "portal" area lights (Cycles: `ld.cycles.is_portal=True` when using HDRI/sky with interiors → massively reduces noise) — 5.x property path `[K·V3]` (`ld.cycles.is_portal`).

Colour temperature: Blackbody node (`ShaderNodeBlackbody`, `Temperature`) in light nodes, or approximate sRGB colours:

| Kelvin | sRGB-ish | Use |
|---|---|---|
| 1800–2200 | (1.0,0.55,0.15) | candle/fire |
| 2700 | (1.0,0.69,0.40) | tungsten bulb / warm window |
| 3200 | (1.0,0.76,0.51) | studio tungsten |
| 4000 | (1.0,0.84,0.66) | fluorescent warm |
| 5600 | (1.0,0.96,0.90) | daylight |
| 6500 | (1.0,1.0,1.0) | D65 |
| 7500–9000 | (0.80,0.87,1.0) | shade / blue hour skylight |
| 12000 | (0.70,0.80,1.0) | moonlight (stylised) |

Light linking (4.0+ Cycles & EEVEE `[K·V2]`): `light_obj.light_linking.receiver_collection = coll` (only objects in coll are lit), `blocker_collection` for shadow linking. Great for "key light only on the character", or removing a light from the floor.

Practical lights (lamps in the scene): emissive material strength 20–100 (EEVEE) on the bulb + a real Point/Spot light co-located (energy 20–100 W) because emissive meshes alone don't illuminate in EEVEE without probes/raytracing (5.x raytraced GI helps). Add IES-like spot cones via spot blend.

### 6.4 Atmosphere, fog, volumetrics

World volume (global fog): in World nodes add `ShaderNodeVolumePrincipled` → World Output `Volume`. **Density table (units per metre):**

| Condition | Density | Anisotropy | Notes |
|---|---|---|---|
| Clear air haze | 0.0005–0.002 | 0.3 | Adds depth in big scenes (≥100 m) |
| Light morning haze | 0.003–0.01 | 0.3–0.5 | |
| Fog | 0.02–0.05 | 0.2 | visibility ~100 m |
| Dense fog | 0.1–0.2 | 0.0 | visibility ~20 m |
| God rays (interior w/ window) | 0.01–0.05 | 0.5–0.7 | Cycles volume bounces ≥1; EEVEE volumetric samples 64+, `volumetric_end` = scene size |
| Smoke/dust motes | 0.05–0.3 local volume cube | 0.5 | |

```python
def set_world_fog(scene, density=0.01, color=(0.8,0.85,0.95), anisotropy=0.3):
    nt = scene.world.node_tree; N, L = nt.nodes, nt.links
    out = next(n for n in N if n.type == "OUTPUT_WORLD")
    vol = N.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = (*color, 1); vol.inputs["Density"].default_value = density
    vol.inputs["Anisotropy"].default_value = anisotropy
    L.new(vol.outputs["Volume"], out.inputs["Volume"])
    # EEVEE froxel range
    if hasattr(scene.eevee, "volumetric_end"): scene.eevee.volumetric_end = 100
    if hasattr(scene.eevee, "volumetric_tile_size"): scene.eevee.volumetric_tile_size = "2"
```
Mist pass (fake depth fog, cheap, useful for conditioning): `scene.world.mist_settings.start=0; depth=80; falloff='QUADRATIC'`; enable `view_layer.use_pass_mist`.

Cycles 5.0 uses a new volume algorithm (null scattering, unbiased) by default `[E2·V2·2026-12]` → results change slightly vs 4.x; volumes are more reliable with large densities.

### 6.5 Weather

- **Rain:** particle system emitter (plane above camera, `count` 6000–20000, `frame_start`=−60, `lifetime` 40, `normal_factor` 0, `object_align_factor` → velocity (0,0,−20) m/s), render as streak object (thin tapered cylinder, emission low) with motion blur 1.0 to get streaks; ground: wet material (roughness 0.1–0.2, darker albedo ×0.6, ripple normal); sky overcast; fog 0.01. Or in Geometry Nodes: Distribute Points in Volume on a box + Instance Line + animate Z by `Scene Time` — deterministic, no baking.
- **Snow:** particles (`count` 20k, size 0.005–0.02 m, `lifetime` 150, gravity weight 0.05, Brownian 0.5, collision none) as small icospheres emission 0.3; ground snow material (white, SSS weight 0.2); or displace-based accumulation using Normal Z>0.8 mask.
- **Fog/mist:** §6.4. **Clouds:** Sky texture gives clear sky; for clouds use HDRI with clouds, or volumetric cube with Noise+ColorRamp density, or a cloud-layer plane (Alpha textured). **Wind in vegetation:** animate Wave/Noise-driven Set Position in GN (`Scene Time`).
- **Wet look:** global "wetness" param driving Principled roughness mul 0.3, base colour mul 0.7, coat weight 1.

---

## 7. Cameras

### 7.1 Lenses & composition

| Look | Focal length (36 mm full-frame) | Notes |
|---|---|---|
| Ultra-wide/architecture | 14–20 mm | strong perspective; keep verticals straight (shift_y) |
| Wide establishing | 24–28 mm | environment storytelling |
| "Natural" | 35–50 mm | documentary, general |
| Portrait / hero product | 85–135 mm | flattering, shallow DOF |
| Telephoto compress | 200+ mm | long-distance, parallax compression |
| Anamorphic look | 40 mm + sensor 36×(36/2.39)… | Use 2.39:1 res + `Lens Distortion`, glare streaks |

Aspect ratios: 16:9 (1920×1080), 2.39:1 (2048×858 or 1920×804), 9:16 (1080×1920 — set `sensor_fit='VERTICAL'` or `AUTO` and use portrait-appropriate framing: subjects centred, vertical stack, leading lines), 1:1 (1080×1080), 4:5 (1080×1350). For 9:16, a 35 mm lens on a 36 mm width sensor with `sensor_fit='AUTO'` produces horizontal FOV tied to the *larger* dimension — in portrait this means vertical FOV of 54°; use `cam.lens` 28–35 with `sensor_fit='HORIZONTAL'` to control width explicitly.

Composition rules (Blender Guru/film): rule of thirds (use Blender's guide overlay `cam.show_composition_thirds=True` in viewport only), leading lines, foreground framing objects (blurred branch/lamp in foreground), depth layers (fg/mg/bg with atmosphere), camera at human eye height (1.5–1.7 m) for naturalism or low (0.3–0.6 m) for heroic; avoid dead-centre horizon; 3–5° dutch tilt only with intent; eye-line lead room; keep ≥ 2 elements overlapping for depth; contrasting value structure (squint test: 3 value masses).

### 7.2 Camera + DOF + constraints

```python
def make_camera(name="Cam", loc=(0,-6,1.6), look_at=(0,0,1.0), lens=35, sensor=36.0, fstop=2.8,
                focus_target=None, res=(1920,1080), shift=(0,0), clip=(0.1,2000)):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.sensor_width = sensor; cd.sensor_fit = "AUTO"
    cd.clip_start, cd.clip_end = clip; cd.shift_x, cd.shift_y = shift
    cd.dof.use_dof = fstop is not None
    if fstop: cd.dof.aperture_fstop = fstop
    ob = bpy.data.objects.new(name, cd); ob.location = loc
    bpy.context.collection.objects.link(ob)
    # focus: object (empty at the subject) so focus follows animation
    if focus_target is None:
        focus_target = bpy.data.objects.new(name+"_Focus", None); focus_target.location = look_at
        bpy.context.collection.objects.link(focus_target)
    cd.dof.focus_object = focus_target
    tr = ob.constraints.new("TRACK_TO"); tr.target = focus_target
    tr.track_axis, tr.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = res; sc.render.resolution_percentage = 100
    sc.camera = ob
    return ob, focus_target
```
DOF guidance: f/1.4–2.8 portraits/macro (strong bokeh; for macro scale matters), f/4–5.6 product & general, f/8–11 environment deep focus; `cd.dof.aperture_blades=6..8`, `aperture_ratio` <1 for anamorphic. Because DOF depends on real distances, wrong scale → wrong blur. **Verify focus** by rendering a preview (or use a depth pass).

### 7.3 Camera moves

**Orbit/turntable** (empty with rotation keyed, camera parented, linear interpolation):
```python
def orbit_camera(cam, center, radius, height, frames=(1,240), turns=1.0, start_deg=0):
    pivot = bpy.data.objects.new("Pivot", None); pivot.location = center; bpy.context.collection.objects.link(pivot)
    cam.parent = pivot; cam.location = (radius*0, -radius, height - center[2]); cam.constraints.clear()
    tr = cam.constraints.new("TRACK_TO"); tr.target = pivot; tr.track_axis, tr.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    pivot.rotation_euler = (0,0,math.radians(start_deg)); pivot.keyframe_insert("rotation_euler", index=2, frame=frames[0])
    pivot.rotation_euler = (0,0,math.radians(start_deg)+math.tau*turns); pivot.keyframe_insert("rotation_euler", index=2, frame=frames[1])
    set_interpolation(pivot, "LINEAR")      # see §10 helper
    return pivot
```

**Dolly/push-in / crane** — keyframe `location` with Bezier easing; for **follow path**: create a Bezier curve (`bpy.data.curves.new('Path','CURVE')`, `dimensions='3D'`, add spline points) → camera `FOLLOW_PATH` constraint (`use_curve_follow=True`, `forward_axis='FORWARD_Y'`, `up_axis='UP_Z'`) and animate `curve.eval_time` over `path_duration` frames (keyframe `eval_time` from 0 to duration). Use Track To the subject for focus, or Damped Track.

```python
def camera_on_path(cam, points, frames=(1,240), roll=0.0, radius=0.0):
    cu = bpy.data.curves.new("CamPath", "CURVE"); cu.dimensions = "3D"; cu.path_duration = frames[1]-frames[0]+1
    sp = cu.splines.new("BEZIER"); sp.bezier_points.add(len(points)-1)
    for bp, p in zip(sp.bezier_points, points):
        bp.co = p; bp.handle_left_type = bp.handle_right_type = "AUTO"
    co = bpy.data.objects.new("CamPath", cu); bpy.context.collection.objects.link(co)
    fp = cam.constraints.new("FOLLOW_PATH"); fp.target = co; fp.use_curve_follow = False
    cu.eval_time = 0; cu.keyframe_insert("eval_time", frame=frames[0])
    cu.eval_time = cu.path_duration; cu.keyframe_insert("eval_time", frame=frames[1])
    return co
```
(With FOLLOW_PATH, camera `location` should be (0,0,0); the constraint offsets by the path.)

**Handheld noise** — F-curve Noise modifier on camera rotation & slightly location. Typical values (rotation in radians): `scale` (period in frames) 20–40, `strength` 0.004–0.012 (≈0.25°–0.7°), `depth` 1–2, `phase` unique per axis; location strength 0.003–0.01 m. Add slow drift: second modifier scale 100, strength 0.01. Because 5.0 slotted actions removed `action.fcurves`, use helper:

```python
def iter_fcurves(id_block):
    """Works on 4.x (Action.fcurves) and 5.x (slotted actions: layers/strips/channelbags)."""
    ad = id_block.animation_data
    if not ad or not ad.action: return
    act = ad.action
    if hasattr(act, "fcurves"):
        yield from act.fcurves; return
    slot = getattr(ad, "action_slot", None)
    for layer in act.layers:
        for strip in layer.strips:
            cb = strip.channelbag(slot) if slot else None
            if cb: yield from cb.fcurves

def add_handheld(cam, frames=(1,240), rot_strength=0.006, loc_strength=0.004, period=28, seed=1):
    # ensure the channels exist (a keyframe on each channel at start)
    cam.keyframe_insert("rotation_euler", frame=frames[0]); cam.keyframe_insert("location", frame=frames[0])
    for fc in iter_fcurves(cam):
        if fc.data_path not in ("rotation_euler", "location"): continue
        m = fc.modifiers.new("NOISE")
        m.scale = period * (1 + 0.15*fc.array_index); m.phase = seed*7.3 + fc.array_index*3.1; m.depth = 1
        m.strength = rot_strength if fc.data_path == "rotation_euler" else loc_strength
```
Caveat: with a Track-To constraint the camera rotation noise is overridden — apply noise to the **camera parent empty** or to the **look-at target's location** (strength 0.02–0.05 m) instead. Best: parent the camera to an empty "Shake" and add noise on the empty's rotation.

Rig vocabulary: dolly (location X/Y), crane (Z + arm rotation), orbit, push-in (+ slight focal-length increase for dolly-zoom: animate `lens` while moving opposite), rack focus (key `dof.focus_distance` or move focus empty between subjects), whip pan (rotation with fast ease, motion blur on).

---

## 8. Characters

### 8.1 Getting a rigged character

| Route | Result | Automatable | Quality | Notes |
|---|---|---|---|---|
| Quaternius / Kenney / Poly Haven rigged models (CC0) | Rigged FBX/GLB with animations | Yes (direct download) | Stylised low-poly, ok | Cheapest, safest |
| Mixamo (Adobe) | Auto-rigged humanoid FBX + 2,000+ animations | Semi (unofficial API; account/token) | Good body motion; no face/finger detail control; Mixamo rig bones named `mixamorig:Hips` | Download as FBX (`With Skin` once, then `Without Skin` per anim) |
| Rigify (Blender) | Control rig on a metarig you fit | Yes — `bpy.ops.object.armature_human_metarig_add()` + align bones to mesh + `bpy.ops.pose.rigify_generate()` | Full IK/FK, face rig | Needs mesh-specific bone fitting — the hard part for agents |
| AccuRIG (Reallusion, free) | Auto-rig of arbitrary mesh to game-ready skeleton | GUI app (not headless) | Good | Not agent-friendly |
| AI rigging (Meshy / Tripo auto-rig, UniRig, Anything World) | Rigged GLB | Via API | Humanoid biped mostly; skinning weights mediocre at shoulders | Test with an extreme pose |
| Auto-weights | `bpy.ops.object.parent_set(type='ARMATURE_AUTO')` | Yes | Works for clean, watertight, separated-limb meshes; fails on tri-soup/AI meshes | Fix with Voxel Heat Diffuse (add-on) or Data Transfer weights from a template |
| Character creators (Character Creator 4, MB-Lab, Human Generator, MPFB2 (MakeHuman)) | Fully rigged realistic humans | MPFB2/MB-Lab add-on usable via bpy | Best realism for humans with face rig & shape keys | Add-on setup; licences: MPFB2 CC0 output |

**Agent limitations (be honest):** bone placement for novel meshes, weight painting, and facial deformation quality are the weakest links. For video, prefer **pre-rigged humanoids + library animations**; keep characters at medium distance; avoid extreme close-ups unless asset is high quality.

### 8.2 Mixamo automation

- No official API. Community tools (e.g. `mixamo_anims_downloader`, `mixamo-cli`-style Python projects) call `https://www.mixamo.com/api/v1/...` with an `Authorization: Bearer <token>` from a logged-in browser session: `GET /products?...` (search), `POST /animations/export` (queue), poll `GET /characters/{id}/monitor` for the download URL. Works but is against the spirit of ToS if abused, tokens expire (~hours), CAPTCHA/login blocks headless login. **Recommendation:** pre-download a curated animation pack manually or once (idle, walk, run, talk, sit, wave, jump, dance) with `Without Skin` at 30 fps and store in the asset library; the agent only retargets.
- Import: `bpy.ops.import_scene.fbx(filepath=..., use_anim=True, automatic_bone_orientation=True)` (FBX importer is core; in 5.x still `import_scene.fbx`; new faster importer in 5.x `[K·V3]`). Use `ignore_leaf_bones=True`.
- Scale pitfall: Mixamo FBX often arrives at 100× (cm) — check armature `dimensions`; apply scale 0.01 or set importer `global_scale`.

### 8.3 Applying/retargeting animation

- **Same skeleton (Mixamo → Mixamo character):** assign action to armature: `arm.animation_data_create(); arm.animation_data.action = bpy.data.actions['Walking']`. In 5.0, actions are **slotted** — after importing, use `arm.animation_data.action_slot = action.slots[0]` if not auto-assigned `[K·V3]`.
- **Different skeleton:** Rigify/Mixamo retarget add-ons (Rokoko Studio Live add-on retargeting, "Auto-Rig Pro" paid, "Blender Animation Retargeting" built into 4.x? no) or code approach: map bones by name table, per-frame copy world-space pose via `COPY_ROTATION`/`COPY_TRANSFORMS` constraints on target bones then `bpy.ops.nla.bake(frame_start, frame_end, only_selected=True, visual_keying=True, clear_constraints=True, bake_types={'POSE'})`.
- **Root motion/foot sliding:** loop walks in place and move the armature object along a path at stride-matched speed (walk speed ≈ 1.4 m/s; Mixamo "Walking" ~ one stride per 1 s: tune by foot-lock test). Use NLA strips to blend (idle→walk) with `strip.blend_in = 5`.
- **Looping:** Cycles modifier on fcurves (`fc.modifiers.new('CYCLES')`).

### 8.4 Faces: shape keys and lip-sync

- Shape keys: `ob.shape_key_add(name="Basis")`, `ob.shape_key_add(name="smile")`; set `kb.value` keyframes; ARKit/VRM/MPFB2 characters ship with expression sets (jawOpen, mouthSmile, eyeBlink…). Generated blink: keyframe `eyeBlinkLeft/Right` 0→1→0 over 4 frames every 3–5 s ± random.
- **Rhubarb Lip Sync (Daniel Wolf):** CLI, input WAV/OGG + optional dialog text → TSV/JSON cues with 9 mouth shapes (A–F basic + G,H extended, X rest) at 100 Hz. Map to shape keys (A=MBP closed, B=slightly open/teeth, C=open, D=wide, E=rounded, F=puckered "OO", G=F/V (teeth on lip), H=L, X=rest):
```python
import json, subprocess
def rhubarb_cues(wav, dialog_txt=None):
    cmd = ["rhubarb", "-f", "json", "--extendedShapes", "GHX", wav] + (["-d", dialog_txt] if dialog_txt else [])
    return json.loads(subprocess.check_output(cmd))["mouthCues"]     # [{start,end,value}]
def apply_visemes(ob, cues, mapping, fps=24):
    keys = ob.data.shape_keys.key_blocks
    for c in cues:
        f = round(c["start"]*fps) + 1
        for name in set(mapping.values()):
            keys[name].value = 1.0 if name == mapping[c["value"]] else 0.0
            keys[name].keyframe_insert("value", frame=f)
```
- Alternatives: NVIDIA Audio2Face (GPU, outputs blendshape curves), OVR/Oculus lipsync, Papagayo, or driving jaw bone rotation from audio amplitude (`bpy.ops.graph.sound_to_samples` / baked sound to F-curve) as a quick fallback.
- Eye/gaze: Track-To/Damped Track on eye bones to a target empty; micro saccades with Noise modifier strength 0.01 scale 6.

### 8.5 Crowds

- **Instance a few animated characters** (5–10 variants) with randomised NLA time offset (`strip.frame_start` shifts) & material tints; place via Poisson sampling in code; use `Linked duplicate` of armature+mesh. For 100+ extras: GN instancing of baked **vertex-animation** is not available built-in; alternatives: **Golaem-like** add-ons (paid), "Blender Crowd Sim"/Boids particle system with collection instances (static poses — sliding). Keep extras low-poly and far away; use motion blur and DOF to hide shortcuts. 5.2 node-based physics `[E2·V3·2026-12]` may help but unproven for crowds.

---

## 9. Verification Loop (how the agent checks its own work)

### 9.1 Multi-view preview contact sheet

```python
def render_preview(scene, cam, path, res=(640,360), samples=24, engine="CYCLES"):
    set_engine(scene, engine)
    scene.render.resolution_x, scene.render.resolution_y = res; scene.render.resolution_percentage = 100
    if engine == "CYCLES":
        scene.cycles.samples = samples; scene.cycles.use_denoising = True
        try: scene.cycles.denoiser = "OPENIMAGEDENOISE"
        except Exception: pass
    else:
        scene.eevee.taa_render_samples = samples
    scene.camera = cam
    scene.render.image_settings.file_format = "PNG"; scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)

def multi_view(scene, shots, outdir):
    """shots: list of (name, camera_object). Returns paths; make contact sheet with PIL afterwards."""
    paths = []
    for name, cam in shots:
        p = pathlib.Path(outdir)/f"prev_{name}.png"; render_preview(scene, cam, p); paths.append(p)
    return paths
```
Contact sheet (PIL, outside Blender): paste 3–6 previews into a grid, label them, then **view the PNG with the image-reading tool** and answer a fixed rubric: (1) subject readable? (2) lighting direction/mood right? (3) scale/proportion believable? (4) obvious defects: floating objects, intersections, stretched textures, default grey, blown highlights, black crushed areas, noise/fireflies? (5) composition: thirds, depth layers, horizon? (6) any repetition visible (tiling, identical instances)? Then produce a bulleted fix list and apply.

Standard verification cameras: `hero` (planned shot), `wide` (3/4 high overview 30–45° down), `top` (orthographic plan for layout/overlaps), `eye` (1.6 m human eye walking through), plus a **turntable** of any generated asset.

### 9.2 Quantitative checks (see §12 `scene_report`)

- Poly/vertex counts per object and total (evaluated, with modifiers): warn > 5 M tris for preview; instance count.
- Missing textures: `img.packed_file is None and not os.path.exists(bpy.path.abspath(img.filepath))` or `img.size == (0,0)`.
- Default materials: objects with no material slots or `Principled` with default (0.8,0.8,0.8) base colour and roughness 0.5 and no links.
- Scale sanity: bounding-box dimensions outside [0.001, 1000] m; characters 1.4–2.1 m; doors ~2 m.
- Unapplied scale (non-1 scale on mesh with bevel), negative scale, flipped normals (face normal vs center-outward dot product), non-manifold (for solid props), loose verts.
- Objects below ground / floating (min Z vs ground height), interpenetration (BVH overlap test with `mathutils.bvhtree`).
- Camera frustum: `bpy_extras.object_utils.world_to_camera_view` for key subjects, ensure within [0,1] and not occluded (ray cast from camera to subject).
- Lights: total emissive/lamp energy; black render check (mean pixel luminance of preview 0.08–0.6 sRGB; clipped fraction < 2 %).
- Render time budget: measure preview time ×(final samples/preview samples)×(res ratio²).

### 9.3 Failure → fix mapping

| Symptom in preview | Likely cause | Fix |
|---|---|---|
| Black frame | no lights / world strength 0 / camera inside object | check `scene.world`, add sun/HDRI, clip_start |
| Fireflies | glossy+light from small bright lights, caustics | `sample_clamp_indirect=5–10`, roughness min 0.05, larger lights, more denoise |
| Plastic/CGI look | uniform roughness, perfect edges, no bevel | add §5.3 layers, bevels 2–5 mm, bump, dust |
| Flat lighting | HDRI only, overcast | add key sun/area with angle 1–3°, rim light, contrast look |
| Scale feels toy | missing size cues/DOF too strong, objects too clean | match real dims, DOF f/4+, add small clutter |
| Texture stretched | no UV / no unwrap on procedural meshes | `bpy.ops.uv.smart_project()` (edit mode) or object/box mapping |
| Banding in sky/fog | 8-bit output | render EXR/16-bit PNG, add film grain |
| Z-fighting | coplanar | offset by 1 mm or boolean-union |
| Black patches on glass | max transmission bounces too low | `transmission_bounces ≥ 8` |
| Noisy interior | indirect-only light | portals, light tree, raise samples, clamp, denoise, add fill |

---

## 10. Animation From Code

### 10.1 Keyframes and interpolation

```python
def key(obj, path, value, frame, index=-1, interp="BEZIER", easing="AUTO"):
    setattr(obj, path, value) if index == -1 else None
    obj.keyframe_insert(path, index=index, frame=frame)

def set_interpolation(id_block, interp="BEZIER", easing=None, handle="AUTO_CLAMPED"):
    for fc in iter_fcurves(id_block):
        for kp in fc.keyframe_points:
            kp.interpolation = interp                      # CONSTANT LINEAR BEZIER SINE QUAD CUBIC QUART QUINT EXPO CIRC BACK BOUNCE ELASTIC
            if easing: kp.easing = easing                  # AUTO EASE_IN EASE_OUT EASE_IN_OUT
            kp.handle_left_type = kp.handle_right_type = handle
```
- Movement feel: ease in-out (`BEZIER` auto-clamped) for camera dollies; `LINEAR` for orbits/rotation loops; `BACK`/`ELASTIC`/`BOUNCE` for overshoot (props, UI-like), `EXPO` ease-out for punchy arrivals.
- Frame rate: `scene.render.fps=24` (cinematic) / 30 / 60; `fps_base=1.0`; `frame_start/end`.
- 5.0 slotted actions: `obj.keyframe_insert` still works; direct `action.fcurves` access is gone `[E2·V2·2026-12]` (removed: fcurves, groups, id_root) — use `iter_fcurves` and, if needed, `action.layers/strips/channelbag`.
- Drivers: `fc = obj.driver_add("location", 2); fc.driver.type='SCRIPTED'; fc.driver.expression = "sin(frame/10)*0.2"` — scripted-expression drivers need Auto-Run Python Scripts enabled; in `blender -b` simple expressions (using `frame`, math) run through the safe simple-expression evaluator without needing auto-exec.
- **NLA:** `track = ad.nla_tracks.new(); strip = track.strips.new("walk", start_frame, action)`; `strip.repeat`, `strip.blend_in/out`, `strip.use_sync_length`, extrapolation `HOLD_FORWARD`.
- **Procedural animation via drivers/modifiers on F-curves** (Cycles/Noise/Generator) beats keyframing hundreds of values: flickering lights (Noise modifier on `energy`, strength 0.2×energy, scale 3 frames), flames, wind sway, hand-held.

### 10.2 Physics

| System | Setup | Bake / notes |
|---|---|---|
| Rigid body | `bpy.ops.rigidbody.world_add()`, then `bpy.ops.rigidbody.object_add(type='ACTIVE')` per object (context needed: `with ctx.temp_override(object=ob): ...`); `ob.rigid_body.mass`, `friction`, `collision_shape='CONVEX_HULL'/'MESH'`, passive ground | `scene.rigidbody_world.point_cache.frame_start/end`; bake `bpy.ops.ptcache.bake_all(bake=True)`; for rendering without bake, caches sim on play; to freeze: `bpy.ops.rigidbody.bake_to_keyframes(frame_start, frame_end)` |
| Cloth | `ob.modifiers.new("Cloth","CLOTH")`, `cloth.settings.quality=7`, preset `cotton`: mass 0.3 kg, tension/compression 15, shear 5, bending 0.5; `collision_settings.use_self_collision`; pin group; subdivided mesh (≥ 20×20 per m²) | `bpy.ops.ptcache.bake_all` or step frames via `scene.frame_set` |
| Soft body | `SOFT_BODY` modifier | |
| Fluid (Mantaflow) | Domain: `fluid_type='DOMAIN'`, `domain_type='GAS' or 'LIQUID'`, `resolution_max` 64 preview / 128–256 final, cache dir, `cache_type='ALL'` ; Flow: `fluid_type='FLOW'`, `flow_type='SMOKE'/'FIRE'/'LIQUID'`, `flow_source='MESH'`; Effector | Bake via `bpy.ops.fluid.bake_all()` (needs `temp_override(object=domain)`); heavy: minutes–hours; for smoke use `use_noise=True`, `noise_scale=2`; render with Principled Volume using density/flame/temperature attributes; Cycles recommended |
| Particles | emitter/hair/ boids; physics: `ps.settings.physics_type='NEWTON'`, `effector_weights.gravity` | |
| 5.2 node-based physics | New in 5.2 LTS (Geometry Nodes simulation-style physics) `[E2·V3·2026-12]` | evaluate before relying; API unclear |

Baking rule: **bake everything before final render and before sending to a render farm**; ensure caches live on a shared path (`point_cache.use_disk_cache`, `filepath`) so every worker sees them.

Simulation determinism: set seeds; do not `frame_set` randomly around; for rigid-body, set `scene.frame_set(start)` and iterate.

### 10.3 Procedural motion helpers

```python
def sway(obj, amp_deg=3, period=60, axis=1):
    obj.rotation_mode = "XYZ"; obj.keyframe_insert("rotation_euler", index=axis, frame=1)
    for fc in iter_fcurves(obj):
        if fc.data_path == "rotation_euler" and fc.array_index == axis:
            m = fc.modifiers.new("NOISE"); m.scale = period; m.strength = math.radians(amp_deg); m.depth = 1; m.phase = hash(obj.name) % 100
def flicker(light_obj, base=50, amount=0.25, speed=4):
    light_obj.data.keyframe_insert("energy", frame=1); light_obj.data.energy = base
    ad = light_obj.data.animation_data
    # fcurves for light data (not object): access through iter_fcurves on the data block
    for fc in iter_fcurves(light_obj.data):
        if fc.data_path == "energy":
            m = fc.modifiers.new("NOISE"); m.scale = speed; m.strength = base*amount; m.depth = 2
```

---

## 11. Rendering, Passes, Compositing, Stylised

### 11.1 Passes / AOVs for downstream AI conditioning

Enable on `view_layer` (`bpy.context.view_layer`):

| Pass | Property | Use for AI video |
|---|---|---|
| Depth (Z) | `use_pass_z` | Depth ControlNet/Depth-conditioned video; EXR float, normalise by far clip |
| Mist | `use_pass_mist` + `world.mist_settings` | Normalised 0–1 depth, easier than Z |
| Normal | `use_pass_normal` | Normal conditioning (world-space → convert to camera space) |
| Object Index / Material Index | `use_pass_object_index`, `pass_index` per object | Segmentation masks, region prompts |
| Cryptomatte | `use_pass_cryptomatte_object/material/asset` (`pass_cryptomatte_depth=6`) | Clean AA masks |
| Diffuse/Glossy/etc. | `use_pass_diffuse_color`, `use_pass_combined` | Relighting / compositing |
| Emission, AO, Shadow | `use_pass_emit`, `use_pass_ambient_occlusion`, `use_pass_shadow` (Cycles) | |
| Vector (motion) | `use_pass_vector` (Cycles; disable motion blur) | Optical flow supervision / temporal consistency |
| Line art | Freestyle render layer or Grease Pencil Line Art modifier | Edge/Canny-like control |
| Position, UV | `use_pass_position`, `use_pass_uv` | |

**Simplest robust output:** `scene.render.image_settings.file_format='OPEN_EXR_MULTILAYER'`, `color_depth='16'` (half), `exr_codec='ZIP'/'DWAA'` → one file per frame with all enabled passes in named layers (`ViewLayer.Depth.Z`, `ViewLayer.Normal.X` ...). Decode downstream with OpenEXR/`imageio`/`oiio`. This avoids the compositor File-Output API, which **changed in 5.0 (scene.node_tree deprecated in favour of `scene.compositing_node_group`, File Output node socket API reworked) `[K·V3]`**.

Compositor (when needed) in a version-tolerant way:
```python
def get_comp_tree(scene):
    if hasattr(scene, "compositing_node_group"):       # 5.0+
        if scene.compositing_node_group is None:
            scene.compositing_node_group = bpy.data.node_groups.new("Compositing", "CompositorNodeTree")
        return scene.compositing_node_group
    scene.use_nodes = True
    return scene.node_tree

def add_post(scene, glare=True):
    """5.3: no CompositorNodeComposite; terminate the tree with a Group Output socket 'Image'."""
    nt = get_comp_tree(scene); N, L = nt.nodes, nt.links
    for n in list(N): N.remove(n)
    if not any(i.name == "Image" and i.in_out == "OUTPUT" for i in nt.interface.items_tree if i.item_type == "SOCKET"):
        nt.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    rl = N.new("CompositorNodeRLayers"); out = N.new("NodeGroupOutput")
    last = rl.outputs["Image"]
    if glare:
        g = N.new("CompositorNodeGlare")          # glare_type/quality/size are inputs or props depending on build: probe
        L.new(last, g.inputs["Image"]); last = g.outputs["Image"]
    L.new(last, out.inputs["Image"])
    return nt
```
Because the compositor API is in flux (the 5.0 notes mention removed deprecated compositor nodes `[E2·V2·2026-12]`), keep post-processing in **ffmpeg / OpenCV / Python** on the saved frames when possible: grading (LUT via ffmpeg `lut3d`), bloom (OpenCV blur + screen), vignette, grain (`noise` filter), chromatic aberration (shift channels). That is deterministic and version-proof.

Film look checklist (cheap): subtle bloom/glare on highlights, vignette 10–20 %, grain 2–4 %, slight chromatic aberration on edges (0.5 px), AgX + small S-curve contrast, teal-orange via split-toning (shadows (0.9,1.0,1.1), highlights (1.1,1.0,0.9)).

### 11.2 Motion blur & denoise in animation

- Cycles: `render.use_motion_blur=True`, `render.motion_blur_shutter=0.5` (180° shutter), `cycles.motion_blur_position='CENTER'`. Don't mix with vector pass.
- OIDN temporal flicker: for animations denoise with albedo+normal passes (`denoising_input_passes='RGB_ALBEDO_NORMAL'`), higher samples (≥ 96) and `denoising_prefilter='ACCURATE'`; fixed seed `cycles.seed` constant and `cycles.use_animated_seed=False` for fewer flicker artefacts (but pattern sticks; with denoise usually fine).
- EEVEE: `scene.eevee.use_motion_blur`/`render.use_motion_blur` + `motion_blur_steps`.

### 11.3 NPR / stylised

- **Freestyle:** `scene.render.use_freestyle=True; view_layer.use_freestyle=True; scene.render.line_thickness=1.0`; linesets via `view_layer.freestyle_settings.linesets.new("L")`, `select_silhouette/crease/border=True`, `crease_angle=math.radians(120)`; line style thickness 1.5–3 px, colour black. Works in Cycles and EEVEE (post-process overlay). Freestyle is CPU-bound and can be slow on dense meshes.
- **Grease Pencil Line Art:** add GP object with Line Art modifier (`bpy.ops.object.gpencil_add(type='LRT_SCENE')` in 4.2 and earlier; Grease Pencil v3 (GPv3) in 4.3+/5.x renamed operators `[K·V3]` — `bpy.ops.object.grease_pencil_add(type='LINEART_SCENE')`). Crisper, controllable thickness, more GPU-friendly.
- **Toon shading (EEVEE):** Shader to RGB node → ColorRamp (CONSTANT interpolation, 2–4 stops) → Emission/Mix; Shader to RGB is **EEVEE-only (not Cycles)**. Pair with Freestyle/line art, flat colours, `Look = None`, view transform `Standard`. Cel shadows: key light a single Sun, hard shadows (`ld.angle` ~0, soft shadows off), rim light via Fresnel/Layer Weight ColorRamp.
- Blender 5.x NPR: I found no confirmed major NPR node additions in the 5.0 notes beyond EEVEE changes; do **not** assume new built-in toon features. (Verify: `developer.blender.org/docs/release_notes/5.x/`.)
- Alternative stylised: Workbench engine with `shading.light='FLAT'`, `color_type='MATERIAL'`, cavity/outline (`shading.show_object_outline=True`), `scene.display.shading` — very fast, GL-based.

### 11.4 Render stage code

```python
def configure_final(scene, res=(1920,1080), samples=192, fps=24, frames=(1,240), outdir="/work/out", engine="CYCLES", gpu=True,
                    exr=False, motion_blur=True, film_transparent=False):
    r = scene.render
    set_engine(scene, engine)
    r.resolution_x, r.resolution_y, r.resolution_percentage = res[0], res[1], 100
    r.fps, scene.frame_start, scene.frame_end = fps, frames[0], frames[1]
    r.use_motion_blur = motion_blur; r.motion_blur_shutter = 0.5
    r.film_transparent = film_transparent
    r.use_persistent_data = True
    if hasattr(r, "compositor_device"): r.compositor_device = "CPU"   # 5.x default GPU compositor aborts the process headless w/o EGL [T]
    r.image_settings.file_format = "OPEN_EXR_MULTILAYER" if exr else "PNG"
    r.image_settings.color_depth = "16"
    if not exr: r.image_settings.color_mode = "RGBA" if film_transparent else "RGB"
    r.filepath = f"{outdir}/frame_"
    if engine == "CYCLES":
        c = scene.cycles
        if gpu: enable_cycles_gpu()
        c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.01
        c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.denoising_input_passes = "RGB_ALBEDO_NORMAL"
        c.max_bounces = 10; c.diffuse_bounces = 3; c.glossy_bounces = 4; c.transmission_bounces = 8; c.volume_bounces = 2
        c.sample_clamp_indirect = 8; c.caustics_reflective = c.caustics_refractive = False
        c.use_light_tree = True
        if hasattr(c, "denoising_use_gpu"): c.denoising_use_gpu = True
    else:
        e = scene.eevee; e.taa_render_samples = max(64, samples//2)
        if hasattr(e, "use_raytracing"): e.use_raytracing = True
    set_color_management(scene, "AgX")
```

### 11.5 Timing estimates (rough; measure on target hardware)

| Scene | Hardware | Cycles 1080p, 128 spp + OIDN | EEVEE 1080p |
|---|---|---|---|
| Interior, 200k tris, 1 HDRI | 8-core CPU | 60–240 s/frame | 5–20 s (GPU), 30–120 s (llvmpipe) |
| Same | RTX 4090/OptiX | 4–15 s/frame | 0.5–3 s |
| Outdoor with 1 M scattered instances + fog | 8-core CPU | 3–10 min | n/a |
| Same | RTX 4090 | 15–60 s | 2–8 s |
Strategy: 240 frames × 20 s = 80 min on one GPU. Prefer EEVEE for bulk animation, Cycles for stills/hero shots. Split frame ranges across workers (`-s/-e`) and render into a shared dir; use `use_persistent_data` and `--cycles-device`.

---

## 12. Code Library (reusable functions)

> Test status: every function listed in §19 "Tested-code inventory" was executed on bpy 5.3.1 and fixed where it failed `[T·V2·bpy5.3.1]`; network downloaders, Rhubarb, GPU enable, physics, EEVEE and rigging snippets are **untested**. A second, independently tested library lives at `video-studio/tools/blender/studio_bpy.py`.

> Put these in one module `studio_lib.py` imported by stage scripts (`sys.path.insert(0, dir)`), keep each function pure-data-API.

```python
# ---------- studio_lib.py (core utilities) ----------
import bpy, bmesh, math, os, sys, json, pathlib, random
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view

def argv():
    return sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []

def reset_scene(units="METRIC"):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.unit_settings.system = units; s.unit_settings.scale_length = 1.0
    return s

def collection(name, parent=None):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    p = parent or bpy.context.scene.collection
    if c.name not in p.children: p.children.link(c)
    return c

def move_to(obj, coll):
    for c in list(obj.users_collection): c.objects.unlink(obj)
    coll.objects.link(obj)

# ---------- importing ----------
def import_model(path, target_height=None, collection_name="Imported", origin="BOTTOM"):
    """Import glb/gltf/fbx/obj/blend(append objects). Returns list of top-level objects, normalised."""
    path = str(path); ext = os.path.splitext(path)[1].lower()
    before = set(bpy.data.objects)
    if ext in (".glb", ".gltf"): bpy.ops.import_scene.gltf(filepath=path)
    elif ext == ".fbx": bpy.ops.import_scene.fbx(filepath=path, ignore_leaf_bones=True, automatic_bone_orientation=True)
    elif ext == ".obj":
        (bpy.ops.wm.obj_import if hasattr(bpy.ops.wm, "obj_import") else bpy.ops.import_scene.obj)(filepath=path)
    elif ext == ".usd" or ext == ".usdc" or ext == ".usdz": bpy.ops.wm.usd_import(filepath=path)
    elif ext == ".blend":
        with bpy.data.libraries.load(path, link=False) as (src, dst): dst.objects = src.objects
        for o in dst.objects:
            if o: bpy.context.scene.collection.objects.link(o)
    new = [o for o in bpy.data.objects if o not in before]
    coll = collection(collection_name)
    for o in new: move_to(o, coll)
    roots = [o for o in new if o.parent is None]
    # bounding box in world space
    pts = [o.matrix_world @ Vector(c) for o in new if o.type == "MESH" for c in o.bound_box]
    if pts and target_height:
        h = max(p.z for p in pts) - min(p.z for p in pts)
        if h > 1e-6:
            k = target_height/h
            for r in roots: r.scale *= k
            bpy.context.view_layer.update()
    return roots

def place(obj, loc=(0,0,0), rot_z_deg=0, scale=1.0, on_ground_z=None):
    obj.location = loc; obj.rotation_euler[2] = math.radians(rot_z_deg); obj.scale = (scale,)*3
    if on_ground_z is not None:
        bpy.context.view_layer.update()
        pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
        obj.location.z += on_ground_z - min(p.z for p in pts)

def ground_raycast(ground, x, y, z0=1000):
    dg = bpy.context.evaluated_depsgraph_get()
    hit, loc, nrm, idx, ob, mw = bpy.context.scene.ray_cast(dg, Vector((x, y, z0)), Vector((0,0,-1)))
    return (loc, nrm) if hit else (None, None)

def poisson_points(n, area, min_dist, seed=0, avoid=()):
    """Simple dart-throwing Poisson in rect area=(xmin,ymin,xmax,ymax)."""
    rnd = random.Random(seed); pts = []; tries = 0
    while len(pts) < n and tries < n*60:
        tries += 1
        p = (rnd.uniform(area[0], area[2]), rnd.uniform(area[1], area[3]))
        if all((p[0]-q[0])**2 + (p[1]-q[1])**2 >= min_dist**2 for q in pts) and \
           all((p[0]-a[0])**2 + (p[1]-a[1])**2 >= a[2]**2 for a in avoid):
            pts.append(p)
    return pts

def dress_set(asset_paths, ground, n=40, area=(-30,-30,30,30), min_dist=2.0, scale_rng=(0.8,1.2), seed=1, coll="Props"):
    """Place n instances of imported assets on the ground using raycasts (random assets, rotation, scale)."""
    rnd = random.Random(seed); templates = []
    for p in asset_paths:
        roots = import_model(p, collection_name="_templates")
        templates.append(roots)
    for (x, y) in poisson_points(n, area, min_dist, seed):
        roots = rnd.choice(templates)
        loc, nrm = ground_raycast(ground, x, y)
        if loc is None: continue
        for r in roots:
            ob = r.copy()
            if r.data: ob.data = r.data               # linked-data instance (cheap)
            bpy.context.scene.collection.objects.link(ob)
            ob.location = loc; ob.rotation_euler[2] = rnd.uniform(0, math.tau)
            ob.scale = (rnd.uniform(*scale_rng),)*3
    bpy.data.collections["_templates"].hide_render = True; bpy.data.collections["_templates"].hide_viewport = True
# (template children hierarchies need parent re-linking; for multi-object assets prefer collection instances:
#  inst = bpy.data.objects.new("inst", None); inst.instance_type='COLLECTION'; inst.instance_collection = asset_collection)

# ---------- reports ----------
def scene_report(scene=None, cam=None):
    scene = scene or bpy.context.scene
    dg = bpy.context.evaluated_depsgraph_get()
    rep = {"version": bpy.app.version_string, "objects": 0, "tris": 0, "verts": 0, "instances": 0,
           "missing_textures": [], "no_material": [], "default_mat": [], "bad_scale": [], "neg_scale": [], "nonuniform_scale": []}
    for inst in dg.object_instances:
        if inst.is_instance: rep["instances"] += 1
    for ob in scene.objects:
        if ob.type != "MESH": continue
        rep["objects"] += 1
        eo = ob.evaluated_get(dg); me = eo.to_mesh()
        me.calc_loop_triangles(); rep["tris"] += len(me.loop_triangles); rep["verts"] += len(me.vertices); eo.to_mesh_clear()
        if not ob.material_slots or all(s.material is None for s in ob.material_slots): rep["no_material"].append(ob.name)
        d = ob.dimensions
        if max(d) > 1000 or (max(d) < 0.001 and max(d) > 0): rep["bad_scale"].append((ob.name, tuple(round(x,4) for x in d)))
        if min(ob.scale) < 0: rep["neg_scale"].append(ob.name)
        if max(ob.scale)/max(min(map(abs, ob.scale)), 1e-9) > 1.001: rep["nonuniform_scale"].append(ob.name)
    for m in bpy.data.materials:
        if not m.use_nodes or not m.users: continue
        b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if b and not any(i.is_linked for i in b.inputs) and tuple(round(c,2) for c in b.inputs["Base Color"].default_value[:3]) == (0.8,0.8,0.8):
            rep["default_mat"].append(m.name)
    for im in bpy.data.images:
        if im.source == "FILE" and not im.packed_file and not os.path.exists(bpy.path.abspath(im.filepath)):
            rep["missing_textures"].append(im.filepath)
    if cam:
        vis = []
        for ob in scene.objects:
            if ob.type == "MESH":
                c = world_to_camera_view(scene, cam, ob.matrix_world.translation)
                if 0 <= c.x <= 1 and 0 <= c.y <= 1 and c.z > 0: vis.append(ob.name)
        rep["visible_objects_from_camera_center"] = len(vis)
    rep["lights"] = [(o.name, o.data.type, round(o.data.energy, 1)) for o in scene.objects if o.type == "LIGHT"]
    rep["world"] = scene.world.name if scene.world else None
    return rep

def check_or_raise(rep, max_tris=8_000_000):
    errs = []
    if rep["missing_textures"]: errs.append(f"missing textures: {rep['missing_textures'][:5]}")
    if rep["tris"] > max_tris: errs.append(f"too many tris {rep['tris']}")
    if not rep["lights"] and not rep["world"]: errs.append("no light source")
    if rep["no_material"]: errs.append(f"{len(rep['no_material'])} objects without material (e.g. {rep['no_material'][:3]})")
    if errs: print("QA WARN:", json.dumps(errs, indent=1))
    return errs

# ---------- manifest ----------
def record_asset(manifest_path, **kw):
    p = pathlib.Path(manifest_path); data = json.loads(p.read_text()) if p.exists() else []
    data.append(kw); p.write_text(json.dumps(data, indent=1))
# e.g. record_asset("assets_manifest.json", id="rock_boulder_01", source="polyhaven", licence="CC0", url="...")
```

Contact-sheet code (run in system Python, not in Blender):
```python
from PIL import Image, ImageDraw
def contact_sheet(paths, out, cols=2, label=True):
    ims = [Image.open(p).convert("RGB") for p in paths]; w, h = ims[0].size
    rows = (len(ims)+cols-1)//cols; sheet = Image.new("RGB", (cols*w, rows*h))
    for i, im in enumerate(ims):
        sheet.paste(im, ((i%cols)*w, (i//cols)*h))
        if label: ImageDraw.Draw(sheet).text(((i%cols)*w+8, (i//cols)*h+8), paths[i].stem, fill=(255,255,0))
    sheet.save(out)
```

Image sanity (exposure/clipping) check:
```python
import numpy as np
def image_stats(path):
    a = np.asarray(Image.open(path).convert("L"), dtype=float)/255
    return {"mean": a.mean(), "p1": np.percentile(a,1), "p99": np.percentile(a,99), "clipped_white": (a>0.98).mean(), "crushed_black": (a<0.02).mean()}
# Targets: mean 0.15–0.5 (night scenes 0.05–0.2), clipped_white < 0.02, crushed_black < 0.25 unless intentionally moody.
```

---

## 13. Worked Example — Desert Town at Golden Hour (orchestration outline)

Goal: 12-second establishing shot, 24 fps, 1920×1080 (and a 9:16 variant), camera crane-down + push-in, hero building with a character and distant hills.

**Stage 0 — Plan (director, no code):** shot list, camera positions, time of day (sun elev 6°, azimuth behind-left of camera), asset needs list: sand/dirt/rock/adobe textures, rocks, dead trees/cacti, wooden crates, barrels, market stalls, a well, buildings (adobe, modular), dry grass, hills, a Mixamo-style villager, sky HDRI (fallback), dust haze.

**Stage 1 — Asset fetch (`fetch_assets.py`):**
```python
tex_ground = ph_texture("aerial_sand", "2k")           # check names via ph_search("textures", q="sand")
tex_rock   = ph_texture("rock_boulder_cracked", "2k")
tex_adobe  = acg_material("Plaster003", "2K")          # ambientCG plaster for adobe
hdri       = ph_hdri("kloofendal_48d_partly_cloudy_puresky", "2k")   # fallback; or use procedural sky
models     = [ph_model(i, "1k") for i in ("wooden_crate_01","barrel_02","boulder_01", "dead_tree_trunk")]  # verify IDs via ph_search
record_asset("assets_manifest.json", ...)
```
(Always verify IDs by `ph_search`; names above are examples to be resolved at runtime. Fail soft: if a model is missing, drop to procedural fallback.)

**Stage 2 — Layout (`stage_01_layout.py`):**
1. `reset_scene()`, units metric. Collections: `Terrain`, `Buildings`, `Props`, `Vegetation`, `Characters`, `Lights`, `Cameras`.
2. `terrain(size=300, res=384, height=25, flat_radius=45)` + material: sand `pbr_material` with `scale=0.15` and anti-tile; rock on slopes: mix via slope mask (Normal.z) and height; subtle **displacement** by bump.
3. Town layout: street grid on flat area; for each plot call `building()` (bmesh module: box footprint 6–10 × 5–8 m, 1–2 floors 3 m; inset windows 1.0×1.4 m; doorway; flat roof parapet; random ±5° yaw and ±0.3 m height; add wooden beams (extruded boxes) protruding at roof; apply `finish()` bevel 0.03 + adobe material with per-object colour variation). Place 12–18 buildings with Poisson/ grid jitter; leave a plaza with a well (lathe + cylinder + beam).
4. Dress: `dress_set(models, terrain, n=120, area=town_area, min_dist=1.2)` for crates/barrels/boulders around buildings; `scatter_on(terrain, rocks_coll, density=0.05)`; sparse dry grass/cacti scatter with density by slope & distance from town centre; telephone poles/ropes along street (Curve + Array); banners/cloth (Cloth sim baked or simple wave deform).
5. Hills: second terrain ring (low-res, big) with fog-matched colour; distant mountain silhouette plane layers (atmospheric perspective via mist/volume).
6. Character: import rigged villager FBX (Mixamo/Quaternius), set height 1.75, add idle animation via NLA loop, place near the well facing camera 3/4.

**Stage 3 — Lighting (`stage_02_light.py`):**
- `set_sky(elev=6°, azimuth chosen to be ~120° from camera forward, dust=2.5, strength=1.0)` + matching Sun lamp (strength 4.5, colour (1.0,0.6,0.3), angle 1.5°) (esp. for EEVEE); fill = sky; subtle rim from low sun; `set_world_fog(density=0.004, colour (1,0.85,0.65), anisotropy 0.5)` for dust haze and god-rays between buildings; practical lights: warm 2700 K point lights inside 2–3 windows (energy 40 W) + emissive material; add dust particle volume near camera? (skip).
- Exposure check: preview must have sun-lit side mean ≈ 0.55–0.7, shadows not black (fill from sky + bounce); adjust `view_settings.exposure`.

**Stage 4 — Camera (`stage_03_cam.py`):**
- `make_camera(lens=28 → push to 40)`, f/5.6 focus on character; path: start high & wide (z 12 m, 60 m back) → descend to eye height 1.7 m approaching the plaza: `camera_on_path` or keyframes with Bezier ease-in-out over frames 1–288; animate `lens` 24→35 for subtle push; `add_handheld` low strength on a Shake empty (strength 0.003) for photographic feel (or none for crane). Rack focus from foreground barrel to villager at 60 % through.
- Vertical variant: second camera object, resolution 1080×1920, `sensor_fit='VERTICAL'`, recompose (tower of buildings), same animation timing.

**Stage 5 — Verify loop:** render 4 preview stills (frame 1, 100, 200, 288) + top view (orthographic) at 640×360 Cycles 24 spp (CPU: ~20–60 s each). `scene_report()` → fix issues. Vision check with rubric. Typical fix list: increase prop density near the camera path, add ground clutter, check shadow direction, reduce banding, ensure villager is on ground and in focus.

**Stage 6 — Final render:** Cycles, GPU if available, 1920×1080, 160 spp, OIDN with albedo/normal, motion blur on, PNG16 sequence + (optional) multilayer EXR with depth/mist/normal/cryptomatte (separate pass for conditioning). Distribute frame ranges across workers. ffmpeg → H.264; apply LUT/vignette/grain in ffmpeg.

**Stage 7 — Output & provenance:** save `.blend`, `assets_manifest.json`, `scene_report.json`, preview sheets, and a log of Blender version & settings.

The same outline for a **cozy room at night:** interior shell from boolean-cut box (windows/door) + baseboards (array/curve) + Poly Haven furniture + books scattered (array with random scale/rotation, procedural book material), warm lamp practicals (2700 K, spot cone with blend 0.5 and area fills), moonlit blue window light via area "portal" outside (colour (0.6,0.7,1.0) 200 W), volumetric haze 0.01 in room (Cycles volume or EEVEE fog), fireplace (flame via Fire flow or animated emission planes + flicker noise), rain on window (normal-map droplets + moving noise), character at sofa with subtle idle & blink; camera 35 mm f/2 slow push-in; exposure +0.5 and heavy DOF.

---

## 14. Blender MCP vs Pure bpy

`ahujasid/blender-mcp` `[E2·V2·2026-12]`: Blender add-on (socket server inside a running Blender) + MCP server (`uvx blender-mcp`); lets Claude run Python in Blender, inspect scene, take viewport screenshots, and use integrations: **Poly Haven** (HDRIs, textures, models; toggle in add-on sidebar), **Sketchfab** (search + download; needs API key), **Hyper3D Rodin** (text/image-to-3D; free trial key with daily limit; own key from hyper3d.ai/fal.ai), **Hunyuan3D** (Tencent Cloud SecretId/SecretKey). Credentials in add-on preferences or env vars (`BLENDERMCP_SKETCHFAB_API_KEY`, `BLENDERMCP_HYPER3D_API_KEY`, Hunyuan keys). A Glama mirror claims the PyPI package is being renamed (`mcp-for-blender`) — confirm on the repo. Forks add Rodin-direct integration (`DeemosTech/blender-mcp-rodin-integration`) and others.

| Aspect | Blender MCP | Pure bpy (`blender -b`) |
|---|---|---|
| Needs GUI/running Blender | **Yes** (add-on socket in a live session) — heavy in containers (needs Xvfb/GPU) | No |
| Determinism / reproducibility | Low (state mutates interactively) | High (script → .blend) |
| Parallel/farm rendering | Hard | Easy (N processes) |
| Feedback loop | Built-in viewport screenshot | Render previews yourself (more reliable) |
| Asset tools | Ready-made (PH/Sketchfab/Rodin/Hunyuan) | Write them (code in §3 — small) |
| Error handling | Python exceptions come back as text; state may be half-applied | Run → crash → rerun clean |
| Context cost | Every tool call round trip through MCP | Single script per stage; cheaper |
| Safety | Executes arbitrary code in your running session | Sandbox it |
| Best for | Interactive co-design with a human at the screen; quick exploration | Production pipeline, CI, automation |

**Recommendation:** Build on pure bpy scripts + the asset helpers here. Optionally keep Blender MCP as a secondary tool for ad-hoc inspection or when the user wants to watch. Use its integration *ideas* (Hyper3D/Hunyuan job → poll → import) but implement via REST in your scripts.

---

## 15. Settings / Parameter Quick Tables

**Resolution presets:** 16:9 1280×720 / 1920×1080 / 2560×1440 / 3840×2160; 9:16 720×1280 / 1080×1920; 1:1 1080×1080; 2.39:1 1920×804; 4:5 1080×1350.

**Cycles quality ladder:** draft (16 spp, 1 bounce diff, denoise) → preview (32) → standard (128) → hero (512). Noise threshold 0.05→0.01→0.005.

**EEVEE caution:** In 5.2 raytracing was reworked → looks can differ from 5.0/5.1; pin Blender version per project.

**Scale cheat sheet (m):** human 1.7 (child 1.1), door 2.05×0.9, ceiling 2.4–2.7, table 0.75, chair seat 0.45, car 4.5×1.8×1.45, street lane 3.5, curb 0.15, tree 6–20, cactus 1–5, brick 0.215×0.065×0.1025, doorknob 1.0 height, coffee mug 0.095 high.

**Stylistic palette rules (Blender Guru style):** limit to 3 hue families; saturation low in large areas, high in focal points; warm-cool contrast (key warm / fill cool); value hierarchy: focal point highest contrast; add atmospheric perspective (distance → lighter, bluer, lower contrast).

**Common numeric gotchas:** light `energy` in W vs Sun in W/m²; area size doubles → 4× less noise vs light intensity unchanged; `shadow_soft_size` for point/spot is radius (m); bevel width in object-space metres (apply scale first); Sky `sun_elevation` is in **radians**; `rotation_euler` radians; `cam.lens` mm; `cam.sensor_width` mm; `dof.aperture_fstop` unit-less.

---

## 16. QA Checklist (before the final render)

**Scene**
- [ ] Blender version recorded; engine set correctly for that version; GPU backend or CPU confirmed.
- [ ] Units metric; objects real-world scale; no unapplied non-uniform scale on beveled objects.
- [ ] ≥ 3 layers of depth (fg/mg/bg) and ≥ 40 distinct objects (or ≥ 5 distinct hero assets + scatter).
- [ ] No default-grey materials; every material has roughness variation + bump/normal where relevant.
- [ ] All textures present & colour spaces correct (colour sRGB; others Non-Color); normal maps GL.
- [ ] Smooth shading + bevels on all hard-surface props; no faceted spheres/cylinders.
- [ ] No floating/intersecting objects; props grounded (raycast); repeated assets varied (rotation, scale, tint).
- [ ] Terrain edge hidden (fog/hills/camera framing); no visible tiling repetition.
- [ ] Licences logged in `assets_manifest.json`; attribution list prepared for CC-BY.

**Lighting**
- [ ] Key/fill/rim or sun+sky logic clear; shadow direction consistent with sun/HDRI.
- [ ] Time-of-day colour temperature coherent; practicals have real lights.
- [ ] Atmosphere (haze) present for outdoor scenes; fog density plausible.
- [ ] Exposure histogram OK (mean 0.15–0.5; clipped < 2 %).

**Camera/animation**
- [ ] Lens, aspect, DOF/focus verified in preview; focus target correct through the move.
- [ ] Easing curves reviewed (no linear robotic dolly unless orbit); no gimbal flips; handheld subtle.
- [ ] Character feet planted; no foot sliding; no T-pose frames; loops seamless.
- [ ] Physics baked; caches on shared path; frame range correct; fps correct.

**Render**
- [ ] Preview sheet from ≥ 3 cameras inspected; scene_report clean.
- [ ] Denoiser on; fireflies clamped; samples sufficient (check a dark/volume region at 100 % crop).
- [ ] Output path/format right (PNG16/EXR); alpha as needed; passes enabled if conditioning needed.
- [ ] Time budget computed from preview timing; frame ranges split across workers.
- [ ] ffmpeg encode verified (pix_fmt yuv420p, fps, audio).

---

## 17. Agent Instructions (operational rules to distil into skills)

0. **5.3.1 headless musts `[T]`:** `addon_utils.enable('cycles')` (pip module); Cycles CPU is the only engine guaranteed in GPU-less containers (EEVEE aborts); `scene.render.compositor_device='CPU'`; GN modifier inputs via `mod.properties.inputs[id]`; bake collections into the Collection Info node; sky `MULTIPLE_SCATTERING`/`aerosol_density`; AgX looks `"AgX - Punchy"`.
1. **Probe first:** run `blender -b --python-expr` to print version, engine enum, available devices, `openimagedenoise`, importers available (gltf/fbx/usd), and whether network is reachable (HEAD to api.polyhaven.com). Choose code paths accordingly; never assume 4.2 vs 5.x names (`BLENDER_EEVEE` vs `_NEXT`, `compositing_node_group`, slotted actions, sky type).
2. **Write scene scripts as stages** with a shared `studio_lib.py`; each stage loads the prior `.blend` and saves a new one; after each stage render a preview and inspect it.
3. **Source order for any asset:** local library cache → Poly Haven → ambientCG → Sketchfab (CC0/BY only; needs token) → procedural → AI generation. Log licence. Download with User-Agent, verify hashes, limit concurrency (≤ 4), cache forever.
4. **Never leave primitives raw:** apply `finish()`; give each object a material from a PBR set or procedural with wear; add clutter/scatter; vary instances.
5. **Lighting decision tree:** exterior → sky or HDRI + matched sun lamp + fog; interior day → HDRI/sky + portals + fill; interior night → practicals + cool window moonlight + haze; product → 3-point area lights on seamless backdrop. Exposure by AgX, not by blowing lights.
6. **Camera decision tree:** establishing = 24–28 mm, f/8, crane/path; character = 50–85 mm, f/2.8, slow push; product = 85–135 mm, orbit; 9:16 = recompose, don't crop.
7. **Characters:** use pre-rigged assets + library animations; verify with a pose test (extreme pose preview). Avoid custom rigging unless time-boxed. Lip-sync via Rhubarb → shape keys.
8. **Physics:** keep small; bake; verify cache; fall back to keyframes for hero motion.
9. **Rendering:** Cycles for stills/hero, EEVEE for bulk/NPR when GL is available; always denoise; render sequences not video; split across workers; save multilayer EXR passes if downstream conditioning is requested.
10. **Self-check:** run `scene_report`, build contact sheet, vision-review with the fixed rubric, fix ≤ 3 iterations, then final. Record a `render_log.json` (version, settings, durations, licences).
11. **Fail-soft:** wrap network/asset/GN steps in try/except with procedural fallbacks; a missing asset must not abort the render; log substitutions.
12. **Do not** rely on UI operators that need an area context (use `context.temp_override`), do not call `bpy.ops` where a data API exists, do not store state in `bpy.context`, do not use deprecated `mesh.use_auto_smooth`, `action.fcurves` (5.0+), legacy compositor `scene.node_tree` (5.0 deprecation), or the `Musgrave` texture node/`Musgrave` legacy texture (removed 4.1; use Noise fBM).
13. **Time-box and report:** state what was built, polycount, render time, what is placeholder.

---

## 18. Surprises & Caveats

- Blender is already at **5.2 LTS** with a big EEVEE raytracing overhaul and node-based physics; EEVEE look differs across 5.0/5.1/5.2 — pin the version.
- **5.0 breaks scripts**: slotted actions (no `action.fcurves`), engine id rename, compositor node/API changes. Several snippets above use runtime guards for this reason.
- AI 3D generators change fast (model versions get deprecated within months); pin by capability, not by version name, and always post-process (decimate, smooth, retexture).
- Fab/Megascans and Mixamo are **not cleanly automatable**; Poly Haven + ambientCG + Sketchfab are the dependable automated sources.
- EEVEE in GPU-less containers is the weak spot; Cycles CPU + OIDN is the dependable fallback.

---

## 19. Tested-code inventory and Gaps & unverified

**Executed on bpy 5.3.1 (pip, CPU container) after fixes — `[T·V2·bpy5.3.1]`:** set_engine, set_color_management, lathe, rounded_box, finish, rock, apply_boolean, terrain (numpy), make_scatter_group/scatter_on (393 instances on 20 m patch; 10k on 100 m), scatter_particles, pbr_material (Color/Rough/Normal/AO/Displacement), add_wear_layer, set_hdri, set_sky, set_world_fog, add_light, three_point, make_camera, orbit_camera, camera_on_path, iter_fcurves, set_interpolation, add_handheld (6 noise modifiers attached), sway, flicker, get_comp_tree/add_post (CPU compositor), configure_final, render_preview (Cycles CPU), scene_report/check_or_raise, import_model (glb round-trip), place, ground_raycast, poisson_points, dress_set, record_asset, key. Bugs found and fixed by the test pass: `bmesh.ops.spin` kwargs, `mathutils.noise.types`, GN modifier input API, Collection-input hang, `ParticleSettings.seed`, Composite node removal, dust->aerosol, look enum.

**Not executed (marked untested):** ph_*/acg_*/sf_* downloaders (network/proxy not exercised; shapes of API JSON from docs/knowledge), rhubarb_cues/apply_visemes (no binary), contact_sheet/image_stats (PIL not in venv; trivial), EEVEE paths (no GL here), GPU enable (`enable_cycles_gpu` — no GPU; falls back to CPU), physics/fluid/cloth bake snippets, Freestyle/Grease Pencil line-art, rigging/Rigify/retarget, orbit/path animation *rendered output* (objects created, motion not visually checked), Infinigen, Mixamo automation, AI-3D vendor APIs, fog/sky/time-of-day numbers (visual tuning not validated by renders).

**Gaps & unverified:**
1. Poly Haven/ambientCG/Sketchfab JSON field names — verify with one live call before relying (`[K·V2]`).
2. Time-of-day preset numbers (§6.2), fog densities (§6.4), light energies — starting points, not measured; validate with preview renders and `image_stats`.
3. Cycles/EEVEE render-time table (§11.5) — estimates `[E5·V3]` except the single tiny-scene CPU measurement.
4. 5.2 node-based physics API, online asset library scripting, GN modifier "properties" semantics for other socket types (object/material/vector) — only float/int tested.
5. Rigify headless generate, Mixamo retarget, shape-key/lip-sync flow — untested; treat as outline.
6. Whether the collection-input hang (C-10-013) reproduces in the official `blender` binary or with the UI-built scene — only pip bpy 5.3.1 tested.
7. AI-3D generator comparative topology quality — no independent benchmark found (only vendor claims and one narrow arXiv paper).
8. EEVEE 5.2 raytracing visual changes vs 5.0/5.1 — release notes only partially read.
9. Licensing summaries (§3.8) are summaries, not legal advice; re-read each licence for commercial release.

## 20. Sources

Fetched/searched in this pass (`[S]` = search result seen; others are authoritative references recalled from knowledge and should be re-checked when implementing):

1. Blender 5.0 EEVEE release notes — https://developer.blender.org/docs/release_notes/5.0/eevee/ [S]
2. Blender 5.0 Cycles release notes — https://developer.blender.org/docs/release_notes/5.0/cycles/ [S]
3. Blender 5.0 Core release notes — https://developer.blender.org/docs/release_notes/5.0/core/ [S]
4. Blender Python API change log (5.0) — https://docs.blender.org/api/5.0/change_log.html [S]
5. Blender 5.2 Python API notes — https://developer.blender.org/docs/release_notes/5.2/python_api/ [S]
6. Blender 5.2 EEVEE notes — https://developer.blender.org/docs/release_notes/5.2/eevee/ [S]
7. Blender API current change log — https://docs.blender.org/api/current/change_log.html [S]
8. Digital Production, Blender 5.2 LTS (node physics) — https://digitalproduction.com/2026/07/21/blender-5-2-lts-lands-with-node-physics/ [S]
9. Phoronix, Blender 5.2 released — https://phoronix.com/news/Blender-5.2-Released [S]
10. Linuxiac, 5.2 LTS node-based physics & online asset libraries — https://linuxiac.com/?p=215993 [S]
11. CG Channel, Blender 5.0 — https://www.cgchannel.com/?p=171940 [S]
12. Digital Production, Blender 5.0 — https://digitalproduction.com/2025/11/20/blender-5-0-its-here/ [S]
13. PyPI bpy — https://pypi.org/project/bpy/ and https://pypi.org/project/bpy/5.0.0/ [S]
14. Older bpy wheels — https://download.blender.org/pypi/bpy/ [S, via PyPI text]
15. Blender as a Python Module (docs) — https://docs.blender.org/api/4.0/info_advanced_blender_as_bpy.html [S]
16. blender-python-stubs — https://pypi.org/project/blender-python-stubs/ [S]
17. Poly Haven Public API — https://github.com/Poly-Haven/Public-API [S]
18. Poly Haven OpenAPI — https://api.polyhaven.com/api-docs/swagger.json [S]
19. polydown (community downloader) — https://github.com/agmmnn/polydown [S]
20. ahujasid/blender-mcp — https://github.com/ahujasid/blender-mcp [S]
21. DeemosTech Rodin MCP integration — https://github.com/DeemosTech/blender-mcp-rodin-integration [S]
22. Scenario, comparing generative 3D models — https://help.scenario.com/en/articles/comparing-generative-3d-models/ [S]
23. Meshy comparison page (vendor) — https://www.meshy.ai/compare [S]
24. Hunyuan3D 2.0 paper — https://arxiv.org/html/2501.12202v3 [S]
25. Meshy × Poly Haven plugin docs — https://docs.meshy.ai/en/webapp/plugins/meshy-dcc/poly-haven [S]
26. Blender Python API reference — https://docs.blender.org/api/current/
27. Blender manual (Cycles, EEVEE, Shader nodes, Geometry Nodes, Rigify) — https://docs.blender.org/manual/en/latest/
28. ambientCG API — https://ambientcg.com/api/v2/ (docs: https://docs.ambientcg.com/api/)
29. Sketchfab Data/Download API — https://docs.sketchfab.com/data-api/v3/
30. Rhubarb Lip Sync — https://github.com/DanielSWolf/rhubarb-lip-sync
31. Infinigen (Princeton) — https://github.com/princeton-vl/infinigen
32. Mixamo — https://www.mixamo.com ; Kenney — https://kenney.nl/assets ; Quaternius — https://quaternius.com
33. Blender Extensions platform — https://extensions.blender.org
34. TRELLIS.2 — https://github.com/microsoft/TRELLIS ; Hunyuan3D — https://github.com/Tencent-Hunyuan/Hunyuan3D-2
35. Blender Guru (Andrew Price) realism/lighting/composition guidance — https://www.blenderguru.com

**Not verified in this pass (flagged `[K·V3]` in text):** exact 5.x names for compositor File Output/Glare inputs, Sky Texture multiple-scattering enum, Grease Pencil v3 operator names, FBX importer changes, AgX look names, `is_portal` path, 5.2 node-physics API, Geometry Nodes modifier property access change in 5.2. Run the probe script (§17.1) and unit-test each helper on the target Blender before production use.
