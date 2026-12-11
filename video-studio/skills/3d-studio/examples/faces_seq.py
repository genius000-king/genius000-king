"""Face timeline for the 8 s motion test -> edit/faces/seq/face_0001.png ... (22x22, hard LED edges).
Run with system python3 (numpy + Pillow). Frame numbers match the Blender timeline (24 fps, 144 BPM = 10 f/beat)."""
import os, sys, numpy as np
from PIL import Image

N = 22
YY, XX = np.mgrid[0:N, 0:N].astype(np.float32)      # pixel centres at integer coords, row 0 = top
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "edit", "faces", "seq")


def capsule(cx, cy, w, h):
    """Hard-edged rounded bar (an LED 'eye'): w,h in dots."""
    hw, hh = w / 2, max(h / 2, 0.5)
    dx = np.maximum(np.abs(XX - cx) - (hw - min(hw, hh)), 0)
    dy = np.maximum(np.abs(YY - cy) - (hh - min(hw, hh)), 0)
    return (np.sqrt(dx * dx + dy * dy) <= min(hw, hh) + 0.05).astype(np.float32)


def eyes(open_=1.0, look=(0, 0), w=3.0, h=6.0, gap=4.5):
    g = np.zeros((N, N), np.float32)
    for sx in (-1, 1):
        g = np.maximum(g, capsule(10.5 + sx * gap + look[0], 9.5 + look[1], w, max(1.0, h * open_)))
    return g


def happy(look=(0, 0)):
    g = np.zeros((N, N), np.float32)
    for sx in (-1, 1):
        cx, cy = 10.5 + sx * 4.5 + look[0], 11.0 + look[1]
        d = np.sqrt((XX - cx) ** 2 + (YY - cy) ** 2)
        g = np.maximum(g, ((np.abs(d - 2.6) < 0.62) & (YY < cy - 0.3)).astype(np.float32))
    return g


def heart(s=1.0):
    x = (XX - 10.5) / (6.2 * s); y = -(YY - 9.6) / (6.2 * s)
    return (((x * x + y * y - 1) ** 3 - x * x * y ** 3) < 0).astype(np.float32)


def ring(r):
    d = np.sqrt((XX - 10.5) ** 2 + (YY - 10.5) ** 2)
    return (np.abs(d - r) < 0.7).astype(np.float32)


def bars(t, seed=3):
    rng = np.random.default_rng(seed)
    ph = rng.uniform(0, 6.28, N); fr = rng.uniform(5, 11, N)
    lv = (0.5 + 0.5 * np.sin(t * fr + ph)) * (0.55 + 0.45 * np.sin(np.linspace(0, np.pi, N)))
    hgt = (lv * 15).astype(int)
    return ((N - 3 - YY) < hgt[None, :]).astype(np.float32) * (YY <= N - 3) * (XX >= 2) * (XX <= N - 3)


def face_at(f):
    """The performance. Beat grid: 10 frames (whips land f35, f59; montage cuts every 10 f from f85)."""
    t = f / 24.0
    if f < 12:
        return np.zeros((N, N))                                         # asleep, display off
    if f < 26:
        return ring((f - 12) / 14 * 14) * 0.9                            # power-on sweep
    if f < 35:
        return eyes(open_=min(1, (f - 26) / 4) * 0.25 + 0.05)            # sleepy slit
    if f < 46:
        return eyes(1.0)                                                 # wide awake on the first whip
    if f < 50:
        return eyes(open_=[0.5, 0.1, 0.4, 0.9][f - 46])                  # blink
    if f < 55:
        return eyes(1.0, look=(1.5, -0.5))
    if f < 66:
        return eyes(1.0, look=(-2.0, 0))                                 # glance left
    if f < 72:
        return eyes(1.0, look=(2.0, 0))                                  # glance right
    if f < 85:
        return happy()                                                   # pleased
    seq = [happy(), heart(0.8 + 0.08 * ((f % 10) < 3)), eyes(1.0, look=(0, -2)), bars(t), heart(0.9), eyes(1.0, look=(1, 1))]
    if f < 145:
        return seq[min((f - 85) // 10, 5)]
    if f < 182:
        return bars(t)                                                   # dancing: equaliser to the track
    return happy()


def main():
    os.makedirs(OUT, exist_ok=True)
    for f in range(1, 193):
        g = np.clip(face_at(f), 0, 1)
        Image.fromarray((g * 255).astype(np.uint8), "L").save(f"{OUT}/face_{f:04d}.png")
    print("faces ->", OUT)


if __name__ == "__main__":
    sys.exit(main())
