"""EP2 YouTube Shorts (1080x1920, 60fps). Usage: python shorts.py [name ...]"""
import os, sys, json, wave, hashlib, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.abspath(__file__)); MEM = os.path.join(ROOT, "..", "..")
SRC = os.path.join(MEM, "project", "ep2_edit", "WWM_EP2_v2.mp4")
TL = json.load(open(os.path.join(MEM, "project", "ep2_edit", "timeline_v2.json")))
STEMS = os.environ.get("STEMS", "work/stems")  # set STEMS to the episode stems folder
EP1 = os.path.join(MEM, "shorts", "episode_1", "WWM_EP1_SHORT_02_FUNNY.mp4")
W, H, FPS, SR = 1080, 1920, 60, 48000
WORK = os.path.join(ROOT, "work"); os.makedirs(WORK, exist_ok=True)
F = "C:/Windows/Fonts/"; YEL = (255, 230, 0)
SFX = {"scratch": "43_Record_Scratch_Freeze", "whoosh": "18_YEET_Throw_Swoosh", "hit": "41_Dramatic_Shocked_Hit",
       "oof": "14_Roblox_Death_Oof", "awww": "44_Crowd_Disappointed_Awwww", "what": "06_Confused_Reverb_What",
       "boom": "36_Tactical_Explosion", "slap": "25_Crisp_Face_Slap", "tada": "45_Victory_Tadaaaaa", "bruh": "03_Bruh_Sound_Effect",
       "run": "07_Run_Dramatic_Drop", "damage": "02_Emotional_Damage_Auughhh", "xfiles": "37_Illuminati_X_Files_Whistle",
       "badum": "09_Ba_Dum_Tss_Punchline", "vine": "01_Vine_Boom", "trombone": "28_Sad_Trombone_Womp_Womp", "huh": "20_Confused_Cat_HUH"}
BLEEPS = [(3421.35, 3421.95), (3424.35, 3424.95), (3759.95, 3760.65)]
GR = {"none": "null", "base": "eq=contrast=1.07:saturation=1.05,unsharp=5:5:0.45",
      "dark": "eq=contrast=1.07:saturation=1.04:gamma=1.10,unsharp=5:5:0.45",
      "red": "huesaturation=saturation=-0.14:colors=r+m:strength=1,eq=contrast=1.08:gamma=1.05,unsharp=5:5:0.45",
      "boss": "huesaturation=saturation=-0.12:colors=r+m:strength=1,eq=contrast=1.12:gamma=1.04,vignette=PI/5,unsharp=5:5:0.45"}

def fnt(n, s): return ImageFont.truetype(F + n, s)
def textimg(text, size=96, stroke=8, box=False, maxw=980, fontn="impact.ttf", fill=(255, 255, 255)):
    key = hashlib.md5(f"{text}{size}{stroke}{box}{fontn}".encode()).hexdigest()[:10]; p = os.path.join(WORK, f"t_{key}.png")
    f = fnt(fontn, size); runs = []; hl = False
    for part in text.split("*"):
        if part: runs.append((part, hl))
        hl = not hl
    # word wrap into lines (keeps highlight runs)
    words = [(w, h) for r, h in runs for w in r.split(" ") if w]
    d0 = ImageDraw.Draw(Image.new("RGBA", (8, 8))); sp = d0.textlength(" ", font=f); lines, cur, cw = [], [], 0
    for w, h in words:
        ww = d0.textlength(w, font=f)
        if cur and cw + sp + ww > maxw - 2 * stroke - 40: lines.append(cur); cur, cw = [], 0
        cur.append((w, h)); cw += (sp if cw else 0) + ww
    lines.append(cur)
    asc, desc = f.getmetrics(); lh = asc + desc; pad = stroke + 22
    widths = [sum(d0.textlength(w, font=f) for w, _ in ln) + sp * (len(ln) - 1) for ln in lines]
    bw = int(max(widths)) + 2 * pad + (40 if box else 0); bh = lh * len(lines) + 2 * pad
    im = Image.new("RGBA", (bw, bh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if box: d.rounded_rectangle([0, 0, bw - 1, bh - 1], radius=26, fill=(0, 0, 0, 225))
    for li, ln in enumerate(lines):
        x = (bw - widths[li]) / 2; y = pad + li * lh
        for w, h in ln:
            d.text((x, y), w, font=f, fill=YEL if h else fill, stroke_width=stroke, stroke_fill=(0, 0, 0)); x += d0.textlength(w, font=f) + sp
    if not box and stroke:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 150), mask=im.split()[3]); sh = sh.filter(ImageFilter.GaussianBlur(7))
        b = Image.new("RGBA", im.size, (0, 0, 0, 0)); b.alpha_composite(sh, (4, 7)); b.alpha_composite(im); im = b
    im.save(p); return p, im.size

