"""EP3 YouTube Shorts renderer (1080x1920, 60 fps) built straight from the RAW recordings.

Each Short is a list of EP3 engine blocks (blk / S_meme / card), so it inherits the EP3 rules:
block edges snap out of speech, captions start on the voice, B&W beats last the whole line, silences > tight are cut,
bleeps come from work/bleeps_final.json. This file only re-frames everything for 9:16 and builds each Short's audio.

Usage: python shorts3.py [name ...]   (names from shorts_list3.py; no args = all)
"""
import os, sys, json, wave, hashlib, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); EP = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(EP, "edit")); sys.path.insert(0, HERE)
import engine
from engine import SRC, STEMS, MEMEDIR, VEC, MW, TRANS, VECF, GRADES, seg_frames, expand
from audio_maps import SFX, VSFX_F

W, H, FPS, SR = 1080, 1920, 60, 48000
WORK = os.path.join(HERE, "work"); os.makedirs(WORK, exist_ok=True)
OUT = HERE
F = "C:/Windows/Fonts/"; YEL = (255, 230, 0)
BLEEPS = json.load(open(os.path.join(EP, "work", "bleeps_final.json")))
MEMES = os.path.dirname(EP)

def fnt(n, s): return ImageFont.truetype(F + n, s)

# ───────────── text graphics for 9:16 ─────────────
VST = {   # style -> font, size, stroke, y (centre line), fill, glow, maxw
    "head":  ("impact.ttf", 104, 9, 300, (255, 255, 255), None, 1000),
    "sub":   ("impact.ttf", 96, 8, 1230, (255, 255, 255), None, 1000),
    "lsub":  ("seguisb.ttf", 62, 0, 1450, (255, 255, 255), None, 980),
    "glow":  ("seguibl.ttf", 104, 0, 800, (205, 170, 255), (140, 60, 255), 1000),
    "glow_low": ("seguibl.ttf", 92, 0, 980, (205, 170, 255), (140, 60, 255), 1000),
    "glow_side": ("seguibl.ttf", 92, 0, 1040, (205, 170, 255), (140, 60, 255), 1000),
    "hud":   ("segoeuib.ttf", 50, 0, 470, (240, 205, 130), None, 980),
    "tag":   ("segoeuib.ttf", 50, 0, 470, (255, 255, 255), None, 980),
    "big":   ("impact.ttf", 128, 10, 760, (255, 255, 255), None, 1020),
    "counter": ("impact.ttf", 70, 6, 380, (255, 230, 0), None, 900),
}
def runs_of(text):
    out, hl = [], False
    for part in text.split("*"):
        if part: out.append((part, hl))
        hl = not hl
    return out

def vtext(text, style):
    fn, size, stroke, yc, fill, glow, maxw = VST.get(style, VST["sub"])
    key = hashlib.md5(f"{text}|{style}|v3".encode()).hexdigest()[:12]; p = os.path.join(WORK, f"t_{key}.png")
    f = fnt(fn, size); d0 = ImageDraw.Draw(Image.new("RGBA", (8, 8))); sp = d0.textlength(" ", font=f)
    words = [(w, h) for r, h in runs_of(text) for w in r.split(" ") if w]
    lines, cur, cw = [], [], 0
    for w, h in words:
        ww = d0.textlength(w, font=f)
        if cur and cw + sp + ww > maxw - 2 * stroke - 40: lines.append(cur); cur, cw = [], 0
        cur.append((w, h)); cw += (sp if cw else 0) + ww
    lines.append(cur)
    asc, desc = f.getmetrics(); lh = asc + desc; pad = stroke + (60 if glow else 26)
    widths = [sum(d0.textlength(w, font=f) for w, _ in ln) + sp * (len(ln) - 1) for ln in lines]
    box = style in ("hud", "tag")
    bw = int(max(widths)) + 2 * pad + (40 if box else 0); bh = lh * len(lines) + 2 * pad
    im = Image.new("RGBA", (bw, bh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if box:
        d.rounded_rectangle([pad - 20, pad - 12, bw - pad + 20, bh - pad + 12], radius=14,
                            fill=(20, 10, 4, 215) if style == "hud" else (0, 0, 0, 215))
        if style == "hud": d.rounded_rectangle([pad - 20, pad - 12, bw - pad + 20, bh - pad + 12], radius=14, outline=(240, 205, 130, 255), width=3)
    for li, ln in enumerate(lines):
        x = (bw - widths[li]) / 2; y = pad + li * lh
        for w, h in ln:
            d.text((x, y), w, font=f, fill=YEL if h else fill, stroke_width=stroke, stroke_fill=(0, 0, 0)); x += d0.textlength(w, font=f) + sp
    if glow:
        g = Image.new("RGBA", im.size, (0, 0, 0, 0)); g.paste(glow + (255,), mask=im.split()[3]); base = Image.new("RGBA", im.size, (0, 0, 0, 0))
        for rad, k in ((22, 1), (9, 2)):
            gb = g.filter(ImageFilter.GaussianBlur(rad))
            for _ in range(k): base.alpha_composite(gb)
        base.alpha_composite(im); im = base
    elif not box:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 170), mask=im.split()[3]); sh = sh.filter(ImageFilter.GaussianBlur(7))
        b = Image.new("RGBA", im.size, (0, 0, 0, 0)); b.alpha_composite(sh, (4, 7)); b.alpha_composite(im); im = b
    if im.width > W - 20:
        s = (W - 20) / im.width; im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    im.save(p); return p, im.size, yc

