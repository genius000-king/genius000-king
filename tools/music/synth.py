"""Pure-numpy/scipy synthesis engine for the game score (deterministic).
Instruments: oud/qanun (additive plucks), ney (breath + harmonics), pads, brass swell,
frame drum / darbuka / riq. Everything is rendered at 44.1 kHz."""
import numpy as np
from scipy import signal
import pyloudnorm as pyln

SR = 44100

# ---------------------------------------------------------------- maqam
SCALES = {  # cents above the tonic for the 7 degrees (24-TET quarter tones where needed)
    'saba':     [0, 150, 300, 400, 700, 800, 1000],
    'hijaz':    [0, 100, 400, 500, 700, 800, 1000],
    'rast':     [0, 200, 350, 500, 700, 900, 1050],
    'bayati':   [0, 150, 300, 500, 700, 800, 1000],
    'kurd':     [0, 100, 300, 500, 700, 800, 1000],
    'nahawand': [0, 200, 300, 500, 700, 800, 1100],
    'nubian':   [0, 200, 500, 700, 900],          # warm pentatonic (Nubian songs)
}


class Maqam:
    def __init__(self, name, tonic_midi):
        self.steps = SCALES[name]
        self.tonic = 440.0 * 2 ** ((tonic_midi - 69) / 12)

    def f(self, deg, cents=0.0):
        n = len(self.steps)
        d = int(round(deg))
        o, i = divmod(d, n)
        c = self.steps[i] + 1200 * o + cents
        return self.tonic * 2 ** (c / 1200)


