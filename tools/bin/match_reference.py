"""Analyse a reference edit: which source moments it keeps, and which memes/SFX it uses (by audio matching).

Usage:  python match_reference.py <reference_video> <source_recording> [--max-src-min 15]
Prints: (1) reference time -> source time map (score ~1.0 = exact match; low = inserted meme/SFX/speed-up)
        (2) every meme (memes/indian memes) and SFX (memes/sfx) detected in the reference, with timestamps.
"""
import os, sys, glob, numpy as np
from _common import load_audio, MEMES

SR = 8000
ref = load_audio(sys.argv[1], SR)
mx = float(sys.argv[sys.argv.index("--max-src-min") + 1]) if "--max-src-min" in sys.argv else 15
src = load_audio(sys.argv[2], SR, dur=mx * 60)

def xcorr(long, short):
    F = 1 << (len(long) + len(short) - 1).bit_length()
    c = np.fft.irfft(np.fft.rfft(long, F) * np.conj(np.fft.rfft(short, F)), F)[:len(long) - len(short) + 1]
    cs = np.concatenate([[0.0], np.cumsum(long.astype(np.float64) ** 2)])
    e = np.sqrt(np.maximum(cs[len(short):] - cs[:-len(short)], 0) + 1e-9)
    return c / (e * np.sqrt((short ** 2).sum()) + 1e-9)

print("== reference -> source map")
W = int(1.5 * SR)
for t0 in range(0, len(ref) - W, SR):
    w = ref[t0:t0 + W]
    if np.sqrt((w ** 2).mean()) < 1e-3: print(f"{t0 / SR:6.1f}s  silent"); continue
    c = xcorr(src, w); i = int(np.argmax(c)); print(f"{t0 / SR:6.1f}s -> src {i / SR:8.2f}s  score {c[i]:.2f}")
print("== memes / sfx used in the reference")
for f in sorted(glob.glob(os.path.join(MEMES, "sfx", "*.mp3")) + glob.glob(os.path.join(MEMES, "indian memes", "*.mp4"))):
    x = load_audio(f, SR, dur=6)
    if len(x) < SR // 4 or np.sqrt((x ** 2).mean()) < 1e-3: continue
    c = xcorr(ref, x[:int(2.5 * SR)]); hits = []
    for _ in range(4):
        i = int(np.argmax(c))
        if c[i] < 0.5: break
        hits.append(f"@{i / SR:.1f}s({c[i]:.2f})"); c[max(0, i - 2 * SR):i + 2 * SR] = 0
    if hits: print(os.path.basename(f), " ".join(hits))
