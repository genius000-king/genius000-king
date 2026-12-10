#!/usr/bin/env python3
"""contact_sheet.py - frames for vision-model review: scene-cut frames + every-N-seconds frames, labelled
contact sheets (timecode burned in), cut before/after pairs, and per-shot first/mid/last frames.

TESTED with ffmpeg 6.1.1 + Pillow 13 (tests/run_tests.py generates the multicut fixture).
Needs: ffmpeg/ffprobe on PATH, Pillow. Python 3.10+.

Modes
  sheet  : cut frames (+ every --every seconds), tiled COLSxROWS, default 3x4 at 1536 px wide.
           Many frames => several sheets (sheet_01.jpg, sheet_02.jpg...). index.json maps cell -> timecode.
  pairs  : for every detected cut, last frame of outgoing shot + first frame of incoming shot side by side.
  shots  : per-shot first / mid / last frame (shots from --cuts-json [seconds list] or auto scene detection).
Examples
  python3 contact_sheet.py sheet  cut.mp4 out/ --every 2 --cols 3 --rows 4 --width 1536
  python3 contact_sheet.py pairs  cut.mp4 out/
  python3 contact_sheet.py shots  cut.mp4 out/ --threshold 0.3
Output JSON on stdout: {"sheets":[{"path":..., "cells":[{"tc":"00:00:02:00","t":2.0,"why":"cut"}...]}], "cuts":[...]}
Design notes: 1536 px wide x ~12 cells keeps each cell ~512 px (legible for composition/colour/large text;
small text, hands and fine artifacts need a native-resolution crop: use --crop-at T --crop X:Y:W:H).
"""
import argparse, json, re, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def info(path):
    r = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
             "stream=r_frame_rate,width,height:format=duration", "-of", "json", path])
    j = json.loads(r.stdout)
    n, d = j["streams"][0]["r_frame_rate"].split("/")
    return float(n) / float(d), float(j["format"]["duration"]), j["streams"][0]["width"], j["streams"][0]["height"]


def detect_cuts(path, threshold=0.35, min_gap=0.25):
    """ffmpeg scene filter; returns sorted cut times (s) = first frame of the new shot."""
    r = run(["ffmpeg", "-hide_banner", "-nostats", "-nostdin", "-i", path, "-an",
             "-vf", f"select='gt(scene,{threshold})',showinfo", "-f", "null", "-"])
    ts = [float(x) for x in re.findall(r"pts_time:([\d.]+)", r.stderr)]
    out = []
    for t in sorted(ts):
        if not out or t - out[-1] >= min_gap:
            out.append(t)
    return out


def tc(t, fps):
    f = int(round(t * fps)); fi = int(round(fps))
    return f"{f // (fi * 3600):02d}:{f // (fi * 60) % 60:02d}:{f // fi % 60:02d}:{f % fi:02d}"


def font(sz):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
              "/usr/share/fonts/dejavu/DejaVuSansMono-Bold.ttf"):
        if Path(p).exists():
            return ImageFont.truetype(p, sz)
    try:
        return ImageFont.load_default(size=sz)
    except TypeError:
        return ImageFont.load_default()


def grab(path, t, w):
    """Single frame at t (s), scaled to width w. Seek after -i for frame accuracy on short clips."""
    tmp = Path(tempfile.mkstemp(suffix=".png")[1])
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-nostdin", "-i", path, "-ss", f"{t:.4f}",
         "-frames:v", "1", "-vf", f"scale={w}:-2", str(tmp)])
    im = Image.open(tmp).convert("RGB"); im.load(); tmp.unlink(missing_ok=True)
    return im