def hz(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


# ---------------------------------------------------------------- helpers
def _t(n):
    return np.arange(n) / SR


def pw(n, pts):
    """piecewise-linear envelope; pts = [(seconds, value), ...]"""
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return np.interp(_t(n), xs, ys)


def pan_gains(p):
    a = (p + 1) * np.pi / 4
    return np.cos(a), np.sin(a)


def bandpass(x, lo, hi, order=2):
    hi = min(hi, SR * 0.45)
    sos = signal.butter(order, [lo, hi], btype='band', fs=SR, output='sos')
    return signal.sosfilt(sos, x)


def lowpass(x, fc, order=2):
    sos = signal.butter(order, fc, btype='low', fs=SR, output='sos')
    return signal.sosfilt(sos, x)


def highpass(x, fc, order=2):
    sos = signal.butter(order, fc, btype='high', fs=SR, output='sos')
    return signal.sosfilt(sos, x)


# ---------------------------------------------------------------- voices (mono)
def pluck(f, vel=0.8, T=0.9, bright=1.0, pos=0.17, B=1.5e-4, rng=None, detune=0.0):
    """Additive plucked string (oud: T~0.9, qanun: T~2.2)."""
    rng = rng or np.random.default_rng(1)
    ring = min(T * 4.0, 7.0)
    n = int(ring * SR)
    t = _t(n)
    nh = int(max(2, min(22, 9000 / f)))
    out = np.zeros(n)
    for k in range(1, nh + 1):
        fk = k * f * np.sqrt(1 + B * k * k) * 2 ** (detune / 1200)
        a = abs(np.sin(np.pi * k * pos)) / k ** (1.25 / bright)
        tau = T / (1 + 0.38 * k)
        out += a * np.exp(-t / tau) * np.sin(2 * np.pi * fk * t + rng.uniform(0, 0.4))
    out *= 1 - np.exp(-t / 0.0025)
    m = int(0.012 * SR)
    click = highpass(rng.standard_normal(m), 1800) * np.exp(-_t(m) / 0.003)
    out[:m] += click * 0.35 * np.max(np.abs(out)) * (0.5 + bright * 0.5)
    out /= np.max(np.abs(out)) + 1e-9
    return out * vel * 0.55


def ney(f, dur, vel=0.7, vib=14.0, scoop=60.0, breath=0.3, rng=None, rel=0.25, glide=None):
    """Ney: harmonic tone + breath noise, delayed vibrato, pitch scoop at the attack."""
    rng = rng or np.random.default_rng(2)
    n = int((dur + rel) * SR)
    t = _t(n)
    cents = np.zeros(n)
    if scoop:
        cents -= scoop * np.exp(-t / 0.07)
    if glide is not None:      # (cents_target) glide over last 35% of note
        g0 = int(n * 0.55)
        cents[g0:] += np.linspace(0, glide, n - g0) ** 1 if glide else 0
    cents += vib * np.clip((t - 0.35) / 0.5, 0, 1) * np.sin(2 * np.pi * 5.2 * t + 0.3)
    fr = f * 2 ** (cents / 1200)
    ph = 2 * np.pi * np.cumsum(fr) / SR
    amps = [1.0, 0.16, 0.42, 0.05, 0.14, 0.03, 0.05]
    tone = sum(a * np.sin((k + 1) * ph) for k, a in enumerate(amps) if (k + 1) * f < 14000)
    att = 0.09 + 0.05 * (f < 300)
    env = pw(n, [(0, 0), (att, 0.85), (min(dur * 0.5, 1.2), 1.0), (dur, 0.75), (dur + rel, 0)])
    # a little breath-pressure wobble
    env *= 1 + 0.04 * np.sin(2 * np.pi * 0.7 * t + 1.1)
    noise = bandpass(rng.standard_normal(n), max(500, f * 1.5), min(5200, f * 6))
    y = tone * env * 0.35 + noise * env ** 0.7 * 0.55 * breath * (0.5 + 0.5 * np.clip(1 - t / 0.2, 0, 1) + 0.5)
    y /= np.max(np.abs(y)) + 1e-9
    return y * vel * 0.6


def pad(freqs, dur, vel=0.5, att=1.5, rel=2.0, bright=0.5, voices=3, rng=None):
    rng = rng or np.random.default_rng(3)
    n = int((dur + rel) * SR)
    t = _t(n)
    out = np.zeros(n)
    det = [0, 7, -7, 13, -12][:voices]
    for f in freqs:
        nh = int(max(3, min(12, 4500 / f)))
        for d in det:
            fd = f * 2 ** (d / 1200)
            ph0 = rng.uniform(0, 6.28)
            lfo = 1 + 0.12 * np.sin(2 * np.pi * rng.uniform(0.15, 0.4) * t + rng.uniform(0, 6))
            for k in range(1, nh + 1):
                a = 1 / k ** (1.2 + (1 - bright) * 1.8)
                out += lfo * a * np.sin(2 * np.pi * k * fd * t + ph0 * k)
    env = pw(n, [(0, 0), (att, 1), (dur, 1), (dur + rel, 0)]) ** 1.5
    out *= env
    out /= np.max(np.abs(out)) + 1e-9
    return out * vel * 0.6


def brass(f, dur, vel=0.6, att=None, rel=1.0):
    """Low brass swell: brightness grows with level."""
    att = att if att is not None else dur * 0.6
    n = int((dur + rel) * SR)
    t = _t(n)
    env = pw(n, [(0, 0), (att, 1), (dur, 0.85), (dur + rel, 0)])
    ph = 2 * np.pi * f * t + 0.5 * np.sin(2 * np.pi * 5 * t) * 0.01
    out = np.zeros(n)
    for k in range(1, int(min(14, 6000 / f)) + 1):
        out += np.sin(k * ph + k * 0.1) * env ** (1.0 + 0.55 * k) / k ** 0.9
    out += 0.4 * np.sin(0.5 * ph) * env  # sub
    out /= np.max(np.abs(out)) + 1e-9
    return out * vel * 0.65


def drone(f_list, L, vel=0.4, bright=0.35, seed=5):
    """Whole-loop drone, every partial snapped to an integer number of cycles => seamless."""
    rng = np.random.default_rng(seed)
    t = _t(L)
    secs = L / SR
    out = np.zeros(L)
    for f in f_list:
        for d, g in ((0, 1.0), (4, 0.7), (-5, 0.7)):
            fd = f * 2 ** (d / 1200)
            fd = round(fd * secs) / secs
            nh = int(max(3, min(9, 3000 / f)))
            lf_n = rng.integers(2, 5)
            lfo = 1 + 0.18 * np.sin(2 * np.pi * lf_n * t / secs + rng.uniform(0, 6))
            for k in range(1, nh + 1):
                out += g * lfo * np.sin(2 * np.pi * k * fd * t + rng.uniform(0, 6)) / k ** (1.1 + (1 - bright) * 1.5)
    out /= np.max(np.abs(out)) + 1e-9
    return out * vel * 0.6


def noise_bed(L, lo, hi, vel=0.1, mods=2, seed=9):
    """Circular (FFT-filtered) noise air with periodic amplitude motion => seamless loop."""
    rng = np.random.default_rng(seed)
    X = np.fft.rfft(rng.standard_normal(L))
    fr = np.fft.rfftfreq(L, 1 / SR)
    mask = np.exp(-((np.log2(np.maximum(fr, 1) / np.sqrt(lo * hi))) / (0.5 * np.log2(hi / lo))) ** 2)
    x = np.fft.irfft(X * mask, L)
    x /= np.max(np.abs(x)) + 1e-9
    t = _t(L)
    x *= 0.6 + 0.4 * np.sin(2 * np.pi * mods * t / (L / SR) + 1.0)
    return x * vel


# ---------------------------------------------------------------- percussion
def _env(n, tau):
    return np.exp(-_t(n) / tau)


def dum(vel=0.8, rng=None):
    rng = rng or np.random.default_rng(11)
    n = int(0.4 * SR)
    t = _t(n)
    fr = 68 + 95 * np.exp(-t / 0.035)
    y = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t / 0.13)
    m = int(0.01 * SR)
    y[:m] += lowpass(rng.standard_normal(m), 3000) * 0.3 * np.exp(-_t(m) / 0.003)
    return y * vel


