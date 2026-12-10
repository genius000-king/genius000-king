---
name: motion-design-code
description: Code-driven motion graphics and kinetic typography with Remotion (React) — JSON-spec architecture, motion math (easing, springs, stagger, timing), 2D style recipes, the premium finishing stack, Arabic-safe kinetic type, and still-driven QA. Use for shots with method=code: titles, explainers, data/maps, UI promos, captions, lower-thirds, transitions, and as the final compositing layer over AI/Blender plates.
---

# Motion Design in Code (Remotion)

> **Paths:** every path in this skill is relative to the framework root (the folder that holds `AGENTS.md`; this file is at `skills/<name>/SKILL.md` there; if you reached it through a symlink or plugin cache, resolve it with `realpath` first). Project files live in the user's workspace under `projects/<slug>/`.

> Evidence:
> - `research/09-code-driven-video.md`: Remotion 4.0.549, the kit and its gotchas. [V] tags map to E2.
> - `research/05-animation-principles-motion-math.md`: easing and spring math. Spring tables were computed by integration; `tools/motion/motion_math.py` asserts them. [T]
> - `research/04-motion-graphics-2d-styles.md`: 24 style cards and a decision matrix. Mostly E5 or K.
>
> Tested: `tools/remotion-kit` renders. A still at frame 40 was verified with joined RTL Arabic, active-word captions and gradient lighting (2026-12). [T]

## Scope
- IN:
  - spec → composition architecture
  - motion tokens (easing, springs, durations, stagger)
  - kinetic type, including Arabic
  - 2.5D camera, the finishing stack, transitions
  - captions, counters, lower-thirds, data and maps
  - 2D style choice
  - stills/contact-sheet QA
  - render flags
- OUT: palette and type tokens → `color-typography`; puppet-rigged characters → `cartoon-animation`; cut decisions → `editing-assembly`; mix → `sound-design`.

## Inputs → Outputs
- Inputs:
  - `script.yaml` with measured VO durations
  - word timestamps
  - `brand.json` / `style.json`
  - `shots/<id>/shot.json` (method=code)
  - plates from AI or Blender
- Outputs:
  - `public/data/<ep>.json` (the zod-validated spec)
  - components in `src/components/`
  - stills `qc/stills/*.png`
  - `shots/<id>/vNNN/render.mp4`, or ProRes 4444 for alpha overlays

## Procedure
1. **Set up.** Copy or extend `tools/remotion-kit` (all `remotion`/`@remotion/*` packages pinned to one exact version). Run `npx remotion skills add` for the official agent skills. When unsure of an API, fetch `remotion.dev/docs/<topic>.md`; this ecosystem changes weekly. (→ 09§1 r11, §7.2) [E2·V3]
2. **Tokens before scenes.**
   - Write `style.json`: style id, ≤ 5 hues + 2 neutrals, one or two type families, stroke/radius/shadow spec, grain %, fps, easing and spring presets, SFX list.
   - Refuse to proceed while any field is undefined. (→ 04§6 r1)
3. **Spec.** Scenes, VO timings and captions go in JSON, **in seconds**. Convert with `Math.round(sec*fps)` at the edge. `calculateMetadata` derives the duration. Cuts snap to VO word boundaries. (→ 09§1 r4–5)
4. **Build scenes from kit components:** Backdrop, KineticTitle, CameraRig + Layer, CounterNumber, LowerThird, CaptionTrack, MotionBlur, transitions, GrainOverlay, Vignette. A missing component goes into `components/` with props and defaults so it can be reused.
5. **Iterate on stills.** For each scene, render stills at three points: entrance complete, mid-motion, and just before exit. **View them** and critique against the Premium checklist. Do this twice before reporting. (→ 09§7.1)
6. **Motion preview.** Render at `--scale=0.5`, then run `contact_sheet.py` and `qc.py`.
7. **Final render.** Use `--codec=h264 --crf=16 --pixel-format=yuv420p --x264-preset=slow --color-space=bt709`, or `prores` for mastering. Add `--gl=swangle` for no GPU or `angle` with a GPU whenever motion blur, shaders or Three.js are involved. Verify with ffprobe. (→ 09§1 r9)