def label(im, text, sub=""):
    d = ImageDraw.Draw(im)
    f = font(max(14, im.width // 22))
    tw = d.textlength(text, font=f)
    d.rectangle([4, 4, 12 + tw, 8 + f.size + 4], fill=(0, 0, 0))
    d.text((8, 6), text, font=f, fill=(255, 255, 255))
    if sub:
        f2 = font(max(11, im.width // 34)); sw = d.textlength(sub, font=f2)
        d.rectangle([im.width - sw - 12, im.height - f2.size - 10, im.width - 4, im.height - 4], fill=(0, 0, 0))
        d.text((im.width - sw - 8, im.height - f2.size - 8), sub, font=f2, fill=(255, 220, 0))
    return im


def plan_times(duration, fps, cuts, every):
    last = duration - 1.5 / fps
    items = {}
    items[0.0] = "start"
    for c in cuts:
        items[round(c, 4)] = "cut"
    if every:
        k = 1
        while k * every < last:
            t = round(k * every, 4)
            if not any(abs(t - x) < 0.2 for x in items):
                items[t] = f"t={every * k:g}s"
            k += 1
    items[round(last, 4)] = "end"
    return sorted(items.items())


def make_sheets(path, outdir, cols, rows, width, every, cuts, fps, duration):
    outdir = Path(outdir); outdir.mkdir(parents=True, exist_ok=True)
    cw = width // cols
    plan = plan_times(duration, fps, cuts, every)
    per = cols * rows
    sheets = []
    for si in range(0, len(plan), per):
        chunk = plan[si:si + per]
        cells = []
        for t, why in chunk:
            im = grab(path, t, cw)
            cells.append((label(im, tc(t, fps), why.upper() if why == "cut" else why), t, why))
        ch = max(c[0].height for c in cells)
        rws = (len(cells) + cols - 1) // cols
        sheet = Image.new("RGB", (cw * cols, ch * rws), (20, 20, 20))
        for i, (im, t, why) in enumerate(cells):
            sheet.paste(im, ((i % cols) * cw, (i // cols) * ch))
        p = outdir / f"sheet_{si // per + 1:02d}.jpg"
        sheet.save(p, quality=88)
        sheets.append({"path": str(p), "size": list(sheet.size),
                       "cells": [{"index": i + 1, "row": i // cols + 1, "col": i % cols + 1, "tc": tc(t, fps),
                                  "t": t, "why": why} for i, (_, t, why) in enumerate(cells)]})
    return sheets


def make_pairs(path, outdir, cuts, fps, width):
    outdir = Path(outdir); outdir.mkdir(parents=True, exist_ok=True)
    out = []
    for i, c in enumerate(cuts, 1):
        a = label(grab(path, max(c - 1.5 / fps, 0), width // 2), tc(max(c - 1 / fps, 0), fps), "OUT")
        b = label(grab(path, c + 0.5 / fps, width // 2), tc(c, fps), "IN")
        im = Image.new("RGB", (a.width + b.width + 6, max(a.height, b.height)), (255, 0, 80))
        im.paste(a, (0, 0)); im.paste(b, (a.width + 6, 0))
        p = outdir / f"cut_{i:02d}_{tc(c, fps).replace(':', '-')}.jpg"; im.save(p, quality=88)
        out.append({"path": str(p), "cut_tc": tc(c, fps), "t": c})
    return out


def make_shots(path, outdir, cuts, fps, duration, width):
    outdir = Path(outdir); outdir.mkdir(parents=True, exist_ok=True)
    bounds = [0.0] + list(cuts) + [duration]
    res = []
    for i in range(len(bounds) - 1):
        s, e = bounds[i], bounds[i + 1]
        ts = [s + 0.5 / fps, (s + e) / 2, e - 1.5 / fps]
        cell = width // 3
        ims = [label(grab(path, t, cell), tc(t, fps), n) for t, n in zip(ts, ("FIRST", "MID", "LAST"))]
        sheet = Image.new("RGB", (cell * 3, ims[0].height), (20, 20, 20))
        for k, im in enumerate(ims):
            sheet.paste(im, (k * cell, 0))
        p = outdir / f"shot_{i + 1:03d}.jpg"; sheet.save(p, quality=88)
        res.append({"shot": i + 1, "path": str(p), "start_tc": tc(s, fps), "end_tc": tc(e, fps),
                    "dur_s": round(e - s, 3)})
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["sheet", "pairs", "shots", "crop"])
    ap.add_argument("video"); ap.add_argument("outdir")
    ap.add_argument("--every", type=float, default=2.0, help="also sample every N s (0=off)")
    ap.add_argument("--cols", type=int, default=3); ap.add_argument("--rows", type=int, default=4)
    ap.add_argument("--width", type=int, default=1536)
    ap.add_argument("--threshold", type=float, default=0.35, help="scene-cut sensitivity (lower = more cuts)")
    ap.add_argument("--cuts-json", help="JSON list of cut times in seconds (e.g. from cuts.json) instead of detection")
    ap.add_argument("--crop-at", type=float); ap.add_argument("--crop", help="X:Y:W:H at native resolution")
    a = ap.parse_args()
    fps, dur, W, H = info(a.video)
    if a.mode == "crop":
        Path(a.outdir).mkdir(parents=True, exist_ok=True)
        x, y, w, h = map(int, a.crop.split(":"))
        p = Path(a.outdir) / f"crop_{a.crop_at:.2f}.png"
        run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-nostdin", "-i", a.video, "-ss", f"{a.crop_at:.4f}",
             "-frames:v", "1", "-vf", f"crop={w}:{h}:{x}:{y},scale=1024:-2:flags=lanczos", str(p)])
        print(json.dumps({"crop": str(p)})); return
    cuts = json.loads(Path(a.cuts_json).read_text()) if a.cuts_json else detect_cuts(a.video, a.threshold)
    res = {"video": a.video, "fps": fps, "duration": dur, "cuts": [{"t": c, "tc": tc(c, fps)} for c in cuts]}
    if a.mode == "sheet":
        res["sheets"] = make_sheets(a.video, a.outdir, a.cols, a.rows, a.width, a.every, cuts, fps, dur)
    elif a.mode == "pairs":
        res["pairs"] = make_pairs(a.video, a.outdir, cuts, fps, a.width)
    else:
        res["shots"] = make_shots(a.video, a.outdir, cuts, fps, dur, a.width)
    Path(a.outdir).mkdir(parents=True, exist_ok=True)
    (Path(a.outdir) / "index.json").write_text(json.dumps(res, indent=2))
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
