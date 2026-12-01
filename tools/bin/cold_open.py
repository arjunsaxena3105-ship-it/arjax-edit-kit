"""Find cold-open candidates: the moments most worth putting in the first 3 seconds.

A cold open starts the video on its most interesting moment (a crash, a glitch, a scream, the punchline) so the
viewer has a reason to stay within 3 s; the story then rewinds ("kuch ghante pehle...").

Usage:  python cold_open.py <video_or_audio> [--words work/words.json] [--top 6] [--len 3.0] [--skip-start 0]
Scores every window of --len seconds on:
  energy   sudden loudness jump vs the previous 4 s (impacts, shouts, laughs)
  peak     absolute loudness of the window
  words    reaction words in the transcript (bhai, what, nahi, wait, oh, haha, ?!), if --words is given
Prints the top windows (non-overlapping) with their transcript, best first.
"""
import sys as _s; _s.stdout.reconfigure(encoding="utf-8", errors="replace")
import sys, json, re
import numpy as np
from _common import load_audio

arg = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
src = sys.argv[1]; L = float(arg("--len", 3.0)); top = int(arg("--top", 6)); skip = float(arg("--skip-start", 0))
SR, HOP = 16000, 0.25
x = load_audio(src, SR)
hop = int(SR * HOP)
rms = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2) + 1e-12) for i in range(0, len(x) - hop, hop)])
db = 20 * np.log10(rms)
n = len(db); w = int(L / HOP); back = int(4 / HOP)

words = json.load(open(arg("--words"), encoding="utf-8")) if arg("--words") else []
REACT = re.compile(r"\b(bhai|bro|what|wait|nahi|no+|oh+|ah+|haha+|lol|kya|abe|arre|wow|bc|yaar|holy|damn)\b|[!?]", re.I)

def zs(a): return (a - a.mean()) / (a.std() + 1e-9)
peak = np.array([db[i:i + w].max() for i in range(n - w)])
jump = np.array([db[i:i + w].max() - np.median(db[max(0, i - back):i] if i > 0 else db[:1]) for i in range(n - w)])
react = np.zeros(n - w)
for s, e, t in words:
    if REACT.search(t):
        i = int(s / HOP)
        react[max(0, i - w + 1):min(n - w, i + 1)] += 1
score = zs(jump) * 1.2 + zs(peak) * 0.8 + (zs(react) * 0.7 if words else 0)
score[:int(skip / HOP)] = -1e9

picked = []
for i in np.argsort(-score):
    if len(picked) >= top: break
    if all(abs(i - j) >= w * 2 for j in picked): picked.append(i)
print(f"cold-open candidates in {src} (window {L:.1f}s):")
for r, i in enumerate(picked, 1):
    t0 = i * HOP; t1 = t0 + L
    said = " ".join(t for s, e, t in words if t0 - 0.5 <= s <= t1 + 0.5)
    print(f"{r}. {t0:8.2f}s - {t1:7.2f}s  score {score[i]:5.2f}  peak {peak[i]:5.1f} dB  jump +{jump[i]:4.1f} dB  {said[:90]}")
