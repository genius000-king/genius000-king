#!/usr/bin/env python3
"""qc.py - deterministic technical QC for video deliverables (ffprobe + ffmpeg filters).

TESTED against ffmpeg/ffprobe 6.1.1 (Ubuntu 24.04) with fixtures from tests/make_fixtures.sh
(see tests/run_tests.py). Python 3.10+, stdlib only.

Usage:
  python3 qc.py FILE [--profile shot|master|web_16x9|web_9x16|strict_broadcast]
                [--spec-duration SEC] [--out qc.json] [--report] [--no-flash]
                [--fps 24] [--allow START-END ...]   # intentional black/freeze intervals
Exit codes: 0 = pass (warnings allowed), 1 = at least one hard FAIL, 2 = tool error.

Output: JSON (checks[], fails[], warns[], timeline[]) + optional human report (--report).
Each check = {name, status: pass|warn|fail|skip, value, expected, detail}.

LIMITS (read before trusting):
 * flash_heuristic is NOT a Harding/PEAT-compliant analyzer: it tests whole-frame mean luma
   (general-flash rule, no red-flash, no spatial-pattern, no area-fraction test). It catches full-frame
   strobing; it can miss small-area flashes and can false-alarm rarely. Use a validated tool for compliance.
 * ebur128 here measures program loudness over ALL audio (not dialogue-gated). Netflix-style
   dialogue-gated measurement needs a dialogue-gating-capable meter.
"""
import argparse, json, re, shutil, subprocess, sys
from pathlib import Path

PROFILES = {
    "shot": {"w": 1920, "h": 1080, "fps": 30, "dur_tol_s": 1 / 30, "audio": False,
             "black_max_s": 0.1, "freeze_max_s": 0.5, "colour": "bt709"},
    "master": {"w": 1920, "h": 1080, "fps": 30, "dur_tol_s": 0.1, "audio": True, "channels": 2, "sr": 48000,
               "lufs": (-14, 1.5), "tp_max": -1.0, "black_max_s": 0.1, "freeze_max_s": 0.5,
               "silence_max_s": 1.0, "colour": "bt709"},
    "web_16x9": {"w": 1920, "h": 1080, "fps": 30, "dur_tol_s": 0.1, "audio": True, "channels": 2, "sr": 48000,
                 "lufs": (-14, 1.5), "tp_max": -1.0, "vcodec": "h264", "acodec": "aac", "pix_fmt": "yuv420p",
                 "black_max_s": 0.1, "freeze_max_s": 0.5, "silence_max_s": 1.0, "colour": "bt709"},
    "web_9x16": {"w": 1080, "h": 1920, "fps": 30, "dur_tol_s": 0.1, "audio": True, "channels": 2, "sr": 48000,
                 "lufs": (-14, 1.5), "tp_max": -1.0, "vcodec": "h264", "acodec": "aac", "pix_fmt": "yuv420p",
                 "black_max_s": 0.1, "freeze_max_s": 0.5, "silence_max_s": 1.0, "colour": "bt709"},
    "strict_broadcast": {"w": 1920, "h": 1080, "fps": 25, "dur_tol_s": 0.04, "audio": True, "channels": 2,
                         "sr": 48000, "lufs": (-23, 0.5), "tp_max": -1.0, "black_max_s": 0.04,
                         "freeze_max_s": 0.5, "silence_max_s": 0.5, "colour": "bt709"},
}


def run(cmd, timeout=1800):
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    return p.returncode, p.stdout, p.stderr


def probe(path):
    rc, out, err = run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", path])
    if rc:
        raise RuntimeError("ffprobe failed: " + err.strip())
    return json.loads(out)


def frac(s):
    try:
        n, d = s.split("/")
        return float(n) / float(d) if float(d) else 0.0
    except Exception:
        return 0.0


def chk(name, ok, value, expected, level="fail", detail=""):
    return {"name": name, "status": "pass" if ok else level, "value": value, "expected": expected, "detail": detail}


