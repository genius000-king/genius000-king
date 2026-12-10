# 09 - Code-Driven Video Production at Premium Quality

Status: research, December 2026. Scope: how an AI-orchestrated studio (Claude Code as director, writing code) produces motion graphics that look like studio work instead of "PowerPoint with easing".

Verification legend: **[V]** = verified this session against current official docs (remotion.dev, GitHub releases). **[K]** = from established knowledge of the stack, stable for years, but re-check with `/remotion-docs` before relying on exact prop names. Remotion current version at time of writing: **v4.0.549 (released 7 Dec 2026)**. Everything below assumes the 4.0.5xx line.

---

## 1. TL;DR - Operating rules

1. **Default tool: Remotion (React, 4.0.5xx).** Deterministic frame-as-pure-function-of-`useCurrentFrame()`, huge ecosystem, official agent skills, Lambda, captions, transitions, Three.js, Lottie, Rive, Skia. Alternatives only for niches: Manim for math, Motion Canvas for generator-style hand-authored explainers, Blender for true 3D/PBR, After Effects only if a human motion designer hands you a template.
2. **Premium = lighting + camera + texture + choreography + type + sound.** Not "more animation". The #1 cheap tell is flat uniform fills moving with linear/default easing, everything at once, centered, silent. Fix each one explicitly (Section 4).
3. **Every pixel is a function of frame number.** No CSS transitions/animations, no `Math.random()` (use `random('seed')` from remotion), no `Date.now()`, no `useEffect`-driven state for visuals, no `requestAnimationFrame`, no `useFrame()` in R3F. Violations produce flicker/non-reproducible renders because Remotion renders frames in parallel tabs.
4. **Spec-driven architecture.** One JSON "shot spec" (scenes, VO timings, captions, assets, style tokens) -> `calculateMetadata` -> compositions. The agent edits JSON + a small number of components, never hand-timing frames inline.
5. **Time in seconds, not frames, in the spec.** Convert with `Math.round(sec * fps)` at the edge. Snap all cuts to VO word boundaries.
6. **Easing discipline:** use `Easing.bezier(0.16,1,0.3,1)` (expo-out-ish) for entrances, `spring({config:{damping:200}})` for smooth no-bounce, a bounce only deliberately. Never `interpolate` with no easing for anything visible. Stagger everything 2-6 frames. One "hero" motion per beat.
7. **Always add the finishing stack** (cheap, huge payoff): subtle grain overlay (animated per-frame seed), vignette, soft gradient background with slow noise drift, motion blur on fast moves (`<HtmlInCanvasMotionBlur>` in 4.0.529+, or per-element trails), drop shadows with 2-3 layered falloff, a "moving hold" (1-3% scale drift) on every static shot.
8. **Sound design is half the perceived quality.** Whoosh on each transition, soft impact on titles, riser before reveals, room tone under VO, music ducking. Frame-lock SFX to animation events from the same spec.
9. **Render with: `--codec=h264 --crf=16 --pixel-format=yuv420p --x264-preset=slow`** for finals (or `prores` for mastering), `--gl=angle` whenever Three.js/shaders/HtmlInCanvas are involved, concurrency ~ physical cores/2 with heavy scenes. Always check frames with `npx remotion still` + ffmpeg contact sheets before full render.
10. **License:** Free for individuals and companies up to 3 people; above that Company License ($25/seat/mo Creators or $0.01/render Automators, $100/mo min); Enterprise from $500/mo. [V] Since v4.0.548 *still* renders are included in the Company License. [V]
11. **Install the official skills in every project:** `npx remotion skills add` (or `npx create-video@latest --skills`). [V] Tell the agent to run `/remotion-docs` before touching APIs it is unsure about.
12. **Agent loop:** write spec -> scaffold -> render 6-10 stills at key frames -> look at them (agent reads PNG) -> fix -> low-res preview render (`--scale=0.5`) -> final. Never first-render a 60 s 4K video blind.

---

## 2. Tool comparison

### 2.1 Matrix

| Tool | Paradigm | Determinism | Audio | Render speed | License | Best for | Weak at |
|---|---|---|---|---|---|---|---|
| **Remotion 4.0.5xx** | React; frame = f(props, frame); headless Chrome screenshots + ffmpeg (also client-side `@remotion/web-renderer`) | High (if rules in 3.x followed) | Native `<Audio>`/`<Video>` from `@remotion/media`, volume curves, trim, playbackRate, mixed by ffmpeg | Medium: ~0.1-1 s/frame at 1080p; scales via Lambda/Cloud Run/Vercel | Source-available: free <=3 people, otherwise per-seat/per-render [V] | Any marketing/social/explainer/data video, templates driven by JSON, captions, programmatic personalization | Photoreal 3D, GPU-heavy shaders at 4K (works, but via ANGLE/SwiftShader), exact math typography (use Manim) |
| **Motion Canvas** | TypeScript generators (`yield*`), Canvas2D scene graph, editor UI w/ timeline | High | Audio sync in editor, limited mixing; export audio is basic | Fast preview; render via editor/Puppeteer | MIT | Hand-authored explainers with precise timing, "3b1b-like" in the browser | No server-side first-class render API (Revideo forked for that), smaller ecosystem, fewer built-in video elements |
| **Revideo** | Fork of Motion Canvas w/ headless rendering API (`renderVideo`), parallel workers, audio, Lambda-like | High | Better than MC (headless audio mixing) | Good, parallelised | MIT | Programmatic variants of MC-style animations | Maintenance momentum uncertain in 2026 (one blog claims it folded into a commercial product; unverified). Treat as risky dependency |
| **Manim (3b1b `manimgl` / ManimCommunity `manim`)** | Python scene classes, `self.play(Create(...))`, Cairo/OpenGL render, LaTeX | High | None built in (add with ffmpeg / `manim-voiceover`) | Slow with LaTeX/Cairo; OpenGL faster | MIT | Math/physics/CS visualization, equations morphing, graphs, 3D surfaces | Branding, photos, UI-style motion design, captions |
| **HTML + GSAP + Puppeteer/Playwright capture** | Any web page; seek GSAP timeline (`tl.time(t)`, paused), screenshot each frame, ffmpeg | Good if you seek, not play; fonts/video need care | You mix audio yourself with ffmpeg | Slow-ish (screenshot per frame); you build the parallelism | GSAP is free incl. plugins now (SplitText, MorphSVG, DrawSVG, ScrollTrigger...) [K]; no Remotion license issue | When a designer already has a GSAP/CSS/WebGL page; you want SplitText/MorphSVG quality | You re-implement everything Remotion gives (parallel render, audio, timeline, studio) |
| **After Effects (ExtendScript / expressions / Lottie export)** | Layer-based GUI; scripting for batch | Perfect | Yes | Slow (aerender), needs license + GUI machine | Adobe subscription | Hand-crafted hero pieces, templates humans polish; Bodymovin -> Lottie | Not agent-native, Windows/mac only, brittle scripting |
| **Blender (Python, Cycles/EEVEE)** | 3D DCC, headless `blender -b -P script.py` | High (fixed seeds) | Limited VSE | EEVEE fast; Cycles slow w/o GPU | GPL | Real 3D, PBR product shots, fluids, volumetrics, then composite as video plate | Typography/UI motion; slow iteration; heavy |
| **Theatre.js** | Animation timeline library for Three/DOM, with visual editor | Good (sequence position) | None | n/a (pair w/ capture) | Apache-2 / AGPL studio | Human-in-the-loop tweaking of R3F scenes | Not a renderer |
| **PixiJS / p5.js / raw shaders + capture** | Immediate-mode drawing; seed frames | You must enforce | None | GPU fast | MIT | Generative backgrounds, particle fields | Need own capture + mux; embed into Remotion instead via `<Canvas>`/HtmlInCanvas |

### 2.2 Notes that matter for an agent studio

- **Remotion is the only option where an LLM has (a) massive training-data coverage, (b) official skills (`remotion-dev/skills`), (c) a docs MCP/`/remotion-docs`, (d) Studio with inspector, (e) one-command cloud scale-out.** Motion Canvas/Revideo are plausible but have far less training data -> more hallucinated APIs.
- **Hybrid is the winning pattern:** Remotion is the compositor/timeline. Feed it plates from other tools: Manim output (transparent `.mov`/`.webm` with alpha via `--transparent`) for equations; Blender renders (PNG sequence / ProRes 4444) for hero 3D; AI video model clips as backgrounds; Lottie/Rive for icon-level animations. Remotion adds type, captions, grading, grain, audio.
- **GSAP capture** is a valid second pipeline when you want GSAP's SplitText/MorphSVG/DrawSVG. But you can use GSAP *inside* Remotion by building a paused timeline and calling `tl.time(frame / fps)` in render (no autoplay) - it is deterministic. Prefer Remotion-native `interpolate`/`spring` unless you need SplitText/MorphSVG.
- **After Effects** is only worth it for pre-made Lottie (`@remotion/lottie`) from LottieFiles/AE community. Lottie supports a subset of AE (no heavy effects/expressions).
- **Blender** if the brief requires physically believable 3D (glass, product turntables, fluid). Remotion + R3F with HDRI and `MeshPhysicalMaterial` covers 80% at far lower cost.

### 2.3 Remotion licensing detail [V]

- **Free license:** individuals and companies up to 3 people; all features, unlimited commercial use.
- **Company license:** needed otherwise. *Remotion for Automators* = $0.01/render in 1,000-render increments ($10), $100/month minimum (batch/automated products). *Remotion for Creators* = $25/month/seat (manual motion-design work). Automation developers do not need Creators seats. Still renders count under the Company License since 4.0.548.
- **Enterprise:** from $500/month (private support, consulting, custom terms).
- Check `/remotion-license` skill or https://www.remotion.dev/license quiz for edge cases. The owner (solo developer) is in the free tier; revisit if a client agency with >3 staff uses the studio.

### 2.4 Recommendation

Primary: **Remotion + R3F/Three + Lottie/Rive + captions pipeline**, JSON-spec driven, with official skills installed. Secondary: **Manim** (math plates), **Blender** (3D plates, optional), AI video/image generators for plates and assets. Skip Revideo; keep Motion Canvas only if the owner personally likes generator-style authoring.

---

## 3. Remotion architecture for a JSON-driven multi-scene video

### 3.1 Project layout

```
video-studio/
  package.json
  remotion.config.ts
  public/
    audio/vo.wav  sfx/*.wav  music/bed.mp3
    img/  video/  fonts/
  specs/
    episode-001.json          # the shot spec (single source of truth)
  src/
    Root.tsx                  # <Composition> registry + calculateMetadata
    schema.ts                 # zod schema for the spec
    theme.ts                  # design tokens (colors, type scale, easings)
    lib/
      timing.ts               # sec->frames, stagger helpers
      easing.ts               # named curves
      random.ts               # seeded helpers
    components/               # premium component library (Section 5)
    scenes/                   # SceneHero, SceneQuote, SceneChart, SceneMap...
    Episode.tsx               # maps spec -> TransitionSeries/Series
  scripts/
    transcribe.ts             # VO -> Caption[] json
    render.ts                 # renderMedia wrapper
    contact-sheet.sh          # QA
```

### 3.2 The shot spec (JSON + zod)

```ts
// src/schema.ts
import {z} from 'zod';

export const Word = z.object({text: z.string(), startMs: z.number(), endMs: z.number()});

export const Scene = z.object({
  id: z.string(),
  type: z.enum(['hero', 'quote', 'chart', 'map', 'photo', 'plate', 'outro']),
  start: z.number(),            // seconds, aligned to VO word boundary
  end: z.number(),
  text: z.string().optional(),
  highlight: z.array(z.string()).default([]),
  assets: z.record(z.string()).default({}),
  camera: z.object({
    from: z.object({x: z.number(), y: z.number(), z: z.number()}).default({x: 0, y: 0, z: 1}),
    to: z.object({x: z.number(), y: z.number(), z: z.number()}).default({x: 0, y: 0, z: 1.06}),
  }).optional(),
  transitionOut: z.enum(['cut', 'wipe', 'slide', 'lightleak', 'glitch', 'zoom']).default('cut'),
  sfx: z.array(z.object({at: z.number(), file: z.string(), volume: z.number().default(0.6)})).default([]),
});

export const Spec = z.object({
  fps: z.number().default(30),
  width: z.number().default(1080),
  height: z.number().default(1920),
  voice: z.string(),            // staticFile path
  captionsJson: z.string(),     // path to Caption[] JSON
  music: z.string().optional(),
  rtl: z.boolean().default(false),
  scenes: z.array(Scene),
});
export type SpecT = z.infer<typeof Spec>;
```

### 3.3 Root.tsx with `calculateMetadata` [V]

`calculateMetadata` runs once before render, may be async, can return `props`, `durationInFrames`, `width`, `height`, `fps`, and per-composition `defaultCodec`, `defaultOutName`, `defaultPixelFormat`, etc.

