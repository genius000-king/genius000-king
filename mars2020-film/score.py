"""Original score + frame-locked SFX for the Mars 2020 film (~86 s). Everything is synthesised (no samples, no licences).
120 BPM (one beat = 12 frames), D minor -> D major at touchdown (f1216).
Usage: python3 score.py OUT_DIR  -> music.wav, sfx.wav, mix.wav (48 kHz float32, unmastered)"""
import os, sys, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve

SR = 48000
FPS = 24
NF = 2055                              # edit length: 1-1335 + SLC-41 (96) + explainer (240) + Ingenuity (336) + end (48)
N = int(SR * NF / FPS) + SR          # one second of tail
rng = np.random.default_rng(2020)


def T(f):
    """Shot (source) frame -> position on the edited timeline. Story order: 1-96, SLC-41 (1441-1536), 97-504,
    ascent explainer (1537-1776), 505-1335, Ingenuity (1777-2112), end (1393-1440). Surface frames 1336-1392 are cut.
    Every cue below is written in source frames and goes through here."""
    if f <= 96:
        return f
    if 1441 <= f <= 1536:
        return f - 1344
    if 1537 <= f <= 1776:
        return f - 936
    if 1777 <= f <= 2112:
        return f - 105
    if 1393 <= f:
        return f + 615
    return f + 96 if f < 505 else f + 336


def fr(f):                            # frame -> seconds on the timeline (frame f starts at (T(f)-1)/24)
    return (T(f) - 1) / FPS


def bp(x, lo, hi, o=2):
    return sosfilt(butter(o, [lo, hi], "bandpass", fs=SR, output="sos"), x)


def hp(x, f, o=2):
    return sosfilt(butter(o, f, "highpass", fs=SR, output="sos"), x)


def lp(x, f, o=2):
    return sosfilt(butter(o, f, "lowpass", fs=SR, output="sos"), x)


def env(n, a=0.002, d=0.2, curve=4.0):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t * curve / max(d, 1e-4))


def place(buf, x, t, g=1.0):
    i = int(t * SR)
    if i >= len(buf) or i + len(x) <= 0:
        return
    if i < 0:
        x = x[-i:]; i = 0
    x = x[: len(buf) - i]
    buf[i:i + len(x)] += x * g


