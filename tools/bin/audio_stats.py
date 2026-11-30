"""Diagnose a recording's audio: loudness spread, clipping, tonal balance, hum, stereo width.

Usage:  python audio_stats.py <video_or_audio>
"""
import sys, numpy as np
from _common import load_audio

sr = 48000; x = load_audio(sys.argv[1], sr, mono=False); m = x.mean(1); side = (x[:, 0] - x[:, 1]) / 2
hop = sr // 10; fr = m[:len(m) // hop * hop].reshape(-1, hop)
rms = 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-9)
print("100ms RMS dBFS p10/p50/p90/p99:", [round(float(np.percentile(rms, p)), 1) for p in (10, 50, 90, 99)])
print("clipped samples:", int((np.abs(x) >= 0.999).sum()), "| clipped moments:", int((np.abs(fr).max(1) > 0.89).sum()))
print("stereo side/mid dB:", round(float(20 * np.log10(np.sqrt((side ** 2).mean()) / np.sqrt((m ** 2).mean()))), 1))
N = 8192; loud = np.argsort(rms)[-len(rms) // 5:]
seg = np.concatenate([m[i * hop:(i + 1) * hop] for i in np.sort(loud)[:3000]]); seg = seg[:len(seg) // N * N].reshape(-1, N) * np.hanning(N)
P = (np.abs(np.fft.rfft(seg, axis=1)) ** 2).mean(0); f = np.fft.rfftfreq(N, 1 / sr); edges = [20, 80, 150, 300, 600, 1200, 2500, 5000, 8000, 12000, 20000]
print("loud-frame bands (dB rel):", {f"{a}-{b}": round(float(10 * np.log10(P[(f >= a) & (f < b)].sum() / P.sum() + 1e-12)), 1) for a, b in zip(edges[:-1], edges[1:])})
N = 65536; seg = m[sr * 60:sr * 60 + N * 20]; seg = seg[:len(seg) // N * N].reshape(-1, N) * np.hanning(N)
P = (np.abs(np.fft.rfft(seg, axis=1)) ** 2).mean(0); f = np.fft.rfftfreq(N, 1 / sr)
for hz in (50, 60, 100, 120):
    i = np.argmin(abs(f - hz)); print(f"hum {hz} Hz: +{10 * np.log10(P[i - 1:i + 2].max() / np.median(P[i - 40:i + 40])):.1f} dB")
