"""Reels engine: talking-head recording -> finished 9:16 reel.

    python render.py [--edl edl] [--skip-shots] [--skip-audio] [--stills 1.0,9.8,...] [--plan]

Pipeline: shots (crop 9:16, eased punch-in zooms, grade, shake) -> concat + end-card freeze
          -> audio (voice clean-up, bleeps, SFX, ducked music, -14 LUFS)
          -> overlay layer drawn in Python (word-by-word captions, popup cards, flashes, CTA)
             piped straight into the final NVENC encode.
--stills renders composited PNGs at the given OUTPUT times for QC (no video encode).
"""
import os, sys, json, math, subprocess, importlib
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
arg = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
edl = importlib.import_module(arg("--edl", "edl"))
WORK = os.path.join(HERE, "work", arg("--edl", "edl")); os.makedirs(WORK, exist_ok=True)
W, H, FPS, OFPS = 1080, 1920, 60, 30
ENC = ["-c:v", "h264_nvenc", "-preset", "p5", "-rc", "vbr", "-cq", "16", "-b:v", "0"]

# ---------------- timeline ----------------
OFF, t = [], 0.0
for a, b in edl.RANGES: OFF.append((a, b, t)); t += b - a
BODY = t; END = getattr(edl, "END_HOLD", 0.0); TOTAL = BODY + END

def O(x):
    """source time (or ("end", s)) -> output time"""
    if isinstance(x, (tuple, list)): return BODY + x[1]
    for a, b, o in OFF:
        if a - 1e-6 <= x <= b + 1e-6: return o + (x - a)
    for a, b, o in OFF:
        if x < a: return o
    return BODY

def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode: raise RuntimeError(" ".join(map(str, cmd))[:600] + "\n" + r.stderr[-2500:])
    return r

# ---------------- shots ----------------
def geom(s, d):
    """crop to 9:16, denoise, upscale, eased punch-in zoom + decaying shake"""
    z0, z1 = s.get("z", (1.0, 1.0)); fx, fy = s.get("f", edl.FOCUS); sh = s.get("shake", 0)
    p = f"min(t/{d:.4f},1)"; e = f"({p}*{p}*(3-2*{p}))"; Z = f"({z0}+({z1}-{z0})*{e})"
    xs = f"+{sh}*sin(t*61)*exp(-t*5)" if sh else ""; ys = f"+{sh}*cos(t*47)*exp(-t*5)" if sh else ""
    return ",".join([
        f"crop={s.get('crop', edl.CROP)}", getattr(edl, "DENOISE", "hqdn3d=3:3:6:6"), f"scale={W}:{H}:flags=lanczos", f"fps={FPS}",
        f"scale=w='2*trunc({W}*{Z}/2+0.5)':h='2*trunc({H}*{Z}/2+0.5)':eval=frame:flags=bicubic",
        f"crop={W}:{H}:'max(0,min(iw-{W},(iw-{W})*{fx}{xs}))':'max(0,min(ih-{H},(ih-{H})*{fy}{ys}))'"])

SPLIT_Y = getattr(edl, "SPLIT_Y", 960)        # split layout: graphics panel above, face panel below this line
PIP = getattr(edl, "PIP", dict(x=664, y=1300, w=380, h=440, src_y=230, src_h=1180))   # face bubble (pip layout)

def make_bg():
    """GitHub-dark backdrop for the graphics panel: #0d1117, dot grid, soft accent glow."""
    path = os.path.join(WORK, "bg.png")
    if getattr(edl, "SPLIT_BG", None): return edl.SPLIT_BG
    im = Image.new("RGB", (W, H), (13, 17, 23)); d = ImageDraw.Draw(im)
    for y in range(20, H, 40):
        for x in range(20, W, 40): d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(33, 40, 52))
    glow = Image.new("RGB", (W, H), (0, 0, 0)); ImageDraw.Draw(glow).ellipse((90, -300, 990, 380), fill=tuple(c // 5 for c in edl.ACCENT))
    im = ImageChops.add(im, glow.filter(ImageFilter.GaussianBlur(150)))
    im.save(path); return path

def make_key():
    """soft oval mask where the virtual key light lifts the face"""
    path = os.path.join(WORK, "keylight.png")
    if not os.path.exists(path):
        x0, y0, x1, y1 = getattr(edl, "KEY_OVAL", (140, 330, 940, 1250))
        m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).ellipse((x0, y0, x1, y1), fill=255)
        m.filter(ImageFilter.GaussianBlur(170)).save(path)
    return path

def make_pipmask():
    path = os.path.join(WORK, "pipmask.png")
    m = Image.new("L", (PIP["w"], PIP["h"]), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, PIP["w"] - 1, PIP["h"] - 1), 36, fill=255)
    m.save(path); return path

