#!/usr/bin/env python3
"""assemble.py - EDL JSON in, mp4 out (ffmpeg xfade + audio J/L cuts).

Usage:  python assemble.py edl.json out.mp4 [--dry-run] [--print-cmd]

EDL JSON schema (times in seconds; they are snapped to the frame grid):
{
  "fps": 30, "width": 1280, "height": 720,
  "clips": [
    {"src": "a.mp4", "in": 0.0, "dur": 3.0, "mute": false,   # mute=true silences the clip's own audio (b-roll)
     "transition": {"type": "fade", "dur": 0.5},   # transition INTO the next clip; type "cut" = hard cut
     "audio_offset": -0.4,                          # cut into the next clip: <0 = J-cut (next audio leads), >0 = L-cut (this audio tails over next picture), 0 = straight
     "zoom": [1.0, 1.15]                            # optional punch-in start/end scale over the clip (ease in-out)
    }, ...  (last clip: transition/audio_offset ignored)
  ],
  "vo":    {"src": "vo.wav", "start": 0.0, "gain_db": 0},          # optional
  "music": {"src": "m.wav",  "gain_db": -18, "duck_db": 12}        # optional; ducked under vo when vo present
}
Rules: xfade transition dur must be < both neighbouring clip durs; timeline length =
sum(dur) - sum(transition dur). Audio of clip i is placed at its video start, extended by
the J-lead of the cut into it and the L-tail of the cut out of it (clamped to source handles).
Tested with ffmpeg 6.1.1.
"""
import json, subprocess, sys, shutil, math

XFADE = {"fade","fadeblack","fadewhite","dissolve","wipeleft","wiperight","wipeup","wipedown",
         "slideleft","slideright","slideup","slidedown","circleopen","circleclose","radial",
         "smoothleft","smoothright","pixelize","zoomin","distance","horzopen","vertopen"}

def snap(t, fps):            # round once to the frame grid
    return round(t * fps) / fps

