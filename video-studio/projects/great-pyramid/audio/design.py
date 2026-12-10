#!/usr/bin/env python3
"""Score + sound design for «الهرم الأكبر» — everything synthesised here (no samples, no licences).

Usage: python3 -I design.py OUT_DIR
Writes 48 kHz stereo float stems: music.wav, sfx.wav, ambience.wav and premix.wav (all three, VO-ready:
the score leaves 1-4 kHz room under where a voice will sit and ducks to -6 dB inside the chambers).

Music: maqam Hijaz on D (D Eb F# G A Bb C D) at 120 BPM — every cut of the picture lands on a half-beat
(3.0, 7.5, 14, 18, 22, 25, 29, 31, 35, 39, 42, 46, 50 s). Ney (breathy reed flute) for melody, darbuka (maqsum)
+ riq for drive, qanun-like plucks inside the pyramid, a D drone throughout.
Arc: wind + drone (one stone) -> SILENCE before the slam -> groove builds with every tier -> ney theme on the
scale shot -> break for the cutaway -> mysterious plucks inside -> amber dissonance on the void -> drum roll into
the explosion -> biggest hit on the reassembly -> drums stop, ney alone at sunset.
"""
import sys
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.io import wavfile

OUT = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
OUT.mkdir(parents=True, exist_ok=True)
SR = 48000
DUR = 55.0
N = int(DUR * SR)
t = np.arange(N) / SR
rng = np.random.default_rng(1320)
F = lambda frame: (frame - 1) / 24.0
BEAT = 0.5
CUTS = [73, 181, 337, 433, 529, 601, 697, 745, 841, 937, 1009, 1105, 1201]


def env(points, tt=None):
    ts, gs = zip(*points)
    return np.interp(t if tt is None else tt, ts, gs)


def sos(kind, f, order=2):
    return signal.butter(order, f, kind, fs=SR, output="sos")


def bp(x, lo, hi, o=2): return signal.sosfilt(sos("bandpass", [lo, hi], o), x)
def lp(x, fc, o=2): return signal.sosfilt(sos("lowpass", fc, o), x)
def hp(x, fc, o=2): return signal.sosfilt(sos("highpass", fc, o), x)
def db(x): return 10 ** (x / 20)


def noise(n):
    return rng.standard_normal(n)


def place(buf, sig, start_s, pan=0.0, gain=1.0):
    i = int(round(start_s * SR))
    if i >= len(buf) or i + len(sig) <= 0:
        return
    s = sig * gain
    if i < 0:
        s = s[-i:]; i = 0
    s = s[: len(buf) - i]
    a = (np.clip(pan, -1, 1) + 1) * np.pi / 4
    if s.ndim == 1:
        buf[i:i + len(s), 0] += s * np.cos(a); buf[i:i + len(s), 1] += s * np.sin(a)
    else:
        buf[i:i + len(s)] += s


def reverb(x, secs=2.4, wet=0.3, pre=0.02, seed=0):
    """Stereo convolution with decaying, darkening noise (plate-ish)."""
    r = np.random.default_rng(seed); n = int(secs * SR); tt = np.arange(n) / SR
    out = np.zeros((len(x) + n, 2))
    for ch in range(2):
        ir = r.standard_normal(n) * np.exp(-tt * 6.9 / secs)
        ir = lp(ir, 5000) ; ir[: int(pre * SR)] = 0; ir /= np.sqrt((ir ** 2).sum())
        out[: len(x) + n - 1, ch] = signal.fftconvolve(x if x.ndim == 1 else x[:, ch], ir)
    dry = np.zeros_like(out); dry[: len(x)] = x[:, None] if x.ndim == 1 else x
    return (dry * (1 - wet) + out * wet)[: len(x)]


HZ = {"D3": 146.83, "A2": 110.0, "D2": 73.42, "G2": 98.0, "C3": 130.81, "Bb2": 116.54,
      "D4": 293.66, "Eb4": 311.13 * 2 ** (12 / 1200), "F#4": 369.99 * 2 ** (-10 / 1200), "G4": 392.0, "A4": 440.0,
      "Bb4": 466.16, "C5": 523.25, "D5": 587.33, "Eb5": 622.25 * 2 ** (12 / 1200), "F#3": 185.0, "A3": 220.0,
      "G3": 196.0, "Bb3": 233.08, "C4": 261.63}


