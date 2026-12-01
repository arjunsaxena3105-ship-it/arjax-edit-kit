"""Beat grid of a music track, for beat-synced cuts and speed ramps that land on the drop.

Usage:  python beats.py <music> [--out beats.json] [--snap 1.2,3.4,...] [--bpm-range 70,180]
Prints tempo, the first beat, the strongest hits (drops), and writes {"bpm", "beats": [...], "hits": [...]}.
--snap prints the nearest beat for each given time (track time), to move a cut onto the beat.
In an edit list, put cuts on beats (or every 2nd / 4th beat) and the biggest visual moment on a hit.
"""
import sys as _s; _s.stdout.reconfigure(encoding="utf-8", errors="replace")
import sys, json
import numpy as np
from _common import load_audio

arg = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
SR, HOP, NF = 22050, 512, 2048
x = load_audio(sys.argv[1], SR)
lo, hi = (float(v) for v in arg("--bpm-range", "70,180").split(","))

# spectral-flux onset envelope
win = np.hanning(NF)
frames = np.lib.stride_tricks.sliding_window_view(x, NF)[::HOP] * win
mag = np.log1p(np.abs(np.fft.rfft(frames, axis=1)))
flux = np.maximum(np.diff(mag, axis=0), 0).sum(1)
flux = (flux - flux.mean()) / (flux.std() + 1e-9)
fps = SR / HOP

# tempo: autocorrelation peak inside the bpm range
ac = np.correlate(flux, flux, "full")[len(flux) - 1:]
lags = np.arange(len(ac))
ok = (lags >= fps * 60 / hi) & (lags <= fps * 60 / lo)
lag = lags[ok][np.argmax(ac[ok])]
bpm = 60 * fps / lag

# phase: the beat offset whose grid collects the most onset energy
period = lag
best = max(range(int(period)), key=lambda p: flux[p::int(round(period))].sum() if p < len(flux) else -1)
beats = [round((best + k * period) / fps, 3) for k in range(int((len(flux) - best) / period) + 1)]

# hits: strongest onsets (drops, impacts)
order = np.argsort(-flux); hits = []
for i in order:
    if len(hits) >= 12: break
    t = i / fps
    if all(abs(t - h) > 1.5 for h in hits): hits.append(round(t, 3))
hits.sort()

print(f"tempo {bpm:.1f} BPM, beat every {60 / bpm:.3f}s, first beat {beats[0]:.3f}s, {len(beats)} beats")
print("strongest hits:", ", ".join(f"{h:.2f}s" for h in hits))
if arg("--snap"):
    b = np.array(beats)
    for t in (float(v) for v in arg("--snap").split(",")):
        j = int(np.argmin(abs(b - t))); print(f"  {t:.3f}s -> beat {b[j]:.3f}s ({b[j] - t:+.3f})")
if arg("--out"):
    json.dump(dict(bpm=round(bpm, 2), beats=beats, hits=hits), open(arg("--out"), "w"), indent=1)
    print("wrote", arg("--out"))
