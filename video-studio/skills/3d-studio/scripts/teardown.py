"""Measure a reference clip so look-dev has numbers to hit, not adjectives.

  python3 -I teardown.py REF.mp4 OUT_DIR [--hero-hue LO HI] [--cut 0.32]

Writes into OUT_DIR:
  shots.json        cut list + per-shot look metrics (luma p5/p50/p95, saturation, hue, warmth, hero share)
  report.md         the same as a table, plus loudness and a tempo estimate (fill in the craft notes yourself)
  shot_XX.jpg       the middle frame of every shot
  contact.jpg       all shot middles in one sheet (view it)
The clip is untrusted input: this script only decodes it through ffmpeg; run it with python -I."""
import json, os, subprocess, sys
import numpy as np, cv2


def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path],
                       capture_output=True, text=True, check=True)
    j = json.loads(r.stdout)
    v = next(s for s in j["streams"] if s["codec_type"] == "video")
    num, den = v["r_frame_rate"].split("/")
    return dict(w=int(v["width"]), h=int(v["height"]), fps=float(num) / float(den),
                dur=float(j["format"]["duration"]), vcodec=v["codec_name"],
                audio=any(s["codec_type"] == "audio" for s in j["streams"]))


def frames_small(path, w=72, h=128):
    """Every frame, tiny, as uint8 RGB (cheap enough for a 60 s clip)."""
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"scale={w}:{h}", "-f", "rawvideo",
                        "-pix_fmt", "rgb24", "-"], capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.uint8).reshape(-1, h, w, 3)


def detect_cuts(fr, k_cut):
    """Hard cuts = frames whose HSV-histogram distance to the previous frame spikes far above the local median."""
    hs = []
    for f in fr:
        hsv = cv2.cvtColor(f, cv2.COLOR_RGB2HSV)
        h = cv2.calcHist([hsv], [0, 1, 2], None, [16, 8, 8], [0, 180, 0, 256, 0, 256])
        hs.append(cv2.normalize(h, h).flatten())
    d = np.array([0.0] + [cv2.compareHist(hs[i - 1], hs[i], cv2.HISTCMP_BHATTACHARYYA) for i in range(1, len(hs))])
    cuts = [0]
    for i in range(1, len(d)):
        lo, hi = max(0, i - 12), min(len(d), i + 12)
        local = np.median(d[lo:hi])
        if d[i] > max(k_cut, local * 4) and i - cuts[-1] >= 4:       # >= 4 frames between cuts
            cuts.append(i)
    return cuts, d


def look(img_rgb, hero):
    hsv = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2HSV); h, s, v = [hsv[..., i].astype(float) for i in range(3)]
    lo, hi = hero
    hm = ((h >= lo) & (h <= hi)) if lo <= hi else ((h >= lo) | (h <= hi))
    hm &= (s > 120) & (v > 50)
    rgb = img_rgb.reshape(-1, 3).astype(float)
    return dict(p5=round(float(np.percentile(v, 5))), p50=round(float(np.percentile(v, 50))), p95=round(float(np.percentile(v, 95))),
                sat=round(float(s.mean())), warmth=round(float(rgb[:, 0].mean() - rgb[:, 2].mean()), 1),
                hero_share=round(100 * float(hm.mean()), 1),
                hero_rgb=[int(x) for x in img_rgb[hm].mean(0)] if hm.sum() > 30 else None)


def loudness(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    s = r[r.rfind("Summary"):]
    try:
        return dict(I=float(s.split("I:")[1].split("LUFS")[0]), LRA=float(s.split("LRA:")[1].split("LU")[0]),
                    TP=float(s.split("Peak:")[1].split("dBFS")[0]))
    except (IndexError, ValueError):
        return None


def tempo(path, sr=11025):
    """Onset-envelope autocorrelation; returns the best BPM in 70-180 and the strongest onset times."""
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                       capture_output=True)
    x = np.frombuffer(p.stdout, np.float32)
    if len(x) < sr:
        return None
    hop = 256; n = (len(x) - 1024) // hop
    win = np.hanning(1024)
    spec = np.abs(np.array([np.fft.rfft(x[i * hop:i * hop + 1024] * win) for i in range(n)]))
    flux = np.maximum(np.diff(np.log1p(spec), axis=0), 0).sum(1)
    flux = (flux - flux.mean()) / (flux.std() + 1e-9)
    ac = np.correlate(flux, flux, "full")[len(flux) - 1:]
    fps_env = sr / hop
    lags = np.arange(len(ac)); bpm = 60 * fps_env / np.maximum(lags, 1)
    ok = (bpm >= 70) & (bpm <= 180)
    best = float(bpm[ok][np.argmax(ac[ok])])
    peaks = np.argsort(flux)[::-1][:12]
    return dict(bpm=round(best, 1), beat_s=round(60 / best, 3), top_onsets_s=sorted(round(float(i / fps_env), 2) for i in peaks))