# ---------------------------------------------------------------- instruments
def doum(g=1.0):
    n = int(0.45 * SR); tt = np.arange(n) / SR
    f = 62 + 55 * np.exp(-tt * 28)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 7.5)
    s += lp(noise(n), 900) * np.exp(-tt * 60) * 0.35
    return np.tanh(s * 1.6) * g


def tek(g=1.0, bright=1.0):
    n = int(0.16 * SR); tt = np.arange(n) / SR
    s = bp(noise(n), 1800, 7000) * np.exp(-tt * 55) * bright
    s += np.sin(2 * np.pi * 410 * tt) * np.exp(-tt * 70) * 0.5
    return s * g * 0.7


def riq(g=1.0):
    n = int(0.22 * SR); tt = np.arange(n) / SR
    s = hp(noise(n), 6000) * np.exp(-tt * 22)
    for d in (0.0021, 0.0043):            # jingle comb
        k = int(d * SR); s[k:] += 0.6 * s[:-k]
    return s * g * 0.25


def pluck(freq, dur=1.4, g=1.0, bright=0.6):
    """Karplus-Strong qanun-ish string."""
    n = int(dur * SR); p = int(SR / freq)
    buf = rng.uniform(-1, 1, p); out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]
        buf[i % p] = 0.5 * (buf[i % p] + buf[(i + 1) % p]) * (0.996 if bright > 0.5 else 0.992)
    out = hp(out, 120) * np.exp(-np.arange(n) / SR * 1.6)
    return out * g


def ney(notes, start, vib=5.2, g=1.0):
    """notes: [(name, beats)]. Breathy reed flute with portamento between notes and vibrato that grows."""
    seq = []; tcur = 0.0
    for nm, b in notes:
        seq.append((tcur, HZ[nm], b * BEAT)); tcur += b * BEAT
    n = int((tcur + 0.6) * SR); tt = np.arange(n) / SR
    f = np.zeros(n); amp = np.zeros(n)
    for i, (s0, hz, d) in enumerate(seq):
        a, b = int(s0 * SR), int((s0 + d) * SR)
        f[a:] = hz
        seg = np.arange(b - a) / SR
        a_env = np.minimum(1, seg / 0.06) * np.minimum(1, (d + 0.08 - seg) / 0.12).clip(0, 1)
        amp[a:b] = np.maximum(amp[a:b], 0.75 + 0.25 * a_env)
    f = lp(f, 18)                                       # portamento
    v = 1 + 0.009 * np.sin(2 * np.pi * vib * tt) * np.clip(tt % 1.0 * 2, 0.2, 1)
    ph = 2 * np.pi * np.cumsum(f * v) / SR
    tone = np.sin(ph) + 0.32 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph) + 0.05 * np.sin(4 * ph)
    breath = bp(noise(n), 900, 4200) * 0.22
    amp = lp(amp, 30) * np.clip((tcur + 0.5 - tt) / 0.5, 0, 1)
    s = (tone * 0.8 + breath) * amp
    return s * g, start