def build(edl):
    fps = edl.get("fps", 30); W = edl.get("width", 1280); H = edl.get("height", 720)
    clips = edl["clips"]; n = len(clips)
    inputs, fc = [], []
    # ---- per-cut parameters
    xd, off, kind = [], [], []
    for i in range(n - 1):
        tr = clips[i].get("transition") or {"type": "cut", "dur": 0}
        t = tr.get("type", "cut")
        d = 0.0 if t == "cut" else snap(float(tr.get("dur", 0.5)), fps)
        if t != "cut" and t not in XFADE: raise ValueError(f"unknown transition {t}")
        if d > 0 and d >= min(clips[i]["dur"], clips[i + 1]["dur"]): raise ValueError(f"transition {i} too long")
        kind.append(t); xd.append(d); off.append(snap(float(clips[i].get("audio_offset", 0)), fps))
    # ---- video timeline starts
    dur = [snap(c["dur"], fps) for c in clips]
    vstart = [0.0]
    for i in range(n - 1): vstart.append(snap(vstart[i] + dur[i] - xd[i], fps))
    total = snap(vstart[-1] + dur[-1], fps)
    # ---- video chains
    for i, c in enumerate(clips):
        inputs += ["-i", c["src"]]
        ss = snap(c.get("in", 0), fps); nf = round(dur[i] * fps)
        z = c.get("zoom")
        vf = f"[{i}:v]trim=start={ss}:duration={dur[i]},setpts=PTS-STARTPTS,fps={fps},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"
        if z:   # eased punch-in: scale up then crop with time-varying size via zoompan on a 2x canvas
            z0, z1 = z
            vf += (f",scale={W*2}:{H*2},zoompan=z='{z0}+({z1}-{z0})*(1-cos(PI*on/{max(nf-1,1)}))/2'"
                   f":x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={fps}")
        vf += f",setsar=1,format=yuv420p[v{i}]"
        fc.append(vf)
    cur, curlen = "v0", dur[0]
    for i in range(n - 1):
        out = f"x{i}"
        if kind[i] == "cut":
            fc.append(f"[{cur}][v{i+1}]concat=n=2:v=1:a=0,settb=1/{fps}[{out}]"); curlen = snap(curlen + dur[i + 1], fps)
        else:
            fc.append(f"[{cur}][v{i+1}]xfade=transition={kind[i]}:duration={xd[i]}:offset={snap(curlen - xd[i], fps)}[{out}]")
            curlen = snap(curlen + dur[i + 1] - xd[i], fps)
        cur = out
    # ---- audio: each clip's audio placed at its video start, +J-lead / +L-tail
    alabels = []
    for i, c in enumerate(clips):
        if c.get("mute"): continue                               # muted b-roll: no audio chain at all
        ss = snap(c.get("in", 0), fps)
        lead = max(0.0, -off[i - 1]) if i > 0 else 0.0           # J-cut into this clip
        tail = max(0.0, off[i]) if i < n - 1 else 0.0           # L-cut out of this clip
        lead = min(lead, ss)                                    # cannot lead beyond source start (handle)
        a0 = ss - lead; a1 = ss + dur[i] + tail
        delay_ms = round((vstart[i] - lead) * 1000)
        fi = 0.012 if (lead > 0 or i == 0) else max(xd[i-1], 0.012)       # hard 12 ms fade at a J-lead so it is audible at once
        fo = 0.012 if (tail > 0 or i == n - 1) else max(xd[i], 0.012)    # long fade only when audio is crossfaded with the video xfade
        fin = f"afade=t=in:d={fi}"
        fout = f"afade=t=out:st={max(a1-a0-fo,0):.4f}:d={fo}"
        fc.append(f"[{i}:a]atrim=start={a0}:end={a1},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,{fin},{fout},adelay={delay_ms}|{delay_ms}[a{i}]")
        alabels.append(f"[a{i}]")
    if alabels: fc.append("".join(alabels) + f"amix=inputs={len(alabels)}:normalize=0:duration=longest[ac]")
    else: fc.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{total}[ac]")
    amap = "ac"; k = n
    if edl.get("vo"):
        v = edl["vo"]; inputs += ["-i", v["src"]]
        d = round(snap(v.get("start", 0), fps) * 1000)
        fc.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume={v.get('gain_db',0)}dB,adelay={d}|{d}[vo]")
        fc.append(f"[ac][vo]amix=inputs=2:normalize=0:duration=longest[ac2]"); amap = "ac2"; vo_i = k; k += 1
    else: vo_i = None
    if edl.get("music"):
        m = edl["music"]; inputs += ["-i", m["src"]]
        fc.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{total},volume={m.get('gain_db',-18)}dB[mu]")
        if vo_i is not None:
            duck = m.get("duck_db", 12)
            ratio = max(2, min(20, duck / 1.5))
            fc.append(f"[{amap}]asplit=2[mix][sc];[mu][sc]sidechaincompress=threshold=0.03:ratio={ratio:.1f}:attack=30:release=500[mud];[mix][mud]amix=inputs=2:normalize=0:duration=longest[am]")
        else:
            fc.append(f"[{amap}][mu]amix=inputs=2:normalize=0:duration=longest[am]")
        amap = "am"
    fc.append(f"[{amap}]atrim=0:{total},asetpts=PTS-STARTPTS[aout]")
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *inputs, "-filter_complex", ";".join(fc),
           "-map", f"[{cur}]", "-map", "[aout]", "-t", str(total), "-r", str(fps),
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart"]
    return cmd, total, vstart

def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path], capture_output=True, text=True)
    return float(r.stdout.strip())

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 2: sys.exit(__doc__)
    edl = json.load(open(args[0])); cmd, total, vstart = build(edl)
    cmd.append(args[1])
    if "--print-cmd" in sys.argv: print(" ".join(f"'{c}'" if " " in c or ";" in c else c for c in cmd))
    print(f"expected duration {total:.3f}s, clip video starts {vstart}")
    if "--dry-run" in sys.argv: sys.exit(0)
    subprocess.run(cmd, check=True)
    got = probe(args[1]); print(f"ffprobe duration {got:.3f}s (delta {got-total:+.3f}s)")
    sys.exit(0 if abs(got - total) < 0.1 else 1)