# ---------- parsers (each tested against ffmpeg 6.1.1 log lines) ----------
def parse_detect_logs(stderr):
    """blackdetect: 'black_start:2 black_end:3 black_duration:1'
       freezedetect: 'lavfi.freezedetect.freeze_start: 2' / '..freeze_duration: 3.03' / '..freeze_end: 5.03'
       silencedetect: 'silence_start: 1.99998' / 'silence_end: 4.5 | silence_duration: 2.5'"""
    ev = {"black": [], "freeze": [], "silence": []}
    for m in re.finditer(r"black_start:([\d.]+)\s+black_end:([\d.]+)\s+black_duration:([\d.]+)", stderr):
        ev["black"].append({"start": float(m[1]), "end": float(m[2]), "dur": float(m[3])})
    fs = [float(x) for x in re.findall(r"freeze_start:\s*([\d.]+)", stderr)]
    fd = [float(x) for x in re.findall(r"freeze_duration:\s*([\d.]+)", stderr)]
    for i, s in enumerate(fs):  # a freeze that runs to EOF has start but may lack duration/end
        ev["freeze"].append({"start": s, "dur": fd[i] if i < len(fd) else None})
    ss = [float(x) for x in re.findall(r"silence_start:\s*(-?[\d.]+)", stderr)]
    se = re.findall(r"silence_end:\s*([\d.]+)\s*\|\s*silence_duration:\s*([\d.]+)", stderr)
    for i, s in enumerate(ss):  # silence to EOF has start only
        ev["silence"].append({"start": max(s, 0.0), "dur": float(se[i][1]) if i < len(se) else None})
    return ev


def ebur128(path):
    rc, out, err = run(["ffmpeg", "-hide_banner", "-nostats", "-nostdin", "-i", path, "-vn",
                        "-af", "ebur128=peak=true", "-f", "null", "-"])
    tail = err[err.rfind("Summary:"):] if "Summary:" in err else ""
    g = lambda pat: (float(re.search(pat, tail)[1]) if re.search(pat, tail) else None)
    return {"I": g(r"\bI:\s+(-?[\d.]+) LUFS"), "LRA": g(r"LRA:\s+([\d.]+) LU"),
            "TP": g(r"Peak:\s+(-?[\d.]+) dBFS")}


def astats(path):
    rc, out, err = run(["ffmpeg", "-hide_banner", "-nostats", "-nostdin", "-i", path, "-vn",
                        "-af", "astats", "-f", "null", "-"])
    peaks = [float(x) for x in re.findall(r"Peak level dB:\s*(-?[\d.]+|-inf)", err.replace("-inf", "-999"))]
    flats = [float(x) for x in re.findall(r"Flat factor:\s*([\d.]+)", err)]
    return {"peak_db": max(peaks) if peaks else None, "flat": max(flats) if flats else 0.0}


def cropdetect(path):
    rc, out, err = run(["ffmpeg", "-hide_banner", "-nostats", "-nostdin", "-i", path, "-an",
                        "-vf", "fps=2,cropdetect=limit=24:round=2:reset=0", "-f", "null", "-"])
    m = re.findall(r"crop=(\d+):(\d+):(\d+):(\d+)", err)
    return tuple(map(int, m[-1])) if m else None


def luma_series(path):
    """Per-frame mean luma (YAVG 0-255) at 160px width. -> [(pts_time, YAVG)]"""
    rc, out, err = run(["ffmpeg", "-hide_banner", "-nostats", "-nostdin", "-i", path, "-an",
                        "-vf", "scale=160:-2,signalstats,metadata=mode=print:file=-", "-f", "null", "-"])
    ys, t = [], None
    for line in out.splitlines():
        m = re.search(r"pts_time:([\d.]+)", line)
        if m:
            t = float(m[1])
        m = re.search(r"lavfi\.signalstats\.YAVG=([\d.]+)", line)
        if m and t is not None:
            ys.append((t, float(m[1])))
    return ys


def to_rel_lum(y):  # limited-range luma code -> approx relative luminance 0..1 (gamma 2.4)
    v = min(max((y - 16.0) / 219.0, 0.0), 1.0)
    return v ** 2.4