SKIN = getattr(edl, "SKIN", (1.0, 0.74, 0.60))      # target skin ratios R : G : B (warm, natural)
def skin_balance(s, d):
    """auto white balance per shot: mean colour of the face box in 3 frames -> partial channel gains toward SKIN"""
    box = s.get("box", getattr(edl, "FACE_BOX", (0.38, 0.30, 0.62, 0.45))); acc = [0.0, 0.0, 0.0]
    for q in (0.2, 0.5, 0.8):
        png = os.path.join(WORK, f"wb_{s['a']:.2f}_{q}.png")
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s['a'] + d * q:.3f}", "-i", edl.SRC, "-frames:v", "1",
             "-vf", geom(s, d).replace(f"fps={FPS},", ""), "-update", "1", png])
        im = Image.open(png).convert("RGB"); w_, h_ = im.size
        px = im.crop((int(box[0] * w_), int(box[1] * h_), int(box[2] * w_), int(box[3] * h_))).resize((1, 1), Image.BOX).getpixel((0, 0))
        acc = [a + v / 3 for a, v in zip(acc, px)]; os.remove(png)
    lum = sum(acc) / 3; tl = sum(SKIN) / 3; st = s.get("wbs", getattr(edl, "WB_STRENGTH", 0.6))
    g = [max(0.75, min(1.3, ((t / tl) * lum / max(c, 1)) ** st)) for c, t in zip(acc, SKIN)]
    return f"colorchannelmixer=rr={g[0]:.3f}:gg={g[1]:.3f}:bb={g[2]:.3f}"

def render_shot(i):
    s = edl.SHOTS[i]; d = s["b"] - s["a"]; out = os.path.join(WORK, f"shot{i:02d}.mp4")
    wb = s.get("wb") or (skin_balance(s, d) if getattr(edl, "AUTO_WB", False) else "null")   # "wb" = manual override
    print(f"shot{i:02d} {wb}", flush=True)
    ins = ["-ss", f"{s['a']:.3f}", "-i", edl.SRC]; k = 0
    if s.get("fit", getattr(edl, "FIT", False)):   # 16:9 source shown whole, centred on a blurred 9:16 fill
        z0, z1 = s.get("z", (1.0, 1.0)); p = f"min(t/{d:.4f},1)"; Z = f"({z0}+({z1}-{z0})*({p}*{p}*(3-2*{p})))"
        fc = [f"[0:v]{getattr(edl, 'DENOISE', 'hqdn3d=1:1:2:2')},fps={FPS},{wb},split[fa][fb]",
              f"[fb]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=28:2,eq=brightness=-0.13:saturation=0.85[bgv]",
              f"[fa]scale=w='2*trunc({W}*{Z}/2)':h='2*trunc({W}*9/16*{Z}/2)':eval=frame:flags=lanczos,crop='min(iw,{W})':ih[fgv]",
              "[bgv][fgv]overlay=x='(W-w)/2':y='(H-h)/2'[g]"]
    else:
        fc = [f"[0:v]{geom(s, d)},{wb}[g]"]
    key = getattr(edl, "KEY", None)
    if key:     # virtual key light: lifted copy of the frame blended in through a soft face-shaped mask
        ins += ["-loop", "1", "-i", make_key()]; k += 1
        fc += [f"[g]split[ga][gb]", f"[gb]{key}[gl]", f"[{k}:v]format=gray,scale={W}:{H}[km]", "[gl][km]alphamerge[glm]",
               f"[ga][glm]overlay=shortest=1,{edl.LOOK}[v0]"]
    else:
        fc += [f"[g]{edl.LOOK}[v0]"]
    if s.get("split"):     # face in the bottom panel, the top panel is the backdrop for the cards
        ins += ["-loop", "1", "-i", make_bg()]; k += 1
        fc += [f"[v0]crop={W}:{H - SPLIT_Y}:0:{s.get('sy', getattr(edl, 'SPLIT_FACE_Y', 240))}[f]",
               f"[{k}:v]scale={W}:{H},format=yuv420p,fps={FPS}[bg]", f"[bg][f]overlay=0:{SPLIT_Y}:shortest=1,format=yuv420p[v]"]
    elif s.get("pip"):     # full-frame backdrop for big cards, face in a rounded bubble bottom-right
        ins += ["-loop", "1", "-i", make_bg(), "-loop", "1", "-i", make_pipmask()]; k += 2
        fc += [f"[v0]crop={W}:{PIP['src_h']}:0:{PIP['src_y']},scale={PIP['w']}:{PIP['h']}:force_original_aspect_ratio=increase,"
               f"crop={PIP['w']}:{PIP['h']},format=rgba[pf]", f"[{k}:v]format=gray[pm]", "[pf][pm]alphamerge[pfa]",
               f"[{k - 1}:v]scale={W}:{H},format=yuv420p,fps={FPS}[bg]", f"[bg][pfa]overlay={PIP['x']}:{PIP['y']}:shortest=1,format=yuv420p[v]"]
    else:
        fc += ["[v0]format=yuv420p[v]"]
    run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[v]", "-t", f"{d:.4f}",
         "-an", *ENC, "-r", str(FPS), out])
    return out

def build_video():
    with ThreadPoolExecutor(3) as ex: files = list(ex.map(render_shot, range(len(edl.SHOTS))))
    if END:
        last = os.path.join(WORK, "last.png")
        run(["ffmpeg", "-v", "error", "-y", "-sseof", "-0.05", "-i", files[-1], "-frames:v", "1", "-update", "1", last])
        endf = os.path.join(WORK, "endcard.mp4")
        run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", str(FPS), "-t", f"{END:.3f}", "-i", last,
             "-filter_complex", "[0:v]split[a][b];[b]gblur=sigma=22,eq=brightness=-0.16:saturation=0.8,format=rgba,"
             "fade=t=in:d=0.3:alpha=1[bb];[a][bb]overlay,format=yuv420p", *ENC, "-r", str(FPS), endf])
        files.append(endf)
    lst = os.path.join(WORK, "list.txt")
    open(lst, "w").write("".join(f"file '{f}'\n" for f in files))
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", os.path.join(WORK, "base.mp4")])