```tsx
// src/Root.tsx
import {Composition, staticFile, CalculateMetadataFunction} from 'remotion';
import {Episode} from './Episode';
import {Spec, SpecT} from './schema';

type Props = {specPath: string; spec?: SpecT};

const calc: CalculateMetadataFunction<Props> = async ({props, abortSignal}) => {
  const res = await fetch(staticFile(props.specPath), {signal: abortSignal});
  const spec = Spec.parse(await res.json());
  const last = Math.max(...spec.scenes.map((s) => s.end));
  return {
    fps: spec.fps,
    width: spec.width,
    height: spec.height,
    durationInFrames: Math.ceil(last * spec.fps) + spec.fps, // 1s tail
    props: {...props, spec},
    defaultCodec: 'h264',
    defaultOutName: `episode-${spec.width}x${spec.height}`,
  };
};

export const RemotionRoot = () => (
  <Composition
    id="Episode"
    component={Episode}
    width={1080} height={1920} fps={30} durationInFrames={300}
    defaultProps={{specPath: 'specs/episode-001.json'} as Props}
    calculateMetadata={calc}
  />
);
```

Put the spec JSON under `public/` so `staticFile` works in Studio and in bundles. Alternative: pass spec via `--props=./specs/ep.json` (CLI accepts a path or inline JSON). For Lambda pass `inputProps`.

