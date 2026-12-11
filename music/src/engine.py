"""Tiny composition engine: beats -> MIDI -> FluidSynth -> hall reverb -> mastered MP3."""
import random, subprocess, os
import numpy as np
import mido
from scipy.io import wavfile
from scipy.signal import fftconvolve, butter, sosfilt

SF2 = "/usr/share/sounds/sf2/FluidR3_GM.sf2"
TPB = 480
NAMES = {'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}

def n(s):
    """'C#4' / 'Eb3' / 'A4' -> midi number."""
    if isinstance(s, int): return s
    p = NAMES[s[0]]; i = 1
    while i < len(s) and s[i] in '#b':
        p += 1 if s[i] == '#' else -1; i += 1
    return p + 12 * (int(s[i:]) + 1)

class Song:
    def __init__(self, bpm, seed=1):
        self.ev = {}          # channel -> list[(tick, order, msg)]
        self.tempo_ev = [(0, mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(bpm)))]
        self.chan = {}; self.free = [c for c in range(16) if c != 9]
        self.rng = random.Random(seed)

    def t(self, beat): return max(0, int(round(beat * TPB)))

    def inst(self, name, program, pan=64, vol=100, drums=False, rev=40):
        ch = 9 if drums else self.free.pop(0)
        self.chan[name] = ch
        L = self.ev.setdefault(ch, [])
        if not drums: L.append((0, 0, mido.Message('program_change', channel=ch, program=program)))
        for c, v in ((7, vol), (10, pan), (11, 127), (91, rev), (93, 0)):
            L.append((0, 0, mido.Message('control_change', channel=ch, control=c, value=v)))
        return name

    def tempo(self, beat, bpm):
        self.tempo_ev.append((self.t(beat), mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(bpm))))

    def note(self, name, beat, dur, pitch, vel=90, human=True):
        ch = self.chan[name]; r = self.rng
        if human:
            beat += r.uniform(-0.012, 0.012); vel += r.randint(-5, 5)
        vel = int(min(127, max(1, vel))); p = n(pitch)
        a, b = self.t(beat), self.t(beat + max(dur, 0.02))
        L = self.ev[ch]
        L.append((a, 2, mido.Message('note_on', channel=ch, note=p, velocity=vel)))
        L.append((b, 1, mido.Message('note_off', channel=ch, note=p, velocity=0)))

    def chord(self, name, beat, dur, pitches, vel=90):
        for p in pitches: self.note(name, beat, dur, p, vel)

    def cc(self, name, beat, ctrl, val):
        ch = self.chan[name]
        self.ev[ch].append((self.t(beat), 0, mido.Message('control_change', channel=ch, control=ctrl, value=int(min(127, max(0, val))))))

    def ramp(self, name, b0, b1, v0, v1, ctrl=11, steps=None):
        steps = steps or max(2, int((b1 - b0) * 8))
        for i in range(steps + 1):
            x = i / steps
            self.cc(name, b0 + (b1 - b0) * x, ctrl, v0 + (v1 - v0) * x)

    def bend(self, name, beat, val):   # val in semitones (-2..2)
        ch = self.chan[name]
        self.ev[ch].append((self.t(beat), 0, mido.Message('pitchwheel', channel=ch, pitch=int(max(-8191, min(8191, val / 2 * 8191))))))

    def pedal(self, name, beat, down=True):
        self.cc(name, beat, 64, 127 if down else 0)

    def save(self, path):
        mf = mido.MidiFile(ticks_per_beat=TPB)
        tracks = [sorted(self.tempo_ev, key=lambda e: e[0])] + \
                 [sorted(L, key=lambda e: (e[0], e[1])) for L in self.ev.values()]
        for i, L in enumerate(tracks):
            tr = mido.MidiTrack(); mf.tracks.append(tr); now = 0
            for e in L:
                tick, msg = e[0], e[-1]
                tr.append(msg.copy(time=tick - now)); now = tick
        mf.save(path)