def card_v(text, style):
    key = hashlib.md5((text + style + "v").encode()).hexdigest()[:10]; p = os.path.join(WORK, f"card_{key}.png")
    if os.path.exists(p): return p
    im = Image.new("RGB", (W, H), (0, 0, 0)); d = ImageDraw.Draw(im)
    if style == "card":
        f = fnt("seguisb.ttf", 96); lines = text.split("\n"); y = (H - len(lines) * 124) // 2
        for ln in lines:
            w = d.textlength(ln, font=f); d.text(((W - w) / 2, y), ln, font=f, fill=(255, 255, 255)); y += 124
    else:   # end card: logo + call to action
        logo = Image.open(os.path.join(VEC, "Flags", "wwm logo.png")).convert("RGBA"); logo.thumbnail((860, 360))
        im.paste(logo, ((W - logo.width) // 2, 520), logo)
        f1 = fnt("impact.ttf", 104); f2 = fnt("segoeuib.ttf", 48)
        for i, (s, c) in enumerate(text.split("\n")[:1] and [(t, YEL if i == 0 else (255, 255, 255)) for i, t in enumerate(text.split("\n"))]):
            w = d.textlength(s, font=f1); d.text(((W - w) / 2, 980 + i * 130), s, font=f1, fill=c, stroke_width=8, stroke_fill=(0, 0, 0))
        s = "(full episode on the channel)"; w = d.textlength(s, font=f2); d.text(((W - w) / 2, 1290), s, font=f2, fill=(220, 220, 220))
    im.save(p); return p

IMGS = {"img:bhalu": "bhalu.png", "logo": "logo.png"}

# ───────────── video ─────────────
def nframes(s): return seg_frames(s)

def vframe(s, D):
    """16:9 source -> full-bleed 9:16 with optional eased zoom, centred on (cx, cy)."""
    z0, z1 = s.get("z", (1.0, 1.0)); cx = s.get("vcx", s.get("cx", 0.5)); cy = s.get("cy", 0.5)
    if s.get("z") and not s.get("zt"): cx = s.get("vcx", 0.5)   # jump-cut punch-ins: keep centred
    zt = s.get("zt", D); zs = s.get("zs", 0.0)
    u = f"min(max((t-{zs})/{zt},0),1)"; Z = f"({z0}+({z1}-{z0})*(1-pow(1-{u},3)))"
    return [f"scale=w='2*trunc(3414*{Z}/2)':h='2*trunc(1920*{Z}/2)':eval=frame:flags=bicubic",
            f"crop={W}:{H}:x='(iw-{W})*{cx}':y='(ih-{H})*{cy}'"]

def build(i, s, sdir, head, gstart):
    out = os.path.join(sdir, f"{i:03d}.mp4"); N = nframes(s); D = N / FPS; t = s["t"]
    args = ["ffmpeg", "-v", "error", "-y"]; graph = []
    if t == "clip":
        sp = s.get("sp", 1)
        args += ["-ss", f"{s['a']:.3f}", "-t", f"{(s['b'] - s['a']) + 0.5:.3f}", "-i", SRC[s["src"]]]
        ch = [f"setpts=(PTS-STARTPTS)/{sp}", f"fps={FPS}"] + vframe(s, D) + [GRADES[s.get("g", "base")]]
        fx = s.get("fx", [])
        if "shake" in fx or "hit" in fx:
            amp = 1.0 if "shake" in fx else 0.6
            ch += ["scale=1134:2016", f"crop={W}:{H}:x='27+{24*amp}*sin(t*67)*exp(-5*t)':y='48+{38*amp}*cos(t*53)*exp(-5*t)'"]
        if "bw" in fx: ch.append("hue=s=0,eq=contrast=1.15:brightness=0.03:gamma=1.22,vignette=PI/5")
        if "flashin" in fx: ch.append("fade=t=in:st=0:d=0.22:color=white")
        if "fadeout" in fx: ch.append(f"fade=t=out:st={max(0, D - 0.4):.3f}:d=0.4")
        graph.append(f"[0:v]{','.join(ch)}[v0]")
    elif t == "meme":
        args += ["-ss", f"{s['a']:.3f}", "-t", f"{D + 0.3:.3f}", "-i", os.path.join(MEMEDIR, s["file"])]
        graph.append(f"[0:v]fps={FPS},setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration=2,split[m1][m2];"
                     f"[m1]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},gblur=sigma=30,eq=brightness=-0.18[bg];"
                     f"[m2]scale={W}:-2:force_original_aspect_ratio=decrease,scale='min(iw,{W})':-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2-60[v0]")
    else:   # card / end
        args += ["-loop", "1", "-framerate", str(FPS), "-t", f"{D + 0.3:.3f}", "-i", card_v(s["text"], s.get("style", "card"))]
        graph.append(f"[0:v]setpts=PTS-STARTPTS,fade=t=in:st=0:d=0.12[v0]")
    last = "v0"; k = 1
    for tr in [f for f in s.get("fx", []) if f in TRANS]:
        fn, kind, spd = TRANS[tr]; args += ["-i", os.path.join(VEC, fn)]
        if kind == "mask":
            graph.append(f"[{k}:v]setpts=(PTS-STARTPTS)/{spd},fps={FPS},scale={W}:{H},format=gray,tpad=stop_mode=clone:stop_duration={D + 1:.2f}[m{k}];"
                         f"color=black:s={W}x{H}:r={FPS}:d={D + 0.5:.2f}[bk{k}];[{last}][m{k}]alphamerge[am{k}];[bk{k}][am{k}]overlay=shortest=1[v{k}]")
        else:
            graph.append(f"[{k}:v]setpts=(PTS-STARTPTS)/{spd},fps={FPS},scale=-2:{H},crop={W}:{H},format=gbrp,tpad=stop_mode=add:stop_duration={D + 1:.2f}:color=black[m{k}];"
                         f"[{last}]format=gbrp[b{k}];[b{k}][m{k}]blend=all_mode=screen:shortest=1[v{k}]")
        last = f"v{k}"; k += 1
    for (t0, dur, name, x, y, w) in s.get("vec", []):
        fn, key, vs, vd = VECF[name]; dur = min(dur or vd, max(0.1, D - t0))
        args += ["-ss", f"{vs:.2f}", "-t", f"{dur + 0.2:.2f}", "-i", os.path.join(VEC, fn)]
        kf = "chromakey=0x2BD015:0.16:0.06,despill=type=green" if key == "green" else "colorkey=0x000000:0.28:0.18"
        graph.append(f"[{k}:v]fps={FPS},scale={w}:-2,format=rgba,{kf},setpts=PTS-STARTPTS+{t0:.3f}/TB[o{k}];"
                     f"[{last}][o{k}]overlay=x={x}:y={y}:eof_action=pass:format=auto[v{k}]")
        last = f"v{k}"; k += 1
    for (t0, name, off, dur, pos, _g, first) in s.get("pip", []):
        ma = MW.get(name, (0, 2.5))[0] + off
        args += ["-ss", f"{ma:.3f}", "-t", f"{dur + 0.2:.3f}", "-i", os.path.join(MEMEDIR, name)]
        pw = 760; py = 560 if pos in ("tr", "tl", "c") else 300
        graph.append(f"[{k}:v]fps={FPS},scale={pw - 20}:-2,pad=iw+20:ih+20:10:10:white,format=rgba,"
                     f"rotate=a=-0.03:c=none:ow=rotw(-0.03):oh=roth(-0.03),setpts=PTS-STARTPTS+{t0:.3f}/TB[o{k}];"
                     f"[{last}][o{k}]overlay=x=(W-w)/2:y={py}:eof_action=pass:format=auto[v{k}]")
        last = f"v{k}"; k += 1
    caps = list(s.get("cap", []))
    if head and t not in ("card",) and gstart < 3.6:
        caps.append((0.0, min(D, 3.6 - gstart), head, "head", gstart > 0, gstart + D < 3.6))
    for c in caps:
        t0, dur, txt, style = c[:4]; cin, cout = (c[4], c[5]) if len(c) > 5 else (False, False)
        if style in ("hud",) and t == "clip" and s.get("nohud"): continue
        if style in IMGS:
            p = os.path.join(engine.GFX, IMGS[style]); im = Image.open(p)
            if style == "img:bhalu":
                im = im.convert("RGBA"); im.thumbnail((900, 900)); p = os.path.join(WORK, "bhalu_v.png"); im.save(p)
            elif style == "logo":
                im = im.convert("RGBA"); im.thumbnail((900, 400)); p = os.path.join(WORK, "logo_v.png"); im.save(p)
            iw, ih = im.size; x, y = (W - iw) // 2, 520 if style == "img:bhalu" else 600; anim = "pop"
        else:
            p, (iw, ih), yc = vtext(txt, style); x, y = (W - iw) // 2, yc - ih // 2
            anim = "pop" if style.startswith("glow") or style in ("big", "counter") else ("none" if style == "head" else "rise")
        args += ["-loop", "1", "-framerate", str(FPS), "-t", f"{D + 0.3:.3f}", "-i", p]; t1 = min(t0 + dur, D)
        fo = "" if cout else f"fade=t=out:st={max(t0, t1 - 0.12):.3f}:d=0.12:alpha=1,"
        if anim == "pop":
            sc = "1" if cin else f"if(lt(t-{t0:.3f},0.12),0.6+4.0*(t-{t0:.3f}),if(lt(t-{t0:.3f},0.22),1.08-0.8*(t-{t0:.3f}-0.12),1))"
            PW, PH = int(iw * 1.1) // 2 * 2 + 2, int(ih * 1.1) // 2 * 2 + 2
            graph.append(f"[{k}:v]format=rgba,{fo}scale=w='trunc({iw}*{sc}/2)*2':h='trunc({ih}*{sc}/2)*2':eval=frame,"
                         f"pad=w={PW}:h={PH}:x='(ow-iw)/2':y='(oh-ih)/2':color=0x00000000:eval=frame[c{k}]")
            graph.append(f"[{last}][c{k}]overlay=x={x - (PW - iw) // 2}:y={y - (PH - ih) // 2}:enable='between(t,{t0:.3f},{t1:.3f})'[v{k}]")
        else:
            dy = 0 if (cin or anim == "none") else 22; fi = "" if (cin or anim == "none") else f"fade=t=in:st={t0:.3f}:d=0.12:alpha=1,"
            graph.append(f"[{k}:v]format=rgba,{fi}{fo}null[c{k}]")
            graph.append(f"[{last}][c{k}]overlay=x={x}:y='{y}+({dy})*max(0,1-(t-{t0:.3f})/0.12)':enable='between(t,{t0:.3f},{t1:.3f})':eval=frame[v{k}]")
        last = f"v{k}"; k += 1
    graph.append(f"[{last}]format=yuv420p[out]")
    gf = out + ".graph.txt"; open(gf, "w", encoding="utf-8").write(";\n".join(graph))
    args += ["-/filter_complex", gf, "-map", "[out]", "-frames:v", str(N), "-an", "-c:v", "h264_nvenc", "-preset", "p5", "-rc", "vbr",
             "-cq", "18", "-b:v", "0", "-maxrate", "30M", "-bufsize", "60M", "-profile:v", "high", "-g", "120", "-r", str(FPS),
             "-video_track_timescale", "60000", out]
    r = subprocess.run(args, capture_output=True, text=True)
    if r.returncode: print(f"[{i}] FAILED\n" + r.stderr[-1800:]); return None
    return N

# ───────────── audio ─────────────
def rd(p):
    w = wave.open(p); return np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(np.float32) / 32768
_dec = {}
def dec(p, a=0.0, d=None):
    key = (p, a, d)
    if key not in _dec:
        c = ["ffmpeg", "-v", "error", "-ss", str(a)] + (["-t", str(d)] if d else []) + ["-i", p, "-vn", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]
        _dec[key] = np.frombuffer(subprocess.run(c, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
    return _dec[key].copy()
def ww(p, x):
    o = wave.open(p, "wb"); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); o.close()
def fd(x, ms=8):
    n = min(len(x) // 2, int(SR * ms / 1000))
    if n: r = np.linspace(0, 1, n, dtype=np.float32)[:, None]; x[:n] *= r; x[-n:] *= r[::-1]
    return x
def sfxp(key): return os.path.join(MEMES, "sfx", SFX[key] + ".mp3") if key in SFX else os.path.join(VEC, "sound effect", VSFX_F[key])
TRS_SFX = {"ink": ("woosh", -14), "ink3": ("woosh", -14), "ink5": ("woosh", -14), "tear": ("trans", -12), "tear2": ("trans", -12),
           "flash": ("flashsnd", -14), "flash2": ("flashsnd", -14), "burn": ("whoosh", -15)}
_ST = {}
def stem(src):
    if src not in _ST:
        full = rd(os.path.join(STEMS[src], "full48k.wav")); v = rd(os.path.join(STEMS[src], "voice48k.wav")); n = min(len(full), len(v))
        _ST[src] = (v[:n], full[:n] - v[:n]); del full
    return _ST[src]

def build_audio(segs, starts, total, name):
    tot = int(total * SR) + SR; tv, tg, tx, tm = (np.zeros((tot, 2), np.float32) for _ in range(4))
    def put(dst, o, x):
        if o < 0: x = x[-o:]; o = 0
        e = min(len(dst), o + len(x));
        if e > o: dst[o:e] += x[:e - o]
    def take(src, a, n):
        i = int(round(a * SR)); x = src[max(0, i):i + n]
        return np.vstack([x, np.zeros((n - len(x), 2), np.float32)]) if len(x) < n else x.copy()
    for s, st in zip(segs, starts):
        o = int(round(st * SR)); n = int(round(nframes(s) / FPS * SR)); t = s["t"]
        if t == "clip":
            V, G = stem(s["src"]); sp = s.get("sp", 1); a = s["a"]
            if sp == 1:
                v = take(V, a, n); g = take(G, a, n)
                for b0, b1 in BLEEPS[s["src"]]:
                    if b1 > a and b0 < a + n / SR:
                        i0 = int(max(0, b0 - a) * SR); i1 = int(min(n / SR, b1 - a) * SR); v[i0:i1] = 0; g[i0:i1] *= .2
                        tt = np.arange(i1 - i0) / SR; tone = (.2 * np.sin(2 * np.pi * 1000 * tt)).astype(np.float32); put(tx, o + i0, fd(np.stack([tone, tone], 1), 6))
                put(tv, o, fd(v)); put(tg, o, fd(g))
            else:
                m = int(round((s["b"] - a) * SR)); seg = take(G, a, m); idx = np.linspace(0, m - 1, n)
                put(tg, o, fd(np.stack([np.interp(idx, np.arange(m), seg[:, c]) for c in (0, 1)], 1).astype(np.float32) * 10 ** (-10 / 20), 30))
        elif t == "meme":
            put(tm, o, fd(dec(os.path.join(MEMEDIR, s["file"]), s["a"], s["b"] - s["a"])[:n] * 10 ** (s.get("mg", -3) / 20), 15))
        for tr in s.get("fx", []):
            if tr in TRS_SFX: kk, gdb = TRS_SFX[tr]; put(tx, o, fd(dec(sfxp(kk))[:int(1.5 * SR)] * 10 ** (gdb / 20), 5))
        for (rel, nm, off, dur, pos, gdb, first) in s.get("pip", []):
            a0 = MW.get(nm, (0, 2.5))[0] + off
            put(tm, o + int(rel * SR), fd(dec(os.path.join(MEMEDIR, nm), round(a0, 3), round(dur, 3))[:int(dur * SR)] * 10 ** (gdb / 20), 15))
            if first: put(tx, o + int(rel * SR), fd(dec(sfxp("pop"))[:SR] * 10 ** (-16 / 20), 5))
        for sx in s.get("sfx", []):
            rel, key, gdb = sx[:3]; x = dec(sfxp(key))
            if len(sx) > 3:
                x = x[:int(sx[3] * SR)]; kk = min(len(x), int(.35 * SR))
                if kk: x[-kk:] *= np.linspace(1, 0, kk, dtype=np.float32)[:, None]
            put(tx, o + int(rel * SR), fd(x * 10 ** (gdb / 20), 5))
    base = os.path.join(WORK, name)
    for nm, arr in (("v", tv), ("g", tg), ("x", tx), ("m", tm)): ww(f"{base}_{nm}.wav", arr)
    VC = ("highpass=f=80,equalizer=f=120:t=q:w=8:g=-10,equalizer=f=400:t=q:w=1:g=-2.5,equalizer=f=3500:t=q:w=1.2:g=3,"
          "highshelf=f=10000:g=1.5,afftdn=nr=8:nf=-42:tn=1,acompressor=threshold=-22dB:ratio=3:attack=10:release=120:makeup=3dB")
    gph = (f"[0:a]{VC},asplit=2[v][vsc];[3:a]asplit=2[m][msc];[vsc][msc]amix=inputs=2:normalize=0[sc];"
           f"[1:a][sc]sidechaincompress=threshold=0.025:ratio=4:attack=15:release=350[g];"
           f"[v][g][2:a][m]amix=inputs=4:normalize=0:weights='1 0.85 1 1',alimiter=limit=0.89:level=false[mx]")
    pre = base + "_pre.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", base + "_v.wav", "-i", base + "_g.wav", "-i", base + "_x.wav", "-i", base + "_m.wav",
                    "-filter_complex", gph, "-map", "[mx]", "-c:a", "pcm_s24le", pre], check=True)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", pre, "-af", "loudnorm=I=-14:TP=-1:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    js = json.loads(r[r.rfind("{"):r.rfind("}") + 1])
    ln = (f"loudnorm=I=-14:TP=-1:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:"
          f"measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
    fin = base + "_master.wav"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", pre, "-af", ln, "-ar", "48000", "-c:a", "pcm_s24le", fin], check=True)
    return fin

def make(name, title, head, blocks):
    segs = expand(blocks)
    segs.append(dict(t="card", text="WATCH THE\nFULL EPISODE", dur=2.0, style="end", fx=["ink"], sfx=[(0.0, "riser", -14, 1.6)]))
    sdir = os.path.join(WORK, name); os.makedirs(sdir, exist_ok=True)
    starts, tcur = [], 0.0
    for i, s in enumerate(segs):
        starts.append(tcur); N = build(i, s, sdir, head, tcur)
        if N is None: sys.exit(1)
        tcur += N / FPS
    with open(os.path.join(sdir, "concat.txt"), "w") as f:
        for i in range(len(segs)): f.write(f"file '{i:03d}.mp4'\n")
    vid = os.path.join(sdir, "video.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(sdir, "concat.txt"), "-c", "copy", vid], check=True)
    aud = build_audio(segs, starts, tcur, name)
    out = os.path.join(OUT, f"{title}.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", aud, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
                    "-shortest", "-movflags", "+faststart", out], check=True)
    json.dump([dict(i=i, start=st, **{k: v for k, v in s.items() if k != "cap"}) for i, (s, st) in enumerate(zip(segs, starts))],
              open(os.path.join(sdir, "timeline.json"), "w"), default=str, indent=0)
    print(f"{title}: {tcur:.1f}s, {len(segs)} segments", flush=True)
    return tcur

if __name__ == "__main__":
    from shorts_list3 import SHORTS
    want = [a for a in sys.argv[1:] if not a.startswith("-")]
    for nm, (title, head, blocks) in SHORTS.items():
        if not want or nm in want: make(nm, title, head, blocks)
