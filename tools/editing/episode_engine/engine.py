"""Episode edit engine (latest = the one used for WWM EP4): story blocks -> segments -> ffmpeg (NVENC 1080p60).

Extends the EP2 engine with:
  * two source recordings ("A" = 21-03-10, "B" = 00-02-54); every block names its source
  * fun=[(t, dur, zoom, cx, cy)]  black-and-white + eased keyframed zoom on a funny beat
  * pip=[(t, meme, dur, pos, gain)] picture-in-picture meme pop-up while gameplay keeps running
  * vec=[(t, dur, name, x, y, w)]  VEC ASSETS overlays (chroma-keyed green arrows / hands, luma-keyed chalk art)
  * fx "ink" / "tear" / "flash" / "burn" block-opening transitions built from VEC mattes and light leaks
  * caption styles from the reference: lowercase subtitle ("lsub"), purple glow ("glow"), black text cards
All anchors are ABSOLUTE source seconds of the block's source.
"""
import os, sys, json, math, wave, subprocess, hashlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.abspath(__file__))
EP = os.path.dirname(ROOT)
MEMES = os.path.dirname(EP)
def _find_raw():
    """Raw recording: $RAW if set, else the largest video in the episode folder whose name contains 'raw'
    (falls back to the largest video that is not an export)."""
    if os.environ.get("RAW"): return os.environ["RAW"]
    vids = [os.path.join(EP, f) for f in os.listdir(EP) if f.lower().endswith((".mov", ".mkv", ".mp4"))]
    raw = [v for v in vids if "raw" in os.path.basename(v).lower()] or \
          [v for v in vids if not any(k in os.path.basename(v).lower() for k in ("final", "_v1", "_v2", "edit"))]
    return max(raw, key=os.path.getsize) if raw else os.path.join(EP, "raw.mov")
SRC = {"A": _find_raw()}
STEMS = {"A": os.path.join(EP, "work", "stems")}
MEMEDIR = os.path.join(MEMES, "indian memes")
VEC = os.path.join(MEMES, "VEC ASSETS")
GFX = os.path.join(ROOT, "graphics"); SEG = os.path.join(ROOT, "segments")
FPS = 60; W, H = 1920, 1080
F = "C:/Windows/Fonts/"
YEL = (255, 230, 0)
HOP = 0.02

# ───────────── meme punchline windows (from whisper word timings of each clip) ─────────────
MW = {"chalo.mp4": (0, 1.55), "Kya-Bola-Tune.mp4": (0, 1.6), "A-Few-Moments-Later.mp4": (0, 1.85),
      "Gajab-bejjati-hai-yaar.mp4": (0, 2.5), "Arey-Maiya-Wo-Kaa-Dekh-Liyo.mp4": (0, 2.4),
      "Kya-Baat-Kar-Raha-Hai.mp4": (0, 2.5), "Are-Bete-Tujhe-Thakan-Nahi-Lag-Rahi-Kya.mp4": (0, 3.2),
      "Are-you-comedy-me.mp4": (1.7, 3.4), "Kya-Baat-Hai-Sir.mp4": (0, 2.3), "Angry-Grandpa-Shouts-OH-HELL-NAH.mp4": (2.9, 4.1),
      "Aaye-Haye-Itna-Sukoon.mp4": (0, 3.1), "Not-Bad-Not-Bad-Now-You.mp4": (0, 2.3), "Bahut-tez-ho-rahe-ho-saalo.mp4": (0.5, 3.7),
      "Ghajini-Forgetting.mp4": (0, 2.2), "Oh-Bhai-Maaro-Mujhe-Maaro.mp4": (0, 2.7), "Main-kya-karu-fir-job-chod-du.mp4": (0, 1.5),
      "Ye-badhiya-tha-guru.mp4": (0, 1.5), "hehehe-zakir-khan-funny-laugh.mp4": (1.5, 3.6), "two-indian-uncles-laughing.mp4": (0, 2.3),
      "Crowd-Clapping-meme-video.mp4": (0, 2.4), "abhishek-upmanyu-aa-gaya-swaad.mp4": (2.4, 6.0), "kid-laughing-in-a-car.mp4": (0, 2.0),
      "Ek-Dum-Inhone-Waqt-Badal-Diya-Jazbaat-Badal-Diye-Zindagi-Badal-Di.mp4": (0, 4.0), "ruko-jara-sabar-karo.mp4": (0, 2.7),
      "Abe-Jaldi-Bol-Kal-Subah-Panvel-Nikalna-Hai.mp4": (0, 2.45), "Oh-God-Ek-Baar-Dila-De.mp4": (0, 3.0),
      "Kaisa-laga-mera-majak.mp4": (0, 1.5), "yeah-boi.mp4": (0, 1.6), "Baat-to-sahi-hai.mp4": (0, 1.4),
      "Bade-Harami-Ho-Beta.mp4": (0, 1.4), "Explosion.mp4": (0, 2.0), "Hey-I-have-seen-this-one-this-is-a-classic.mp4": (1.6, 4.3),
      "Directed-by-Robert-B.-Weide.mp4": (0, 3.2), "Salman-Khan-Laughing.mp4": (0, 2.4), "streamer-Mutahar-laughing.mp4": (0, 2.6),
      "akshay-kumar-slapping-rajpal-yadav.mp4": (0.6, 2.6), "uday-shetty-laughing-at-majnu.mp4": (0, 2.3),
      "Samajh-Rahe-Ho-Harsh-Beniwal.mp4": (0, 2.7), "Womenmemetemplate.mp4": (0, 2.0), "james-mcavoy-laughing-in-toilet.mp4": (0, 2.5),
      "Boy-Drinking-Tea-And-Laughing.mp4": (0, 2.6), "Pedro-Pascal-Laughing-Then-Crying.mp4": (0, 3.3),
      "guy-singing-laughing.mp4": (0, 2.5), "amit-shah-laughing-at-parliament.mp4": (0, 2.4),
      "pankaj-tripathi-music-video-meme-template.mp4": (0, 1.6)}