# ---------------------------------------------------------------- audio
def hall_ir(sr, rt60=2.6, predelay=0.025, seed=7):
    rng = np.random.default_rng(seed)
    L = int(sr * (rt60 + 0.3)); t = np.arange(L) / sr
    ir = np.zeros((L, 2))
    for c in range(2):
        noise = rng.standard_normal(L)
        env = np.exp(-6.9 * t / rt60)
        # darker tail: blend bright->dark as it decays
        dark = sosfilt(butter(2, 2500, fs=sr, output='sos'), noise)
        x = np.sqrt(np.clip(1 - t / rt60, 0, 1))
        tail = (noise * x + dark * (1 - x)) * env
        tail[: int(predelay * sr)] = 0
        # early reflections
        for k in range(14):
            d = int(sr * rng.uniform(0.008, 0.08)) + int(predelay * sr * 0.4)
            tail[d] += rng.uniform(0.3, 0.8) * (1 if rng.random() > .5 else -1)
        ir[:, c] = tail / np.sqrt(np.sum(tail ** 2))
    return ir

def render(song, name, outdir, wet=0.28, rt60=2.6, bass_boost=0.0, gain=0.45):
    mid = os.path.join(outdir, name + ".mid")
    raw = os.path.join(outdir, name + "_raw.wav")
    song.save(mid)
    subprocess.run(["fluidsynth", "-ni", "-q", "-g", str(gain), "-r", "44100",
                    "-R", "1", "-C", "0", "-o", "audio.file.format=float",
                    "-o", "synth.reverb.room-size=0.6", "-o", "synth.reverb.level=0.35",
                    "-F", raw, SF2, mid], check=True)
    sr, x = wavfile.read(raw); x = x.astype(np.float64)
    # trim trailing silence but keep a natural tail
    ir = hall_ir(sr, rt60)
    wetsig = np.stack([fftconvolve(x[:, c], ir[:, c]) for c in range(2)], 1)
    wetsig = np.vstack([wetsig, np.zeros((1, 2))])
    dry = np.vstack([x, np.zeros((len(ir), 2))])
    y = dry * (1 - wet * 0.5) + wetsig * wet * 0.9
    # cleanup rumble, optional low-end weight
    y = sosfilt(butter(2, 28, 'hp', fs=sr, output='sos'), y, axis=0)
    if bass_boost:
        lo = sosfilt(butter(2, 110, fs=sr, output='sos'), y, axis=0)
        y = y + bass_boost * lo
    # gentle stereo widening
    m, s = (y[:, 0] + y[:, 1]) / 2, (y[:, 0] - y[:, 1]) / 2
    y = np.stack([m + 1.25 * s, m - 1.25 * s], 1)
    # master: normalise to loud passages, soft-clip peaks (keeps dynamics)
    ref = np.percentile(np.abs(y), 99.95)
    y = y / ref * 0.88
    a = np.abs(y); k = 0.8                      # soft-knee limiter, output strictly < 1.0
    y = np.where(a < k, y, np.sign(y) * (k + (1 - k) * np.tanh((a - k) / (1 - k))))
    # cut trailing silence
    env = np.max(np.abs(y), 1); last = np.nonzero(env > 1e-4)[0][-1]
    y = y[: last + sr // 2]
    fade = int(sr * 0.4); y[-fade:] *= np.linspace(1, 0, fade)[:, None]
    wav = os.path.join(outdir, name + ".wav")
    wavfile.write(wav, sr, (y * 32767 * 0.97).astype(np.int16))
    mp3 = os.path.join(outdir, name + ".mp3")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav,
                    "-af", "alimiter=limit=0.95:attack=3:release=60:level=disabled",
                    "-codec:a", "libmp3lame", "-b:a", "320k",
                    "-metadata", "title=" + name, "-metadata", "artist=Abdullah x Claude", mp3], check=True)
    os.remove(raw); os.remove(wav)
    return mp3, len(y) / sr