To derive duration from the audio itself: `import {getAudioDurationInSeconds} from '@remotion/media-utils'` (or Mediabunny via `@remotion/media`'s helpers) inside `calculateMetadata`. [K]

### 3.4 Scene sequencing: Sequence vs Series vs TransitionSeries

- `<Sequence from={f} durationInFrames={d}>`: absolutely placed; inside, `useCurrentFrame()` is *relative* to the sequence start. Use `layout="none"` inside R3F or when you do not want the wrapper `<div>`.
- `<Series>`: back-to-back, no overlap, durations only.
- `<TransitionSeries>` [V]: scenes + transitions. A transition overlaps neighbours, so total = sum(scenes) - sum(transitions). Rules: transition cannot exceed adjacent sequence length; two transitions cannot be adjacent; at least one sequence next to each transition. `<TransitionSeries.Overlay>` renders children centered on a cut without shortening the timeline (ideal for **light leaks, flashes, glitch hits** - children animate on their own since they get no progress). `motionBlur` prop on `Transition` exists since 4.0.545 (default 180 deg/16 samples; needs an HTML-in-canvas presentation). `trimBefore` on `TransitionSeries.Sequence` since 4.0.497.

Spec-driven example. Keep the *VO timeline absolute* and compensate transition overlap, otherwise captions and VO drift against scenes:

```tsx
// src/Episode.tsx
import {AbsoluteFill, Audio, Sequence, staticFile, useVideoConfig} from 'remotion';
import {TransitionSeries, linearTiming, springTiming} from '@remotion/transitions';
import {fade} from '@remotion/transitions/fade';
import {slide} from '@remotion/transitions/slide';
import {wipe} from '@remotion/transitions/wipe';
import {SpecT} from './schema';
import {SceneRouter} from './scenes/SceneRouter';
import {CaptionTrack} from './components/CaptionTrack';
import {Grain} from './components/GrainOverlay';
import {Vignette} from './components/Vignette';

const TR = 10; // transition frames (~0.33s @30)

const presentationFor = (t: string) => {
  switch (t) {
    case 'wipe': return wipe({direction: 'from-left'});
    case 'slide': return slide({direction: 'from-right'});
    default: return fade();
  }
};

export const Episode: React.FC<{spec: SpecT}> = ({spec}) => {
  const {fps} = useVideoConfig();
  const els: React.ReactNode[] = [];
  spec.scenes.forEach((s, i) => {
    const next = spec.scenes[i + 1];
    const hasTr = next && s.transitionOut !== 'cut';
    // extend scene by TR so that the *cut point* stays on the VO boundary:
    // incoming scene starts TR earlier (overlap), outgoing runs TR longer.
    const dur = Math.round((s.end - s.start) * fps) + (hasTr ? TR : 0);
    els.push(
      <TransitionSeries.Sequence key={s.id} durationInFrames={dur}>
        <SceneRouter scene={s} spec={spec} />
      </TransitionSeries.Sequence>,
    );
    if (hasTr) {
      els.push(
        <TransitionSeries.Transition
          key={s.id + '-t'}
          presentation={presentationFor(s.transitionOut)}
          timing={springTiming({config: {damping: 200}, durationInFrames: TR})}
        />,
      );
    }
  });

  return (
    <AbsoluteFill style={{background: '#0b0b10'}}>
      <TransitionSeries>{els}</TransitionSeries>
      <CaptionTrack src={spec.captionsJson} rtl={spec.rtl} />
      <Vignette />
      <Grain />
      <Audio src={staticFile(spec.voice)} />
      {spec.music && <Audio src={staticFile(spec.music)} volume={0.12} loop />}
      {spec.scenes.flatMap((s) =>
        s.sfx.map((x, k) => (
          <Sequence key={s.id + k} from={Math.round((s.start + x.at) * fps)}>
            <Audio src={staticFile(x.file)} volume={x.volume} />
          </Sequence>
        )),
      )}
    </AbsoluteFill>
  );
};
```

Caveat: with N transitions of TR frames, every scene after the first shifts `-TR` relative to a naive sum; the "extend each scene by TR" trick above restores alignment because each scene (except those followed by a cut) is lengthened by exactly what the following transition consumes. Verify by rendering a still at a known VO word time and checking that the right scene is up. Write a unit test: `assert(sceneStartFrame(i) === round(scene.start*fps))`.

### 3.5 Frame-accurate audio sync and VO timestamps

1. Produce VO (TTS or human) as 48 kHz WAV.
2. Get **word-level timestamps**: `npx remotion whisper transcribe` (4.0.546+, local WebGPU Whisper, writes `Caption[]` JSON) [V], or `@remotion/install-whisper-cpp` (`transcribe({tokenLevelTimestamps:true})` -> `toCaptions`) [K], or from the TTS provider (ElevenLabs returns character/word alignment; Azure returns word boundaries) - provider alignment is exact for TTS and beats re-transcription.
3. The `Caption` type: `{text, startMs, endMs, timestampMs, confidence}`. [K]
4. Build the scene spec boundaries from those timestamps: a scene begins at the `startMs` of its first word minus ~2-4 frames (visuals lead audio slightly - cuts on the beat just *before* the word feels tight; cutting exactly on/after feels late).
5. Never rely on `<Audio>` start offset rounding. Frame = `Math.round(ms/1000*fps)`. At 30 fps 1 frame = 33 ms - fine for VO; for SFX hits on animation events compute from the same frame constants used by the animation.
6. Sample rate: Remotion outputs 48000 Hz audio by default [V]; keep all assets at 48 kHz to avoid resampling artifacts.
7. Ducking: compute volume as function of frame: `volume={(f) => isVoiceActive(f) ? 0.08 : 0.22}` with smoothed transitions (`interpolate` over 6 frames around VO activity windows from caption data). `<Audio volume>` accepts a function of the frame. [K]
8. Visual beat sync from music: precompute beat times with `librosa`/`aubio` offline into the spec (`beats: number[]`), then fire accents on those frames. For on-the-fly spectrum analysis use `useWindowedAudioData` + `visualizeAudio` from `@remotion/media-utils` (deterministic per frame). [K]

### 3.6 Captions: word-level, TikTok-style

`@remotion/captions` gives `Caption`, `createTikTokStyleCaptions({captions, combineTokensWithinMilliseconds})` which groups tokens into "pages" each with `tokens[]` having `fromMs/toMs`. [K; docs verified at high level: captions processed in TypeScript via the `Caption` type, styled with HTML/CSS, with SRT/VTT import and export] [V]

```tsx
// src/components/CaptionTrack.tsx
import {useEffect, useMemo, useState} from 'react';
import {AbsoluteFill, Sequence, useCurrentFrame, useVideoConfig, staticFile,
        delayRender, continueRender, spring, interpolate} from 'remotion';
import {createTikTokStyleCaptions, Caption} from '@remotion/captions';
import {loadFont} from '@remotion/google-fonts/Inter';

const {fontFamily} = loadFont('normal', {weights: ['800'], subsets: ['latin']});

export const CaptionTrack: React.FC<{src: string; rtl?: boolean}> = ({src, rtl}) => {
  const [captions, setCaptions] = useState<Caption[] | null>(null);
  const [handle] = useState(() => delayRender('captions'));
  useEffect(() => {            // data-fetch only; allowed: it does not drive animation
    fetch(staticFile(src)).then((r) => r.json()).then((c) => {
      setCaptions(c); continueRender(handle);
    });
  }, [src, handle]);

  const {pages} = useMemo(
    () => createTikTokStyleCaptions({
      captions: captions ?? [],
      combineTokensWithinMilliseconds: 1200,  // bigger => longer pages
    }),
    [captions],
  );
  const {fps} = useVideoConfig();
  if (!captions) return null;

  return (
    <>
      {pages.map((page, i) => {
        const next = pages[i + 1] ?? null;
        const from = Math.round(page.startMs / 1000 * fps);
        const endMs = next ? Math.min(next.startMs, page.startMs + page.durationMs) : page.startMs + page.durationMs;
        const dur = Math.max(1, Math.round((endMs - page.startMs) / 1000 * fps));
        return (
          <Sequence key={i} from={from} durationInFrames={dur} layout="none">
            <CaptionPage page={page} rtl={rtl} />
          </Sequence>
        );
      })}
    </>
  );
};

const CaptionPage: React.FC<{page: any; rtl?: boolean}> = ({page, rtl}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const nowMs = page.startMs + (frame / fps) * 1000;
  const pop = spring({frame, fps, config: {damping: 14, stiffness: 220, mass: 0.6}});
  return (
    <AbsoluteFill style={{justifyContent: 'flex-end', alignItems: 'center', paddingBottom: 380}}>
      <div style={{
        direction: rtl ? 'rtl' : 'ltr',
        transform: `scale(${interpolate(pop, [0, 1], [0.9, 1])})`,
        opacity: interpolate(frame, [0, 3], [0, 1], {extrapolateRight: 'clamp'}),
        fontFamily, fontWeight: 800, fontSize: 84, lineHeight: 1.15, textAlign: 'center',
        maxWidth: 900, textShadow: '0 4px 24px rgba(0,0,0,.55), 0 1px 2px rgba(0,0,0,.8)',
        whiteSpace: 'pre-wrap',
      }}>
        {page.tokens.map((t: any) => {
          const active = t.fromMs <= nowMs && t.toMs > nowMs;
          return (
            <span key={t.fromMs} style={{
              color: active ? '#FFE14D' : '#fff',
              transform: active ? 'translateY(-4px)' : 'none',
              display: 'inline-block',
            }}>{t.text}</span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
```

TikTok-style quality notes: (a) highlight the *spoken* word with a color + slight scale pop, not a hard flash; (b) max ~3-5 words per page, 2 lines max; (c) safe zone: keep captions out of the bottom ~20% and right ~12% of 9:16 (platform UI); (d) stroke via `-webkit-text-stroke` with `paint-order: stroke fill` or layered text-shadows for legibility; (e) never animate by CSS transitions.

### 3.7 Fonts

- Use `@remotion/google-fonts/<Name>` `loadFont()` (blocks render via delayRender until loaded) or `@remotion/fonts` `loadFont({family, url: staticFile('fonts/X.woff2')})` for local/licensed fonts. [K] Always load *weights actually used* and limit subsets, otherwise Studio load is slow. Await/`waitUntilDone()` where needed.
- **Premium type tells:** pair a distinctive display face (e.g., Satoshi/General Sans via Fontshare, Fraunces, Instrument Serif, Space Grotesk, Clash Display) with a neutral text face (Inter/Geist); use a modular scale (1.25-1.333), tight tracking on display (`letter-spacing:-0.02em` to `-0.04em`), loose tracking on all-caps labels (`+0.08em`), `font-feature-settings: 'ss01','tnum'` for numbers, `text-wrap: balance`.
- **Arabic / RTL caveats (Chrome/HarfBuzz):**
  - Chrome shapes Arabic correctly (joining, ligatures, mark positioning) *if the font has the needed OpenType tables* and the text is passed as a single run. Good fonts: **Cairo, Tajawal, IBM Plex Sans Arabic, Noto Kufi/Naskh Arabic, Readex Pro, El Messiri, Amiri (classical), Almarai, Rubik (Arabic subset)** - all on Google Fonts with `subsets: ['arabic']`.
  - **Never split Arabic into per-letter spans** for glyph animation: it destroys joining (letters render isolated). Animate **per word** (or per line). To animate per glyph visually, use mask/clip reveals on the whole shaped run instead.
  - **Never apply `letter-spacing` to Arabic** (breaks cursive connections and looks wrong). Set `letter-spacing: 0` when `lang="ar"`; use `word-spacing` instead.
  - Set `dir="rtl"` and `lang="ar"` on the element; use `text-align: start`. Use logical CSS properties (`padding-inline-start`). Mirror layouts (slide-in directions, progress bars, arrows) for RTL.
  - Numerals: decide Arabic-Indic vs Western digits deliberately (`Intl.NumberFormat('ar-EG')` vs `'ar-u-nu-latn'`).
  - Bidi mixed text (English brand names inside Arabic): wrap in `<bdi>` or `<span dir="ltr">`; check punctuation placement visually.
  - Diacritics (tashkeel) need a font that supports them and sufficient `line-height` (>=1.5) or marks clip.
  - Word-timed captions: tokens from Whisper for Arabic are word-ish; highlight order must follow *logical* order, which in RTL runs right-to-left visually - it works automatically if you render tokens in one RTL flex/inline container, but do not reverse arrays manually.
  - Always verify with a still of the actual strings. Add the Arabic font weight in `loadFont`, or the browser synthesizes faux bold.
  - Text-on-path / SVG `<text>` with Arabic works in Chrome but `textLength`/per-char `dx` break shaping.
  - For Three.js `Text` (troika) Arabic shaping is unreliable; render Arabic text as DOM/canvas texture instead (HtmlInCanvas or CanvasTexture).

### 3.8 Rendering settings reference [V unless marked]

| Setting | Notes |
|---|---|
| `--codec` | h264 (default), h265, vp9, av1, prores, gif... |
| `--crf` | h264 default ~18; use 14-17 for premium finals. Not usable with hardware acceleration (use `--video-bitrate`). |
| `--pixel-format` | `yuv420p` for max compatibility (social). `yuv444p10le` for ProRes 4444/alpha uses `prores` + `--prores-profile=4444`. |
| `--x264-preset` | default `medium`; `slow` for finals (small gain, slower). |
| `--color-space` | `default` (bt601 legacy) today; `bt709` becomes default in Remotion 5.0. Set `--color-space=bt709` explicitly for correct tagging. HDR: `bt2020-ncl` exists with `h265`/`--pixel-format=yuv420p10le` but Chrome renders sRGB frames; do not claim HDR (see Section 6). |
| `--image-format` | `jpeg` default for frames (faster); use `png` when gradients/banding/grain matter or alpha needed. Use `--jpeg-quality=95+` otherwise. |
| `--concurrency` | tabs in parallel; default ~half threads. Heavy WebGL/shader scenes: lower. Memory-heavy: lower. |
| `--gl` | `angle` for Three.js/shaders/HtmlInCanvas WebGL; `swangle` without GPU; Lambda/Cloud Run default `swangle`. |
| `--scale` | render at 2x for 4K from 1080 layout (keeps layout math, increases pixels). |
| `--enforce-audio-track` | add silent track so platforms do not choke. |
| `--audio-bitrate` | default 320k; `--sample-rate` default 48000. |
| `--hardware-acceleration` | `disable` default; `if-possible` uses VideoToolbox/NVENC when available. |
| `--chrome-mode` | `headless-shell` default; `chrome-for-testing` if you need full Chrome features. |
| `--timeout` | delayRender timeout; raise for font/asset-heavy scenes (default 30000 ms). |
| `--offthreadvideo-cache-size-in-bytes` | tune when many/large source videos. |

`remotion.config.ts`:
```ts
import {Config} from '@remotion/cli/config';
Config.setVideoImageFormat('png');       // grain/gradients: avoid jpeg banding
Config.setCodec('h264');
Config.setCrf(16);
Config.setPixelFormat('yuv420p');
Config.setX264Preset('slow');
Config.setColorSpace('bt709');
Config.setChromiumOpenGlRenderer('angle'); // three/shaders/HtmlInCanvas
Config.setConcurrency(4);
Config.setOverwriteOutput(true);
```
Config file is CLI-only. For `renderMedia()` SSR pass `chromiumOptions: {gl: 'angle'}` etc. [V for the three docs note]

### 3.9 Performance tips [K, consistent with docs]

- Prefer `<Video>` from `@remotion/media` (Mediabunny-based, frame-exact, draws to canvas) over `<Html5Video>`; `<OffthreadVideo>` remains the fallback for unsupported codecs. [V] Transcode source clips to H.264 with short GOP (`-g 15`) for fast seeking; downscale 4K plates to what is needed.
- Avoid `filter: blur()` on huge layers every frame, many `box-shadow` with large blur, `backdrop-filter`, big SVG filters (feTurbulence at full 4K is expensive: render noise to a small tile and repeat). Pre-render heavy layers (grain tile, light leaks) as PNG sequences/looping video and just composite.
- `useMemo` heavy computations (paths, layouts, noise grids); keep component tree for static layers stable; wrap static backgrounds in `React.memo`.
- Use `premountFor` on `<Sequence>`/`<Video>` so next-scene media is ready.
- `Config.setConcurrency` ~ physical cores; benchmark with `npx remotion benchmark`.
- Use `--frames=0-120` / `--scale=0.5` / `--every-nth-frame` for previews.
- Cache: `--bundle-cache` on (default); reuse bundle when rendering many variants with `bundle()` once and `renderMedia({serveUrl})` many times.

### 3.10 Headless Linux / CI / Lambda

Linux needs Chrome deps. Remotion downloads Chrome Headless Shell automatically; on Debian/Ubuntu install the libs:
```bash
apt-get update && apt-get install -y libnss3 libdbus-1-3 libatk1.0-0 libgbm-dev libasound2 \
  libxrandr2 libxkbcommon-dev libxfixes3 libxcomposite1 libxdamage1 libatk-bridge2.0-0 libpango-1.0-0 libcairo2 libcups2 \
  fonts-noto-core fonts-noto-color-emoji fonts-noto-extra
npx remotion browser ensure
```
Docker: the official guide gives a `node:22-bookworm-slim` image with those packages. Run `npx remotion render src/index.ts Episode out/ep.mp4 --props=specs/ep.json --gl=angle`. For WebGL without GPU use `--gl=swangle` (slow but works). Install system fonts you reference via CSS, or load all fonts via `loadFont`.

Programmatic SSR:
```ts
import {bundle} from '@remotion/bundler';
import {renderMedia, selectComposition} from '@remotion/renderer';

const serveUrl = await bundle({entryPoint: './src/index.ts'});
const inputProps = {specPath: 'specs/episode-001.json'};
const composition = await selectComposition({serveUrl, id: 'Episode', inputProps,
  chromiumOptions: {gl: 'angle'}});
await renderMedia({
  composition, serveUrl, inputProps,
  codec: 'h264', crf: 16, pixelFormat: 'yuv420p', x264Preset: 'slow',
  imageFormat: 'png', colorSpace: 'bt709', concurrency: 4,
  outputLocation: 'out/ep.mp4',
  chromiumOptions: {gl: 'angle'},
  onProgress: ({progress}) => process.stdout.write(`\r${(progress*100).toFixed(1)}%`),
});
```
**Lambda** (`@remotion/lambda`): `npx remotion lambda policies role/user`, `functions deploy`, `sites create src/index.ts`, then `renderMediaOnLambda({region, functionName, serveUrl, composition, codec:'h264', inputProps, framesPerLambda, privacy:'public'})`. Each chunk renders a frame range; stitched at end. Lambda uses `swangle` GL. Costs scale per render (see license). Terraform deployment of Lambda supported since 4.0.544; Cloud Run and Vercel sandbox renderers also exist. [V on version note; K on commands] Limits: 15 min per function, ephemeral disk 10 GB, so large 4K needs more frames-per-lambda tuning and `x264Preset: 'fast'`.

Client-side rendering (`@remotion/web-renderer`) can render in the browser via WebCodecs; limited (no OffthreadVideo fallback, Chrome only). Not for the studio pipeline. [V partial]


---

## 4. THE PREMIUM GAP - why code video looks cheap, and the fix for each

Mental model: the cheap look comes from **rendering a UI, not shooting a scene**. A premium frame behaves like a photographed/lit/graded scene: depth, light, lens, grain, a camera that moves, choreographed timing, and sound. Every fix below reintroduces one physical property that the DOM lacks.

Shared helpers used below:

```ts
// src/lib/easing.ts
import {Easing} from 'remotion';
export const E = {
  outExpo: Easing.bezier(0.16, 1, 0.3, 1),      // entrances: fast start, long settle
  inOutQuint: Easing.bezier(0.83, 0, 0.17, 1),  // camera moves / wipes
  outBack: Easing.bezier(0.34, 1.56, 0.64, 1),  // tasteful overshoot for small UI
  inExpo: Easing.bezier(0.7, 0, 0.84, 0),       // exits: accelerate away
  soft: Easing.bezier(0.45, 0.05, 0.25, 1),
};
// src/lib/timing.ts
export const sec = (s: number, fps: number) => Math.round(s * fps);
export const stagger = (i: number, gap = 3) => i * gap; // frames
```

### 4.1 Default easings / linear motion

**Cheap tell:** `interpolate(frame,[0,20],[0,1])` with no easing, or default `spring()` (bouncy, mass 1, damping 10) on everything.
**Fix:** named curves; spring configs by intent.

```tsx
import {interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {E} from '../lib/easing';

// entrance: translate + opacity with expo-out, never linear
const frame = useCurrentFrame(); const {fps} = useVideoConfig();
const t = interpolate(frame, [0, 24], [0, 1], {easing: E.outExpo, extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
const y = (1 - t) * 40; const opacity = interpolate(t, [0, 0.4], [0, 1]);

// spring presets
export const SPRING = {
  smooth:  {damping: 200},                         // no bounce, UI/titles
  snappy:  {damping: 20, stiffness: 200},          // small bounce
  pop:     {damping: 12, stiffness: 180, mass: 0.7}, // stickers/captions
  heavy:   {damping: 30, stiffness: 90, mass: 1.5},  // big camera push
};
const s = spring({frame: frame - delay, fps, config: SPRING.smooth});
```
Rules: ease-out for things arriving, ease-in for leaving (and leave faster: 60-70% of entrance time), ease-in-out for camera; move distances shorter than you think (24-60 px, not 400); durations 12-30 frames @30 fps. Animate `opacity` and `translate` together with a **0.4 / 1.0 offset** so opacity completes early.

### 4.2 No motion blur

**Fix A (recommended in 4.0.529+): `<HtmlInCanvasMotionBlur>`** [V]. Averages `samples` sub-frame snapshots across the shutter interval. Needs `width`/`height`. Props: `samples` (1-64, default 8), `shutterAngle` (0-360, default 180), `disabled`, `disabledInPreview` (4.0.545+, turn off in Studio for fluid playback). Preview needs Chrome w/ HTML-in-canvas; rendering works regardless. Render with `--gl=angle` if you use WebGL effects around it. Docs now recommend it over `<CameraMotionBlur>` (inaccurate colors/opacity) and `<Trail>` (does not blend).

```tsx
import {HtmlInCanvasMotionBlur} from '@remotion/motion-blur';
import {useVideoConfig} from 'remotion';

export const Blurred: React.FC<{children: React.ReactNode; fast?: boolean}> = ({children, fast}) => {
  const {width, height} = useVideoConfig();
  return (
    <HtmlInCanvasMotionBlur width={width} height={height}
      samples={fast ? 16 : 8} shutterAngle={fast ? 270 : 180}
      disabledInPreview>
      {children}
    </HtmlInCanvasMotionBlur>
  );
};
```
Cost: render time multiplies roughly by samples for the blurred subtree. Wrap **only** the moving layer(s), not the whole composition; use 8 samples for normal, 16 for whip-pans. Transition motion blur: `<TransitionSeries.Transition motionBlur ...>` (4.0.545+) with an HTML-in-canvas-compatible presentation. [V]

**Fix B (cheap & universal): directional blur from velocity.** Compute velocity `v = x(f) - x(f-1)` and apply `filter: blur(Npx)` scaled by |v| along motion using an SVG `feGaussianBlur stdDeviation="sx 0"`:

```tsx
const blurX = Math.min(24, Math.abs(x1 - x0) * 0.35);
<svg width="0" height="0"><filter id="mb"><feGaussianBlur stdDeviation={`${blurX} 0`} /></filter></svg>
<div style={{filter: 'url(#mb)', transform: `translateX(${x1}px)`}}>...</div>
```
**Fix C (WebGL/Three):** accumulate N sub-frame renders manually (set camera/object state at `frame + k/N - 0.5` and average with additive blending on an offscreen buffer) - more setup, best for 3D heroes.

### 4.3 Flat colors, no lighting/gradients/texture

**Cheap tell:** `background: #1a1a2e`, solid cards, solid text fills.
**Fixes (stack them):**

1. **Layered gradient backgrounds with slow drift** (mesh-like): several large radial gradients whose centers move on noise.
```tsx
import {noise2D} from '@remotion/noise';
import {AbsoluteFill, useCurrentFrame} from 'remotion';

export const MeshBackground: React.FC<{colors?: string[]; speed?: number}> = ({
  colors = ['#5b3cff', '#ff4d8d', '#00d1ff', '#0b0b14'], speed = 0.004}) => {
  const f = useCurrentFrame();
  const blobs = colors.map((c, i) => {
    const x = 50 + noise2D('x' + i, f * speed, i) * 35;   // % positions drift
    const y = 50 + noise2D('y' + i, f * speed, i * 3.1) * 35;
    return `radial-gradient(60% 60% at ${x}% ${y}%, ${c} 0%, transparent 70%)`;
  });
  return <AbsoluteFill style={{background: `${blobs.join(',')}, #07070c`, filter: 'saturate(1.15)'}} />;
};
```
`@remotion/noise` exports `noise2D(seed, x, y)`, `noise3D`, `noise4D` returning [-1,1], deterministic. [K]

2. **Gradient text and gradient strokes** (`background-clip:text`), **inner highlights** on cards: `box-shadow: inset 0 1px 0 rgba(255,255,255,.12)`, 1 px top border lighter than bottom (simulates overhead light).

3. **Glass cards:** semi-transparent fill + `backdrop-filter: blur(24px) saturate(1.4)` (expensive; pre-blur the background layer instead in big scenes).

4. **Radial light behind the hero** (key light): a large soft radial gradient with `mix-blend-mode: screen` positioned behind the subject; animate its intensity with slow noise.

5. **Texture:** paper/noise/halftone overlays at 3-8% opacity with `mix-blend-mode: overlay|soft-light`.

6. **Shader backgrounds** (see 4.18).

### 4.4 No grain / noise

Film grain makes gradients not band, merges layers, and "de-digitalizes" the image. Must animate per frame (new seed each frame, 24-30 fps feels filmic; stepping every 2 frames at 60 fps).

**SVG feTurbulence overlay (zero deps):**
```tsx
import {AbsoluteFill, useCurrentFrame} from 'remotion';

