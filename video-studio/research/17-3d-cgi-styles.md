# 17 — Catalogue of 3D / CGI Motion Styles with Reproduction Specs

Scope: Blender (bpy, Cycles/EEVEE) first, Three.js/R3F second, AI-assist third. Date: December 2026.
Evidence tags follow 00-methodology/RESEARCH-METHOD.md §2: [T·V2·bpy5.3.1] = tested locally; [E2·V2·2026-12] = official docs fetched; [E4·V2] = practitioner consensus (not re-fetched); [E5·V2] = single/vendor/trend claim, usable only as an overridable default; [K·V2] = background knowledge, unverified. Untagged numeric recipe values inside style cards are [E4·V2] practitioner defaults unless stated otherwise (tune with a test frame).
Method note: live web verification was limited (Blender 5.0 release notes, FOOH industry coverage, Principled BSDF manual). All numeric recipes are practitioner-grade starting points consolidated from the standard Blender/C4D/Octane workflow; treat them as defaults to be tuned with a test frame, not as gospel.

## KEY CLAIMS (decision-relevant, per RESEARCH-METHOD.md)

| id | claim | value | evidence | source |
|---|---|---|---|---|
| C-17-001 | EEVEE engine id in Blender 5.x | `BLENDER_EEVEE` only (old `_NEXT` removed) | [T·V2·bpy5.3.1] [E2·V2·2026-12] | https://developer.blender.org/docs/release_notes/5.0/eevee/ |
| C-17-002 | Principled BSDF socket names (4.x/5.x) | Subsurface/Transmission/Coat/Sheen Weight, Emission Color, Thin Film Thickness/IOR present | [T·V2·bpy5.3.1] | local test |
| C-17-003 | AgX look name | 'AgX - Punchy' settable | [T·V2·bpy5.3.1] | local test |
| C-17-004 | Sky type enum | SINGLE_SCATTERING, MULTIPLE_SCATTERING, PREETHAM, HOSEK_WILKIE (Nishita gone) | [T·V2·bpy5.3.1] | local test |
| C-17-005 | Compositor API 5.x | `scene.compositing_node_group`, no Composite node, Glare via sockets | [T·V2·bpy5.3.1] | local test |
| C-17-006 | Layered actions | fcurves via `anim_utils.action_get_channelbag_for_slot` | [T·V2·bpy5.3.1] | local test |
| C-17-007 | Blender 5.0 release date and features | 2025-11-18; AgX HDR, ACES 1.3/2.0, Rec.2100 PQ/HLG, null-scattering volumes, Sky multi-scatter | [E2·V2·2026-12] | https://developer.blender.org/docs/release_notes/5.0/rendering/ |
| C-17-008 | Cycles+OIDN with albedo/normal at 128-256 samples is adequate for most styles; 512-1024 for glass/liquid | samples | [E4·V2] | practitioner consensus (not re-fetched) |
| C-17-009 | Bevel width for hard goods | 0.3-1% of object size, 2-3+ segments, harden normals | [E4·V2] | practitioner |
| C-17-010 | Product light ratio key:fill | 3:1-8:1; rim 1-2 stops above key on dark bg | [E4·V2] | practitioner |
| C-17-011 | Hero camera for products | 85-135 mm, f/5.6 | [E4·V2] | practitioner |
| C-17-012 | Archviz camera | 18-24 mm + shift Y 0.1-0.2, height 1.2-1.6 m | [E4·V2] | practitioner |
| C-17-013 | Motion blur shutter | 0.5 (180 deg); stepped/stop-motion styles none | [E4·V1] | cinematography convention |
| C-17-014 | Isometric ortho camera | rotation X 54.736, Z 45 | [E4·V1] | geometry (true isometric) |
| C-17-015 | Water IOR / skin SSS radius ratio | 1.333 / (1.0,0.35,0.2) scaled to meters | [E4·V1] / [E5·V2] | physics / practitioner |
| C-17-016 | Clay look params | Rough 0.55-0.7, SSS 0.15-0.3, stepped on twos, noise jitter | [E5·V2] | forum threads (https://blenderartists.org/t/clay-material-tips/1524904), practitioner |
| C-17-017 | Pastel 3D: tinted (not gray) shadows, Rough 0.35-0.5, SSS 0.1, EEVEE sufficient | values | [E5·V2] | practitioner |
| C-17-018 | Chrome needs designed environment (strip HDRI), else reads gray | rule | [E4·V1] | practitioner/physics |
| C-17-019 | Three.js MeshPhysicalMaterial supports iridescence, transmission, dispersion; AgX tonemapping r160+ | features | [K·V2] | three.js docs (not fetched) |
| C-17-020 | FOOH requires tracking+shadow catcher+plate-matched grain; vendor claim ~1,872 FOOH videos in 2025, median ~184k views | count | [E5·V3] (vendor) | https://www.fooh.com/blog/fooh-guide |
| C-17-021 | FOOH saturation risk (industry exec warnings) | qualitative | [E5·V3] | https://www.contentgrip.com/rise-of-fake-ooh-ads/ |
| C-17-022 | Agent feasibility ranking (pastel > loops > type > data > iso/low-poly > HUD > space/neon > clay > chrome > product > ... > character) | ordinal | [E5·V2] (author judgment) | this report s4.2 |
| C-17-023 | Render time estimates (10 s 1080p) | see s4.3 | [E5·V2] | estimates; one 480x270 24-sample CPU frame took ~7 s [T·V2·bpy5.3.1] |
| C-17-024 | Liquid Glass UI 3D trend 2025-26 | qualitative | [K·V3] | not verified |
| C-17-025 | AI video good at liquid macro/neon/landscape plates; weak at logos/loops/text | qualitative | [E5·V3] | not verified this cycle |

## GAPS & UNVERIFIED

- Live research was limited to ~3 searches (Blender 5.0 notes, FOOH industry pieces, clay-material forum). The 25+ source target and fetched studio breakdowns (ManvsMachine, Territory, Buck, Behance, Motionographer, Reddit) were NOT met; studio/artist attributions are background knowledge [K].
- Numeric style recipes (light wattages, bevel %, roughness) are practitioner defaults [E4/E5], not extracted from specific breakdowns; wattages depend on scene scale and must be tuned with a test frame.
- Untested: Geometry Nodes recipes, Toon/Shader-to-RGB graph (EEVEE only), Mantaflow bake quality, Freestyle look, thin-film visual result, GPU render path, EEVEE render, Three.js/R3F code, ffmpeg commands, Molecular Nodes, Kuwahara visual result.
- Some references in cards are generic or uncertain (several "skip"/"?" artist notes are placeholders); verify names before citing in client-facing work.
- 2025-26 trend claims (Liquid Glass, Gaussian splats, AI-hybrid pipelines, FOOH counts) are V3 and need re-verification within 90 days.
- Principled values at Blender 5.x may render differently than 4.x (SSS/volume algorithm changes in 5.0).

---

---

## 1. TL;DR OPERATING RULES

1. **Style = (shape language) x (material model) x (light ratio) x (camera) x (motion curve) x (grade).** Get all six right; "primitives look" comes from failing material + light + camera, not geometry.
2. **Never ship default.** Every hard edge needs a bevel (0.5–2% of the object's smallest dimension; segments 2–3; Harden Normals or weighted normals). Edges catching a specular highlight is the single biggest "premium" tell.
3. **Roughness is never constant.** Drive roughness with a noise/smudge/gradient texture (range +/-0.05–0.15 around the base). Perfectly uniform roughness = "CG primitive".
4. **Big soft light + one hard rim.** Premium product/abstract = large area light (key, 3–6 m at 3–5 m distance in scene scale) + narrow strip/rim light + HDRI as fill at low strength (0.2–0.5). Ratio key:fill ≈ 3:1 to 5:1 (≈ 1.5–2.3 stops).
5. **Color management:** Blender 4.x/5.x: View Transform **AgX** (default in 4.x), Look "None" or "Punchy" for graphic styles; use **Filmic/Standard only for flat, brand-exact colors** (toon, pastel graphic work where hex must match). Blender 5.0 (Nov 2025) also adds AgX HDR view, ACES 1.3/2.0, and renamed the EEVEE engine id to `BLENDER_EEVEE` (was `BLENDER_EEVEE_NEXT` in 4.2–4.5) — scripts must branch on `bpy.app.version`. [E2·V2·2026-12] [T·V2·bpy5.3.1: only 'BLENDER_EEVEE' exists]
6. **Render engine choice:** Cycles for glass/liquid/chrome/SSS/caustic-ish/photoreal; EEVEE for toon, low-poly, isometric, voxel, HUD, fast iteration and anything >300 frames on CPU-only. EEVEE ray-tracing (4.2+) is good but glass-in-glass and refractive caustics still read "fake".
7. **Loops:** animate with periodic functions (sin of frame*2π/N), set interpolation LINEAR for rotation/cycles modifiers, use `Cycles` F-modifier or exact keyframe at N+1 = frame 1. Seamless loop length 120–240 frames at 24/30/60 fps (5–8 s).
8. **Camera:** 35 mm for environment/abstract, 50–85 mm for product hero, 100 mm macro for detail, 14–24 mm only for architecture/FOOH match. Add f/2.8–f/5.6 DOF with focus object. Avoid f/1.2 "everything blurred".
9. **Speed:** the #1 amateur error is moving too fast. Hero move = 4–8 s, ease in-out (Bezier handles ~ 0.33/0.66), long deceleration tail. Slow micro-drift (1–3% scale over 6 s) on "static" shots.
10. **Noise:** Cycles denoise (OpenImageDenoise, Albedo+Normal passes) + add film grain in post. Rendered noise is not grain; never leave visible fireflies. Clamp indirect 10, direct 0 (or 100 for glints).
11. **Resolution/budget:** 1920x1080 or 2160x3840 portrait for social; 64–256 samples with denoise for most; 512–1024 for glass/caustics. Always render **EXR 16-bit half multilayer** (or PNG 16) and composite/grade in Blender compositor or ffmpeg/Remotion.
12. **Agent realism priority:** an agent can nail first (in order): clay/pastel soft 3D, abstract loops, 3D kinetic type, toon/low-poly/isometric, product hero (with premade/procedural geometry), neon city, glass/chrome. Hardest: character, Pixar-like, photoreal environments, FOOH (needs plate tracking), anatomy.
13. **Always do a still test frame** (single frame at 50% res, 32 samples) and look at it before launching an animation render. Judge: value structure (squint test), edges, highlights, noise, negative space.
14. **Do not rely on modelling skill for hero shapes**: use procedural geometry (Geometry Nodes, metaballs, displacement, subdivision of simple blocks), free CC0 assets (Poly Haven, Quaternius, Kenney, ambientCG), and AI image-to-3D (Hunyuan3D/TRELLIS/Meshy/Tripo type tools [E5·V2]) then retopo/bevel/re-material.

### Universal bpy bootstrap (use for every recipe)
[T·V2·bpy5.3.1]: `principled()`, `bevel`, `area_light`, `camera`, AgX + `'AgX - Punchy'` look, Cycles settings and a 480x270 Cycles render of bevelled aluminium cube + clay sphere on dark floor with 85 mm f/5.6 DOF all executed without error (render saved). `engine()` EEVEE branch: only `BLENDER_EEVEE` exists in 5.3.1. Note: `scene.cycles.device='GPU'` untested (no GPU). Fluid domain setup (`resolution_max`, `time_scale`, `cache_type`) and Freestyle crease angle, motion blur shutter, `harden_normals` were also confirmed to set without error; Toon node graph, GN recipes and Three.js snippets are NOT tested.

```python
import bpy, math, random
from mathutils import Vector

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene

def engine(scene, kind="CYCLES", samples=128, res=(1920,1080), fps=30, frames=(1,150)):
    if kind == "CYCLES":
        scene.render.engine = "CYCLES"
        c = scene.cycles
        c.samples = samples; c.use_denoising = True
        c.denoiser = "OPENIMAGEDENOISE"
        c.sample_clamp_indirect = 10.0; c.sample_clamp_direct = 0.0
        c.max_bounces = 8; c.glossy_bounces = 6; c.transmission_bounces = 10
        c.transparent_max_bounces = 12; c.volume_bounces = 2
        try: c.device = "GPU"
        except: pass
    else:
        # 5.0+: 'BLENDER_EEVEE', 4.2-4.5: 'BLENDER_EEVEE_NEXT'
        scene.render.engine = "BLENDER_EEVEE" if bpy.app.version >= (5,0,0) else "BLENDER_EEVEE_NEXT"
        scene.eevee.taa_render_samples = samples
    r = scene.render
    r.resolution_x, r.resolution_y = res; r.resolution_percentage = 100
    r.fps = fps; scene.frame_start, scene.frame_end = frames
    r.image_settings.file_format = "OPEN_EXR_MULTILAYER"; r.image_settings.color_depth = "16"
    scene.view_settings.view_transform = "AgX"
    # look names changed in 4.x ('AgX - Punchy'); set after checking enum
    return scene

def world_color(scene, hex_or_rgb=(0.02,0.02,0.03), strength=1.0):
    w = bpy.data.worlds.new("W"); scene.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (*hex_or_rgb, 1); bg.inputs[1].default_value = strength

def hex2lin(h):
    h = h.lstrip("#"); r,g,b = [int(h[i:i+2],16)/255 for i in (0,2,4)]
    f = lambda c: c/12.92 if c<=0.04045 else ((c+0.055)/1.055)**2.4
    return (f(r),f(g),f(b),1.0)

def principled(name, base="#ffffff", rough=0.5, metal=0.0, trans=0.0, ior=1.45,
               sss=0.0, sss_radius=(1,0.2,0.1), sheen=0.0, coat=0.0, coat_rough=0.03, emit=None, emit_str=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    def s(k,v):
        if k in p.inputs: p.inputs[k].default_value = v
    s("Base Color", hex2lin(base)); s("Roughness", rough); s("Metallic", metal)
    s("Transmission Weight", trans); s("IOR", ior)
    s("Subsurface Weight", sss); s("Subsurface Radius", sss_radius)
    s("Sheen Weight", sheen); s("Coat Weight", coat); s("Coat Roughness", coat_rough)
    if emit: s("Emission Color", hex2lin(emit)); s("Emission Strength", emit_str)
    return m

def bevel(obj, width=0.02, segments=3, angle=30):
    md = obj.modifiers.new("Bevel","BEVEL"); md.width = width; md.segments = segments
    md.limit_method = "ANGLE"; md.angle_limit = math.radians(angle); md.harden_normals = True
    return md

def area_light(name, loc, rot_euler, energy, size, color=(1,1,1), shape="RECTANGLE", size_y=None):
    d = bpy.data.lights.new(name, "AREA"); d.energy = energy; d.size = size
    d.shape = shape
    if size_y: d.size_y = size_y
    d.color = color
    o = bpy.data.objects.new(name, d); bpy.context.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot_euler; return o

def camera(loc, target, lens=50, fstop=4.0, focus_obj=None):
    cd = bpy.data.cameras.new("Cam"); cd.lens = lens
    cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
    co = bpy.data.objects.new("Cam", cd); bpy.context.collection.objects.link(co)
    co.location = loc
    direction = Vector(target) - Vector(loc)
    co.rotation_euler = direction.to_track_quat("-Z","Y").to_euler()
    if focus_obj: cd.dof.focus_object = focus_obj
    bpy.context.scene.camera = co; return co
```
Note: Principled BSDF socket names (`Subsurface Weight`, `Transmission Weight`, `Coat Weight`, `Sheen Weight`, `Specular IOR Level`, `Emission Color`, `Thin Film Thickness`, `Thin Film IOR`) all verified present. [T·V2·bpy5.3.1] Guard with `if k in p.inputs`.

Compositor post bootstrap (glare/bloom, chromatic aberration via Lens Distortion, vignette, grain) is given once in §3 and referenced from cards.

---

## 2. STYLE CARDS

Each card: Traits / Palette / Materials / Light / Camera / Animation / Render / Post / Blender recipe / Three.js / AI assist / References / Perception & use / Effort & tells.

Principled values below use Blender 4.x names; "Trans" = Transmission Weight, "Coat" = Coat Weight.

---

### 2.1 Abstract 3D loops ("oddly satisfying", soft body, cloth, particles)

**Traits.** Single repeating motion; simple primitive-derived forms with beautiful material; slow rhythm (1 beat/1–2 s); seamless loop; high saturation gradient or monochrome pastel; shallow depth. Core of Instagram/TikTok/Dribbble motion, Beeple-adjacent dailies, Rich Nosworthy / Mograph.

**Palette.** Duotone gradients: `#FF4D6D / #FFB3C1 / #1B1B3A`; candy `#FF6B9D #FFC857 #4ECDC4 #1A1A2E`; monochrome mid-gray metal `#D8D8D8` on `#111`. Background either flat tinted `#F2EDE4` or deep graduated.

**Materials.**
- Glossy plastic: base any, Rough 0.15–0.3, Metal 0, Coat 1.0 / coat rough 0.05, IOR 1.45, spec level 0.5.
- Satin metal: base `#C8C8CC`, Metal 1, Rough 0.25–0.35 + anisotropy 0.3 if brushed.
- Soft silicone/rubber: base saturated, Rough 0.45, SSS 0.1–0.2 radius (0.5,0.2,0.1) scale 0.05, Sheen 0.2.
- Glass bead: Trans 1, Rough 0.02, IOR 1.5, tinted base (thin-walled off).

**Lighting.** 3-light: key area 4x4 m, 1000 W (Blender area W) at ~4 m, 45° upper left, 5600 K; rim strip 0.5x4 m, 600 W behind, cool 8000 K or saturated accent; HDRI studio (Poly Haven "studio_small_09"-class) strength 0.3 as fill/reflection. Ground = shadow-catcher-like matte plane or infinite cyclorama (curved plane, Rough 0.6).

**Camera.** 50–85 mm, f/2.8–4, locked off or slow 10–15° orbit over the loop; centered composition with 15–25% breathing room.

**Animation.** Easing: sinusoidal / Bezier; ease in-out on pulses; use staggered offsets (phase = index/N) for rhythm; rotation LINEAR. Physics: Blender rigid/soft/cloth baked then loop with cache (see recipe); particle loops via Geometry Nodes with periodic noise (4D noise: W = sin/cos of time circle).

**Render.** Cycles 128 samples + OIDN; EEVEE okay for matte stuff. 1080x1920 or 1080x1080. AgX, Look None; 30 fps (60 for slow-mo satisfaction look).

**Post.** Light glare (Bloom, threshold 1.0, size 6, mix 0.0), subtle grain 0.03–0.05, optional chromatic aberration 0.002; slight vignette.

**Recipe.**
1. Geometry: Geometry Nodes — Grid/Circle → Instance on Points → Transform with per-instance rotation = `sin(2π*t/N + index*phase)*amp`.
2. Loop trick for noise: use `Noise Texture 4D` with W driven by `cos/sin` pairs: sample at (pos, W=0) mix; or Vector Rotate input vector around circle: `pos + (cos(a), sin(a), 0)*r` as noise input, `a = 2π * frame/N`.
3. Soft-body/cloth looping: simulate N frames, bake, then ping-pong via Time offset / or use a returning force (pin group drives to rest) so frame N ≈ frame 0. For a true seamless loop, cross-blend last 20 frames with first 20 (Mix Shape Key / geometry blend in the compositor on rendered frames).
4. Material per §2.1 with roughness noise.
5. 3-point light + curved cyclorama.
6. Render 150–240 frames; compose.

```python
# periodic-noise loop driver for GN: attach to a Value node via driver
import math
def loop_angle(frame, N=180): return 2*math.pi*frame/N
bpy.app.driver_namespace["loop_a"] = loop_angle
# driver expression on a socket: loop_a(frame)
```

**Three.js.** InstancedMesh + MeshPhysicalMaterial (`transmission`, `thickness`, `clearcoat`), `RoomEnvironment` or RGBE HDRI via PMREM, `useFrame` with `Math.sin(2π t/T)`; effects: `@react-three/postprocessing` Bloom (luminanceThreshold 0.9, intensity 0.4), SMAA, Noise (opacity 0.04). Loop length = Remotion `durationInFrames`; drive animation from `useCurrentFrame()` not a clock for determinism. [E4·V2]

**AI assist.** Palette/moodboard generation; AI video (image-to-video) from a rendered frame is unreliable for loops — keep primary motion in Blender. Prompt for stills: "macro 3D render, glossy iridescent ribbons, soft studio light, shallow DOF, pastel gradient, Octane, no text".

**References.** Beeple everyday dailies (more surreal), Hungry Sam, Rich Nosworthy, @bluesqhare-type abstract loop accounts, Simon Holmedal (Houdini/WebGL), Entagma tutorials, Greyscalegorilla "satisfying" series. [E5·V2]

**Perception/use.** Calming, techy-friendly, "digital art". Use: B-roll, music visualizers, app promos, website heroes, NFT/AI-product brand ambience. Effort: low–medium. **Cheap tells:** pure white, constant roughness, hard shadow map banding, no DOF, jerky loop point, linear speed. **Premium tells:** subtle gradient floor, roughness variation, perfectly seamless loop, soft secondary motion (overshoot/settle), thoughtful color restraint (≤3 hues).

---

### 2.2 Photoreal product commercial (hero, turntable, exploded view, macro)

**Traits.** Black or gradient studio, glossy reflections shaping the object, rim-lit edges, precise macros, slow camera glide, reveal via light sweep, exploded-view breakdowns with labeled parts. Apple, Dyson, Nike, perfume/watch brands, headphone/tech launches.

**Palette.** Dark: bg `#050506`→`#14161A` gradient; accent from product. Light: `#E9E9EC` seamless white with `#F5F5F7`. Product colors true to brand; keep spec highlights neutral white (5600–6500 K) with one warm/cool contrast (3200 K vs 8000 K).

**Materials.**
- Anodized aluminum: base `#BDBDC2`, Metal 1, Rough 0.28–0.38 + fine noise (scale 800, strength 0.04), anisotropic 0.4 (brushed direction via tangent from UV).
- Polished chrome: base `#FFFFFF`, Metal 1, Rough 0.03–0.08.
- Glass: Trans 1, Rough 0, IOR 1.52, add 2% roughness noise, thin edge bevel; for thin glass use Thin-film off, and "Light Path > Is Shadow Ray → transparent" trick to cheapen shadows.
- Plastic (ABS/polycarbonate): Rough 0.35–0.5 with micro-bump (Noise 600 scale, 0.02 strength), Coat 0.3.
- Leather: Rough 0.5, SSS 0.03, bump from procedural grain (Voronoi 1000 scale, strength 0.3) + sheen 0.3.
- Rubber: Rough 0.6–0.75, base `#101010` (never pure black; min 0.02 albedo).
- Liquid (perfume): Trans 1, IOR 1.33, volume absorption color amber density 0.5; glass IOR 1.5 with 1–3 mm wall and inner liquid mesh overlapping in a "no gap" way (liquid IOR relative ~1.33/1.5 → model with slight gap or use Shader "IOR 1.0" interface trick).

**Lighting.** Light is the shape. Classic: (a) top soft box 2x2 m 800–1500 W directly above (gradient on top surfaces), (b) two vertical strip lights 0.3x2 m left/right, 300–600 W each, 120–150° behind for edge definition (the "rim lines"), (c) front fill flag/low 0.2 intensity or black flag to keep contrast, (d) gobo-textured light for caustic-like dapple. Use black "negative fill" cards (emission 0 planes) in reflections to carve contrast. HDRI: a studio HDRI at 0.2–0.4 for reflections only (Light Path > Is Camera Ray → black bg). Color: key 5600 K, accent 3200 K.

**Camera.** 85–135 mm for hero (compressed, flattering), 35 mm for wide reveals, 100 mm macro f/2.8 with focus pull. Moves: 6–10 s turntable 360° at ease-in-out or constant slow; dolly-in 5–8% over 6 s; slider move parallel. Focal sensor 36 mm.

**Animation.** Reveals: light sweep (animate rim light rotation 30°), explode: parts translate along axes 0.2–0.6x size with 2–4 frame stagger per part, ease out-back (overshoot 3–5%), hold 1 s, labels follow via 2D overlay. Cloth/liquid minor.

**Render.** Cycles, 256–1024 samples, OIDN, Denoise with albedo/normal, caustics off (or light caustics on glass only; "Filter Glossy 1.0"), Light Tree on, Adaptive sampling 0.005. 2K–4K. AgX Look "Medium Contrast", exposure so highlights roll off.

**Post.** Glare Fog Glow low, subtle lens bloom, slight chromatic aberration (0.001–0.003), vignette 8–15%, grain 0.02 (luma only), 1–2% "dust on lens" optional; film LUT gentle S-curve. Sharpen slightly in post.

**Recipe.**
1. Import real CAD/GLB model or modeling base shapes; **add bevels everywhere** (0.2–0.5 mm real scale), weighted normals, edge-split for hard shading; scale in meters (a phone 0.15 m).
2. Cyclorama stage: plane + curved with Bevel/Subdivide, Rough 0.5, base `#0B0B0D` (or reflective gloss floor Rough 0.12 with Mix of Fresnel to allow subtle reflection).
3. Materials above; add micro-detail: fingerprints/smudges roughness map (Noise + Voronoi + Wave mix, 5–10% roughness shift), edge wear on rubber via Pointiness/Bevel node.
4. Lights as above; test still; adjust until the silhouette reads from reflections only.
5. Camera + DOF; animate; enable motion blur (Cycles, shutter 0.5, position center).
6. Render EXR multilayer, composite glare/CA/grain.

```python
# cyclorama + three lights + 85mm camera
scene = reset(); engine(scene,"CYCLES",256,(1920,1080),30,(1,180))
world_color(scene,(0.002,0.002,0.003),1.0)
bpy.ops.mesh.primitive_plane_add(size=30); floor=bpy.context.object
floor.data.materials.append(principled("Floor","#0B0B0D",0.4))
product=None  # import GLB here
area_light("Top",(0,0,4),(0,0,0),1200,2.0)
area_light("RimL",(-3,2.5,1.5),(math.radians(70),0,math.radians(-140)),500,0.4,shape="RECTANGLE",size_y=2.5)
area_light("RimR",( 3,2.5,1.5),(math.radians(70),0,math.radians( 140)),500,0.4,shape="RECTANGLE",size_y=2.5,color=(0.8,0.9,1))
camera((0,-4.5,0.9),(0,0,0.3),lens=85,fstop=5.6)
# motion blur
scene.render.use_motion_blur = True; scene.render.motion_blur_shutter = 0.5
```
Exploded view: duplicate parts, store `rest` & `exploded` positions, animate with `Offset` stagger; use Geometry Nodes "Separate Components" on a single GLB if needed.

**Three.js.** MeshPhysicalMaterial (`metalness`, `roughness`, `clearcoat`, `transmission`, `thickness`, `ior`), `Environment` with Lightformers (drei) = strip lights, ACES/AgX tonemapping (`THREE.AgXToneMapping` available since r160) [E4·V2], `ContactShadows`/`AccumulativeShadows`; real-time looks 70–80% of Cycles; fine for web hero.

**AI assist.** Generate background plates / HDRIs (Skybox AI/Blockade-type), AI upscaling of render (Topaz/Real-ESRGAN), concept boards, texture maps (leather/fabric); "image-to-video from product still" works for mild camera motion on Veo/Kling/Runway-type models but distorts logos — only for backgrounds or B-roll. Prompt: "product hero shot, [object], black studio, rim lighting, strip softbox reflections, 100mm macro, ultra-detailed, subtle dust, commercial photography".

**References.** Apple product films (hybrid CG/practical), Dyson, Nike Air campaigns, Mill+, Rodeo FX, Buck, Digital Domain, Beeple-free; tutorial: Blender Guru, Ducky 3D, Polyfjord, Default Cube product renders.

**Perception/use.** Trust, quality, luxury. Use: launches, ecommerce hero, ads. Effort: high for hero, medium with assets. **Cheap tells:** no bevels, flat HDRI wash, identical roughness, infinite white void with no contact shadow, CGI rubber too black, wrong scale (too sharp macro of large objects). **Premium tells:** shaped highlight lines, grounded contact shadow, microdetail, light that animates, slight lens imperfections, restraint.

---

### 2.3 "Fake OOH" / FOOH CGI street ads

**Traits.** Real handheld/phone-shot city footage + CG object (giant product, creature, billboard-breaking object) integrated with shadows, reflections, occlusion; often vertical 9:16; short 8–15 s; shared on social as "stunt". 2023 peak (Jacquemus, Maybelline subway), 2024–2025 widespread (vendor claim ~1.9k FOOH videos in 2025 — treat as [K·V2]); critics warn of saturation and mislead/trust issues. [E5·V2]

**Palette.** Matches plate. Use plate's WB; CG at brand colors but desaturate 5–10% to sit in footage; add plate-like exposure.

**Materials.** Real-world physically correct; product materials as §2.2 but with rougher sheen for outdoor; add dirt/dust at 5%. For giant objects add scale cues: micro-bump scaled up (texel density consistent), visible seams, panel lines.

**Lighting.** **Match plate.** Capture/derive HDRI: use sky/horizon from plate (Sky Texture node: sun elevation by shadow direction; turbidity 2–4; air 1; dust 1; Blender 5.0's multiple-scattering Sky is better [E4·V2]) + sun lamp (strength 3–5 in Sky "Sun Strength 1" with plate-matched exposure) + bounce card for ground. Add shadow-catcher ground plane (Object > Visibility > Shadow Catcher) with **Holdout** occluders for buildings/people.

**Camera.** Match plate: solve via Blender Motion Tracking (Track > Solve Camera Motion, error < 0.5 px), sensor size & focal from phone (e.g., iPhone main ~ 24 mm eq, 6.9 mm sensor-ish → match FOV), rolling shutter minimal; match handheld shake (solved). Lens distortion from plate (calibrate or use "Plane track").

**Animation.** Real-world physics: heaviness — large mass = slow, small overshoot. Add secondary dust/particles, shadows moving across people; cloth/flag flap; pose with interactions (cars passing in front = holdout masks via roto).

**Render.** Cycles, shadow catcher on, film transparent, render separate passes (Combined, Shadow Catcher, Cryptomatte, AO, Reflection). 192–512 samples. Output EXR for comp; comp over plate with matched grain (add plate-based grain), blur/sharpness, chromatic aberration and motion blur matching shutter (180°).

**Post.** Match noise/grain by sampling plate, add lens flare if source visible, 4:4:4 compression artifacts (compress CG to H.264 *after* composite to match), camera shake, rolling shutter. Bloom to match highlights.

**Recipe.** Shoot/get plate → tracking (Blender Movie Clip Editor: detect features 800–1200, solve, set floor/orientation) → scene orientation + scale → CG object → light match (Sky + sun, shadow catcher) → render passes → comp in Blender compositor (Alpha Over; Shadow Catcher multiply; AgX → plate in Standard? keep scene-linear throughout, convert at the end) → grain/CA → export.

**Three.js.** Not suitable for plate integration except with pre-rendered pass overlays; possible with WebXR-type effects (low quality). Use Blender.

**AI assist.** AI video models can generate whole FOOH-like clips (Veo/Kling/Sora-class [E5·V2]) — cheap but inconsistent product fidelity and logo hallucination; best used for *plate generation* (street without people) and for style reference, then composite real CG product. Also: AI depth/segmentation (SAM/Depth Anything) to build holdout masks. Prompt: "locked-off phone footage of a Paris street at dusk, handheld, no people".

**References.** Jacquemus (giant bag/car in Paris), Maybelline NYC subway, Nike/Adidas FOOH, Balenciaga, Loewe, Digiday & LBB analyses. [E5·V2]

**Perception/use.** Viral stunt, "wow this isn't real" → ironically brands must disclose; saturation risk. Effort: high (tracking, lighting). **Cheap tells:** no shadow on ground, floating, mismatched noise/color, wrong scale parallax, perfect motion with shaky plate, no interaction with environment. **Premium:** contact shadows with colored bounce, people interacting, reflection of CG in shop windows (planar proxy), plate-matched grain/blur.

---

### 2.4 Clay / plasticine (stop-motion-like 3D)

**Traits.** Fingerprint-imperfect surfaces, matte soft look with slight SSS, visible blobby forms and seams, low frame rate (stepped 8–12 fps, "on twos/threes"), wobbly jitter, handmade imperfection, shallow macro DOF, miniature-set feel (Wallace & Gromit, Shaun the Sheep, Coraline, Aardman).

**Palette.** Muted saturated plasticine: `#E4572E #F3A712 #A8C686 #669BBC #29335C`; background wood/paper tabletop `#C9B79C` or colored paper.

**Materials.**
- Clay: base color, Rough 0.55–0.7, Metal 0, Spec 0.4, SSS Weight 0.15–0.3, SSS radius (0.6,0.3,0.2) scale 0.1 (m), subsurface anisotropy 0, Coat 0.05 rough 0.3 (waxy sheen), Sheen 0.1.
- Surface detail: Bump from Noise (scale 30, detail 10, roughness 0.6, strength 0.05) + Voronoi (scale 300, strength 0.02) for fingerprints; second "fingerprint" via Wave texture banded displacement 0.3 strength; add actual displace via Subdivision + Displace for silhouettes.
- Color variation: Noise Color Ramp ±5% hue/value within same clay; faint marbling (Musgrave/Noise stretched 1:5) between two clay colors.

**Lighting.** Soft, warm: key large area 1.5 m, 600–1000 W, 3500–4500 K, 40° side; fill HDRI "small studio/indoor" 0.3; rim warm practical light; shadows soft but present (small light size scaled to miniature). Because it's miniature scale (objects 5–15 cm), use real-scale sizes → soft transitions naturally. DOF f/2.0–2.8 at 50 mm on 10 cm subjects (macro feel).

**Camera.** 50–85 mm, handheld micro jitter at stepped frame-rate; push-ins small; dolly on twos. Optionally 2.39:1.

**Animation.** Stepped interpolation (Constant) at 12 fps equivalent: render 24 fps, keyframe every 2 frames, set F-curve modifier "Stepped" step size 2 (or 3). Add jitter noise (F-curve Noise modifier strength 0.003–0.01 on location/rotation, phase changes each hold) to simulate "boiling". Squash and stretch moderate; anticipation + overshoot.

**Render.** Cycles 128 (SSS), Filmic/AgX Look "Base"/"Low contrast"; film grain heavy 0.05–0.08; warm LUT. Fast alt: EEVEE with SSS (ok), but Cycles preferred.

**Post.** Mild vignette, 35 mm grain, slight halation (glare Fog Glow low), slight blur at edges, warm shadows (teal-orange subtle).

**Recipe.**
1. Build forms with Metaballs/Sculpt (Draw/Clay Strips/Smooth) → Remesh voxel 0.005 → Multires 3.
2. Add surface noise displacement + thumbprint bump.
3. Material above with Color-Ramp-driven variation.
4. Tabletop set: wood/paper/felt textures (CC0: ambientCG).
5. Lights + macro camera.
6. Animate on twos; add noise modifiers; render.

```python
import bpy
def clay(name="Clay", color="#E4572E"):
    m = principled(name, color, rough=0.62, sss=0.2, sss_radius=(0.6,0.3,0.2), sheen=0.1, coat=0.05, coat_rough=0.3)
    nt=m.node_tree; p=nt.nodes["Principled BSDF"]
    n=nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=30; n.inputs["Detail"].default_value=10
    v=nt.nodes.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value=300
    mix=nt.nodes.new("ShaderNodeMix"); mix.data_type='FLOAT'; mix.inputs[0].default_value=0.5
    bump=nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value=0.4; bump.inputs["Distance"].default_value=0.02
    nt.links.new(n.outputs["Fac"], mix.inputs[2]); nt.links.new(v.outputs["Distance"], mix.inputs[3])
    nt.links.new(mix.outputs[0], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], p.inputs["Normal"])
    return m
# stepped animation: add Stepped modifier to all fcurves
# Blender 5.x layered actions: no action.fcurves; go through the channelbag [T·V2·bpy5.3.1]
from bpy_extras import anim_utils
ob = bpy.context.object; ad = ob.animation_data
cb = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
for fc in cb.fcurves:
    fc.modifiers.new('STEPPED').frame_step = 2
```

**Three.js.** MeshPhysicalMaterial with `sheen`, `sheenRoughness`, bump/normal map from noise texture; no true SSS (fake with `thickness`+ `transmission` low or a "wrap lighting" shader); step animation by quantizing time `Math.floor(t*12)/12`.

**AI assist.** Generate clay textures / "plasticine characters" via image models (prompt: "plasticine claymation character, fingerprints, soft studio light, miniature set, shallow depth of field, Aardman style"); AI image-to-3D for characters then clay-ify; AI video models do clay look surprisingly well already [E5·V2] — can be used instead of 3D for short shots.

**References.** Aardman, Laika (Kubo, Coraline), "Mad God" (texture), Netflix "Pinocchio" (Del Toro), 2025 ad trend "clay character brand mascot" [E5·V2]; Blender claymation tutorials (Ducky 3D, Polyfjord-style).

**Perception/use.** Warm, human, nostalgic, kid-friendly, indie. Use: explainers, brand mascots, ads with charm. Effort: medium. **Cheap:** smooth plastic, constant FPS fluid, no fingerprints, perfect symmetry. **Premium:** imperfect geometry, thumbprint noise, stepped jitter, lens warmth, miniature DOF.

---

### 2.5 Soft pastel 3D ("Blender cute", Spline style, 3D icons)

**Traits.** Rounded inflated forms, matte-silicone/glossy-candy, pastel palette, big soft shadows, no hard edges, isolated icons or small scenes, gentle bounce; 3D icon sets, app onboarding, Dribbble "3D illustration". Frosted translucency accents.

**Palette.** `#FFD6E0 #FFC8DD #BDE0FE #A2D2FF #CDB4DB #FDF0D5 #C1F0C8`; bg `#F7F4FF`; accent saturated `#FF5D8F`; shadows tinted lavender `#8A7FB0` not gray.

**Materials.**
- Matte candy: base pastel, Rough 0.35–0.5, SSS 0.1 (radius 1,0.4,0.3 scale 0.1) for soft glow, Coat 0.3 rough 0.2, Sheen 0.3.
- Glossy balloon: Rough 0.12, Coat 1, Metal 0, IOR 1.45.
- Frosted glass: Trans 1, Rough 0.35, IOR 1.45, tint pastel.
- Inflated look from Subdiv + Smooth + Displace-negative "inflate" modifier / Shrinkwrap or Geometry Nodes with SDF Volume offset 0.03.

**Lighting.** Soft box key 3 m, 700 W, warm 5000 K from top-front-left; large dim fill 400 W cool 7000 K on opposite; world uniform pastel `#FFFFFF` 0.8–1.0 (flat ambient = soft shadows, AO). Contact shadow: AO node distance 0.3. Optional rim from behind low strength. EEVEE works great (soft shadows light size 1.5, ray-tracing ON, GTAO).

**Camera.** 50–70 mm, slight elevated 15–25° angle, f/4, center-weighted, orbit 8° over 4 s; or orthographic-ish 100 mm for icons.

**Animation.** Bouncy: overshoot curves (Back/Elastic with amplitude 0.1–0.2), squash/stretch 5–10%, idle breathing scale 1.0↔1.03 at 1.5 s, floating y ±0.1 with sine, rotation 10°. Stagger cascade 3 frames.

**Render.** EEVEE (or Cycles 64 + denoise); AgX Look none, or Standard if palette must match exactly; Exposure +0.3; 30–60 fps; Alpha PNG for icons.

**Post.** Slight bloom, very subtle grain (0.01), pastel LUT lift blacks (shadows `#8A7FB0` tinted), no CA.

**Recipe.** Create 3D icon via GN: base shape (Rounded cube: Cube + Subdiv 3 + Bevel) → Inflate via Displace modifier on Smooth normals (strength 0.02) → pastel Principled → ground plane with shadow only (Shadow catcher in Cycles or Principled `#F7F4FF` matte) → export transparent PNG sequences.

```python
def candy(name, hexc): return principled(name, hexc, rough=0.4, sss=0.1, sss_radius=(1,0.4,0.3), sheen=0.3, coat=0.3, coat_rough=0.2)
# rounded cube
bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object
bev=o.modifiers.new("B","BEVEL"); bev.width=0.25; bev.segments=8
ss=o.modifiers.new("S","SUBSURF"); ss.levels=2; ss.render_levels=3
bpy.ops.object.shade_smooth()
```

**Three.js.** Excellent: Spline-native style; use MeshStandard/Physical, `roughness 0.4`, soft `ContactShadows` (blur 2.5, opacity 0.35, far 1.2), RoundedBox from drei, `Float` helper, hemispheric light. Real-time cheap; high-fidelity export for Remotion.

**AI assist.** AI image gen for 3D icons ("3D icon, pastel, clay, soft studio light, isolated on white, rounded, glossy") — high success; use as reference or direct asset. Image→3D to extract geometry; image models as concepts.

**References.** Spline, Icons8 3D, Dribbble "3D icon", Apple-iOS-style 3D icon sets, Notion/Duolingo-adjacent, Figma 3D; Blender Guru donut; Polyfjord.

**Perception/use.** Friendly, accessible, SaaS/app/education/kids. Effort: low. **Cheap:** gray shadows, harsh specular, mismatched scale, too many hues. **Premium:** tinted shadows, perfect roundness, thoughtful negative space, tiny secondary details (sparkles, glints).

---

### 2.6 Low-poly

**Traits.** Faceted flat-shaded triangles, vertex-colored gradients, minimal textures, simple scenes (islands, mountains, animals), diorama or game-asset look; strong silhouette; bright simple light.

**Palette.** Sunset `#FF6B6B #FFD93D #6BCB77 #4D96FF #2D3047`; or earth-mountain `#2D4A3E #4F7942 #8DB38B #E9DAB0 #F4A259`; background gradient sky.

**Materials.** Flat-shaded (`Shade Flat`), Principled base color per face from vertex color or Color Ramp by height; Rough 0.8–1.0, Metal 0, spec level 0.2 (or Emission-free diffuse). Water: Rough 0.05 Trans 0.8 IOR 1.33 flat shaded facets (or Glossy). No bevels (facets are the style).

**Lighting.** Sun lamp: strength 3.0, angle 5°, rotation (50°, 0, 30°), 5500 K → strong facet contrast; world sky gradient 0.5; AO. Optional fog (Volume scatter 0.005) for depth. Key:fill ~ 4:1.

**Camera.** 35–50 mm, 20–35° elevated, orbit slowly 20° over 8 s; or isometric-ish ortho.

**Animation.** Gentle idle: clouds drifting (linear, 0.2 m/s), waves via displace noise W animated, trees swaying, day-night cycle (sun rotate 360°), loops 10–20 s. Eased pops on build-in.

**Render.** EEVEE, 64 samples, Standard or Filmic (flat colors), 1080p, 30 fps.

**Post.** Light bloom, vignette, minor color grade; no grain required.

**Recipe.** GN: Grid (200x200) → Triangulate → Set Position Z = Noise(scale 0.5, detail 4)*8 → Remesh/Decimate Planar to 500–2000 tris → Shade Flat → Color via Color Ramp(height) → Instance low-poly trees (cones on cylinders) via Distribute Points on Faces (density by slope) → water plane with Wave-displace → sun + sky.

```python
bpy.ops.mesh.primitive_grid_add(x_subdivisions=60,y_subdivisions=60,size=20); g=bpy.context.object
d=g.modifiers.new("D","DISPLACE"); t=bpy.data.textures.new("T","CLOUDS"); t.noise_scale=1.5; d.texture=t; d.strength=3
g.modifiers.new("Tri","TRIANGULATE"); bpy.ops.object.shade_flat()
```

**Three.js.** `flatShading: true` on MeshStandardMaterial, low segments, vertex colors, DirectionalLight + `Fog`; fits R3F natively.

**AI assist.** Palette; concept; 3D generators produce low-poly models ("low poly" prompt) of mixed quality; use as base, then flatten. AI video can approximate low-poly vibe but flickers.

**References.** Monument Valley (isometric), Alto's, Kurzgesagt-adjacent, Blender Guru, Kenney/Quaternius assets (CC0).

**Perception/use.** Playful, indie, retro-modern, educational; cheap-to-produce. **Cheap:** noisy random colors, tiny tri count mismatch, no lighting contrast. **Premium:** controlled palette, atmospheric depth fog, coherent scale, nice sky gradient.

---

### 2.7 Isometric 3D dioramas / rooms

**Traits.** Orthographic camera at ~35.264° elevation / 45° azimuth (true isometric) or 30°/45°; cutaway rooms, floating islands; detailed micro-props; warm cozy lighting or tech blue; Monument Valley, Kurzgesagt, "isometric room" Behance trend.

**Palette.** Cozy: `#F7E4C8 #E8A87C #C38D9E #41B3A3 #85DCBA`; night room `#1B1F3B #3B3B6B #FF8C42 #FFD166`.

**Materials.** Diffuse-forward Principled, Rough 0.5–0.9; wood Rough 0.55 + wood texture; fabric Rough 0.9 + Sheen 0.5; emissive lamps (strength 15–40, 2700 K); glass window Trans 0.9 Rough 0.05 (or alpha). Baked AO for contact grounding.

**Lighting.** Sun (strength 2.5–4, soft angle 3°) from upper left behind-camera; interior point/area lights warm (2700 K) 100–500 W with radius 0.05 as practicals; world dim blue 0.1; AO/GTAO distance 1 m; EEVEE shadows soft. Light ratio warm interior: cool exterior ≈ 1:2.

**Camera.** Orthographic, scale 8–12 (fit scene), rotation (54.736°, 0, 45°) for true isometric (camera Euler X=54.7356°, Z=45°), location along view axis far away (20,-20,20). Slow zoom (scale 10→9 over 6 s) or slight rotation ±5°. No DOF (ortho) or a faked DOF in compositor.

**Animation.** Props bounce in with stagger (scale 0→1, overshoot 10%), idle loops (steam, plant sway, lamp flicker, TV flicker, character micro-anim), lights toggle day/night. 6–10 s loops.

**Render.** EEVEE (high quality: ray tracing, shadows 4 samples, 128 TAA), or Cycles 128 for premium. AgX/Filmic; 1080p/square.

**Post.** Subtle bloom (warm lamps), vignette, tilt-shift blur optional (see miniature), warm grade.

**Recipe.** Build room shell with bevels → furniture via Kenney/Quaternius assets (CC0) or procedural blocks with bevel 0.01 → cutaway (remove 2 walls) → decorate (clutter objects scattered with GN) → practical lights → ortho camera → bake/AO → animate.

```python
cam = camera((10,-10,8),(0,0,1),lens=50)  # then set ortho
cam.data.type="ORTHO"; cam.data.ortho_scale=10
cam.rotation_euler=(math.radians(54.736),0,math.radians(45))
```

**Three.js.** OrthographicCamera zoom 60–80 with same angle; `meshStandardMaterial`; baked lightmaps via GLB for quality; `SoftShadows`; works great real-time.

**AI assist.** "Isometric room" images from image models are very strong (Midjourney/Flux/GPT-image) — use as reference or even as 2.5D parallax via depth map (AI depth → displacement in Blender/Three). Prompt: "isometric 3D cozy bedroom, soft lighting, pastel, Blender render, cutaway, tiny details".

**References.** Monument Valley, Kurzgesagt, Behance "isometric", Polyfjord isometric room tutorials, Blender Guru. [E5·V2]

**Perception/use.** Charming, explanatory, product-ecosystem, games, real estate teasers. Effort: medium–high (asset count). **Cheap:** empty rooms, sterile lighting. **Premium:** clutter with story, warm practical glow, tiny animated details.

---

### 2.8 Toon / cel-shaded 3D (anime, Spider-Verse, Arcane painterly)

**Traits.** Hard-banded shading (2–3 tones), ink outlines (variable thickness), flat or painterly textures, limited-frame animation ("on twos"), halftone/hatching, offset color print (Spider-Verse), brush-stroke normals (Arcane), saturated rim lights.

**Palette.** Anime daylight `#FFD9B3 #FF8FAB #6A8CFF #1E1E3F` + black line `#0B0B14`; Spider-Verse magenta/cyan `#FF2E93 #00E5FF #FFE600 #1A1033`.

**Materials.** Shader-to-RGB (EEVEE only) → Color Ramp CONSTANT interpolation (stops at 0.45 and 0.8) → Emission; or Principled with Rough 1, spec 0 and **Toon BSDF** (Diffuse, size 0.5, smooth 0.05) in Cycles. Outlines: **Freestyle** (line thickness 1.5–3 px, crease angle 120°, silhouette+border+crease) or Inverted Hull (duplicate, flip normals, Solidify offset -1 thickness 0.01–0.03, black emission, Backface Culling on). Grease Pencil Line Art modifier (thickness 3–6, crease 140°) for hand-inked variation. Painterly: texture overlay with brush noise on normal/color (Arcane: painted textures, bump to emulate strokes).

**Lighting.** One strong directional key (sun strength 3, hard) + colored rim (sun/area behind with saturated hue, strength 5), strong global ambient 0.4; shadow color-shift (shadow hue +20° toward blue/purple) by compositing ramp. Spider-Verse: add offset halftone dots in shadow via texture node.

**Camera.** 35–50 mm, dynamic angles (Dutch tilts 5–15°), smash cuts; stylized DOF as bokeh with shapes. Anime moves: fast cut on twos.

**Animation.** "On twos": Stepped interpolation 2 frames (or 3); held poses, smear frames, impact frames (1-frame invert/white). Easing sharp (fast in/slow out). Spider-Verse: mixed frame rates (characters 12 fps on 24 fps scene).

**Render.** EEVEE (Shader-to-RGB) + Freestyle composite; 1080p, 24 fps; Standard view transform (flat colors; AgX desaturates toons); no motion blur.

**Post.** Compositor: Posterize/Color Ramp, edge detect (Filter Sobel on Normal/Z pass) for extra lines, halftone via Pixelate+threshold node group, CA offset (Lens Distortion dispersion 0.01–0.02), film grain, glow on highlights (Fog glow). Painterly: Kuwahara node (Anisotropic, size 4–8) — Kuwahara in compositor since 4.x GPU, great for Arcane-ish oil look. [E4·V2]

**Recipe.** Character/prop → Toon shading node group (Shader→RGB → ColorRamp constant) → outline (Freestyle on, or Solidify hull) → rim light via Fresnel/Layer Weight mask → Kuwahara + brush texture overlay for painterly → compositing for halftone/offset.

```python
mat=bpy.data.materials.new("Toon"); mat.use_nodes=True; nt=mat.node_tree
for n in list(nt.nodes): nt.nodes.remove(n)
out=nt.nodes.new("ShaderNodeOutputMaterial"); em=nt.nodes.new("ShaderNodeEmission")
dif=nt.nodes.new("ShaderNodeBsdfDiffuse"); s2r=nt.nodes.new("ShaderNodeShaderToRGB")
ramp=nt.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.interpolation="CONSTANT"
ramp.color_ramp.elements[0].position=0.0; ramp.color_ramp.elements[0].color=(0.35,0.3,0.6,1)  # shadow
e=ramp.color_ramp.elements.new(0.45); e.color=(1.0,0.78,0.65,1)
e2=ramp.color_ramp.elements.new(0.85); e2.color=(1,1,0.95,1)
bw=nt.nodes.new("ShaderNodeRGBToBW")
nt.links.new(dif.outputs[0],s2r.inputs[0]); nt.links.new(s2r.outputs[0],bw.inputs[0])
nt.links.new(bw.outputs[0],ramp.inputs[0]); nt.links.new(ramp.outputs[0],em.inputs[0]); nt.links.new(em.outputs[0],out.inputs[0])
scene=bpy.context.scene; scene.render.use_freestyle=True; scene.view_layers[0].freestyle_settings.crease_angle=math.radians(120)
```
Note: Shader-to-RGB is EEVEE-only; in 4.2+ it still works (not Cycles). [E4·V2]

**Three.js.** `MeshToonMaterial` with `gradientMap` (3-step DataTexture, NearestFilter), outline via inverted hull or `OutlineEffect` (three/examples) or postprocessing Sobel; `three-nebula` not needed; R3F `Outlines` from drei. Painterly via Kuwahara post shader. [E4·V2]

**AI assist.** Strong: AI style transfer / image-to-image for 3D→anime repaint (ControlNet depth/line + LoRA); AI video-to-video restyle (Runway/Luma-class "restyle") of a plain 3D render to Spider-Verse look — unstable temporally but good for stylized B-roll [E5·V2]. Prompt: "cel shaded 3D character, thick ink outlines, halftone shadow, flat colors, anime key lighting".

**References.** Spider-Man: Into/Across the Spider-Verse (Sony Imageworks; hand-drawn line passes, halftones), Arcane (Fortiche; painterly textures, 2D FX), Guilty Gear Strive (Arc System Works, keyframe-limited), Genshin/Honkai (Hoyoverse shaders), Puss in Boots 2, "Blue Eye Samurai", Netflix "Pluto"; Blender: "Blender Toon Shader" tutorials (Ducky 3D, Ponte Ryan). [E5·V2]

**Perception/use.** Youthful, edgy, narrative, music videos, game/anime brands. Effort: medium-high (lines + pose acting). **Cheap:** uniform thin outline, 1-band flat ramp, smooth interpolation (too CG-fluid), default Freestyle jaggies. **Premium:** variable line weight, stepped pose-to-pose animation, colored shadows, painted textures, impact frames.

---

### 2.9 Glassmorphism / iridescent / chrome Y2K

**Traits.** Liquid chrome blobs, iridescent holographic gradients, frosted-glass panels, Y2K-futurist "blobjects", rounded 3D symbols, thin-film rainbow sheen on dark/pearl backgrounds; 2025–2026 return of Y2K chrome + "liquid glass" UI language (Apple's 2025 Liquid Glass design popularized refractive translucent UI [E5·V2]).

**Palette.** Chrome: `#E6E9F0 #9AA5B8 #2B2F3A` + magenta/cyan irid `#FF8AE2 #8AF0FF #FFF98A`; pearl bg `#EDE9F7`; dark bg `#07070B`; Y2K blue `#3D5AFE`, lime `#C6FF3D`.

**Materials.**
- Liquid chrome: base `#FFFFFF`, Metal 1, Rough 0.02–0.06; reflections need a *detailed HDRI* (studio w/ strip lights or colorful sky) — chrome is only as good as its environment.
- Iridescent: Principled **Thin Film** (Blender 4.2+): Thin Film Thickness 400–900 nm, Thin Film IOR 1.33–1.5; Metal 0.2–0.8, Rough 0.1; or Layer Weight + Color Ramp (cyan→magenta→yellow→cyan) driving Base Color with Fresnel. Blender 5.0 improved metallic iridescence in Cycles [E4·V2].
- Frosted glass: Trans 1, Rough 0.25–0.4, IOR 1.45, thickness via Volume absorb (density 1.0); EEVEE: Blend Mode / Raytraced Refraction ON, "Thin walled" for panels.
- Gel/jelly: Trans 1, Rough 0.1, Volume Scatter density 5 + color, SSS 1.

**Lighting.** Chrome: HDRI with strong shapes (3–5 strip lights, one big gradient); use custom HDRI built from emissive planes/gradients (strength 5–20) in a dark world so highlights = sculpted lines. Back-light for glass edge glow (emission strip 30 W/m²). Colored gels (magenta key, cyan rim) 2 stops apart.

**Camera.** 50–85 mm, f/2.8, slow rotation 15–45° over 6 s; macro moves along curved surfaces; slow-mo morph.

**Animation.** Blob morph: Metaballs or GN SDF with noise, 4D noise loop; slow sinuous (ease in-out, 8–10 s); rotating glass planes with parallax refraction. Slow-mo feel.

**Render.** Cycles only for good refraction: 512–1024 samples, Light Paths Transmission 16 bounces, Glossy 8, caustics (Cycles caustics-off by default; for "hero" glass enable Shadow Caustics w/ small lights, filter glossy 0.5) ; EEVEE ray-tracing ok for blobs. AgX Punchy or "High Contrast".

**Post.** Bloom strong (threshold 0.8, size 8), chromatic aberration 0.003–0.006, grain 0.04, halation.

**Recipe.** Metaball/ico-sphere → subdiv → noise displacement → mirror material + HDRI strip lights → thin-film layered shader → slow rotation → glare & CA.

```python
m=principled("Chrome","#FFFFFF",rough=0.04,metal=1.0)
g=principled("Glass","#E8F4FF",rough=0.3,trans=1.0,ior=1.45)
# Thin-film iridescence (4.2+)
irid=principled("Irid","#FFFFFF",rough=0.1,metal=0.6)
p=irid.node_tree.nodes["Principled BSDF"]
if "Thin Film Thickness" in p.inputs: p.inputs["Thin Film Thickness"].default_value=600; p.inputs["Thin Film IOR"].default_value=1.4
```

**Three.js.** MeshPhysicalMaterial: `iridescence 1`, `iridescenceIOR 1.3`, `iridescenceThicknessRange [100,800]`, `transmission 1`, `thickness`, `roughness`, `ior`, `dispersion` (r163+) for rainbow edges; `MeshTransmissionMaterial` (drei) with `chromaticAberration`, `anisotropicBlur`, `distortion`; custom env with `Lightformer`. Looks superb in real-time. [E4·V2]

**AI assist.** AI image models excel at chrome/iridescent stills; use outputs as HDRI-like reflection maps (equirect via panorama models) → Blender HDRI; style references. Prompt: "liquid chrome blob, iridescent holographic gradient, Y2K, studio lighting, 3D render, black background".

**References.** Y2K chrome typographers, Stefan Sagmeister? no; Nike chrome/“Air”, "Liquid Death"? no. Better: Apple Liquid Glass (2025) UI promos, Blender "chrome text" tutorials, Mograph studios (ManvsMachine, Dogstudio) frequent chrome; Behance "Y2K 3D chrome". [E5·V2]

**Perception/use.** Futurist, fashion, Gen-Z, crypto/AI, music. Effort: medium (needs HDRI craft). **Cheap:** chrome with no environment (looks gray), default HDRI sky, no roughness variation, tacky random rainbow. **Premium:** designed reflection shapes, subtle dispersion, restrained palette, long slow motion.

---

### 2.10 Liquid / fluid sims

**Traits.** Slow-motion splashes, pouring paint/ink, milk, honey, ferrofluid, water crowns; macro-lens look, high speed (240–1000 fps feel), refractive and translucent, dark studio or bright white; glossy coat.

**Palette.** Milk `#FFFFFF` on `#101820`; ink `#FF2D55 #0A84FF #FFD60A`; water clear with tint `#CFEFFF`; honey `#E9A010`.

**Materials.**
- Water: Trans 1, Rough 0.0–0.02, IOR 1.333, base white; Volume Absorption density 0.1–0.5 color `#CFEFFF`.
- Milk: Principled base `#FFFDF5`, Rough 0.2, SSS 0.9 radius (4,2.5,1.5) scale 0.005–0.01 (m), Trans 0.
- Honey/syrup: Trans 1, IOR 1.49, Volume Absorb color `#E9A010` density 8–15, rough 0.05.
- Ink/paint: opaque Rough 0.15, Coat 1, Sat. color; Mix with noise for marbling.
- Ferrofluid: Metal 1 Rough 0.03 base `#050505`.

**Lighting.** Backlit & edge-lit: large softbox behind (1000 W, 1×1 m) for translucency & refraction, 2 strip rims, dark background; black cards. HDRI studio 0.3. Caustics: spot light with gobo texture for floor caustic pattern (approx).

**Camera.** 85–100 mm macro f/4–f/8 (extended DOF), static or small slider; speed: sim at real time ×0.1–0.25 (slow-mo). 2.39:1 optional.

**Animation.** Physics: Mantaflow (Blender fluid) FLIP: Resolution Divisions 128–256 (Domain), Particle radius 0.5–1.0, Time Scale 0.3 (slow-mo), CFL 2–4, Viscosity (honey) 1e-2 (use Viscosity preset), Surface Tension 0.2–0.5, Cache EXR/VDB or UNI, mesh: Mesh enabled upres 2, particle radius 1.0; mesh smoothing positive 1 negative 1 ("Smooth"), Mesh generator 'IMPROVED'. Use Substeps and adaptive time. Blender: "Flip Fluids" addon (commercial) is better; Houdini FLIP is best. [E5·V2]

**Render.** Cycles 512+ (glass & volume), Transmission bounces 16–32, denoise lightly; 24–60 fps; motion blur off for sim-based slow-mo (or short shutter 0.2). Exposure; AgX Contrast.

**Post.** Slight glow, vignette, saturation on liquids; tiny grain; depth grading.

**Recipe.** Domain (cube 2–4 m) + Flow (Fluid, initial velocity/inflow) + Effector (collision objects) → set resolution (test at 64 → final 192–256) → bake (disk cache, GPU cannot—CPU, long) → mesh → material → lights → render.

```python
bpy.ops.mesh.primitive_cube_add(size=2); dom=bpy.context.object
bpy.ops.object.modifier_add(type='FLUID'); dom.modifiers["Fluid"].fluid_type='DOMAIN'
ds=dom.modifiers["Fluid"].domain_settings; ds.domain_type='LIQUID'; ds.resolution_max=192
ds.use_mesh=True; ds.mesh_scale=2 if hasattr(ds,"mesh_scale") else None
ds.cache_type='ALL'; ds.time_scale=0.3
```
Cheaper: GN/metaball based "fake fluid", shape-key sloshing, or displacement-driven ink blooms (Noise texture + Wave) — use when the agent needs speed.

**Three.js.** Hard: use screen-space fluid rendering (particles + depth blur + normals + refraction) or marching-cubes metaballs (`MarchingCubes` in examples) with MeshPhysicalMaterial transmission; real physics heavy; prefer pre-rendered Blender/Houdini video.

**AI assist.** AI video models (Veo/Kling/Runway/Sora-class) are surprisingly strong at liquid macro slow-motion [E5·V2]; use for B-roll or splash plates, composite behind/overlay with Screen blend. Prompt: "macro slow motion milk splash, black background, rim light, 1000fps, ultra detailed droplets".

**References.** Houdini FLIP (Entagma tutorials), Real-Flow, Blender "Mantaflow", product ads (Fanta/Sprite CGI splashes), "Coke / Pepsi pour CGI", Beeple liquid renders; Phil Lewis? skip. [E5·V2]

**Perception/use.** Sensory, refreshing, premium food/beverage/cosmetic. Effort: high (sim time). **Cheap:** low-res blocky meshes, no refraction, wrong viscosity, gray water, bad foam. **Premium:** thin film tendrils, droplets, motion at right time-scale, perfect backlight.

---

### 2.11 Architectural visualization flythrough

**Traits.** Photoreal interiors/exteriors; golden-hour; wide lenses; glossy floors w/ reflections; human-scale props; fog haze; slow glides (drone, dolly); balanced contrast.

**Palette.** Natural: warm `#F2E6D2 #C9B79C #2F3B3A #8FA89B`, sky `#BFD9EC`; evening `#FF9E5E` sun vs `#274472` shadows. Brand-neutral materials (white plaster `#E9E6DF`).

**Materials.**
- Plaster/paint: base `#E9E6DF`, Rough 0.85, spec 0.4, subtle bump noise 0.02.
- Wood floor: Rough 0.35–0.5 + wood image texture + clear coat 0.2 rough 0.1.
- Concrete: Rough 0.8, noise bump 0.2 scale 200 + AO-driven stain.
- Glass (windows): Trans 1, Rough 0, IOR 1.5, thin-walled (single plane) — or use "Thin Glass" trick.
- Metal (black steel): Metal 1, Rough 0.4, base `#2A2A2A`.
- Fabric: Rough 0.9, Sheen 0.6, bump weave.
Use PBR texture sets (Poly Haven/ambientCG), triplanar/UV scaled real-world (Mapping scale in meters).

**Lighting.** Exterior: Sky Texture type `MULTIPLE_SCATTERING` (replaces Nishita; verified enum in 5.3.1), sun elevation 8–15° (golden hour) sun strength 1–2 (as Sky: sun intensity 1.0), sun angle 0.5°; Cycles "Light Tree", add Portals (Area Light > Portal) at windows for interior (huge noise reduction). Interior accent: warm practicals 2700 K 50–300 W; coves/LED strips emission strip. Volumetric haze: World/volume cube Scatter density 0.005 anisotropy 0.4 for god-rays. Key to fill: exterior sun : sky ≈ 6:1; interior light lift via exposure +1 EV through AgX.

**Camera.** 18–24 mm interiors (shift lens to correct verticals; Shift Y 0.1–0.2), 35 mm exteriors; camera height 1.2–1.6 m (human eye 1.6) or 0.8 m for low hero; flythrough: spline path (Follow Path) with Bezier ease, speed 0.5–1.2 m/s interiors (human walk) or 3–6 m/s drone; durations 20–40 s, cut at 5–8 s shots. DOF f/8 (deep), subtle.

**Animation.** Smooth camera, no head-bob unless POV; subtle environment (curtains, tree leaf wind, water ripple, moving cars), time-lapse of sun for facade (sun rotate).

**Render.** Cycles 256–512, adaptive, denoise OIDN + albedo/normal, GPU; Filmic/AgX Look "Low Contrast" or Medium Contrast for realism; 4K; motion blur on; bounces 12.

**Post.** Glare (streaks off; fog glow subtle), lens distortion small barrel 0.01, vignette 10%, exposure fine-tune, LUT cinematic neutral, grain 0.02. Add flare if sun in frame.

**Recipe.** Model/Import (SketchUp/Revit/IFC via Blender-BIM or GLB) → apply PBR → scale correct → lights (HDRI exterior + portals) → populate (Poly Haven plants, Scatter) → camera path → test → final.

**Three.js.** Real-time walkthrough possible with baked lightmaps + KTX2 textures; not cinematic. For video: Blender.

**AI assist.** Strong for concept & mood (AI renders from massing), AI image-to-video for "flythrough" of stills (cheap fake) and people/vegetation plates; AI upscaling. Depth-map 2.5D parallax from a rendered still as a quick flythrough cheat.

**References.** Corona/V-Ray archviz pros (Beauty and the Bit, Boomhaus, MIR, Mir.no), Blender archviz tutorials (Blender Guru "Interior", CG Boost, Ian Hubert), Unreal/Twinmotion.

**Perception/use.** Aspirational/real estate. Effort: high (modeling), medium with assets. **Cheap:** empty rooms, white-void, no light variation, sharp unnatural CG. **Premium:** lived-in clutter, controlled color temperature contrast, window light shaping, subtle haze.

---

### 2.12 Sci-fi HUD / hologram / tech

**Traits.** Glowing cyan/orange line-work, wireframes, holographic projections with scanlines & flicker, data readouts, parallax UI layers in 3D space, grid floors; Ash Thorp, Territory Studio (Blade Runner 2049, Ex Machina), GMUNK.

**Palette.** `#00E5FF #00FFC6 #FF8A00 #FF2E63 #0A0F1E #0B1220` + near-white `#E0FBFF` for core highlights; dark navy bg, never pure black (#05070D).

**Materials.** Emission shaders: Emission Color + strength 5–30; hologram: Principled Alpha 0.4, Emission 3–8, Fresnel-based edge glow (Layer Weight Facing → Color Ramp → Emission), scanline = Wave texture bands (Z, scale 150, distortion 0, bands) × time, Voronoi glitch; wireframe: Wireframe node (size 0.003) → emission. Glass panels: Trans 0.7 rough 0.1 + bright edge emission.

**Lighting.** Self-illumination; subtle dark fill; colored volumetric haze (Volume Scatter 0.02, color cyan, anisotropy 0.5) with spot-lights / light cones; bloom is critical. Ratio: emissive elements 1.0–10 vs ambient 0.05.

**Camera.** 24–35 mm, push-ins 2–4 s, rack focus between layers, slight handheld shake, Dutch tilt; parallax layers z offsets.

**Animation.** Easing: fast in, slow out (expo out), data counters, typed text (Remotion overlay), draw-on strokes (Bezier "bevel factor" 0→1 over 20–40 frames), glitch on beats, flicker random (noise on emission 0.8–1.0 at 12 Hz), scan sweeps.

**Render.** EEVEE (Bloom replaced in 4.2 by compositor Glare; use Glare node Bloom, threshold 0.8, size 7; EEVEE `use_bloom` removed in 4.2) or Cycles 64 for volumetrics; Standard/AgX 'None'; film transparent for compositing with 2D UI. [E4·V2]

**Post.** Glare Bloom + streaks (4 streaks, 0.6 threshold), CA 0.005–0.01, scanlines overlay (opacity 0.1), vignette, noise 0.05, slight blur/halation, color grade teal/orange.

**Recipe.** Curves with bevel (depth 0.002) → emission cyan; wire spheres (Mesh to Curve) → GN instancing rings; HUD UI in 2D (Remotion/After-Effects-like), composite with 3D passes; grid floor with distance fade (Gradient Texture alpha).

```python
em=principled("HUD","#000000",rough=1.0,emit="#00E5FF",emit_str=12.0)
# bloom compositor
# see post() in section 3 (Blender 5.x compositor API) — Glare params are node inputs: Type='Bloom', Threshold=0.8, Strength, Quality
```
Note: in Blender 5.3.1 `scene.node_tree` is gone; use `scene.compositing_node_group`, there is no `CompositorNodeComposite` (use `NodeGroupOutput`), and Glare settings are input sockets. [T·V2·bpy5.3.1]

**Three.js.** Superb: additive blending, `UnrealBloomPass` / postprocessing Bloom (luminanceThreshold 0.2, intensity 1.2), line2 (fat lines), shader scanlines, `Html` overlays; r3f-perf. Great for HUDs.

**AI assist.** AI image generation for HUD concept art & UI elements; but legibility of text poor → compose real text in Remotion. Prompt: "futuristic HUD interface, cyan holographic lines, dark navy, depth, glow, Ash Thorp style".

**References.** Territory Studio, Ash Thorp (Ghost in the Shell, Ender's Game), GMUNK, Perception (Marvel UI), Blade Runner 2049, Iron Man; Elastic, Mill+ for title sequences.

**Perception/use.** Tech, AI, security, gaming, fintech. Effort: low–medium. **Cheap:** mono-color, over-bloom, readable nonsense, pure black bg. **Premium:** typographic rigor, hierarchy, subtle depth/atmosphere, restrained glow, real data.

---

### 2.13 Data / infographic 3D

**Traits.** 3D bar/columns, glass cylinders, globes with arcs, animated counters, isometric maps, clean material with a single accent; designed for legibility.

**Palette.** Neutral base `#F2F4F8` / `#0E1116` + 1–2 accent `#3D5AFE #FF5D8F`; categorical ≤ 5 hues (colorblind-safe `#4E79A7 #F28E2B #E15759 #76B7B2 #59A14F`).

**Materials.** Matte/soft plastic Rough 0.4 + subtle clearcoat; glass columns Trans 0.8 Rough 0.05 + inner emissive fill; text extruded Rough 0.3.

**Lighting.** 3-point soft (key 4 m area 800 W, rim 400 W, ambient 0.6 world). Contact shadows. Clear background with gentle gradient.

**Camera.** 35–50 mm; slight 3/4 high angle; ortho for map-like; reveal orbit 10°.

**Animation.** Bars grow 0→value with ease-out (cubic), 1–1.5 s, stagger 3–5 frames; counters in sync with Remotion text; camera slowly dollies; highlights pulse; **data-driven**: read JSON → build scene via bpy/Three.js (deterministic).

**Render.** EEVEE/Cycles 64; Standard view for color accuracy; 30 fps; 1080p.

**Post.** Minimal: slight bloom, no grain. 2D labels from Remotion/SVG, not rendered text (crisper, editable).

**Recipe.** `for i,v in enumerate(data)`: add cube scaled Z=v, origin at base, bevel 0.02; animate scale.z keyframes; label as 3D text (or HTML overlay); camera framing computed from bounding box.

```python
def bars(values, spacing=1.2, color="#3D5AFE"):
    objs=[]
    for i,v in enumerate(values):
        bpy.ops.mesh.primitive_cube_add(size=1,location=(i*spacing,0,0)); o=bpy.context.object
        o.scale=(0.5,0.5,0.001); o.data.materials.append(principled(f"b{i}",color,0.4,coat=0.3))
        bevel(o,0.03,3)
        for f,s in ((1+i*4,0.001),(30+i*4,v)):
            o.scale.z=s; o.location.z=s/2; o.keyframe_insert("scale",frame=f); o.keyframe_insert("location",frame=f)
        objs.append(o)
    return objs
```

**Three.js.** Ideal: instanced bars, drei `Text3D`/`Text`, d3-scale, react-spring/frame-driven easing; globe with `three-globe` (arcs, hex polygons).

**AI assist.** Layout ideas and color; no data generation by AI visuals. Keep numbers precise.

**References.** Kurzgesagt, The Pudding, NYT/FT 3D charts, Bloomberg, Mapbox 3D buildings, Apple keynote data scenes.

**Perception/use.** Authority, clarity. Effort: low (fully programmatic). **Cheap:** random gradient, unreadable labels, wobble. **Premium:** disciplined palette, aligned grid, motion that clarifies.

---

### 2.14 Typography in 3D (extruded / kinetic 3D type)

**Traits.** Bold sans/display letters with depth, bevel and glossy/matte/chrome/glass/fabric material; inflatable "balloon" type; liquid/melting; letters tumbling in with physics; text integrated into scenes.

**Palette.** Single saturated accent on neutral; chrome on dark; balloon pastel+pink; gradient `#FF5E3A #FFB100`.

**Materials.** Glossy plastic (Rough 0.2 Coat 1), brushed metal (Rough 0.3 Metal 1 aniso), inflatable: Rough 0.15 + Subdiv + inflate (Shrinkwrap/GN), glass (Trans 1, Rough 0.05), neon tube (Emission + glass tube).

**Lighting.** Large key soft + rim strips; for chrome use strip-HDRI; background gradient; contact shadows; letter-sized 3 m softbox.

**Camera.** 50–85 mm, orbit/dolly through letters, tilt; reading time minimum 1.5–2 s per word; end on static legible frame 1 s.

**Animation.** Staggered letter reveals (3–5 f), overshoot (back 10–15%), rotation flips, rigid-body drop with bounce; kinetic: Text → per-letter via GN (Split into letters: Instances from `String to Curves` → Fill Curve → Extrude). Camera ease-out 40 f.

**Render.** Cycles/EEVEE; Standard/AgX; alpha.

**Post.** Bloom, grain, CA.

**Recipe.** Add Text object (font OTF/TTF, extrude 0.1, bevel depth 0.01–0.02, resolution 12) → convert to mesh → material → GN for per-letter animation using `String to Curves` + `Realize` index; physics: Rigid body + ground; inflatable: Solidify + Subdiv + Shrink-fatten.

```python
bpy.ops.object.text_add(); t=bpy.context.object; t.data.body="FUTURE"
t.data.extrude=0.12; t.data.bevel_depth=0.015; t.data.bevel_resolution=4
t.data.font=bpy.data.fonts.load("/path/Font-Bold.ttf"); t.data.materials.append(principled("T","#FF5E3A",0.25,coat=1.0))
```

**Three.js.** drei `Text3D` (typeface JSON) / `Text` (troika, SDF); extrude via `TextGeometry`; MeshPhysicalMaterial; Remotion-deterministic.

**AI assist.** AI image gen for 3D type styles ("3D inflated letters pastel") — decent but misspells; use for style board only, render actual text in Blender.

**References.** ManvsMachine, Studio Dumbar, 36 Days of Type (Instagram), Mikael Gustafsson?, Dribbble 3D type; Blender tutorials "3D Typography" (Polyfjord, Ducky 3D, Remington Graphics).

**Perception/use.** Title cards, hero posters, brand sting. Effort: low. **Cheap:** default bevel, Arial, thin extrusion, flat lighting. **Premium:** custom font, kerned, light-sculpted bevels, tactile materials, choreography of reveals.

---

### 2.15 Miniature / tilt-shift worlds

**Traits.** Real-world scenes made to look like toy models via strong DOF blur at top/bottom, saturated color, high elevated angle, 30–50° high-angle shots; could be CG city "model" with fake detail; time-lapse movement.

**Palette.** Boost saturation +20–30%, contrast +10%, warm daylight `#FFE9C7`; colors toy-like `#E63946 #F1FAEE #457B9D #FFB703`.

**Materials.** Slightly glossy plastic/painted wood: Rough 0.5, spec 0.5, Coat 0.1, soft SSS 0.05; micro "paint" bump, visible glue edges; tiny scale details (cars with plastic reflective glass).

**Lighting.** Strong sun (strength 4, angle 1°) + bright sky; high contrast shadows; ambient 0.5; DOF is the tell.

**Camera.** 85–135 mm tele from elevated 30–45°; use real small-scale (set objects ~ 10 cm tall, camera 0.5 m away) with f/2.8 for authentic DOF; or compositor fake tilt-shift: Mask (linear gradient) → Blur (Bokeh) 20–50 px; 24 fps or stepped 12 fps; time-lapse feel (speed ×4 – ×20 compress).

**Animation.** Traffic/people looping on paths (Follow Path, constant speed), blink lights, stepped time-lapse; slow orbit.

**Render.** Cycles/EEVEE; AgX Punchy; 4K→1080 downsample.

**Post.** Tilt-shift blur, saturation +25%, vignette 12%, slight bloom; sharpen focus band.

**Recipe.** Real scale mini-world or city GN → camera DOF in physical scale → grade → post blur gradient.

**Three.js.** `TiltShiftEffect`/ `@react-three/postprocessing` (TiltShift2), bokeh pass; fits well real-time.

**AI assist.** Image models do tilt-shift miniature strongly; AI video "miniature effect" restyle of drone footage; Blender city generator add-ons (Blosm).

**References.** Olivo Barbieri "Site Specific", Keith Loutit's Bathtub IV, Blender tilt-shift tutorials; Tiny Planet-like clips. 

**Perception/use.** Charming, reflective, travel/real-estate/maps. Effort: low. **Cheap:** blur too strong everywhere; **Premium:** consistent scale cues, toy materials.

---

### 2.16 Voxel

**Traits.** Cube-grid assets (Minecraft/MagicaVoxel), tiny cubes with soft AO, bright palette, isometric diorama or procedural voxel landscapes; 2025 “voxel art” revival as NFT/game/trailer look.

**Palette.** `#FFCB77 #FE6D73 #17C3B2 #227C9D #FEF9EF`.

**Materials.** Principled matte Rough 0.6, optional light bevel (0.02 of cube) for edge catch; emissive lava/water translucent; color by vertex color/attribute from GN.

**Lighting.** Soft sun (strength 3, angle 5°) + sky; strong AO (Cycles) or EEVEE GTAO; bounce key; fog for depth.

**Camera.** Ortho/35 mm tele, orbit slowly; DOF f/5.6 tilt for depth.

**Animation.** Cubes build in via instancing scale 0→1 stagger by distance (GN Instance on Points scale from Noise/Index time offset), explosion "voxel decay", water ripple (height wave), day cycle.

**Render.** Cycles 64 (cheap with denoise) / EEVEE; AgX base; 1080p.

**Post.** Bloom, vignette, subtle grain, pixel-crisp (no AA blur).

**Recipe.** GN: Volume Cube / Mesh to Volume (voxel size 0.05) → Volume to Mesh (Grid → points) → Instance on Points cube (scale voxel) with colors; or Import MagicaVoxel .vox (add-on) → bevel; instance with random 3% scale/color variation (important!).

```python
# per-instance variation hints in GN: Random Value (FLOAT) scale 0.97–1.0, hue ±3%
```

**Three.js.** InstancedMesh with `instanceColor`; greedy meshing for >1M voxels; AO baked into vertex color; R3F perfect.

**AI assist.** Generate voxel concept; Voxel-style image prompts "isometric voxel art, MagicaVoxel render".

**References.** MagicaVoxel renders, Minecraft cinematic (Mojang trailers, Chunk), Teardown, "Voxel" artists on Behance.

**Perception/use.** Game-adjacent nostalgia, indie, build/creation messaging. Effort: low–medium. **Cheap:** uniform color, no AO. **Premium:** random micro-variation, glowing details, volumetrics.

---

### 2.17 Paper-craft 3D

**Traits.** Layered cut-paper (depth layers with drop shadow), folded origami, pop-up books; fibrous paper texture, soft translucent edges, subtle shadow gradients; stop-frame cadence; Netflix title sequences, Google doodles, Kurzgesagt? no; "paper layers" Behance.

**Palette.** Layered analogous `#FFE5D9 #FFCAD4 #F4ACB7 #9D8189 #6D6875`; bright craft `#E63946 #F1FAEE #A8DADC #457B9D #1D3557`.

**Materials.** Principled base color, Rough 0.9, spec 0.2, Sheen 0.3, SSS 0.1 radius (0.3) scale 0.01 for translucency, Translucent via Trans 0.05; paper fiber bump (Noise 600 scale + Musgrave stretched), edge bevel 0.5 mm, slight color gradient per layer; fold crease via bump lines. Thickness: Solidify 0.002–0.004 m.

**Lighting.** Soft top-left area 2 m 500–800 W (shadows soft but defined, gives layer depth); background paper bright; rim low. AO important between layers; shadow offset (gap) 3–10 mm.

**Camera.** 50 mm front-on ortho-like with slight parallax orbit ±6°; push-in 4 s; DOF f/4 to blur far layers.

**Animation.** Layered parallax (z-depth proportional drift), folding via Simple Deform bend / shape keys, pop-up via rotate hinges (ease-out-back), stop-motion stepped 8–12 fps; cut-out jitter.

**Render.** Cycles 128 + denoise (soft shadows) or EEVEE with contact shadows; Standard/AgX low contrast; grain 0.04.

**Post.** Paper-grain overlay (multiply), vignette, soft CA none, warm LUT.

**Recipe.** SVG import → Convert to mesh → extrude (0.003) → stack layers at z increments 0.01–0.03 → paper material → lights → parallax camera. `bpy.ops.import_curve.svg(filepath=...)`.

**Three.js.** Layered planes with `Shape/ExtrudeGeometry`, MeshStandardMaterial + paper normalMap, DirectionalLight with `shadow.radius` and soft shadows, parallax via camera.

**AI assist.** AI generates layer illustrations ("paper cut layered art, vector, flat colors") → vectorize/segment into layers (SAM) → extrude. Prompt: "layered paper cut craft scene, soft shadows, depth".

**References.** Google paper doodles, Netflix "Pinocchio"? no; "Paper layers" Behance; Blender SVG→paper craft tutorials; Pixar short "Paperman"? (2D). Use generic.

**Perception/use.** Handmade, calm, educational, children, editorial. Effort: low–medium. **Cheap:** flat extruded layers with hard shadow, no paper texture. **Premium:** thickness edge highlights, layered shadows, grain, parallax.

---

### 2.18 Neon / cyberpunk city

**Traits.** Rain-slick streets, magenta/cyan neon, volumetric fog, signage, holograms, dense vertical city, wet reflections, Blade Runner/Akira; night scenes, backlit silhouettes.

**Palette.** `#FF2E97 #00F0FF #7B2CFF #FFD400 #0B0B18` (bg `#05050F`), steam `#2B2B45`; highlights near-white with color halos.

**Materials.** Wet asphalt: base `#0A0A0C`, Rough 0.12–0.25 (puddle mask roughness 0.02 via Noise threshold), Metal 0, spec 0.5, Coat 0.5 for sheen; concrete Rough 0.8; metal Rough 0.4; neon tubes: Emission strength 10–50 + glass tube Trans 1; signs: emission texture (strength 8–20) + bloom.

**Lighting.** Emissive neon as sole key (area lights matching signs, 100–400 W each), color split (magenta left, cyan right), background volumetric fog density 0.01–0.03 anisotropy 0.3–0.6, rim lights; HDRI night city 0.1; ratio ≥ 8:1 highlights to shadow. Rain: particles/streak shader + wet.

**Camera.** 24–35 mm, low angle, rack focus on neon, tracking shot through alley, 5–10 s; handheld sway 1–2%; anamorphic look: oval bokeh (DOF blades 5–8, ratio 1.5–2), CA.

**Animation.** Flickering neon (random noise on emission 0.6–1), moving vehicles with light streaks (motion blur long shutter 0.75), rain falling, steam rising, holo-ads; slow camera push.

**Render.** Cycles 256 + denoise (volumes cost), Volume bounces 2, Step rate 1.0, or EEVEE ray tracing + Volumetrics (tile 4 px, samples 64) [E5·V2]; AgX High Contrast/Punchy (to control neon clipping); 2.39:1.

**Post.** Bloom strong (threshold 0.5–0.8, size 8–9, mix 0.2), CA 0.006, scanline/grain 0.06, halation, teal-magenta LUT, vignette 15%, glass lens flare/ghost.

**Recipe.** Kitbash city (Quaternius/Kenney/GN procedural building: Grid → extrude random heights → window emission via Noise threshold) → wet road → neon signs → fog volume cube → camera → bloom.

```python
# procedural building windows emission
# in shader: Checker/Brick texture -> Noise threshold (random) -> Emission strength 8 with warm/cool ramp
```
```python
bpy.ops.mesh.primitive_cube_add(size=200,location=(0,0,60)); v=bpy.context.object  # fog domain
mat=bpy.data.materials.new("Fog"); mat.use_nodes=True; nt=mat.node_tree
nt.nodes.remove(nt.nodes["Principled BSDF"]); vs=nt.nodes.new("ShaderNodeVolumeScatter")
vs.inputs["Density"].default_value=0.02; vs.inputs["Anisotropy"].default_value=0.4
nt.links.new(vs.outputs[0],nt.nodes["Material Output"].inputs["Volume"]); v.data.materials.append(mat); v.display_type="WIRE"
```

**Three.js.** Bloom, `Fog`, MeshStandard emissive, reflective floor (`MeshReflectorMaterial` from drei), SSR/ SSGI (postprocessing `SSGIEffect` [E5·V2]), rain particles; strong in R3F.

**AI assist.** Concept/plate generation (AI is extremely good at neon cityscapes); AI image-to-video for establishing shots; match style with LUT. Prompt: "cyberpunk alley at night, rain, wet asphalt reflections, magenta and cyan neon signs, volumetric fog, anamorphic lens, cinematic".

**References.** Blade Runner 2049, Cyberpunk 2077 trailers, Akira, Ian Hubert, Beeple "Cyber", Paul Roberts? (skip), Kitbash3D "Neo City" (premium kit; license).

**Perception/use.** Gaming, music, crypto/AI, fashion edgy. Effort: medium (kitbash). **Cheap:** pure cyan/magenta everywhere, no fog depth, flat reflections. **Premium:** color-contrast logic, grime, practicals, hazy depth, anamorphic details.

---

### 2.19 Nature / landscape cinematic

**Traits.** Photoreal terrain, volumetric clouds, god rays, water, vegetation, drone shots; golden/blue hour; atmospheric perspective; fantasy or realistic; 2025: Blender Geometry Nodes landscapes & Gaea/World Machine terrains.

**Palette.** Golden hour: `#FFB35A #E5784B #2B4F5E #A8C5B0`; alpine blue `#8FB6D9 #E8EEF2 #3E5C52`.

**Materials.** Terrain: layered rock/grass/snow via slope & height masks (Geometry Nodes Normal Z + noise); grass Principled Rough 0.55 + SSS 0.2 + translucency (Trans 0.1, via Translucent BSDF mix 0.3) ; water: Trans 1, Rough 0.02, IOR 1.333, depth absorption color `#1E5F74` density 0.3 + wave displace bump; snow SSS 0.5 radius (1,0.5,0.3) scale 0.1, Rough 0.6; clouds: Volume Principled density 0.3 + Noise.

**Lighting.** Nishita/Sky Texture (sun elevation 3–10° golden hour, 15–25° morning, turbidity 2–3, altitude set; Blender 5.0 multiple scattering), sun strength 1–1.5; fog/aerial perspective: Mist pass or Volume Scatter 0.001 (world volume, density 0.0008–0.003, anisotropy 0.6) for god rays; HDRI of real sky (Poly Haven) for realism; ratio sun:sky ≈ 6:1.

**Camera.** 24–35 mm wide; drone moves at 5–15 m/s forward + slow tilt; or 70–135 mm telephoto compress layers; DOF f/8 deep; sensor 36mm; cinematic 2.39:1.

**Animation.** Wind: Wave/Noise displacement on grass via GN, drift clouds (UV scroll), water wave (Ocean modifier: resolution 16, size 100, wind 12, depth 200, choppiness 1.0, wave alignment 0.8); slow time-of-day.

**Render.** Cycles 256–512 + denoise, Light Tree, volumes bounces 2; AgX Look Medium; 4K; subtle motion blur.

**Post.** Aerial haze via Mist pass lift; Glare sun (streaks 4, fade 0.9); grade teal-orange 'film'; grain 0.03; vignette; CA tiny.

**Recipe.** Terrain: Grid 1024² + GN noise (domain warp, fBm, erosion via Gaea heightmap import) → displacement → material mask → scatter (GN Distribute Points on Faces + Instance on Points trees/rocks with density from slope) → Ocean modifier → Sky + Fog → camera path. Use Geo-Scatter/Botaniq add-ons if available (premium).

**Three.js.** Heightmap terrain with `Sky` (three/examples), fog, `Water` shader, instanced grass; `three-stdlib`; Remotion offline heavy but ok at 1080p; drei `Sky`, `Cloud`.

**AI assist.** AI-generated panoramas as skyboxes/HDRI; AI image-to-video for drone flythrough of landscape stills (works well); AI upscaling; heightmap generation from image for terrain. Prompt: "cinematic aerial landscape, golden hour, volumetric fog, snow mountains, 24mm".

**References.** Blender landscapes by Kamel? skip; Blender Studio "Wing It"? (cartoon), Gaea/Quixel, Unreal "Rural Australia", Beeple "Landscape"; Polyfjord/Blender Guru "Realistic Mountain" tutorials; Alexander Sporykhin? skip. Use generic references.

**Perception/use.** Awe, travel, sustainability, automotive backdrops. Effort: high; AI plates cheaper. **Cheap:** uniform scatter, no atmospheric perspective, repeating textures. **Premium:** haze layers, scale cues, believable water/shorelines.

---

### 2.20 Character 3D (Pixar-like)

**Traits.** Stylized appealing proportions, large eyes, expressive face rig, subsurface skin, groomed hair/fur, soft studio-key lighting, rich saturated color, acting with strong timing; "Pixar" style requires rigging, facial animation, hair sim — the highest-effort 3D style.

**Palette.** Warm skin `#E8B38B` with SSS radius red; saturated background; complementary key/rim (warm/cool) `#FFD7A8 / #7FB2FF`.

**Materials.**
- Skin: base `#E8B38B`, SSS Weight 0.5–0.8 radius (1.0,0.35,0.2) scale 0.3 cm→(m) 0.003–0.01, Rough 0.4 + spec 0.5, sheen 0.2, microbump pores.
- Eyes: cornea Trans 1 Rough 0 IOR 1.376 over sclera Rough 0.3 + iris texture (parallax depth), wet look: coat 1.
- Hair/fur: Principled Hair BSDF (Chiang): Melanin 0.3–0.8, Roughness 0.3, Coat 0.1, Random Color 0.1; Blender Hair Curves 20–50k with GN.
- Cloth: Sheen 0.5–1.0 Rough 0.7 + weave bump.

**Lighting.** Key large soft 3–5 m 500–1000 W warm 4500 K at 45° front-side; rim cool 7000 K 400 W; fill bounce 0.3; eye catchlights deliberate (small rectangular softbox reflected in cornea); background separated by lights.

**Camera.** 50–85 mm; shot design; DOF f/2.8–4; movement motivated; long takes minimal.

**Animation.** 12 principles; body on 1s, face broken-into-hold; blink every 3–5 s (2–3 frames close), saccades, overshoot; lip-sync (phoneme). AI-assist mocap (Move AI/ Rokoko / Plask / video mocap [E5·V2]); Rigify rig; Faceit add-on [E5·V2]. Cloth/hair sims.

**Render.** Cycles 256+ (SSS & hair), denoise; AgX Low contrast; 24 fps, motion blur.

**Post.** Light bloom, subtle grain, filmic grade, vignette small.

**Recipe.** Free base meshes (MB-Lab, Blender Studio rigs "Rain/Ellie/Sprite" CC-BY from Blender Studio — pre-rigged, excellent for agent use), Mixamo anim retarget, grooming via hair curves, shading above. **Agent tip:** do not model characters from scratch; use rigged CC assets + retarget; or use AI image→3D character then Mixamo auto-rig.

**Three.js.** GLTF characters (Ready Player Me / Mixamo), SkinnedMesh, morph targets for visemes, `useAnimations`; MeshPhysicalMaterial w/ `sheen`, SSS faked via `thickness` / `transmission`. Quality limited but fine for web explainers.

**AI assist.** Image→3D character (Meshy/Tripo/Hunyuan3D/Rodin class), AI texture, AI motion capture from video, voice+lip-sync (audio→visemes; Rhubarb), AI "Pixar-style" image generators for concept and 2.5D animation.

**References.** Pixar (Inside Out 2, Elemental), Illumination, Blender Studio open movies (Sprite Fright, Charge, Wing It!), Netflix "Nimona", Arcane, Fortnite; Ian Hubert (Lazy Tutorials, non-Pixar), CGMatter.

**Perception/use.** Emotional connection, mascots. Effort: very high; agent: hard. **Cheap:** dead eyes, plastic skin, no secondary motion, linear timing. **Premium:** SSS skin, wet eyes, groomed hair, acting beats.

---

### 2.21 Medical / scientific visualization (molecules, cells, anatomy)

**Traits.** Translucent membranes, bioluminescent proteins, depth-of-field shallow, microscopic fly-throughs, color-coded structures, semi-transparent anatomy with SSS; "Drew Berry" / "Nucleus Medical" / "Random42" style; typical orange/red & blue/teal.

**Palette.** Cell: `#FF6B6B #FFD166 #06D6A0 #118AB2 #073B4C`; bioluminescent on dark `#0A0A23` with `#00F5D4`; anatomy muscle `#B33A3A`, bone `#E8DCC0`, nerve `#FFE066`.

**Materials.** Membrane: Trans 0.8 Rough 0.1 SSS 0.6 (radius 0.5,0.3,0.2), Sheen 0.2, Coat 0.3; protein surfaces: Rough 0.35 + Subsurface 0.2, color-coded (Atoms: Blender add-ons Molecular Nodes (GN) import PDB/AlphaFold [E4·V2]); flesh: SSS 0.5 radius (1,0.2,0.1) Rough 0.4; fluid medium: volume scatter 0.02 blue-green; glowing: emission 3–8.

**Lighting.** Backlight + rim (cyan), soft key; volumetric Scatter 0.02–0.05 for "in-body" haze; depth cueing (fog by Z). For macro cells: area lights large 4 m, 1000 W; DOF strong f/1.4–2.8 on micro scale.

**Camera.** 35–85 mm; macro "in-cell" fly-throughs 8–15 s, depth parallax; slow orbit around molecule 360° 10–15 s.

**Animation.** Brownian motion (noise displacement low amplitude), instancing thousands (GN), docking motions (ease in-out), cytoskeleton conveyor motion; keep scientific accuracy; Molecular Nodes animates trajectories (MD sims). Real-time pulsation (heartbeat 72 bpm, 0.83 s per beat).

**Render.** Cycles 256 + denoise (SSS & volumes), Light Tree; AgX Medium; 4K for detail.

**Post.** Glow (bloom soft), DOF, grade; labels in post (2D lines & text in Remotion).

**Recipe.** Molecular Nodes: import PDB (e.g., 1TUP) → style ball-and-stick/surface → color by chain → animate; or scatter instanced proteins (cube/ico placeholders w/ displacement) in cell volume; anatomy via free models (BodyParts3D, Z-Anatomy, Sketchfab CC) with materials.

**Three.js.** 3Dmol.js / NGL viewer / Mol* for molecular; GLTF anatomy with transparent layers (`transmission`, `depthWrite false`); heavy for video.

**AI assist.** AlphaFold structures (free), AI illustration for concept; image→video for cell fly-throughs (risky scientifically); prompt carefully and label as illustrative.

**References.** Drew Berry (WEHI), Harvard "Inner Life of the Cell" (XVIVO), Random42, Nucleus Medical Media, Molecular Nodes, Janet Iwasa, Blender Medical add-ons.

**Perception/use.** Trust, authority; biotech, pharma, education. Effort: medium (assets exist). **Cheap:** plastic-blobs, no depth cues, inaccurate structures. **Premium:** correct structure, believable scale/crowding, soft translucency, restrained color coding.

---

### 2.22 Space / cosmic visualization

**Traits.** Stars with parallax depth, planets with atmosphere glow, nebula volumes, lens flares, hard sun light vs black shadows, scale awe; slow cosmic camera moves; sci-fi or documentary.

**Palette.** Void `#02030A`; nebula `#2B1055 #7597DE #FF6F91 #FFC75F`; sun `#FFEAD0`; planet earth blue `#2E6FBF`.

**Materials.** Planet: albedo (NASA Blue Marble / Solar System Scope textures CC-BY), Principled Rough 0.6–0.9, bump from height map, cloud layer sphere (Alpha, Rough 0.5, slightly larger 1.003), city lights emission (night texture strength 2–4 masked by shadow side); atmosphere: sphere 1.02 scale Volume Scatter / Fresnel emission rim (blue `#6FB3FF` strength 3, Layer Weight Facing); sun: Emission 100–1000 (color `#FFEBD0`) + glare; stars: instanced points or HDRI; nebula: Volume Principled/Noise with color ramp, density 0.2.

**Lighting.** Single Sun lamp strength 4–6 (hard, angle 0.5°), world strength 0.02 (starfield HDRI e.g., NASA SVS Deep Star Maps 4K–8K), subtle blue fill from planet 0.05; strong rim at terminator.

**Camera.** 35–85 mm; keep scale cheats: don't render true scale; move slowly (ease-in-out 8–15 s); lens flare; slight roll; parallax with foreground dust particles.

**Animation.** Planet rotation 0.5–2 rpm visual (cheat), orbital motion; ring particles; camera orbit/dolly; star twinkle; warp-speed for fx. Loops: planet rotation loops seamlessly (360° linear).

**Render.** Cycles 128–256 (volumes), denoise; EEVEE fine for planets; AgX High Contrast; 4K/2.39:1.

**Post.** Glare streaks/Fog glow for sun, bloom, CA 0.004, grain 0.04, color grade teal-orange; lens flare plugin or compositor ghosts.

**Recipe.** UV sphere (segments 128) → textures → cloud sphere → atmosphere shell → sun lamp → starfield world → camera path → glare.

**Three.js.** Excellent: `SphereGeometry` + textures, Fresnel atmosphere shader, `Points` stars, `UnrealBloom`, sun lens flare (drei `Lensflare`).

**AI assist.** AI panoramas for nebula/skyboxes, AI planet textures (equirect), AI image-to-video fly-by.

**References.** NASA SVS, Interstellar, Kurzgesagt, Scott Manley, Beeple space, Blender "Cosmos Laundromat", Space Engine (Wasp), Outer Wilds.

**Perception/use.** Awe; science/tech/AI infra/crypto brand epics. Effort: low–medium. **Cheap:** star noise HDRI blur, planet without atmosphere, glow everywhere. **Premium:** terminator detail, thin atmosphere rim, restraint on glow, scale parallax.

---

### 2.23 Retro 3D (PS1, 90s CGI)

**Traits.** PS1: low-poly (≤ 1k tris), affine texture warping, vertex jitter/snapping, 240p–480p, dithering, limited palette, no texture filtering, fog pop-in, 15–30 fps; 90s CGI: chrome logos, checkerboard floors, gradient skies, glossy spheres, Toy Story-era plastic; VHS overlay.

**Palette.** PS1: muted desaturated `#3B5B3B #7A6A53 #A39E93 #2E3A4E`; 90s CGI: purple/teal `#7B2CBF #00B4D8 #F72585 #FFD60A`; checker `#FFFFFF/#000`.

**Materials.** Texture Interpolation = Closest; low-res textures 64–128²; Principled spec 0; or Emission-only (flat lit); vertex colors baked lighting; 90s CGI: glossy Metal 1 Rough 0.05 w/ simple HDRI, plastic Rough 0.15 coat.

**Lighting.** Flat ambient + single directional; baked vertex shading; fog `#8890A0` near 10–30 m linear (Mist pass); 90s: bright three-point plus colored point lights.

**Camera.** FOV ~ 60–75° (24–30 mm), static or simple dolly, low frame rate (15 fps stepped), 4:3 aspect 640×480.

**Animation.** Stepped 12–15 fps, jerky, linear interpolation, rigid walk cycles, sine bob; vertex jitter shader (round position to 1/160 grid).

**Render.** EEVEE, render at 320×240 → upscale nearest; no AA (filter size 0 px); or full res then post pixelate (Pixelate node 3–4x) + dither (Bayer matrix via ColorRamp/Math nodes) + palette quantize; Standard view; Cycles 16 samples for 90s CGI w/o denoise = grain.

**Post.** CRT scanlines, VHS noise, tape wobble, color bleed, chroma shift, interlace; JPEG artifacts; **vertex snapping** via GN Snap/Round Position (Math Snap 0.02).

**Recipe.** Low-poly model → Decimate → Closest texture → GN Snap positions → low-res render nearest → compositor pixelate/dither → CRT overlay. Three.js: `renderer.setPixelRatio(0.25)`, `NearestFilter`, custom `onBeforeCompile` for vertex snapping & affine mapping (`noperspective` varying); R3F post "Pixelation" + "Scanline".

**AI assist.** Texture generation at 128px quantized, concept art; AI video can't reproduce deliberate jitter; best for "PS1 horror/dream" stills.

**References.** PS1 horror (Silent Hill, Resident Evil), Haunted PS1 Demo Disk, Crow Country, Tim Hecker? (no); Retro CGI: Reboot (1994), Toy Story, Dire Straits "Money for Nothing" video, Beeple "retro", Kilobyte; Blender PS1 shader packs (free).

**Perception/use.** Nostalgia, horror, indie, music. Effort: low. **Cheap:** modern PBR + pixel filter; **Premium:** faithful constraints (texture size/wobble/fog), authentic dithering.

---

### 2.24 Surreal / dream (Beeple, "everyday")

**Traits.** Familiar objects in impossible/ominous scale or context; dystopian megastructures, melting clocks, giant robots; high-detail cinematic lighting, fog, god rays; narrative commentary; Beeple "Everydays", Chris LaBrooy? , "Weird Core" 2025, Liminal spaces, "dreamcore".

**Palette.** Atmospheric: `#F4A261 #E76F51 #264653 #2A9D8F` with fog desaturation; liminal: flat beige `#D9CBA7`/ yellow `#E0D68A` carpets; dark Beeple `#0C0C12 #FF4D00`.

**Materials.** Mix of PBR realism with impossible context; wet/rust/metal grime (Rough 0.5 + Dirt via AO + Pointiness); translucent flesh for organic; glow orbs emission.

**Lighting.** Cinematic: a single dominant sun/spot + haze; volumetric shafts (Volume Scatter 0.01–0.03, spot Soft 0.2, Strength 5k–20k W), rim contrasts; liminal: fluorescent flat 4000 K area panels 100 W at 0 shadow + low contrast; ratio 2:1 for liminal, 10:1 for dramatic.

**Camera.** 18–35 mm for scale; low angle for giant objects; slow dolly 8–15 s; tiny handheld; DOF f/2.8–5.6.

**Animation.** Slow eerie: ease-in-out, subtle breathing, infinite corridors (loops via instance repetition), reversed physics, objects floating; low frequency camera sway; dream logic cuts.

**Render.** Cycles 256, AgX Look Contrast/Punchy; 24 fps with film grain; tone.

**Post.** Heavy atmosphere: haze (Mist), grain 0.06, vignette 20%, lens dirt, halation, desaturate 10%, color split-toning; glitch optional.

**Recipe.** Photobash 3D + AI plate (backdrops) → scale juxtaposition → fog/god rays → grade; "Everyday" workflow = Cinema 4D/Octane daily; for Blender: kitbash + Cycles + fog; keep one concept per shot.

**Three.js.** Possible with fog, bloom, postprocessing, but heavy; use for loops.

**AI assist.** Highest value: AI generates surreal base images instantly; Blender used to make consistent animated 3D follow-ups; AI video for dream sequences (Veo/Kling) — often preferred now. Prompt: "surreal liminal pool room, endless corridor, fluorescent, dreamcore, photoreal, 35mm film".

**References.** Beeple (Mike Winkelmann) Everydays & "HUMAN ONE", Alex Gross? no; Alex Trimble? no; "Liminal Spaces" (Backrooms), Ian Hubert; Pablo Dobner? no. Keep: Beeple, Backrooms/Kane Pixels, Cinema 4D Octane community.

**Perception/use.** Art-forward, social commentary, music visuals, editorial. Effort: medium–high (art direction heavy). **Cheap:** random objects with default lighting; **Premium:** single strong idea, impeccable atmosphere.

---

### 2.25 2025–2026 emerging trends (add-on cards, compact)

| Trend | Look & Key params | Confidence |
|---|---|---|
| **Liquid Glass UI 3D** (post-Apple Liquid Glass, 2025) | Refractive translucent pills/panels, Trans 1 Rough 0.1–0.2, IOR 1.2–1.4, dispersion; specular rim 2 px; soft backdrop blur; Three.js `MeshTransmissionMaterial` | M |
| **AI-hybrid 3D** (Blender blockout → AI restyle via ControlNet/video-to-video) | Render depth+normal+line passes; feed to AI for style; keep geometry/camera control; typical: 512–1024 px, 24 fps, temporal consistency via reference frames | M |
| **Gaussian Splats / NeRF scenes** | Capture real spaces (Luma/Polycam/Postshot), render splats in Blender (KIRI add-on) / Three.js (spark/gsplat) for "impossible camera moves" | M |
| **Clay/"soft brutalist" tech illustrations** | Matte beige + 1 accent, huge radius, Rough 0.7, soft AO | M |
| **Y2K chrome + frutiger aero (water/glass/grass skeuo)** | Glossy bubbles, blue gradients, Coat 1, translucent glass, nature+tech mix | M |
| **Photogrammetry-realistic "Poly Haven scans" with AI textures** | scanned materials + AI-upscaled | L |
| **Real-time engines for brand film** (Unreal/Unity; Blender EEVEE ray tracing) | Fast iteration; EEVEE in Blender 5.x faster compile | M |
| **Gummy / inflated "balloon 3D"** (inflated type & icons, "puffy") | Subdiv inflate + Rough 0.15, Coat 1, SSS 0.1 | M |
| **Hand-drawn x 3D hybrid** (Arcane/Spider-Verse influence on commercials) | Kuwahara + line art + stepped | M |
| **Blender 5.0 HDR output/ACES 2.0** | HDR deliverables (Rec.2100 PQ) — more punch for phone screens | H |

---

## 3. PREMIUM / REALISM PRINCIPLES (cross-style)

1. **Bevels catch light.** Real objects have no zero-radius edges. Bevel width: 0.3–1% of object size for hard goods; 2–10% for soft goods. Use Bevel modifier (angle limit 30°, harden normals ON) — or Bevel shader node (radius 0.01–0.03, samples 8) when geometry can't be changed. A specular edge line is what the eye reads as "quality".
2. **Imperfection.** Add roughness variation (noise ±10%), fingerprints/smudges (Roughness only 5–15% shift), micro-scratches (anisotropic Voronoi, low contrast 2–4%), dust (AO-driven value shift), edge wear (Bevel node mask → color/roughness). Do not over-do: 5% not 40%.
3. **Scale accuracy.** Set Unit Scale meters; model at real size; bevel/texel density/SSS radii depend on it. Mismatch makes SSS/DOF/bokeh/ noise-bump scale wrong. Camera sensor 36 mm and real focal lengths.
4. **Light falloff / ratios.** Use inverse-square; place lights 2–5x subject size away for soft gradient; use large source for soft shape; cutters/flags (black planes) to take light away; key:fill 3:1–8:1; rim 1–2 stops above key for edge separation (2–3 stops for rim on dark bg).
5. **Contact shadows & AO.** Objects must "touch": add contact shadow (EEVEE: shadows softness/contact), AO node in shader for crevices (distance 0.05–0.3), small bounce light; never leave floating objects unless intended (add soft blob shadow).
6. **Color management.** Scene-linear throughout, AgX default (Blender 4+; Blender 5.0 adds HDR + ACES 2.0). AgX desaturates highlights naturally; use "Punchy" Look for graphics, "Standard" for toon/brand colors, Filmic only legacy. Don't double-apply LUT. Output sRGB 8-bit via ffmpeg `-pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709`.
7. **Composition & negative space.** Rule of thirds/golden spiral; subject 25–40% of frame; 30–60% negative space for hero/product; leading lines; layered foreground/mid/back; safe-area for platform UI (9:16 → keep text within central 80%).
8. **Camera imperfections.** Subtle lens distortion (Lens Distortion node 0.005–0.02), vignette 8–20%, CA 0.001–0.006 (increase toward edges), slight handheld (Noise modifier on camera rotation: strength 0.002–0.006 rad, scale 30–60 frames) — only if style calls (not for clean product), focus breathing optional, lens flare w/ glare ghosts, anamorphic streaks/oval bokeh for cinema.
9. **Motion blur.** Cycles: shutter 0.5 (180°); fast moves use 0.75 shutter; EEVEE motion blur (shutter 0.5) works (post-processed, artifacts on fast rotation). For loop animations at 60 fps use shutter 0.25–0.5. Never mix blur with stepped (stop-motion) animation.
10. **Depth of field.** f/2.8–5.6 for most; DOF must **follow** the story (rack focus 12–24 f). Avoid shallow DOF on wide lenses (miscue). Use bokeh blades 6–8 for cinematic, rotation 0–30°.
11. **Rendering noise vs grain.** Render clean (denoise), then add **film grain** in comp (Noise node via Mix overlay, or Remotion/ffmpeg `noise=alls=6:allf=t`), luma-weighted, 0.02–0.05. Denoising artifact smoothing = "plastic" fix by adding grain after.
12. **Color restraint.** ≤3 dominant hues (60/30/10 rule); tinted shadows (complement of key); highlight roll-off; avoid fully saturated pure RGB; keep black at 0.01–0.02 not 0 (except emissive HUD), white ≤ 0.95 on diffuse (albedo).
13. **Texture quality.** PBR sets 2–4K at real-world scale; vary texture tiling (anti-repetition: mix two scales, Voronoi "Texture Tiling Breaker"), height/bump consistent with roughness.
14. **Reflections.** Provide something to reflect: surrounding cards, gradient HDRI, windows. Black void + chrome = black blob. Add environment shape in the reflection even if not visible (Light Path: camera ray transparent).
15. **Motion principles.** Easing > linear; anticipation/overshoot/settling; secondary motion (follow-through) offsets of 2–6 frames; scale of motion proportional to object weight; loops cross-fade; 2–3 layers of parallax.
16. **Edge and silhouette.** The silhouette should read at thumbnail size; test downscale 256 px and desaturated (squint test).
17. **Post pipeline (compositor snippet).**

```python
# [T·V2·bpy5.3.1] Blender 5.x compositor (scene.node_tree / CompositorNodeComposite no longer exist)
def post(scene, bloom=True, ca=0.003):
    ng = bpy.data.node_groups.new("Comp", "CompositorNodeTree"); scene.compositing_node_group = ng
    ng.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    rl = ng.nodes.new("CompositorNodeRLayers"); out = ng.nodes.new("NodeGroupOutput")
    last = rl.outputs["Image"]
    if bloom:
        g = ng.nodes.new("CompositorNodeGlare")
        g.inputs["Type"].default_value = "Bloom"; g.inputs["Threshold"].default_value = 0.8; g.inputs["Strength"].default_value = 0.5
        ng.links.new(last, g.inputs["Image"]); last = g.outputs[0]
    ld = ng.nodes.new("CompositorNodeLensdist"); ld.inputs["Dispersion"].default_value = ca
    ng.links.new(last, ld.inputs["Image"]); last = ld.outputs[0]
    ng.links.new(last, out.inputs[0])
```
Vignette: Ellipse Mask, Blur 150, Mix Multiply 0.12. Grain: ffmpeg `-vf "noise=alls=5:allf=t+u"` (untested here). Kuwahara node exists in 5.3.1 with inputs Size/Type/Uniformity/Sharpness/Eccentricity. [T·V2·bpy5.3.1] Pre-5.0 builds: use `scene.node_tree` + `CompositorNodeComposite` (version-guard).

### Cheap vs premium checklist
Cheap: default light, default cube bevel 0, pure white bg, constant roughness, linear easing, centered object with nothing around, no DOF/blur, tiny hard shadow, visible noise, 1-frame cut. Premium: shaped light, bevels, micro-variation, gradients, sculpted shadows, overshoot easing, secondary motion, tinted shadows, grain/halation, restrained palette, hold frames.

---

## 4. DECISION MATRIX

### 4.1 Brand/content → 3D style
| Brand / content | Primary style | Secondary | Avoid |
|---|---|---|---|
| Luxury/fashion/perfume | Photoreal product (2.2), chrome Y2K (2.9) | Liquid (2.10), surreal (2.24) | Low-poly, pastel cute |
| Consumer tech/hardware | Photoreal product, sci-fi HUD (2.12) | Exploded view, abstract loop | Clay |
| SaaS/app/startup | Soft pastel 3D (2.5), isometric (2.7), data 3D (2.13) | Glass (2.9), abstract loops | Gritty neon |
| AI / crypto / Web3 | Abstract loops, chrome/iridescent, space (2.22), neon (2.18) | HUD | Clay (unless playful) |
| Fintech/enterprise | Data 3D, isometric, glass panels | Abstract loops | Retro PS1 |
| Food/beverage | Liquid (2.10), product macro, clay/paper (warm) | Miniature | Neon |
| Kids/education | Clay (2.4), paper-craft (2.17), toon (2.8), low-poly | Character (2.20) | Photoreal horror |
| Gaming/music/youth | Toon, neon cyberpunk, retro PS1, voxel (2.16), glitch | Surreal | Corporate pastel |
| Real estate/architecture | Archviz (2.11), isometric rooms, miniature | Nature | Toon |
| Travel/outdoor/auto | Nature (2.19), FOOH (2.3), cinematic product | Miniature | Low-poly |
| Science/health/pharma | Medical viz (2.21), abstract, glass | Data 3D | Surreal |
| Social viral campaigns | FOOH (2.3), satisfying loops, surreal | Clay | Slow archviz |
| Title/typography | 3D type (2.14), chrome, inflatable | Kinetic type + abstract | — |
| Editorial/art-forward | Surreal (2.24), paper-craft, stylized toon | Space | Generic stock |

### 4.2 Effort-to-impact ranking for an AI agent (Claude Code + Blender/Three.js)
Scores: Impact (1–5), Effort/Risk (1=easy, 5=hard), Agent-feasibility (H/M/L).

| Rank | Style | Impact | Effort | Feasibility | Why |
|---|---|---|---|---|---|
| 1 | Soft pastel 3D / icons (2.5) | 4 | 1 | H | Procedural primitives + soft light; EEVEE fast; hard to fail. |
| 2 | Abstract loops (2.1) | 4 | 2 | H | GN + periodic functions; deterministic; shareable. |
| 3 | 3D kinetic type (2.14) | 4 | 2 | H | Text objects + materials + stagger. |
| 4 | Data/infographic 3D (2.13) | 3 | 1 | H | Fully programmatic. |
| 5 | Isometric/low-poly/voxel (2.6/2.7/2.16) | 4 | 2–3 | H/M | Needs asset kit (CC0) for richness. |
| 6 | Sci-fi HUD (2.12) | 4 | 2 | H | Emission + bloom + Remotion UI. |
| 7 | Space (2.22), neon city (2.18) | 5 | 3 | M-H | Texture/HDRI-based, kitbash; glow hides flaws. |
| 8 | Clay (2.4) | 4 | 3 | M | Detail noise essential; stepped animation. |
| 9 | Chrome/glass Y2K (2.9) | 5 | 3 | M | Needs HDRI craft + Cycles time. |
| 10 | Product hero (2.2) | 5 | 4 | M | Needs good model; lighting recipe is reproducible. |
| 11 | Paper-craft, miniature, retro PS1 (2.17/2.15/2.23) | 3–4 | 2–3 | M | Post-heavy. |
| 12 | Toon/painterly (2.8) | 4 | 4 | M | Lines & timing; AI restyle can help. |
| 13 | Liquid (2.10) | 5 | 5 | L–M | Sim cost; use AI video or fake. |
| 14 | Archviz (2.11) | 4 | 5 | L | Modeling. |
| 15 | Nature (2.19) | 4 | 5 | L–M | Terrain pipeline; AI plates. |
| 16 | FOOH (2.3) | 5 | 5 | L–M | Tracking + comp; best with AI plate + semiautomatic. |
| 17 | Character Pixar (2.20) | 5 | 5 | L | Rig + acting. |
| 18 | Medical (2.21) | 4 | 3 | M | Molecular Nodes makes it easy for molecules; anatomy needs assets. |
| 19 | Surreal (2.24) | 4 | 3 | M | Concept strength; AI helps most. |

**First-wave deliverables an agent should master (in order):** (1) pastel/clay 3D icon + loop pack, (2) abstract loop, (3) 3D type, (4) neon/HUD, (5) glass/chrome hero, (6) product turntable.

### 4.3 Cost/time (indicative, 10 s clip, 1080p)
| Style | Agent build time | Render time (1×GPU mid) |
|---|---|---|
| Pastel/icons EEVEE | 5–10 min | 1–3 min |
| Abstract loop Cycles | 15–30 min | 10–40 min |
| Product hero Cycles 256 | 30–60 min | 30–120 min |
| Liquid sim | 60–180 min | 1–6 h incl. bake |
| Archviz 20 s | 60+ min | 1–4 h |
| FOOH | 90+ min | 30–90 min |

---

## 5. AGENT INSTRUCTIONS (operational)

1. **Intake**: parse brief → choose style per §4.1; list constraints (aspect, duration, loop?, brand hexes, text).
2. **Spec**: write a JSON "look bible": palette (hex + linear), materials (Principled values from the card), light rig (type/size/power/Kelvin/position), camera (lens/f-stop/path), motion (easing, duration, loop), render (engine, samples, view transform), post.
3. **Build** via bpy script using bootstrap helpers (§1). Order: units → geometry (with bevels) → materials (with roughness variation) → lights → camera → animation → render settings → compositor.
4. **Test frame**: render frame at 50% res, 32–48 samples; inspect with Read tool (image). Checklist: silhouette, edge highlights, shadow contact, noise, color restraint, negative space, text legibility. Iterate max 3 passes, adjusting one variable group at a time (light → material → camera).
5. **Animation check**: render contact sheet of frames [1, N/4, N/2, 3N/4, N]; verify loop (frame 1 vs N+1 identical), speed (no >15% frame-width per frame unless intended).
6. **Final render**: Cycles GPU (OPTIX/CUDA/HIP/METAL), EXR multilayer or PNG 16-bit sequence; denoise; `blender -b file.blend -a`; use `--cycles-device OPTIX`. Chunk by frame ranges for parallel jobs.
7. **Comp/post**: compositor or ffmpeg: grain, CA, vignette, grade; encode: `ffmpeg -framerate 30 -i %04d.png -c:v libx264 -crf 14 -pix_fmt yuv420p -movflags +faststart out.mp4` (ProRes 4444 for alpha: `-c:v prores_ks -profile:v 4444 -pix_fmt yuva444p10le`).
8. **Integrate** in Remotion: overlay 2D text/UI; use `<OffthreadVideo>`; keep 3D text as 2D for crispness unless style demands.
9. **Fall-backs**: if Cycles too slow → EEVEE + stronger post; if asset missing → procedural primitive + displacement + bevel; if sim too slow → AI video B-roll or fake.
10. **Version-guards**: check `bpy.app.version`; EEVEE id (`BLENDER_EEVEE`/`BLENDER_EEVEE_NEXT`), Principled socket names, compositor node API (5.x: `scene.compositing_node_group`, `NodeGroupOutput`, Glare as sockets; layered actions need channelbag for fcurves) [T·V2·bpy5.3.1], `Subsurface Weight`, `Thin Film` (4.2+), Kuwahara compositor (4.x). Wrap risky calls in try/except and log.
11. **Asset policy**: CC0 sources only (Poly Haven, ambientCG, Quaternius, Kenney, Blender Studio CC-BY with attribution); avoid copyrighted kits unless licensed.
12. **Never**: render default lights, ship noise, use pure white/black unintentionally, use linear easing for hero moves, make loops that pop, skip bevels, use text from AI images.
13. **AI usage policy**: AI for plates, textures, HDRIs, concept, upscaling, restyle; keep logos/text/typography and geometry precision in code. For AI video-from-render, use render as first frame + low motion strength; always validate for artifacts/logos.

### Quick-start presets (parameter dictionaries)
```python
PRESETS = {
 "pastel_icon": dict(engine="EEVEE", samples=64, view="Standard", key=dict(type="AREA",size=3,energy=700,kelvin=5000),
                     fill=dict(energy=400,kelvin=7000), world=("#F7F4FF",0.9), lens=60, fstop=4, bounce=0.15),
 "product_dark": dict(engine="CYCLES", samples=256, view="AgX", key=dict(size=2,energy=1200,kelvin=5600),
                      rim=dict(size=(0.4,2.5),energy=500,kelvin=8000), world=("#020203",1.0), lens=85, fstop=5.6),
 "clay": dict(engine="CYCLES", samples=128, view="AgX", key=dict(size=1.5,energy=800,kelvin=4000), lens=60, fstop=2.8, step=2, grain=0.07),
 "neon_city": dict(engine="CYCLES", samples=256, view="AgX", fog=0.02, bloom=(0.6,8), lens=28, fstop=2.8, ca=0.006),
 "hud": dict(engine="EEVEE", samples=64, view="Standard", emit=12, bloom=(0.8,7), lens=30, ca=0.008),
 "glass_chrome": dict(engine="CYCLES", samples=512, view="AgX", hdri="strips", lens=70, fstop=4, bloom=(0.9,7), ca=0.004),
 "toon": dict(engine="EEVEE", samples=32, view="Standard", outline=2.0, steps=2, shading_bands=3),
}
```
Kelvin→RGB: use Blackbody node on lights (`Temperature` input) rather than manual RGB.

---

## 6. SOURCES

Fetched/searched this session (verified):
- Blender 5.0 release notes — EEVEE: https://developer.blender.org/docs/release_notes/5.0/eevee/ (engine id rename to BLENDER_EEVEE; faster compile) [E4·V2]
- Blender 5.0 — Cycles: https://developer.blender.org/docs/release_notes/5.0/cycles/ ; Rendering: https://developer.blender.org/docs/release_notes/5.0/rendering/ [E4·V2]
- CG Cookie, Everything new in Blender 5.0: https://cgcookie.com/posts/everything-new-in-blender-5-0
- It's FOSS, Blender 5.0 (HDR, ACES): https://itsfoss.com/news/blender-5-0-release/
- Blender Principled BSDF manual: https://docs.blender.org/manual/en/latest/render/shader_nodes/shader/principled.html
- BlenderArtists, Clay Material Tips: https://blenderartists.org/t/clay-material-tips/1524904
- FOOH guides: https://www.fooh.com/blog/fooh-guide ; https://www.contentgrip.com/rise-of-fake-ooh-ads/ ; https://www.marketingbrew.com/stories/2023/10/26/why-some-brands-are-embracing-fake-out-of-home ; https://lbbonline.com/news/green-lights-red-flags-and-the-future-of-cgi-ads ; https://digiday.com/marketing/what-maybellines-faux-ooh-ads-say-about-the-future-of-advertising-in-augmented-reality ; https://digitalsynopsis.com/advertising/cgi-ads/

Practitioner knowledge consolidated (not re-fetched this session; verify before relying): Blender Guru, Ducky 3D, Polyfjord, Default Cube, CG Boost, Entagma, Greyscalegorilla tutorials; Poly Haven (https://polyhaven.com), ambientCG (https://ambientcg.com), Quaternius, Kenney, Molecular Nodes (https://github.com/BradyAJohnston/MolecularNodes), Three.js docs (MeshPhysicalMaterial iridescence/transmission/dispersion), drei MeshTransmissionMaterial, studio portfolios (ManvsMachine, Territory Studio, Buck, Mill+, Aardman/Laika, Sony Imageworks Spider-Verse, Fortiche Arcane), Beeple Everydays, Apple Liquid Glass announcement (2025). Items tagged [E5·V2]/[K·V2] reflect this.

**Gaps / honest caveats:** only a handful of live searches were run; per-style numeric values are expert defaults, not extracted from specific studio breakdowns; studio-attributed claims (e.g., exact Spider-Verse pipeline) are [E5·V2]; 2025–2026 trend claims (Liquid Glass 3D, vendor FOOH counts, AI-hybrid pipelines, Gaussian splats) are [E5·V2]/[K·V2]. Follow-up pass recommended: fetch Motionographer/Behance case studies and Blender 5.x compositor API changes before shipping skills.
