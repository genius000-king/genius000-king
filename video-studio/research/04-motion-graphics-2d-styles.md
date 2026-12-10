# 04 — Catalogue of 2D / 2.5D Motion-Graphics Styles: Reproduction Specs

Scope: operational spec cards for 24 styles, plus cross-style "premium layer", pipeline, decision matrix and agent instructions. Target executor: Claude Code directing Remotion/React + SVG/CSS/Canvas/WebGL, Lottie/Rive, ffmpeg, Blender (python) and AI image/video generators. Date of research: Dec 2026.

**Confidence legend:** [V] verified in a fetched primary/secondary source this session; [P] practitioner consensus / my synthesis of studio practice (School of Motion, Motionographer, studio case studies, widely documented AE workflows) — treat numbers as strong defaults, not laws; [E] extrapolation, test before trusting.

**Honest sourcing note:** web search in this session was low-yield for studio-specific numbers (Kurzgesagt has no public "how we animate" breakdown beyond their Skillshare class and a site blurb [V]). Numeric specs below are therefore largely [P]. They are internally consistent and chosen to be implementable and testable; every card ends with "tells" so an agent can self-critique renders.

---

## 1. TL;DR — Operating rules (apply to ALL styles)

1. **Pick ONE style per piece and commit.** Mixed-style = cheap. The only sanctioned hybrids: 2D over photo (collage), 2D + grain/halftone (print look), vector + 3D lighting (Kurzgesagt-like).
2. **Never use linear or default "ease" motion.** Everything eases with an exponential/quart out for entrances (fast start, long settle) and ease-in-out for repositioning. Linear only for: loops of rotation, scrolling tickers, grain, glitch.
3. **Entrances ≈ 10–18 frames @30fps (330–600 ms); exits shorter (6–10 f); holds ≥ 12 f after a read-complete.** Amateur work animates everything at the same speed and never holds. Reading time rule: hold = 0.25 s + 0.06 s per character of on-screen copy (approx 3–4 words/sec max reading speed for overlays).
4. **Stagger, don't sync.** Group elements enter with 2–4 frame offsets (@30fps), driven by hierarchy (headline → sub → UI/visual), not random. Offsets are linear in index, with easing on each element, not on the stagger.
5. **Overlap & follow-through (secondary motion):** anything attached lags its parent by 2–4 f and settles with 3–8% overshoot. Zero overshoot everywhere = stiff/AI; heavy overshoot everywhere (>15%) = 2014 explainer bounce.
6. **Premium layer is mandatory:** subtle grain (3–8%), soft shadows/gradients on a flat base, motion blur (180° shutter) on fast moves, a vignette or light gradient, color-script discipline (≤5 hues + 2 neutrals), and ONE signature detail per scene.
7. **Frame-rate is a style decision.** 24 fps = cinematic/documentary/premium product; 30 = web explainer/UI; 60 = UI promo smoothness; "on 2s" (12 drawings/s inside a 24 fps timeline) = hand-made character/cel/boil look. Never put "twos" on camera moves or UI.
8. **Type is the most obvious tell.** Use ONE real type family (two max) with intentional tracking/weight; never default Inter 400 at 40px centered with a drop shadow. Display sizes ≥ 96 px @1080p for hero words; body ≥ 36 px @1080p; keep within title-safe 90%.
9. **Texture and imperfection beat polish in 2026** [V: Designity, Motionographer predictions, trend roundups: grain, wobble, lo-fi palettes, holds, hand-made edges, "polish has become predictable"]. AI output is over-smooth, over-symmetric, centered, over-saturated; push against that with asymmetry, off-grid composition, restraint, and rough edges.
10. **Sound sells motion.** Every hard stop gets a tick/whoosh/thud 0–2 frames BEFORE or ON the visual impact; music BPM locks cut points (cut on beat or on the 1/2 beat). Silent motion graphics reads as a screensaver.
11. **Code realities:** Remotion renders deterministically per frame — all motion must be a pure function of `useCurrentFrame()`; no CSS transitions/animations, no `Math.random()` (use `random(seed)` from `remotion`), no real-time `Date`. Canvas/WebGL noise must be seeded by frame.
12. **AI-generated assets are for raster/texture/background/illustration source, not for motion logic.** Generate layered/isolated assets (flat bg, single subject), vectorise (vtracer/Illustrator Image Trace/potrace) when you need clean shapes, then animate in code. Don't ask video models for typography, charts, maps, or UI — they fail.

### Shared motion vocabulary (copy into code)

```ts
// easing.ts — all cubic-bezier, use with remotion `Easing.bezier(...)`
export const E = {
  outExpo:   [0.16, 1, 0.3, 1],     // hero entrances, snap & settle (AE: out influence ~85-90%, in 0-10%)
  outQuart:  [0.25, 1, 0.5, 1],     // general UI/typography entrances
  outCubic:  [0.33, 1, 0.68, 1],    // soft
  inOutCubic:[0.65, 0, 0.35, 1],    // repositioning, camera moves
  inOutQuint:[0.83, 0, 0.17, 1],    // dramatic wipes, premium reveals
  inQuad:    [0.55, 0.085, 0.68, 0.53], // exits
  backOut:   [0.34, 1.56, 0.64, 1], // ~8-10% overshoot, character/sticker pop
  backOutBig:[0.175, 0.885, 0.32, 1.275], // classic ~ 5-6% overshoot "pop"
  appleLike: [0.25, 0.1, 0.25, 1],  // CSS "ease"; soft, used for slow product moves (use sparingly)
  matStd:    [0.4, 0, 0.2, 1],      // UI standard
} as const;

// Remotion spring presets (fps=30)
export const SPR = {
  noBounce: { damping: 200 },                                  // smooth, ~35f settle
  snappy:   { damping: 20, stiffness: 200 },                   // ~4% overshoot, ~14f
  pop:      { damping: 12, stiffness: 140, mass: 0.7 },        // ~12-18% overshoot, characters/stickers
  heavy:    { damping: 18, stiffness: 80, mass: 1.4 },         // large objects, slow settle
  rubber:   { damping: 8,  stiffness: 120, mass: 0.6 },        // rubber-hose / jelly, 25%+ overshoot
};
```

AE equivalent of outExpo: Easy Ease with Out influence 85–90%, In influence ~5–15%, speed 0. Hero move: 100% out / 0% in... for "snappy settle" set keyframe 1 outgoing speed ≈ 3–5× average speed, influence 80–90%; keyframe 2 incoming influence 40–60% (slow arrival).

**Frame conversions:** @24 fps: 1 f = 41.7 ms; @30: 33.3 ms; @60: 16.7 ms. 12 f@24 = 500 ms = 15 f@30 = 30 f@60.

---

## 2. Style cards

Card template: **A** Visual traits · **B** Motion signature · **C** Sound · **D** Production (AE / code) · **E** AI assets · **F** References · **G** Audience/use/effort · **H** Cheap vs premium tells.

---

### 2.1 Flat-vector explainer (Kurzgesagt-like)

**A. Visual traits.** Geometric, rounded-corner vector shapes with *no outlines*; shading by a second darker (and sometimes lighter) flat shape layered inside each object (cel-shade-like "3 value" system: base, shadow ≈ base −12–20% L, highlight ≈ base +8–12% L). Deep saturated background (deep navy/purple/teal gradient) with luminous accent objects; "glow" via radial gradients and additive soft blobs; big star-field/particle dust; tiny characters (birds, bacteria, round-headed astronaut "bean-ish" figures) with minimal faces; consistent mid-contrast silhouette readability. Shapes: circles, rounded rectangles, trapezoids; thickness variance minimal; isometric-ish perspective with some 3D elements [V: studio states it blends vector illustration, pixel-based illustration, infographics, 2D flat animation and 3D elements].
Palette example (space/science): bg `#0B0F2A → #1A1446` vertical gradient; shadow `#2A1F5C`; accent cyan `#38E1D8`; magenta `#F2418E`; warm yellow `#FFC93C`; orange `#FF7A3D`; light `#F4F1FF`. Keep ≤1 dominant warm + 1 dominant cool per scene.
Type: geometric sans, bold, used sparsely (labels, numbers). Kurzgesagt uses a custom/Sansation-like rounded sans in labels [P]; substitute: Poppins/Nunito Sans/Manrope Bold, label size 40–56 px @1080p with 4–8% tracking for caps.

**B. Motion signature.** 24 fps typical for the studio's look; animation on ones for object motion, but with smooth interpolated curves [P]. Entrances: scale 0 → 100% with outBack (≈6–10% overshoot) over 10–14 f @24; position slides with outExpo over 14–20 f. Staggers 2–3 f. Objects "breathe": idle scale ±1.5% with sine, period 80–120 f; rotation drift ±2°. Camera: slow push-in (100 → 108% over 120–200 f, inOutCubic) plus parallax layers (bg 0.3×, mid 0.7×, fg 1.2×). Transitions: object-matched morphs (a circle becomes a planet), wipes via shape scaling that fills screen, pans on large illustrations. Holds: 18–36 f after each key info beat. Text appears via scale+fade, 8 f. Character acting: blink every 60–120 f, head tilts, 3–5 f anticipation.
Data/infographics are built as animated shapes with trim paths (draw-on 20–30 f, outQuart).

**C. Sound.** Warm ambient-synth/orchestral-electronic beds (Kurzgesagt composers: Epic Mountain-like piano + pad builds [P]); soft pop/bloop and sparkle SFX for entrances; subtle whoosh for camera pushes; bass thud for large reveals; no cartoon boings. Music dips −6 dB under VO; ducking 8 f attack, 20 f release.