## Rules (MUST)
- **Determinism.** Every pixel is a pure function of `useCurrentFrame()`. Banned: CSS `transition`/`animation`/`@keyframes`, Tailwind `animate-*`, `Math.random()`, `Date`, `useFrame` (R3F), rAF and timers, and state that accumulates in `useEffect`. Use `random('seed')` and `noise2D`. Remotion renders frames out of order in parallel tabs. (→ 09§1 r3, §7.2) [E2]
- **Media and async.** Load media with Remotion components (`<Img>`, `<Video>`/`<Audio>` from `@remotion/media`). Wrap async fonts, data and GLTF in `delayRender`/`continueRender`. (→ 09§7.2) [E2]
- **interpolate.** Input ranges must be strictly increasing. Always clamp. Measure springs (`measureSpring`); never guess. (→ 05§1 r13) [E2]
- **Transitions shorten the timeline.** Re-check caption and VO alignment after adding them. `TransitionSeries.Transition` and `.Overlay` cannot be adjacent. (→ 09 kit gotcha 5) [T]
- **Motion blur.** `<HtmlInCanvasMotionBlur>` needs WebGL2: use `--gl=swangle` without a GPU. Its canvas is unpositioned, so pass `style={{position:'absolute',left:0,top:0}}`. Don't combine it with `preserve-3d`; use `CameraRig mode='flat'`. (→ 09 kit gotchas 2–4) [T]
- **Fonts.** Google CDN fonts fail in TLS-intercepting sandboxes. Vendor them (`npm run fonts`) and load via `@remotion/fonts` with `staticFile`. (→ 09 kit gotcha 1) [T]
- **Text glow.** Inside an `overflow:hidden` mask, text-shadow clips into rectangles. Put `filter: drop-shadow` on the outer container instead. (→ kit gotcha 6) [T]
- **Arabic.**
  - Animate per word or line, or with a mask/clip reveal, never per letter.
  - `letter-spacing: 0`; set `dir="rtl" lang="ar"` on the container.
  - Entrances come from the right.
  - Verify every Arabic scene with a still. (→ `color-typography`, C-14-003) [T]
- **No linear easing on anything visible.** Linear is allowed only for opacity cross-fades, rotation loops, tickers, grain and glitch. (→ 05§1 r1, 04§1 r2) [E4]
- **Spring overshoot is exact.** %OS = exp(−ζπ/√(1−ζ²)) with ζ = c/(2√(km)). Remotion's default spring (m 1, c 10, k 100) gives ζ 0.5, 16.3 % overshoot, 1 % settle in 0.92 s = 28 frames @30. (→ C-05, motion_math self-test) [T]
- **Beat sync.** `beatFrame(n) = round(n·fps·60/BPM)`, computed from the start and never accumulated. The *arrival or impact* lands on the beat, so start the move `attack` frames earlier. (→ 05§5.5) [T arithmetic]
- **Identity comes from the theme, not the kit.** Components read colour ROLES from `useTheme()` (`src/lib/theme.tsx`): bg, surface, ink, mute, primary, secondary, accent, highlight, plus fonts, grade, glow, accent gradient and light leaks. Set `spec.theme = {preset, color?, font?, grade?}` from the G2 decision. Never hard-code a hex in a component. With no theme the kit falls back to `draft` (grey), on purpose. Presets: `filmlab`, `editorial`, `timeline` (from the POC style frames), `neon` (the old default, kept only for old specs). [T]
- **Colour is not identity.** A theme recolours the kit's scene vocabulary (glass cards, parallax mountains, gradient blobs); it does not change it. For a flat or editorial identity, write scenes in that vocabulary instead of recolouring the neon ones. (T: theme canaries, `editorial` on the parallax scene read wrong.)
- **Captions page by sentence.** `paginateCaptions` never lets a page span a sentence end (. ! ? ؟ … ؛) or a pause ≥ 350 ms, and merges a one-word last page into the page before it. [T]
- **Text in code.** Never put text, charts, maps or UI into AI-generated images or video. Build them in code with real data, and cite the source on the frame. (→ 04§1 r12, §6 r8)

