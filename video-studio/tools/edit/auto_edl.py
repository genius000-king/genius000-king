#!/usr/bin/env python3
"""auto_edl.py - worked example: VO (word timestamps) + b-roll dir + music BPM -> EDL JSON for assemble.py.
Usage: python auto_edl.py words.json broll_dir music.wav vo.wav out_edl.json [--bpm 120] [--fps 30] [--asl 3.5] [--seed 7]
Algorithm: see research/03-editing-montage.md section 10. Tested: python 3.13, numpy 2.5, ffmpeg 6.1.1."""
import json, sys, glob, random, subprocess, argparse, math

ap = argparse.ArgumentParser()
for a in ("words", "broll", "music", "vo", "out"): ap.add_argument(a)
ap.add_argument("--bpm", type=float, default=120); ap.add_argument("--fps", type=int, default=30)
ap.add_argument("--asl", type=float, default=3.5); ap.add_argument("--seed", type=int, default=7)
ap.add_argument("--w", type=int, default=1280); ap.add_argument("--h", type=int, default=720)
a = ap.parse_args()
fps = a.fps; F = lambda t: round(t * fps)            # seconds -> integer frames (single rounding)
rnd = random.Random(a.seed)
words = json.load(open(a.words))
vo_len = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.vo], capture_output=True, text=True).stdout)
total_f = F(vo_len)

# 1. sentence boundaries = silence gap >= 0.3 s between words (+ end of VO)
bounds = [0.0]
for w0, w1 in zip(words, words[1:]):
    if w1["start"] - w0["end"] >= 0.3: bounds.append(round((w0["end"] + w1["start"]) / 2, 3))   # cut inside the pause
bounds.append(vo_len)
onsets = [w["start"] for w in words]

# 2. beat grid (known BPM; first downbeat at t=0). 1 beat = fps*60/bpm frames, accumulated as float
beat = 60.0 / a.bpm
def snap_beat(t, tol):
    k = round(t / beat); tb = k * beat
    return tb if abs(tb - t) <= tol else None

# 3. visual-change schedule
cuts = [0.0]; t = 0.0
while t < vo_len - 1.0:
    dt = min(max(rnd.lognormvariate(math.log(a.asl), 0.35), 1.2), min(2 * a.asl, 4.5))   # b-roll sources are 6 s (in=1.0)
    c = t + dt
    near = min(bounds, key=lambda b: abs(b - c))            # prefer a sentence/pause boundary within +-0.6 s
    if abs(near - c) <= 0.6: c = near
    else: c = min(onsets, key=lambda o: abs(o - c)) - 2 / fps   # else 2 frames before a word onset
    sb = snap_beat(c, 0.25)                                     # then a beat within +-0.25 s; picture leads by 2 frames
    if sb is not None: c = sb - 2 / fps
    c = max(c, t + 0.8)
    if c >= vo_len - 0.8: break
    cuts.append(c); t = c
cuts.append(vo_len)
cut_f = [F(c) for c in cuts]; cut_f[-1] = total_f

# 4. assign b-roll: no immediate reuse, fewest-used first, deterministic
clips = sorted(glob.glob(a.broll + "/*.mp4"))
used = {c: 0 for c in clips}; last = None; seq = []
for i in range(len(cut_f) - 1):
    cand = sorted((c for c in clips if c != last), key=lambda c: (used[c], rnd.random()))
    pick = cand[0]; used[pick] += 1; last = pick; seq.append(pick)

# 5. transitions: hard cut by default; every 4th cut that lands on a sentence boundary = 8-frame slide; every 7th = 12-frame fade
edl = {"fps": fps, "width": a.w, "height": a.h, "clips": [], "vo": {"src": a.vo, "start": 0, "gain_db": 0},
       "music": {"src": a.music, "gain_db": -20, "duck_db": 12}}
n = len(seq); starts_f = cut_f[:-1]; durs_f = [cut_f[i + 1] - cut_f[i] for i in range(n)]
xf = []
for i in range(n - 1):
    x = ("fade", 12) if (i + 1) % 7 == 0 else (("slideleft", 8) if (i + 1) % 4 == 0 else ("cut", 0))
    xf.append(x)
for i in range(n):
    # xfade eats frames: extend each clip by the transition frames of the cut that follows so VO sync is preserved
    ext = xf[i][1] if i < n - 1 else 0
    c = {"src": seq[i], "in": 1.0, "dur": (durs_f[i] + ext) / fps, "mute": True,
         "zoom": [1.0, 1.12] if i % 2 == 0 else [1.12, 1.0]}
    if i < n - 1: c["transition"] = {"type": xf[i][0], "dur": xf[i][1] / fps}
    edl["clips"].append(c)
json.dump(edl, open(a.out, "w"), indent=1)
print(f"{'#':>2} {'start_f':>7} {'dur_f':>5} {'clip':<8} {'transition->next':<16} zoom")
for i, c in enumerate(edl["clips"]):
    tr = c.get("transition", {}); tt = f"{tr.get('type','-')}/{round(tr.get('dur',0)*fps)}f" if tr else "-"
    print(f"{i:>2} {starts_f[i]:>7} {durs_f[i]:>5} {seq[i].split('/')[-1]:<8} {tt:<16} {c['zoom']}")
print("total frames", total_f, "= %.3f s" % (total_f / fps), "| shots", n, "| ASL %.2f s" % (vo_len / n))