**D. Production.** *AE:* vectors from Illustrator → Create Shapes from Vector Layer; trim paths, null-controlled paths, parenting rigs (Duik / Joysticks 'n Sliders / manual), expressions for loops (`wiggle`, `loopOut("pingpong")`); precomp per scene; adjustment layer with Glow (radius 60, intensity 0.3) and Noise. Motion blur on. *Code:* SVG in React; use `<g>` groups with transforms from `interpolate()`/`spring()`. Gradients through `<linearGradient>`/`<radialGradient>`; glow with `<feGaussianBlur stdDeviation="12">` + `feBlend mode=screen` (render cost; pre-bake glow as a blurred sprite PNG when many). Parallax: layers with `translate3d` and Z scaling. Stars: 150–400 `<circle>` with seeded positions (`random('star'+i)`), twinkle via `noise2D`.

```tsx
const Planet: React.FC = () => {
  const f = useCurrentFrame(); const {fps} = useVideoConfig();
  const s = spring({frame: f - 6, fps, config: {damping: 12, stiffness: 140, mass: .7}});
  const breathe = 1 + 0.015 * Math.sin(f / 15);
  return <g transform={`translate(960 540) scale(${s * breathe})`}>
    <circle r="220" fill="#F2418E"/>
    <path d="M-220 0A220 220 0 0 0 220 0A220 190 0 0 1 -220 0Z" fill="#B8226B"/> {/* shadow shape */}
    <circle cx="-80" cy="-90" r="70" fill="#FF7FB8" opacity=".55"/> {/* highlight blob */}
  </g>;
};
```

**E. AI.** Helps: background starfields/nebula plates, texture for planets (then multiply-blend), concept style frames, reference sheets. Prompts: "flat vector illustration, no outlines, rounded geometric shapes, three-tone cel shading, deep navy-purple gradient background, luminous cyan and magenta accents, simple, clean, symmetrical-free composition, svg style, solid colors, no text". Then vectorise. Fails: consistent characters across shots, exact geometry, tiny readable infographic text, internal-consistency of shading direction (enforce single light direction, top-left, in your spec).

**F. Refs.** Kurzgesagt – In a Nutshell; Skillshare "Motion Graphics with Kurzgesagt – Part 1" [V]; Alpha Beta/ Ted-Ed (varied); Minute Physics (different, hand-drawn); Vox/Wendover infographic.

**G. Use.** Education, science, long-form YouTube, brand explainers needing "smart + friendly". Effort: High (a 8-min video = months for a 10+ person team). Code path can approximate at medium cost for 30–90 s.

**H. Tells.** Cheap: outlines with uniform strokes, default AE shape gradients, every object bouncing, pure-black bg, stock icons mixed from different packs, no shadow shapes, objects sliding in from edges at same speed. Premium: consistent 3-tone shading with a single light; depth layers + subtle parallax; glow only on key objects; idle motion; transitions via matched shapes; sparse type; consistent corner radii (e.g., 8% of the object's min dimension).

---

### 2.2 Corporate / SaaS explainer

**A.** Clean white/very light bg (`#FFFFFF`, `#F6F8FB`), single brand hue + tint ramp, soft shadow cards (`0 12px 32px rgba(16,24,40,.10)`), rounded 16–24 px UI mockups, simple icons (2 px stroke or duotone), device frames, screenshot "hero" UI with callouts, abstract gradient "blobs" (mesh gradient). Modern 2025–26 trend: soft 3D-ish glass, dark-mode UI with neon accent (`#6C5CE7`, `#00D1B2` on `#0B0D12`), bento-grid layouts [P]. Type: Inter/Geist/Söhne-like/Satoshi; headline 72–110 px semi-bold, tracking −2%; body 32–40 px at 1080p.

**B.** 30 fps (60 for UI). Cards enter with outQuart 14–18 f, y offset 40–60 px, scale 0.96→1, opacity 0→1 in first 8 f; stagger 3–4 f. Cursor moves along bezier paths 24–40 f with inOutCubic and a click pulse (ring scales 1→1.8, opacity 1→0 over 14 f). Zooms into UI: scale 1→1.6–2.2 with inOutQuint 24–36 f (focus a region, rest blurred 0→8 px). Holds 30–60 f on completed UI. Transitions: masked slide/push (inOutQuint 20 f), shared-element morph. Number counters: count up over 36 f with outExpo.

**C.** Light upbeat corporate/indie-electronic or minimal piano pulse 100–118 BPM; UI clicks, soft pops, glass tick; subtle whoosh. Keep SFX −18 to −24 LUFS relative to music.

**D.** *AE:* UI built from Figma/Sketch → AEUX/Overlord → shape layers; expressions for stagger (`index*0.1`), Animation Composer; 3D camera for UI tilts. *Code:* Best domain for Remotion: React components for UI cards, `spring()` for entrances, `<Sequence>` offsets with `TransitionSeries` from `@remotion/transitions` (slide/fade/wipe presets), real product screenshots in `<Img>`, `@remotion/layout-utils` for text fitting. Shadows with layered box-shadows (2–3 layers) for realism.

**E.** AI: generate abstract gradient backgrounds, 3D glass objects, avatars for testimonial fillers (disclose). Fails: legible UI; use real screenshots or rebuild UI in HTML.

**F.** Stripe, Linear, Notion launch videos, Vercel ship videos, Slack, Figma Config reels, Mailchimp.

**G.** B2B ads, landing page hero, onboarding. Effort: Low–Medium; the style most suited to code.

**H.** Cheap: stock-blob people (Corporate Memphis), clip-art icons, bouncing everything, centered text in default font, 2 s per slide no easing. Premium: real UI at high-res, precise spacing system (8 px grid), restrained motion, focus/blur depth, rich shadow with ambient + key, copy that is concrete (numbers).

---

### 2.3 Kinetic typography

**A.** Type is the hero: scale contrast (hero word 300–600 px vs support 36–60 px), weight contrast, tight leading (0.85–0.95), mixed case or all-caps. Palette: 2–3 colors, high contrast (`#0D0D0D` / `#F5F1E8` / one hot accent `#FF3B1F` or `#D7FF3A`). Fonts: grotesk (Neue Montreal, Druk, Monument Extended, GT America, Helvetica Now), serif display for editorial (GT Super, Canela), variable fonts for weight/width animation. 2026: type reacts to audio; 3D-tactile type; type as masks for video [V: Motionographer 2025 predictions, Designity].

**B.** Word-level timing locked to VO: each word's *onset* lands on the phoneme start − 1–2 f (anticipate). Entrance 6–10 f @30 (outExpo), overshoot 0–6%. Techniques: scale-from-0 with mask, letter-by-letter y-slide from clipping mask (stagger 1–2 f/letter, 6–8 f), overshoot-slam (scale 120→100 in 5 f), word swap in place (cut, no ease: "text-on-beat"), tracking tween (0.3em → 0 over 18 f), weight tween (300→900 with variable font over 12 f), camera whips (translate −1200 px in 6 f w/ motion blur 360° shutter), per-word color flash 2 f. Holds: min 8 f per word, ≥ 0.4–0.6 s for key phrase; rhythm via BPM (cut every 1/2 beat @ 120 BPM = 15 f @30). Typical rate: 2.5–4 words/s.

**C.** Percussive SFX per word (tick, pop, thump), riser into drop; hip-hop/trap or tight electronic; or deadpan silence + VO for editorial.

**D.** *AE:* text animators (range selector, Offset keyframes, Advanced: Shape Square, Ease High/Low 100/0), Text → Create Shapes for deformation; expressions for `textIndex` stagger; Motion Blur ON; Fast Box blur directional for whip. *Code:* Split text into spans/`<tspan>`; per-char `spring()` with frame offset; `fitText` from `@remotion/layout-utils` to fill width; word timings from Whisper (`@remotion/captions`) JSON → drive Sequence from; variable font with `font-variation-settings: "wght" ${w}`. Clip reveals using `overflow: hidden` + translateY(105%→0). Motion blur: `@remotion/motion-blur` `<CameraMotionBlur samples=8 shutterAngle=180>` or `<Trail>`.

```tsx
const Word = ({text, start}:{text:string; start:number}) => {
  const f = useCurrentFrame(), {fps} = useVideoConfig();
  const t = spring({frame: f - start, fps, config:{damping: 22, stiffness: 260}});
  return <span style={{display:'inline-block', overflow:'hidden'}}>
    <span style={{display:'inline-block', transform:`translateY(${(1-t)*110}%)`, filter:`blur(${(1-t)*6}px)`}}>{text}</span></span>;
};
```

**E.** AI: transcript alignment (Whisper), copy punch-up, background plates/textures behind type. Fails: text inside generated images/video (garbled glyphs). Always typeset in code.

**F.** Kyle Cooper title sequences (Se7en), Saul Bass legacy, Jorge Estrada, "Pulp Fiction"-style lyric videos, Apple "Shot on iPhone" text, Spotify Wrapped, Tendril, Buck typographic work, Nucleo/Oddfellows.

**G.** Social ads (muted autoplay), lyric videos, titles, brand statements. Effort: Medium; the best ROI in code.

**H.** Cheap: every word zooms in same way; Comic Sans-level fonts; text drop shadow; no mask; letters jittering; all caps in bold Impact; centered with equal sizes. Premium: strong scale hierarchy, rhythmic variation (3 repeating moves then break), perfect kerning, text collisions resolved, motion that matches voice emotion.

---

### 2.4 Liquid / fluid motion & morphing

**A.** Blobby metaball shapes, gooey merge/split, gradient-filled liquids with specular rim, chrome/iridescent liquid-metal, ink-in-water, mesh-gradient backgrounds. Palette: saturated 2–3-stop gradients (`#FF4D8D → #FFB36B → #6C4DFF`), pastel-dream, or monochrome with high-gloss highlights. 

**B.** Slow, continuous, long easing (inOutSine/inOutCubic) 60–120 f; shapes morph via path interpolation with matched vertex counts; squash & stretch preserving area (sx = 1/sy). Anticipation → stretch → splash → settle with 3 secondary wobbles decaying 50% each, period 6–8 f. Transitions: liquid wipe (a blob expands to fill the screen and reveals next scene) 18–30 f outExpo. Overlap offset between lobes 3–6 f.

**C.** Water drops, bubbly sloshes, low sub-hits, glass hums; ambient chill electronic.

**D.** *AE:* shape layers + Gaussian Blur 20–40 + Levels/Threshold (gooey trick: blur then `Curves` alpha steepening), Turbulent Displace; Liquify; Fractal Noise + Displacement Map; `Wiggle Paths`; plugins: Newton 4 (soft body), Flow (Mt. Mograph), RealFlow/Houdini for CG, Mograph.io. Blender: Mantaflow, or metaballs + rendering to flat shading. *Code:* SVG goo filter: `feGaussianBlur stdDeviation=10` → `feColorMatrix values="1 0 0 0 0  0 1 0 0 0  0 0 1 0 0  0 0 0 19 -9"` (gooey); flubber / `d3-interpolate-path` / `polymorph` for path morph; WebGL fragment shader with SDF smooth-min (`smin(a,b,k=0.35)`) is the premium route (Three.js/`@react-three/fiber` in Remotion with `<ThreeCanvas>`); noise-driven blobs with `noise3D`.

**E.** AI: video models (Veo/Runway/Kling/Sora-class) do liquids decently as backgrounds; image models create gradient plates. Fails: brand-precise morphs (logo to liquid to logo), loopability, seams. Use AI for plates and shader for control.

**F.** Fluid logo reveals by Buck/Mt. Mograph, ManvsMachine, "Instagram gradient" era, Stripe gradients, Cuberto web motion.

**G.** Brand/identity, music, beauty/wellness, fintech heroes. Effort: Medium–High for sim; Low via shader.

**H.** Cheap: random wobbling blob over text, default AE Wave Warp, low-res banding in gradients (add 1–2% noise!), pure linear morph. Premium: physically believable squash/stretch, rim light + gradient, dithered gradients, graded to brand palette.

---

### 2.5 Mono-line / line-art animation

**A.** Single stroke weight (6–10 px @1080p for general; 3–4 px for delicate), round caps and joins, no fills or flat limited fills, often 1–2 colors on a solid ground (`#F4EFE6` paper + `#1B1B1B` line + accent `#FF5A36`), generous negative space, geometric/organic loops. Illustrative metaphor-heavy.

**B.** Draw-on (trim path 0→100%) 20–40 f outQuart, offset staggers 3–6 f among strokes, shape-to-shape morphs, "line follows line" continuous single-path scenes (a line becomes the next object). Loops 90–180 f. Frame rate 24 (smooth) or 12 on-2s for hand-made quality. Holds moderate; camera: slow pan along the path (inOutSine).

**C.** Quiet: marimba/piano, paper/pen scratch Foley, soft tick on line completion.

**D.** *AE:* shape layer Stroke + Trim Paths (Start/End offset), Repeater, Wiggle Transform; round-cap; `Create Outlines`; Duik for rigging. *Code:* SVG `stroke-dasharray`/`dashoffset` with path length (`getLength()` from `@remotion/paths`: `evolvePath(progress, path)` [P]); `stroke-linecap="round"`; vector-effect non-scaling-stroke so zoom keeps weight; `strokeWidth` constant in screen space.

**E.** AI: produce line-art references; vectorise; but AI line weights are inconsistent — normalise by tracing to single centreline (potrace + `--skeleton`) or redraw SVG manually; LLM-written SVG paths for geometric icons works.

**F.** Giant Ant line-work spots, Oddfellows, Headspace-style animations, Ordinary Folk explainers, Apple Watch Series activity animations.

**G.** Wellness, finance, education, UI micro-animation. Effort: Low–Medium.

**H.** Cheap: butt caps and visible overlaps at joins, variable accidental stroke widths, constant-speed draw. Premium: consistent weight, easing per stroke, line "leads" with a slight overshoot, secondary colored fill offsets (misregistered 3–6 px for print feel).

---

### 2.6 2D isometric

**A.** True isometric 30° projection (2:1 dimetric pixel-art variant 26.57°), 3 face tones per cube (top lightest, left mid, right dark: e.g., `#8FD3FF / #4AA3F0 / #2B6FB8`), thin or no outlines, tidy grid, soft ground shadow (45° offset). Tech/infra/city/process diagrams. Palette: pastel-vibrant with one accent; dark mode alt with neon edges.

**B.** Build-up: tiles pop up along diagonal with 2–3 f stagger by (x+y), y offset 40 px → 0 with outBack (6–8% overshoot) 12–16 f; modules slide along iso axes only (lock motion to axes: vectors (cos30, ±sin30)); camera: slow rotating pan or orthographic zoom 100→115% over 150 f; loops of packets travelling along paths (linear speed OK). Holds 24+ f for readability.

**C.** Mechanical clicks, soft whooshes, electronic bleeps, ambient techno; each module "settle" thud, low volume.

**D.** *AE:* iso via Illustrator iso grid, or 3D layers with orthographic camera and rotation (X 54.7°, Z 45°) — or Blender with an orthographic camera and flat shading/Freestyle off (renders crisp). *Code:* CSS 3D transforms `rotateX(60deg) rotateZ(-45deg)` on a plane with `transform-style: preserve-3d` (Chrome renders fine; use depth sorting carefully); or R3F orthographic camera with `MeshBasicMaterial`/toon shading + `Edges` — easiest and highest quality; SVG path generation of cubes via function `isoCube(x,y,z,s)` for pure 2D.

**E.** AI: isometric room/city plates (prompt "isometric 3D vector illustration, 30-degree angle, clean flat shading, pastel, white background, game asset") — decent for static sprites; fails with consistent grid alignment, multiple assets in same scale. Build assets procedurally for alignment.

**F.** Monument Valley, Dribbble iso packs, Cloudflare/AWS explainers, Kurzgesagt iso scenes.

**G.** Tech/infra explainers, onboarding, SaaS architecture. Effort: Medium.

**H.** Cheap: incorrect angle mix (not 30°), shadows in wrong direction, inconsistent scale, floating chaos. Premium: strict grid, single light, subtle ambient occlusion gradient on ground.

---

### 2.7 Character-driven 2D: rubber-hose, "bean"/Corporate Memphis, modern

**A. Rubber-hose (1920–30s revival):** tube limbs with no elbows/knees, pie-cut eyes, white gloves, round heads, thick black outlines (8–12 px), limited sepia/black-white or limited bright palette; grain, film flicker (Cuphead). **Corporate Memphis ("Alegria"/bean):** flat, undersized heads, elongated limbs, purple/blue/orange skin tones, no faces or minimal; widely seen as dated and "soulless/cheap," since it flooded tech and became shorthand for template content [P; also widely criticised in design press]. **2026 replacements:** textured hand-drawn character flat styles with proper acting, 2.5D puppets with cut-out joints, simple expressive mascots/blob characters, 3D-clay-like characters, photo-collage people, no-human abstraction.

**B.** Rubber-hose: animate on 2s (12 drawings/s at 24), bounce on every beat (bounce cycle 8–12 f), squash/stretch 10–25%, pose-to-pose with held "pose-hit" 4–8 f, limbs follow with arcs and overlap 2–4 f; walk cycle 12–16 f (on 2s: 6–8 poses); characters constantly moving (moving holds ±1–2 px). Bean/Memphis puppet style: cut-out rigs with 6–10 joints, eases outQuart, hold poses 12–24 f; body sway 1–3°; blink every 72–120 f (2–3 f closed); mouth flaps from phoneme sets 3–5 shapes (A/E/O/MBP/F) at 12 fps.

**C.** Rubber-hose: ragtime/jazz, slide-whistle & boing & xylophone Foley; modern: light ukulele/pizzicato for corporate (also dated), better: bespoke music + subtle Foley.

**D.** *AE:* Duik Angela/Bassel or Joysticks'n Sliders, Limber, Rubberhose 3 (Battle Axe) for tube limbs, Puppet Pin; frame-by-frame in Adobe Animate/TVPaint/Procreate Dreams/Toon Boom Harmony/Rive for cutouts. *Code:* Rive (state machines, bones, runtime in `@rive-app/canvas`) or Lottie (`@remotion/lottie`) for exported rigs; SVG rig: nested `<g>` with `transform-origin` at joints, FK via `rotate()` from spring chains; lip-sync with Rhubarb Lip Sync JSON → mouth shape swaps; hold-on-2s via `Math.floor(frame/2)*2` quantization of the frame fed to the animation functions.

**E.** AI: character turnarounds/expression sheets — consistency across poses is the failure. Mitigate: generate ONE reference sheet, use image-to-image/LoRA w/ same seed, then vectorise & rig; or have AI draw layered parts (head, torso, limbs on flat bg), cut them out, and rig in code. AI video models animate characters with morphing/wobbly lines; avoid for hero shots.

**F.** Cuphead, Fleischer Studios, Steamboat Willie era, Ordinary Folk (character-led spots), Giant Ant, Gunner, "Alegria" corp. Memphis (Alice Lee/Facebook, Slack), Wild Ones, Hello Monday; Pixar-lite 3D.

**G.** Explainers, apps, kids/family, brand mascots. Effort: High (character acting is expensive); a rigged puppet in code is Medium.

**H.** Cheap: bean people with floating hands, identical faceless characters, bounce-everything; character slides across the screen (no steps); no blinks/no secondary. Premium: strong silhouettes, personality-specific timing, arcs, weight; textured lines; custom proportions.

---

### 2.8 Cel / frame-by-frame look

**A.** Hand-drawn linework with variable thickness, imperfect closed shapes, flat cel colors offset slightly from line (misregistration 2–6 px), watercolor/gouache backgrounds, visible paper grain, "line boil" (see 3.8). Palette: restrained 6–10 colors, tinted outlines (dark brown/blue `#2A2430` rather than pure black).

**B.** 12 fps on 2s for characters; backgrounds static or 6 fps boil; camera 24 fps smooth; key poses held 3–6 drawings; "limited animation" holds with moving mouth/eyes. Timing charts: slow in/out spacing 1-2-4-2-1; 8–16 f action beats; smear frames 1–2 f on fast moves. Hand-drawn FX (smoke, water) on 3s–4s.

**C.** Foley-heavy, real instruments, ambience bed; avoid synth stock.

**D.** *AE/other:* Procreate Dreams, TVPaint, Clip Studio, Animate, Toon Boom; import PNG sequences to AE; Roto Brush/Mocha for rotoscope; `Turbulent Displace` (amount 2–4, size 8–20, evolution with `time*0 / posterizeTime(12)` expression) for boil. *Code:* play PNG/WebP sequences via `<Img src={staticFile(`frames/${String(n).padStart(4,'0')}.png`)}/>` with `n = Math.floor(frame/2)`; SVG `feTurbulence`+`feDisplacementMap` seeded with `Math.floor(frame/3)%3` for boil; AI frame interpolation (RIFE, etc.) as in-between assistant for 12→24 fps only when not wanting twos.

**E.** AI: style transfer on rough keyframes (e.g., via ControlNet/video-to-video) can produce painterly frames but flickers; as of 2026 usable for backgrounds & FX, risky for characters (identity/line shimmering). Use as "in-betweening + cleanup" with human keys [V: Designity notes AI handling in-betweening/cleanup/style exploration while humans direct timing].

**F.** Studio Ghibli, Spider-Verse (on-2s plus offset line art/halftone), Arcane, Klaus, Tonko House, Gobelins films, Cartoon Saloon, Netflix "Love Death + Robots" episodes.

**G.** Short films, music videos, prestige brand. Effort: Very High.

**H.** Cheap: auto-traced video with random flicker, uniform stroke, no spacing control. Premium: intentional holds, weight and arcs, consistent line-weight rules, background–character integration (shared grain, light bleed).

---

### 2.9 Collage / mixed-media / cut-out

**A.** Photographic cutouts with white/paper "sticker" border (6–12 px), torn paper edges (rough, jagged mask with fibrous border), halftone images, tape strips, hand-drawn doodles/scribbled circles over photos, rubber-stamp text, mixed typography (ransom-note: serif+mono+marker), offset drop shadows (hard 6–10 px, 25–35% black). Palette: kraft `#C8B08B`, cream `#F3EBDD`, black, with 1–2 punchy spot colors (`#FF4B2B`, `#2F5BFF`, `#F7D338`).

**B.** Animated at 8–12 fps "stepped" (on 2s–3s) to evoke cut-paper; elements jump position in jittered 2–4 px steps; entrances "slap" in (scale 1.1→1, rotate ±3° in 3–4 f, no easing) with hard cut; paper flutter wiggle (rotation ±1.5° at 4 fps); stop-motion hold 3–6 f; parallax 2.5D with layered photos; transitions: paper-wipe (torn edge sliding), scribble-fill transitions, flash frames 1–2 f.

**C.** Paper rustle, scissors snips, tape rip, stamp thunk; lo-fi hip hop, breakbeat, or indie folk; sample-based.

**D.** *AE:* Roto Brush 3 / Rotobrush for photo cutouts; stroke the matte with `Simple Choker`/`Stroke` effect for white border; Turbulent Displace for rough edges; `posterizeTime(8)` expression; paper texture overlay (Multiply 100%, 20–40% opacity). *Code:* `<Img>` with CSS `filter: drop-shadow()` for border (stack 4 drop-shadows of 0 blur to make an outline) or SVG `feMorphology operator="dilate" radius="4"` to build sticker outline from alpha; torn edge via `feTurbulence` + `feDisplacementMap scale=10` on a mask; stepped timing via quantized frame `Math.floor(f/3)*3`; seeded jitter with `random()`.

**E.** AI helps greatly: background removal (SAM/rembg), isolated object generation ("single vintage object on solid white background, studio photo"), paper texture generation, halftone conversions; fails: consistent cutout lighting; generate ~ 6 objects first and unify with a shared grain/colour grade.

**F.** Terry Gilliam (Monty Python), Giant Ant "collage" pieces, Gunner, "Spotify Wrapped" collage reels, Jonathan Hodgson, Pitchfork Music Festival reels, Wondery covers, Vox's "Explained" collages.

**G.** Culture, music, politics, documentary promos, Gen-Z brands. Effort: Medium.

**H.** Cheap: perfect clean cutouts floating with smooth animation and AE default drop shadow; no texture. Premium: ragged edges, real texture, stepped motion, imperfect alignment, unified colour grade.

---

### 2.10 Paper-craft & stop-motion look

**A.** Layered paper shapes with inner shadow/drop shadow at each layer (depth by z-separation: 8–16 px offsets with 12–24 px blur, 30–45% opacity), visible fibre texture, crease lines, fold highlights, felt/clay variants, slight imperfect rounding, shallow DOF.
Palette: saturated craft colors `#E8573D #F2B134 #3FA796 #2D5DA1 #F5EBDD`, simple saturated planes, 10–15% darker for lower layers.

**B.** 12 fps (on 2s) always with 1–2 px random position/rotation jitter between held frames ("boil" for stop-motion), keep camera moves also stepped. Eases are "physical": linear with minor ramp since stop-motion is hand-moved (pose-to-pose 3–5 steps ≈ ease). Pop-up/unfold animation via 3D rotateX around hinge 0→90° over 12–18 f; swinging mobiles with decaying pendulum (period 40 f). Lighting: a moving soft light gradient shifting across layers.

**C.** Foley: paper, wood tap, felt; whimsical orchestral/glockenspiel.

**D.** *AE:* layered shape layers + Drop Shadow (distance 6–14, softness 12–25, opacity 35–45%) per layer, Z-spaced 3D layers with depth-of-field, paper texture via `Fractal Noise` (Overflow Allow HDR) or texture overlays Overlay/Multiply; `Posterize Time` 12. *Code:* stacks of SVG shapes with `filter: drop-shadow`; or R3F with real extruded `ExtrudeGeometry` thin paper + `MeshStandardMaterial` + normal-mapped paper texture + soft shadows (`<SoftShadows>`); step time quantization.

**E.** AI: image-to-3D cut-paper style stills, "papercut layered art, multi-layer paper, soft shadows" ; fails: sorting layers for animation — you need separated layers. Use Photoshop-like segmentation, or build in code.

**F.** Laika (Kubo), Wes Anderson stop-motion, "Paper cut-out" ads by Hornet, Smith & Foulkes, Google Doodles, Apple Maps "paper" promos, Oddfellows craft pieces.

**G.** Kids, craft, family, food, holiday ads. Effort: Medium via code; High physical.

**H.** Cheap: shadows same on every layer (no hierarchy), too-smooth jitter-free, flat gradient pseudo-paper. Premium: layer-height-dependent shadow softness, fibre texture visible at 100%, subtle jitter.

---

### 2.11 Glitch / datamosh

**A.** RGB channel split (offset 4–20 px), slice displacement (horizontal bands 8–40 px tall shifted ±30–200 px), pixel sorting, block artifacts/macroblocks (16×16), scanlines, signal noise, "bad TV". Datamosh = P-frame bleeding (motion vectors smear). Palette: black, white, + cyan `#00FFF0`/magenta `#FF00A8`/RGB primaries. Typography: mono/pixel/technical type.

**B.** Glitch bursts are short: 2–8 f of disturbance, then clean hold 12–30 f; irregular rhythm (do NOT loop regular); cut on audio transients; hard keyframes (no easing) — values jump per frame (`wiggle` posterized to 12–24 fps); channel offset ramps 0→16 px in 3 f then snaps back. Datamosh transitions last 12–36 f: freeze motion vectors of clip A while clip B's motion pushes it.

**C.** Digital stutter, modem, bitcrush, static bursts, sub-bass hits; glitch-hop/industrial; sidechain stutter.

**D.** *AE:* Shift Channels / `Set Channels` with offset via `Offset`, `Displacement Map`, `Venetian Blinds` (slices), `Time Displacement`, plugins: Datamosh 2 (named in Motionographer predictions [V]), Rowbyte, Pixel Sorter. Real datamosh: ffmpeg + `avidemux` removing I-frames — or ffmpeg `-bsf noise`/`-x264opts` scenecut=0 with I-frame deletion (python script on AVI MPEG4, `-c:v mpeg4 -g 9999`). *Code:* WebGL/Canvas: split RGB with 3 drawImage passes and `globalCompositeOperation='lighter'`, or SVG `feOffset`+`feColorMatrix` per channel + `feBlend screen`; slice displacement by clipPath bands with seeded random per frame; block datamosh simulated with `<canvas>` freezing a reference frame, displacing blocks by motion field.

**E.** AI: generate texture/noise plates; AI video morph transitions can imitate datamosh unpredictably. Fails: control and intent; glitch quality depends on timing.

**F.** Chairlift "Evident Utensil" (datamosh), A$AP Mob; Run The Jewels; Cyberpunk title cards; Mr. Robot titles.

**G.** Tech, music, gaming, fashion; avoid for healthcare/finance. Effort: Low–Medium.

**H.** Cheap: constant glitch overlay, stock glitch preset on logos, regular rhythm. Premium: sparing, motivated by narrative (corruption/cut), 2.0 "precise, intentional distortions" [V: Motionographer predictions].

---

### 2.12 Retro: VHS, 80s synthwave, Y2K

**A. VHS:** tracking lines, chroma bleed (shift red/blue 2–5 px), horizontal jitter, tape noise band at bottom (height ~12%), 4:3 crop, soft blur (0.6–1.2 px), desaturated/warm, timestamp OSD ("PLAY ▶", `REC ●`, monospaced VCR OSD font in white with black stroke, e.g. 'VCR OSD Mono'). **Synthwave:** sunset gradient sun with horizontal cut stripes, perspective neon grid (magenta `#FF2BD6` lines on `#14052B`), chrome type (Outrun-ish italic), palm silhouettes, glow bloom. Palette: `#FF2BD6 #00E5FF #FFD319 #7A2BFF #0B0221`. **Y2K:** chrome/liquid-metal blobs, bubble type, iridescent gradients, stars/sparkles, cyber-silver (`#C9D1DB`), baby blue `#8FD3FF`, hot pink `#FF5CAA`, Frutiger Aero glossy UI, low-poly 3D, 2000s web layouts. 

**B.** VHS: 24/25/29.97i look, jitter rows (random horizontal offset ±3–12 px on 2–4 f), occasional tracking roll 8–14 f; stepped. Synthwave: grid scrolls toward camera at constant linear speed (loop period 60 f = 1 grid cell), sun slowly rises, subtle pulse on bass 6–10%. Y2K: bouncy spring, sparkles with twinkle (scale 0→1→0 over 10 f, rotate 45°).

**C.** VHS: tape hiss, tracking noise bursts, tape-stop, lo-fi/vaporwave; synthwave: arpeggiated analog synth 100–120 BPM, gated reverb snare; Y2K: Eurodance, glitch pop, mobile ringtone chiptune, UI chimes.

**D.** *AE:* Optics Compensation, `Fractal Noise` for tape noise (Complexity 5, Contrast 160), `Displacement Map` + `Wave Warp` for tracking, `Channel Blur`, Plugin: Sapphire, Red Giant Universe VHS (Retro). Grid: 3D layer + `Grid` effect + camera or Blender. *Code:* SVG filter chain (feColorMatrix desaturate 0.8, feOffset on R/B, feTurbulence rows), CSS `repeating-linear-gradient` scanlines (2px period, 12% black), canvas slice jitter; synthwave grid with CSS 3D `rotateX(70deg)` and `background-position-y` driven by frame, or R3F `<gridHelper>` w/ bloom (`@react-three/postprocessing`); sun with `mask: repeating-linear-gradient` growing stripe heights.

**E.** AI: excellent for static synthwave/Y2K art (prompt: "retro 1980s synthwave sunset, neon grid, vector, magenta and cyan, film grain"). Risky: cliched; add specific narrative. Fails: type legibility, authentic VHS artifacts timing.

**F.** Stranger Things titles, Kavinsky "Nightcall", Hotline Miami, Vaporwave art, Y2K fashion videos, Y2K "Frutiger Aero" revival.

**G.** Music, nostalgia, gaming, fashion, Gen-Z brands. Effort: Low–Medium.

**H.** Cheap: constant 100% VHS filter, wrong aspect, neon sunset cliché with default fonts. Premium: period-accurate details, selective use, grading, appropriate grain, fresh concept.

---

### 2.13 Swiss / editorial / brutalist typographic

**A.** Grid-based layouts (12-col, 8 px baseline), flush-left ragged-right, tight leading, big numerals, rules/hairlines (1–2 px), asymmetry, restricted palette (black, white, off-white `#F2F0EB`, signal red `#E4002B`, or International Orange `#FF4F00`), neo-grotesk (Helvetica Now, Neue Haas, Aktiv Grotesk, Suisse Int'l) + mono labels (Berkeley Mono, JetBrains Mono at 22–28 px, uppercase tracking +6%). Brutalist: raw system fonts (Times, Arial, Courier), harsh borders, overlapping blocks, clashing neons, intentional ugliness, oversize cropped letters.

**B.** Precision: elements snap to grid; transitions are hard cuts, wipes, masks with inOutQuint 14–20 f; text lines reveal line-by-line with mask rise (stagger 4–6 f); rule lines draw 0→100% width over 14 f; numbers tick; holds long (36–72 f). No overshoot. Rhythm in 4-beat patterns. Brutalist: cuts every 6–12 f, jump scaling, intentionally misaligned.

**C.** Minimal electronic, clicks and cuts, Ryoji Ikeda-style, field recordings, sparse silence; for brutalist: noise, industrial.

**D.** *AE:* guides + expressions tied to grid; no cheap presets. *Code:* CSS grid with absolute positions snapped to multiples of 8 px; `clip-path: inset()` reveals; real font files with OpenType features (`font-feature-settings: "tnum"`), `font-kerning`. This style is nearly perfectly suited to code.

**E.** AI: not for layout; for imagery use greyscale halftone photos. Fails: type hierarchy and rhythm — define in code.

**F.** Müller-Brockmann, Experimental Jetset, Pentagram motion work, MoMA identity, Vignelli, "Wired" brutalism, Balenciaga web, Gunner / ManvsMachine identities [P].

**G.** Fashion, architecture, tech editorial, cultural institutions, premium brands. Effort: Low–Medium.

**H.** Cheap: centered stack with random fonts, gradients, drop shadows. Premium: grid discipline, wide margins (≥ 64 px at 1080p), weight contrast only, long holds, restraint.

---

### 2.14 Data visualization / infographic animation

**A.** Charts built from primitives: bars, lines, dots, maps; direct labeling (no legends); max 3–4 colors; muted context color (`#B8BEC8`) vs one highlight (`#FF4D2E`); 1.5–3 px axes/gridlines at 12–20% opacity; tabular numerals (tnum), label size ≥ 28 px @1080p; titles that state the conclusion (headline-style). Palette references: Vox/Economist/FT (salmon `#FFF1E5` ground, `#0F5499` blue, `#CC0000` red), dark mode with `#0E1117` bg.

**B.** Sequence: axes (10 f) → context data (draw 24–36 f, outQuart) → highlight (hold 12 f then color-shift 8 f) → annotation (callout line draws 14 f, label fades). Bars grow from baseline with outExpo 18–24 f, stagger 2 f; lines draw via trim 36–60 f easing inOutCubic; counters count up with same easing; annotation arrows: spring 4% overshoot. Camera: zoom to a region 24–36 f inOutQuint. Hold ≥ 1.5 s on final insight. Race/bar-chart-race: interpolate ranks with `outCubic` over 12 f windows, rank swaps staggered.

**C.** Clean ticks per datapoint (pitch mapped to value), soft sub-bass, documentary underscore.

**D.** *AE:* Data via Data-driven/JSON (Lottie? or `Data-Driven Animation` by Alex Mc), Excel pasted keyframes, shape layers with expressions linking sliders; *Code:* d3-scale + React-SVG in Remotion (`d3-scale`, `d3-shape` line/area generators, `@remotion/shapes`, `@remotion/paths`), visx; data JSON → deterministic render; `interpolate(frame,[a,b],[0,y(d)],{easing:Easing.bezier(...)})`. Annotate with leader lines + halo text (`paint-order: stroke`, stroke 6 px of bg color) for legibility.

**E.** AI: to find data stories, draft annotations, background imagery — never to invent or render numbers. Generative images of charts are always wrong. Always draw charts in code from verified data.

**F.** Vox, FT Visual Journalism, NYT Upshot, Our World in Data, Information is Beautiful, Hans Rosling, Bloomberg.

**G.** News, education, finance, reports. Effort: Medium (data cleaning dominates).

**H.** Cheap: 3D pie, rainbow palette, legend, tiny labels, fast animation with no time to read. Premium: single insight, color restraint, annotations, titles as takeaway, units labeled, source line (12–14 px equiv. min 24 px).

---

### 2.15 Documentary 2.5D parallax photo animation ("The Kid Stays in the Picture", Ken Burns)

**A.** Archive stills cut into depth layers (fg/mid/bg + sky), inpainted behind-layer fills, subtle vignette, film grain, dust & scratches, sepia or desaturated grade, light leaks, paper/page textures, typewriter or serif captions (Caslon, Baskerville, Franklin Gothic). Ken Burns = slow pan/zoom on a still; 2.5D = virtual camera with real depth separation.

**B.** 24 fps. Camera move 4–10 s (96–240 f): scale 100→112–125% (zoom) or ≤ 8% of image width pan, inOutSine/inOutCubic (very gentle), start/end holds 6–12 f; parallax ratios: bg 0.3–0.5×, mid 1×, fg 1.5–2× camera translate; slight Z rotation ≤ 1.5° for organic feel; camera shake low (handheld ±1–2 px, noise freq 0.4 Hz). Cuts on beat/narration with 8–12 f dissolves or hard cut; ≤ 10° "page-turn" camera moves; foreground elements like smoke/dust/rain overlays (screen blend). Animate subject micro-motions (blink, hair sway: warp mesh ±3 px, 3–5 s period).

**C.** Ambient room tone, period music (strings, solo piano), archival crackle, footsteps/camera shutter Foley synced to photos; VO-led.

**D.** *AE:* Photoshop layers separated with Content-Aware Fill for occluded areas; import as 3D layers with Z-space set per depth (e.g., 0 / −300 / −800 for 1080p), camera with 50 mm (focal 1500 px @ 1080 ≈ 50 mm w/ 36 mm film), DOF with focus distance at subject; Puppet Pin for micro-motion; Lens Blur; Gaussian blur on bg 2–6 px. Depth-map-driven displacement: AI depth (Depth Anything / MiDaS) to Displacement Map. *Code:* CSS 3D scenes `perspective: 1200px` with layers at `translateZ(-z)`, camera = translate/scale of container; or R3F plane-per-layer with orthographic/perspective camera; or depth-map approach: WebGL shader offsetting UV by `depth * cameraXY * 0.03` (the "Facebook 3D photo" effect) with inpainted background to prevent stretching; Remotion `<ThreeCanvas>`. Add grain overlay + vignette (radial-gradient transparent 55% → black 35% at 100%).

**E.** AI is a big win here: depth estimation (Depth Anything V2), segmentation (SAM 2), inpainting for disocclusion (generative fill / LaMa / FLUX Fill), colorization & upscaling for archival. Prompt for inpaint: "empty background continuation, same lighting, film grain, no people". Fails: face/identity changes when upscaling/animating; AI video-from-photo gives warping; always keep real photo for faces; label AI augmentations ethically for documentary.

**F.** "The Kid Stays in the Picture" (2002, Nanette Burstein/Brett Morgen; archival-photo animation pioneers), Ken Burns (Apple's Ken Burns effect), Vox Cold Open, Netflix "Abducted in Plain Sight" style, Johnny Harris documentary photo moves, "Wild Wild Country" titles, Errol Morris.

**G.** Documentary, history, true-crime, news explainers, memoir. Effort: Medium (layer separation per shot is the labor).

**H.** Cheap: flat constant-speed zoom on a low-res JPG, stretched edges, tilted camera, same move every shot. Premium: depth-correct parallax, DOF/atmospheric haze at far layers (bg +5% lighter, −10% contrast), varied move types, grain + dust, move direction matches subject gaze/narrative.

---

### 2.16 Map animation (Johnny Harris / Vox style)

**A.** Stylised flat/relief maps, desaturated land (`#E8E2D0`) vs water (`#B9D1DA`) or dark mode (`#101820` land, `#1D2B3A` borders `#3D5468`); highlighted territory in a saturated accent (`#E4572E`), animated routes as thick dashed lines with round caps, labels with halo text, vintage/paper-textured map variants (Harris's frequent "illustrated paper map" look), pins, arrows, scale bars omitted. Type: serif/sans pairing, place labels in small caps with +10% tracking.

**B.** 24–30 fps. Camera "fly" between regions: globe → region zoom 36–72 f inOutQuint (ease dominant: ramp-in 40%, ramp-out 60%) with log-scale zoom interpolation (interpolate zoom level linearly in log2 space, not in scale, to avoid perceptual speed-up). Route draw: trim path 36–90 f at constant visual speed with ease at ends (inOutSine); territory fill: fade+scale highlight 12 f; border draw 24 f; label pops 8 f after region highlight. Tilt for 3D terrain 0→45° pitch over 48 f. Holds 24–36 f post-highlight.

**C.** Documentary beds, rhythmic pulse (low synth), map "ping"/ping-sonar blips, wind/whoosh for flyovers, typewriter/clack for labels.

**D.** *AE:* Mapbox/QGIS exports as SVG/PNG, Adobe Illustrator for custom projections (NaturalEarth), Geolayers 3 (Aescripts) for animated maps; Blender BlenderGIS for terrain 3D (elevation DEMs), render Eevee orthographic or lit; Cinema 4D. *Code:* `d3-geo` (projection `geoNaturalEarth1`, `geoOrthographic`) + TopoJSON/NaturalEarth data → SVG paths; camera = projection `.scale()` and `.center()/.rotate()` interpolated per frame (use `d3.interpolateZoom` (van Wijk smooth zoom) for fly-to); Mapbox GL/MapLibre in a headless browser frame-by-frame is possible but fiddly (wait for tiles; use `map.jumpTo` per frame, `delayRender`); `@remotion/paths`/`evolvePath` for route draws; `getPointAtLength` to place a moving vehicle icon tangent to path with rotation.

**E.** AI: illustrative vintage-map textures, parchment backgrounds, icons. Fails: geography accuracy; borders/labels hallucinate. Always use real GIS data and cite.

**F.** Johnny Harris (Vox/independent), Vox "Borders" series, Wendover Productions, RealLifeLore, Geography Now; Rick Steves-style.

**G.** Geopolitics, history, travel, logistics, corporate global footprint. Effort: Medium–High (data prep).

**H.** Cheap: Google-Earth screenshots, mismatched projections, instant label pops, constant-speed zoom. Premium: smooth-zoom, consistent projection, clean halo labels, context fade-out (non-focus regions 40% opacity/desaturate), borders drawn with true topology.

---

### 2.17 UI / app promo motion

**A.** Device frames (iPhone 15/16-class: 1290×2796; bezel/Dynamic Island) or frameless rounded UI; large angled/floating phones with soft glow; drop shadow (`0 40px 80px rgba(0,0,0,.35)`); feature callouts with leader lines; gradient or tinted bg derived from app's accent; real UI screens, big type. 2026 trend: depth/spatial layering, bento grids, glass morphism, dark mode [V partially: roundups mention layered depth replacing flat].

**B.** 60 fps (or 30 → smooth); spring-based UI: damping 20–26, stiffness 180–260; list items stagger 2–3 f; phone enters w/ y+80 px, rotateX 12°→0, scale 0.92→1 over 24–30 f outExpo; screen scroll with inertial decel (outQuart 36–60 f); tap ripple 14 f; toggles flip 8 f overshoot 5%; parallax between phone and bg text (0.3×). Camera: push-in 100→115% over 90 f; transitions between screens: shared-element morph; hold each state ≥ 30 f at 30 fps. Cursor / finger touch indicators: 44 px circle at 25% white that scales 1→0.85 on press.

**C.** Soft UI sounds (taps, swipes, toggles), airy pop/electronic with vocal chops or Apple-like minimal piano; each tap = 1 SFX at the exact frame.

**D.** *AE:* record screen at device-native res (ProRes), or rebuild UI from Figma; track with Mocha for screen-replacement; Overlord for Illustrator; *Code:* Remotion `<OffthreadVideo>` for screen recordings (use `startFrom`, playbackRate), CSS device frames (rounded rect with 55–60 px radius at iPhone scale), `border-radius` + `overflow:hidden` masks; fluid layout; 3D tilt via `transform: perspective(2000px) rotateY(-18deg) rotateX(8deg)`. Rebuild UI in React for crisp text and precise interactions (best quality + no moiré).

**E.** AI: bg mood images, icon exploration, app-store-screenshot-style mock backgrounds. Fails: UI text/pixel accuracy, repeated component consistency.

**F.** Apple App Store promos, Airbnb/Uber/Duolingo launch spots, Linear/Raycast/Arc videos, Framer/Rive launch reels.

**G.** Product marketing, App Store preview (up to 30 s, 886×1920 @30fps for iPhone 6.9"), social ads. Effort: Low–Medium.

**H.** Cheap: blurry screen recordings, dead pauses, fake text. Premium: native-res crisp UI, perfectly synced taps+SFX, spring physics, depth-of-field on bg phones.

---

### 2.18 Grainy / textured / risograph / halftone print look

**A.** Riso: 2–3 spot inks overprint with multiply blend (fluorescent pink `#FF48B0`, blue `#0078BF`, yellow `#FFE800`, green `#00A95C`, orange `#FF6C2F`, teal `#00838A` on cream stock `#F3EDE0`), misregistration (offset 2–6 px per layer), ink grain, banded halftone dots (45° screen angle, 6–12 px pitch), paper fibers, rough edges. Halftone: dot grid with radius ∝ luminance; Ben-Day dots (comic) = larger fixed grid (12–20 px) in CMY. Grain: film/noise at 4–10% with luminance-weighted application (stronger in mids).

**B.** Often held and stepped at 12 fps; layers "print in" sequentially (stagger 4–6 f per ink), misregistration jitters ±1–2 px (boil); elements pop (scale 1.05→1 in 4 f) rather than glide; scribbly wipes; hard cuts; grain continually refreshes at 24 fps (even if the art holds) — this is what makes static art feel alive.

**C.** Analog tape, printing-press Foley (ka-chunk), vinyl crackle, lo-fi/indie, folk; imperfect.

**D.** *AE:* Fractal Noise (Contrast 150–220, Brightness −20, Complexity 6, Evolution `time*360`) as grain layer in Overlay/Soft Light 8–15%; halftone via `Color Halftone` (Max Radius 4–8, Angle 45/15/75/0) or `CC Ball Action`; Multiply layers with offset; Posterize Time 12; Roughen Edges; riso color via Tint/Gradient Map to spot colors; *Code:* SVG `feTurbulence type="fractalNoise" baseFrequency="0.8" numOctaves="2" seed={frame%8}` + `feColorMatrix` to greyscale alpha then `mix-blend-mode: overlay` at opacity 0.08–0.12 (animate seed per frame; Remotion's `noise()` effect from `@remotion/effects` offers `amount` 0–1 default 0.15 and `seed`; drive seed with `useCurrentFrame()` [V]); halftone via Canvas: sample a downscaled image grid, draw circles r = pitch*√lum*0.7; or CSS radial-gradient pattern + `mix-blend-mode`, or SVG filter: `feComponentTransfer` thresholds on blurred pattern; riso overprint = `mix-blend-mode: multiply` per-colour layer.

```tsx
// Per-frame grain overlay (Remotion) — works everywhere
<AbsoluteFill style={{mixBlendMode:'overlay', opacity:.10, pointerEvents:'none'}}>
  <svg width="100%" height="100%"><filter id="n">
    <feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="2" seed={frame % 12} stitchTiles="stitch"/>
    <feColorMatrix type="saturate" values="0"/></filter>
    <rect width="100%" height="100%" filter="url(#n)"/></svg></AbsoluteFill>
```
Cost note: SVG feTurbulence at 1080p per-frame is slow in headless rendering; pre-render a 12-frame loop of grain (ffmpeg `geq`/noise or a tiny Canvas) and cycle by `frame % 12` — standard studio approach (a looping 8–12 frame grain plate).

**E.** AI: textures (paper, ink, grain, halftone plates), posters in riso style ("risograph print, two-color overprint, misregistration, grainy texture, cream paper, bold shapes") — excellent for stills; consistent across a series if seeded/style-ref'd. Fails: spot-colour separation is baked-in; separate by threshold/colour channels yourself if you need layered motion.

**G.** Music, festivals, culture, indie brands, education for creative audiences. Effort: Low–Medium; high perceived warmth. 

**F.** Riso poster artists; Spider-Verse halftone; Pentagram; Wolff Olins; ManvsMachine texture-heavy pieces; "Pleasing" style.

**H.** Cheap: one static noise PNG overlaid unmoving (a "dirty window" effect), heavy 30% grain that kills blacks, clean vectors with a halftone filter on top. Premium: grain evolving each frame, grain affecting only mids/highlights, true multiply overprint with misregistration, paper tooth shown in highlights.

---

### 2.19 Minimal premium "Apple-style" product reveal

**A.** Black or near-black (`#000`, `#0B0B0D`) or very light gray (`#F5F5F7`) backgrounds, hero object lit with soft gradient rim lights, shallow DOF, ample negative space, SF Pro Display (or similar neo-grotesk) at weights 600–700, headline 80–140 px with tight tracking (−1.5% to −3%), 1–2 lines max; occasional single gradient color accent in text (e.g., `#2997FF → #BF5AF2`). Product usually 3D-rendered or ultra-clean photography; macro details.

**B.** 24 fps cinematic with 180° shutter blur; slow, confident easing: inOutQuint / "easeOutExpo" 36–72 f for object moves; text fade+rise 20 px over 24–30 f with outQuart (the text typically fades in 1–2 words at a time), hold 48–96 f; 1 idea per shot (3–5 s per shot, ~100 f). Camera orbit 15–30° over 120–200 f with inOutSine; light sweep across product: gradient position animates 90 f; macro zoom ends with snap cut on beat; no bounce/overshoot (≤2%), no stagger gimmicks; transitions: hard cut on sound, or object-match morph (rotating chip → logo). Rack focus 24–36 f.

**C.** Minimal piano/ambient/pulse, then build to beat drop; crisp mechanical clicks (precision Foley: machining, air, magnets), single whoosh; silence before the reveal (8–12 f).

**D.** *Pipeline:* Blender (Cycles) product render with three-point soft box lighting (key area light 4×4 m @ 600 W-ish, rim strips), HDRI studio_small, filmic/AgX, bloom in compositor; render at 4K with motion blur 0.5; compose in AE with `Optical Flares` sparingly; type in AE. *Code:* R3F w/ `MeshPhysicalMaterial`, environment maps (`<Environment preset="studio">`), `ContactShadows`, `DepthOfField` (postprocessing), `Bloom` (intensity 0.3, threshold 0.9); for 2D-only products: layered PNG cutouts with gradient masks, specular sweep via animated `linear-gradient` in `mix-blend-mode: overlay`; type via CSS with mask-fade. Needed: tone mapping (ACES/AgX) to avoid CGI harshness; add 2–4% grain.

**E.** AI: product-environment plates, HDRI generation, material references; image-to-video orbit shots are unreliable for logos/geometry (distorts details). Use 3D renders for accuracy; AI generated backgrounds + composite with correct light direction.

**F.** Apple keynote/product films, Dyson, Teenage Engineering, Nothing, Framer's launch visuals, Buck's Apple work, Tendril.

**G.** Premium hardware/software launches, luxury. Effort: High (3D) or Medium (2D-only simplified).

**H.** Cheap: lens flares, spinning product, bouncing text, gradients with banding, fast cuts; too many ideas per shot. Premium: restraint, light shaping, one idea per shot, exact timing to music, immaculate type.

---

### 2.20 Logo reveals / stings

**A.** Short brand moment (2–6 s), final lockup clean on brand color; options: geometric construct (shapes assemble), line-draw, liquid, particle, glitch, mask wipe, 3D extrude, light sweep. Keep final frame static ≥ 24 f with brand-safe margin.

**B.** Typical 90–150 f @30. Structure: build (0.0–1.5 s), accent impact on a beat (frame ~45), settle (±3 f), hold (≥1 s). Easing outExpo for assembly; overshoot 4–8% on the main shape, rotation 8–15° with arcs; stagger by shape position (distance from center ×0.5 f/px). Camera 3–5% push over full duration. Sting length for social: ≤ 2 s.

**C.** Designed sound logo: 1–3 layers (impact, shimmer, tonal note matching brand chord), reverb tail 1–1.5 s; whoosh into impact; avoid generic "cinematic boom".

**D.** *AE:* shape layers from logo vectors, Trim Paths, Repeater, Mask expansion; or Rive/Lottie for product use. *Code:* SVG logo paths → each path `evolvePath` then fill; `clipPath` reveals; `@remotion/shapes`; seeded particles for dispersal; export transparent WebM/ProRes 4444 (`--codec=prores --prores-profile=4444`, `--pixel-format=yuva444p10le`) for overlays.

**E.** AI: ideation; never generate the logo geometry in video models (distortion). Always animate real vector.

**F.** Buck, Giant Ant, Tendril, ManvsMachine, Studio Dado, Netflix "ta-dum", Pixar lamp.

**G.** All brands; effort Low–Medium. 

**H.** Cheap: template particle explosion, lens flare, spinning 3D chrome. Premium: simple logic derived from the logo's own geometry; one gesture; precise sound.

---

### 2.21 Whiteboard / doodle

**A.** Hand drawing appears on white/cream paper (`#FBFAF5`), black marker (4–6 px), accent markers (`#E63946`, `#1D6FDB`), hand-with-pen optional (2010s RSA Animate style), doodle icons, arrows/underlines, handwritten fonts (Caveat, Gochi Hand, Patrick Hand; better: bespoke handwriting). 2026: "hand-drawn feel" is trending [V: Designity, hand-made/imperfection], but classic hand-with-pen is dated.

**B.** 12–24 fps; stroke reveal speed constant-ish 600–1000 px/s with micro-variations; draw order logical (outline → detail → color); per-element 24–60 f; "erase/wipe" transitions; camera pans along a long drawing (RSA). Hold 18 f after each drawing.

**C.** Marker squeaks (subtle), pencil scratch, light acoustic, plucked strings; VO is primary.

**D.** *AE:* Trim Paths on each stroke from traced paths (Illustrator centreline) or `Write-on` effect (mask stroke with Paint) ; Scribble. *Code:* SVG path with `stroke-dashoffset` via `evolvePath`; for filled drawings use mask with thick stroke following the skeleton (stroke-width 14–30) revealing the artwork; hand image follows `getPointAtLength` tip position with offset; handwriting via single-line fonts (Hershey) + draw-on.

**E.** AI: doodle generation ("simple black marker doodle on white, thick outline, no shading, single object") then vectorise; fails: reveal order unnatural if raster wipe; always do path-based reveal. 

**F.** RSA Animate, Common Craft, VideoScribe, Minute Physics, Sketchnote explainers.

**G.** Education, training, low-budget explainers. Effort: Low. Perceived as cheap unless refined.

**H.** Cheap: robotic left→right wipe of clip-art, pre-baked stock hand. Premium: hand-lettered, natural stroke order and pressure variation, camera movement, selective color.

---

### 2.22 "Shape-language" geometric abstract loops

**A.** Circles, squares, triangles, arcs, stripes, dot grids in Bauhaus/Memphis-modern/op-art compositions; limited palette (3–5: e.g., `#F25C2A #FFC145 #1B3A4B #F4E9DC #0F1B25`); strict grid and symmetric/radial arrangements; often with shading-free colour blocks or subtle gradients; grain overlay; typography sparse.

**B.** Perfect loops 120–240 f; rotation/translation via sine & phase offsets per element index (`phase = i * 0.35`); staggered scale pulses with outExpo; "rolling shape" physics (circle rolls on edge with radius-based rotation: rotation° = distance/(r)*57.3); square → circle morphs (border-radius 0→50% over 18 f inOutCubic); modular grid shifts of whole rows (inOutQuint, 24 f) with 2 f stagger; loopable by ensuring end state = start state, hold at loop edges eliminated.

**C.** Rhythmic clicks, marimba/kalimba, generative music; sync pulses to BPM (e.g., 120 BPM → pulse every 15 f@30).

**D.** *AE:* Shape layers + Repeater + expressions (`wiggle`, `Math.sin`), Mt. Mograph "Motion 4"; *Code:* ideal for code: SVG grids with `.map`, `interpolate` over `(frame + i*offset) % period`, `@remotion/shapes`, `noise2D` for organic variation; Canvas for 10k+ elements. Loop via `frame % period / period` phase.

**E.** AI: palettes, composition inspirations. Code does the work.

**F.** Giant Ant, Buck "Shape language" explainers, Nexus Studios, Beeple "everydays loops", Instagram loop artists (e.g.) [E].

**G.** Backgrounds, social loops, event visuals, title bumpers, music visualisers. Effort: Low.

**H.** Cheap: all elements moving at equal speed (sync) and equal ease, random colours, no hierarchy. Premium: phase offsets, hierarchy (1 hero shape 3× larger), restrained palette, loop seamless.

---

### 2.23 Anime-inspired 2D FX

**A.** Impact frames (inverted/black-white frames, 1–2 f), speed lines (radial/linear), smears, sakuga FX: smoke puffs with hand-drawn shapes, sparks, glows, lightning, shockwaves rings with ink-brush edges, sun flare "bloom" gradient, screen shake, bold shadow shapes with 2-tone cel shading, halation/chromatic aberration on highlights. Colors: saturated with hue-shifted shadows (shadows toward blue/purple, highlights toward yellow).

**B.** 12 fps on 2s with some 8 fps (3s) FX; impact: 1 f white flash → 2 f hold on key pose with speed lines → shake with decaying amplitude (±24 px, ±8 px, ±3 px… over 8–10 f, 60% decay each); smear 1–2 f; slow-in/slow-out spacing for FX (fast → slow, exponential: 1,2,4,8,12 px); camera "pull" zoom 100→104% over 12 f on impacts; speed lines at 12 fps jitter. Cuts snappy (1–3 s average shot length is not applicable; 12–48 f per shot).

**C.** Punchy impact thumps, swoosh with rising pitch, ringing tone, taiko/rock instrumentation, silence before the hit (4–6 f).

**D.** *AE:* frame-by-frame FX in Clip Studio/Procreate Dreams → PNG sequence; shake via expression `wiggle(12,20)` with falloff; radial speed lines with `Radial Blur` or `CC Radial Fast Blur`, `Turbulent Displace`; Posterize time 12. *Code:* SVG: speed lines as N rays (`seed`) with random lengths; smoke: stacked circles with `feTurbulence` displacement; shake: translate = amplitude * decay^t * noise; impact frame: CSS `filter: invert(1) contrast(2)` for 1–2 f; sprite sheets from AI/hand-drawn FX packs (Sakuga FX sprites), `Img` sequences; screen-blend glow layers.

**E.** AI: FX sprite generation ("anime smoke puff effect sprite sheet, black background, cel shaded") then key out via luma matte; poor at multi-frame consistency; Use as stills for hand-picked frames.

**F.** Sakuga: Studio Trigger, Ufotable (Demon Slayer), Mappa, Studio Khara; "Spider-Verse" hybrid; Hiroyuki Imaishi's FX style, Yutaka Nakamura.

**G.** Gaming, youth brands, sports promos, music. Effort: High unless sprite-based.

**H.** Cheap: stock speed-line overlays, constant shake, no spacing logic. Premium: key-pose holds, smears, exponential FX timing, hue-shifted colour, impact silence.

---

### 2.24 Additional 2025–26 styles worth stocking

**a) 3D-clay / soft-3D "inflatable" with 2D motion rules** — soft, matte, rounded forms with big bevels; Blender (Eevee/Cycles) toon/clay materials; motion with squash & jelly springs (`pop`/`rubber`). Low-poly + `bevel 0.1`, AO, soft shadows. Often paired with flat color bg. Effort: medium (Blender python procedural).

**b) Hand-made imperfection / "lo-fi craft"** (2026 trend [V]): wobbly strokes, rough fills, boil, visible construction lines; use sketchy rough.js–style SVG filters (`roughjs` for path wobble), `feDisplacementMap scale 2–4`.

**c) Spatial / layered "glass" UI** (visionOS-style): translucent panels (`backdrop-filter: blur(24px) saturate(1.4)`, white 8–14% fill, 1 px inner highlight at 25%), depth parallax.

**d) Narrative loops / cozy minimalism** [V: Designity]: round forms, warm palette, soft easing, 6–10 s loops with a simple arc.

**e) Ink / sumi-e / watercolor wash** — displacement + paper texture, bleeding edges (Gaussian blur 2–4 + threshold + turbulence), soft eases, long holds; AI is genuinely good at watercolor plates.

**f) Isotype / pictogram infographics** (Vox-like), **g) pixel-art/8-bit** (nearest-neighbour scaling; animate on 8 or 12 fps; integer pixel positions) — easy in Canvas with `image-rendering: pixelated`.

