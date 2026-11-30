"""Print word timings for time ranges, to place frame-exact cuts and captions.

Usage:  python words_lookup.py <words.json> 2:20-3:05 17:10-18:35 ...
"""
import sys, json
sys.stdout.reconfigure(encoding="utf-8")
W = json.load(open(sys.argv[1], encoding="utf-8"))
sec = lambda t: sum(float(x) * 60 ** i for i, x in enumerate(reversed(t.split(":"))))
for r in sys.argv[2:]:
    a, b = map(sec, r.split("-")); print("==", r)
    print(" ".join(f"{w}@{s:.1f}" for s, e, w in W if a <= s <= b))
