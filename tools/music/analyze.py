#!/usr/bin/env python3
"""Analyse every cue in game/assets/music: duration, LUFS, true peak, loop-seam jump,
spectral centroid; writes spectrogram PNGs to scratchpad/music/. Usage: analyze.py [--no-png]"""
import os, sys, glob
import numpy as np
import soundfile as sf
import pyloudnorm as pyln
from scipy import signal
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
D = os.path.join(ROOT, 'game', 'assets', 'music')
PNG = os.path.join(ROOT, 'scratchpad', 'music')
LOOPS = {'menu', 'cave_explore', 'cave_tension', 'chase', 'desert_walk', 'camp_day', 'mission_herding',
         'mission_herding_hi', 'night_camp', 'cairo_market', 'alexandria', 'luxor', 'aswan_nubian', 'finale'}


def main():
    png = '--no-png' not in sys.argv
    if png:
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        os.makedirs(PNG, exist_ok=True)
    print(f'{"cue":20s} {"dur":>6s} {"LUFS":>6s} {"TP dB":>6s} {"seam":>6s} {"centroid":>8s} {"size KB":>8s}')
    total = 0
    bad = 0
    for p in sorted(glob.glob(os.path.join(D, '*.ogg'))):
        name = os.path.basename(p)[:-4]
        x, sr = sf.read(p, always_2d=True)
        size = os.path.getsize(p)
        total += size
        meter = pyln.Meter(sr)
        l = meter.integrated_loudness(x)
        tp = 20 * np.log10(np.max(np.abs(signal.resample_poly(x, 4, 1, axis=0))) + 1e-12)
        mono = x.mean(axis=1)
        f, t, S = signal.spectrogram(mono, sr, nperseg=2048, noverlap=1024)
        cen = float((S * f[:, None]).sum() / (S.sum() + 1e-20))
        seam = ''
        if name in LOOPS:
            # jump at the wrap point relative to the 99th percentile of normal sample-to-sample steps
            jump = np.max(np.abs(x[0] - x[-1]))
            ref = np.percentile(np.abs(np.diff(x, axis=0)), 99.5)
            seam = f'{jump / (ref + 1e-12):.2f}x'
        flag = ''
        if tp >= -1.0:
            flag += ' TP!'
            bad += 1
        print(f'{name:20s} {len(x)/sr:6.1f} {l:6.1f} {tp:6.1f} {seam:>6s} {cen:8.0f} {size/1024:8.0f}{flag}')
        if png:
            fig, ax = plt.subplots(2, 1, figsize=(10, 5), gridspec_kw={'height_ratios': [1, 2]})
            tt = np.arange(len(mono)) / sr
            ax[0].plot(tt[::50], mono[::50], lw=.4)
            ax[0].set_xlim(0, tt[-1]); ax[0].set_title(f'{name}  {l:.1f} LUFS  tp {tp:.1f}')
            ax[1].pcolormesh(t, f, 10 * np.log10(S + 1e-12), vmin=-110, vmax=-40, shading='auto')
            ax[1].set_ylim(0, 8000)
            fig.tight_layout(); fig.savefig(os.path.join(PNG, name + '.png'), dpi=70); plt.close(fig)
    print(f'total size: {total/1e6:.2f} MB   true-peak violations: {bad}')


if __name__ == '__main__':
    main()