---

## 3. Cross-style "premium layer" techniques

Apply in this order at the comp level (adjustment layer / wrapper `<AbsoluteFill>` stack).

### 3.1 Grain / texture overlay
- Amount: 3–6% for clean styles (SaaS, Apple), 6–10% for editorial/documentary, 10–15% for retro/riso/VHS. Blend: Overlay or Soft Light (fine grain), Multiply (paper textures), Screen (dust/scratches).
- Grain must **change every frame** (or every 2nd for on-2s styles) — a static noise PNG reads as a dirty lens. Use a precomputed 8–12 frame loop of 1920×1080 grain (cycle `frame % 12`) to save render time. Remotion: `noise({amount: .08, seed: frame})` from `@remotion/effects` (v4.0.469+) [V]; or SVG feTurbulence (cost!); or PNG sequence overlay.
- Luminance-weighted grain: mids > highlights > shadows; apply `premultiply: true` option for subtler effect following source brightness [V].
- Add 1–2% noise before gradients to kill banding; export with 10-bit if possible (ProRes 422 HQ/4444), or dither (`ffmpeg -vf format=yuv420p10le,noise=alls=2:allf=t`).

### 3.2 Subtle noise wiggle (organic life)
- Position wiggle 1–3 px @ 0.3–0.6 Hz on backgrounds; rotation ±0.5–1°; scale ±1%. Different seeds per layer. Code: `noise2D('seed', frame/40, 0)*2`. AE: `wiggle(0.4, 2)`.
- Use `loopOut`-friendly wiggles for loops (`wiggle` isn't loopable: use sin sums with integer cycles).

### 3.3 Motion blur
- Shutter angle 180° (0.5 frame) for natural; 270–360° for whips and kinetic type; sub-frame samples 8–16 (Remotion `@remotion/motion-blur`: `<CameraMotionBlur>` / `<Trail>`) — cost multiplies render time by `samples`; use only on fast-moving elements. Skip on twos/stop-motion looks (their strobing is the aesthetic).

### 3.4 Depth & shadows
- Two-layer shadows: ambient (0 0 12px rgba(0,0,0,.12)) + key (0 16px 32px rgba(0,0,0,.18)). Shadow distance proportional to layer height; shadow softens as elevation increases.
- Contact shadows under objects: ellipse, 20–35% opacity, blur 12–24 px, scale with height.
- Atmospheric depth: far layers lower contrast (−10–20%), slightly cooler/lighter, blurred 2–6 px; near layers sharp, bigger parallax.
- Vignette: radial transparent 50% → rgba(0,0,0,.25–.45) at 100%.

### 3.5 Lighting gradients
- Replace flat fills with ±5–8% lightness linear gradients along a single light direction (top-left, 135°); add rim light 2–4 px bright line on edge opposite shadow in dark scenes; soft glow behind hero (radial gradient, screen blend, 20–35%); light sweeps (angled gradient strip moving across surface over 30–60 f).
- Keep gradients within ±10° hue shift (hue-shifted shadows → cooler/violet, highlights → warmer) — the single biggest "painterly" upgrade.

### 3.6 Secondary animation & overlap
- Rule: every primary move gets (a) anticipation 2–4 f (opposite movement 3–6% of travel), (b) follow-through lag 2–4 f per attached part, (c) settle: 1–2 decaying oscillations (amplitude 6% → 2% → 0, period 6–10 f@30).
- Idle life: breathing scale ±1.5%, floating y ±6 px at 0.25 Hz, blink for faces, particles drifting at 0.1–0.3 px/f.
- Offset overlap: children start 3–5 f after the parent's midpoint rather than at its end.

### 3.7 Color script
- Plan per piece a palette per act: 5 hues + 2 neutrals max; assign semantic roles (hero accent, danger, positive, neutral); shift global temperature between acts (cool problem → warm solution); keep the accent area ≤ 10% of frame; check luminance contrast (≥ 4.5:1 text; WCAG).
- Make a 1-row "color script" strip (1 frame per scene, 8 px tall) and review vs. story arc.

### 3.8 Hand-drawn boil (frame jitter)
- Hold the art; re-seed a displacement every 2–3 frames (cycling 3–4 seeds A-B-C-B for natural randomness). Amount: displacement scale 1.5–4 px at 1080p; turbulence baseFrequency 0.015–0.03 (low = wobble, high = jitter). AE: `Turbulent Displace`, Size 12–30, Amount 2–5, Evolution `Math.floor(time*8)*40` (steps at 8 fps). Code: SVG `feTurbulence seed={[3,7,11,7][Math.floor(f/3)%4]}` + `feDisplacementMap scale="3"`.
- Keep text exempt (or tiny boil ≤ 1 px) for legibility.

### 3.9 Camera & transitions
- Virtual camera on everything: even static scenes get 3–6% push over 4–6 s (inOutSine). Never cut between two perfectly static shots without a sound hit.
- Transitions grammar: match cut (same shape/position), wipe via an on-screen object, whip pan with blur, hold-and-cut on beat. Avoid stock transition packs (cross zoom, glitch presets).
- Keep a fixed "transition duration" family: 6 f snap, 12 f standard, 24 f slow.

### 3.10 Audio design layer
- Layers: music, VO, SFX hits (motivated by visuals), ambience/room tone bed (−36 to −30 LUFS), foley textures. Mix targets: −14 LUFS integrated for online, −16 for podcasts, true peak −1 dBTP; VO −3 to −6 dB above music.
- SFX placement: sound leads visual by 1–2 f for impacts (human perception sync), trails for whooshes (starts 3–4 f before movement).

## 4. Studio pipeline: style frame → design board → animation

1. **Brief & boards (day 0–2):** audience, tone words (3), mood board of 20–40 references (including anti-references), constraints (aspect ratios 16:9/9:16/1:1/4:5, runtime, delivery codec).
2. **Script → VO scratch → animatic (storyboard frames timed to scratch audio):** lock timing before design; 1 frame per beat; boards at 960×540.
3. **Style frames (3–5 hero frames at final resolution):** cover wide, close-up, data/type, transition, end card; test across palette + type + texture; designers iterate on hierarchy, then choose ONE; document: palette (hex), type scale, stroke width, corner radius, shadow spec, grain %, easing set, frame rate.
4. **Design board / style bible (1-pager + token JSON):** tokens used by code (`colors`, `radii`, `strokes`, `ease`, `springs`, `durations`).
5. **Motion tests (1 key shot, 3–5 s):** validate timing & texture, approve by director; this is the "look dev" gate. Render at 50% res but show grain at 100% crop.
6. **Production:** asset build (illustration → vector/PNG layers; names, groups, pivot points), animation per scene (precomp/Composition), sound design in parallel.
7. **Comp & polish:** grain, blur, light, color grade, transitions, audio mix.
8. **QA:** frame-by-frame at 25/50/100% zoom; check safe margins, text legibility, banding; device test on phone; export (H.264 CRF 16–18, yuv420p, 1080p/4K, +faststart; ProRes for archive).

**AI-orchestrated version:** director agent writes `style.json` tokens → generates style frames (image model + SVG/HTML renders) → human/self review via screenshots (Remotion `still`) → locks tokens → scene agents write Remotion compositions consuming tokens → render stills at beat midpoints for automated critique vs. checklist → full render → audio mix with ffmpeg.

## 5. Decision matrix

| Content type | Audience | Budget | Recommended style (primary + support) |
|---|---|---|---|
| Science/education explainer, 2–10 min | General/YouTube | High | Flat-vector (2.1) + premium layer; 2.14 for data |
| Science explainer | General | Low | Kurzgesagt-lite in SVG code (2.1 simplified) or Mono-line (2.5) or Whiteboard (2.21 refined) |
| SaaS product explainer | B2B buyers | Medium | Corporate/SaaS (2.2) with real UI + kinetic type (2.3) |
| SaaS ad (social, muted) | B2B/B2C | Low | Kinetic type (2.3) + UI promo (2.17) |
| App launch | Consumers | Medium | UI promo (2.17) + shape-language bg (2.22) |
| Premium hardware | Affluent | High | Apple-style (2.19) |
| Fintech/trust | Mass/B2B | Medium | Swiss (2.13) + Data viz (2.14) + subtle grain |
| Brand identity reveal | All | Low–Med | Logo reveal (2.20); liquid (2.4) for beauty/wellness; geometric for tech |
| Music/youth culture | Gen-Z | Low–Med | Collage (2.9), riso (2.18), VHS/Y2K (2.12), glitch (2.11) |
| Documentary/history | Adults | Medium | 2.5D photo (2.15) + Map (2.16) + typographic captions |
| Geopolitics/news explainer | Adults | Medium | Map (2.16) + Data viz (2.14) + collage accents |
| Kids/family | Children/parents | Medium–High | Paper-craft (2.10), character 2D (2.7), cel (2.8) |
| Narrative/emotional brand film | Broad | High | Cel (2.8) or mixed-media (2.9) |
| Gaming/sports/anime audience | Youth | Medium | Anime FX (2.23), glitch (2.11), kinetic type (2.3) |
| Fashion/arch/art institution | Niche premium | Medium | Swiss/brutalist (2.13) + documentary photo parallax |
| Internal training | Employees | Very low | Whiteboard (2.21) refined or SaaS-style slides (2.2); avoid Corporate Memphis |
| Wellness/meditation | Consumers | Low | Mono-line (2.5) + liquid (2.4) + cozy minimalism (2.24d) |
| Tech infra/architecture | Engineers | Medium | Isometric (2.6) or shape-language (2.22) |
| Social loops/backgrounds | All | Very low | Shape-language loops (2.22) |

**Rules of thumb:** (1) audience sophistication up → restraint & texture up; (2) budget down → choose styles that are *type- or shape-driven* (2.3, 2.13, 2.22, 2.2) because code renders them cleanly; (3) don't pick styles dependent on character acting (2.7, 2.8) or physical lighting (2.10, 2.19) unless you can deliver real animation/3D; (4) humans in frame at low budget → use photo collage/silhouettes rather than generic Memphis figures.

**Effort / cost index (relative; 1 = cheapest):** Kinetic type 2, Shape loops 1, Swiss 2, SaaS 2–3, UI promo 3, Data viz 3, Retro 2–3, Glitch 2, Riso/texture 2, Logo reveal 2–3, Liquid 4, Isometric 4, Collage 4, Documentary parallax 4, Map 4–5, Paper craft 5, Apple-style 5–6, Flat-vector explainer 6, Anime FX 6, Cel 8, Rubber-hose 8.

## 6. Agent instructions (operational rules for Claude Code as director)

**Always:**
1. Before any animation code, write `style.json` containing: style id (from section 2), palette hex (≤7), type families + sizes, stroke widths, corner radii, shadow spec, grain %, frame rate, easing/spring presets, duration family, SFX list. Refuse to proceed with undefined fields.
2. Use Remotion with a single `theme.ts` and a `E`/`SPR` easing module (section 1). Forbid `ease`, `linear` and CSS transitions, `Math.random()`; allow `random(seed)`.
3. Render a **still-contact sheet** (one frame per 0.5 s) and self-critique against the card's "Cheap vs premium tells" before full render. Fix at least: type hierarchy, holds, grain, shadows.
4. Add premium-layer stack (grain loop + vignette + subtle camera push + motion blur where moves are fast) to every composition via a shared `<Finish>` wrapper.
5. Sync to audio: generate or select music; detect beats (librosa / ffmpeg `silencedetect` / Whisper word timings); snap key cuts to beat frames; place SFX with ffmpeg `adelay` at frame/fps seconds minus 0.03 s.
6. For text: use Whisper word-level timestamps → kinetic type / captions; set text in code, never in generated images.
7. For AI assets: (a) generate on flat bg, single subject, consistent style prompt suffix + seed; (b) remove bg (rembg/SAM), vectorise when style is vector; (c) normalise palette by mapping to tokens (quantise to palette via ffmpeg `paletteuse` or Python colour mapping); (d) add shared grain so assets unify; (e) never use AI video for logos/UI/maps/charts/text.
8. For data/maps use real data, d3 in code; cite source on the final frames.
9. Frame-rate discipline: define `fps` per style (24 cinematic, 30 web, 60 UI); for twos use quantised frame `Math.floor(frame/2)*2`.
10. Performance: prebake heavy filters (grain, glow, blur) to PNG/WebM; limit SVG filter use per frame; use `--concurrency` and `OffthreadVideo`; render ProRes 4444 for alpha overlays.

**Never:**
- Default sans fonts at default sizes; centered everything; 100% black/white; rainbow gradients; stock lens flares; same easing for all; all elements animating simultaneously; Corporate Memphis people; AI-rendered text; unmotivated glitch; looping grain that is static.

**Checklist (self-QA; every item must be yes):** hierarchy readable at thumbnail size; hold ≥ read time; one hero per scene; ≤ 5 hues; grain moves; shadows consistent with a single light; overshoot ≤ style limit; audio hit on every major visual hit; safe margins 5%; no banding; first 1 s hooks (movement or contrast within 12 f for social); last frame hold ≥ 1 s.

**Fast path "style by prompt" mapping:** "Kurzgesagt-like" → 2.1 with `deep navy gradient + 3-tone shading + glow + parallax`; "Apple" → 2.19; "Vox map" → 2.16; "Gen-Z collage" → 2.9 + 2.18; "tech explainer" → 2.2 + 2.3; "retro synthwave" → 2.12; "kids" → 2.10.

## 7. Failure-mode summary: why code/AI motion looks cheap, and fixes

| Symptom | Cause | Fix |
|---|---|---|
| "PowerPoint" feel | Slide/fade presets, equal timing | Staggered springs, camera push, overlapping actions, holds |
| Stiff/robotic | No overshoot, perfect symmetry | 4–8% overshoot, anticipation, offset overlap, noise wiggle |
| Over-bouncy 2014 | Overshoot everywhere | Reserve overshoot for hero + playful brands |
| Plastic/AI look | Over-smooth gradients, centered symmetry, oversaturation | Grain, asymmetry, limited palette, imperfection (boil, misregistration) |
| Flat dead | No depth cues | Layered shadows, parallax, atmospheric perspective, light gradient |
| Illegible | Small type, short holds | Min sizes, read-time rule, contrast ≥ 4.5:1, halo text |
| Mixed styles | Assets from many sources | Palette quantisation, shared grain/shadow/stroke, single light |
| Banding | 8-bit gradients | Add 1–2% noise, 10-bit export |
| Muddy motion on fast moves | No blur / wrong shutter | 180° shutter on moves; none on stepped styles |
| Dead audio | No SFX | Sound design layer §3.10 |
| AI video morphing | Diffusion temporal instability | Use AI for stills/plates; animate in code |

## 8. Sources

Verified/fetched or searched this session (limited yield; most numeric specs are [P] practitioner synthesis):
- Remotion noise effect docs (amount/seed/premultiply, v4.0.469+): https://www.remotion.dev/docs/effects/noise
- Remotion noise visualization (noise3D, SVG): https://www.remotion.dev/docs/noise-visualization
- Motionographer, "25 (+1) for 2025" predictions pt 2 (kinetic type, glitch 2.0, physics sims, retro-futurism with film grain): https://motionographer.com/2025/01/02/25-for-2025-the-motionographers-crystal-ball-motion-design-predictions-part-2/
- Designity, 2D Animation Trends 2026 (imperfection, holds, retro grain, hybrid 2D/3D, cel comeback, AI-assisted/human-led): https://designity.com/blog/2d-animation-trends-2026
- Kurzgesagt, "Our video process" (vector + pixel illustration + infographics + 3D): https://kurzgesagt.org/youtube/
- Skillshare, "Motion Graphics with Kurzgesagt – Part 1": https://www.skillshare.com/en/classes/motion-graphics-with-kurzgesagt-part-1/631970755
- Trend roundups (qualitative; low reliability): https://graphicdesignjunction.com/2026/01/video-and-motion-creative-trends-2026/ ; https://www.renderforest.com/blog/design-trends-in-2026 ; https://lummi.ai/blog/animation-trends-2026 ; https://www.tangence.com/blog/?p=1093
- Adobe After Effects Noise & Grain effects: https://helpx.adobe.com/after-effects/using/noise-grain-effects.html

Background knowledge (not re-fetched; consult for deeper study): School of Motion (schoolofmotion.com — easing/graph editor, "Animation Bootcamp"), Motionographer case studies (Buck, Giant Ant, Ordinary Folk, Oddfellows, Gunner, ManvsMachine, Tendril, Vox), Remotion docs (`spring`, `interpolate`, `@remotion/paths`, `@remotion/transitions`, `@remotion/motion-blur`, `@remotion/captions`, `@remotion/lottie`), d3-geo/d3-interpolate (van Wijk smooth zoom), Rive/Lottie docs, Duik/Rubberhose docs, Depth Anything V2, SAM 2, Rhubarb Lip Sync, Disney's 12 principles of animation. These were not individually verified in this session; treat their associated numbers as defaults to be tuned by test renders.

Known gaps / follow-ups: (1) no first-party Kurzgesagt/Buck/Ordinary Folk frame-level timing data was found online; (2) Corporate Memphis "dated" claim is widely discussed in design press but not verified via a fetched source here; (3) no verified reference for AE influence% of specific studio templates; (4) per-style numbers should be calibrated by A/B test renders against reference videos (frame-step analysis with ffmpeg `-vf select` + contact sheets).