def flash_analysis(ys, delta=0.10, dark_max=0.80, window=1.0):
    """General-flash heuristic on whole-frame luma (see module docstring LIMITS).
    Zig-zag extremum tracker: a transition = luminance move >= `delta` (relative luminance) in one direction
    where the darker state is < `dark_max`. A flash = a pair of opposing transitions.
    Returns (max flashes in any `window` seconds, [transition times])."""
    if len(ys) < 3:
        return 0, []
    L = [(t, to_rel_lum(y)) for t, y in ys]
    trans = []
    direction, (et, ev) = 0, L[0]
    for t, v in L[1:]:
        if direction == 0:
            if abs(v - ev) >= delta and min(v, ev) < dark_max:
                direction = 1 if v > ev else -1
                trans.append(t)
            et, ev = t, v if abs(v - ev) >= delta else ev
            if direction == 0:
                continue
        elif direction == 1:
            if v > ev:
                et, ev = t, v
            elif ev - v >= delta and min(v, ev) < dark_max:
                direction = -1; trans.append(t); et, ev = t, v
        else:
            if v < ev:
                et, ev = t, v
            elif v - ev >= delta and min(v, ev) < dark_max:
                direction = 1; trans.append(t); et, ev = t, v
    worst, j = 0, 0
    for i in range(len(trans)):
        while trans[i] - trans[j] > window:
            j += 1
        worst = max(worst, (i - j + 1) // 2)
    return worst, trans


# ---------- main QC ----------
def run_qc(path, profile, spec_duration_s=None, do_flash=True, fps=None, allow=()):
    P = dict(PROFILES[profile])
    if fps:
        P["fps"] = fps
    R, timeline = [], []
    pr = probe(path)
    v = next((s for s in pr["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in pr["streams"] if s["codec_type"] == "audio"), None)
    if not v:
        return [chk("video_stream", False, None, "present")], [], pr
    fps, avg = frac(v.get("r_frame_rate", "0/1")), frac(v.get("avg_frame_rate", "0/1"))
    dur = float(pr["format"].get("duration", 0) or 0)
    R += [
        chk("resolution", (v["width"], v["height"]) == (P["w"], P["h"]), f'{v["width"]}x{v["height"]}', f'{P["w"]}x{P["h"]}'),
        chk("fps", abs(fps - P["fps"]) < 0.01, round(fps, 3), P["fps"]),
        chk("constant_frame_rate", abs(fps - avg) < 0.05, f"r={fps:.3f} avg={avg:.3f}", "r_frame_rate == avg_frame_rate"),
        chk("sample_aspect_ratio", v.get("sample_aspect_ratio", "1:1") in ("1:1", "0:1"), v.get("sample_aspect_ratio", "1:1"), "1:1"),
    ]
    if P.get("vcodec"):
        R.append(chk("video_codec", v["codec_name"] == P["vcodec"], v["codec_name"], P["vcodec"]))
    if P.get("pix_fmt"):
        R.append(chk("pix_fmt", v.get("pix_fmt") == P["pix_fmt"], v.get("pix_fmt"), P["pix_fmt"]))
    cs = (v.get("color_space"), v.get("color_primaries"), v.get("color_transfer"))
    R.append(chk("color_tags", all(x == P["colour"] for x in cs), cs, f'{P["colour"]} x3 (space,primaries,transfer)', "fail",
                 "untagged/mismatched colour => players guess; tag at encode"))
    R.append(chk("color_range", v.get("color_range") == "tv", v.get("color_range"), "tv", "warn"))
    if spec_duration_s is not None:
        R.append(chk("duration", abs(dur - spec_duration_s) <= P["dur_tol_s"], round(dur, 3), f"{spec_duration_s}±{P['dur_tol_s']:.3f}"))

    if P.get("audio"):
        if not a:
            R.append(chk("audio_stream", False, None, "present"))
        else:
            R += [chk("audio_channels", a.get("channels") == P["channels"], a.get("channels"), P["channels"]),
                  chk("audio_sample_rate", int(a.get("sample_rate", 0)) == P["sr"], a.get("sample_rate"), P["sr"])]
            if P.get("acodec"):
                R.append(chk("audio_codec", a["codec_name"] == P["acodec"], a["codec_name"], P["acodec"]))
            L = ebur128(path)
            tgt, tol = P["lufs"]
            R += [chk("integrated_lufs", L["I"] is not None and abs(L["I"] - tgt) <= tol, L["I"], f"{tgt}±{tol} LUFS"),
                  chk("true_peak_dbtp", L["TP"] is not None and L["TP"] <= P["tp_max"], L["TP"], f"<= {P['tp_max']} dBTP"),
                  chk("loudness_range", L["LRA"] is not None and L["LRA"] <= 20, L["LRA"], "<= 20 LU", "warn")]
            S = astats(path)
            R.append(chk("audio_clipping", S["peak_db"] is not None and S["peak_db"] < -0.1 and S["flat"] == 0,
                         {"peak_db": S["peak_db"], "flat_factor": S["flat"]}, "sample peak < -0.1 dBFS, flat_factor 0"))
    elif a:
        pass

    vf = "blackdetect=d=0.05:pix_th=0.10,freezedetect=n=-60dB:d=0.5"
    cmd = ["ffmpeg", "-hide_banner", "-nostats", "-nostdin", "-i", path, "-vf", vf]
    if a:
        cmd += ["-af", "silencedetect=n=-50dB:d=0.5"]
    rc, out, err = run(cmd + ["-f", "null", "-"])
    ev = parse_detect_logs(err)
    def allowed(st, d):  # event wholly inside an intentional interval (title card on black, fade-out)
        en = st + (d if d is not None else dur - st)
        return any(a0 - 0.05 <= st and en <= a1 + 0.05 for a0, a1 in allow)
    bl = [b for b in ev["black"] if b["dur"] > P["black_max_s"] and not allowed(b["start"], b["dur"])]
    R.append(chk("black_frames", not bl, bl[:5], f"none > {P['black_max_s']}s"))
    fz = [f for f in ev["freeze"] if (f["dur"] or dur - f["start"]) > P["freeze_max_s"] and not allowed(f["start"], f["dur"])]
    R.append(chk("frozen_frames", not fz, fz[:5], f"none > {P['freeze_max_s']}s", "warn",
                 "intentional holds (title cards, animatic stills) are expected - allow-list in spec"))
    timeline += [{"t": b["start"], "type": "black", "dur": b["dur"]} for b in bl]
    timeline += [{"t": f["start"], "type": "freeze", "dur": f["dur"]} for f in fz]
    if a and P.get("silence_max_s"):
        sl = [s for s in ev["silence"] if (s["dur"] if s["dur"] is not None else dur - s["start"]) > P["silence_max_s"]]
        R.append(chk("silence_gaps", not sl, sl[:5], f"none > {P['silence_max_s']}s", "warn"))
        timeline += [{"t": s["start"], "type": "silence", "dur": s["dur"]} for s in sl]

    cd = cropdetect(path)
    if cd:
        R.append(chk("letterbox", (cd[0], cd[1]) == (v["width"], v["height"]), f"crop={cd[0]}:{cd[1]}:{cd[2]}:{cd[3]}",
                     "full frame (no baked-in bars)", "fail", "w:h:x:y - bars baked into picture"))
    if do_flash:
        ys = luma_series(path)
        if ys:
            worst, tr = flash_analysis(ys)
            R.append(chk("flash_heuristic", worst <= 3, worst, "<= 3 flashes in any 1 s (whole-frame luma heuristic; NOT Harding-compliant)"))
            if worst > 3:
                timeline += [{"t": t, "type": "flash_transition"} for t in tr[:40]]
            d = [abs(ys[i][1] - ys[i - 1][1]) for i in range(1, len(ys))]
            mean = sum(d) / len(d)
            sd = (sum((x - mean) ** 2 for x in d) / len(d)) ** 0.5
            sp = [round(ys[i][0], 3) for i, x in enumerate(d, 1) if x > mean + 6 * sd and x > 12]
            R.append(chk("luma_spikes", len(sp) <= 2, sp[:8], "<= 2 isolated spikes", "warn", "possible glitch/flicker frames"))
            timeline += [{"t": t, "type": "luma_spike"} for t in sp[:20]]
    return R, sorted(timeline, key=lambda e: e["t"]), pr


def human_report(rep):
    lines = [f"QC REPORT  {rep['file']}  profile={rep['profile']}  ffmpeg={rep['ffmpeg']}",
             f"RESULT: {'PASS' if rep['pass'] else 'FAIL'}   fails={rep['fails']}   warns={rep['warns']}", ""]
    for c in rep["checks"]:
        mark = {"pass": "ok  ", "warn": "WARN", "fail": "FAIL", "skip": "skip"}[c["status"]]
        lines.append(f"[{mark}] {c['name']:<20} value={c['value']}  expected={c['expected']}")
    if rep["timeline"]:
        lines += ["", "TIMELINE (timecoded events to review):"]
        lines += [f"  t={e['t']:.2f}s  {e['type']}" + (f"  dur={e['dur']:.2f}s" if e.get("dur") else "") for e in rep["timeline"][:30]]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--profile", default="shot", choices=PROFILES)
    ap.add_argument("--spec-duration", type=float)
    ap.add_argument("--out")
    ap.add_argument("--report", action="store_true")
    ap.add_argument("--no-flash", action="store_true")
    ap.add_argument("--fps", type=float, help="override the profile frame rate (e.g. 24 for a film master)")
    ap.add_argument("--allow", action="append", default=[], metavar="START-END",
                    help="seconds interval where black/frozen picture is intentional (repeatable)")
    a = ap.parse_args()
    allow = [tuple(float(x) for x in r.split("-")) for r in a.allow]
    if not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
        print("ffmpeg/ffprobe missing", file=sys.stderr); sys.exit(2)
    try:
        R, tl, pr = run_qc(a.file, a.profile, a.spec_duration, not a.no_flash, a.fps, allow)
        ver = run(["ffmpeg", "-version"])[1].splitlines()[0].split()[2]
    except Exception as e:
        print(f"QC error: {e}", file=sys.stderr); sys.exit(2)
    fails = [r["name"] for r in R if r["status"] == "fail"]
    warns = [r["name"] for r in R if r["status"] == "warn"]
    rep = {"file": a.file, "profile": a.profile, "ffmpeg": ver, "pass": not fails, "fails": fails, "warns": warns,
           "checks": R, "timeline": tl}
    out = Path(a.out or (Path(a.file).with_suffix(".qc.json")))
    out.write_text(json.dumps(rep, indent=2))
    print(human_report(rep) if a.report else json.dumps({k: rep[k] for k in ("pass", "fails", "warns")}))
    sys.exit(0 if not fails else 1)


if __name__ == "__main__":
    main()
