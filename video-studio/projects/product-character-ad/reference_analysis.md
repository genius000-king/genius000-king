# Reference breakdown — vertical CG product-character spot (35.4 s)

Source: a clip the user supplied. It is a 9:16 portfolio piece by a 3D artist (the end card credits "Directed & Animated by peterpongo"). We study its **craft**. We do not copy its robot design, brand or music: those are the author's.

**Measured technical facts**
- Video: 720×1280, 30 fps, HEVC, BT.709.
- Audio: AAC 44.1 kHz stereo, integrated −13.7 LUFS, LRA 8.3 LU.
- Cuts were detected with ffmpeg `scdet` plus per-frame histogram and luma differences.

## 1. Structure and edit (timecodes in seconds)

| # | In–Out | Length | Shot | Notes |
|---|---|---|---|---|
| 1 | 0.00–3.57 | 3.57 | **One-take overture.** Medium-wide on the worktop, then three whip moves (0.17–0.40, 1.03–1.10, 1.87–2.07) into a close-up of the face. | The face cycles burst → ring pulse → concentric rings → squint "=". Each whip lands on a face change. |
| 2–8 | 3.57–7.13 | ≈0.43 each | **Beat montage.** 7 hard cuts, one per beat (~140 BPM). The "+" expression grows to a big cross, then the eyes "+ +". | Angles: low table-level macro, dutch 20–30°, top-down. Every cut changes angle by more than 45°. |
| 9 | 7.13–9.37 | 2.23 | **Ultra-wide room.** The robot rides a robot vacuum across a living room. | A scale gag: the only wide shot in the first half. It opens the world. |
| 10 | 9.37–13.33 | 3.97 | **Macro hold.** The face shows a waveform (it hums). A 3D goldfish swims *out of the screen* into real space. | The one "wow" in the middle. The screen breaks into reality. |
| 11 | 13.33–15.00 | 1.67 | Bead curtain by a window, greenery outside. The robot peeks through. | Refraction sparkle; a cool–green accent. |
| 12 | 15.00–16.63 | 1.63 | Kitchen, round wooden stool, face "sparkle". | 1 bar. |
| 13 | 16.63–18.30 | 1.67 | Glass-block wall with blue light; spinning star face; a light flicker at 17.0–18.2. | The flicker foreshadows the next beat. |
| 14 | 18.30–28.70 | 10.40 | **Locked-off hero.** Centred on a worktop. Brand wordmark flanks it. At 19.6 the music drops out. A human shadow crosses the wall (≈21–22). The face goes dark and the robot freezes ("alive only when nobody looks"). At ≈24.1 the music returns: "time to boogie" and a dance on the beat. | The story beat: a breath, a gag, then the payoff. |
| 15 | 28.70–35.42 | 6.72 | Black end card: credit, glitch-typed logo, sub-bass hit at 31.8, tail. | Too long for an ad: viewers drop off. |

**Rhythm**
- Shot 1: one shot, three whips.
- Shots 2–8: one cut per beat.
- Shots 9–13: one cut per bar (≈1.67 s = 4 beats at ~144 BPM).
- Shot 14: a 10-second hold.

This is **accelerate → cruise → stop → release**. Average shot length outside the overture and the hero hold is ≈1.4 s.

## 2. Music and sound

**Track**
- Funk / boogie, ~140–144 BPM, bright: spectral centroid ≈2.6–3.0 kHz in the dense part.
- Melodic and formant bands sit at 0.5–2 kHz, which suggests a vocal or talk-box hook.

**Arrangement used as story**
- 0–19.5 s: full groove.
- 19.6–24.1 s: near silence, −30 to −43 dB RMS. This is the human-shadow gag.
- 24.1 s: groove returns.
- 31.3–31.7 s: a hard gap, then a sub-bass impact (−9 dB RMS) on the logo.
- Then the tail.

**Sync**
- Strong onsets fall at 3.60, 4.48, 5.35, 6.00, 6.63, …
- Montage cuts fall on 3.57 / 4.00 / 4.43 / 4.87 / 5.30 / 5.77 / 6.60 / 7.13, each within one or two frames of a beat.

**Loudness:** −13.7 LUFS, which is loud and social-ready.

## 3. Light

**Key: a low, warm sun.** It reads as 3500–4500 K, raking at ≈20–30° through blinds and foliage. It throws **hard-edged gobo patterns** on cream plaster and wood. The light is the production value.

**Fill: cool sky bounce.**
- Shadows are blue-grey and **lifted, not crushed** (luma p5 ≈ 100/255 in day shots).
- Highlights roll off softly and never clip into the product.

**Practicals**
- The face LEDs are white emissive dots with a slight bloom.
- The glass-block shot is the only cool-dominant set.

## 4. Texture and design

**Hero**
- A matte / satin red plastic: RGB ≈ (195, 19, 44), a soft clearcoat sheen, small bevels everywhere.
- A perforated grille whose holes double as the dot-matrix display.
- Designer-toy proportions.

**One-colour rule**
- The hero colour fills **6–28 %** of the frame.
- The rest of the world is warm neutral: mean saturation 63–92 out of 255. That is cream plaster, oak, terrazzo and linen.
- Small complementary accents (blue ceramics, rainbow art) appear only in the out-of-focus background.

**Real-scale clean interiors** (Japandi / Scandinavian), with real materials: wood grain, lime plaster, glass block, bead curtain.

## 5. Camera

**Format:** native 9:16. The hero is framed vertically, and the head and display sit in the top third.

**Lens and focus**
- Medium-tele close-ups with **very shallow focus**: foreground and background both soft.
- One ultra-wide for scale.

**Angles:** table-level eye line, dutch angles in the montage, top-down inserts.

**Movement**
- Handheld micro-shake.
- **Whip pans as transitions**, with heavy motion blur.
- Locked-off only for the hero and story beat. Stillness is saved for the moment that matters.

## 6. Direction: why it works

1. **The product is the character.** The face display replaces dialogue and gives a full emotional range from about a dozen glyphs.
2. **One colour = recall.** You remember "the red one" after one view.
3. **Light sells reality.** The sun gobo makes CG feel photographed.
4. **A story beat inside an ad.** The "alive only when nobody looks" gag gives a reason to watch to the end.
5. **Music arrangement = edit plan.** The drop *is* the gag, and the return *is* the payoff.

## 7. Critique: what we would do better

- **Middle (7–18 s) is a tour of pretty rooms with no escalation.** Each location should raise the stakes or add a new ability.
- **The end card is 6.7 s of black.** In an ad that is dead air. Logo + line in ≤2.5 s, on the product.
- **Brand appears late and small.** Put the product name on screen early (by ≈3 s) without covering the hero.
- **Watermark clutter** on every frame: none in ours.
- **No sound design on the character** is audible under the track (servo, clicks, LED ticks). Adding a signature sound gives the character a voice.

## 8. What we keep as rules for our spot

- 9:16, 24–30 s. One continuous-take hook (≤3.5 s) with whips on the beat.
- A beat-locked montage, one cut per beat, for about 3 s.
- Cuts per bar for the world, then a **music drop for a story gag**, then the payoff.
- One saturated hero colour in a warm-neutral world. A raking sun with gobo shadows. Lifted cool shadows.
- Shallow focus, table-level camera, handheld micro-noise, motion-blurred whip transitions.
- A face/expression system made of simple glyphs. Never on-screen text rendered by a model; all text is composited.
- An original character, product, music and brand.