def note(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def curve(points, n0, n1):
    """Piecewise-linear automation over samples [n0, n1) from [(frame, value)]."""
    t = (np.arange(n0, n1) / SR) * FPS + 1
    fx = [T(p[0]) for p in points]; vy = [p[1] for p in points]
    return np.interp(t, fx, vy)


def reverb(x, secs=2.5, mix=0.25, seed=1):
    r = np.random.default_rng(seed)
    n = int(secs * SR); t = np.arange(n) / SR
    ir = r.standard_normal(n) * np.exp(-t * 6.9 / secs)
    ir = lp(ir, 5000); ir /= np.sqrt((ir ** 2).sum())
    wet = fftconvolve(x, ir)[: len(x)]
    return x * (1 - mix) + wet * mix * 2.2


def noise(n, color="white"):
    x = rng.standard_normal(n)
    if color == "brown":
        x = np.cumsum(x); x -= lp(x, 8); x /= (np.abs(x).max() + 1e-9)
    elif color == "pink":
        X = np.fft.rfft(x); f = np.arange(len(X)); f[0] = 1; x = np.fft.irfft(X / np.sqrt(f), n); x /= np.abs(x).max()
    return x


# ------------------------------------------------------------------ music voices
def pad(ms, dur, cutoff=1300, g=0.22, att=0.5, rel=0.8):
    n = int(dur * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for m in ms:
        for det in (-0.09, 0.0, 0.08):
            ph = rng.uniform(0, 1)
            x += 2 * ((note(m + det) * t + ph) % 1) - 1
    x = lp(x / (len(ms) * 3), cutoff, 2)
    e = np.minimum(1, t / att) * np.minimum(1, (dur - t) / rel).clip(0, 1)
    return x * e * g


def braam(m, dur=3.0, g=0.5):
    """Low brass-like hit: stacked saws through an opening then closing filter, slight drive."""
    n = int(dur * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for mm, w in ((m, 1.0), (m + 12, 0.6), (m + 7, 0.45), (m - 12, 0.8)):
        for det in (-0.07, 0.07):
            x += w * (2 * ((note(mm + det) * t) % 1) - 1)
    cut = 150 + 1600 * np.exp(-((t - 0.25) ** 2) / 0.12)
    out = np.zeros(n)
    for k in range(0, n, 2400):                      # block-wise filter sweep
        seg = x[k:k + 2400]; out[k:k + 2400] = lp(seg, float(cut[k]), 2)
    out = np.tanh(out * 0.6)
    return out * env(n, 0.05, dur, 2.2) * g


def drum(f0=60, dur=1.2, g=0.8, snap=0.3):
    """Big cinematic tom/taiko."""
    n = int(dur * SR); t = np.arange(n) / SR
    f = f0 + f0 * 1.6 * np.exp(-t * 28)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, dur * 0.5, 4)
    sk = bp(rng.standard_normal(n), 200, 3000) * env(n, 0.0005, 0.06, 5) * snap
    return np.tanh((body + sk) * 1.4) * g


def pluck(m, dur=0.45, g=0.16):
    n = int(dur * SR); t = np.arange(n) / SR
    f = note(m)
    x = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 9) + 0.12 * np.sin(2 * np.pi * 3.01 * f * t) * np.exp(-t * 14)
    return x * env(n, 0.002, dur, 4) * g


def bell(m, dur=1.6, g=0.12):
    n = int(dur * SR); t = np.arange(n) / SR; f = note(m)
    mod = np.sin(2 * np.pi * f * 3.5 * t) * 2.2 * np.exp(-t * 3)
    return np.sin(2 * np.pi * f * t + mod) * env(n, 0.002, dur, 3.2) * g


def tick(g=0.06):
    n = int(0.03 * SR); return hp(rng.standard_normal(n), 6000, 4) * env(n, 0.0005, 0.02, 5) * g


def pulse_bass(m, dur, g=0.25):
    n = int(dur * SR); t = np.arange(n) / SR; f = note(m)
    x = 0.6 * np.sign(np.sin(2 * np.pi * f * t)) + 0.5 * (2 * ((f * t) % 1) - 1)
    x = lp(x, 500, 2)
    return np.tanh(x * 1.5) * env(n, 0.004, dur, 3) * g


# ------------------------------------------------------------------ SFX voices
def pyro(g=0.9, bright=1.0):
    """Pyrotechnic separation bolt: sharp crack + short metallic ring + low thump."""
    n = int(0.9 * SR); t = np.arange(n) / SR
    crack = hp(rng.standard_normal(n), 1500) * env(n, 0.0002, 0.012, 5) * bright
    ring = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) * a for f, d, a in ((1730, 18, 0.12), (2610, 25, 0.08), (920, 12, 0.1)))
    thump = np.sin(2 * np.pi * (55 + 90 * np.exp(-t * 40)) * t) * env(n, 0.001, 0.25, 4) * 0.8
    return reverb((crack + ring + thump) * g, 1.2, 0.2, seed=3)


def whoosh(dur=0.6, g=0.25):
    n = int(dur * SR); t = np.arange(n) / SR
    x = rng.standard_normal(n); e = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 2.5
    out = np.zeros(n)
    for k in range(0, n, 2400):
        c = 300 + 3500 * e[min(k + 1200, n - 1)]
        out[k:k + 2400] = bp(x[k:k + 2400], c * 0.5, min(c * 1.6, 20000), 2)
    return out * e * g


def rumble(n0, n1, amp_pts, lp_pts=None, crackle=0.0, seed=5):
    """Rocket roar: brown + filtered noise, amplitude and brightness automated per frame."""
    n = n1 - n0
    r = np.random.default_rng(seed)
    b = np.cumsum(r.standard_normal(n)); b = hp(b, 18, 2); b /= np.abs(b).max() + 1e-9
    w = bp(r.standard_normal(n), 60, 900, 2); w /= np.abs(w).max() + 1e-9
    x = b * 0.8 + w * 0.5
    if crackle:
        c = np.zeros(n); idx = r.integers(0, n, int(n / SR * 140)); c[idx] = r.standard_normal(len(idx))
        c = bp(c, 800, 6000) * 6
        x += c * crackle
    if lp_pts:
        cut = curve(lp_pts, n0, n1); out = np.zeros(n)
        for k in range(0, n, 4800):
            out[k:k + 4800] = lp(x[k:k + 4800], float(cut[k]), 2)
        x = out
    return np.tanh(x * 1.3) * curve(amp_pts, n0, n1)