# VEC overlays: name -> (file, key, start, dur)   key: "green" chroma | "luma" (white art on black)
VECF = {
    "circle": ("Arrows/1 (1).mp4", "luma", 0.0, 2.2), "oval": ("Arrows/5 (1).mp4", "luma", 0.0, 2.2),
    "swirl": ("Arrows/2 (2).mp4", "luma", 0.0, 2.4), "arrow_r": ("Arrows/3 (1).mp4", "luma", 0.0, 2.0),
    "arrow_curve": ("Arrows/4 (1).mp4", "luma", 0.0, 2.0),
    "dot_up": ("Arrows/Arrow 1.mp4", "green", 0.0, 2.2), "dot_left": ("Arrows/Arrow 7.mp4", "green", 0.0, 2.2),
    "dot_down": ("Arrows/Arrow 3.mp4", "green", 0.0, 2.2), "dot_right": ("Arrows/Arrow 15.mp4", "green", 0.0, 2.2),
    "dot_loop": ("Arrows/Arrow 5.mp4", "green", 0.0, 2.2), "dot_vert": ("Arrows/Arrow 14.mp4", "green", 0.0, 2.2),
    "hand_slap": ("Green screen/Hand_[001] (1).mp4", "green", 0.0, 2.0), "hand_peace": ("Green screen/Hand_[002] (1).mp4", "green", 0.0, 2.0),
    "hand_point": ("Green screen/Hand_[004] (1).mp4", "green", 0.0, 2.0), "hand_thumb": ("Green screen/Hand_[006] (1).mp4", "green", 0.0, 2.0),
    "hand_fist": ("Green screen/Hand_[016] (1).mp4", "green", 0.0, 2.0), "hand_clap": ("Green screen/Hand_[034] (1).mp4", "green", 0.0, 2.4),
    "hand_rock": ("Green screen/Hand_[036] (1).mp4", "green", 0.0, 2.2), "hand_middle": ("Green screen/Hand_[022] (1).mp4", "green", 0.0, 2.0),
    "loading": ("Green screen/loading_-_111033 (540p).mp4", "green", 0.0, 4.0),
    "like": ("Green screen/Video-44.mp4", "green", 0.0, 3.0),
    "money": ("Green screen/Money_Rain_Explosion_Dollar_Bills_Green_Screen___Free_Stock_Footage(720p).mp4", "green", 0.5, 4.0),
}
# block-opening transitions: (file, kind, speed)
TRANS = {"ink": ("INK transition/Ink Transition 1080p 01.mp4", "mask", 2.0),
         "ink3": ("INK transition/Ink Transition 1080p 03.mp4", "mask", 2.0),
         "ink5": ("INK transition/Ink Transition 1080p 05.mp4", "mask", 2.0),
         "tear": ("Paper Tear Overlays/PaperRip2LeftToRight.mp4", "mask", 1.3),
         "tear2": ("Paper Tear Overlays/PaperRip9LeftToRight.mp4", "mask", 1.3),
         "flash": ("Transition/1.mp4", "screen", 1.0), "flash2": ("Transition/2.mp4", "screen", 1.0),
         "burn": ("Transition/Overlay 4K film-burn-transition-SOUND-EFFECTS.mp4", "screen", 1.0)}

# ───────────── blocks ─────────────
_VAD = {}
def vad(src):
    if src in _VAD: return _VAD[src]
    cache = os.path.join(EP, "work", f"vad20ms_{src}.npy")
    if os.path.exists(cache):
        _VAD[src] = np.load(cache); return _VAD[src]
    w = wave.open(os.path.join(STEMS[src], "voice48k.wav")); sr = w.getframerate(); step = int(sr * HOP); out = []
    while True:
        b = w.readframes(step * 3000)
        if not b: break
        x = np.frombuffer(b, np.int16).reshape(-1, 2).astype(np.float32) / 32768
        k = len(x) // step
        out.append(10 * np.log10((x[:k * step].reshape(k, step, 2) ** 2).mean((1, 2)) + 1e-12))
    m = np.concatenate(out) > -44
    np.save(cache, m); _VAD[src] = m; return m