## Motion tokens (Defaults; → 05§14, 04§1)
| Want | Easing (cubic-bezier) |
|---|---|
| Hero "whoosh and land" | outExpo (0.16, 1, 0.3, 1) |
| Crisp UI entrance | outQuint (0.22, 1, 0.36, 1) |
| Neutral | outCubic (0.33, 1, 0.68, 1) |
| A→B reposition / camera | inOutCubic (0.65, 0, 0.35, 1) |
| Elegant slow camera | inOutQuad (0.45, 0, 0.55, 1) / inOutSine |
| Dramatic reveal or wipe | inOutExpo (0.87, 0, 0.13, 1) / inOutQuint (0.83, 0, 0.17, 1) |
| Exit | inCubic (0.32, 0, 0.67, 0) |
| Playful pop | outBack (0.34, 1.56, 0.64, 1) or a spring with ζ 0.4–0.5 |

| Spring | k, c, m | ζ | Overshoot | Settle |
|---|---|---|---|---|
| Crisp, no overshoot | 300, 35, 1 | 1.01 | 0 | ~0.3 s |
| UI snappy | 200, 20, 1 | 0.71 | 4 % | 0.46–0.50 s |
| Default pop | 100, 10, 1 | 0.5 | 16 % | 0.88–0.92 s |
| Playful | 100, 8, 1 | 0.4 | 25 % | 1.1 s |
| Heavy | 80, 15, 2 | 0.59 | 10 % | 1.0–1.4 s |
| Gentle | 120, 14, 1 | 0.64 | 7 % | 0.6–0.8 s |
| Remotion smooth | `{damping: 200}` | ≫ 1 | 0 | ~35 frames @30 |

Overshoot by ζ: 0.2 → 52.7 %, 0.3 → 37.2 %, 0.4 → 25.4 %, 0.5 → 16.3 %, 0.6 → 9.5 %, 0.7 → 4.6 %, 0.8 → 1.5 %, 0.9 → 0.15 %. [T]

| Element | ms | Frames @30 |
|---|---|---|
| Micro feedback | 80–150 | 3–5 |
| Small element in / out | 250–400 / 150–250 | 8–12 / 5–8 |
| Panel in | 350–500 | 11–15 |
| Hero title reveal | 600–1000 | 18–30 |
| Emphasis pop (1 → 1.08 → 1) | 250–400 | 8–12 |
| Line draw | 400–800 | 12–24 |
| Counter roll-up | 800–1500 | 24–45 |
| Scene transition | 400–800 | 12–24 |
| Camera push-in | 3–8 s at 0.5–1.5 %/s scale, exponential `s0·(s1/s0)^(t/T)` | 90–240 |

- **Exits** last 60–75 % of the matching entrance.
- **Stagger:**
  - Per word: 60–120 ms (2–4 frames @30). Per char (Latin only): 20–40 ms. Per line: 100–200 ms.
  - Total cascade ≤ 700 ms. Lead with the most important element. Each item's duration ≥ 3× its delay.
- **Mask-reveal type** (the premium default): 500–700 ms, outQuint, 60–100 ms stagger.
- **Text hold** starts after the last word arrives: `0.5 + words/3` s (+20 % for numbers or jargon); a single slam word 0.8–1.2 s.
- **Anticipation and overshoot:**
  - Anticipation: 3–6 frames @24, moving back 8–20 % of the main travel.
  - Overshoot: 4–15 % for UI, 15–30 % for playful.
  - Settle ≈ 2–3× the attack.
  - Only one bouncy hero per beat; everything else ζ ≥ 0.8.
- **Squash and stretch** preserve volume: sx = 1/sy. Subtle range 0.92–1.08, playful 0.7–1.35.
- **Organic noise:**
  - Handheld: 0.4–1.5 Hz, 1–4 px, 0.1–0.4° roll at 1080p.
  - Dominant frequencies above 6 Hz read as jitter, except an intentional 8–12 Hz stepped boil.
- **Motion blur** on anything moving more than 1.5 % of frame width per frame, at 180° shutter (8–10 samples). Never on stepped or on-twos styles.

## Premium finishing stack (mandatory wrapper; → 09§1 r7, 04§1 r6)
- Animated grain with opacity ≤ 0.1, its seed set to `frame % cycle`.
- A vignette.
- A gradient or noise backdrop with slow drift instead of a flat fill.
- Motion blur on fast moves.
- Layered shadows (2–3 falloffs) from one light direction.
- A "moving hold" of 1–3 % scale drift on every static shot.
- One signature detail per scene.
- SFX on every hard stop, 0–2 frames before or on the impact.

