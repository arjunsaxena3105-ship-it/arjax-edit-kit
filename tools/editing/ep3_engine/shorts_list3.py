"""Shorts list template: what goes in each Short. Times are ABSOLUTE source seconds (A = the raw recording).
Each Short opens on its strongest beat (the hook) with headline text, then plays the story in order and replays
the payoff. T trims silences over 0.45 s; every spoken line stays whole. Replace the example with your moments.
Entry: "key": ("OUTPUT_FILE_NAME", "HEADLINE WITH *HIGHLIGHT*", [blocks])."""
from engine import blk as _blk, S_meme, card
import json as _json, os as _os
_W = {s: _json.load(open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "work", f"tr{s}", "words.json"), encoding="utf-8")) for s in "A"}
def _wordsafe(src, a, b):
    """never start or end a Short block inside a word: snap to the nearest word boundary"""
    for _ in range(6):
        for w in _W[src]:
            if w[0] + 0.03 < a < w[1] - 0.03: a = w[0] - 0.04 if (a - w[0]) < (w[1] - a) else w[1] + 0.02
            if w[0] + 0.03 < b < w[1] - 0.03: b = w[1] + 0.06 if (w[1] - b) < 0.6 else w[0] - 0.04
    return round(a, 3), round(b, 3)
def blk(*a, **k):
    k.setdefault("snapcap", 0.8); d = _blk(*a, **k)
    d["a"], d["b"] = _wordsafe(d["src"], d["a"], d["b"]); return d

A = "A"
T = 0.45
def F(t, d, z=1.3, cx=0.5, cy=0.45): return (t, d, z, cx, cy)
def L(t, d, x): return (t, d, x, "lsub")
def S(t, d, x): return (t, d, x, "sub")
def G(t, d, x): return (t, d, x, "glow")
def HUD(t, d, x): return (t, d, x, "hud")
def M(name, g=-4): return S_meme(name, g)
# VEC overlays in 9:16 coordinates
CLAP = lambda t: (t, 2.2, "hand_clap", 220, 980, 640)
LOAD = lambda t, d=3.5: (t, d, "loading", 190, 760, 700)
MONEY = lambda t: (t, 2.2, "money", -420, 420, 1920)

SHORTS = {
# 1 ── example: replace times, text and sounds with a real moment ──
"example": ("SHORT_01_EXAMPLE", "WHEN THE GAME *TROLLS* YOU", [
    blk(A, 120.0, 124.0, T, g="warm", fx=["hit"], fun=[F(120.2, 3.4, 1.32)], cap=[S(120.4, 3.0, "THE *PUNCHLINE* FIRST")], sfx=[(123.4, "boom", -10)]),
    blk(A, 100.0, 125.0, T, g="warm", cap=[L(101.0, 3.0, "then the setup, in order"), S(120.4, 3.0, "THE *PUNCHLINE* AGAIN")],
        fun=[F(120.2, 3.4, 1.25)], sfx=[(123.4, "boom", -10)], meme=[(125.0, "reaction_laugh.mp4", -6)]),
]),
}
