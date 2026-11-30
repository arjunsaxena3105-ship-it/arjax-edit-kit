"""Map every 2 s of a finished edit back to the raw recording (spectral-band cross-correlation, fast enough for
hour-long files), then list kept source ranges, inserted (non-source) stretches and speed changes.

Usage:  python map_final.py <final_video> <raw_recording_or_wav> <out_json>
"""
import sys, json, numpy as np
from _common import load_audio

SR, HOP, NB = 8000, 400, 24          # 20 frames/s, 24 log bands
def feats(x):
    n = (len(x) - 1024) // HOP
    idx = np.arange(1024)[None, :] + HOP * np.arange(n)[:, None]
    S = np.abs(np.fft.rfft(x[idx] * np.hanning(1024), axis=1)) ** 2
    edges = np.unique(np.geomspace(4, 512, NB + 1).astype(int))
    B = np.stack([S[:, a:b].sum(1) for a, b in zip(edges[:-1], edges[1:])], 1)
    B = np.log(B + 1e-6)
    return (B - B.mean(0)) / (B.std(0) + 1e-6)

fin, src = load_audio(sys.argv[1], SR), load_audio(sys.argv[2], SR)
Ff, Fs = feats(fin), feats(src)
print("frames", len(Ff), len(Fs), flush=True)
L = 1 << (len(Fs) + 80).bit_length()
FS = np.fft.rfft(Fs, L, axis=0)
cs = np.vstack([np.zeros((1, Fs.shape[1])), np.cumsum(Fs ** 2, 0)])
W, STEP = 60, 40                      # 3 s windows every 2 s
rows = []
for t in range(0, len(Ff) - W, STEP):
    w = Ff[t:t + W]
    c = np.fft.irfft(FS * np.conj(np.fft.rfft(w, L, axis=0)), L, axis=0)[:len(Fs) - W + 1].sum(1)
    e = np.sqrt((cs[W:] - cs[:-W]).sum(1)[:len(c)]) * np.sqrt((w ** 2).sum()) + 1e-9
    c = c / e; i = int(np.argmax(c))
    rows.append([round(t / 20, 2), round(i / 20, 2), round(float(c[i]), 3)])
    if len(rows) % 200 == 0: print(len(rows), flush=True)
json.dump(rows, open(sys.argv[3], "w"))
print("done", len(rows))
