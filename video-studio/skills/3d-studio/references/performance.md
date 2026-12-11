# Performance: a character that feels alive, locked to the beat

## Beat grid first
- **Frames per beat** = fps × 60 / BPM. At 24 fps and 144 BPM that is **10 frames**, so a bar is 40 frames. Pick the BPM to make this an integer: 120 BPM → 12 f, 144 → 10 f, 160 → 9 f.
- Write the beat sheet in **frame numbers**. In the robot ad, downbeats fell at f35 + 10k and the drop landed on f35 together with whip 1.
- Hits land **on** the beat frame. The recovery lands by +5 (half a beat).
- **Story structure that works for 20–40 s ads:**
  1. Hook: a one-take ≤ 3.5 s with whips on the beat.
  2. A per-beat montage of about 6 cuts.
  3. A per-bar world section.
  4. A **music drop for the story gag** (the reference used 4.5 s).
  5. The payoff, with the groove back and bigger.
  6. A short end card on the product, ≤ 2.5 s with logo and line. Black-card endings are dead air.

## Acting with keys (numbers that worked)
| Element | Frames | Notes |
|---|---|---|
| Anticipation | 3–4 | dip the opposite way before a big move |
| Main move / whip | 4–6 | most of the travel in the middle (Bezier, AUTO_CLAMPED) |
| Overshoot | 2–4 | 5–10 % past the target |
| Settle | 3–5 | back to the target |
| Head / secondary lag | 2 | `Performer(late=("roll", "hyaw", "p3"), lag=2)` |
| Blink | 4 | open 0.5 → 0.1 → 0.4 → 0.9 |
| Glance | 6–10 | eyes first (face glyph), head 2 f later |
| Hold | ≥ 8 | re-key both ends (`Performer.hold`) so Bezier doesn't drift |

- **Sticky keys.** `Performer.key(f, yaw=70)` changes only the joints you name and keeps the rest. A beat then reads like a sentence.
- **Sleep → wake.** Droop with the face down and display off, then a power-on ring sweep, a sleepy slit, anticipation, a rise with overshoot, and wide eyes on the first whip.
- **"Mechanical" is the main critique.** It comes from equal timing, linear motion, everything moving together and no holds. Vary the intervals, lag the head, hold before big moves, and let the face lead emotions.

## Check poses with forward kinematics before keying
A pose named "lean toward camera" moved the head *backwards* in reality. Verify with a 20-line numpy FK of the rig: pivot offsets and axes, then head position and face direction. Grid-search poses for a target such as "head 10 cm forward, face 60° down".
```python
def fk(yaw, p1, p2, p3, roll, hyaw):           # robot example: z-yaw, x-pitches, y-roll, z-head-yaw
    M = Rz(yaw); p = [0, 0, .06] + M @ [0, 0, .034]
    M = M @ Rx(p1); p += M @ [0, 0, .086]; M = M @ Rx(p2); p += M @ [0, 0, .070]
    M = M @ Rx(p3); p += M @ [0, 0, .014]; M = M @ Ry(roll); p += M @ [0, 0, .016]; M = M @ Rz(hyaw)
    return p + M @ [0, 0, .058], M @ [0, -1, 0]     # head centre, face direction
```
- Total pitch p1 + p2 + p3 > 0 tilts the face down on that rig (sleep was +96°).
- Head yaw applied after the pitches mixes the axes. Test it; don't reason it out.

## Expression system (product = character)
- A dot-matrix or LED face replaces dialogue: about 12 glyphs give a full range.
  - Eyes, with open amount and look offset.
  - Blink.
  - Happy arcs.
  - Heart (with a beat pulse).
  - Ring sweep (boot).
  - Equaliser bars (music).
  - Surprised "o", bulb (full disc), letters (a 5×7 font for the brand).
- Generate per-frame PNGs from numpy masks (`examples/faces_seq.py`). Use hard edges, because LEDs don't anti-alias.
- Drive the emissive material with an image texture, `source='SEQUENCE'`, with `image_user.frame_duration = last_frame`, `use_auto_refresh=True`, Closest interpolation, Non-Color.
- **The face leads.** Change the glyph on the beat, and let the body follow 2 frames later.

## Gag patterns that suit a product character
- **Alive only when nobody looks.** The music stops; a light switches on (CONSTANT key) or a human shadow passes; the character freezes into an "ordinary object" pose (desk lamp: face down, full-disc glyph). Light off, eyes peek, relief, then the music returns bigger.
  - The freeze is a **hold**: one rendered frame on a locked camera.
- **Chasing a leaf shadow.** Sway the plant gobo with rotation NOISE limited to a frame range. The character tracks and pecks the shadow, then gets caught by the camera with a whip-back and a surprised glyph.
- **Sunflower.** In a time-lapse, the character turns to follow the sun. Use stepped keys (CONSTANT, at fractional frames + 0.5) for a time-lapse feel.