export const Grain: React.FC<{opacity?: number; size?: number; blend?: 'overlay'|'soft-light'|'multiply'}> = ({
  opacity = 0.07, size = 0.8, blend = 'overlay'}) => {
  const f = useCurrentFrame();
  const seed = f % 24;     // cycle: avoids full-random look, deterministic
  return (
    <AbsoluteFill style={{pointerEvents: 'none', mixBlendMode: blend, opacity}}>
      <svg width="100%" height="100%">
        <filter id="grain" x="0" y="0" width="100%" height="100%">
          <feTurbulence type="fractalNoise" baseFrequency={size} numOctaves={2} seed={seed} stitchTiles="stitch" />
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <rect width="100%" height="100%" filter="url(#grain)" />
      </svg>
    </AbsoluteFill>
  );
};
```
Perf: feTurbulence at 4K is slow. Alternatives: (a) pre-render a 512x512 8-frame grain PNG sequence, tile with `background-repeat` and swap `background-position` by seeded offsets each frame (fast); (b) canvas: fill a 256x256 ImageData with seeded random (`random(`g${f}`)`), draw scaled with `image-rendering: pixelated`.

```tsx
import {random, useCurrentFrame} from 'remotion';
import {useRef, useEffect} from 'react';
export const CanvasGrain: React.FC<{opacity?: number}> = ({opacity = 0.08}) => {
  const ref = useRef<HTMLCanvasElement>(null); const f = useCurrentFrame();
  useEffect(() => {              // paints synchronously for the current frame; fine since pure fn of f
    const c = ref.current!; const ctx = c.getContext('2d')!;
    const img = ctx.createImageData(256, 256);
    for (let i = 0; i < img.data.length; i += 4) {
      const v = random(`g-${f}-${i}`) * 255 | 0;
      img.data[i] = img.data[i+1] = img.data[i+2] = v; img.data[i+3] = 255;
    }
    ctx.putImageData(img, 0, 0);
  }, [f]);
  return <canvas ref={ref} width={256} height={256}
    style={{position: 'absolute', inset: 0, width: '100%', height: '100%', imageRendering: 'pixelated',
            mixBlendMode: 'overlay', opacity, pointerEvents: 'none'}} />;
};
```
(Per-pixel `random()` string seeds are slow; use a cheap integer hash like mulberry32 seeded by frame for speed.)

Use sparingly on text: grain over small white text reduces legibility; keep opacity 4-8% and put captions *above* the grain layer.

### 4.5 Vignette

```tsx
export const Vignette: React.FC<{strength?: number}> = ({strength = 0.45}) => (
  <AbsoluteFill style={{pointerEvents: 'none',
    background: `radial-gradient(ellipse 120% 100% at 50% 45%, transparent 55%, rgba(0,0,0,${strength}) 100%)`}} />
);
```

### 4.6 Chromatic aberration, glow/bloom, lens effects

**Chromatic aberration (SVG filter, offsets R and B channels):**
```tsx
export const ChromaticAberration: React.FC<{amount: number; children: React.ReactNode}> = ({amount, children}) => (
  <>
    <svg width="0" height="0" style={{position: 'absolute'}}>
      <filter id="ca" colorInterpolationFilters="sRGB">
        <feColorMatrix in="SourceGraphic" type="matrix" values="1 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 1 0" result="r"/>
        <feColorMatrix in="SourceGraphic" type="matrix" values="0 0 0 0 0  0 1 0 0 0  0 0 0 0 0  0 0 0 1 0" result="g"/>
        <feColorMatrix in="SourceGraphic" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 1 0 0  0 0 0 1 0" result="b"/>
        <feOffset in="r" dx={-amount} dy="0" result="r2"/>
        <feOffset in="b" dx={amount} dy="0" result="b2"/>
        <feBlend in="r2" in2="g" mode="screen" result="rg"/>
        <feBlend in="rg" in2="b2" mode="screen"/>
      </filter>
    </svg>
    <div style={{filter: 'url(#ca)'}}>{children}</div>
  </>
);
```
Drive `amount` with an impulse at transitions/hits (0 -> 6 px -> 0 over 8 frames) - not constant. Constant heavy CA is a cliche.

**Glow/bloom:** stack drop-shadows with same color and growing radius: `filter: drop-shadow(0 0 6px c) drop-shadow(0 0 24px c) drop-shadow(0 0 60px c)`; or duplicate the layer, blur 30 px, `mix-blend-mode: screen`, opacity 0.6 (real bloom). With HtmlInCanvas you can do threshold + blur + add in a shader.

**Lens/halation:** a warm, blurred, red-orange copy of highlights offset slightly - achieved by duplicating bright elements with `filter: blur(18px) saturate(2)`, `mix-blend-mode: screen`, color `#ff6a3d`, opacity .25.

### 4.7 Drop shadows with realistic falloff

Single `box-shadow: 0 4px 10px rgba(0,0,0,.3)` looks pasted. Use layered exponential shadows (each layer doubles offset and blur, halves opacity), plus a tight contact shadow and a colored ambient tint:

```ts
export const shadow = (elev: number, rgb = '10,8,30') => {
  const l = (n: number, a: number) => `0 ${n}px ${n * 2}px rgba(${rgb},${a})`;
  return [l(1, .20), l(2, .16), l(4, .13), l(8, .10), l(16, .08), l(32, .06)]
    .slice(0, Math.max(2, Math.min(6, elev))).join(',');
};
// card: boxShadow: shadow(5)
```
For floating objects with perspective, animate the shadow *with* the height: as `translateZ` rises, shadow offset grows, blur grows, opacity falls. For text, use multi-layer `text-shadow` the same way.

### 4.8 Default fonts & poor hierarchy

Fixes: see 3.7; plus hierarchy rules: one **dominant** element per frame (>=2.5x the next size), max 2 type families, 3 sizes visible, weight contrast (900 vs 400, not 600 vs 500), line-length <= ~16 characters/line for 9:16 headlines, balanced wrapping (`text-wrap: balance`), tabular nums for counters, oversize numerals as graphic elements, optical alignment (hang quotes), generous margins (>= 6-8% safe margin). Emphasis by color/weight on **keywords** from `highlight` in the spec rather than by size changes.

```tsx
export const Emph: React.FC<{text: string; words: string[]; accent: string}> = ({text, words, accent}) => (
  <>{text.split(/(\s+)/).map((w, i) =>
    words.includes(w.replace(/[.,!?]/g, '')) ? <span key={i} style={{color: accent, fontStyle: 'italic'}}>{w}</span> : w)}</>
);
```

### 4.9 Everything moves at once (no choreography)

Choreography is *ordering and spacing in time*. Principles: (1) stagger: 2-6 frames between siblings; (2) **hierarchy of arrival**: background -> container -> headline -> supporting -> accents; (3) **anticipation/overshoot/settle** on hero only; (4) overlap: next element starts when previous is 60-70% done; (5) stagger direction follows reading order (reverse for RTL); (6) **one thing moves at a time on silence, many in sync on the beat**; (7) **hold** 8-12 frames after the last arrival before the next change; (8) ease out of one action into the next (follow-through).

```tsx
// src/lib/useReveal.ts
import {interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
export const useReveal = (index: number, {gap = 3, delay = 0, config = {damping: 200}} = {}) => {
  const frame = useCurrentFrame(); const {fps} = useVideoConfig();
  return spring({frame: frame - delay - index * gap, fps, config});
};
// usage: const p = useReveal(i, {gap: 4}); style={{opacity: p, transform:`translateY(${(1-p)*30}px)`}}
```

### 4.10 No camera: depth, parallax, 2.5D

Create a virtual camera by wrapping the scene in a container whose transform is driven by camera state; layers get different depth factors. This is the single largest "premium" upgrade for 2D content.

```tsx
// src/components/CameraRig.tsx
import {createContext, useContext} from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {noise2D} from '@remotion/noise';
import {E} from '../lib/easing';

type Cam = {x: number; y: number; z: number; rot: number};
const CamCtx = createContext<Cam>({x: 0, y: 0, z: 1, rot: 0});
export const useCam = () => useContext(CamCtx);

export const CameraRig: React.FC<{
  from?: Partial<Cam>; to?: Partial<Cam>; durationInFrames?: number;
  handheld?: number;                    // px amplitude of organic shake (0 = off)
  perspective?: number; children: React.ReactNode;
}> = ({from, to, durationInFrames, handheld = 0, perspective = 1400, children}) => {
  const f = useCurrentFrame(); const {durationInFrames: total} = useVideoConfig();
  const d = durationInFrames ?? total;
  const a = {x: 0, y: 0, z: 1, rot: 0, ...from}; const b = {x: 0, y: 0, z: 1.06, rot: 0, ...to};
  const t = interpolate(f, [0, d], [0, 1], {easing: E.soft, extrapolateRight: 'clamp'});
  const cam: Cam = {
    x: a.x + (b.x - a.x) * t + (handheld ? noise2D('cx', f * 0.02, 0) * handheld : 0),
    y: a.y + (b.y - a.y) * t + (handheld ? noise2D('cy', f * 0.02, 9) * handheld : 0),
    z: a.z + (b.z - a.z) * t,
    rot: a.rot + (b.rot - a.rot) * t + (handheld ? noise2D('cr', f * 0.015, 5) * handheld * 0.02 : 0),
  };
  return (
    <CamCtx.Provider value={cam}>
      <AbsoluteFill style={{perspective, perspectiveOrigin: '50% 50%', overflow: 'hidden'}}>
        <AbsoluteFill style={{transform: `scale(${cam.z}) rotate(${cam.rot}deg)`, transformOrigin: '50% 50%'}}>
          {children}
        </AbsoluteFill>
      </AbsoluteFill>
    </CamCtx.Provider>
  );
};

// A layer at a given depth: depth 0 = on the focal plane, >0 = far (moves less), <0 = near (moves more)
export const Layer: React.FC<{depth: number; children: React.ReactNode; blur?: boolean}> = ({depth, children, blur}) => {
  const cam = useCam();
  const k = 1 / (1 + depth);                    // parallax factor
  const dz = -depth * 120;                      // real z for perspective
  return (
    <AbsoluteFill style={{
      transform: `translate3d(${-cam.x * k}px, ${-cam.y * k}px, ${dz}px) scale(${1 + (cam.z - 1) * k})`,
      filter: blur && depth > 0 ? `blur(${Math.min(depth * 1.2, 8)}px)` : undefined,   // depth of field
    }}>{children}</AbsoluteFill>
  );
};
```
Usage: `<CameraRig from={{x:-40}} to={{x:40,z:1.08}} handheld={3}><Layer depth={3}><Sky/></Layer><Layer depth={1}><Midground/></Layer><Layer depth={0}><Subject/></Layer><Layer depth={-1}><ForegroundLeaves/></Layer></CameraRig>`

Scale layers up by 5-10% so edges never reveal when parallaxing. Add subtle **depth-of-field** (blur far/near layers), and **atmospheric perspective** (far layers desaturated/hazier: `filter: saturate(.8) brightness(1.05)`). Camera moves: slow push-in (z 1 -> 1.06 over the shot), slide with parallax, orbit with `rotateY(±4deg)` on perspective container.

### 4.11 Static holds (no "moving hold")

Never allow a frozen frame. Every shot gets **continuous micro-motion**: push-in 2-6%, drift 10-40 px, noise-based float (+-3 px), light shimmer, slowly rotating background gradient, grain. A "moving hold" is what makes stills read as filmed.

```tsx
export const MovingHold: React.FC<{children: React.ReactNode; push?: number; drift?: number}> = ({children, push = 0.04, drift = 24}) => {
  const f = useCurrentFrame(); const {durationInFrames} = useVideoConfig();
  const t = f / durationInFrames;
  return <AbsoluteFill style={{
    transform: `translate(${(t - .5) * drift}px, ${noise2D('h', f * 0.01, 0) * 4}px) scale(${1 + push * E.soft(t)})`}}>{children}</AbsoluteFill>;
};
```

### 4.12 Clip-art assets

Cheap: emoji, flat stock icons, Material icons at random colors. Premium: (a) a **single coherent illustration system** (same stroke weight, palette, corner radius, shading logic) - define tokens; (b) real photography/AI imagery graded with the palette (duotone/gradient map, grain); (c) 3D-ish objects (R3F or pre-rendered Blender/AI renders with alpha) lit consistently; (d) custom SVG with gradients and inner light, not flat; (e) UI mockups built as components (not screenshots) with real shadows/rounding; (f) mask photos into shapes with depth. Section 5 and Section 6 (AI assets) cover pipelines. Color-grade every external asset with a shared CSS filter or SVG LUT so sources feel unified:

```tsx
// duotone/gradient-map via SVG filter
<filter id="duo"><feColorMatrix type="matrix" values=".33 .33 .33 0 0  .33 .33 .33 0 0  .33 .33 .33 0 0  0 0 0 1 0"/>
  <feComponentTransfer><feFuncR type="table" tableValues="0.06 0.95"/><feFuncG type="table" tableValues="0.04 0.62"/><feFuncB type="table" tableValues="0.18 0.35"/></feComponentTransfer></filter>
```

### 4.13 No sound design

Layer list for a premium 30 s short: (1) VO (normalized -16 LUFS for social, -14 LUFS integrated music+VO final, true peak -1 dBTP); (2) music bed ducked 8-12 dB under VO (sidechain-like via volume fn); (3) **transition whooshes** (start ~6 frames before cut, peak at cut); (4) **impact/hit** on title slams (+low sub boom); (5) **UI ticks/clicks/pops** on element arrivals (very quiet, varied pitch - pick from 3-4 samples seeded by index); (6) **risers** 0.5-1.5 s before reveal; (7) **room tone/air** continuous at -40 dB so silence never feels digital; (8) foley for physical objects (paper, glass); (9) 5-10 ms fades on every clip to avoid clicks. Keep an `sfx` array per scene in the spec and play with `<Sequence from><Audio/></Sequence>`; offset the SFX start by its internal peak time (store `peakMs` per file).
Loudness check: `ffmpeg -i out.mp4 -af loudnorm=I=-14:TP=-1:LRA=11:print_format=json -f null -` and normalize in a final ffmpeg pass (`loudnorm` two-pass) rather than guessing.

### 4.14 Transitions = fades

Fix: choose transitions that *carry motion/direction continuity* and add **overlay FX at the cut**. Presets: (1) **match-move push** (outgoing translates -X with ease-in, incoming from +X with ease-out, both motion-blurred); (2) **mask reveal** via clip-path circle/rect expanding from the element that was just discussed; (3) **zoom-through** (scale outgoing up 1 -> 1.6 + blur + fade, incoming from 0.8 -> 1); (4) **whip pan** (fast horizontal blur); (5) **light leak overlay** at cut (4.15); (6) **glitch/RGB split impulse**; (7) **shape wipes** (brand shape expanding); (8) **liquid/displacement** via shader (SVG `feDisplacementMap` or HtmlInCanvas WebGL).

Custom presentation for `TransitionSeries` [K API shape: `{component, props}` where component receives `presentationProgress`, `presentationDirection: 'entering'|'exiting'`, `children`]:

```tsx
import {TransitionPresentation, TransitionPresentationComponentProps} from '@remotion/transitions';
import {AbsoluteFill} from 'remotion';

type ZoomProps = {intensity?: number};
const ZoomThrough: React.FC<TransitionPresentationComponentProps<ZoomProps>> = ({
  children, presentationProgress, presentationDirection, passedProps}) => {
  const k = passedProps.intensity ?? 0.5;
  const p = presentationProgress;
  const exiting = presentationDirection === 'exiting';
  const scale = exiting ? 1 + p * k : 1 - (1 - p) * k * 0.5;
  const opacity = exiting ? 1 - Math.pow(p, 2) : Math.pow(p, 0.6);
  const blur = (exiting ? p : 1 - p) * 18;
  return <AbsoluteFill style={{transform: `scale(${scale})`, opacity, filter: `blur(${blur}px)`}}>{children}</AbsoluteFill>;
};
export const zoomThrough = (props: ZoomProps = {}): TransitionPresentation<ZoomProps> =>
  ({component: ZoomThrough, props});
```
Pair with `<TransitionSeries.Overlay>` containing a light leak or flash centered on the cut. Transition length 8-14 frames @30. **Not every cut needs a transition**: hard cuts on action/VO beats with SFX are more professional than constant effects.

### 4.15 Light leaks / light sweep / lens flare

Real light leaks are video plates (screen-blend). Source free leak footage (e.g., public-domain/CC0 leak packs) and composite with `mix-blend-mode: screen`. Procedural alternative:

```tsx
export const LightLeak: React.FC<{at: number; dur?: number; color?: string}> = ({at, dur = 20, color = '#ff8a3d'}) => {
  const f = useCurrentFrame();
  const p = interpolate(f, [at, at + dur], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const a = Math.sin(p * Math.PI);          // 0 -> 1 -> 0
  const x = interpolate(p, [0, 1], [-30, 130]);
  return <AbsoluteFill style={{mixBlendMode: 'screen', opacity: a, pointerEvents: 'none',
    background: `radial-gradient(60% 90% at ${x}% 40%, ${color} 0%, rgba(255,60,120,.5) 35%, transparent 70%)`,
    filter: 'blur(30px)'}} />;
};

// LightSweep across text/card (specular glint)
export const LightSweep: React.FC<{start: number; dur?: number; angle?: number}> = ({start, dur = 24, angle = 20}) => {
  const f = useCurrentFrame();
  const x = interpolate(f, [start, start + dur], [-40, 140], {easing: E.inOutQuint, extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return <AbsoluteFill style={{mixBlendMode: 'soft-light', pointerEvents: 'none',
    background: `linear-gradient(${90 + angle}deg, transparent ${x - 12}%, rgba(255,255,255,.85) ${x}%, transparent ${x + 12}%)`}} />;
};
```
To restrict the sweep to a glyph shape: place it inside the text element with `background-clip: text` and animate `background-position`.

### 4.16 Centered everything / no composition

Apply: rule of thirds, **asymmetric layouts**, deliberate negative space, anchor to a baseline grid (e.g., 8 pt), edge-aligned headlines, oversized cropped type bleeding off canvas, subject placed on third lines with look-room, diagonal flow. For 9:16: top 12% and bottom 22% are UI zones. Provide a `useSafeArea()` hook returning insets from platform and use it in every layout; add a debug overlay (`?grid=1` prop) drawing thirds + safe zones for stills.

### 4.17 Over-animation

Symptoms: bouncing everything, spinning logos, 3 different transitions in 10 s, text that wiggles. Rule: **motion budget** - at most one primary motion + one secondary per beat; use 2-3 transition types for a whole video; consistent motion language (same easing family, same distances, same stagger gap); stillness is a tool (a 12-frame hold before a punch makes it land).

### 4.18 Shaders for backgrounds (WebGL via Canvas, or HTML-in-canvas)

Deterministic fragment shader driven by `u_time = frame / fps`. Use a plain `<canvas>` with raw WebGL (no animation loop; draw once per frame in an effect keyed on `frame`). Render with `--gl=angle`. [V for GL requirement]

```tsx
import {useEffect, useRef} from 'react';
import {useCurrentFrame, useVideoConfig, delayRender, continueRender} from 'remotion';

const VERT = `attribute vec2 p; void main(){ gl_Position = vec4(p,0.,1.); }`;
const FRAG = `
precision highp float;
uniform vec2 uRes; uniform float uT;
// hash + value noise + fbm
float h(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); }
float n(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f);
  return mix(mix(h(i),h(i+vec2(1,0)),f.x), mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x), f.y); }
float fbm(vec2 p){ float a=.5, s=0.; for(int i=0;i<5;i++){ s+=a*n(p); p*=2.02; a*=.5; } return s; }
void main(){
  vec2 uv = gl_FragCoord.xy / uRes.xy; vec2 q = (uv - .5) * vec2(uRes.x/uRes.y, 1.);
  float t = uT * .08;
  // domain warping gives silky, "liquid" backgrounds
  vec2 w = vec2(fbm(q*2.+t), fbm(q*2.+5.2-t));
  float f = fbm(q*2.5 + 2.*w + t);
  vec3 c1 = vec3(.04,.03,.12), c2 = vec3(.36,.22,1.), c3 = vec3(1.,.3,.55);
  vec3 col = mix(c1, c2, smoothstep(.2,.8,f));
  col = mix(col, c3, smoothstep(.55,1.,f*w.x*1.6));
  col *= 1. - .6*dot(q,q);                              // vignette
  col += (h(gl_FragCoord.xy + uT) - .5) * .02;           // dither: kills banding
  gl_FragColor = vec4(col, 1.);
}`;

export const ShaderBG: React.FC = () => {
  const ref = useRef<HTMLCanvasElement>(null);
  const frame = useCurrentFrame(); const {fps, width, height} = useVideoConfig();
  useEffect(() => {
    const gl = ref.current!.getContext('webgl', {preserveDrawingBuffer: true})!;
    const mk = (type: number, src: string) => { const s = gl.createShader(type)!; gl.shaderSource(s, src); gl.compileShader(s); return s; };
    const pr = gl.createProgram()!; gl.attachShader(pr, mk(gl.VERTEX_SHADER, VERT)); gl.attachShader(pr, mk(gl.FRAGMENT_SHADER, FRAG));
    gl.linkProgram(pr); gl.useProgram(pr);
    const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1, 1,-1, -1,1, 1,1]), gl.STATIC_DRAW);
    const loc = gl.getAttribLocation(pr, 'p'); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
    gl.uniform2f(gl.getUniformLocation(pr, 'uRes'), width, height);
    gl.uniform1f(gl.getUniformLocation(pr, 'uT'), frame / fps);
    gl.viewport(0, 0, width, height); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  }, [frame, fps, width, height]);
  return <canvas ref={ref} width={width} height={height} style={{position: 'absolute', inset: 0, width: '100%', height: '100%'}} />;
};
```
Production refinement: create program once (`useMemo`/ref) and only update the uniform per frame. Also render the shader at 50% resolution and upscale - backgrounds are soft anyway. Shadertoy techniques to port: domain-warped fbm (above), voronoi cells, raymarched metaballs, iridescent thin-film gradients (cosine palette: `0.5+0.5*cos(6.28318*(c*t+d))` per Inigo Quilez), halftone via `step(length(fract(uv*N)-.5), brightness*.5)`, kaleidoscope via polar fold.

**HtmlInCanvas** [V] (Remotion 4.0.455+; Chrome-only; unstable API): wrap any DOM subtree in `<HtmlInCanvas width height onPaint>` and post-process with Canvas2D (`ctx.filter`, `ctx.drawElementImage`) or WebGL/WebGPU shaders - the route to **real screen-space effects on real DOM text/UI** (bloom, CRT/vintage screen, glitch, magnifier, displacement). Examples live in `remotion-dev/html-in-canvas`. Nested use needs Chrome >= 157.0.8080.0 (SSR supported from 4.0.534). Cross-origin media without CORS is omitted from capture (since 4.0.542 `<Img>`/`<Html5Video>` default to `crossOrigin="anonymous"` inside). 4.0.548 added `growBounds`.

**Built-in effects** [V]: `@remotion/effects` (e.g. `blur({radius})` from `@remotion/effects/blur`, and since 4.0.549 `repeatingLinearGradient()`) apply through the `effects={[...]}` prop on `<Solid>`, `<Video>`, `<Img>`, `<CanvasImage>`, `<AnimatedImage>`, `<Gif>`, `<RemotionRiveCanvas>`, and `@remotion/shapes` components, applied in array order. Browse the Effects library at remotion.dev/effects and have the agent use `/remotion-markup` for current names.

### 4.19 Per-glyph text animation

```tsx
// src/components/KineticTitle.tsx (core)
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';

export const SplitText: React.FC<{text: string; by?: 'char'|'word'; gap?: number; rtl?: boolean; style?: React.CSSProperties;
  variant?: 'rise'|'mask'|'blurIn'}> = ({text, by = 'word', gap = 2, rtl, style, variant = 'rise'}) => {
  const f = useCurrentFrame(); const {fps} = useVideoConfig();
  // IMPORTANT: Arabic must use by='word' (splitting chars breaks joining)
  const parts = by === 'char' && !rtl ? Array.from(text) : text.split(/(\s+)/);
  let idx = 0;
  return (
    <div dir={rtl ? 'rtl' : 'ltr'} style={{display: 'flex', flexWrap: 'wrap', ...style}}>
      {parts.map((p, i) => {
        if (/^\s+$/.test(p)) return <span key={i} style={{whiteSpace: 'pre'}}>{p}</span>;
        const k = idx++;
        const s = spring({frame: f - k * gap, fps, config: {damping: 200}});
        const common: React.CSSProperties = {display: 'inline-block', willChange: 'transform'};
        if (variant === 'mask')
          return <span key={i} style={{display: 'inline-block', overflow: 'hidden', verticalAlign: 'bottom'}}>
            <span style={{...common, transform: `translateY(${(1 - s) * 110}%)`}}>{p}</span></span>;
        return <span key={i} style={{...common, opacity: interpolate(s, [0, .5], [0, 1], {extrapolateRight: 'clamp'}),
          transform: `translateY(${(1 - s) * 40}px)`, filter: variant === 'blurIn' ? `blur(${(1 - s) * 12}px)` : undefined}}>{p}</span>;
      })}
    </div>
  );
};
```
The **masked line reveal** (text rising from behind an overflow-hidden line box, with `padding-bottom` for descenders) is the most "studio" text entrance. Add `line-height` slightly >1.0 and extra padding so descenders are not clipped. `@remotion/layout-utils` `fitText`/`measureText` can auto-size text to a box deterministically. [K]