def servo(dur, f0=180, f1=320, g=0.12):
    n = int(dur * SR); t = np.arange(n) / SR
    f = f0 + (f1 - f0) * np.sin(np.pi * np.clip(t / dur, 0, 1))
    ph = np.cumsum(f) / SR
    x = (2 * (ph % 1) - 1) * (1 + 0.3 * np.sign(np.sin(2 * np.pi * ph * 0.25)))
    x = bp(x, 150, 2500)
    e = np.minimum(1, t / 0.05) * np.minimum(1, (dur - t) / 0.08).clip(0, 1)
    return x * e * g


def rotor(n0, n1, f_start, f_full):
    """Ingenuity: two counter-rotating 2-blade rotors, 2,537 rpm -> blade pass ~84.6 Hz, buzzy harmonics."""
    n = n1 - n0
    spin = np.clip(curve([(f_start, 0.0), (f_full, 1.0)], n0, n1), 0, 1)
    f = 84.6 * spin ** 0.8
    ph = np.cumsum(f) / SR
    x = np.zeros(n)
    for h, a in ((1, 1.0), (2, 0.55), (3, 0.35), (4, 0.2), (6, 0.12)):
        x += a * np.sin(2 * np.pi * h * ph + h)
    x += 0.4 * bp(rng.standard_normal(n), 300, 3000) * spin
    return np.tanh(x * 0.8) * spin * 0.22


def thud(g=0.7):
    n = int(0.6 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * (40 + 60 * np.exp(-t * 30)) * t) * env(n, 0.002, 0.3, 4) + lp(rng.standard_normal(n), 400) * env(n, 0.001, 0.08, 5) * 0.5) * g


def blip(m=86, dur=0.09, g=0.07):
    n = int(dur * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * note(m) * t) * env(n, 0.001, dur, 4) * g