def drone(start, end, g=1.0, root="D2"):
    n = int((end - start) * SR); tt = np.arange(n) / SR
    out = np.zeros(n)
    for hz, a in ((HZ[root], 1.0), (HZ[root] * 1.5, 0.45), (HZ[root] * 2, 0.35)):
        saw = signal.sawtooth(2 * np.pi * hz * tt * (1 + 0.0015 * np.sin(2 * np.pi * 0.13 * tt)))
        out += lp(saw, 650) * a * (0.85 + 0.15 * np.sin(2 * np.pi * 0.07 * tt + hz))
    fade_n = min(n // 2, int(1.5 * SR))
    e = np.ones(n); e[:fade_n] = np.linspace(0, 1, fade_n); e[-fade_n:] = np.linspace(1, 0, fade_n)
    return out * e * g * 0.12


# ---------------------------------------------------------------- MUSIC
mus = np.zeros((N, 2))
# drone: whole piece, swelling in the interior, D -> G colour on the void
place(mus, drone(0, 25.6, 0.9), 0.0)
place(mus, drone(24.8, 42.4, 1.1), 24.8)
place(mus, drone(38.8, 42.4, 0.6, root="Bb2") * 0.8, 38.8, pan=0.3)   # amber dissonance over the void
place(mus, drone(41.8, 55.0, 1.0), 41.8)

# maqsum on darbuka: D T . T D . T .   (per 8th note in one 4/4 bar)
MAQSUM = ["D", "T", None, "T", "D", None, "T", None]
def groove(t0, t1, g=1.0, fill_last=False, riq_on=True):
    bar = 2.0; tb = t0
    while tb < t1 - 1e-6:
        for i, h in enumerate(MAQSUM):
            ts = tb + i * 0.25
            if ts >= t1: break
            if h == "D": place(mus, doum(g), ts, pan=-0.1)
            elif h == "T": place(mus, tek(g * 0.85), ts, pan=0.15)
            else: place(mus, tek(g * 0.35, bright=0.6), ts + 0.125, pan=0.25)
            if riq_on: place(mus, riq(g * (0.9 if i % 2 == 0 else 0.5)), ts, pan=-0.35)
        tb += bar
    if fill_last:                         # 16th-note tek roll into the downbeat at t1
        for k in range(8):
            place(mus, tek(g * (0.4 + 0.08 * k)), t1 - 1.0 + k * 0.125, pan=0.2 - 0.05 * k)

# hook: a single doum at 0 and a riq shiver; slam at 3.96 is sfx; groove enters with the build
place(mus, doum(0.9), 0.0)
groove(7.5, 14.0, g=0.65, riq_on=False)
groove(14.0, 22.0, g=0.85, fill_last=True)
groove(42.0, 46.0, g=0.85, fill_last=True)
groove(46.0, 50.0, g=1.0)
place(mus, doum(1.3), 50.0)

# ney theme on the scale + push-in (14-22 s)
theme = [("A4", 1), ("Bb4", .5), ("A4", .5), ("G4", 1), ("F#4", 1),
         ("G4", .5), ("A4", .5), ("F#4", 1), ("Eb4", 1), ("D4", 1),
         ("D4", .5), ("Eb4", .5), ("F#4", 1), ("G4", 1), ("A4", 1),
         ("Bb4", .5), ("C5", .5), ("Bb4", 1), ("A4", 2)]
s, st = ney(theme, 14.0, g=0.55); place(mus, reverb(s, 2.2, 0.28, seed=1), st, pan=0.05)
# a short call in the hook (pickup into the slam): rising Hijaz tetrachord
s, st = ney([("D4", .5), ("Eb4", .5), ("F#4", .5), ("G4", 1.5)], 0.9, g=0.35); place(mus, reverb(s, 2.6, 0.4, seed=2), st)

# interior: qanun arpeggios in Hijaz, sparse, 8ths; chords change every bar
chords = [("D3", "F#3", "A3", "D4"), ("C3", "Eb4", "G3", "C4"), ("Bb2", "D3", "F#3", "Bb3"), ("D3", "F#3", "A3", "Eb4")]
tb = 25.0; k = 0
while tb < 41.9:
    ch = chords[k % 4]
    for i in range(8):
        nm = ch[[0, 1, 2, 3, 2, 1, 2, 3][i]]
        place(mus, pluck(HZ[nm] * (2 if i in (3, 7) else 1), 1.2, 1.6 if i % 4 else 2.2), tb + i * 0.25, pan=-0.3 + 0.08 * i)
    if k % 2 == 1:
        place(mus, doum(0.45), tb)                       # heartbeat of a frame drum
    tb += 2.0; k += 1
# void (39-42): cluster swell
n = int(3.2 * SR); tt = np.arange(n) / SR
cl = sum(np.sin(2 * np.pi * HZ[nm] * tt * (1 + 0.003 * np.sin(2 * np.pi * 0.3 * tt + j))) for j, nm in enumerate(("A4", "Bb4", "Eb5")))
place(mus, reverb(cl * env([(0, 0), (2.4, 0.09), (3.2, 0)], tt), 3, 0.5, seed=3), 39.0)

# release: ney alone at sunset
release = [("D5", 2), ("C5", 1), ("Bb4", 1), ("A4", 2), ("G4", 1), ("F#4", 1), ("Eb4", 1.5), ("F#4", .5), ("D4", 4)]
s, st = ney(release, 50.2, vib=4.6, g=0.6); place(mus, reverb(s, 3.2, 0.42, seed=4), st, pan=-0.05)
# final low bowl under the title
n = int(5 * SR); tt = np.arange(n) / SR
bowl = sum(a * np.sin(2 * np.pi * HZ["D3"] * r * tt) * np.exp(-tt * d) for r, a, d in ((1, 1, 0.7), (2.76, 0.4, 1.1), (5.4, 0.2, 1.8)))
place(mus, reverb(bowl * 0.35, 3.5, 0.45, seed=5), 51.5)

# VO-ready: keep 1-4 kHz a little open; duck the score inside the chambers (VO will explain there)
vo_room = mus - 0.35 * np.stack([bp(mus[:, 0], 1000, 4000), bp(mus[:, 1], 1000, 4000)], 1)
mus = vo_room * env([(0, 1), (24.9, 1), (25.4, 0.8), (41.8, 0.8), (42.2, 1), (55, 1)])[:, None]
mus *= env([(0, 1), (53.2, 1), (55, 0)])[:, None]

# ---------------------------------------------------------------- SFX
sfx = np.zeros((N, 2))


def slam(size=1.0, crack=1.0):
    """Stone impact: sub thump + body + grit + a crack."""
    n = int(2.2 * SR); tt = np.arange(n) / SR
    f = 38 + 50 * np.exp(-tt * 18)
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 3.2)
    body = lp(noise(n), 260) * np.exp(-tt * 9) * 1.2
    grit = bp(noise(n), 900, 5000) * np.exp(-tt * 14) * 0.35 * crack
    dust = bp(noise(n), 2000, 9000) * np.exp(-tt * 2.2) * 0.07 * env([(0, 0), (0.05, 1), (2.2, 0)], tt)
    s = np.tanh((sub * 1.3 + body) * 1.4) * 0.8 + grit + dust
    return s * size


