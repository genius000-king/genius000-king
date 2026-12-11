import sys, subprocess, numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.signal import spectrogram
for f in sys.argv[1:]:
    raw = subprocess.run(['ffmpeg','-loglevel','error','-i',f,'-ar','22050','-f','f32le','-'],capture_output=True).stdout
    x = np.frombuffer(raw, np.float32).reshape(-1, 2).mean(1); sr = 22050
    w = sr // 2; rms = [20*np.log10(np.sqrt(np.mean(x[i:i+w]**2))+1e-9) for i in range(0, len(x)-w, w)]
    peak = np.abs(x).max(); clip = np.mean(np.abs(x) > 0.99)
    print(f, f'dur={len(x)/sr:.1f}s peak={peak:.3f} clip%={clip*100:.3f} rms_range={min(rms):.1f}..{max(rms):.1f} dB')
    print(' 5s-blocks dB:', ' '.join(f'{np.mean(rms[i:i+10]):.0f}' for i in range(0, len(rms), 10)))
    fig, ax = plt.subplots(2, 1, figsize=(14, 6), sharex=True)
    ax[0].plot(np.arange(len(rms))*0.5, rms); ax[0].set_ylabel('RMS dB'); ax[0].grid(alpha=.3)
    fr, t, Sx = spectrogram(x, sr, nperseg=2048, noverlap=1024)
    ax[1].pcolormesh(t, fr, 10*np.log10(Sx+1e-12), shading='auto', vmin=-110, vmax=-30); ax[1].set_yscale('symlog', linthresh=200); ax[1].set_ylim(30, 11000)
    plt.tight_layout(); plt.savefig(f.replace('.mp3', '_analysis.png'), dpi=70); plt.close()