# ------------------------------------------------------------------ arrangement
def music():
    L = np.zeros(N); R = np.zeros(N)
    B = 0.5   # seconds per beat
    D2, F2, A2, C3, D3 = 38, 41, 45, 48, 50
    # chord plan (frame ranges): Dm | Bb | F | C ... ending in D major
    plan = [(1, 97, [50, 57, 62, 65]),           # Dm (Earth, title)
            (97, 217, [46, 53, 58, 62]),         # Bb (pad: build to liftoff)
            (217, 409, [50, 57, 62, 65]),        # Dm (ascent)
            (409, 601, [48, 55, 60, 64]),        # C (staging, separation)
            (601, 721, [41, 53, 57, 60, 65]),    # F (cruise: open, wide)
            (721, 817, [46, 53, 58, 62]),        # Bb (arrival)
            (817, 1033, [50, 57, 62, 65]),       # Dm (entry, chute)
            (1033, 1129, [45, 52, 57, 61]),      # A (dominant tension)
            (1129, 1216, [46, 53, 58, 62, 64]),  # Bb add#4 (sky crane suspense)
            (1216, 1336, [50, 57, 62, 66, 69]),  # D major (touchdown -> surface)
            (1777, 1985, [43, 50, 55, 58, 62]),  # Gm (Ingenuity: slow, careful deployment, the wait)
            (1985, 1393, [50, 57, 62, 66, 69]),  # D major from the moment it leaves the ground
            (1393, 1440, [50, 57, 62, 66, 69, 74])]
    for f0, f1, ms in plan:
        p = pad(ms, fr(f1) - fr(f0) + 0.9, cutoff=900 if f0 < 1216 else 1600, g=0.20, att=0.4, rel=0.9)
        place(L, p, fr(f0)); place(R, np.roll(p, 240), fr(f0))
    # low drone through the whole of EDL
    dr = pad([D2, D2 + 7], fr(1216) - fr(817), cutoff=260, g=0.25, att=2.0, rel=0.4)
    place(L, dr, fr(817)); place(R, dr, fr(817))
    # braams on the biggest moments
    for f, m, g in ((146, D2, 0.45), (817, D2, 0.42), (954, F2 - 12, 0.32), (1216, D2, 0.5), (1985, D2, 0.4), (1393, D2, 0.38)):
        b = braam(m, 3.2, g); place(L, b, fr(f)); place(R, b, fr(f) + 0.004)
    # drums: pulse from liftoff to staging, heartbeat through entry, driving through sky crane
    for k in range(int((fr(600) - fr(146)) / B)):
        t = fr(146) + k * B
        g = 0.38 if k % 4 == 0 else 0.2
        d = drum(58 if k % 4 == 0 else 74, 0.9, g); place(L, d, t); place(R, d, t)
    for k in range(int((fr(1033) - fr(830)) / (B * 2))):       # heartbeat (lub-dub) every 2 beats
        t = fr(830) + k * B * 2
        for dt, gg in ((0.0, 0.32), (0.22, 0.2)):
            d = drum(48, 0.7, gg, snap=0.05); place(L, d, t + dt); place(R, d, t + dt)
    for k in range(int((fr(1216) - fr(1129)) / (B / 2))):      # 8th-note toms rising into touchdown
        t = fr(1129) + k * B / 2; u = k / ((fr(1216) - fr(1129)) / (B / 2))
        d = drum(70 + 30 * u, 0.5, 0.12 + 0.25 * u, snap=0.25); place(L, d, t); place(R, d, t)
    # ostinato pulse bass in 8ths (ascent + sky crane)
    seq = [D2, D2, D3, D2, C3, D2, A2, D2]
    for f0, f1, root in ((217, 600, 0), (1129, 1216, -4)):
        for k in range(int((fr(f1) - fr(f0)) / (B / 2))):
            t = fr(f0) + k * B / 2; pb = pulse_bass(seq[k % 8] + root, B / 2 * 0.95, 0.16)
            place(L, pb, t); place(R, pb, t)
    # opening: slow Dm bell motif over the Earth, swelling pad, riser into the pad cut (f97)
    for k, m in enumerate([62, 65, 69, 74, 72, 69, 65, 69]):
        t = fr(8) + k * B * 1.25; b = bell(m + 12, 2.4, 0.11)
        place(L, b * (0.7 + 0.3 * (k % 2)), t); place(R, b * (1.0 - 0.3 * (k % 2)), t + 0.012)
    sw = pad([38, 50, 57], fr(97) - fr(1), cutoff=700, g=0.22, att=3.0, rel=0.3); place(L, sw, 0.0); place(R, sw, 0.0)
    n = int(1.8 * SR); tt = np.arange(n) / SR
    rs = bp(rng.standard_normal(n), 400, 6000) * (tt / tt[-1]) ** 3 * 0.18
    place(L, rs, fr(97) - 1.8); place(R, rs[::-1][::-1], fr(97) - 1.8)
    # cruise arpeggio (bells) + ticks: F major add9 shimmer
    arp = [65, 69, 72, 76, 79, 76, 72, 69]
    for k in range(int((fr(721) - fr(601)) / (B / 2))):
        t = fr(601) + k * B / 2; b = bell(arp[k % 8] + 12, 1.4, 0.07)
        place(L, b * (0.6 + 0.4 * (k % 2)), t); place(R, b * (1.0 - 0.4 * (k % 2)), t)
        place(L, tick(0.03), t); place(R, tick(0.03), t)
    dr = pad([31, 38, 43], fr(1985) - fr(1777), cutoff=320, g=0.24, att=1.5, rel=0.6)
    place(L, dr, fr(1777)); place(R, dr, fr(1777) + 0.006)
    # Ingenuity deployment: a slow clock-like tick under the suspense chord (six days compressed into six seconds)
    for k in range(int((fr(1985) - fr(1777)) / B)):
        t = fr(1777) + k * B; place(L, tick(0.035), t); place(R, tick(0.035), t + 0.01)
    # first-flight theme: rising major plucks (wonder), then end chord
    theme = [62, 66, 69, 74, 73, 69, 71, 74, 78, 76, 74, 69, 71, 69, 66, 69]
    for k, m in enumerate(theme):
        t = fr(1985) + k * B * 0.75
        pl = pluck(m + 12, 0.8, 0.14); place(L, pl, t); place(R, pl, t + 0.01)
    for k, m in enumerate((74, 78, 81, 86)):
        b = bell(m + 12, 3.0, 0.08); place(L, b, fr(1393) + k * 0.12); place(R, b, fr(1393) + k * 0.12 + 0.02)
    # fade the very end
    L = reverb(L, 3.0, 0.3, 11); R = reverb(R, 3.0, 0.3, 12)
    end = int(fr(1436) * SR); fade = np.linspace(1, 0, len(L) - end) ** 2
    L[end:] *= fade; R[end:] *= fade
    return np.stack([L, R], 1)


