"""Edit list template: teaser -> recap -> title -> acts. Single source "A" = the raw recording in this episode folder.
All anchors are ABSOLUTE source seconds. Block edges snap out of speech, caption starts snap to the voice onset,
B&W beats extend to the end of the spoken line (engine.blk). Take every time from work/trA/words.json
(tools/bin/words_lookup.py). Replace the example blocks below with your episode; keep the helpers."""
import os, sys, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import blk, expand, S_meme, card, ff, EP, MEMES, AFML_CLIP

A = "A"
def F(t, d, z=1.28, cx=0.5, cy=0.45): return (t, d, z, cx, cy)            # B&W + eased zoom on a funny beat
AFML = lambda: S_meme(AFML_CLIP, -4)                                       # "a few moments later" cutaway
def L(t, d, txt): return (t, d, txt, "lsub")
def S(t, d, txt): return (t, d, txt, "sub")
def G(t, d, txt): return (t, d, txt, "glow")
def HUD(t, d, txt): return (t, d, txt, "hud")
def CNT(t, txt): return (t, 2.2, txt, "counter")
def CT(text, dur=1.4): return card(text, dur=dur, sfx=[(0.02, "badum", -8)])   # chapter cards always get the drum

# 1 kHz bleeps (source seconds), checked word by word: {"A": [[start, end], ...]}
BLEEPS = {"A": []}

# ───────────────────────── TEASER (~40 s of the best beats, text on every beat) ─────────────────────────
# Example only: the times and lines below are placeholders. Replace with beats from your transcript.
TEASER = [
    blk(A, 120.0, 126.0, 1.0, g="teaser", nosnap=True, fun=[F(122.0, 3.0, 1.3)],
        cap=[S(122.0, 3.0, "THIS IS THE *HOOK* LINE")], sfx=[(124.8, "boom", -9)]),
    blk(A, 300.0, 305.0, 1.0, g="teaser", fx=["flash"], nosnap=True,
        cap=[S(300.4, 2.6, "SECOND BEST *MOMENT*")], sfx=[(303.0, "scratch", -10)]),
    card(" ", dur=0.6),
]

# ───────────────────────── RECAP of the previous episode (optional) ─────────────────────────
RECAP = []

TITLE = [card("MY GAME\nEPISODE 1", dur=2.8, style="title", sfx=[(0.1, "wow", -10)])]

# ───────────────────────── ACTS ─────────────────────────
ACT1 = [
    CT("CHAPTER 1"),
    blk(A, 60.0, 180.0, 1.0, g="warm", fx=["fadein"],
        cap=[L(62.0, 2.5, "lowercase aside for a side comment"), S(95.0, 2.4, "IMPACT CAPTION ON THE *PUNCHLINE*")],
        fun=[F(95.0, 2.4, 1.3)], sfx=[(97.5, "bonk", -11)], meme=[(98.0, "reaction_laugh.mp4", -6)]),
    AFML(),
    ff(A, 180.0, 240.0, 6.0),
    blk(A, 240.0, 330.0, 1.0, g="warm", cap=[HUD(250.0, 3.0, "NEW AREA UNLOCKED")], sfx=[(250.0, "tada", -12)]),
]
ACT2 = [
    blk(A, 330.0, 420.0, 1.0, g="cold", fx=["letterbox"], cap=[G(340.0, 3.0, "serious story stretch: no memes")]),
]
ACT3 = [
    blk(A, 420.0, 480.0, 1.0, g="gold", fx=["fadeout"]),
    card("SEE YOU IN\nEPISODE 2", dur=3.0, style="title"),
]

# music beds: (src_t0, src_t1, file in VEC ASSETS/Music, file_offset, gain_db, fade_in, fade_out, region)
# Only music you have the rights to. Example: (60.0, 180.0, "my_track.mp3", 0.0, -20, 2.0, 3.0, "main")
MUSIC = []