def whoosh(dur=0.7, lo=300, hi=3000, g=1.0, rev=False):
    n = int(dur * SR); tt = np.arange(n) / SR
    x = noise(n); out = np.zeros(n); seg = 512
    for i in range(0, n, seg):                           # moving band-pass sweep
        p = i / n; p = 1 - p if rev else p
        fc = lo * (hi / lo) ** p
        out[i:i + seg] = bp(x[max(0, i - 2048):i + seg], fc * 0.7, min(fc * 1.4, 20000))[-len(x[i:i + seg]):]
    e = np.sin(np.pi * np.clip(tt / dur, 0, 1)) ** 1.5
    return out * e * g


def rumble(dur, g=1.0):
    n = int(dur * SR); tt = np.arange(n) / SR
    b = np.cumsum(noise(n)); b = hp(b, 18); b /= np.abs(b).max() + 1e-9
    return (lp(b, 90) * 1.5 + bp(noise(n), 60, 400) * 0.3) * np.sin(np.pi * tt / dur) ** 0.7 * g


# sand-gust whoosh on every cut (peak at the cut, right -> left pan sweep)
for c in CUTS:
    s = whoosh(0.75, 250, 4500, 0.35)
    tc = F(c) - 0.38
    sw = np.linspace(0.8, -0.8, len(s))
    a = (sw + 1) * np.pi / 4
    place(sfx, np.stack([s * np.cos(a), s * np.sin(a)], 1), tc)
    place(sfx, bp(noise(int(1.2 * SR)), 3000, 11000) * np.exp(-np.arange(int(1.2 * SR)) / SR * 3) * 0.06, F(c))  # grains settling
# hook: the pull-out rush
place(sfx, whoosh(2.1, 120, 2500, 0.45), F(24))
# the slam: silence before it (music has nothing between 2.4 and 3.96), then the hit
place(sfx, whoosh(0.8, 2000, 200, 0.3, rev=True), F(77))       # air of the falling block
place(sfx, slam(1.0), F(96))
# tiers landing
for k in range(7):
    place(sfx, slam(0.65 + 0.05 * k, crack=0.6), F(206 + 16 * k), pan=(-0.3 if k % 2 else 0.3))
    place(sfx, whoosh(0.55, 3000, 400, 0.18), F(206 + 16 * k) - 0.5)
