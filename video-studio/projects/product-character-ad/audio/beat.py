"""Original score + SFX for the 8 s motion test. 144 BPM funk in E minor; the groove drops on frame 35
(t = 34/24 s), exactly when whip 1 lands. Everything is synthesised (no samples, no licences).
Usage: python3 beat.py OUT_DIR  -> music.wav, sfx.wav, mix.wav (48 kHz, float, unmastered)"""
import os, sys, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve

SR = 48000
DUR = 8.0
N = int(SR * DUR)
FPS = 24
T0 = 34 / FPS                 # the drop
BEAT = 60 / 144               # 0.41667 s = 10 frames
S16 = BEAT / 4
rng = np.random.default_rng(7)


def fr(f):                    # frame -> seconds (frame f starts at (f-1)/24)
    return (f - 1) / FPS


def env(n, a=0.002, d=0.2, curve=4.0):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-t * curve / max(d, 1e-4))
    return e


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], "bandpass", fs=SR, output="sos"), x)


def hp(x, f, order=2):
    return sosfilt(butter(order, f, "highpass", fs=SR, output="sos"), x)


def lp(x, f, order=2):
    return sosfilt(butter(order, f, "lowpass", fs=SR, output="sos"), x)


def place(buf, x, t, g=1.0):
    i = int(t * SR)
    if i >= len(buf):
        return
    x = x[: len(buf) - i]
    buf[i:i + len(x)] += x * g


def note(m):
    return 440.0 * 2 ** ((m - 69) / 12)


# ------------------------------------------------------------------ drum + synth voices

def kick():
    n = int(0.42 * SR); t = np.arange(n) / SR
    f = 46 + 120 * np.exp(-t * 32)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.32, 5)
    click = hp(rng.standard_normal(n), 2500) * env(n, 0.0005, 0.008, 6) * 0.35
    return np.tanh((body + click) * 1.6) * 0.9


def snare():
    n = int(0.3 * SR); t = np.arange(n) / SR
    tone = np.sin(2 * np.pi * 186 * t) * env(n, 0.001, 0.09, 5) * 0.5
    noise = bp(rng.standard_normal(n), 1200, 7500) * env(n, 0.001, 0.17, 5)
    clap = np.zeros(n)
    for d in (0.0, 0.011, 0.023):                     # three hands, a few ms apart
        k = int(d * SR); burst = bp(rng.standard_normal(n - k), 900, 4000) * env(n - k, 0.001, 0.05, 6)
        clap[k:] += burst
    return (tone + noise * 0.8 + clap * 0.45) * 0.75


def hat(open_=False):
    n = int((0.22 if open_ else 0.05) * SR)
    x = hp(rng.standard_normal(n), 7500, 4) * env(n, 0.0005, 0.2 if open_ else 0.035, 5)
    return x * (0.22 if open_ else 0.17)


def bass(m, dur):
    """Funk bass: square+saw, plucked low-pass sweep, slight drive."""
    n = int(dur * SR); t = np.arange(n) / SR; f0 = note(m)
    ph = 2 * np.pi * f0 * t
    raw = 0.6 * np.sign(np.sin(ph)) + 0.5 * (2 * ((f0 * t) % 1) - 1)
    out = np.zeros(n); y = 0.0
    cut = 180 + 1800 * np.exp(-t * 18)
    a = 1 - np.exp(-2 * np.pi * cut / SR)
    for i in range(n):                         # one-pole sweeping LPF (short notes, cheap enough)
        y += a[i] * (raw[i] - y); out[i] = y
    out = lp(out, 900)
    return np.tanh(out * 1.8) * env(n, 0.003, dur * 0.9, 3) * 0.55