## Decision rules: content → 2D style (→ 04§5)
| Content | Style |
|---|---|
| Science explainer | flat vector with 3-tone shading, glow and parallax (Kurzgesagt-like); on a low budget, mono-line or refined whiteboard |
| SaaS explainer / ad | corporate-SaaS with real UI + kinetic type; muted social ads: kinetic type + UI promo |
| Premium hardware | Apple-style (high effort) |
| Fintech/trust | Swiss + data viz + subtle grain |
| Documentary/history | 2.5D photo parallax + maps + typographic captions |
| Geopolitics/news | map + data viz + collage accents |
| Youth/music | collage, riso, Y2K/VHS, glitch |
| Kids | paper-craft, 2D character (→ `cartoon-animation`) |
| Training (low budget) | refined whiteboard or SaaS slides; **no Corporate Memphis** |

- When budget goes down, pick type- or shape-driven styles; code renders them cleanly.
- When audience sophistication goes up, increase restraint and texture.
- Avoid styles that depend on character acting or physical lighting unless the pipeline can deliver them.
- Commit to one style per piece. The only allowed hybrids are 2D over photo, 2D with grain or halftone, and vector with 3D lighting.

## Quality gate (Premium checklist; every item yes; → 09§7.3, 04§6)
- [ ] A focal point and 3 levels of type hierarchy, not centred by default, inside the safe zones.
- [ ] Background has gradient, noise or light; grain moves; vignette present.
- [ ] Depth from parallax, push or DOF; no frozen frame longer than 0.4 s.
- [ ] Easing is named, never linear; exits faster than entrances; stagger present; one hero motion per beat.
- [ ] Motion blur on fast moves; shadows consistent with one light.
- [ ] Assets unified (palette quantised, shared grain); no emoji or clip-art.
- [ ] Captions word-level, ≤ 5 words, legible, in the safe zone; Arabic still checked.
- [ ] Cuts and hits land on VO or beat boundaries.
- [ ] The contact sheet reads as one system.
- [ ] `qc.py` passes; ffprobe shows bt709, yuv420p, the right fps.

## Failure modes → fixes (→ 04§7, 09§4)
| Symptom | Cause | Fix |
|---|---|---|
| PowerPoint feel | fade presets, equal timing | staggered springs, camera push, overlapping action, holds |
| Stiff or robotic | no overshoot, perfect symmetry | 4–8 % overshoot, anticipation, offsets, noise wiggle |
| 2014 bounce | overshoot everywhere | overshoot only on the hero |
| Plastic AI look | smooth gradients, centred, oversaturated | grain, asymmetry, limited palette, imperfection |
| Flicker between renders | Math.random or CSS animation | seeded random, frame-pure code |
| Blank or fallback font frames | font not loaded | vendored fonts + delayRender |
| Motion blur "disappears" | unpositioned canvas | absolute-position style prop |
| Banding | 8-bit gradients | 1–2 % noise; 10-bit export for the master |
| Arabic letters disconnected | per-letter spans | word or mask reveal |

## Tools & commands
- **Kit** (`cd tools/remotion-kit`):
  - `npm install && npm run fonts`
  - `npx remotion still src/index.ts Demo16x9 out/f.png --frame=40` [T]
  - `npx remotion render src/index.ts Demo16x9|Demo9x16 out.mp4`
- **Motion math:** `python3 tools/motion/motion_math.py` (self-test) [T]. The module provides `design_spring(settle_ms, overshoot_pct)` → (k, c, m), spring analysis, bezier evaluation and `stagger()`.
- **Tokens for code:** `tools/motion/motion-tokens.ts` (+ `.test.mjs`). For Blender F-curves: `tools/motion/bezier_to_blender.py`.
- **Captions from VO:** `npx remotion whisper transcribe` (4.0.546+, check `--help` for argument order).

## References
- research/09 §1 rules, §3 architecture, §4 the premium gap (the cheap-tell → fix catalogue), §5 component library, §6 AI assets / Manim / rendering, §7 agent rules and pitfalls.
- research/05 §2 the 12 principles with numbers, §3 easing math, §4 springs, §5 timing tables, §6 stagger, §7 organic motion, §8 blur, §14 quick reference, §15 checklists.
- research/04 §1 rules, §2 the 24 style cards, §3 premium layer, §5 decision matrix, §7 failure modes.
- tools/remotion-kit/README.md (component cheat-sheet and the tested gotchas).