### 4.20 Masks and reveals

```tsx
// circular reveal from a point
const r = interpolate(frame, [0, 24], [0, 1.5], {easing: E.inOutQuint, extrapolateRight: 'clamp'});
<AbsoluteFill style={{clipPath: `circle(${r * 100}% at 30% 60%)`}}>...</AbsoluteFill>
// inset wipe with rounded corners
clipPath: `inset(0 ${(1 - t) * 100}% 0 0 round 24px)`
// SVG mask w/ animated path or text-as-mask for video-in-text:
<svg><mask id="m"><text ...fill="white">HELLO</text></mask></svg><div style={{mask: 'url(#m)'}}><Video .../></div>
// CSS: mask-image: linear-gradient(...) with animated stops for soft-edge wipes (feathered)
```
Soft (feathered) edges read far more premium than hard clip-path edges: `mask-image: linear-gradient(90deg, #000 ${p}%, transparent ${p+15}%)` with `mask-size: 100% 100%`.

### 4.21 SVG path drawing and shape morphing

`@remotion/paths`: `evolvePath(progress, path)` returns `{strokeDasharray, strokeDashoffset}` for draw-on; `getLength`, `getPointAtLength`, `getTangentAtLength` for objects riding paths; `interpolatePath(t, a, b)` (flubber-like) for morphing; `parsePath`, `reversePath`, `warpPath`. `@remotion/shapes`: `<Rect/Circle/Triangle/Star/Pie/Polygon/Ellipse>` and `makeX()` path generators. [K]

```tsx
import {evolvePath, getPointAtLength, getLength, interpolatePath} from '@remotion/paths';
const d = 'M20 180 C 120 20, 260 20, 380 160';
const p = interpolate(frame, [0, 45], [0, 1], {easing: E.inOutQuint, extrapolateRight: 'clamp'});
const {strokeDasharray, strokeDashoffset} = evolvePath(p, d);
const dot = getPointAtLength(d, getLength(d) * p);
<svg viewBox="0 0 400 200"><path d={d} fill="none" stroke="url(#g)" strokeWidth={6} strokeLinecap="round"
   strokeDasharray={strokeDasharray} strokeDashoffset={strokeDashoffset}/>
   <circle cx={dot.x} cy={dot.y} r={9} fill="#fff" style={{filter: 'drop-shadow(0 0 12px #6cf)'}}/></svg>
// morph: <path d={interpolatePath(t, dStar, dCircle)} />
```
Add a glowing "head" on the drawing stroke, and ease in/out; line weight variety (a thicker faded under-stroke at 30% opacity gives depth).

### 4.22 Noise-driven organic motion

`@remotion/noise` `noise2D/3D/4D` for floating, wobble, drifting particles, wavy lines; use low frequency (0.005-0.03 per frame), amplitude small; combine 2 octaves. Prefer `noise` over `Math.sin` for non-repetitive feel. Seeded particle fields use `random(seed)`. Example: 120 dust motes with parallax depth drifting upward (adds air). Keep deterministic: no `Math.random`.

```tsx
export const Dust: React.FC<{n?: number}> = ({n = 90}) => {
  const f = useCurrentFrame(); const {width, height} = useVideoConfig();
  return <AbsoluteFill style={{pointerEvents: 'none', mixBlendMode: 'screen'}}>
    {Array.from({length: n}, (_, i) => {
      const z = random(`z${i}`); const r = 1 + z * 3;
      const x = (random(`x${i}`) * width + noise2D('dx' + i, f * .004, 0) * 60 + f * (0.2 + z * .5)) % width;
      const y = ((random(`y${i}`) * height - f * (0.3 + z * .8)) % height + height) % height;
      return <div key={i} style={{position: 'absolute', left: x, top: y, width: r, height: r, borderRadius: '50%',
        background: '#fff', opacity: .15 + z * .45, filter: `blur(${(1 - z) * 2}px)`}} />;
    })}</AbsoluteFill>;
};
```

### 4.23 3D with @remotion/three + R3F: real lighting, HDRI

Rules [V]: use `<ThreeCanvas>`; animations are derived from `useCurrentFrame()` directly in render, **not** inside `useFrame()`; `<Sequence layout="none">` inside the canvas; render with `--gl=angle` (config `Config.setChromiumOpenGlRenderer('angle')` and for SSR `chromiumOptions.gl='angle'`); `useVideoTexture`/`useOffthreadVideoTexture` are deprecated - use `@remotion/media`. 

```tsx
import {ThreeCanvas} from '@remotion/three';
import {useCurrentFrame, useVideoConfig, staticFile} from 'remotion';
import {Environment, ContactShadows, RoundedBox} from '@react-three/drei';
import {EffectComposer, Bloom, Vignette as V, ChromaticAberration as CA, Noise} from '@react-three/postprocessing';
import * as THREE from 'three';

export const Hero3D: React.FC = () => {
  const f = useCurrentFrame(); const {width, height, fps} = useVideoConfig();
  const t = f / fps;
  return (
    <ThreeCanvas width={width} height={height} camera={{position: [0, 0, 6], fov: 35}}
      gl={{antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.1}}
      dpr={1}>
      <color attach="background" args={['#07070c']} />
      <Environment files={staticFile('hdri/studio_small_09_1k.hdr')} environmentIntensity={0.9} />
      <directionalLight position={[3, 5, 4]} intensity={2.2} castShadow />
      <group rotation={[0.25, t * 0.5, 0]} position={[0, Math.sin(t * 1.5) * 0.08, 0]}>
        <RoundedBox args={[2, 2, 0.4]} radius={0.12} smoothness={6}>
          <meshPhysicalMaterial color="#6d5bff" metalness={0.2} roughness={0.15} clearcoat={1} clearcoatRoughness={0.05}
            transmission={0.0} iridescence={0.6} />
        </RoundedBox>
      </group>
      <ContactShadows position={[0, -1.6, 0]} opacity={0.5} scale={10} blur={2.5} far={4} />
      <EffectComposer>
        <Bloom intensity={0.6} luminanceThreshold={0.7} mipmapBlur />
        <CA offset={[0.0006, 0.0006]} />
        <Noise opacity={0.04} />
        <V eskil={false} offset={0.2} darkness={0.6} />
      </EffectComposer>
    </ThreeCanvas>
  );
};
```
Notes: HDRI via local file (avoid network drei presets during render; use `staticFile`); Poly Haven HDRIs are CC0. Use `meshPhysicalMaterial` (clearcoat, transmission, iridescence, sheen) for premium surfaces; soft shadows via `ContactShadows`/`AccumulativeShadows`; tone-map (ACES/AgX) and mild bloom. R3F postprocessing + `useFrame`-free animation is deterministic. `transmission` materials are expensive (extra pass). If a lib animates internally using clock (`useFrame`, drei `Float`, `Sparkles`), it is **non-deterministic across parallel render** - replace with frame-derived transforms. Keep texture sizes moderate (<= 2K), and preload via `delayRender` or `useLoader` suspense (Remotion waits on Suspense for ThreeCanvas? Use `useTexture` plus explicit `delayRender` to be safe).

### 4.24 Other renderers inside Remotion

- **Lottie** (`@remotion/lottie`): `<Lottie animationData={json} />` is frame-driven by Remotion; `getLottieMetadata`; fetch JSON in `calculateMetadata`/`delayRender`; restyle colors by editing the JSON or via `direction`/`playbackRate`. Check unsupported AE features (expressions, some effects) before buying assets. dotLottie support via `@remotion/lottie` with `.lottie` decoding in recent versions [K - verify].
- **Rive** (`@remotion/rive` / `<RemotionRiveCanvas>`): supports `effects` [V]. Good for interactive-style character rigs; state-machine inputs must be driven by frame, not user events.
- **Skia** (`@remotion/skia`): GPU-ish 2D with shaders (SkSL) and blur/blend modes; good for gradients/mesh and image filters, deterministic. [K]
- **Paper/Canvas/Pixi**: Pixi usable in a `<canvas>` with manual `app.ticker.stop()` and `app.renderer.render()` per frame; p5 in instance mode with `noLoop()` and `redraw()` keyed to frame; seed `randomSeed(frame)`/`noiseSeed()`. Lower priority than Remotion-native.

---

## 5. Premium component library (design + key code)

Principles: every component (1) takes **frame-relative** timing in props (`startFrame`/`delay`), (2) reads theme tokens, (3) is deterministic, (4) has sensible defaults that already look premium, (5) accepts `rtl`. Put tokens in `theme.ts`:

```ts
export const theme = {
  colors: {bg: '#07070c', fg: '#f5f5f7', mute: '#a1a1aa', accent: '#7c5cff', accent2: '#ff4d8d', good: '#34d399'},
  fonts: {display: 'Satoshi, Inter, sans-serif', body: 'Inter, sans-serif', mono: 'JetBrains Mono, monospace'},
  scale: {xs: 28, sm: 36, md: 52, lg: 84, xl: 140, xxl: 220},
  radius: 28, safe: {top: 0.12, bottom: 0.22, side: 0.07},
};
```

### 5.1 KineticTitle
API: `<KineticTitle text lines? emphasis? variant="mask|rise|blurIn|scramble" start gap align="left|center" rtl />`. Implementation = `SplitText` (4.19) + keyword accent + optional underline path draw + light sweep. Also variants: *scramble* (letters cycle through random glyphs seeded by `random(i+Math.floor(f/2))` before settling), *weight-morph* using variable-font `font-variation-settings: 'wght' ${interpolate(...)}` (e.g., Inter Variable / Roboto Flex), *tracking-in* (letter-spacing from 0.3em to -0.02em; **not for Arabic**).

### 5.2 LowerThird
API: `<LowerThird name title accent start duration side="start|end" />`
```tsx
export const LowerThird: React.FC<{name: string; title: string; start?: number; duration?: number; rtl?: boolean}> = ({name, title, start = 0, duration = 90, rtl}) => {
  const f = useCurrentFrame() - start; const {fps} = useVideoConfig();
  const inP = spring({frame: f, fps, config: {damping: 200}});
  const outP = interpolate(f, [duration - 14, duration], [0, 1], {easing: E.inExpo, extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const w = interpolate(inP, [0, 1], [0, 1]) * (1 - outP);
  return (
    <div dir={rtl ? 'rtl' : 'ltr'} style={{position: 'absolute', bottom: 260, insetInlineStart: 72, display: 'flex', gap: 20, alignItems: 'stretch'}}>
      <div style={{width: 8, borderRadius: 4, background: `linear-gradient(${theme.colors.accent},${theme.colors.accent2})`,
        transform: `scaleY(${inP})`, transformOrigin: 'top'}} />
      <div style={{clipPath: `inset(0 ${(1 - w) * 100}% 0 0)`, padding: '8px 4px'}}>
        <div style={{font: `800 ${theme.scale.md}px ${theme.fonts.display}`, color: theme.colors.fg}}>{name}</div>
        <div style={{font: `500 ${theme.scale.sm * .75}px ${theme.fonts.body}`, color: theme.colors.mute, letterSpacing: rtl ? 0 : '.08em', textTransform: rtl ? 'none' : 'uppercase'}}>{title}</div>
      </div>
    </div>
  );
};
```
(For RTL use `clipPath: inset(0 0 0 X%)` direction flip.) Remotion **Elements** libraries also ship lower thirds/titles/caption styles as installable source - check them before writing from scratch [V]: `npx remotion elements add-library` (4.0.547).

### 5.3 CameraRig and Layer
See 4.10. Extra: `useCamera()` context also lets overlays (captions, HUD) opt-out (they are placed outside the rig), and **camera keyframes from spec**: `camera: [{t:0,x,y,z},{t:2.5,...}]` with per-segment easing.

### 5.4 GrainOverlay / Vignette / FilmLook
`<FilmLook grain vignette halation chroma bloom lut />` bundles 4.4-4.6 in one wrapper placed above scenes and below captions; presets: `clean`, `cinematic`, `vhs`, `neon`. Keep the preset in spec so the whole video shares one grade. 3D LUT approach: SVG `feColorMatrix`/`feComponentTransfer` curves or HtmlInCanvas WebGL LUT sampler for true `.cube` LUTs.

### 5.5 LightSweep / LightLeak
See 4.15. API: `<LightSweep start dur angle target="parent|text" />`, `<LightLeak at dur color />` and plate-based `<LeakPlate src at />` (`<Video src blendMode screen>`).

### 5.6 CounterNumber
```tsx
export const CounterNumber: React.FC<{to: number; from?: number; start?: number; dur?: number; prefix?: string; suffix?: string; locale?: string; decimals?: number}> = ({
  to, from = 0, start = 0, dur = 45, prefix = '', suffix = '', locale = 'en-US', decimals = 0}) => {
  const f = useCurrentFrame();
  const t = interpolate(f, [start, start + dur], [0, 1], {easing: E.outExpo, extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const v = from + (to - from) * t;
  return <span style={{fontVariantNumeric: 'tabular-nums', fontFeatureSettings: '"tnum"'}}>
    {prefix}{new Intl.NumberFormat(locale, {minimumFractionDigits: decimals, maximumFractionDigits: decimals}).format(v)}{suffix}</span>;
};
```
Premium touches: slot-machine digit columns (each digit translateY in a masked column with stagger), color pulse on finish, tick SFX per digit change, tabular nums to avoid jitter. Locale `ar-EG` for Arabic-Indic digits when desired.

