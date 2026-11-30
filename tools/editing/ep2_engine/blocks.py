"""Story-block expansion for EP2 v2.

A block keeps a continuous source range. With tight=X, silent gaps (no voice/NPC speech in the separated voice
stem) longer than X seconds are removed; every spoken line is kept whole. All anchors (captions, sfx, memes,
freezes, punch-ins) use ABSOLUTE source seconds, so overlays land on the actual delivery.
"""
import os, wave, numpy as np

STEM = os.environ.get("STEMS", "work/stems") + "/voice48k.wav"  # set STEMS to the episode stems folder
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "audio", "vad20ms.npy")
HOP = 0.02

def vad():
    if os.path.exists(CACHE): return np.load(CACHE)
    w = wave.open(STEM); sr = w.getframerate(); n = w.getnframes(); step = int(sr * HOP)
    out = []
    while True:
        b = w.readframes(step * 3000)
        if not b: break
        x = np.frombuffer(b, np.int16).reshape(-1, 2).astype(np.float32) / 32768
        k = len(x) // step
        out.append(10 * np.log10((x[:k * step].reshape(k, step, 2) ** 2).mean((1, 2)) + 1e-12))
    db = np.concatenate(out); m = db > -44
    np.save(CACHE, m); return m

def blk(a, b, tight=1.2, **k): d = dict(kind="blk", a=a, b=b, tight=tight); d.update(k); return d

def merge(iv, gap):
    iv = sorted(iv); out = []
    for s, e in iv:
        if out and s - out[-1][1] < gap: out[-1][1] = max(out[-1][1], e)
        else: out.append([s, e])
    return out

def keep_intervals(B, M):
    a, b, tight = B["a"], B["b"], B["tight"]
    if not tight: return [[a, b]]
    i0, i1 = int(a / HOP), int(b / HOP)
    seg = M[i0:i1]; iv = []; j = 0
    while j < len(seg):
        if seg[j]:
            s = j
            while j < len(seg) and seg[j]: j += 1
            iv.append([a + s * HOP - 0.30, a + j * HOP + 0.50])
        j += 1
    prot = [t for t, *_ in B.get("cap", [])] + [t for t, *_ in B.get("sfx", [])] + [t for t, *_ in B.get("meme", [])] \
         + [t for t, *_ in B.get("freeze", [])] + [t for t, *_ in B.get("punch", [])] + [t for t, *_ in B.get("ov", [])]
    iv += [[t - 0.5, t + 0.7] for t in prot]
    iv += [[s, e] for s, e, _ in B.get("slow", [])] + [list(r) for r in B.get("keep", [])]
    iv = [[max(a, s), min(b, e)] for s, e in merge(iv, tight) if min(b, e) - max(a, s) > 0.25]
    return iv or [[a, b]]

def expand(BLOCKS):
    M = vad(); out = []
    for B in BLOCKS:
        if B.get("kind") != "blk":
            out.append(B); continue
        ivs = keep_intervals(B, M)
        cuts = sorted(set([t for t, *_ in B.get("meme", [])] + [t for t, *_ in B.get("freeze", [])] +
                          [t for t, *_ in B.get("punch", [])] + [x for s, e, _ in B.get("slow", []) for x in (s, e)]))
        pieces = []
        for s, e in ivs:
            pts = [s] + [c for c in cuts if s < c < e] + [e]
            for p0, p1 in zip(pts[:-1], pts[1:]):
                if p1 - p0 > 0.05: pieces.append([p0, p1])
        jc = False; prev_end = None; fx_all = B.get("fx", [])
        for idx, (p0, p1) in enumerate(pieces):
            sp = 1
            for s, e, v in B.get("slow", []):
                if p0 >= s - 1e-6 and p1 <= e + 1e-6: sp = v
            seg = dict(t="clip", a=round(p0, 3), b=round(p1, 3), g=B.get("g", "base"), sp=sp)
            fx = [f for f in fx_all if f in ("letterbox", "bw")]
            if idx == 0: fx += [f for f in fx_all if f in ("fadein", "fadein_fast", "flashin", "shake")]
            if idx == len(pieces) - 1: fx += [f for f in fx_all if f in ("fadeout", "flashout")]
            if sp < 1: fx.append("shake")
            seg["fx"] = fx
            if B.get("timer") is not None: seg["timer"] = B["timer"]
            if "gg" in B: seg["gg"] = B["gg"]
            if "aud_off" in B: pass
            # jump cut → alternate subtle punch-in to hide it
            if prev_end is not None and abs(p0 - prev_end) > 0.05: jc = not jc
            prev_end = p1
            pz = [p for p in B.get("punch", []) if abs(p[0] - p0) < 1e-6]
            if pz:
                _, z, cx, cy = pz[0]
                seg.update(z=(1.0, z), zt=0.12, cx=cx, cy=cy)
            elif B.get("z"):
                seg.update(z=B["z"], cx=B.get("cx", 0.5), cy=B.get("cy", 0.4))
            elif jc and B.get("jcpunch", True):
                seg.update(z=(1.07, 1.07), cx=0.5, cy=0.45)
            D = (p1 - p0) / sp
            seg["cap"] = [((t - p0) / sp, d, txt, st) for t, d, txt, st in B.get("cap", []) if p0 - 1e-6 <= t < p1]
            seg["sfx"] = [((t - p0) / sp, *rest) for t, *rest in B.get("sfx", []) if p0 - 1e-6 <= t < p1]
            seg["ov"] = [((t - p0) / sp, d, nm) for t, d, nm in B.get("ov", []) if p0 - 1e-6 <= t < p1]
            out.append(seg)
            for t, name, ma, mb, *g in B.get("meme", []):
                if abs(t - p1) < 1e-6:
                    m = dict(t="meme", a=ma, b=mb, file=name)
                    if g: m["mg"] = g[0]
                    out.append(m)
            for t, dur, opts in B.get("freeze", []):
                if abs(t - p1) < 1e-6:
                    f = dict(t="freeze", a=t, b=t, dur=dur, g=B.get("g", "base")); f.update(opts); out.append(f)
    return out
