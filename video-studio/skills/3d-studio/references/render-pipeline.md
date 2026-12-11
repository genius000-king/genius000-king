# Render pipeline: budget, preview, render, without wasting the user's time

## Budget first, in hours, then let the user choose
1. Build the heaviest shot. Render ONE frame at the final settings and time it.
2. `python3 scripts/budget.py --sec <measured> --at 540x960 --spp 28 --workers 2 --frames <total> --reuse <n> --holds <n>`
3. Tell the user the options, for example: "full quality 4.1 h · 75 % res 2.3 h · half res upscaled 1.0 h". Let them pick before you start.

**Measured in this container** (CPU only, 4 cores, Cycles + OIDN):
| Settings | Time |
|---|---|
| 540×960, 28 spp, bounces 4/2/2, adaptive 0.03, motion blur 0.5, 2 workers × 2 threads | 45 s per frame per worker = **22.5 s effective** |
| 270×480, 6 spp flipbook | ≈ 2–3 s per frame |
| 1280×720, 10 spp + OIDN (pyramid exteriors) | fine for wide shots; upscaled to 1080p in the finish |

EEVEE is not available without GL, so Cycles CPU is the engine.

## Full-length flipbook before final pixels
- Render the **whole film** at 270×480, 6 spp, step 2. For 35 s that is about 15 min.
- Encode it with the score and send it to the user. Timing, framing and story get fixed here.
- In the robot ad, a whip landed 4 frames off the beat and the first frame cut off the head. Both were caught only after the final render had started, which forced restarts. A flipbook would have caught them in minutes.

## Final render
- **Settings that held up:** samples 28, adaptive threshold 0.03, denoise OIDN BALANCED, bounces max 4 / diffuse 2 / glossy 2, `use_persistent_data=True`, motion blur 0.5, PNG 8-bit, threads 2 per worker.
- **Workers.** Run two processes, one forward and one with `reverse=True`, over the same range. `render_loop` claims each frame with a 0-byte file, so they meet in the middle with no coordination.
  - After a crash, delete the 0-byte files and restart.
  - To redo a range, delete those PNGs and restart only the affected worker.
- **Holds.** Frozen beats on a locked camera go into the `holds` map. They are not rendered; `finish.py --holds` copies them with fresh grain.
- **Reuse.** Copy unchanged frames from an earlier render. Re-render the last ~4 frames before the first new or changed key: Bezier handles there change even if the earlier keys didn't.
- **Background, but never silent.** Run workers in the background with logs, and report progress (frames done, s/frame, ETA). Send preview clips of finished sections (`finish.py` on a sub-range) while the rest renders.
- **Resolution strategy.** Render 540×960 or 720×1280, then Lanczos + light unsharp to 1080×1920 in the finish. Detail holds up because bloom, grain and halation are added at the final size.
- **Versioning.** `renders/<name>_vNNN/frames/`. Never render over a delivered version.

## Disk and process hygiene
- 840 PNG frames at 540×960 are about 0.6 GB. Delete flipbooks once they are approved.
- Stop only processes you started, by their PID.
- Check that `ps` shows no stray Blender before you start new workers.
