"""Measure a frame against the reference look: hero-red share and colour, background saturation/value,
luma percentiles, key:fill on the hero (p90/p10 of red-pixel luma). Usage: metrics.py img [img ...]"""
import sys, cv2, numpy as np

def measure(path):
    f = cv2.imread(path)
    if f.shape[1] > 720:
        f = cv2.resize(f, (720, int(720 * f.shape[0] / f.shape[1])))
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV); h, s, v = [hsv[..., i].astype(float) for i in range(3)]
    red = ((h < 8) | (h > 170)) & (s > 120) & (v > 50)
    rest = ~red
    rgb = f[red].mean(0)[::-1].astype(int) if red.any() else [0, 0, 0]
    rl = v[red]
    kf = np.percentile(rl, 90) / max(np.percentile(rl, 10), 1) if red.sum() > 50 else 0
    return dict(red_share=round(100 * red.mean(), 1), red_rgb=list(rgb), red_hue=round(float(np.median(h[red])), 1) if red.any() else 0,
                bg_sat=round(s[rest].mean()), bg_val=round(v[rest].mean()), p5=np.percentile(v, 5), p95=np.percentile(v, 95),
                key_fill=round(kf, 2))

for p in sys.argv[1:]:
    print(p.split("/")[-1], measure(p))
