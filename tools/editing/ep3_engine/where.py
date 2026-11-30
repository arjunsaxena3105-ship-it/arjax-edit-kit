"""Map output timestamps (m:ss) of v1 to source + nearby words.  usage: where.py 1:09 5:02 ..."""
import json, sys
sys.stdout.reconfigure(encoding="utf-8")
tl = json.load(open("timeline.json"))
W = {s: json.load(open(f"../work/tr{s}/words.json", encoding="utf-8")) for s in "AB"}
for arg in sys.argv[1:]:
    m, s = arg.split(":"); T = int(m) * 60 + float(s)
    for seg in tl:
        if seg["start"] <= T < seg["start"] + seg["frames"] / 60:
            if seg["t"] == "clip":
                src = seg["src"]; st = seg["a"] + (T - seg["start"]) * seg.get("sp", 1)
                ws = " ".join(f"{w[2]}@{w[0]:.1f}" for w in W[src] if st - 6 <= w[0] <= st + 8)
                print(f"{arg} -> seg {seg['i']} {src} {st:.1f}  (seg {seg['a']}-{seg['b']}) | {ws}")
            else:
                print(f"{arg} -> seg {seg['i']} {seg['t']} {seg.get('file', seg.get('text', ''))}")
            break