### 5.7 MapRoute
Use `/remotion-maps` skill (official; routes, markers, GeoJSON, CesiumJS flyovers) [V]. Roll-your-own: Mapbox/MapLibre static tiles are not frame-deterministic unless you wait for `idle` with `delayRender`; safer: pre-fetch a high-res static map image or vector GeoJSON and render with `d3-geo` into SVG; route draws via `evolvePath`; a marker follows via `getPointAtLength`; camera follows by translating/scaling the map group to keep the head at 40% from the left; add pulse rings (`scale` + `opacity` loops via `f % 45`).

### 5.8 ChartReveal
Build charts as SVG with d3-scale/d3-shape, animate *data* with stagger: bars grow with outExpo, lines draw via `evolvePath`, area fills fade in behind, labels count with `CounterNumber`, gridlines faint (6% white), highlight one series, de-emphasize others (dim to 25%). Choose a **single accent** and gray the rest. Annotate with a callout (line + dot + text). Avoid default chart libraries' tooltips/legends/animations (they use rAF/CSS transitions -> nondeterministic); if using Recharts/visx, set `isAnimationActive={false}` and drive via props.

### 5.9 CaptionTrack
See 3.6. Variants: *karaoke* (color fill progress across word by `(nowMs - fromMs)/(toMs-fromMs)` with `background-clip:text`), *pop* (scale spring per word), *box highlight* (active word gets rounded background pill that **slides** between words - animate pill position using measured layout via `@remotion/layout-utils` measureText), *emoji accents* (spec-driven). Save a style preset per brand in theme.

### 5.10 ParallaxPhoto
API: `<ParallaxPhoto src depthSrc? layers? push="in|out" amount />`. Two modes:
- **Depth-map displacement (single photo + depth PNG):** WebGL fragment shader offsets UV by `(depth - 0.5) * cam.xy * k`; this gives genuine 3D camera move from one image (Ken Burns 2.0). Depth from Depth Anything V2 / MiDaS / Apple Depth Pro run offline; store `depth.png` next to image.
```glsl
uniform sampler2D uImg, uDepth; uniform vec2 uCam; uniform float uK;
varying vec2 vUv;
void main(){ float d = texture2D(uDepth, vUv).r;     // 1 = near
  vec2 uv = vUv + (d - 0.5) * uCam * uK;
  gl_FragColor = texture2D(uImg, clamp(uv, 0., 1.)); }
```
(Edge stretching: inpaint disocclusions by pre-extending the image or limit k to ~0.03.)
- **Layered cut-outs:** segment foreground/midground/background (SAM 2 / rembg / BiRefNet), inpaint the background plate behind foreground (generative fill / LaMa), then stack PNGs in `<Layer depth>` (4.10). Easier, robust, works in plain DOM.

### 5.11 Transition presets
`presets = {pushBlur, zoomThrough, whip, circleReveal, lightLeakCut, glitchCut, slideMask, liquid}` each = `{presentation, timing, overlay?, sfx}` so the spec just names a preset; includes the whoosh SFX id and its timing offset. See 4.14.

### 5.12 Other recommended components
`<Backdrop variant="mesh|shader|grid|aurora">`, `<Card3D>` (CSS perspective tilt + specular highlight following tilt), `<DeviceMockup>` (phone/laptop with screen content as video), `<Callout>` (line-draw leader + label), `<ProgressBar>`, `<Quote>`, `<Logo reveal>` (mask + light sweep), `<Ticker>`, `<Highlighter>` (marker-stroke draw-on behind words with slightly rough SVG path), `<BeatPulse beats[]>` (scale/bloom pulses on spec beat list), `<SFXTrack>`.

---

## 6. AI-generated assets inside code animation; Manim/Motion Canvas; rendering & QA

### 6.1 Compositing AI raster images as layers

- **Style lock:** generate all images with the same model/style reference/seed family; then unify via grade (duotone/LUT) + grain + same shadow logic.
- **Cut-outs:** BiRefNet / rembg / SAM 2 give alpha masks; refine edges (feather 1-2 px, decontaminate color fringe). Save as PNG/WebP with alpha. Render the cut-out in `<Img>`; add contact shadow + rim light (duplicate layer, brightness 2, mask offset).
- **Depth parallax:** see 5.10; Depth Anything V2 produce depth; 2.5D camera. Keep camera movement small (3-5%).
- **Upscale** AI images (Real-ESRGAN/Topaz-like) to >= 2x canvas width if you push-in; otherwise blur/softness reveals itself under motion.
- **Generative backplates:** generate backgrounds with deliberate empty areas where type will sit; run a "text-safe" check by rendering stills.
- **Persistent characters:** keep reference images; avoid text in images (AI gibberish text) - add text in code.

### 6.2 Vector assets (Recraft / vectorization / SVG)
- Recraft V3 outputs real SVG; others: `vtracer`, `potrace`, Illustrator Image Trace. Inline SVG as React components via SVGR (`import X from './x.svg?react'` depends on bundler config; with Remotion webpack use `@svgr/webpack` override) or paste into TSX. Then animate by path ids: draw-on strokes, staggered group reveals, fill gradient swaps.
- Clean: merge paths, round to 1-2 decimals, remove tiny specks, name groups (`#layer-1`) so the agent can target them.
- AI icon sets: generate 6-12 in one batch with the same prompt style, vectorize, normalize stroke width.

### 6.3 Lottie
LottieFiles/AE community assets via `@remotion/lottie`; modify colors by walking the JSON (`c.k` color arrays) to brand palette; preview for unsupported features. Lottie is best for icons/loaders/confetti - not for hero storytelling.

### 6.4 AI video model clips as plates with code overlays
- Generate 5-10 s clips (Veo/Kling/Runway/Luma/Sora-class models); upscale/interpolate if needed; **loop/trim** with `<Video trimBefore durationInFrames playbackRate>` [V].
- Treat as a plate: add grade, grain (hides AI shimmer), vignette, text and graphic overlays in Remotion, **mask text behind subjects** by using a matte (run video matting - RVM / SAM 2 video) as a second `<Video>` layer used as mask for the title - gives the coveted "text behind person" look.
- Keep clips <= 2-4 s on screen; cut on motion; mask seams with transitions + SFX; match frame rate (convert to project fps with `ffmpeg -vf fps=30` or minterpolate) and use `<Video>` with `playbackRate` for speed ramps (speed ramps beat linear slow motion).
- Color-match plates with a per-clip CSS filter or LUT.

### 6.5 Manim / Motion Canvas for math & technical explainers
**Manim (3b1b style) specifics:**
- Pick the right fork: `manimgl` (3b1b, OpenGL, interactive `-w`), ManimCommunity `manim` (stable, docs, Cairo + OpenGL renderer). For an agent, ManimCE has far more public examples.
- Install: `pip install manim` (needs ffmpeg, Cairo, Pango; LaTeX for `MathTex`, e.g. TeX Live basic + `dvisvgm`). Headless CI is fine.
- Render plates for compositing: `manim -qh --fps 30 -t scene.py MyScene` (`-t` = transparent background -> `.mov` ProRes 4444 / use `--format=webm` for alpha, or `--format=png` sequence). `-r 1080,1920` for vertical.
- 3b1b look: background `#000000` or `#0f0f0f`, colors `BLUE_C/YELLOW/TEAL/RED`, `MathTex` with `set_color_by_tex`, `TransformMatchingTex`, `Create/Write/FadeIn(shift=UP)`, `ValueTracker` + `always_redraw` for continuous parameters, `ThreeDScene` with `set_camera_orientation`, `Axes`/`NumberPlane`/`ParametricFunction`, `rate_functions` (`smooth`, `rush_from`, `there_and_back`). Pacing: `self.wait(1)` after each key idea; `run_time` 1-2 s; one idea per scene; progressive reveal; **color consistency = meaning** (same color for same object throughout).
- Audio sync: `manim-voiceover` plugin (TTS-aligned durations) or time scenes against VO word timestamps with `self.wait(until)`; mux with ffmpeg.
- Pipeline: write Manim scenes -> render transparent plate -> import in Remotion `<Video>` (webm alpha plays in Chrome; for the server renderer use ProRes 4444 `.mov` or convert to VP9 alpha webm, check codec support - `<Video>` falls back to OffthreadVideo [V]) -> add captions, grain, sound.
- Python-native alternative for the owner: `Manim` + `numpy/scipy/matplotlib` data -> `NumberPlane` graphs.

**Motion Canvas specifics:** `npm init @motion-canvas/project`; scenes are `makeScene2D(function* (view) {...})`; `yield* all(a(), b())`, `chain`, `sequence(0.1, ...)`, `waitFor`, `createRef`, signals for reactive values (`createSignal`), `Latex` node (MathJax), `Code` node with animated diffs (excellent for code explainers: `code.edit(1.2)\`...\``), `Layout` flexbox, built-in tweening `easeInOutCubic`, `spring`. Audio and timeline editing in the editor; export via the editor's Rendering tab (PNG sequence/ffmpeg) or `@motion-canvas/ffmpeg`. Best unique strength: animated code diffs and live editor; weakness: server-side rendering at scale (Revideo or Remotion).

### 6.6 Rendering and QA

**Deterministic rendering checklist**
- Same input -> same bytes: pin Chrome (Remotion bundles Chrome Headless Shell version), pin fonts (`loadFont` local woff2), seed all randomness, no network at render (download assets into `public/`; remote URLs only with CORS and stable), no `Date`, no CSS animation, no `requestAnimationFrame`.
- Concurrency affects **no** output if code is pure; if you see flicker between runs: search for `useFrame`, `setInterval`, GIFs auto-playing (use `<Gif>`/`<AnimatedImage>` from Remotion), `<video>` raw tags (use `<Video>`), CSS `transition`, `animation`, lottie-web direct, `useEffect` setState chains.
- Run a **determinism test**: render frames 40, 41, 200 twice with different `--concurrency` and compare with `ffmpeg -i a.png -i b.png -lavfi psnr -f null -` (inf = identical) or `compare -metric AE`.

**Frame QA tools**
```bash
# 1) key stills (agent views PNGs)
npx remotion still src/index.ts Episode out/f000.png --frame=0 --props=specs/ep.json
for f in 0 30 75 120 210 330; do npx remotion still src/index.ts Episode out/f$f.png --frame=$f --props=specs/ep.json --gl=angle; done
# 2) contact sheet from a render (1 frame/second, 6 columns)
ffmpeg -i out/ep.mp4 -vf "fps=1,scale=360:-1,tile=6x4" -frames:v 1 out/contact.png
# 3) scene-cut audit (detect unexpected cuts/flashes)
ffmpeg -i out/ep.mp4 -vf "select='gt(scene,0.35)',showinfo" -f null - 2>&1 | grep pts_time
# 4) black frame / freeze detection (static holds!)
ffmpeg -i out/ep.mp4 -vf "blackdetect=d=0.1:pix_th=0.05,freezedetect=n=-60dB:d=0.5" -f null - 2>&1 | grep -E "black_|freeze_"
# 5) loudness
ffmpeg -i out/ep.mp4 -af loudnorm=I=-14:TP=-1:LRA=11:print_format=summary -f null -
# 6) audio/video duration sanity
ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,r_frame_rate,pix_fmt,color_space -of default=nw=1 out/ep.mp4
# 7) golden diff regression between versions
ffmpeg -i old.mp4 -i new.mp4 -lavfi "[0][1]psnr=stats_file=psnr.log" -f null -
```
`freezedetect` is valuable: it flags the "perfectly static hold" cheapness automatically. Also check **banding** in dark gradients (zoom to 300% on a still; add grain/dither; use PNG frames + CRF <= 16).

**Render-time budgets (rule of thumb, 8-core laptop, h264, 1080x1920 @30)**: simple DOM scene 0.05-0.2 s/frame; with SVG filters/grain 0.3-0.6; with motion blur (8 samples) x3-6 on blurred subtree; WebGL shader bg +0.1-0.3 (angle) or +1-3 (swangle, no GPU); R3F with postprocessing 0.5-2. A 45 s video (1350 frames) at 0.4 s/frame / 4 concurrent ~ 2-3 min. Budget: preview at `--scale=0.5 --crf=28 --x264-preset=ultrafast`; finals only after stills approved. Lambda parallelizes (each lambda ~ 20-100 frames) at $0.01/render licensing + AWS compute pennies.

**4K:** compose in 1080 layout and `--scale=2` (3840x2160) to preserve layout math; memory: reduce concurrency to 2-3; use `--image-format=png`? (heavy; jpeg-quality 95 is usually fine at 4K - test banding); h265 `--crf=20` for smaller files, h264 for social. Verify textures >= 2x. Grain size must scale (use px values in the 1080 layout space; scale handles it). Social platforms re-encode anyway: upload 1080x1920 high bitrate (>= 12-16 Mbps) is enough for TikTok/IG; 4K only for YouTube/archival.

**HDR caveats:** Remotion/Chrome rasterizes in 8-bit sRGB; there is no true HDR (PQ/HLG) pipeline. Tagging `bt2020`/10-bit output doesn't create HDR dynamic range; it risks washed colors. Deliver SDR bt709 (`--color-space=bt709`, `yuv420p`). If HDR is required: grade/author in a DaVinci/ffmpeg step from ProRes 4444 masters, or Blender/AE route. 10-bit (`yuv420p10le` with h265) can reduce banding on gradients even in SDR - test player support.