def tek(vel=0.6, rng=None):
    rng = rng or np.random.default_rng(12)
    n = int(0.14 * SR)
    t = _t(n)
    y = bandpass(rng.standard_normal(n), 2200, 8000) * np.exp(-t / 0.018) * 0.9
    y += np.sin(2 * np.pi * 1350 * t) * np.exp(-t / 0.012) * 0.35
    return y * vel


def ka(vel=0.4, rng=None):
    rng = rng or np.random.default_rng(13)
    n = int(0.1 * SR)
    t = _t(n)
    y = bandpass(rng.standard_normal(n), 1500, 6000) * np.exp(-t / 0.012) * 0.8
    return y * vel


def daff(vel=0.7, rng=None):
    rng = rng or np.random.default_rng(14)
    n = int(0.6 * SR)
    t = _t(n)
    fr = 52 + 55 * np.exp(-t / 0.05)
    y = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t / 0.22)
    y += lowpass(rng.standard_normal(n), 700) * np.exp(-t / 0.03) * 0.4
    return y * vel


def riq(vel=0.4, rng=None):
    rng = rng or np.random.default_rng(15)
    n = int(0.16 * SR)
    t = _t(n)
    y = highpass(rng.standard_normal(n), 6000) * np.exp(-t / 0.035)
    y += 0.6 * np.roll(y, int(0.012 * SR)) * 0.6
    return y * vel * 0.8


def clap(vel=0.5, rng=None):
    rng = rng or np.random.default_rng(16)
    n = int(0.2 * SR)
    t = _t(n)
    y = np.zeros(n)
    for off in (0, 0.008, 0.017):
        o = int(off * SR)
        y[o:] += bandpass(rng.standard_normal(n - o), 900, 4500) * np.exp(-_t(n - o) / 0.02)
    return y * vel * 0.5


def bell(f, vel=0.6, T=2.5, rng=None):
    rng = rng or np.random.default_rng(17)
    n = int(T * 4 * SR)
    t = _t(n)
    out = np.zeros(n)
    for r, a, d in ((1, 1, 1), (2.0, .6, .7), (2.76, .45, .55), (4.07, .25, .4), (5.4, .2, .3), (1.003, .6, 1.1)):
        out += a * np.sin(2 * np.pi * f * r * t + rng.uniform(0, 6)) * np.exp(-t / (T * d / 2))
    out *= 1 - np.exp(-t / 0.002)
    out /= np.max(np.abs(out))
    return out * vel * 0.5


