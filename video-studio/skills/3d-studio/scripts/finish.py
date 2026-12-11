"""Plates -> delivered master. Upscale + optical finish + H.264 BT.709, audio mastered to target with the
true peak measured on the ENCODED file (AAC overshoots the PCM master by ~1.5 dB).

  python3 -I finish.py FRAMES_DIR OUT.mp4 [--size 1080x1920] [--fps 24] [--audio mix.wav] [--lufs -14]
                       [--holds holds.json] [--overlay overlay_dir] [--bloom 0.82] [--grain 0.012] [--sheet]

FRAMES_DIR holds f0001.png... (any count, contiguous). holds.json {frame: source} fills frames that were not
rendered. overlay_dir/f####.png (RGBA, final size) is composited after the finish: text and logos live there,
never inside the 3D or an AI model. --sheet also writes OUT_contact.jpg (5 frames) for review."""
import json, os, subprocess, sys
import numpy as np, cv2


def arg(a, k, d=None):
    return a[a.index(k) + 1] if k in a else d


def finisher(W, H, bloom_t, grain, seed=11):
    rng = np.random.default_rng(seed)
    YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
    vig = 1 - 0.22 * (((XX - W / 2) / (W * 0.62)) ** 2 + ((YY - H / 2) / (H * 0.62)) ** 2)

    def f(img):
        x = cv2.resize(img, (W, H), interpolation=cv2.INTER_LANCZOS4).astype(np.float32) / 255.0
        x = np.clip(x + (x - cv2.GaussianBlur(x, (0, 0), 1.2)) * 0.55, 0, 1)          # upscale crispness
        lum = x @ np.array([0.0722, 0.7152, 0.2126], np.float32)
        hot = np.clip((lum - bloom_t) / (1 - bloom_t), 0, 1)[..., None] * x            # emitters + sun hits
        s = W / 1080
        x = x + cv2.GaussianBlur(hot, (0, 0), 6 * s) * 0.55 + cv2.GaussianBlur(hot, (0, 0), 22 * s) * 0.25
        x = x + cv2.GaussianBlur(np.clip(x - 0.7, 0, 1), (0, 0), 14 * s) * np.array([0.05, 0.12, 0.35], np.float32)
        x = x * vig[..., None]
        g = cv2.resize(rng.standard_normal((H // 2, W // 2)).astype(np.float32), (W, H)) * grain
        x = x + g[..., None] * (0.6 + 0.4 * (1 - lum[..., None]))                      # more grain in shadows
        return (np.clip(x, 0, 1) * 255 + 0.5).astype(np.uint8)
    return f


def over(base, rgba):
    a = rgba[..., 3:4].astype(np.float32) / 255.0
    return (base * (1 - a) + rgba[..., :3] * a + 0.5).astype(np.uint8)


def lufs(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    s = r[r.rfind("Summary"):]
    return float(s.split("I:")[1].split("LUFS")[0]), float(s.split("Peak:")[1].split("dBFS")[0])


def master_audio(pic, wav, out, target, work):
    am = os.path.join(work, "audio_master.wav")
    I0, _ = lufs(wav); G = target - I0 + 0.3; lim = 0.63
    for _ in range(5):
        for _ in range(2):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-af",
                            f"volume={G:.2f}dB,aresample=192000,alimiter=limit={lim}:level=false:attack=2:release=80:asc=1,aresample=48000",
                            "-c:a", "pcm_s24le", am], check=True)
            I1, _ = lufs(am); G += target - I1
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", pic, "-i", am, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                        "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", out], check=True)
        I2, TP2 = lufs(out)
        print(f"audio: limiter {lim} gain {G:+.1f} dB -> {I2} LUFS, {TP2} dBTP (on the AAC file)")
        if TP2 <= -1.2 and abs(I2 - target) <= 1.0:
            return I2, TP2
        lim = round(lim * 0.89, 3)
    return I2, TP2


def main():
    a = sys.argv[1:]
    if len(a) < 2:
        sys.exit(__doc__)
    fdir, out = a[0], a[1]
    W, H = map(int, arg(a, "--size", "1080x1920").split("x")); fps = arg(a, "--fps", "24")
    holds = {int(k): v for k, v in json.load(open(arg(a, "--holds"))).items()} if "--holds" in a else {}
    ov = arg(a, "--overlay")
    names = sorted(n for n in os.listdir(fdir) if n.startswith("f") and n.endswith(".png"))
    last = max([int(n[1:5]) for n in names] + list(holds))
    missing = [f for f in range(1, last + 1) if f not in holds and
               (not os.path.exists(f"{fdir}/f{f:04d}.png") or os.path.getsize(f"{fdir}/f{f:04d}.png") == 0)]
    if missing:
        sys.exit(f"{len(missing)} frames missing or still rendering (0 bytes), first: {missing[:8]}")
    work = os.path.splitext(out)[0] + "_work"; os.makedirs(work, exist_ok=True)
    pic = os.path.join(work, "picture.mp4") if "--audio" in a else out
    fin = finisher(W, H, float(arg(a, "--bloom", 0.82)), float(arg(a, "--grain", 0.012)))
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", fps,
                           "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p",
                           "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                           "-movflags", "+faststart", pic], stdin=subprocess.PIPE)
    sheet_at = {1, last // 4, last // 2, 3 * last // 4, last}; sheet = []
    for f in range(1, last + 1):
        src = holds.get(f, f)
        x = fin(cv2.imread(f"{fdir}/f{src:04d}.png"))         # held frames still get fresh grain: no frozen-noise look
        if ov and os.path.exists(f"{ov}/f{f:04d}.png"):
            x = over(x, cv2.imread(f"{ov}/f{f:04d}.png", cv2.IMREAD_UNCHANGED))
        ff.stdin.write(x.tobytes())
        if f in sheet_at:
            sheet.append(cv2.resize(x, (W * 360 // H, 360)))
    ff.stdin.close(); ff.wait()
    if "--sheet" in a:
        cv2.imwrite(os.path.splitext(out)[0] + "_contact.jpg", np.hstack(sheet))
    if "--audio" in a:
        master_audio(pic, arg(a, "--audio"), out, float(arg(a, "--lufs", -14)), work)
    print("DONE", out, f"{last} frames ({len(holds)} held)")


if __name__ == "__main__":
    main()