def sfx():
    L = np.zeros(N); R = np.zeros(N)
    def put(x, f, g=1.0, pan=0.0):
        place(L, x, fr(f) if not isinstance(f, float) else f, g * (1 - max(pan, 0)))
        place(R, x, fr(f) if not isinstance(f, float) else f, g * (1 + min(pan, 0)))
    # launch roar: RD-180 at f121, SRBs + liftoff f146, peak, thinning with altitude, gone at BECO (f432)
    n0, n1 = int(fr(118) * SR), int(fr(436) * SR)
    rb = rumble(n0, n1, [(118, 0), (121, 0.25), (140, 0.38), (146, 0.95), (200, 1.0), (216, 0.9), (217, 0.55), (312, 0.42),
                         (313, 0.22), (408, 0.2), (409, 0.18), (428, 0.18), (432, 0.0), (436, 0.0)],
                lp_pts=[(118, 300), (146, 1800), (216, 1500), (217, 700), (312, 500), (313, 260), (432, 200)], crackle=0.25)
    place(L, rb, fr(118)); place(R, np.roll(rb, 300), fr(118))
    # pyros and staging
    for f, g in ((252, 0.7), (282, 0.7), (338, 0.6), (440, 0.85), (540, 0.5), (744, 0.6), (770, 0.45), (771, 0.4),
                 (944, 0.35), (954, 1.0), (1000, 0.6), (1046, 0.75), (1226, 0.55)):
        put(pyro(g), f)
    # RL10 ignition: soft hiss-roar, then steady (filtered, distant)
    n0, n1 = int(fr(468) * SR), int(fr(506) * SR)
    rl = rumble(n0, n1, [(468, 0), (471, 0.3), (480, 0.16), (506, 0.12)], lp_pts=[(468, 2500), (506, 900)], seed=8)
    put(rl, 468)
    # RCS puffs during the turn to entry attitude
    for f in (783, 789, 795):
        n = int(0.18 * SR); put(bp(rng.standard_normal(n), 1500, 7000) * env(n, 0.003, 0.12, 4) * 0.12, f)
    # entry: plasma roar with crackle, rising then easing
    n0, n1 = int(fr(828) * SR), int(fr(940) * SR)
    pr = rumble(n0, n1, [(828, 0), (850, 0.25), (885, 0.75), (930, 0.55), (937, 0.0), (940, 0)],
                lp_pts=[(828, 400), (885, 3000), (936, 1500)], crackle=0.6, seed=9)
    put(pr, 828)
    # parachute: mortar (pyro above) + canopy snap/inflation at f964-968, flapping wind under the chute
    n = int(0.5 * SR); snap = (bp(rng.standard_normal(n), 120, 2500) * env(n, 0.002, 0.15, 4)); put(snap * 0.7, 964)
    n0, n1 = int(fr(937) * SR), int(fr(1130) * SR)
    wind = rumble(n0, n1, [(937, 0.2), (964, 0.32), (1032, 0.25), (1033, 0.2), (1128, 0.15)], lp_pts=[(937, 1200), (1128, 800)], seed=10)
    put(wind * 0.6, 937)
    # descent engines: ignite f1066, run through the sky crane, throttle up at the cut, recede on the flyaway
    n0, n1 = int(fr(1064) * SR), int(fr(1273) * SR)
    mle = rumble(n0, n1, [(1064, 0), (1067, 0.55), (1128, 0.5), (1129, 0.45), (1216, 0.4), (1226, 0.4), (1229, 0.75),
                          (1255, 0.35), (1272, 0.08)], lp_pts=[(1064, 1800), (1229, 2600), (1272, 500)], crackle=0.1, seed=12)
    put(mle, 1064)
    # touchdown thud, then the arm servos
    put(thud(0.6), 1216)
    put(servo(fr(1322) - fr(1290), 160, 300, 0.1), 1290, pan=-0.3)
    # Ingenuity deployment (s15a, 1777-1920): thin Martian wind, cable-cutter pop, rotation motor, leg latches,
    # the 10 cm drop, rover driving away. Everything muffled: the air is ~1% of Earth's.
    n0, n1 = int(fr(1777) * SR), int(fr(2112) * SR) + int(0.4 * SR)
    put(rumble(n0, n1, [(1777, 0.0), (1785, 0.07), (2105, 0.07), (2112, 0.0)], lp_pts=[(1777, 500)], seed=31) * 0.6, 1777)
    def click(g):
        n = int(0.05 * SR); return lp(hp(rng.standard_normal(n), 1500) * env(n, 0.0003, 0.012, 5), 5000) * g
    put(click(0.35), 1795); put(thud(0.08), 1795)
    put(servo(fr(1851) - fr(1797), 90, 150, 0.05), 1797, pan=-0.2)
    for f in (1821, 1829, 1853, 1859):
        put(click(0.3), f, pan=-0.1)
    put(click(0.3), 1867); put(lp(thud(0.3), 600), 1870)
    put(servo(fr(1920) - fr(1881), 120, 210, 0.06), 1881, pan=0.3)
    # first flight (s15b/c, 1921-2112): blade unlock clicks, counter-rotating spin-up to 2,537 rpm, hover, yaw
    put(click(0.25), 1927); put(click(0.22), 1931)
    n0, n1 = int(fr(1941) * SR), int(fr(2112) * SR) + int(0.25 * SR)
    ro = rotor(n0, n1, 1941, 1979)
    k = int(0.25 * SR); ro[-k:] *= np.linspace(1, 0, k) ** 2
    put(lp(ro, 2500), 1941, pan=0.15)
    # SLC-41: sea breeze + LOX vent hiss, countdown beeps T-6 ... T-1 into the liftoff braam (f146)
    n0, n1 = int(fr(1441) * SR), int(fr(1536) * SR) + int(0.3 * SR)
    put(rumble(n0, n1, [(1441, 0.0), (1452, 0.10), (1530, 0.10), (1536, 0.0)], lp_pts=[(1441, 700)], seed=21) * 0.7, 1441)
    n = n1 - n0; put(bp(rng.standard_normal(n), 2500, 9000) * curve([(1441, 0), (1455, 0.035), (1530, 0.035), (1536, 0)], n0, n1), 1441, pan=0.2)
    for f in (1442, 1466, 1490, 1514, 98, 122):
        put(blip(81, 0.12, 0.09), f)
    # ascent explainer: soft rising roar while the path climbs, chimes as each event ring pops, second-burn swell
    n0, n1 = int(fr(1545) * SR), int(fr(1642) * SR)
    put(rumble(n0, n1, [(1545, 0.0), (1560, 0.16), (1602, 0.12), (1640, 0.06), (1642, 0.0)], lp_pts=[(1545, 500), (1640, 260)], seed=22), 1545)
    n0, n1 = int(fr(1684) * SR), int(fr(1706) * SR)
    put(rumble(n0, n1, [(1684, 0.0), (1688, 0.14), (1702, 0.12), (1706, 0.0)], lp_pts=[(1684, 900), (1706, 400)], seed=23), 1684)
    for f, m in ((1572, 81), (1590, 84), (1602, 86), (1640, 88), (1684, 81), (1704, 86), (1724, 93)):
        put(bell(m + 12, 1.2, 0.05), f); put(blip(m, 0.06, 0.05), f)
    # UI data blips at every phase title
    for f in (1441, 1537, 1641, 97, 217, 313, 409, 505, 601, 721, 817, 937, 1033, 1129, 1273, 1777, 1921):
        put(blip(86), f + 2); put(blip(93, 0.07), f + 4)
    # transition whooshes into each cut
    for f in (1441, 217, 313, 409, 1537, 505, 601, 721, 817, 937, 1033, 1129, 1273, 1777, 1921, 2065, 1393):   # not 97: one camera move
        put(whoosh(0.55, 0.16), fr(f) - 0.4)
    return np.stack([L, R], 1)


def main():
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    m = music(); s = sfx()
    m /= np.abs(m).max() + 1e-9; s /= np.abs(s).max() + 1e-9
    mix = m * 0.55 + s * 0.75
    mix /= np.abs(mix).max() / 0.9
    n = int(SR * NF / FPS)
    for name, x in (("music", m), ("sfx", s), ("mix", mix)):
        wavfile.write(os.path.join(out, f"{name}.wav"), SR, x[:n].astype(np.float32))
    print("wrote", out, f"{n / SR:.2f}s")


if __name__ == "__main__":
    main()