# ---------------- audio ----------------
def build_audio():
    ins, fl, mix = ["-i", edl.SRC], [], []
    n = 0
    def add(args):
        nonlocal n; ins.extend(args); n += 1; return n
    parts = []
    for i, (a, b) in enumerate(edl.RANGES):
        fl.append(f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,"
                  f"afade=t=out:st={b - a - 0.02:.3f}:d=0.02[r{i}]"); parts.append(f"[r{i}]")
    mute = "+".join(f"between(t,{O(a):.3f},{O(b):.3f})" for a, b in getattr(edl, "BLEEPS", [])) or "0"
    fl.append(f"{''.join(parts)}concat=n={len(parts)}:v=0:a=1,aformat=channel_layouts=stereo,"
              + getattr(edl, "VOICE_FX",        # source-voice chain; set VOICE_FX = "" when the VO was already processed
                        "highpass=f=85,afftdn=nf=-32,equalizer=f=220:t=q:w=1:g=-2,equalizer=f=3200:t=q:w=1.2:g=3,"
                        "acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=3,")
              + f"volume='if({mute},0,1)':eval=frame[voice]"); mix.append("[voice]")
    for j, (a, b) in enumerate(getattr(edl, "BLEEPS", [])):
        st = O(a); d = O(b) - st
        fl.append(f"sine=f=1000:d={d:.3f}:sample_rate=48000,volume=-14dB,aformat=channel_layouts=stereo,"
                  f"afade=t=in:d=0.01,afade=t=out:st={d - 0.01:.3f}:d=0.01,adelay={int(st * 1000)}:all=1[bl{j}]")
        mix.append(f"[bl{j}]")
    for j, (tt, f, g, dmax) in enumerate(edl.SFX):
        k = add(["-i", f]); st = O(tt)
        trim = f"atrim=0:{dmax},afade=t=out:st={max(dmax - 0.15, 0):.3f}:d=0.15," if dmax else ""
        fl.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,{trim}volume={g}dB,adelay={int(st * 1000)}:all=1[x{j}]")
        mix.append(f"[x{j}]")
    m = getattr(edl, "MUSIC", None)
    if m:
        parts = m.get("parts") or [(m.get("offset", 0.0), m.get("offset", 0.0) + TOTAL + 0.2)]
        lab = []
        for j, (pa, pb) in enumerate(parts):    # music bed can be stitched from several ranges of the track
            kk = add(["-ss", f"{pa:.3f}", "-t", f"{pb - pa:.3f}", "-i", m["file"]])
            fl.append(f"[{kk}:a]aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.005,"
                      f"afade=t=out:st={pb - pa - 0.008:.3f}:d=0.008[mp{j}]"); lab.append(f"[mp{j}]")
        fl.append(f"{''.join(lab)}concat=n={len(lab)}:v=0:a=1,atrim=0:{TOTAL + 0.2:.3f}[mcat]")
        fl.append(f"[mcat]aresample=48000,aformat=channel_layouts=stereo,"
                  f"volume='if(gte(t,{BODY:.3f}),{m['end']},{m['under']})':eval=frame,afade=t=in:d=0.3,"
                  f"afade=t=out:st={TOTAL - m['fout']:.3f}:d={m['fout']}[mus]"); mix.append("[mus]")
    fl.append(f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0:dropout_transition=0,apad,"
              f"atrim=0:{TOTAL:.4f},alimiter=limit=0.89:attack=3:release=60[mixed]")
    fc = os.path.join(WORK, "audio.txt"); open(fc, "w").write(";\n".join(fl))
    raw = os.path.join(WORK, "mix_raw.wav")
    run(["ffmpeg", "-v", "error", "-y", *ins, "-/filter_complex", fc, "-map", "[mixed]", "-ar", "48000", raw])
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.2:LRA=11:print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True)
    j = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])
    run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af",
         f"loudnorm=I=-14:TP=-1.2:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
         f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true",
         "-ar", "48000", os.path.join(WORK, "mix.wav")])

# ---------------- drawing helpers ----------------
FD = os.environ.get("FONT_DIR", r"C:\Windows\Fonts")   # needs seguibl, segoeuib, consolab, seguiemj
_fc = {}
def font(name, size):
    k = (name, size)
    if k not in _fc:
        f = {"black": "seguibl.ttf", "bold": "segoeuib.ttf", "mono": "consolab.ttf", "emoji": "seguiemj.ttf"}[name]
        _fc[k] = ImageFont.truetype(os.path.join(FD, f), size)
    return _fc[k]

def is_emo(c): return (ord(c) >= 0x2600 or 0x231A <= ord(c) <= 0x23FF) and not (0x2190 <= ord(c) <= 0x21FF)
def runs(text):
    out = []
    for c in text:
        if c == "\uFE0F":
            if out: out[-1][1] += c
            continue
        e = is_emo(c)
        if out and out[-1][0] == e: out[-1][1] += c
        else: out.append([e, c])
    return out

def rich_len(text, f):
    ef = font("emoji", int(f.size * 0.9))
    return sum((ImageDraw.Draw(Image.new("RGBA", (1, 1))).textlength(s, font=ef if e else f, embedded_color=e)) for e, s in runs(text))