# ---------------------------------------------------------------- reverb
def make_ir(rt60, secs, seed=21):
    rng = np.random.default_rng(seed)
    n = int(secs * SR)
    t = _t(n)
    ir = np.zeros((2, n))
    for c in range(2):
        w = rng.standard_normal(n)
        lo = lowpass(w, 1800) * np.exp(-6.9 * t / rt60)
        hi = highpass(w, 1800) * np.exp(-6.9 * t / (rt60 * 0.55)) * 0.35
        ir[c] = lo + hi
        ir[c, :int(0.012 * SR)] *= np.linspace(0, 1, int(0.012 * SR))
    ir /= np.sqrt(np.sum(ir ** 2, axis=1, keepdims=True)) + 1e-9
    return ir


# ---------------------------------------------------------------- score
class Score:
    def __init__(self, bpm, bars, bpb=4, loop=True, tail=4.0, seed=0, maxlen=None):
        self.maxlen = maxlen
        self.bpm, self.bpb, self.loop = bpm, bpb, loop
        self.spb = 60.0 / bpm
        self.L = int(round(bars * bpb * self.spb * SR))
        self.T = int(tail * SR)
        self.tail = tail
        self.N = self.L + self.T
        self.dry = np.zeros((2, self.N))
        self.wet = np.zeros((2, self.N))
        self.rng = np.random.default_rng(seed)
        self.seconds = self.L / SR

    # low-level placement
    def put(self, beat, y, pan=0.0, gain=1.0, send=0.25, at_sample=None):
        i = at_sample if at_sample is not None else int(round(beat * self.spb * SR))
        if i >= self.N:
            return
        y = y[: self.N - i]
        gl, gr = pan_gains(pan)
        self.dry[0, i:i + len(y)] += y * gl * gain
        self.dry[1, i:i + len(y)] += y * gr * gain
        if send:
            self.wet[0, i:i + len(y)] += y * gl * gain * send
            self.wet[1, i:i + len(y)] += y * gr * gain * send

    def put_loop(self, y, pan=0.0, gain=1.0, send=0.2):
        """whole-loop periodic signal (length L) -- no folding needed."""
        gl, gr = pan_gains(pan)
        self.dry[0, :self.L] += y * gl * gain
        self.dry[1, :self.L] += y * gr * gain
        self.wet[0, :self.L] += y * gl * gain * send
        self.wet[1, :self.L] += y * gr * gain * send

    # instruments (beat, dur_beats, f, vel)
    def oud(self, beat, dur, f, vel=0.7, pan=-0.2, send=0.2, trem=False, T=0.9, gain=1.0, bright=1.0):
        if trem:
            k = max(1, int(dur / 0.125))
            for j in range(k):
                v = vel * (0.55 + 0.45 * ((j % 2) == 0)) * 0.8
                self.put(beat + j * 0.125, pluck(f, v, T=0.5, bright=bright, rng=self.rng), pan, gain, send)
        else:
            self.put(beat, pluck(f, vel, T=T, bright=bright, rng=self.rng), pan, gain, send)

    def qanun(self, beat, dur, f, vel=0.6, pan=0.25, send=0.3, gain=1.0, T=2.2, bright=0.9):
        a = pluck(f, vel, T=T, bright=bright, pos=0.12, rng=self.rng, detune=-3)
        b = pluck(f, vel, T=T, bright=bright, pos=0.12, rng=self.rng, detune=+3)
        self.put(beat, a, pan - 0.12, gain, send)
        self.put(beat, b, pan + 0.12, gain, send)

    def ney(self, beat, dur, f, vel=0.7, pan=0.1, send=0.45, gain=1.0, **kw):
        self.put(beat, ney(f, dur * self.spb, vel, rng=self.rng, **kw), pan, gain, send)

    def padn(self, beat, dur, f, vel=0.5, pan=0.0, send=0.5, gain=1.0, **kw):
        fs = f if isinstance(f, (list, tuple)) else [f]
        self.put(beat, pad(fs, dur * self.spb, vel, rng=self.rng, **kw), pan, gain, send)

    def brass(self, beat, dur, f, vel=0.6, pan=0.0, send=0.35, gain=1.0, **kw):
        self.put(beat, brass(f, dur * self.spb, vel, **kw), pan, gain, send)

    def bell(self, beat, dur, f, vel=0.6, pan=0.3, send=0.5, gain=1.0, T=2.5):
        self.put(beat, bell(f, vel, T, rng=self.rng), pan, gain, send)

    def perc(self, kind, beat, vel=0.6, pan=0.0, send=0.15, gain=1.0):
        fn = {'dum': dum, 'tek': tek, 'ka': ka, 'daff': daff, 'riq': riq, 'clap': clap}[kind]
        self.put(beat, fn(vel, rng=self.rng), pan, gain, send)

    def drone(self, freqs, vel=0.4, bright=0.35, pan=0.0, send=0.3, gain=1.0, seed=5):
        self.put_loop(drone(freqs, self.L, vel, bright, seed), pan, gain, send)

    def line(self, inst, beat0, items, m, shift=0, vel=0.7, pan=0.0, **kw):
        b = beat0
        for it in items:
            d, dur = it[0], it[1]
            v = it[2] if len(it) > 2 else vel
            if d is not None:
                getattr(self, inst)(b, dur, m.f(d + shift), v, pan=pan, **kw)
            b += dur
        return b

    def pattern(self, beat0, slots, unit, hits, kind_vel=None, pan=0.0, send=0.12, gain=1.0):
        """hits: string over `slots` slots, e.g. 'D.TTD.T.'; unit = beats per slot."""
        mapping = {'D': ('dum', 0.8), 'd': ('dum', 0.45), 'T': ('tek', 0.55), 't': ('tek', 0.3),
                   'K': ('ka', 0.45), 'k': ('ka', 0.25), 'F': ('daff', 0.75), 'f': ('daff', 0.4),
                   'R': ('riq', 0.4), 'r': ('riq', 0.22), 'C': ('clap', 0.5)}
        for i, ch in enumerate(hits):
            if ch in mapping:
                kind, v = mapping[ch]
                v = v * (kind_vel or 1.0)
                self.perc(kind, beat0 + i * unit, v, pan, send, gain)

    def render(self, rt60=2.6, wet=1.0):
        ir = make_ir(rt60, min(self.tail, 3.8))
        w = np.zeros_like(self.wet)
        for c in range(2):
            src = (self.wet[0] + self.wet[1]) * 0.5 * 0.5 + self.wet[c] * 0.5
            w[c] = signal.fftconvolve(src, ir[c])[: self.N]
        mix = self.dry + w * wet * 0.9
        mix = np.stack([lowpass(mix[0], 7500), lowpass(mix[1], 7500)])   # muted top end
        if self.loop:
            T = self.T
            mix[:, :T] += mix[:, self.L:self.L + T]
            return mix[:, :self.L]
        # one-shot: trim trailing near-silence, fade out
        env = np.max(np.abs(mix), axis=0)
        idx = np.where(env > 10 ** (-50 / 20) * env.max())[0]
        end = int(idx[-1]) if len(idx) else self.N
        end = min(end, self.N)
        if self.maxlen:
            end = min(end, int(self.maxlen * SR))
        mix = mix[:, :end]
        fo = min(int((0.9 if self.maxlen else 0.6) * SR), end // 2)
        mix[:, -fo:] *= np.cos(np.linspace(0, np.pi / 2, fo)) ** 2
        return mix


# ---------------------------------------------------------------- loudness
def true_peak_db(x):
    up = signal.resample_poly(x, 4, 1, axis=-1)
    return 20 * np.log10(np.max(np.abs(up)) + 1e-12)


def finalize(x, target_lufs, ceiling_db=-1.6):
    """Normalise to target integrated LUFS with a soft ceiling; returns (x, lufs, tp)."""
    meter = pyln.Meter(SR)
    c = 10 ** (ceiling_db / 20)
    thr = c * 0.7
    # remove DC
    x = x - np.mean(x, axis=1, keepdims=True)
    for _ in range(6):
        l = meter.integrated_loudness(x.T)
        x = x * 10 ** ((target_lufs - l) / 20)
        a = np.abs(x)
        over = a > thr
        x = np.where(over, np.sign(x) * (thr + (c - thr) * np.tanh((a - thr) / (c - thr))), x)
    l = meter.integrated_loudness(x.T)
    return x, l, true_peak_db(x)
