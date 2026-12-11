"""Finish the motion test: 540x960 plates -> 1080x1920, LED bloom, halation, vignette, grain -> H.264,
then master the audio (measured gain + oversampled limiter, true peak checked on the AAC file) and mux.
Usage: python3 finish.py RENDER_DIR   (expects RENDER_DIR/frames/f0001..f0192.png)"""
import os, sys, subprocess, json
import numpy as np, cv2

W, H, FPS, N = 1080, 1920, 24, 192
HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.dirname(HERE)
rng = np.random.default_rng(11)
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = 1 - 0.22 * (((XX - W / 2) / (W * 0.62)) ** 2 + ((YY - H / 2) / (H * 0.62)) ** 2)


def finish(img):
    x = cv2.resize(img, (W, H), interpolation=cv2.INTER_LANCZOS4).astype(np.float32) / 255.0
    blur = cv2.GaussianBlur(x, (0, 0), 1.2)
    x = np.clip(x + (x - blur) * 0.55, 0, 1)                                    # recover upscale crispness
    lum = x @ np.array([0.0722, 0.7152, 0.2126], np.float32)                      # BGR luma
    hot = np.clip((lum - 0.82) / 0.18, 0, 1)[..., None] * x                       # LEDs + sun hits only
    x = x + cv2.GaussianBlur(hot, (0, 0), 6) * 0.55 + cv2.GaussianBlur(hot, (0, 0), 22) * 0.25
    hal = cv2.GaussianBlur(np.clip(x - 0.7, 0, 1), (0, 0), 14) * np.array([0.05, 0.12, 0.35], np.float32)
    x = x + hal                                                                   # warm film halation
    x = x * VIG[..., None]
    g = rng.standard_normal((H // 2, W // 2)).astype(np.float32)
    g = cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR) * 0.012
    x = x + g[..., None] * (0.6 + 0.4 * (1 - lum[..., None]))
    return (np.clip(x, 0, 1) * 255 + 0.5).astype(np.uint8)


def lufs(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    s = r[r.rfind("Summary"):]
    I = float(s.split("I:")[1].split("LUFS")[0]); TP = float(s.split("Peak:")[1].split("dBFS")[0])
    return I, TP


def main(rdir):
    frames = os.path.join(rdir, "frames"); work = os.path.join(rdir, "work"); os.makedirs(work, exist_ok=True)
    pic = os.path.join(work, "picture.mp4")
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p",
                           "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", pic], stdin=subprocess.PIPE)
    for f in range(1, N + 1):
        img = cv2.imread(os.path.join(frames, f"f{f:04d}.png"))
        ff.stdin.write(finish(img).tobytes())
    ff.stdin.close(); ff.wait()
    # audio
    stems = os.path.join(PROJ, "audio", "stems")
    subprocess.run(["python3", "-I", os.path.join(PROJ, "audio", "beat.py"), stems], check=True, capture_output=True)
    pre = os.path.join(stems, "mix.wav"); am = os.path.join(work, "audio_master.wav")
    out = os.path.join(rdir, os.path.basename(rdir.rstrip("/")) + ".mp4")
    I0, _ = lufs(pre); G = -14 - I0 + 0.3; lim = 0.63
    for _ in range(4):
        for _ in range(2):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", pre, "-af",
                            f"volume={G:.2f}dB,aresample=192000,alimiter=limit={lim}:level=false:attack=2:release=80:asc=1,aresample=48000",
                            "-c:a", "pcm_s24le", am], check=True)
            I1, _ = lufs(am); G += -14 - I1
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", pic, "-i", am, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                        "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", out], check=True)
        I2, TP2 = lufs(out)
        print(f"audio: limit {lim} gain {G:.1f} dB -> I {I2} LUFS, TP {TP2} dBTP")
        if TP2 <= -1.2:
            break
        lim = round(lim * 0.89, 3)
    print("DONE", out)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
