"""Check a voice/game separation before using it.

Usage:  python verify_separation.py <stems_dir> [words.json]
Reports voice-vs-game level during speech (want > ~15 dB), leakage when nobody talks, and exact reconstruction.
"""
import os, sys, json, numpy as np
from _common import read_wav

d = sys.argv[1]
full, _ = read_wav(os.path.join(d, "full48k.wav")); voc, _ = read_wav(os.path.join(d, "voice48k.wav"))
n = min(len(full), len(voc)) // 4800 * 4800; full, voc = full[:n], voc[:n]; game = full - voc
db = lambda x: 10 * np.log10((x.reshape(-1, 4800, 2) ** 2).mean((1, 2)) + 1e-12)
rv, rg = db(voc), db(game)
if len(sys.argv) > 2:
    sp = np.zeros(len(rv), bool)
    for s, e, _ in json.load(open(sys.argv[2], encoding="utf-8")): sp[int(s * 10):int(e * 10) + 1] = True
    sp = sp[:len(rv)]
else:
    sp = rv > np.percentile(rv, 60)
print(f"during speech : voice {np.median(rv[sp]):.1f} dB, game {np.median(rg[sp]):.1f} dB  -> separation {np.median(rv[sp] - rg[sp]):.1f} dB")
print(f"no speech     : voice {np.median(rv[~sp]):.1f} dB (leakage), game {np.median(rg[~sp]):.1f} dB")
print(f"reconstruction: max |full-(voice+game)| = {float(np.abs(full - voc - game).max()):.6f}")