def snap(src, t, direction, quiet=0.28, cap=7.0):
    """Move a block edge out of speech: left edges walk back, right edges walk forward, until `quiet` s of silence.
    Guarantees no block starts or ends inside a spoken phrase (voice stem energy)."""
    M = vad(src); q = int(quiet / HOP); i = int(t / HOP); lim = int(cap / HOP)
    step = -1 if direction < 0 else 1
    for n in range(lim):
        j = i + n * step
        w = M[j - q:j] if step < 0 else M[j:j + q]
        if j - q >= 0 and j + q < len(M) and not w.any():
            return round((j + step * (q // 2)) * HOP, 3)
    return t

def blk(src, a, b, tight=1.0, **k):
    sc = k.pop("snapcap", 7.0)
    if k.pop("nosnap", False) is False:
        a, b = snap(src, a, -1, cap=sc), snap(src, b, +1, cap=sc)
    M = vad(src)
    def onset(t, cap=2.0):   # caption starts with the voice: if silent at t, move to the next voice onset
        i = int(t / HOP)
        if i < len(M) and M[i]: return t
        for n in range(1, int(cap / HOP)):
            if i + n < len(M) and M[i + n]: return round((i + n) * HOP - 0.04, 3)
        return t
    SPEECH = ("lsub", "sub", "glow", "glow_low", "glow_side", "slam_top", "slam_mid", "redglow")
    if "cap" in k and not k.pop("nosync", False):
        k["cap"] = [(onset(c[0]),) + tuple(c[1:]) if c[3] in SPEECH else c for c in k["cap"]]
    if "fun" in k:
        k["fun"] = [(t, max(d, snap(src, t + d, +1, quiet=0.25, cap=3.0) - t), z, cx, cy) for t, d, z, cx, cy in k["fun"]]
    d = dict(kind="blk", src=src, a=a, b=b, tight=tight); d.update(k); return d

def merge(iv, gap):
    iv = sorted(iv); out = []
    for s, e in iv:
        if out and s - out[-1][1] < gap: out[-1][1] = max(out[-1][1], e)
        else: out.append([s, e])
    return out

def keep_intervals(B, M):
    a, b, tight = B["a"], B["b"], B["tight"]
    if not tight: return [[a, b]]
    seg = M[int(a / HOP):int(b / HOP)]; iv = []; j = 0
    while j < len(seg):
        if seg[j]:
            s = j
            while j < len(seg) and seg[j]: j += 1
            iv.append([a + s * HOP - 0.30, a + j * HOP + 0.50])
        j += 1
    prot = [x[0] for key in ("cap", "sfx", "meme", "freeze", "punch", "vec") for x in B.get(key, [])]
    iv += [[t - 0.5, t + 0.7] for t in prot]
    iv += [[t, t + d] for t, d, *_ in B.get("fun", [])] + [[t, t + x[2]] for t, *x in B.get("pip", []) if False]
    iv += [[x[0], x[0] + x[2]] for x in B.get("pip", [])]
    iv += [list(r) for r in B.get("keep", [])]
    iv = [[max(a, s), min(b, e)] for s, e in merge(iv, tight) if min(b, e) - max(a, s) > 0.25]
    return iv or [[a, b]]

def S_meme(name, g=-3, part=None):
    a, b = part or MW[name]; return dict(t="meme", a=a, b=b, file=name, mg=g)

def card(text, dur=1.6, sfx=None, style="card"):
    return dict(t="card", text=text, dur=dur, style=style, sfx=sfx or [])

def ff(src, a, b, sp, run=True, **k):
    s = dict(t="clip", src=src, a=a, b=b, sp=sp, ff=True, fx=k.pop("fx", []), g=k.pop("g", "base"))
    D = (b - a) / sp
    s["sfx"] = k.pop("sfx", []) + ([(0.0, "run", -15, D)] if run and D > 1.2 else [])
    s["cap"] = k.pop("cap", []); s.update(k); return s

def expand(BLOCKS):
    out = []
    for B in BLOCKS:
        if B.get("kind") != "blk":
            out.append(B); continue
        src = B["src"]; ivs = keep_intervals(B, vad(src))
        funs = B.get("fun", [])
        cuts = sorted(set([x[0] for x in B.get("meme", [])] + [x[0] for x in B.get("freeze", [])] +
                          [x[0] for x in B.get("punch", [])] + [x[0] for x in funs] + [x[0] + x[1] for x in funs]))
        pieces = []
        for s, e in ivs:
            pts = [s] + [c for c in cuts if s + 0.05 < c < e - 0.05] + [e]
            for p0, p1 in zip(pts[:-1], pts[1:]):
                anch = any(p0 - 1e-6 <= x[0] < p1 for key in ("cap", "sfx", "vec", "pip") for x in B.get(key, []))
                if p1 - p0 > 0.35 or (p1 - p0 > 0.05 and anch): pieces.append([p0, p1])
        jc = False; prev_end = None; fx_all = B.get("fx", [])
        for idx, (p0, p1) in enumerate(pieces):
            seg = dict(t="clip", src=src, a=round(p0, 3), b=round(p1, 3), g=B.get("g", "base"), sp=1, vg=B.get("vg", 0))
            fx = [f for f in fx_all if f in ("letterbox", "bw")]
            if idx == 0: fx += [f for f in fx_all if f in ("fadein", "fadein_fast", "flashin", "shake") or f in TRANS]
            if idx == len(pieces) - 1: fx += [f for f in fx_all if f in ("fadeout", "flashout")]
            if prev_end is not None and abs(p0 - prev_end) > 0.05: jc = not jc
            prev_end = p1
            fz = [f for f in funs if f[0] - 1e-6 <= p0 < f[0] + f[1] - 1e-6]
            pz = [p for p in B.get("punch", []) if abs(p[0] - p0) < 1e-6]
            if fz:
                t, d, z, cx, cy = fz[0]
                fx.append("bw")
                if abs(p0 - t) < 1e-6:
                    seg.update(z=(1.0, z), zt=0.32, cx=cx, cy=cy); fx.append("hit")
                else:
                    seg.update(z=(z, z), cx=cx, cy=cy)
            elif pz:
                _, z, cx, cy = pz[0]; seg.update(z=(1.0, z), zt=0.14, cx=cx, cy=cy)
            elif B.get("z"):
                seg.update(z=B["z"], cx=B.get("cx", 0.5), cy=B.get("cy", 0.4))
            elif jc and B.get("jcpunch", True):
                seg.update(z=(1.06, 1.06), cx=0.5, cy=0.45)
            seg["fx"] = fx
            inr = lambda t: p0 - 1e-6 <= t < p1
            seg["cap"] = []
            for t, d, txt, st, *_ in B.get("cap", []):
                s0, s1 = max(t, p0), min(t + d, p1)
                if s1 - s0 > 0.12: seg["cap"].append((s0 - p0, s1 - s0, txt, st, t < p0 - 1e-6, t + d > p1 + 1e-6))
            seg["sfx"] = [(t - p0, *r) for t, *r in B.get("sfx", []) if inr(t)]
            seg["vec"] = [(t - p0, *r) for t, *r in B.get("vec", []) if inr(t)]
            # pip memes can span pieces: give each piece its share, with offset into the meme
            seg["pip"] = []
            for t, name, d, pos, *g in B.get("pip", []):
                if t < p1 and t + d > p0:
                    off = max(0.0, p0 - t); seg["pip"].append((max(0.0, t - p0), name, off, min(t + d, p1) - max(t, p0), pos, (g or [-6])[0], off == 0))
            out.append(seg)
            for t, name, *g in B.get("meme", []):
                if abs(t - p1) < 1e-6: out.append(S_meme(name, *(g[:1] or [-3]), *(g[1:2] or [None])))
            for t, dur, opts in B.get("freeze", []):
                if abs(t - p1) < 1e-6:
                    f = dict(t="freeze", src=src, a=t, b=t, dur=dur, g=B.get("g", "base")); f.update(opts); out.append(f)
    return out

# ───────────── grades ─────────────
SH = "unsharp=5:5:0.35"
GRADES = {
    "none": "null",
    "base": f"eq=contrast=1.07:saturation=1.05,{SH}",
    "warm": f"eq=contrast=1.07:saturation=1.06,colorbalance=rm=0.03:bm=-0.03:rh=0.02:bh=-0.02,{SH}",
    "night": f"eq=contrast=1.08:saturation=1.05:gamma=1.12,{SH}",
    "cold": f"eq=contrast=1.09:saturation=1.02:gamma=1.06,colorbalance=bm=0.02:bs=0.02,{SH}",
    "gold": f"eq=contrast=1.06:saturation=1.06,colorbalance=rm=0.04:bm=-0.04:rh=0.02:bh=-0.03,curves=all='0/0 0.85/0.82 1/0.95',{SH}",
    "teaser": f"eq=contrast=1.15:saturation=1.08,vignette=PI/5,{SH}",
    "menu": "curves=all='0/0 0.7/0.66 1/0.9'",
}

def font(name, size): return ImageFont.truetype(F + name, size)

def parse(text):
    out, hl = [], False
    for part in text.replace("\\*", "\x00").split("*"):   # "\*" = literal star
        part = part.replace("\x00", "*")
        if part: out.append((part, hl))
        hl = not hl
    return out

STY = {
    "slam_top": dict(font="impact.ttf", size=112, stroke=9, y=70, anim="slam"),
    "slam_mid": dict(font="impact.ttf", size=150, stroke=11, y="mid", anim="slam"),
    "sub": dict(font="impact.ttf", size=80, stroke=7, y=700, anim="rise"),
    "lsub": dict(font="seguisb.ttf", size=50, stroke=0, y=905, anim="fade", shadow=True, raw=True),
    "glow": dict(font="seguibl.ttf", size=118, stroke=0, y="mid", anim="pop", fill=(205, 170, 255), glow=(140, 60, 255)),
    "glow_side": dict(font="seguibl.ttf", size=84, stroke=0, y=600, anim="pop", fill=(205, 170, 255), glow=(140, 60, 255)),
    "glow_low": dict(font="seguibl.ttf", size=96, stroke=0, y=760, anim="pop", fill=(205, 170, 255), glow=(140, 60, 255)),
    "redglow": dict(font="seguibl.ttf", size=110, stroke=0, y="mid", anim="pop", fill=(255, 120, 110), glow=(230, 20, 20)),
    "lower": dict(font="impact.ttf", size=64, stroke=0, y=820, anim="rise", box=True),
    "tag": dict(font="segoeuib.ttf", size=38, stroke=0, y=36, anim="fade", box=True),
    "counter": dict(font="impact.ttf", size=58, stroke=6, y=150, anim="pop", fill=(255, 230, 0)),
    "hud": dict(font="segoeuib.ttf", size=40, stroke=0, y=150, anim="slide", box=True, boxcol=(20, 10, 4, 205), fill=(240, 205, 130)),
}

IMGS = {"logo": ("logo.png", 70, 250), "img:bhalu": ("bhalu.png", 1290, 110)}
def text_png(text, style):
    if style in IMGS:
        fn, x, y = IMGS[style]; p = os.path.join(GFX, fn); return p, x, y, Image.open(p).size, "pop"
    st = STY[style]
    key = hashlib.md5((text + style + "v3").encode()).hexdigest()[:10]
    path = os.path.join(GFX, f"t_{style}_{key}.png")
    f = font(st["font"], st["size"]); runs = parse(text) if not st.get("raw") else [(text, False)]
    d0 = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    widths = [d0.textlength(r, font=f) for r, _ in runs]
    tw = int(sum(widths)); asc, desc = f.getmetrics()
    pad = st["stroke"] + (60 if st.get("glow") else 24); box = st.get("box")
    bw = tw + 2 * pad + (36 if box else 0); bh = asc + desc + 2 * pad
    img = Image.new("RGBA", (bw, bh), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    if box:
        d.rounded_rectangle([pad - 18, pad - 10, bw - pad + 18, bh - pad + 10], radius=10, fill=st.get("boxcol", (0, 0, 0, 215)))
        if style == "hud": d.rounded_rectangle([pad - 18, pad - 10, bw - pad + 18, bh - pad + 10], radius=10, outline=(240, 205, 130, 255), width=3)
    x = pad + (18 if box else 0)
    for (r, hl), wdt in zip(runs, widths):
        fill = YEL if hl else st.get("fill", (255, 255, 255))
        d.text((x, pad), r, font=f, fill=fill, stroke_width=st["stroke"], stroke_fill=st.get("sc", (0, 0, 0)))
        x += wdt
    if st.get("glow"):
        g = Image.new("RGBA", img.size, (0, 0, 0, 0)); g.paste(st["glow"] + (255,), mask=img.split()[3])
        base = Image.new("RGBA", img.size, (0, 0, 0, 0))
        for rad, k in ((22, 1), (9, 2)):
            gb = g.filter(ImageFilter.GaussianBlur(rad))
            for _ in range(k): base.alpha_composite(gb)
        o = Image.new("RGBA", img.size, (0, 0, 0, 0)); o.paste((255, 255, 255, 255), mask=img.split()[3].filter(ImageFilter.MaxFilter(5)))
        base.alpha_composite(img); img = base
    elif st["stroke"] or st.get("shadow"):
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 170 if st.get("shadow") else 140), mask=img.split()[3])
        sh = sh.filter(ImageFilter.GaussianBlur(5 if st.get("shadow") else 6)); base = Image.new("RGBA", img.size, (0, 0, 0, 0))
        base.alpha_composite(sh, (3, 4)); base.alpha_composite(img); img = base
    if img.width > W - 60:
        s = (W - 60) / img.width; img = img.resize((int(img.width * s), int(img.height * s)), Image.LANCZOS)
    img.save(path)
    y = st["y"] if st["y"] != "mid" else (H - img.height) // 2 - 30
    return path, (W - img.width) // 2, y, img.size, st["anim"]

def card_png(text, style):
    key = hashlib.md5((text + style).encode()).hexdigest()[:10]; p = os.path.join(GFX, f"card_{key}.png")
    if os.path.exists(p): return p
    im = Image.new("RGB", (W, H), (0, 0, 0)); d = ImageDraw.Draw(im)
    if style == "card":   # reference-style: plain black, white mid-weight text
        f = font("seguisb.ttf", 92); lines = text.split("\n")
        y = (H - len(lines) * 120) // 2
        for ln in lines:
            w = d.textlength(ln, font=f); d.text(((W - w) / 2, y), ln, font=f, fill=(255, 255, 255)); y += 120
    elif style == "title":
        logo = Image.open(os.path.join(VEC, "Flags", "wwm logo.png")).convert("RGBA"); logo.thumbnail((1100, 420))
        im.paste(logo, ((W - logo.width) // 2, 250), logo)
        f2 = font("segoeuib.ttf", 58); s = text.split(chr(10))[-1]; w = d.textlength(s, font=f2)
        d.text(((W - w) / 2, 250 + logo.height + 60), s, font=f2, fill=(232, 205, 140))
    im.save(p); return p

def static_gfx():
    os.makedirs(GFX, exist_ok=True)
    logo = Image.open(os.path.join(VEC, "Flags", "wwm logo.png")).convert("RGBA"); logo.thumbnail((980, 400))
    logo.save(os.path.join(GFX, "logo.png"))
    # PIP frame (white border + soft shadow) is drawn per meme in ffmpeg via pad; nothing static needed
    im = Image.new("RGBA", (900, 150), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([6, 6, 894, 144], outline=(255, 40, 40), width=9); im.save(os.path.join(GFX, "ring.png"))

# ───────────── render ─────────────
def seg_frames(s):
    if s["t"] == "clip": return max(1, round((s["b"] - s["a"]) / s.get("sp", 1) * FPS))
    if s["t"] in ("freeze", "card"): return round(s["dur"] * FPS)
    if s["t"] in ("meme", "ext"): return round((s["b"] - s["a"]) * FPS)

def zoom_chain(s, D):
    z0, z1 = s.get("z", (1.0, 1.0)); cx, cy = s.get("cx", 0.5), s.get("cy", 0.5)
    if z0 == 1.0 and z1 == 1.0: return []
    zt = s.get("zt", D); zs = s.get("zs", 0.0)
    u = f"min(max((t-{zs})/{zt},0),1)"
    # ease-out-cubic keyframe interpolation (fast start, soft landing)
    Z = f"({z0}+({z1}-{z0})*(1-pow(1-{u},3)))"
    return [f"scale=w='2*trunc({W}*{Z}/2)':h='2*trunc({H}*{Z}/2)':eval=frame:flags=bicubic",
            f"crop={W}:{H}:x='(iw-{W})*{cx}':y='(ih-{H})*{cy}'"]

def fx_chain(s, D):
    ch = []; fx = s.get("fx", [])
    if "shake" in fx or "hit" in fx:
        amp = 1.0 if "shake" in fx else 0.6
        ch += ["scale=2016:1134", f"crop={W}:{H}:x='48+{38*amp}*sin(t*67)*exp(-5*t)':y='27+{24*amp}*cos(t*53)*exp(-5*t)'"]
    if "bw" in fx: ch.append("hue=s=0,eq=contrast=1.15:brightness=0.03:gamma=1.22,vignette=PI/5")
    if "letterbox" in fx: ch.append("drawbox=x=0:y=0:w=iw:h=96:color=black:t=fill,drawbox=x=0:y=ih-96:w=iw:h=96:color=black:t=fill")
    if "flashin" in fx: ch.append("fade=t=in:st=0:d=0.22:color=white")
    if "flashout" in fx: ch.append(f"fade=t=out:st={max(0, D - 0.25):.3f}:d=0.25:color=white")
    if "fadein" in fx: ch.append("fade=t=in:st=0:d=0.45")
    if "fadein_fast" in fx: ch.append("fade=t=in:st=0:d=0.2")
    if "fadeout" in fx: ch.append(f"fade=t=out:st={max(0, D - 0.4):.3f}:d=0.4")
    return ch

def esc(p): return p.replace("\\", "/").replace(":", "\\:")

def build(i, s):
    out = os.path.join(SEG, f"{i:04d}.mp4")
    N = seg_frames(s); D = N / FPS
    args = ["ffmpeg", "-v", "error", "-y"]
    if s["t"] == "clip":
        sp = s.get("sp", 1)
        args += ["-ss", f"{s['a']:.3f}", "-t", f"{(s['b'] - s['a']) + 0.5:.3f}", "-i", SRC[s["src"]]]
        head = [f"setpts=(PTS-STARTPTS)/{sp}", f"fps={FPS}"]
    elif s["t"] == "freeze":
        still = os.path.join(GFX, f"still_{s['src']}_{s['a']:.2f}.png")
        if not os.path.exists(still):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s['a']:.3f}", "-i", SRC[s["src"]], "-frames:v", "1", still], check=True)
        args += ["-loop", "1", "-framerate", str(FPS), "-t", f"{D + 0.2:.3f}", "-i", still]
        head = ["setpts=PTS-STARTPTS"]
    elif s["t"] == "meme":
        args += ["-ss", f"{s['a']:.3f}", "-t", f"{D + 0.3:.3f}", "-i", os.path.join(MEMEDIR, s["file"])]
        head = [f"fps={FPS}", f"scale={W}:{H}:force_original_aspect_ratio=decrease", f"pad={W}:{H}:(ow-iw)/2:(oh-ih)/2",
                "setsar=1", "setpts=PTS-STARTPTS", "tpad=stop_mode=clone:stop_duration=2"]
    elif s["t"] == "ext":
        args += ["-ss", f"{s['a']:.3f}", "-t", f"{D + 0.3:.3f}", "-i", s["file"]]
        head = [f"fps={FPS}", "setpts=PTS-STARTPTS", "split=2[fg0][bg0];[bg0]scale=1920:-2,crop=1920:1080,gblur=sigma=28,eq=brightness=-0.18:saturation=0.8[bg1];"
                "[fg0]scale=-2:1080[fg1];[bg1][fg1]overlay=(W-w)/2:0,setsar=1,tpad=stop_mode=clone:stop_duration=2"]
    else:  # card
        args += ["-loop", "1", "-framerate", str(FPS), "-t", f"{D + 0.2:.3f}", "-i", card_png(s["text"], s.get("style", "card"))]
        head = ["setpts=PTS-STARTPTS"]
    chain = head + zoom_chain(s, D)
    if s["t"] in ("clip", "freeze"): chain.append(GRADES[s.get("g", "base")])
    chain += fx_chain(s, D)
    if s["t"] == "card": chain.append("fade=t=in:st=0:d=0.12")
    if s.get("ff"):
        s.setdefault("cap", []).append((0.0, D, f">> x{s['sp']}", "tag"))
    graph = [f"[0:v]{','.join(chain)}[v0]"]; last = "v0"; k = 1

    # block-opening transition (VEC ink / paper-tear mattes reveal from black; flashes/burns screen-blend on top)
    for tr in [f for f in s.get("fx", []) if f in TRANS]:
        fn, kind, spd = TRANS[tr]
        args += ["-i", os.path.join(VEC, fn)]
        if kind == "mask":
            graph.append(f"[{k}:v]setpts=(PTS-STARTPTS)/{spd},fps={FPS},scale={W}:{H},format=gray,tpad=stop_mode=clone:stop_duration={D + 1:.2f}[m{k}]")
            graph.append(f"color=black:s={W}x{H}:r={FPS}:d={D + 0.5:.2f}[bk{k}]")
            graph.append(f"[{last}][m{k}]alphamerge[am{k}]")
            graph.append(f"[bk{k}][am{k}]overlay=shortest=1:format=auto[v{k}]")
        else:
            graph.append(f"[{k}:v]setpts=(PTS-STARTPTS)/{spd},fps={FPS},scale={W}:{H},format=gbrp,tpad=stop_mode=add:stop_duration={D + 1:.2f}:color=black[m{k}]")
            graph.append(f"[{last}]format=gbrp[b{k}];[b{k}][m{k}]blend=all_mode=screen:shortest=1[v{k}]")
        last = f"v{k}"; k += 1

    # VEC overlays (chroma / luma keyed)
    for (t0, dur, name, x, y, w) in s.get("vec", []):
        fn, key, vs, vd = VECF[name]; dur = min(dur or vd, max(0.1, D - t0))
        args += ["-ss", f"{vs:.2f}", "-t", f"{dur + 0.2:.2f}", "-i", os.path.join(VEC, fn)]
        kf = "colorkey=0x22CC11:0.32:0.12" if key == "green" else "colorkey=0x000000:0.28:0.18"
        if key == "green": kf = "chromakey=0x2BD015:0.16:0.06,despill=type=green"
        graph.append(f"[{k}:v]fps={FPS},scale={w}:-2,format=rgba,{kf},setpts=PTS-STARTPTS+{t0:.3f}/TB[o{k}]")
        graph.append(f"[{last}][o{k}]overlay=x={x}:y={y}:eof_action=pass:format=auto[v{k}]")
        last = f"v{k}"; k += 1

    # PIP memes: pop-in with white frame, gameplay keeps running behind
    for (t0, name, off, dur, pos, _g, first) in s.get("pip", []):
        ma = MW.get(name, (0, 2.5))[0] + off
        args += ["-ss", f"{ma:.3f}", "-t", f"{dur + 0.2:.3f}", "-i", os.path.join(MEMEDIR, name)]
        pw = 600
        px, py = {"tr": (W - pw - 60, 90), "tl": (60, 120), "br": (W - pw - 60, 560), "bl": (60, 560), "c": ((W - pw) // 2, 300)}[pos]
        pop = "1" if not first else "min(1,0.55+0.45*(1-pow(1-min(t/0.18,1),3)))"
        graph.append(f"[{k}:v]fps={FPS},scale={pw - 16}:-2,pad=iw+16:ih+16:8:8:white,format=rgba,"
                     f"rotate=a=-0.03:c=none:ow=rotw(-0.03):oh=roth(-0.03),setpts=PTS-STARTPTS+{t0:.3f}/TB[o{k}]")
        graph.append(f"[{last}][o{k}]overlay=x={px}:y={py}:eof_action=pass:format=auto[v{k}]")
        last = f"v{k}"; k += 1

    for c in s.get("cap", []):
        t0, dur, txt, style = c[:4]; cin, cout = (c[4], c[5]) if len(c) > 5 else (False, False)
        p, x, y, (iw, ih), anim = text_png(txt, style)
        if style == "tag" and txt.startswith(">>"): x, y = W - iw - 40, 36
        if style == "hud": x = 40
        if style == "counter": x = W - iw - 30
        if style == "glow_side": x = 40
        args += ["-loop", "1", "-framerate", str(FPS), "-t", f"{D + 0.2:.3f}", "-i", p]
        t1 = min(t0 + dur, D); f = 0.12 if anim != "pop" else 0.16
        fo = "" if cout else f"fade=t=out:st={max(t0, t1 - 0.15):.3f}:d=0.15:alpha=1,"
        if anim == "pop":   # keyframed scale pop (0.6 -> 1.08 -> 1.0)
            sc = "1" if cin else f"if(lt(t-{t0:.3f},0.12),0.6+4.0*(t-{t0:.3f}),if(lt(t-{t0:.3f},0.22),1.08-0.8*(t-{t0:.3f}-0.12),1))"
            PW, PH = int(iw * 1.1) // 2 * 2 + 2, int(ih * 1.1) // 2 * 2 + 2
            graph.append(f"[{k}:v]format=rgba,{fo}"
                         f"scale=w='trunc({iw}*{sc}/2)*2':h='trunc({ih}*{sc}/2)*2':eval=frame,"
                         f"pad=w={PW}:h={PH}:x='(ow-iw)/2':y='(oh-ih)/2':color=0x00000000:eval=frame[c{k}]")
            graph.append(f"[{last}][c{k}]overlay=x={x - (PW - iw) // 2}:y={y - (PH - ih) // 2}:enable='between(t,{t0:.3f},{t1:.3f})'[v{k}]")
        else:
            dy = {"slam": -40, "rise": 22, "fade": 0, "slide": 0}[anim]; dx = -60 if anim == "slide" else 0
            if cin: dy = dx = 0
            fi = "" if cin else f"fade=t=in:st={t0:.3f}:d={f}:alpha=1,"
            fo2 = "" if cout else f"fade=t=out:st={max(t0, t1 - 0.12):.3f}:d=0.12:alpha=1,"
            graph.append(f"[{k}:v]format=rgba,{fi}{fo2}null[c{k}]")
            graph.append(f"[{last}][c{k}]overlay=x='{x}+({dx})*max(0,1-(t-{t0:.3f})/{f})':y='{y}+({dy})*max(0,1-(t-{t0:.3f})/{f})':"
                         f"enable='between(t,{t0:.3f},{t1:.3f})':eval=frame[v{k}]")
        last = f"v{k}"; k += 1
    graph.append(f"[{last}]format=yuv420p[out]")
    gfile = os.path.join(SEG, f"{i:04d}.graph.txt")
    open(gfile, "w", encoding="utf-8").write(";\n".join(graph))
    args += ["-/filter_complex", gfile, "-map", "[out]", "-frames:v", str(N), "-an",
             "-c:v", "h264_nvenc", "-preset", "p5", "-rc", "vbr", "-cq", "19", "-b:v", "0", "-maxrate", "40M",
             "-bufsize", "80M", "-profile:v", "high", "-g", "120", "-r", str(FPS), "-video_track_timescale", "60000", out]
    r = subprocess.run(args, capture_output=True, text=True)
    if r.returncode != 0:
        print(f"[{i}] FAILED\n{r.stderr[-2000:]}"); return None
    return N

def render(EDL, only=None, force=False, jobs=3):
    from concurrent.futures import ThreadPoolExecutor
    os.makedirs(SEG, exist_ok=True)
    if not os.path.exists(os.path.join(GFX, "logo.png")): static_gfx()
    tl, t, todo = [], 0.0, []
    for i, s in enumerate(EDL):
        N = seg_frames(s); out = os.path.join(SEG, f"{i:04d}.mp4")
        sig = hashlib.md5(json.dumps(s, sort_keys=True, default=str).encode()).hexdigest()
        stale = force or not os.path.exists(out) or not os.path.exists(out + ".sig") or open(out + ".sig").read() != sig
        if (not only or i in only) and stale: todo.append((i, s, sig))
        tl.append(dict(i=i, start=t, frames=N, **{k: v for k, v in s.items() if k != "cap"}))
        t += N / FPS
    def job(a):
        i, s, sig = a
        if build(i, json.loads(json.dumps(s))) is None: return i, False
        open(os.path.join(SEG, f"{i:04d}.mp4.sig"), "w").write(sig); return i, True
    fails = []
    with ThreadPoolExecutor(jobs) as ex:
        for n, (i, ok) in enumerate(ex.map(job, todo)):
            if not ok: fails.append(i)
            if n % 25 == 0: print(f"  rendered {n + 1}/{len(todo)}", flush=True)
    json.dump(tl, open(os.path.join(ROOT, "timeline.json"), "w"), indent=0, default=str)
    with open(os.path.join(SEG, "concat.txt"), "w") as f:
        for i in range(len(EDL)): f.write(f"file '{i:04d}.mp4'\n")
    print(f"TOTAL {t / 60:.2f} min, {len(EDL)} segments, failed: {fails}")
    return not fails