**Color management tip:** specify `--color-space=bt709` and verify playback on QuickTime vs browser (a washed-out look = missing/incorrect tags). Use ProRes master (`--codec=prores --prores-profile=4444` for alpha) then `ffmpeg -c:v libx264 -crf 16 -preset slow -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart`.

---

## 7. Agent instructions (for the "director" Claude Code)

### 7.1 Workflow
1. **Install skills** in the project: `npx remotion skills add` (or `npx create-video@latest --skills` for new). Available: `remotion-best-practices` (router), `remotion-create`, `remotion-markup` (compositions, animation, layout, typography, media, effects, audio, fonts, timing), `remotion-studio`, `remotion-render`, `remotion-maps`, `remotion-elements`, `remotion-captions`, `remotion-saas`, `remotion-interactivity`, `remotion-docs`, `remotion-license`, `remotion-upgrade`, `remotion-multimedia` (Mediabunny). [V] Also available as a Claude Code plugin (`remotion-dev/claude-code-plugin`). Third-party mirrors exist; prefer the official repo `remotion-dev/skills`.
2. **Brief -> script -> VO -> timestamps -> spec.** Produce `specs/*.json` first; validate with zod; print a scene table (id, start, end, type, VO text) and sanity-check durations (Section 3.4 alignment).
3. **Design tokens first** (`theme.ts`): palette (<=5 colors), type pair, radius, easing set, grain/vignette preset. Do not start coding scenes before tokens.
4. **Build scenes from the component library** (Section 5). Prefer composition over bespoke code; if a needed component is missing, create it in `components/` with props + defaults, then reuse.
5. **Stills-driven iteration**: after each scene, render stills at (a) first frame after entrance completes, (b) mid-motion, (c) last frame before exit. View them. Critique against the Premium Checklist (7.3). Fix.
6. **Motion preview** at `--scale=0.5` low quality; extract contact sheet; run freeze/black/scene detect; check audio levels.
7. **Final render** with locked settings (Section 3.8); verify with ffprobe; copy deliverables + the spec + the git SHA.

### 7.2 Pitfalls (hard rules)
- **No CSS `transition`, `animation`, `@keyframes`, Tailwind `animate-*`/`transition-*` classes** - they run on wall-clock, not frame. Remove them from any pasted snippet.
- **No `Math.random()`**, no `Date.now()`, no `new Date()` in render path; use `random('seed')` from `remotion`.
- **No `useFrame`** (R3F) and no `requestAnimationFrame`/`setInterval`/`setTimeout` driven visuals.
- **`useEffect` is for side effects such as data loading or canvas paint keyed to `frame`** - never accumulate state over time (`setCount(c=>c+1)`), because frames render out of order and in parallel.
- **Async data/fonts/images/GLTF**: wrap in `delayRender()` / `continueRender()` or use Remotion's `<Img>`, `<Video>`, `loadFont`; otherwise frames render before assets are ready (blank/fallback font frames).
- **Use Remotion components** `<Img>`, `<Video>`/`<Audio>` from `@remotion/media`, `<Gif>`, `<AnimatedImage>`; not raw `<img>`, `<video>`, `<audio>` (no frame sync).
- **`<Sequence>` resets `useCurrentFrame()`** to local time; pass absolute frames through props if needed; inside `<ThreeCanvas>` use `layout="none"`.
- **`interpolate` input ranges must be strictly increasing**; always clamp (`extrapolateLeft/Right: 'clamp'`) unless wanted.
- **`spring` needs `fps`** and `frame` possibly negative before delay -> clamp (springs handle negative as 0 but your math may not).
- **Don't hand-count frames in components.** Derive from spec seconds, fps, and `sec()` helper.
- **Transitions shorten timeline** (Section 3.4); re-check captions/VO alignment after adding transitions.
- **Backdrop-filter/large blur/feTurbulence** at 4K destroys render times - budget and pre-render.
- **Stale APIs:** this ecosystem moves weekly (4.0.545 -> 4.0.549 in a few weeks: motion blur, effects, whisper CLI, Elements). When unsure: run `/remotion-docs` or fetch `https://www.remotion.dev/docs/<topic>.md` rather than guess. `<OffthreadVideo>` -> `<Video>` from `@remotion/media`; `<CameraMotionBlur>`/`<Trail>` -> `<HtmlInCanvasMotionBlur>`; `useVideoTexture` deprecated; `trimAfter` deprecated -> `durationInFrames` [V].
- **Version pinning:** all `remotion` and `@remotion/*` packages must be the *exact same version* (no `^`). `npx remotion upgrade` upgrades together.
- **Arabic:** never char-split, never letter-spacing, always verify with stills (3.7).
- **Chrome-only features** (HtmlInCanvas) are experimental; keep a fallback path (`disabledInPreview`, DOM-only look) if the build must be stable; pin the Chrome via Remotion's version.
- **Memory:** many `<Video>` layers with 4K sources blow RAM - transcode plates to 1080p.
- **Don't screenshot the Studio to evaluate** - render stills via CLI for exact output.

### 7.3 Premium checklist (agent self-review per scene)
1. Is there a clear **focal point** and 3 levels of type hierarchy? Not centered by default? Within safe zones?
2. Background has **gradient/noise/light**, not a flat fill? Grain + vignette present?
3. Is there **camera/depth** (parallax, push-in, DOF)? No frozen frame longer than 0.4 s (moving hold)?
4. Easing is **named** (no linear)? Entrances ease-out, exits ease-in-faster? Stagger present? Only one hero motion at a time?
5. **Motion blur** on fast moves? Shadows layered and consistent in direction?
6. Assets stylistically **unified** (grade/tint/shadow)? No emoji/clip-art?
7. Transition choice motivated; whoosh + hit SFX placed; music ducked; room tone present; loudness ~ -14 LUFS?
8. Captions: word-level, <=5 words, safe zone, legible over background (shadow/stroke/plate)?
9. Cuts land on VO/beat boundaries (checked at 2-4 frames ahead)?
10. Contact sheet looks like a **consistent system** (same palette, same type, same motion language)?

### 7.4 Prompt skeleton the director should use for sub-tasks
"Implement `<Component>` in `src/components`, deterministic (no CSS animation/Math.random/useFrame), props `{...}`, use `E.outExpo` etc. from `lib/easing`, tokens from `theme`. Then render stills at frames [a,b,c] via `npx remotion still`, view them, and iterate twice before reporting."

### 7.5 Minimal end-to-end scaffold commands
```bash
npx create-video@latest --blank --skills   # or: npm create video@latest ; then: npx remotion skills add
cd my-video && npm i zod @remotion/transitions @remotion/captions @remotion/media @remotion/noise \
  @remotion/paths @remotion/shapes @remotion/motion-blur @remotion/google-fonts @remotion/layout-utils \
  @remotion/three three @react-three/fiber @react-three/drei @react-three/postprocessing @remotion/lottie
npx remotion whisper install <model>      # lists with: npx remotion whisper ls  (4.0.546+) [V]
npx remotion whisper transcribe public/audio/vo.wav public/captions.json   # arg order: check --help
npx remotion studio
npx remotion render Episode out/ep.mp4 --props=specs/ep.json --gl=angle --crf=16 --color-space=bt709
```
(Pin all `@remotion/*` to identical versions; `create-video` does this.)

---

## 8. Sources

Fetched and verified this session:
- Remotion agent skills: https://www.remotion.dev/docs/ai/skills
- Remotion License & pricing: https://www.remotion.dev/docs/license/pricing.md (and https://www.remotion.dev/docs/license, license quiz https://www.remotion.dev/license/quiz)
- TransitionSeries: https://www.remotion.dev/docs/transitions/transitionseries
- Captions overview: https://www.remotion.dev/docs/captions
- Motion blur overview: https://www.remotion.dev/docs/motion-blur/
- HtmlInCanvasMotionBlur: https://www.remotion.dev/docs/motion-blur/html-in-canvas-motion-blur
- HTML-in-canvas: https://www.remotion.dev/docs/html-in-canvas ; examples https://github.com/remotion-dev/html-in-canvas
- CLI render flags: https://www.remotion.dev/docs/cli/render
- Elements: https://www.remotion.dev/docs/elements ; libraries https://www.remotion.dev/elements/libraries
- Effects: https://www.remotion.dev/docs/effects ; library https://www.remotion.dev/effects
- Release notes (v4.0.549, 7 Dec): https://github.com/remotion-dev/remotion/releases
- `<Video>` (@remotion/media): https://www.remotion.dev/docs/media/video
- Whisper CLI: https://www.remotion.dev/docs/cli/whisper
- @remotion/three: https://www.remotion.dev/docs/three
- calculateMetadata: https://www.remotion.dev/docs/calculate-metadata
- Skills repo / plugin (via search results): https://github.com/remotion-dev/skills , remotion-dev/claude-code-plugin ; guide https://www.tella.com/blog/how-to-use-remotion-agent-skills-with-claude-code ; mirrors https://skills.sh , https://smithery.ai/skills/remotion-dev/remotion-best-practices
- Remotion vs Motion Canvas (official): https://www.remotion.dev/docs/compare/motion-canvas
- Third-party comparisons (low confidence; Revideo status claim unverified): https://www.pkgpulse.com/guides/remotion-vs-motion-canvas-vs-revideo-programmatic-video-2026 , https://autoae.online/blog/revideo-vs-remotion-2026 , https://www.wireflow.ai/blog/best-remotion-alternatives-in-2026 , https://beginnersinai.org/remotion-vs-motion-canvas-vs-manim/ , https://www.buildwithmatija.com/blog/remotion-vs-motion-canvas-code-driven-video

From established knowledge (not re-fetched this session; verify exact signatures with `/remotion-docs`):
- @remotion/noise https://www.remotion.dev/docs/noise ; @remotion/paths https://www.remotion.dev/docs/paths ; @remotion/shapes https://www.remotion.dev/docs/shapes ; @remotion/lottie https://www.remotion.dev/docs/lottie ; @remotion/skia https://www.remotion.dev/docs/skia ; @remotion/media-utils https://www.remotion.dev/docs/media-utils ; @remotion/layout-utils https://www.remotion.dev/docs/layout-utils ; fonts https://www.remotion.dev/docs/fonts ; Lambda https://www.remotion.dev/docs/lambda ; Docker/Linux https://www.remotion.dev/docs/miscellaneous/linux-dependencies ; renderMedia https://www.remotion.dev/docs/renderer/render-media ; custom transitions https://www.remotion.dev/docs/transitions/presentations/custom
- Manim Community https://docs.manim.community ; 3b1b manim https://github.com/3b1b/manim ; Motion Canvas https://motioncanvas.io ; Revideo https://github.com/redotvideo/revideo ; GSAP https://gsap.com (free incl. plugins) ; Theatre.js https://www.theatrejs.com ; R3F https://r3f.docs.pmnd.rs ; Poly Haven HDRIs https://polyhaven.com ; Inigo Quilez palettes/shaders https://iquilezles.org ; Depth Anything V2 https://github.com/DepthAnything/Depth-Anything-V2 ; BiRefNet https://github.com/ZhengPeng7/BiRefNet ; SAM 2 https://github.com/facebookresearch/sam2

Honesty note: this session did not reach 25 distinct fetched sources (about 14 fetched/searched). Items tagged [K] are well-established but unverified against the Dec 2026 docs; sections on Lambda commands, custom transition presentation prop names, `@remotion/noise` signatures, and dotLottie support should be confirmed through `/remotion-docs` before being encoded into a skill.

---

## Production test log: POC `poc-shot-length` (2026-12-10)

| ID | Claim | Value | Tag | Source |
|---|---|---|---|---|
| C-09-001 | remotion-kit `Kicker` used Latin face + `letter-spacing: 0.32em` for any text, breaking Arabic joins | fixed: Arabic detected → Arabic face, spacing 0, `dir=rtl`, line mirrored | [T·V1·2026-12] | src/scenes.tsx, canary stills in projects/poc-shot-length/qc/stills |
| C-09-002 | `KineticTitle` defaulted to LTR + Latin face when `rtl` was not passed (TitleScene subtitle) | fixed: direction auto-detected from text; mask padding 0.28 em for Arabic | [T·V1·2026-12] | src/components/KineticTitle.tsx |
| C-09-003 | Caption box bottom in 9:16 sat at y≈1590, outside the 9:16 text box (y ≤ 1440) and Reels' 420 px UI band | fixed: portrait paddingBottom 330u → 490u | [T·V1·2026-12] | src/components/CaptionTrack.tsx; skills/color-typography defaults |
| C-09-004 | Full 9:16 render of a 42 s, 1264-frame episode with HtmlInCanvasMotionBlur on title scenes, CPU swangle, concurrency 50 % | see render.log in the POC (wall time) | [T·V2·2026-12] | projects/poc-shot-length/edit/renders/render.log |
| C-09-005 | `createTikTokStyleCaptions` grouping by time alone can merge the end of one sentence with the start of the next on one page | observed «عشر ثوان. بعد» | [T·V1·2026-12] | POC still f590 (open issue) |
