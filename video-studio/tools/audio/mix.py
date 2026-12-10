#!/usr/bin/env python3
"""Mixing pipeline: VO + music + SFX cue JSON -> ducked mix -> two-pass loudnorm master + QC report.
Only needs ffmpeg/ffprobe (>=4.4) and Python 3.8+ stdlib.

  mix.py --vo vo.wav --music music.wav --sfx-cues cues.json --out master.wav \
         [--target-lufs -14] [--tp -1] [--vo-lufs -17] [--music-lufs -26] [--duck-ms 600] \
         [--vo-offset 0.5] [--tail 2.0] [--no-vo-chain] [--report report.json] [--mp4-video in.mp4]

cues.json: {"fps":30,"cues":[{"file":"whoosh.wav","time_s":2.5 | "frame":150,
            "anchor":"onset|peak|end","peak_ms":250,"gain_db":-10}]}
 anchor=onset: file starts at time; peak: loudest point (peak_ms into file) lands on time;
 end: file's last sample lands on time (risers).  Times are on the FINAL timeline.
Exit code 1 if QC fails.
"""
import argparse, json, re, shutil, subprocess, sys, os, tempfile

def run(cmd, check=True):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if check and p.returncode: sys.exit("ffmpeg failed: " + " ".join(cmd) + "\n" + p.stderr[-2000:])
    return p

def duration(f):
    return float(run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f]).stdout)

def ebur128(f):
    e = run(["ffmpeg","-nostats","-hide_banner","-i",f,"-af","ebur128=peak=true","-f","null","-"]).stderr
    tail = e[e.rfind("Summary:"):]
    g = lambda pat: float(re.search(pat, tail).group(1))
    return {"I": g(r"I:\s+(-?[\d.]+) LUFS"), "LRA": g(r"LRA:\s+([\d.]+) LU"), "TP": g(r"Peak:\s+(-?[\d.]+) dBFS")}

def vo_chain(src, dst):
    af = ("highpass=f=80:poles=2,equalizer=f=250:t=q:w=1.2:g=-2.5,"
          "acompressor=threshold=0.1:ratio=3:attack=15:release=120:makeup=2:knee=6,"
          "equalizer=f=3500:t=q:w=1.0:g=2,treble=g=1.5:f=10000:t=s,alimiter=limit=0.708:attack=5:release=60:level=disabled")
    run(["ffmpeg","-v","error","-y","-i",src,"-af",af,"-ar","48000","-ac","1","-c:a","pcm_s24le",dst])

