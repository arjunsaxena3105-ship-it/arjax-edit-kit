import json, sys, os
sys.stdout.reconfigure(encoding="utf-8"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import edl
W = json.load(open("../work/trA/words.json", encoding="utf-8"))
SPEECH = ("lsub", "sub", "glow", "glow_low", "glow_side", "slam_top", "slam_mid", "redglow")
for b in edl.TEASER + edl.ACT1 + edl.ACT2 + edl.ACT3:
    if b.get("kind") != "blk": continue
    for c in b.get("cap", []):
        if c[3] not in SPEECH: continue
        t, d = c[0], c[1]
        ws = [w for w in W if t - 0.6 <= w[0] <= t + d + 0.3]
        first = ws[0][0] if ws else None
        flag = "" if first is not None and first >= t - 0.15 else "  <-- voice before caption?" if first else "  <-- NO WORDS"
        print(f"{t:8.2f}+{d:<4} {c[2][:50]:50s} | " + " ".join(f"{w[2]}@{w[0]:.1f}" for w in ws)[:170] + flag)