def endcard_png():
    p = os.path.join(WORK, "endtext.png")
    im = Image.new("RGBA", (W, 700), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    f1 = fnt("impact.ttf", 150); f2 = fnt("segoeuib.ttf", 44)
    for i, (s, c) in enumerate((("PART 2", YEL), ("COMING SOON", (255, 255, 255)))):
        w = d.textlength(s, font=f1); d.text(((W - w) / 2, 140 + i * 170), s, font=f1, fill=c, stroke_width=10, stroke_fill=(0, 0, 0))
    s = "(part 2 coming soon)"; w = d.textlength(s, font=f2); d.text(((W - w) / 2, 520), s, font=f2, fill=(230, 230, 230))
    im.save(p); return p

def bhalu_png():
    p = os.path.join(WORK, "bhalu.png")
    if not os.path.exists(p):
        raw = os.path.join(WORK, "bhalu_raw.png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "57.3", "-i", EP1, "-frames:v", "1", raw], check=True)
        b = Image.open(raw).convert("RGBA"); b = b.crop((0, int(b.height * .17), b.width, int(b.height * .70))); b.thumbnail((520, 520))
        fr = Image.new("RGBA", (b.width + 12, b.height + 12), YEL + (255,)); fr.alpha_composite(b, (6, 6))
        fr.rotate(-4, expand=True, resample=Image.BICUBIC).save(p)
    return p

def ring_png():
    p = os.path.join(WORK, "ring.png")
    im = Image.new("RGBA", (700, 150), (0, 0, 0, 0)); ImageDraw.Draw(im).ellipse([6, 6, 694, 144], outline=(255, 40, 40), width=10); im.save(p); return p

# ───────── segment helpers (times: source seconds; cap/sfx rel to segment start in OUTPUT seconds) ─────────
def C(a, b, **k): d = dict(t="clip", a=a, b=b); d.update(k); return d
def FZ(at, dur, **k): d = dict(t="freeze", a=at, dur=dur); d.update(k); return d
def MM(name, a, b, **k): d = dict(t="meme", file=name, a=a, b=b); d.update(k); return d
def END(dur=2.6, **k): d = dict(t="end", dur=dur); d.update(k); return d

def nframes(s):
    if s["t"] == "clip": return round((s["b"] - s["a"]) / s.get("sp", 1) * FPS)
    if s["t"] == "meme": return round((s["b"] - s["a"]) * FPS)
    return round(s["dur"] * FPS)

def vchain(s, D):
    mode = s.get("mode", "crop"); g = GR[s.get("g", "none")]; z0, z1 = s.get("z", (1.0, 1.0)); cx = s.get("cx", 0.5)
    zt = s.get("zt", D); zs = s.get("zs", 0.0)
    u = f"min(max((t-{zs})/{zt},0),1)"; Z = f"({z0}+({z1}-{z0})*(3*pow({u},2)-2*pow({u},3)))"
    if mode == "crop":   # full-bleed 9:16 from the 16:9 frame, following cx
        return [f"scale=w='2*trunc(1920*1.7778*{Z}/2)':h='2*trunc(1920*{Z}/2)':eval=frame:flags=bicubic",
                f"crop={W}:{H}:x='(iw-{W})*{cx}':y='(ih-{H})*0.5'", g]
    # wide: blurred fill + 4:3 window, keeps game subtitles readable
    return None

VEC = os.path.join(MEM, "VEC ASSETS")
TRS = {"flash": ("screen", os.path.join(VEC, "Transition", "1.mp4"), 0.96),
       "burn": ("screen", os.path.join(VEC, "Transition", "2.mp4"), 0.70),
       "burn2": ("screen", os.path.join(VEC, "Transition", "3.mp4"), 1.04),
       "ink": ("ink", os.path.join(VEC, "INK transition", "Ink Transition 1080p 01.mp4"), 0.0)}
BURN = json.load(open(os.path.join(ROOT, "burn_v2.json")))

def blurwins(v0, v1, sp, always=False):
    """regions of v2's burned captions inside v2 range [v0, v1] -> (x, y, w, h, enable|None) in 1920x1080 coords"""
    out = []
    for t0, t1, x, y, w, h, txt, style in BURN:
        if t1 < v0 or t0 > v1: continue
        x0, y0 = max(0, int(x) - 10), max(0, int(y) - 10); w0 = min(int(w) + 20, 1920 - x0); h0 = min(int(h) + 20, 1080 - y0)
        w0 -= w0 % 2; h0 -= h0 % 2
        if w0 < 8 or h0 < 8: continue
        en = None if always else f"between(t,{(t0 - v0) / sp - 0.05:.3f},{(t1 - v0) / sp + 0.05:.3f})"
        r0, r1 = (-1e3, 1e3) if always else ((t0 - v0) / sp, (t1 - v0) / sp)
        out.append((x0, y0, w0, h0, en, txt, style, r0, r1, y + h / 2))
    return out

def blur_graph(head, wins):
    g = [f"[0:v]{','.join(head)}[p0]"]
    for j, (x, y, w, h, en, *_r) in enumerate(wins):
        e = f":enable='{en}'" if en else ""
        g.append(f"[p{j}]split[pa{j}][pb{j}];[pb{j}]crop={w}:{h}:{x}:{y},gblur=sigma=30,eq=brightness=-0.08,format=yuva444p,geq=lum='lum(X,Y)':cb='cb(X,Y)':cr='cr(X,Y)':a='255*min(1\\,min(min(X\\,W-X)\\,min(Y\\,H-Y))/40)'[pc{j}];[pa{j}][pc{j}]overlay={x}:{y}{e}[p{j + 1}]")
    return g, f"p{len(wins)}"

def build_video(i, s, sdir, headline, gstart):
    out = os.path.join(sdir, f"{i:03d}.mp4"); N = nframes(s); D = N / FPS; args = ["ffmpeg", "-v", "error", "-y"]
    t = s["t"]
    if t == "clip":
        sp = s.get("sp", 1); args += ["-ss", f"{s['a']:.3f}", "-t", f"{(s['b'] - s['a']) + 0.4:.3f}", "-i", SRC]
        head = [f"setpts=(PTS-STARTPTS)/{sp}", f"fps={FPS}"]; wins = blurwins(s["a"], s["b"], sp)
    elif t in ("freeze", "end"):
        at = s["a"] if t == "freeze" else s["at"]
        still = os.path.join(WORK, f"v2still_{at:.3f}.png")
        if not os.path.exists(still): subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{at:.3f}", "-i", SRC, "-frames:v", "1", still], check=True)
        args += ["-loop", "1", "-framerate", str(FPS), "-t", f"{D + .3:.3f}", "-i", still]
        head = ["setpts=PTS-STARTPTS"]; wins = blurwins(at - 0.01, at + 0.01, 1, always=True)
    else:
        args += ["-ss", f"{s['a']:.3f}", "-t", f"{D + .3:.3f}", "-i", os.path.join(MEM, "indian memes", s["file"])]
        head = [f"fps={FPS}", "setpts=PTS-STARTPTS", "tpad=stop_mode=clone:stop_duration=2"]
    graph = []; k = 1
    if t == "meme":   # meme centred on a blurred copy of itself
        graph.append(f"[0:v]{','.join(head)},split[m1][m2];[m1]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},gblur=sigma=30,eq=brightness=-0.15[bg];"
                     f"[m2]scale={W}:-2[fg];[bg][fg]overlay=0:(H-h)/2-80[v0]")
    else:            # full-bleed 9:16 focused on the action
        if s.get("hidesubs"): wins = wins + [(300, 840, 1320, 80, None, "", "subs", -1e3, 1e3, 880)]
        bg, lab = blur_graph(head, wins); graph += bg
        ch = vchain(s, D)
        if t == "end": ch += ["gblur=sigma=18", "eq=brightness=-0.35"]
        graph.append(f"[{lab}]{','.join(ch)}[v0]")
    last = "v0"; fx = s.get("fx", []); post = []
    if "bw" in fx: post.append("hue=s=0,eq=contrast=1.15")
    if "shake" in fx: post += ["scale=1134:2016", f"crop={W}:{H}:x='27+24*sin(t*67)*exp(-3.5*t)':y='48+38*cos(t*53)*exp(-3.5*t)'"]
    if "flash" in fx: post.append("fade=t=in:st=0:d=0.2:color=white")
    if "flashout" in fx: post.append(f"fade=t=out:st={max(0, D - .25):.3f}:d=0.25:color=white")
    if post: graph.append(f"[{last}]{','.join(post)}[vp]"); last = "vp"
    # VEC transitions: screen-blended light/film-burn split across the cut, or an ink-matte reveal
    for side in ("tr_out", "tr_in"):
        if not s.get(side): continue
        kind, path, d = TRS[s[side]]; h = d / 2
        if kind == "ink":
            if side == "tr_out":
                graph.append(f"[{last}]fade=t=out:st={max(0, D - .18):.3f}:d=0.18[txo]"); last = "txo"; continue
            args += ["-i", path]
            graph.append(f"[{k}:v]fps={FPS},setpts=PTS/2.6,scale={W}:{H},format=gray,tpad=stop_mode=clone:stop_duration=30[mt{k}];"
                         f"[{last}]format=yuva420p[bb{k}];[bb{k}][mt{k}]alphamerge[am{k}];color=black:s={W}x{H}:r={FPS}[bk{k}];"
                         f"[bk{k}][am{k}]overlay=shortest=1[tx{k}]")
        else:
            args += ["-i", path]
            seg = (f"trim=0:{h:.3f},setpts=PTS-STARTPTS,tpad=start_duration={max(0, D - h):.3f}:color=black" if side == "tr_out"
                   else f"trim={h:.3f}:{d:.3f},setpts=PTS-STARTPTS")
            graph.append(f"[{k}:v]fps={FPS},scale=-2:{H},crop={W}:{H},{seg},tpad=stop_duration=30:color=black,format=gbrp[tv{k}];"
                         f"[{last}]format=gbrp[tm{k}];[tm{k}][tv{k}]blend=all_mode=screen:shortest=1,format=yuv420p[tx{k}]")
        last = f"tx{k}"; k += 1
    overlays = []; autos = []
    if t != "meme" and t != "end":
        z0, z1 = s.get("z", (1.0, 1.0)); Zm = (z0 + z1) / 2
        for (_x, _y, _w, _h, _en, txt, style, r0, r1, yc) in wins:
            if not txt or style in ("ov", "timer", "subs") or txt.startswith(">>"): continue
            oy = (yc - 540) * 1.7778 * Zm + 960
            if not 120 <= oy <= 1700: continue
            a0, a1 = max(0.0, r0), min(D, r1)
            if a1 - a0 > 0.05: autos.append((a0, a1 - a0, txt, f"auto:{style}:{int(oy)}"))
    if headline and t != "end" and gstart < 4.0: overlays.append((0.0, min(D, 4.0 - gstart), headline, "head"))
    for c in s.get("cap", []):
        if c[3] in ("sub", "big", "mid") and any(not (c[0] + c[1] <= a[0] or c[0] >= a[0] + a[1]) for a in autos): continue
        overlays.append(c)
    overlays += autos
    if t == "end": overlays.append((0.15, D, "__END__", "end"))
    for (t0, dur, txt, style) in overlays:
        if style.startswith("auto:"):
            _, bst, oy = style.split(":"); size = {"sub": 86, "slam_top": 112, "slam_mid": 132, "lower": 70, "tag": 50, "pink": 76}.get(bst, 86)
            p, (iw, ih) = textimg(txt, size, max(5, size // 11), maxw=1040); x, y, anim = (W - iw) // 2, int(oy) - ih // 2, 0
        elif style == "head":
            p, (iw, ih) = textimg(txt, 86, 8, maxw=1000); x, y, anim = (W - iw) // 2, 200, 0
            if any(a[3].split(":")[1] in ("slam_top", "tag") and int(a[3].split(":")[2]) < 700 for a in autos) or                any(c[3] == "big" for c in s.get("cap", [])): y = 640
        elif style == "end": p = endcard_png(); iw, ih = W, 700; x, y, anim = 0, 560, 30
        elif style == "big": p, (iw, ih) = textimg(txt, 120, 10, maxw=1040); x, y, anim = (W - iw) // 2, 380, -30
        elif style == "mid": p, (iw, ih) = textimg(txt, 140, 11, maxw=1040); x, y, anim = (W - iw) // 2, 760, -30
        elif style == "tag": p, (iw, ih) = textimg(txt, 54, 6, fontn="segoeuib.ttf"); x, y, anim = (W - iw) // 2, 470, 0
        elif style == "bhalu": p = bhalu_png(); iw, ih = Image.open(p).size; x, y, anim = (W - iw) // 2, 560, 0
        elif style == "ring": p = ring_png(); iw, ih = Image.open(p).size; x, y, anim = (W - iw) // 2, 10, 0
        else: p, (iw, ih) = textimg(txt, 82, 7, maxw=1020); x, y, anim = (W - iw) // 2, 1300 - ih // 2, 12
        args += ["-loop", "1", "-framerate", str(FPS), "-t", f"{D + .3:.3f}", "-i", p]; t1 = min(t0 + dur, D)
        fin = 0.12 if style != "head" else 0.01
        graph.append(f"[{k}:v]format=rgba,fade=t=in:st={t0:.3f}:d={fin}:alpha=1[c{k}]")
        graph.append(f"[{last}][c{k}]overlay=x={x}:y='{y}+({anim})*max(0,1-(t-{t0:.3f})/0.12)':enable='between(t,{t0:.3f},{t1:.3f})':eval=frame[o{k}]")
        last = f"o{k}"; k += 1
    graph.append(f"[{last}]format=yuv420p[out]")
    gf = out + ".graph.txt"; open(gf, "w", encoding="utf-8").write(";\n".join(graph))
    args += ["-/filter_complex", gf, "-map", "[out]", "-frames:v", str(N), "-an", "-c:v", "h264_nvenc", "-preset", "p5", "-rc", "vbr",
             "-cq", "18", "-b:v", "0", "-maxrate", "30M", "-bufsize", "60M", "-profile:v", "high", "-g", "120", "-r", str(FPS), out]
    r = subprocess.run(args, capture_output=True, text=True)
    if r.returncode: print(r.stderr[-1500:]); sys.exit(1)
    return N

# ───────── audio ─────────
def rd(p):
    w = wave.open(p); return np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(np.float32) / 32768
def dec(p, a=0.0, d=None):
    c = ["ffmpeg", "-v", "error", "-ss", str(a)] + (["-t", str(d)] if d else []) + ["-i", p, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]
    return np.frombuffer(subprocess.run(c, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
def ww(p, x):
    o = wave.open(p, "wb"); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); o.close()
def fd(x, ms=8):
    n = min(len(x) // 2, int(SR * ms / 1000))
    if n: r = np.linspace(0, 1, n, dtype=np.float32)[:, None]; x[:n] *= r; x[-n:] *= r[::-1]
    return x
_ST = {}
def stems():
    if not _ST:
        full = rd(os.path.join(STEMS, "full48k.wav")); v = rd(os.path.join(STEMS, "voice48k.wav")); n = min(len(full), len(v))
        _ST["v"], _ST["g"] = v[:n], full[:n] - v[:n]
    return _ST["v"], _ST["g"]

def build_audio(segs, starts, total, name):
    V, G = stems(); tot = int(total * SR) + SR
    tv, tg, tx = (np.zeros((tot, 2), np.float32) for _ in range(3))
    def put(dst, o, x):
        if o < 0: x = x[-o:]; o = 0
        e = min(len(dst), o + len(x)); dst[o:e] += x[:e - o]
    def take(src, a, n):
        i = int(round(a * SR)); x = src[max(0, i):i + n]
        return np.vstack([x, np.zeros((n - len(x), 2), np.float32)]) if len(x) < n else x.copy()
    for s, st in zip(segs, starts):
        o = int(round(st * SR)); n = int(round(nframes(s) / FPS * SR)); t = s["t"]
        gg = 10 ** (s.get("gg", 0) / 20)
        if t == "clip":
            sp = s.get("raw_sp", 1); a = s.get("aud", s.get("raw_a", s["a"]))
            if sp == 1:
                v = take(V, a, n) * (0 if s.get("mute_voice") else 1); g = take(G, a, n) * gg
                for b0, b1 in BLEEPS:
                    if b1 > a and b0 < a + n / SR:
                        i0 = int(max(0, b0 - a) * SR); i1 = int(min(n / SR, b1 - a) * SR); v[i0:i1] = 0; g[i0:i1] *= .15
                        tt = np.arange(i1 - i0) / SR; tone = (.22 * np.sin(2 * np.pi * 1000 * tt)).astype(np.float32); put(tx, o + i0, fd(np.stack([tone, tone], 1), 6))
                put(tv, o, fd(v)); put(tg, o, fd(g))
            elif sp < 1:
                m = int((s["raw_b"] - s["raw_a"]) * SR); seg = take(G, s["raw_a"], m); idx = np.linspace(0, m - 1, n)
                put(tg, o, fd(np.stack([np.interp(idx, np.arange(m), seg[:, c]) for c in (0, 1)], 1).astype(np.float32) * .7, 30))
        elif t == "freeze" and s.get("aud") is not None:
            put(tv, o, fd(take(V, s["aud"], n))); put(tg, o, fd(take(G, s["aud"], n)))
        elif t == "meme":
            put(tx, o, fd(dec(os.path.join(MEM, "indian memes", s["file"]), s["a"], s["b"] - s["a"])[:n] * 10 ** (-3 / 20), 15))
        for sx in s.get("sfx", []):
            rel, key, gdb = sx[:3]; x = dec(key[1:] if key.startswith("@") else os.path.join(MEM, "sfx", SFX[key] + ".mp3"))
            if len(sx) > 3:
                x = x[:int(sx[3] * SR)]; k = min(len(x), int(.3 * SR)); x[-k:] *= np.linspace(1, 0, k, dtype=np.float32)[:, None]
            put(tx, o + int(rel * SR), fd(x * 10 ** (gdb / 20), 5))
    base = os.path.join(WORK, name)
    for nm, arr in (("v", tv), ("g", tg), ("x", tx)): ww(f"{base}_{nm}.wav", arr)
    VC = ("highpass=f=80,equalizer=f=120:t=q:w=8:g=-12,equalizer=f=400:t=q:w=1:g=-2.5,equalizer=f=3500:t=q:w=1.2:g=3,"
          "highshelf=f=10000:g=1.5,afftdn=nr=8:nf=-42:tn=1,acompressor=threshold=-22dB:ratio=3:attack=10:release=120:makeup=3dB")
    gph = (f"[0:a]{VC},asplit=2[v][sc];[1:a][sc]sidechaincompress=threshold=0.025:ratio=4:attack=15:release=350[g];"
           f"[v][g][2:a]amix=inputs=3:normalize=0:weights='1 0.9 1',alimiter=limit=0.89:level=false[m]")
    pre = base + "_pre.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", base + "_v.wav", "-i", base + "_g.wav", "-i", base + "_x.wav",
                    "-filter_complex", gph, "-map", "[m]", "-c:a", "pcm_s24le", pre], check=True)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", pre, "-af", "loudnorm=I=-14:TP=-1:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    js = json.loads(r[r.rfind("{"):r.rfind("}") + 1])
    ln = (f"loudnorm=I=-14:TP=-1:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:"
          f"measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
    fin = base + "_master.wav"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", pre, "-af", ln, "-ar", "48000", "-c:a", "pcm_s24le", fin], check=True)
    return fin

BODY = [x for x in TL if x["i"] >= 13 and x["t"] == "clip"]
def vt(t):
    """raw source time -> (v2 output time, v2 speed) using the main-body clip that contains it"""
    for x in BODY:
        if x["a"] - 1e-6 <= t < x["b"]: return x["start"] + (t - x["a"]) / x.get("sp", 1), x.get("sp", 1)
    return None, None
def pieces(a, b):
    out = []
    for x in BODY:
        s0, e0 = max(a, x["a"]), min(b, x["b"])
        if e0 - s0 > 0.04: out.append((s0, e0, x))
    return sorted(out, key=lambda p: p[0])
def expand(segs):
    res = []
    for s in segs:
        if s["t"] == "clip":
            sp = s.get("sp", 1); aud0 = s.get("aud")
            for r0, r1, x in pieces(s["a"], s["b"]):
                vsp = x.get("sp", 1); va = x["start"] + (r0 - x["a"]) / vsp; vb = x["start"] + (r1 - x["a"]) / vsp
                d = {k: v for k, v in s.items() if k not in ("cap", "sfx", "tr")}
                if not res or res[-1].get("_src") is not s: d["tr"] = s.get("tr")
                d["_src"] = s
                d.update(a=va, b=vb, sp=sp / vsp, raw_a=r0, raw_b=r1, raw_sp=sp)
                if aud0 is not None: d["aud"] = aud0 + (r0 - s["a"])
                inside = lambda rel: r0 - 1e-6 <= s["a"] + rel * sp < r1
                d["cap"] = [((s["a"] + c[0] * sp - r0) / sp, *c[1:]) for c in s.get("cap", []) if inside(c[0])]
                d["sfx"] = [((s["a"] + c[0] * sp - r0) / sp, *c[1:]) for c in s.get("sfx", []) if inside(c[0])]
                res.append(d)
        elif s["t"] in ("freeze", "end"):
            d = dict(s); key = "a" if s["t"] == "freeze" else "at"; v, _ = vt(s[key] - 0.02)
            if v is None: print("unmapped", s); continue
            d[key] = v; res.append(d)
        else: res.append(s)
    return res

def make(name, title, headline, segs):
    segs = expand(segs)
    sdir = os.path.join(WORK, name); os.makedirs(sdir, exist_ok=True)
    for k2, s in enumerate(segs):
        if s.get("tr") and k2 > 0:
            s["tr_in"] = s["tr"]; segs[k2 - 1]["tr_out"] = s["tr"]
            kind, path, d = TRS[s["tr"]]
            if kind == "screen": s.setdefault("sfx", []).append((-d / 2, "@" + path, -9))
    starts, t = [], 0.0
    for i, s in enumerate(segs):
        starts.append(t); t += build_video(i, s, sdir, headline, t) / FPS
    with open(os.path.join(sdir, "concat.txt"), "w") as f:
        for i in range(len(segs)): f.write(f"file '{i:03d}.mp4'\n")
    vid = os.path.join(sdir, "video.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(sdir, "concat.txt"), "-c", "copy", vid], check=True)
    aud = build_audio(segs, starts, t, name)
    out = os.path.join(ROOT, f"{title}.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", aud, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
                    "-shortest", "-movflags", "+faststart", out], check=True)
    print(f"{title}: {t:.1f}s", flush=True)

if __name__ == "__main__":
    sys.modules.setdefault("shorts", sys.modules["__main__"])
    from shorts_list import SHORTS
    want = sys.argv[1:]
    for nm, (title, headline, segs) in SHORTS.items():
        if not want or nm in want: make(nm, title, headline, segs)