def epiano(ms, dur):
    """Rhodes-ish stab: sine + bell partial with fast decay, slight tremolo."""
    n = int(dur * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for m in ms:
        f = note(m)
        x += np.sin(2 * np.pi * f * t) * env(n, 0.003, 0.6, 3) + 0.25 * np.sin(2 * np.pi * f * 7.1 * t) * env(n, 0.001, 0.05, 5)
    return x * (1 + 0.15 * np.sin(2 * np.pi * 5.5 * t)) / len(ms) * 0.5


def pad(ms, dur):
    n = int(dur * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for m in ms:
        for det in (-0.12, 0.0, 0.11):
            x += 2 * ((note(m + det) * t) % 1) - 1
    x = lp(x / (len(ms) * 3), 1400)
    return x * np.minimum(1, t / (dur * 0.6)) * 0.3


def reverb(x, secs=1.4, mix=0.18):
    n = int(secs * SR); t = np.arange(n) / SR
    ir = rng.standard_normal(n) * np.exp(-t * 6.9 / secs)
    ir = lp(ir, 6000); ir /= np.sqrt((ir ** 2).sum())
    wet = fftconvolve(x, ir)[: len(x)]
    return x * (1 - mix) + wet * mix * 3


# ------------------------------------------------------------------ SFX voices

def whoosh(dur=0.26):
    n = int(dur * SR); t = np.arange(n) / SR
    x = rng.standard_normal(n)
    sweep = bp(x, 300, 6000)
    e = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 2.2
    return lp(sweep, 2500) * e * 0.7 + hp(sweep, 3500) * e ** 3 * 0.3


def servo(dur, f0=520, f1=760, g=0.18):
    """Small geared motor: buzzy saw with gear ripple, pitch rising with speed."""
    n = int(dur * SR); t = np.arange(n) / SR
    f = f0 + (f1 - f0) * np.sin(np.pi * np.clip(t / dur, 0, 1))
    ph = np.cumsum(f) / SR
    x = (2 * (ph % 1) - 1) * (1 + 0.35 * np.sign(np.sin(2 * np.pi * ph * 0.25)))
    x = bp(x, 400, 4000)
    e = np.minimum(1, t / 0.02) * np.minimum(1, (dur - t) / 0.04).clip(0, 1)
    return x * e * g


def blip(m=84, dur=0.06, g=0.12):
    n = int(dur * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * note(m) * t) * env(n, 0.001, dur, 4) * g


def boot_chime():
    out = np.zeros(int(0.9 * SR))
    for i, m in enumerate((76, 83, 88)):
        place(out, blip(m, 0.5, 0.16), i * 0.09)
    return reverb(out, 1.2, 0.35)


def riser(dur):
    n = int(dur * SR); t = np.arange(n) / SR
    x = rng.standard_normal(n); out = np.zeros(n)
    for k in range(8):                                   # stepped band sweep up
        a, b = int(k * n / 8), int((k + 1) * n / 8)
        lo = 300 * 1.6 ** k
        out[a:b] = bp(x, lo, min(lo * 2.5, 16000))[a:b]
    return out * (t / dur) ** 2 * 0.35


# ------------------------------------------------------------------ arrangement

def build():
    music = np.zeros(N); sfx = np.zeros(N)
    # intro: room-tone pad + riser into the drop
    place(music, pad([52, 59, 62, 66], T0 + 0.2), 0.0, 0.6)
    place(music, riser(T0 - 0.25), 0.25, 1.0)
    # groove from the drop to the end
    bars = int((DUR - T0) / (4 * BEAT)) + 1
    kick_steps = [0, 6, 8, 11]                     # 16ths in a bar
    snare_steps = [4, 12]
    riff = [(0, 40, 2), (3, 52, 1), (4, 40, 1), (6, 43, 2), (8, 45, 1), (9, 46, 1), (10, 47, 2), (13, 50, 1), (14, 52, 1), (15, 50, 1)]
    chords = [(2, [64, 67, 71, 74, 78]), (7, [64, 67, 71, 74, 78]), (10, [62, 66, 69, 73, 76])]
    for b in range(bars):
        bt = T0 + b * 4 * BEAT
        for s16 in range(16):
            t = bt + s16 * S16 + (0.018 if s16 % 2 else 0.0)        # 16th swing
            if t >= DUR:
                continue
            if s16 in kick_steps:
                place(music, kick(), t, 1.0)
            if s16 in snare_steps:
                place(music, snare(), t, 0.9)
            place(music, hat(open_=(s16 % 4 == 2)), t, 0.9 if s16 % 4 == 0 else 0.65)
        for s16, m, ln in riff:
            place(music, bass(m, ln * S16 * 0.95), bt + s16 * S16, 1.0)
        for s16, ms in chords:
            place(music, epiano(ms, 0.35), bt + s16 * S16 + 0.018, 1.0)
    music = reverb(music, 1.1, 0.12)
    # final button: a held chord + kick on frame 182, tail to the end
    place(music, epiano([52, 64, 67, 71, 74, 78], 1.2), fr(182), 1.4)

    # SFX, frame-locked to the picture
    place(sfx, boot_chime(), fr(12), 1.0)
    place(sfx, servo(0.75, 380, 620, 0.16), fr(14), 1.0)                       # wake-up rise
    for f in (30, 50):                                                         # whips
        place(sfx, whoosh(0.24), fr(f), 1.0)
    for f in (46, 55, 66, 72, 85):                                             # face changes
        place(sfx, blip(88 if f != 46 else 79, 0.05, 0.10), fr(f), 1.0)
    for i in range(6):                                                         # montage: servo hit per beat + cut tick
        f = 85 + 10 * i
        place(sfx, servo(0.16, 600 + 40 * i, 900 + 40 * i, 0.13), fr(f) - 0.03, 1.0)
        place(sfx, blip(96, 0.02, 0.06), fr(f), 1.0)
    for i in range(5):                                                         # dance sways
        place(sfx, servo(0.22, 480, 700, 0.10), fr(145 + 10 * i) - 0.04, 1.0)
    for f in range(145, 182, 5):                                               # equaliser ticks, quiet
        place(sfx, blip(100, 0.012, 0.025), fr(f), 1.0)
    sfx = reverb(sfx, 0.6, 0.12)
    # gentle fade on the last 0.25 s
    fade = np.ones(N); k = int(0.25 * SR); fade[-k:] = np.linspace(1, 0, k)
    return music * fade, sfx * fade


def main(out):
    os.makedirs(out, exist_ok=True)
    music, sfx = build()
    mix = music * 0.8 + sfx
    for name, x in (("music", music * 0.8), ("sfx", sfx), ("mix", mix)):
        st = np.stack([x, x], 1).astype(np.float32)
        wavfile.write(f"{out}/{name}.wav", SR, st)
    print("audio ->", out, "peak", float(np.abs(mix).max()))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "stems"))