# ── WOAH counter (Act I only, the comedy half) ──
WOAH = {"वो", "वोव", "वाओ", "wow", "woah", "whoa", "वाउ"}
def add_counter(blocks):
    wp = os.path.join(EP, "work", "trA", "words.json")
    if not os.path.exists(wp): return 0
    W = json.load(open(wp, encoding="utf-8")); n = 0
    norm = lambda w: re.sub(r"[^\wऀ-ॿ]", "", w[2]).lower()
    for b in blocks:
        if b.get("kind") != "blk": continue
        ws = [w for w in W if b["a"] <= w[0] < b["b"]]; i = 0
        while i < len(ws):
            j = i
            while j + 1 < len(ws) and norm(ws[j]) in WOAH and norm(ws[j + 1]) in WOAH and ws[j + 1][0] - ws[j][1] < 0.7: j += 1
            if j > i and norm(ws[i]) in WOAH:
                n += 1; b.setdefault("cap", []).append((ws[i][0], 1.8, f"WOAH x{n}", "counter")); i = j + 1
            else: i += 1
    return n
def fix_touching(blocks):
    prev = None
    for b in blocks:
        if b.get("kind") != "blk": continue
        if prev and b["a"] < prev["b"]: b["a"] = prev["b"]
        prev = b
fix_touching(ACT1 + ACT2 + ACT3)
def redistribute(blocks):
    """Move every anchor into the block whose (snapped) range contains it; drop exact duplicates."""
    B = [b for b in blocks if b.get("kind") == "blk"]
    keys = ("cap", "sfx", "meme", "vec", "fun", "pip")
    pool = {k: [] for k in keys}
    for b in B:
        for k in keys:
            for x in b.get(k, []):
                if x not in pool[k]: pool[k].append(x)
            b[k] = []
    for k in keys:
        for x in pool[k]:
            home = [b for b in B if b["a"] - 0.01 <= x[0] <= b["b"] + 0.01]
            if home: home[0][k].append(x)
            else: print("DROPPED", k, x[:3])
redistribute(ACT1 + ACT2 + ACT3)
def clamp_ff(blocks):
    seq = [b for b in blocks if b.get("kind") == "blk" or b.get("ff")]
    for i, f in enumerate(seq):
        if not f.get("ff"): continue
        if i > 0 and seq[i - 1]["b"] > f["a"]: f["a"] = round(seq[i - 1]["b"], 3)
        if i + 1 < len(seq) and seq[i + 1]["a"] < f["b"]: f["b"] = round(seq[i + 1]["a"], 3)
        for sx in f.get("sfx", []):
            if sx[1] == "run": f["sfx"] = [(0.0, "run", -15, (f["b"] - f["a"]) / f["sp"])]
clamp_ff(ACT1 + ACT2 + ACT3)
WOAH_COUNT = add_counter([b for b in ACT1 + ACT2 if "letterbox" not in b.get("fx", [])])

TEASER_EDL = expand(TEASER)
NT = len(TEASER_EDL)
EDL = TEASER_EDL + expand(RECAP + TITLE + ACT1 + ACT2 + ACT3)

if __name__ == "__main__":
    from engine import seg_frames, FPS
    tot = sum(seg_frames(s) for s in EDL) / FPS
    print(len(EDL), "segments,", round(tot / 60, 2), "min; woah counter:", WOAH_COUNT)
    for name, blocks in (("ACT1", ACT1), ("ACT2", ACT2), ("ACT3", ACT3)):
        part = expand(blocks); print(name, round(sum(seg_frames(s) for s in part) / FPS / 60, 2), "min")
    prev = None
    for b in ACT1 + ACT2 + ACT3:
        if b.get("kind") != "blk": continue
        if prev and b["a"] < prev["b"] - 0.01: print("OVERLAP", prev["a"], prev["b"], "->", b["a"], b["b"])
        for key in ("cap", "sfx", "meme", "vec", "fun", "pip", "freeze"):
            for x in b.get(key, []):
                if not (b["a"] - 0.01 <= x[0] <= b["b"] + 0.01): print("ANCHOR OUTSIDE", key, b["a"], b["b"], x[:3])
        prev = b
