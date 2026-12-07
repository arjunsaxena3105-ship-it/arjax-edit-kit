"""Sound windows of a music track: where it goes silent (cut to black there) and where it hits hard.

Cinematic edits play shots only while the song plays and go to pure black on its stops; this prints both.

Usage:  python silences.py <music> [--to 40] [--db -30] [--min 0.06] [--out song_map.json]
Prints every silence (quieter than --db for at least --min s), the strong onsets (stabs, drops, restarts)
and the sound windows between silences, i.e. where segments of tools/editing/cinematic_engine may go.
Pair with beats.py for the beat grid inside each window.
"""
import sys as _s; _s.stdout.reconfigure(encoding="utf-8", errors="replace")
import sys, json
import numpy as np
from _common import load_audio

arg = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
SR, HOP = 22050, 110                                  # 5 ms frames
x = load_audio(sys.argv[1], SR, dur=float(arg("--to", 0)) or None)
TH, MIN = float(arg("--db", -30)), float(arg("--min", 0.06))
n = len(x) // HOP
db = 20 * np.log10(np.sqrt((x[:n * HOP].reshape(n, HOP) ** 2).mean(1)) + 1e-6)
t = lambda k: round(k * HOP / SR, 2)

sil, i = [], 0
q = db < TH
while i < n:
    if q[i]:
        j = i
        while j < n and q[j]: j += 1
        if (j - i) * HOP / SR >= MIN: sil.append((t(i), t(j)))
        i = j
    else:
        i += 1

d = np.diff(db, prepend=db[0])
onsets = [t(k) for k in range(2, n - 2) if d[k] > 14 and d[k] == d[k - 2:k + 3].max()]

windows, last = [], 0.0
for a, b in sil:
    if a - last > 0.05: windows.append((last, a))
    last = b
if t(n) - last > 0.05: windows.append((last, t(n)))

print("silences (cut to black):")
for a, b in sil: print(f"  {a:7.2f} - {b:7.2f}  ({b - a:.2f} s)")
print("strong onsets (stabs / drops / restarts):", " ".join(f"{o:.2f}" for o in onsets))
print("sound windows (shots go here):")
for a, b in windows: print(f"  {a:7.2f} - {b:7.2f}  ({b - a:.2f} s)")
if arg("--out"):
    json.dump({"silences": sil, "onsets": onsets, "windows": windows}, open(arg("--out"), "w"), indent=1)
    print("wrote", arg("--out"))