# ghost cap shimmer
n = int(1.6 * SR); tt = np.arange(n) / SR
place(sfx, sum(np.sin(2 * np.pi * h * tt) for h in (1318.5, 1975.5, 2637)) * np.exp(-tt * 2.5) * 0.05, F(312))
# scale shot: wind gust up the face
place(sfx, whoosh(2.6, 200, 1800, 0.3), F(340))
# push-in rush
place(sfx, whoosh(3.6, 150, 3000, 0.45), F(440))
# cutaway: lift rumble + sinking groan + light-up shimmer
place(sfx, rumble(1.6, 0.8), F(534)); place(sfx, whoosh(1.4, 120, 1500, 0.4), F(540))
place(sfx, rumble(1.4, 0.6), F(540), pan=0.4)
for i in range(10):
    place(sfx, np.sin(2 * np.pi * (880 + 110 * i) * np.arange(int(0.5 * SR)) / SR) * np.exp(-np.arange(int(0.5 * SR)) / SR * 7) * 0.025, F(568 + 3 * i), pan=-0.6 + 0.12 * i)
# interior: cave air + torch crackle (25-42 s)
amb = np.zeros((N, 2))
wind = bp(noise(N), 150, 1200) * (0.5 + 0.5 * lp(np.abs(noise(N)), 0.4) * 3)
amb[:, 0] += wind * 0.08; amb[:, 1] += np.roll(wind, 2400) * 0.08
amb *= env([(0, 0.6), (3.5, 0.3), (3.9, 0.05), (4.1, 0.6), (22, 0.8), (24.8, 0.8), (25.2, 0.1), (41.9, 0.1), (42.2, 0.7), (50, 0.9), (55, 0)])[:, None]
cave = lp(noise(N), 220) * 0.12 * env([(0, 0), (24.9, 0), (25.3, 1), (41.8, 1), (42.2, 0)])
amb[:, 0] += cave; amb[:, 1] += np.roll(cave, 1300)
for _ in range(140):                                    # torch crackles
    ts = rng.uniform(25.4, 41.6)
    n = int(rng.uniform(0.004, 0.02) * SR)
    place(amb, bp(noise(n), 1500, 8000) * np.hanning(n) * rng.uniform(0.02, 0.09), ts, pan=rng.uniform(-0.5, 0.5))
# chamber reveals: soft low boom + air
for f in (612, 700, 748, 844):
    place(sfx, slam(0.25, crack=0.0), F(f)); place(sfx, whoosh(1.2, 200, 900, 0.15), F(f) - 0.3)
# relieving chambers light one by one
for i in range(5):
    place(sfx, np.sin(2 * np.pi * (587.33 * (1 + 0.5 * (i % 2))) * np.arange(int(0.6 * SR)) / SR) * np.exp(-np.arange(int(0.6 * SR)) / SR * 6) * 0.03, F(880 + 6 * i))
# cartouche: dry brush strokes
for k in range(4):
    n = int(0.28 * SR); place(sfx, bp(noise(n), 2500, 9000) * np.hanning(n) * 0.07, F(898) + k * 0.13, pan=0.3)
# exploded view + collapse
place(sfx, whoosh(1.3, 400, 3500, 0.45), F(1016)); place(sfx, rumble(1.2, 0.5), F(1016))
place(sfx, whoosh(0.9, 3500, 300, 0.4, rev=True), F(1068)); place(sfx, slam(0.5, crack=0.4), F(1089))
# reassembly: bedrock rises, the east half slams home (the biggest hit of the film)
place(sfx, rumble(1.0, 0.7), F(1106)); place(sfx, whoosh(0.9, 2500, 250, 0.35, rev=True), F(1114))
place(sfx, slam(1.3), F(1134))
# release: wind and a distant gust
place(sfx, whoosh(4.0, 150, 900, 0.18), 50.6)

# ---------------------------------------------------------------- write
def write(name, x):
    wavfile.write(str(OUT / name), SR, x.astype(np.float32))

pk = max(np.abs(mus).max(), np.abs(sfx).max(), np.abs(amb).max())
mus *= 0.5 / np.abs(mus).max(); sfx *= 0.7 / np.abs(sfx).max(); amb *= 0.25 / max(np.abs(amb).max(), 1e-9)
write("music.wav", mus); write("sfx.wav", sfx); write("ambience.wav", amb)
pre = mus * db(-1.5) + sfx * db(-1.0) + amb * db(-4.0)
write("premix.wav", pre / max(1.0, np.abs(pre).max() * 1.05))
print("ok", OUT, "peak", round(float(np.abs(pre).max()), 3))