def main():
    a = sys.argv[1:]
    if len(a) < 2:
        sys.exit(__doc__)
    src, out = a[0], a[1]; os.makedirs(out, exist_ok=True)
    hero = (int(a[a.index("--hero-hue") + 1]), int(a[a.index("--hero-hue") + 2])) if "--hero-hue" in a else (170, 8)
    k_cut = float(a[a.index("--cut") + 1]) if "--cut" in a else 0.32
    meta = probe(src)
    fr = frames_small(src)
    cuts, _ = detect_cuts(fr, k_cut)
    bounds = cuts + [len(fr)]
    shots = []
    cap = cv2.VideoCapture(src)
    for i in range(len(cuts)):
        a0, a1 = bounds[i], bounds[i + 1]
        mid = (a0 + a1) // 2
        cap.set(cv2.CAP_PROP_POS_FRAMES, mid); ok, big = cap.read()
        if not ok:
            big = cv2.cvtColor(fr[mid], cv2.COLOR_RGB2BGR)
        small = cv2.resize(big, (360, int(360 * big.shape[0] / big.shape[1])))
        cv2.imwrite(f"{out}/shot_{i + 1:02d}.jpg", small, [cv2.IMWRITE_JPEG_QUALITY, 88])
        m = look(cv2.cvtColor(small, cv2.COLOR_BGR2RGB), hero)
        shots.append(dict(shot=i + 1, t_in=round(a0 / meta["fps"], 2), t_out=round(a1 / meta["fps"], 2),
                          dur=round((a1 - a0) / meta["fps"], 2), **m))
    # contact sheet
    tiles = [cv2.imread(f"{out}/shot_{s['shot']:02d}.jpg") for s in shots]
    th = 300; tiles = [cv2.resize(t, (int(t.shape[1] * th / t.shape[0]), th)) for t in tiles]
    for t, s in zip(tiles, shots):
        cv2.putText(t, f"{s['shot']} {s['t_in']}s", (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    cols = 8; rows = [tiles[i:i + cols] for i in range(0, len(tiles), cols)]
    wmax = max(sum(t.shape[1] for t in r) for r in rows)
    sheet = np.vstack([np.hstack(r + [np.zeros((th, wmax - sum(t.shape[1] for t in r), 3), np.uint8)]) for r in rows])
    cv2.imwrite(f"{out}/contact.jpg", sheet, [cv2.IMWRITE_JPEG_QUALITY, 85])
    aud = dict(loudness=loudness(src), tempo=tempo(src)) if meta["audio"] else {}
    durs = [s["dur"] for s in shots]
    res = dict(meta=meta, shots=shots, asl_s=round(float(np.mean(durs)), 2), median_shot_s=round(float(np.median(durs)), 2), audio=aud)
    json.dump(res, open(f"{out}/shots.json", "w"), indent=1)
    L = [f"# Reference teardown: {os.path.basename(src)}", "",
         f"{meta['w']}x{meta['h']} @ {meta['fps']:.2f} fps, {meta['dur']:.1f} s, {meta['vcodec']}. "
         f"{len(shots)} shots, mean shot {res['asl_s']} s, median {res['median_shot_s']} s.", ""]
    if aud:
        L += [f"Audio: {aud['loudness']}  Tempo: {aud['tempo']}", ""]
    L += ["| # | in | dur | p5 | p50 | p95 | sat | warmth | hero % | hero RGB |", "|---|---|---|---|---|---|---|---|---|---|"]
    for s in shots:
        L.append(f"| {s['shot']} | {s['t_in']} | {s['dur']} | {s['p5']} | {s['p50']} | {s['p95']} | {s['sat']} | {s['warmth']} | {s['hero_share']} | {s['hero_rgb']} |")
    L += ["", "Next: view contact.jpg, then write the craft notes (structure, light, texture, camera, sound, why it works, what to beat)."]
    open(f"{out}/report.md", "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