def rich(dr, x, y, text, f, fill, stroke=0, sfill=(0, 0, 0)):
    """draw text with colour emoji; (x, y) = left baseline"""
    ef = font("emoji", int(f.size * 0.9))
    for e, s in runs(text):
        if e:
            dr.text((x, y), s, font=ef, embedded_color=True, anchor="ls")
            x += dr.textlength(s, font=ef, embedded_color=True)
        else:
            dr.text((x, y), s, font=f, fill=fill, anchor="ls", stroke_width=stroke, stroke_fill=sfill)
            x += dr.textlength(s, font=f)
    return x

def shadowed(img, blur=14, off=(0, 10), alpha=150, pad=40):
    """add a soft drop shadow around an RGBA image (returns bigger image, pad px each side)"""
    w, h = img.size; out = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    a = img.split()[3].point(lambda v: v * alpha // 255)
    sh = Image.new("RGBA", img.size, (0, 0, 0, 255)); sh.putalpha(a)
    out.alpha_composite(sh, (pad + off[0], pad + off[1])); out = out.filter(ImageFilter.GaussianBlur(blur))
    out.alpha_composite(img, (pad, pad)); return out

def panel(w, h, r=30, fill=(17, 19, 24, 238), border=(60, 64, 74, 255)):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), r, fill=fill, outline=border, width=3); return im, d

ACC = tuple(edl.ACCENT); YEL = (255, 222, 64); GRN = (74, 222, 128); GRY = (150, 156, 168)

def wrap(text, f, maxw):
    lines, cur = [], ""
    for w_ in text.split():
        t = (cur + " " + w_).strip()
        if cur and rich_len(t, f) > maxw: lines.append(cur); cur = w_
        else: cur = t
    return lines + [cur]

# ---------------- captions ----------------
WORDS = json.load(open(edl.WORDS, encoding="utf-8"))
CAPS = []
def _cap_start(c): return O(c[0]) if isinstance(c[0], float) else O(WORDS[c[0]][0])
for n, (i0, i1, text) in enumerate(edl.CAPS):
    toks = text.split()
    if isinstance(i0, float):     # timed caption (src seconds): words spread evenly over the span
        st, en_ = O(i0), O(i1)
        if n + 1 < len(edl.CAPS): en_ = min(en_ + 0.25, _cap_start(edl.CAPS[n + 1]))
        CAPS.append(dict(st=st, en=min(en_, BODY), toks=toks, wt=[st + (O(i1) - st) * k / len(toks) for k in range(len(toks))]))
        continue
    idx = list(range(i0, i1 + 1))
    st = O(WORDS[i0][0]); en_ = O(WORDS[i1][1]) + 0.35
    if n + 1 < len(edl.CAPS): en_ = min(en_, _cap_start(edl.CAPS[n + 1]))
    if len(toks) == len(idx): wt = [O(WORDS[i][0]) for i in idx]
    else: wt = [st + (O(WORDS[i1][1]) - st) * k / len(toks) for k in range(len(toks))]
    CAPS.append(dict(st=st, en=min(en_, BODY), toks=toks, wt=wt))

_capc = {}
def cap_img(c, active):
    key = (id(c), active)
    if key in _capc: return _capc[key]
    f = font("black", 84); sp = 22; pad = 30
    words = [(w.strip("*").upper(), w.startswith("*") or (k > 0 and c["toks"][k - 1].endswith("*") and not c["toks"][k - 1].startswith("*") and False))
             for k, w in enumerate(c["toks"])]
    # keyword spans: *a b* style
    kw, inkw = [], False
    for w in c["toks"]:
        core = w.strip(",.?!:;")
        s = core.startswith("*"); e = core.endswith("*") and len(core) > 1
        kw.append(inkw or s); inkw = (inkw or s) and not e
    ws = [w.replace("*", "").upper() for w in c["toks"]]
    lens = [rich_len(w, f) for w in ws]
    lines, cur, cw = [], [], 0
    for k, L in enumerate(lens):
        if cur and cw + sp + L > 900: lines.append(cur); cur, cw = [], 0
        cw += (sp if cur else 0) + L; cur.append(k)
    lines.append(cur)
    lh = 104; hgt = lh * len(lines) + 2 * pad
    im = Image.new("RGBA", (W, hgt), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for li, ln in enumerate(lines):
        tw = sum(lens[k] for k in ln) + sp * (len(ln) - 1); x = (W - tw) / 2; base = pad + li * lh + 82
        for k in ln:
            if k == active:
                d.rounded_rectangle((x - 12, base - 80, x + lens[k] + 12, base + 16), 18, fill=ACC + (255,))
            col = (255, 255, 255) if k == active else (YEL if kw[k] else (255, 255, 255))
            rich(d, x, base, ws[k], f, col, stroke=0 if k == active else 9)
            x += lens[k] + sp
    im = shadowed(im, blur=10, off=(0, 8), alpha=140, pad=30)
    _capc[key] = im; return im

# ---------------- cards ----------------
def ttl(c, k): return O(c[k]) - O(c["t0"])          # card-local time of an inner event

def card_state(c, lt):
    k = c["kind"]
    if k == "repo": return (lt >= ttl(c, "copied_at"),)
    if k == "terminal":
        a, b = ttl(c, "type_from"), ttl(c, "type_to")
        n = 0 if lt < a else len(c["text"]) if lt >= b else int(len(c["text"]) * (lt - a) / (b - a))
        return (n, lt >= ttl(c, "done_at"), int(lt * 2.5) % 2)
    if k == "folder":
        nf = sum(lt >= O(at) - O(c["t0"]) for _, at in c["files"])
        return (nf, bool(c.get("bubble")) and lt >= O(c["bubble"][1]) - O(c["t0"]))
    if k == "progress":
        full = ttl(c, "full"); return (min(100, int(100 * (lt / full) ** 0.8)) if full > 0 else 100,)
    if k == "chips": return (sum(lt >= O(at) - O(c["t0"]) for _, at in c["items"]),)
    if k == "badge2": return (lt >= ttl(c, "b_at"),)
    if k == "cta": return (sum(lt >= s for s in c["stages"]),)
    if k == "kinetic":      # animates every frame until the last letter has landed
        last = max(O(at) - O(c["t0"]) + len(t) * c.get("stagger", 0.04) for t, at, *_ in c["lines"]) + 0.25
        return (round(min(lt, last) * OFPS),)
    if k == "scroll":       # scroll a tall screenshot: s=(from, to) fraction of the scrollable height
        d = O(c["t1"]) - O(c["t0"]); a, b = c.get("s", (0.0, 1.0)); x = max(0.0, min(1.0, (lt - 0.3) / max(d - 0.6, 0.1)))
        e = x * x * (3 - 2 * x); return (round((a + (b - a) * e) * 400),)
    return (0,)

_imgc = {}
def load_img(path, width):
    k = (path, width)
    if k not in _imgc:
        im = Image.open(path).convert("RGBA"); _imgc[k] = im.resize((width, int(im.height * width / im.width)), Image.LANCZOS)
    return _imgc[k]

def rounded(im, r=26, border=(70, 74, 84, 255), bw=3):
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, fill=255)
    out = Image.new("RGBA", im.size, (0, 0, 0, 0)); out.paste(im, (0, 0), m)
    if bw: ImageDraw.Draw(out).rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, outline=border, width=bw)
    return out

