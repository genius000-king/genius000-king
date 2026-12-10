#!/usr/bin/env python3
"""lipsync.py - audio -> viseme timeline JSON at a given fps (Rhubarb Lip Sync wrapper).

Usage:
  python3 lipsync.py AUDIO [-o out.json] [--fps 24] [--lang en|ar|auto|...]
                     [--dialog transcript.txt] [--step 2] [--min-hold 2]
                     [--lead 1] [--shapes GHX] [--rhubarb /path/to/rhubarb]

Rhubarb binary lookup: --rhubarb, $RHUBARB_BIN, `rhubarb` on PATH.
Download: https://github.com/DanielSWolf/rhubarb-lip-sync/releases (Linux zip; the `res/`
dir must stay next to the binary). Tested with Rhubarb 1.14.0.

Recognizer: English -> pocketSphinx (optionally with --dialog), anything else -> phonetic
(language independent, less precise). `--lang auto` = pocketSphinx if --dialog given or
lang startswith 'en', else phonetic.

Output JSON:
{ "fps":24, "step":2, "durationSec":5.01, "durationFrames":121, "recognizer":"phonetic",
  "cues":[{"start":0.0,"end":0.14,"value":"X"}, ...],          # raw Rhubarb cues
  "frames":[{"f":0,"shape":"X"}, ...],                          # one entry per video frame
  "runs":[{"from":0,"to":3,"shape":"X"}, ...]                   # run-length, easiest to consume
}
Post-processing (all optional, tunable): `lead` frames shift mouth earlier than audio
(default 1; audio is perceived late), `step` quantises changes to every N frames (2 = "on twos"),
`min_hold` removes blips shorter than N frames by merging into the longer neighbour.
Stdlib only (needs ffmpeg for non-WAV input).
"""
import argparse, json, math, os, shutil, subprocess, sys, tempfile

def find_rhubarb(explicit=None):
    for c in (explicit, os.environ.get("RHUBARB_BIN"), shutil.which("rhubarb")):
        if c and os.path.isfile(c) and os.access(c, os.X_OK):
            return c
    sys.exit("rhubarb binary not found: pass --rhubarb or set RHUBARB_BIN")

def to_wav(src, tmp):
    if src.lower().endswith(".wav"):
        return src
    out = os.path.join(tmp, "in.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-ac", "1", "-ar", "16000", out], check=True)
    return out

def run_rhubarb(rb, wav, recognizer, shapes, dialog):
    cmd = [rb, "-f", "json", "-q", "-r", recognizer, "--extendedShapes", shapes]
    if dialog and recognizer == "pocketSphinx":
        cmd += ["-d", dialog]
    cmd.append(wav)
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        sys.exit("rhubarb failed: " + p.stderr[-500:])
    return json.loads(p.stdout)

def cues_to_frames(cues, fps, n_frames, lead, step, min_hold):
    # sample each frame at its centre time; shift earlier by `lead` frames
    def shape_at(t):
        lo, hi = 0, len(cues) - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if cues[mid]["end"] <= t: lo = mid + 1
            else: hi = mid
        return cues[lo]["value"]
    frames = []
    for f in range(n_frames):
        fs = (f // step) * step                      # hold on `step`s
        t = (fs + lead + 0.5) / fps
        frames.append(shape_at(t))
    # merge runs shorter than min_hold into the longer neighbour
    def runs_of(fr):
        r = []
        for i, s in enumerate(fr):
            if r and r[-1][2] == s: r[-1][1] = i + 1
            else: r.append([i, i + 1, s])
        return r
    changed = True
    while changed and min_hold > 1:
        changed = False
        r = runs_of(frames)
        for i, (a, b, s) in enumerate(r):
            if b - a < min_hold and len(r) > 1:
                prev = r[i - 1] if i > 0 else None
                nxt = r[i + 1] if i + 1 < len(r) else None
                cand = [x for x in (prev, nxt) if x]
                tgt = max(cand, key=lambda x: x[1] - x[0])
                for k in range(a, b): frames[k] = tgt[2]
                changed = True
                break
    return frames

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("audio"); ap.add_argument("-o", "--out")
    ap.add_argument("--fps", type=float, default=24)
    ap.add_argument("--lang", default="auto")
    ap.add_argument("--dialog"); ap.add_argument("--rhubarb")
    ap.add_argument("--shapes", default="GHX", help="extended shapes to use ('' = A-F only)")
    ap.add_argument("--step", type=int, default=2); ap.add_argument("--min-hold", type=int, default=2)
    ap.add_argument("--lead", type=int, default=1)
    a = ap.parse_args()
    rb = find_rhubarb(a.rhubarb)
    rec = "pocketSphinx" if (a.lang.startswith("en") or (a.lang == "auto" and a.dialog)) else "phonetic"
    with tempfile.TemporaryDirectory() as tmp:
        wav = to_wav(a.audio, tmp)
        data = run_rhubarb(rb, wav, rec, a.shapes, a.dialog)
    cues = data["mouthCues"]; dur = data["metadata"]["duration"]
    n = int(math.ceil(dur * a.fps))
    frames = cues_to_frames(cues, a.fps, n, a.lead, max(1, a.step), a.min_hold)
    runs, i = [], 0
    while i < n:
        j = i
        while j < n and frames[j] == frames[i]: j += 1
        runs.append({"from": i, "to": j, "shape": frames[i]}); i = j
    out = {"fps": a.fps, "step": a.step, "durationSec": dur, "durationFrames": n, "recognizer": rec,
           "rhubarb": "1.x", "cues": cues, "frames": [{"f": k, "shape": s} for k, s in enumerate(frames)], "runs": runs}
    txt = json.dumps(out, indent=1)
    if a.out: open(a.out, "w").write(txt)
    else: print(txt)

if __name__ == "__main__":
    main()