def loudnorm_two_pass(src, dst, I, TP, LRA=11):
    p = run(["ffmpeg","-hide_banner","-i",src,"-af",f"loudnorm=I={I}:TP={TP}:LRA={LRA}:print_format=json","-f","null","-"])
    j = json.loads(re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", p.stderr, re.S).group(0))
    f = (f"loudnorm=I={I}:TP={TP}:LRA={LRA}:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
         f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    run(["ffmpeg","-v","error","-y","-i",src,"-af",f,"-ar","48000","-c:a","pcm_s24le",dst])
    return j

def qc(f, target, tp_max, tol=1.0, gap=1.5):
    m = ebur128(f)
    st = run(["ffmpeg","-nostats","-i",f,"-af","astats=metadata=0","-f","null","-"]).stderr
    peaks = [float(x) for x in re.findall(r"Peak level dB:\s+(-?[\d.]+)", st)]
    sil = run(["ffmpeg","-nostats","-i",f,"-af",f"silencedetect=noise=-50dB:d={gap}","-f","null","-"]).stderr
    gaps = [{"start": float(a), "dur": float(b)} for a, b in re.findall(r"silence_start: ([\d.]+)[\s\S]*?silence_duration: ([\d.]+)", sil)]
    r = {"integrated_lufs": m["I"], "true_peak_dbtp": m["TP"], "lra": m["LRA"], "sample_peak_db": max(peaks) if peaks else None,
         "silence_gaps_ge_%ss" % gap: gaps}
    r["pass"] = abs(m["I"] - target) <= tol and m["TP"] <= tp_max + 0.05 and not gaps
    return r

def main():
    a = argparse.ArgumentParser()
    a.add_argument("--vo", required=True); a.add_argument("--music"); a.add_argument("--sfx-cues")
    a.add_argument("--out", required=True); a.add_argument("--report")
    a.add_argument("--target-lufs", type=float, default=-14.0); a.add_argument("--tp", type=float, default=-1.0)
    a.add_argument("--vo-lufs", type=float, default=-17.0); a.add_argument("--music-lufs", type=float, default=-26.0)
    a.add_argument("--duck-db-threshold", type=float, default=0.06, help="sidechain threshold (linear); 0.06+ratio3 ≈ 5 dB GR on -17 LUFS VO")
    a.add_argument("--duck-ratio", type=float, default=3); a.add_argument("--duck-attack", type=float, default=30)
    a.add_argument("--duck-ms", type=float, default=600, help="release ms")
    a.add_argument("--vo-offset", type=float, default=0.5); a.add_argument("--tail", type=float, default=2.0)
    a.add_argument("--no-vo-chain", action="store_true"); a.add_argument("--mp4-video")
    a.add_argument("--keep-tmp", action="store_true", help="keep the intermediate WAVs for debugging")
    a = a.parse_args()
    tmp = tempfile.mkdtemp(prefix="mix_")
    try:
        _mix(a, tmp)
    finally:
        if not a.keep_tmp:
            shutil.rmtree(tmp, ignore_errors=True)

def _mix(a, tmp):
    P = lambda n: os.path.join(tmp, n)
    vo = P("vo.wav")
    if a.no_vo_chain: run(["ffmpeg","-v","error","-y","-i",a.vo,"-ar","48000","-ac","1",vo])
    else: vo_chain(a.vo, vo)
    vo_i = ebur128(vo)["I"]; vo_gain = a.vo_lufs - vo_i
    D = duration(vo) + a.vo_offset + a.tail
    inputs = ["-i", vo]; chains = []; labels = []
    chains.append(f"[0:a]volume={vo_gain:.2f}dB,adelay={int(a.vo_offset*1000)},apad=whole_dur={D},aformat=channel_layouts=stereo,asplit=2[vo][vosc]")
    labels.append("[vo]"); idx = 1
    if a.music:
        mi = ebur128(a.music)["I"]; mg = a.music_lufs - mi
        inputs += ["-stream_loop","-1","-i",a.music]
        chains.append(f"[{idx}:a]atrim=0:{D},asetpts=PTS-STARTPTS,volume={mg:.2f}dB,afade=t=in:d=0.5,afade=t=out:st={D-2.0}:d=2.0:curve=exp,aformat=channel_layouts=stereo[mus]")
        chains.append(f"[mus][vosc]sidechaincompress=threshold={a.duck_db_threshold}:ratio={a.duck_ratio}:attack={a.duck_attack}:release={a.duck_ms}:makeup=1[musd]")
        labels.append("[musd]"); idx += 1
    else:
        chains[0] = chains[0].replace("asplit=2[vo][vosc]", "anull[vo]")
    n_sfx = 0
    if a.sfx_cues:
        cj = json.load(open(a.sfx_cues)); fps = cj.get("fps", 30); base = os.path.dirname(os.path.abspath(a.sfx_cues))
        for c in cj["cues"]:
            t = c["time_s"] if "time_s" in c else c["frame"] / fps
            f = c["file"] if os.path.isabs(c["file"]) else os.path.join(base, c["file"])
            anc = c.get("anchor", "onset")
            if anc == "peak": t -= c.get("peak_ms", 0) / 1000
            elif anc == "end": t -= duration(f)
            t = max(0.0, t); inputs += ["-i", f]
            chains.append(f"[{idx}:a]aformat=channel_layouts=stereo,volume={c.get('gain_db',-10)}dB,adelay={int(round(t*1000))}:all=1,apad=whole_dur={D}[s{n_sfx}]")
            labels.append(f"[s{n_sfx}]"); idx += 1; n_sfx += 1
    chains.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0:duration=longest,atrim=0:{D},alimiter=limit=0.89:level=disabled[mix]")
    pre = P("premaster.wav")
    run(["ffmpeg","-v","error","-y"] + inputs + ["-filter_complex", ";".join(chains), "-map", "[mix]", "-ar","48000","-c:a","pcm_s24le", pre])
    j = loudnorm_two_pass(pre, a.out, a.target_lufs, a.tp)
    rep = qc(a.out, a.target_lufs, a.tp)
    rep.update({"premaster_measure": j, "vo_gain_db": round(vo_gain, 2), "duration_s": round(D, 2), "sfx_cues": n_sfx})
    if a.keep_tmp: rep["tmpdir"] = tmp
    if a.mp4_video:
        mp4 = os.path.splitext(a.out)[0] + ".mp4"
        run(["ffmpeg","-v","error","-y","-i",a.mp4_video,"-i",a.out,"-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","256k","-shortest","-movflags","+faststart",mp4])
        rep["mp4"] = mp4; rep["mp4_post_encode"] = ebur128(mp4)
    if a.report: json.dump(rep, open(a.report, "w"), indent=2)
    print(json.dumps(rep, indent=2)); sys.exit(0 if rep["pass"] else 1)

if __name__ == "__main__":
    main()