def browser_bar(w, url):
    bar = Image.new("RGBA", (w, 64), (32, 33, 38, 255)); d = ImageDraw.Draw(bar)
    for i, col in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]): d.ellipse((22 + i * 32, 22, 42 + i * 32, 42), fill=col)
    d.rounded_rectangle((130, 12, w - 24, 52), 20, fill=(18, 19, 22))
    d.text((152, 33), url, font=font("bold", 26), fill=(200, 204, 212), anchor="lm")
    return bar

def draw_card(c, st):
    k = c["kind"]
    if k == "title":
        l1, l2 = c["lines"]
        s1, s2 = 64, 80     # shrink each line until it fits the frame width (band padding included)
        while s1 > 36 and rich_len(l1.upper(), font("black", s1)) > W - 90: s1 -= 2
        while s2 > 44 and rich_len(l2, font("black", s2)) > W - 110: s2 -= 2
        f1, f2 = font("black", s1), font("black", s2)
        im = Image.new("RGBA", (W, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        rich(d, (W - rich_len(l1.upper(), f1)) / 2, 80, l1.upper(), f1, (255, 255, 255), stroke=8)
        w2 = rich_len(l2, f2); x = (W - w2) / 2
        d.rounded_rectangle((x - 26, 112, x + w2 + 26, 218), 22, fill=ACC + (255,))
        rich(d, x, 198, l2, f2, (255, 255, 255))
        return shadowed(im)
    if k == "pill":
        f = font("black", 46); w = int(rich_len(c["text"], f)) + 70
        im, d = panel(w, 92, r=46, fill=(255, 255, 255, 250), border=(255, 255, 255, 255))
        rich(d, 35, 64, c["text"], f, (20, 20, 24)); return shadowed(im)
    if k == "repo":
        im, d = panel(920, 330)
        rich(d, 44, 76, "\U0001F4E6", font("black", 46), (255, 255, 255))
        d.text((112, 72), c["owner"] + " /", font=font("bold", 36), fill=GRY, anchor="ls")
        d.text((112, 140), c["name"], font=font("black", 64), fill=(88, 166, 255), anchor="ls")
        d.rounded_rectangle((722, 40, 876, 84), 22, outline=GRY, width=2)
        d.text((799, 63), "Public", font=font("bold", 28), fill=GRY, anchor="mm")
        for i, ln in enumerate(wrap(c["desc"], font("bold", 34), 830)[:2]):
            rich(d, 46, 200 + i * 44, ln, font("bold", 34), (210, 214, 222))
        d.rounded_rectangle((46, 250, 246, 306), 14, fill=(33, 38, 45), outline=(70, 76, 86), width=2)
        rich(d, 66, 290, "\u2B50 Star", font("bold", 32), (230, 230, 230))
        d.rounded_rectangle((640, 250, 876, 306), 14, fill=(35, 134, 54))
        d.text((758, 278), "<> Code \u25BE", font=font("black", 32), fill=(255, 255, 255), anchor="mm")
        if st[0]:
            d.rounded_rectangle((520, 186, 876, 240), 14, fill=GRN + (255,))
            d.text((698, 213), "\u2714 Copied!", font=font("black", 32), fill=(10, 30, 15), anchor="mm")
        return shadowed(im)
    if k == "terminal":
        n, done, blink = st; fm = font("mono", 36)
        im, d = panel(920, 420, fill=(12, 12, 14, 242))
        d.rounded_rectangle((0, 0, 919, 70), 30, fill=(32, 33, 38)); d.rectangle((0, 40, 919, 70), fill=(32, 33, 38))
        for i, col in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
            d.ellipse((30 + i * 40, 22, 56 + i * 40, 48), fill=col)
        d.text((460, 36), c["title"], font=font("bold", 30), fill=GRY, anchor="mm")
        txt = c["text"][:n]; per = 42
        lines = [txt[i:i + per] for i in range(0, len(txt), per)] or [""]
        y = 130
        for i, ln in enumerate(lines):
            d.text((40, y), ("> " if i == 0 else "  ") + ln, font=fm, fill=(240, 240, 240), anchor="ls"); y += 50
        if not done and blink:
            cx = 40 + d.textlength("  " + lines[-1], font=fm); d.rectangle((cx, y - 88, cx + 18, y - 52), fill=ACC)
        if done: rich(d, 40, min(y + 20, 396), c["done_text"], fm, GRN)
        return shadowed(im)
    if k == "folder":
        nf, bub = st; f = font("bold", 40)
        im, d = panel(920, 120 + 70 * len(c["files"]) + (100 if c.get("bubble") else 0))
        rich(d, 44, 82, "\U0001F4C2  " + c["name"], font("black", 50), (255, 255, 255))
        for i, (name, _) in enumerate(c["files"][:nf]):
            y = 128 + i * 70
            d.rounded_rectangle((36, y, 884, y + 58), 14, fill=(30, 33, 40))
            rich(d, 60, y + 43, name, f, (225, 228, 235))
        if bub:
            y = 140 + 70 * len(c["files"]); t = c["bubble"][0]; bw = rich_len(t, f) + 60
            d.rounded_rectangle((884 - bw, y, 884, y + 72), 34, fill=ACC + (255,))
            rich(d, 884 - bw + 30, y + 51, t, f, (255, 255, 255))
        return shadowed(im)
    if k == "progress":
        p = st[0]; im, d = panel(920, 220)
        if p < 100: rich(d, 44, 76, c["label"], font("black", 44), (255, 255, 255))
        else: rich(d, 44, 76, c["done_text"], font("black", 44), GRN)
        d.rounded_rectangle((44, 120, 876, 168), 24, fill=(36, 39, 46))
        if p > 2: d.rounded_rectangle((44, 120, 44 + int(832 * p / 100), 168), 24, fill=GRN if p == 100 else ACC)
        d.text((876, 76), f"{p}%", font=font("black", 40), fill=(255, 255, 255), anchor="rs")
        return shadowed(im)
    if k == "chips":
        f = font("black", 52); items = c["items"]; ws = [rich_len(t, f) + 64 for t, _ in items]
        tot = sum(ws) + 24 * (len(ws) - 1); im = Image.new("RGBA", (W, 130), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        x = (W - tot) / 2
        for i, (t, _) in enumerate(items):
            if i < st[0]:
                d.rounded_rectangle((x, 10, x + ws[i], 116), 53, fill=[ACC, (124, 58, 237), (14, 165, 233)][i % 3] + (255,))
                rich(d, x + 32, 84, t, f, (255, 255, 255))
            x += ws[i] + 24
        return shadowed(im)
    if k == "badge2":
        f = font("black", 56); im = Image.new("RGBA", (W, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        a, b = c["a"], c["b"]; wa = rich_len(a, f) + 64
        d.rounded_rectangle(((W - wa) / 2, 0, (W + wa) / 2, 108), 30, fill=(124, 58, 237, 255))
        rich(d, (W - wa) / 2 + 32, 76, a, f, (255, 255, 255))
        if st[0]:
            wb = rich_len(b, f) + 64
            d.rounded_rectangle(((W - wb) / 2, 136, (W + wb) / 2, 244), 30, fill=GRN + (255,))
            rich(d, (W - wb) / 2 + 32, 212, b, f, (10, 30, 15))
        return shadowed(im)
    if k == "emoji":
        im = Image.new("RGBA", (W, c["size"] + 140), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        ef = font("emoji", c["size"]); w = d.textlength(c["char"], font=ef, embedded_color=True)
        d.text(((W - w) / 2, c["size"] + 10), c["char"], font=ef, embedded_color=True, anchor="ls")
        if c.get("text"):
            d.text((W / 2 + w / 2, 70), c["text"], font=font("black", 70), fill=(255, 255, 255), anchor="ls", stroke_width=7, stroke_fill=(0, 0, 0))
        return shadowed(im, alpha=110)
    if k == "kinetic":
        # big title: letters slam in one by one (scale 1.9 -> 1, fade), RGB-split glitch as each line lands.
        # lines: [(text, src_time, size, colour), ...] stacked from the card top; stagger = s between letters
        lt = st[0] / OFPS; stg = c.get("stagger", 0.04); gap = c.get("gap", 0.08)
        hs = [int(sz * 1.02) for _, _, sz, _ in c["lines"]]
        im = Image.new("RGBA", (W, sum(hs) + int(gap * 1000) + 120), (0, 0, 0, 0))
        y = 40
        for (txt, at, sz, col), hh in zip(c["lines"], hs):
            f = font("black", sz); l0 = O(at) - O(c["t0"])
            ws = [rich_len(ch, f) for ch in txt]; x = (W - sum(ws)) / 2
            if 0 <= lt - l0 < 0.12:            # glitch: offset red / cyan ghosts of the whole line
                for dx, gc in ((-12, (255, 40, 60, 150)), (12, (40, 230, 255, 150))):
                    g = Image.new("RGBA", im.size, (0, 0, 0, 0)); plain = "".join(ch for ch in txt if not is_emo(ch) and ch != "️")
                    ImageDraw.Draw(g).text(((W - sum(ws)) / 2 + dx, y + sz * 0.86), plain, font=f, fill=gc, anchor="ls")
                    im.alpha_composite(g)
            for kx, (ch, w_) in enumerate(zip(txt, ws)):
                p = (lt - l0 - kx * stg) / 0.16
                if p > 0 and ch.strip():
                    p = min(1.0, p); e = 1 - (1 - p) ** 3; sc = 1.9 - 0.9 * e
                    gl = Image.new("RGBA", (int(w_ + 40), int(sz * 1.3)), (0, 0, 0, 0))
                    rich(ImageDraw.Draw(gl), 20, int(sz * 1.04), ch, f, col, stroke=max(6, sz // 18))
                    if sc != 1.0: gl = gl.resize((max(1, int(gl.width * sc)), max(1, int(gl.height * sc))), Image.BILINEAR)
                    if p < 1: a_ = gl.split()[3].point(lambda v: int(v * p)); gl.putalpha(a_)
                    cx, cy = x + w_ / 2, y + sz * 0.55
                    px_, py_ = int(cx - gl.width / 2), int(cy - gl.height / 2)
                    if px_ >= 0 and py_ >= 0 and px_ + gl.width <= im.width and py_ + gl.height <= im.height: im.alpha_composite(gl, (px_, py_))
                x += w_
            y += hh + int(gap * 1000) // len(c["lines"])
        return shadowed(im, blur=12, alpha=170)
    if k in ("image", "scroll"):
        w = c.get("width", 940); src = load_img(c["path"], w)
        if k == "scroll":
            vh = c.get("view_h", 900); top = int((src.height - vh) * st[0] / 400) if src.height > vh else 0
            src = src.crop((0, top, w, top + min(vh, src.height)))
        if c.get("url"):
            body = Image.new("RGBA", (w, src.height + 64)); body.paste(browser_bar(w, c["url"]), (0, 0)); body.paste(src, (0, 64)); src = body
        im = rounded(src)
        if c.get("label"):
            f = font("black", 46); lw = int(rich_len(c["label"], f)) + 60
            out = Image.new("RGBA", (max(w, lw), im.height + 70), (0, 0, 0, 0)); out.alpha_composite(im, ((out.width - w) // 2, 46))
            d = ImageDraw.Draw(out); x = (out.width - lw) // 2
            d.rounded_rectangle((x, 0, x + lw, 84), 42, fill=ACC + (255,)); rich(d, x + 30, 60, c["label"], f, (255, 255, 255)); im = out
        return shadowed(im, alpha=170)
    if k == "cta":
        n = st[0]; im = Image.new("RGBA", (W, 860), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        if n >= 1:
            f = font("black", 104); t = c.get("top", "COMMENT"); d.text((W / 2, 110), t, font=f, fill=(255, 255, 255), anchor="ms", stroke_width=8, stroke_fill=(0, 0, 0))
        if n >= 2:
            f = font("black", 250); t = "\u201c" + c.get("word", "KIT") + "\u201d"
            glow = Image.new("RGBA", im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
            gd.text((W / 2, 360), t, font=f, fill=ACC + (255,), anchor="ms")
            im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(28))); d = ImageDraw.Draw(im)
            d.text((W / 2, 360), t, font=f, fill=ACC, anchor="ms", stroke_width=10, stroke_fill=(255, 255, 255))
        if n >= 3:
            f = font("black", 58); t = c.get("line", "and I'll send it to ur DM \U0001F4E9")
            rich(d, (W - rich_len(t, f)) / 2, 480, t, f, (255, 255, 255), stroke=7)
        rows = c.get("rows", [])
        for i, t in enumerate(rows):
            if n >= 4 + i:
                f = font("black", 44); w = rich_len(t, f) + 70; y = 570 + i * 112
                d.rounded_rectangle(((W - w) / 2, y, (W + w) / 2, y + 88), 44, fill=(255, 255, 255, 240))
                rich(d, (W - w) / 2 + 35, y + 61, t, f, (20, 20, 24))
        return shadowed(im)
    raise ValueError(k)

_cardc = {}
def card_img(c, lt):
    st = card_state(c, lt); key = (id(c), st)
    if key not in _cardc: _cardc[key] = draw_card(c, st)
    return _cardc[key]

def back_out(x, s=1.9):
    x = max(0.0, min(1.0, x)) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2

def place(frame, img, cx, top, scale=1.0, alpha=1.0, dy=0):
    if scale != 1.0:
        img = img.resize((max(1, int(img.width * scale)), max(1, int(img.height * scale))), Image.BILINEAR)
    if alpha < 1.0:
        a = img.split()[3].point(lambda v: int(v * alpha)); img = img.copy(); img.putalpha(a)
    x = int(cx - img.width / 2); y = int(top + dy)
    # clip into the frame
    l, t_ = max(0, -x), max(0, -y); r, b = min(img.width, W - x), min(img.height, H - y)
    if r <= l or b <= t_: return
    frame.alpha_composite(img.crop((l, t_, r, b)), (x + l, y + t_))

SPLITS = [(O(s["a"]), O(s["b"])) for s in edl.SHOTS if s.get("split")]
PIPS = [(O(s["a"]), O(s["b"])) for s in edl.SHOTS if s.get("pip")]
def in_split(t): return any(a <= t < b for a, b in SPLITS)
def in_pip(t): return any(a <= t < b for a, b in PIPS)

def frame_at(t):
    fr = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    split = in_split(t)
    if split:   # accent seam between the panels
        ImageDraw.Draw(fr).rectangle((0, SPLIT_Y - 3, W, SPLIT_Y + 3), fill=ACC + (255,))
    pip = in_pip(t)
    if pip:     # accent ring around the face bubble
        ImageDraw.Draw(fr).rounded_rectangle((PIP["x"] - 4, PIP["y"] - 4, PIP["x"] + PIP["w"] + 3, PIP["y"] + PIP["h"] + 3), 40, outline=ACC + (255,), width=6)
    for c in edl.CARDS:
        t0, t1 = O(c["t0"]), min(O(c["t1"]), TOTAL)
        if not (t0 <= t < t1): continue
        lt = t - t0; img = card_img(c, lt)
        s0 = c.get("scale", 1.0)
        sc = 0.82 + 0.18 * back_out(lt / 0.28); al = min(1.0, lt / 0.12)
        if c["kind"] == "kinetic": sc, al = 1.0, 1.0          # animates its own letters
        if t1 - t < 0.15 and t1 < TOTAL - 0.01: q = (t1 - t) / 0.15; al *= q; sc *= 0.94 + 0.06 * q
        sc *= s0; dy = 18 * math.sin(lt * 6) if c.get("bob") else 0
        pad = 40  # shadowed() padding
        place(fr, img, W / 2, c["y"] - pad * sc - (img.height - 2 * pad) * (sc - s0) / 2, sc, al, dy)
    for c in CAPS:
        if c["st"] <= t < c["en"]:
            act = max(k for k, wt in enumerate(c["wt"]) if wt <= t + 1e-3) if t >= c["wt"][0] else 0
            img = cap_img(c, act); lt = t - c["st"]
            sc = 0.78 + 0.22 * back_out(lt / 0.16)
            cy = getattr(edl, "SPLIT_CAP_Y", SPLIT_Y) if split else getattr(edl, "PIP_CAP_Y", 1200) if pip else edl.CAP_Y
            place(fr, img, W / 2, cy - img.height / 2 * sc, sc)
    d = ImageDraw.Draw(fr)
    if getattr(edl, "TOP_BAR", False):
        d.rectangle((0, 0, int(W * t / TOTAL), 9), fill=ACC + (255,))
    for ft in getattr(edl, "FLASH", []):
        x = t - O(ft)
        if 0 <= x < 0.14:
            fl = Image.new("RGBA", (W, H), (255, 255, 255, int(200 * (1 - x / 0.14)))); fr.alpha_composite(fl)
    return fr

# ---------------- final ----------------
def build_final():
    base = os.path.join(WORK, "base.mp4"); mixw = os.path.join(WORK, "mix.wav")
    nfr = int(math.ceil(TOTAL * OFPS))
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-i", base,
                          "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-framerate", str(OFPS), "-i", "-",
                          "-i", mixw, "-filter_complex", "[0:v][1:v]overlay=0:0:eof_action=pass,format=yuv420p[v]",
                          "-map", "[v]", "-map", "2:a", "-t", f"{TOTAL:.4f}",
                          "-c:v", "h264_nvenc", "-preset", "p7", "-rc", "vbr", "-cq", "18", "-b:v", "0", "-maxrate", "25M",
                          "-bufsize", "50M", "-profile:v", "high", "-r", str(FPS),
                          "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", edl.OUT],
                         stdin=subprocess.PIPE, stderr=open(os.path.join(WORK, "final.log"), "w"))
    try:
        for i in range(nfr):
            p.stdin.write(frame_at(i / OFPS).tobytes())
            if i % 150 == 0: print(f"overlay {i}/{nfr}", flush=True)
        p.stdin.close()
    except BrokenPipeError: pass
    p.wait()
    if p.returncode: raise RuntimeError("final encode failed:\n" + open(os.path.join(WORK, "final.log")).read()[-2000:])
    print(f"done {TOTAL:.2f}s -> {edl.OUT}")

def stills(ts):
    base = os.path.join(WORK, "base.mp4")
    for t in ts:
        png = os.path.join(WORK, f"still_{t:05.2f}.png")
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", base, "-frames:v", "1", "-update", "1", png])
        im = Image.open(png).convert("RGBA"); im.alpha_composite(frame_at(t))
        im.convert("RGB").resize((540, 960)).save(png.replace(".png", ".jpg"), quality=88); os.remove(png)
        print(png.replace(".png", ".jpg"))

if __name__ == "__main__":
    print(f"body {BODY:.2f}s + end {END:.2f}s = {TOTAL:.2f}s")
    if "--plan" in sys.argv: sys.exit()
    if not os.path.exists(edl.WORDS): sys.exit("missing " + edl.WORDS)
    if "--skip-shots" not in sys.argv and "--stills" not in sys.argv: build_video(); print("video ok", flush=True)
    if "--stills" in sys.argv: stills([float(x) for x in arg("--stills").split(",")]); sys.exit()
    if "--skip-audio" not in sys.argv: build_audio(); print("audio ok", flush=True)
    build_final()
