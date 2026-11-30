"""Render EP2 video segments from edl.py (video only), then concat. Usage: python render.py [seg_indices...] [--force]"""
import os, sys, json, math, subprocess, hashlib
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
VER = os.environ.get('EP2VER', 'v2')
if VER == 'v2':
    from edl2 import EDL
else:
    from edl import EDL

ROOT = os.path.dirname(os.path.abspath(__file__))
MEMES = os.path.join(ROOT, "..", "..")
SRC = os.path.join(ROOT, "..", "2026-11-28 14-05-59.mkv")
MEMEDIR = os.path.join(MEMES, "indian memes")
EP1_SHORT = os.path.join(MEMES, "shorts", "episode_1", "WWM_EP1_SHORT_02_FUNNY.mp4")
GFX = os.path.join(ROOT, "graphics"); SEG = os.path.join(ROOT, "segments" if VER != "v2" else "segments_v2")
FPS = 60; W, H = 1920, 1080
F = "C:/Windows/Fonts/"
YEL = (255, 230, 0)

def font(name, size): return ImageFont.truetype(F + name, size)

# ───────────── grades ─────────────
SH = "unsharp=5:5:0.35"
GRADES = {
    "none": "null",
    "base": f"eq=contrast=1.07:saturation=1.04,{SH}",
    "warm": f"eq=contrast=1.07:saturation=1.05,colorbalance=rm=0.03:bm=-0.03:rh=0.02:bh=-0.02,{SH}",
    "gold": f"eq=contrast=1.06:saturation=1.05,colorbalance=rm=0.04:bm=-0.04:rh=0.02:bh=-0.03,curves=all='0/0 0.85/0.82 1/0.95',{SH}",
    "dark": f"eq=contrast=1.07:saturation=1.04:gamma=1.10,{SH}",
    "red": f"huesaturation=saturation=-0.15:colors=r+m:strength=1,eq=contrast=1.06:gamma=1.06,curves=r='0/0 0.85/0.80 1/0.92',{SH}",
    "ghost": f"eq=contrast=1.05:saturation=0.88:gamma=1.06,colorbalance=bm=0.03:bs=0.03,{SH}",
    "boss": f"huesaturation=saturation=-0.12:colors=r+m:strength=1,eq=contrast=1.12:gamma=1.04,curves=r='0/0 0.85/0.80 1/0.92',vignette=PI/5,{SH}",
    "teaser": f"huesaturation=saturation=-0.08:colors=r+m:strength=1,eq=contrast=1.15:saturation=1.06,vignette=PI/5,{SH}",
    "menu": "curves=all='0/0 0.7/0.66 1/0.88'",
    "pink": "colorbalance=rh=0.08:bh=0.06:rm=0.06:bm=0.05,eq=contrast=1.05:saturation=1.1,gblur=sigma=0.7,vignette=PI/4",
}

# ───────────── text graphics ─────────────
def parse(text):  # *word* → highlighted runs
    out, hl = [], False
    for i, part in enumerate(text.split("*")):
        if part: out.append((part, hl))
        hl = not hl
    return out

STY = {
    "slam_top": dict(font="impact.ttf", size=112, stroke=9, y=70, anim="slam"),
    "slam_mid": dict(font="impact.ttf", size=150, stroke=11, y="mid", anim="slam"),
    "sub": dict(font="impact.ttf", size=78, stroke=7, y=690, anim="rise"),
    "pink": dict(font="segoeuib.ttf", size=76, stroke=7, y=720, anim="rise", fill=(255, 126, 200), sc=(60, 0, 40), sym=True),
    "lower": dict(font="impact.ttf", size=64, stroke=0, y=820, anim="rise", box=True),
    "tag": dict(font="segoeuib.ttf", size=38, stroke=0, y=36, anim="fade", box=True),
}

def text_png(text, style):
    st = STY[style]
    key = hashlib.md5((text + style).encode()).hexdigest()[:10]
    path = os.path.join(GFX, f"t_{style}_{key}.png")
    f = font(st["font"], st["size"])
    fsym = font("seguisym.ttf", st["size"]) if st.get("sym") else None
    fsym = font("seguisym.ttf", st["size"])
    runs = []
    for r, hl in parse(text):  # split out symbol glyphs so they use the symbol font
        buf = ""
        for ch in r:
            if ch in "♪♫♥":
                if buf: runs.append((buf, hl)); buf = ""
                runs.append((ch, hl))
            else: buf += ch
        if buf: runs.append((buf, hl))
    d0 = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    widths = [d0.textlength(r, font=(fsym if r in "♪♫♥" else f)) for r, _ in runs]
    tw = int(sum(widths)); asc, desc = f.getmetrics()
    pad = st["stroke"] + 24; box = st.get("box")
    bw = tw + 2 * pad + (36 if box else 0); bh = asc + desc + 2 * pad
    img = Image.new("RGBA", (bw, bh), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    if box:
        d.rounded_rectangle([pad - 18, pad - 10, bw - pad + 18, bh - pad + 10], radius=10, fill=(0, 0, 0, 215))
    x = pad + (18 if box else 0)
    for (r, hl), wdt in zip(runs, widths):
        fill = YEL if hl else st.get("fill", (255, 255, 255))
        ff = fsym if r in "♪♫♥" else f
        d.text((x, pad), r, font=ff, fill=fill, stroke_width=st["stroke"], stroke_fill=st.get("sc", (0, 0, 0)))
        x += wdt
    if st["stroke"]:  # soft drop shadow
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 140), mask=img.split()[3])
        sh = sh.filter(ImageFilter.GaussianBlur(6)); base = Image.new("RGBA", img.size, (0, 0, 0, 0))
        base.alpha_composite(sh, (4, 6)); base.alpha_composite(img); img = base
    if img.width > W - 60:
        s = (W - 60) / img.width; img = img.resize((int(img.width * s), int(img.height * s)), Image.LANCZOS)
    img.save(path)
    y = st["y"] if st["y"] != "mid" else (H - img.height) // 2 - 30
    return path, (W - img.width) // 2, y, img.size, st["anim"]

def static_gfx():
    os.makedirs(GFX, exist_ok=True)
    # title card
    im = Image.new("RGB", (W, H), (6, 6, 8)); d = ImageDraw.Draw(im)
    t1 = font("georgiab.ttf", 120); t2 = font("segoeuib.ttf", 46)
    s1 = "WHERE WINDS MEET"; w1 = d.textlength(s1, font=t1)
    d.text(((W - w1) / 2, 400), s1, font=t1, fill=(232, 205, 140))
    d.line([(W / 2 - 260, 560), (W / 2 + 260, 560)], fill=(232, 205, 140), width=3)
    s2 = "EPISODE  2"; w2 = d.textlength(s2, font=t2)
    d.text(((W - w2) / 2, 590), s2, font=t2, fill=(255, 255, 255))
    im.save(os.path.join(GFX, "title.png"))
    Image.new("RGB", (W, H), (0, 0, 0)).save(os.path.join(GFX, "black.png"))
    for n in (1, 2, 3):
        im = Image.new("RGB", (W, H), (8, 0, 0)); d = ImageDraw.Draw(im)
        f1 = font("impact.ttf", 170); s = f"ATTEMPT {n}"; w = d.textlength(s, font=f1)
        d.text(((W - w) / 2, 420), s, font=f1, fill=(255, 255, 255), stroke_width=4, stroke_fill=(150, 0, 0))
        f2 = font("segoeuib.ttf", 40); s2 = "BOSS: HEARTSEEKER"; w2 = d.textlength(s2, font=f2)
        d.text(((W - w2) / 2, 640), s2, font=f2, fill=(230, 60, 60))
        im.save(os.path.join(GFX, f"attempt{n}.png"))
    # windows-style error box
    bw, bh = 760, 250; im = Image.new("RGBA", (bw, bh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, bw - 1, bh - 1], fill=(240, 240, 240), outline=(90, 90, 90), width=2)
    d.rectangle([2, 2, bw - 3, 44], fill=(255, 255, 255))
    d.text((16, 9), "script.exe", font=font("segoeuib.ttf", 22), fill=(0, 0, 0))
    d.text((bw - 40, 4), "×", font=font("seguisym.ttf", 30), fill=(0, 0, 0))
    d.ellipse([30, 80, 100, 150], fill=(210, 30, 30)); d.text((50, 82), "×", font=font("seguisym.ttf", 52), fill=(255, 255, 255))
    d.text((125, 82), "script.exe has stopped working.", font=font("segoeuib.ttf", 30), fill=(0, 0, 0))
    d.text((125, 125), "Episode 2 script not found.", font=font("segoeui.ttf", 24), fill=(60, 60, 60))
    d.rectangle([bw - 170, bh - 62, bw - 30, bh - 22], fill=(225, 225, 225), outline=(0, 120, 215), width=2)
    d.text((bw - 117, bh - 58), "OK", font=font("segoeui.ttf", 24), fill=(0, 0, 0))
    im.save(os.path.join(GFX, "errorbox.png"))
    # boss health-bar ring
    im = Image.new("RGBA", (900, 140), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([6, 6, 894, 134], outline=(255, 40, 40), width=9); im.save(os.path.join(GFX, "ring.png"))
    # comment bubble
    im = Image.new("RGBA", (520, 130), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, 519, 110], radius=24, fill=(255, 255, 255, 235))
    d.polygon([(60, 108), (100, 108), (55, 129)], fill=(255, 255, 255, 235))
    d.text((28, 22), "Comment below: Voiceover or Live?", font=font("segoeuib.ttf", 30), fill=(20, 20, 20))
    im.save(os.path.join(GFX, "comment.png"))
    # SIFU BHALU inset from EP1 short
    p = os.path.join(GFX, "bhalu_raw.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "57.3", "-i", EP1_SHORT, "-frames:v", "1", p], check=True)
    b = Image.open(p).convert("RGBA"); b = b.crop((0, int(b.height * 0.17), b.width, int(b.height * 0.70)))
    b.thumbnail((560, 560)); fr = Image.new("RGBA", (b.width + 12, b.height + 12), (255, 230, 0, 255))
    fr.alpha_composite(b, (6, 6)); fr = fr.rotate(-4, expand=True, resample=Image.BICUBIC); fr.save(os.path.join(GFX, "bhalu.png"))
    # end screen
    p = os.path.join(GFX, "menu_raw.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "4245", "-i", SRC, "-frames:v", "1", p], check=True)
    m = Image.open(p).convert("RGB").filter(ImageFilter.GaussianBlur(14)); m = Image.eval(m, lambda v: int(v * 0.45))
    d = ImageDraw.Draw(m); f1 = font("impact.ttf", 96); s = "THANKS FOR WATCHING"; w = d.textlength(s, font=f1)
    d.text(((W - w) / 2, 150), s, font=f1, fill=(255, 255, 255), stroke_width=6, stroke_fill=(0, 0, 0))
    for x in (260, 1060):
        d.rounded_rectangle([x, 400, x + 600, 738], radius=16, outline=(255, 255, 255), width=4)
    f2 = font("segoeuib.ttf", 34)
    for x, s in ((260, "EPISODE 1"), (1060, "SUBSCRIBE")):
        w = d.textlength(s, font=f2); d.text((x + (600 - w) / 2, 755), s, font=f2, fill=(255, 230, 0))
    m.save(os.path.join(GFX, "endscreen.png"))

OVL = {"errorbox": ("errorbox.png", None, 470), "ring": ("ring.png", None, -20), "comment": ("comment.png", 1340, 120),
       "bhalu": ("bhalu.png", 1300, 130)}

# ───────────── segment timing ─────────────
def seg_frames(s):
    if s["t"] == "clip": return max(1, round((s["b"] - s["a"]) / s.get("sp", 1) * FPS))
    if s["t"] in ("freeze", "card"): return round(s["dur"] * FPS)
    if s["t"] == "meme": return round((s["b"] - s["a"]) * FPS)

def zoom_chain(s, D):
    z0, z1 = s.get("z", (1.0, 1.0))
    cx, cy = s.get("cx", 0.5), s.get("cy", 0.5)
    ch = []
    if not (z0 == 1.0 and z1 == 1.0):
        zt = s.get("zt", D); zs = s.get("zs", 0.0)
        u = f"min(max((t-{zs})/{zt},0),1)"
        Z = f"({z0}+({z1}-{z0})*(3*pow({u},2)-2*pow({u},3)))"
        ch.append(f"scale=w='2*trunc({W}*{Z}/2)':h='2*trunc({H}*{Z}/2)':eval=frame:flags=bicubic")
        ch.append(f"crop={W}:{H}:x='(iw-{W})*{cx}':y='(ih-{H})*{cy}'")
    return ch

def fx_chain(s, D):
    ch = []; fx = s.get("fx", [])
    if "shake" in fx:
        ch += [f"scale=2016:1134", f"crop={W}:{H}:x='48+38*sin(t*67)*exp(-3.5*t)':y='27+24*cos(t*53)*exp(-3.5*t)'"]
    if "bw" in fx: ch.append("hue=s=0,eq=contrast=1.15")
    if "letterbox" in fx:
        ch.append(f"drawbox=x=0:y=0:w=iw:h=96:color=black:t=fill,drawbox=x=0:y=ih-96:w=iw:h=96:color=black:t=fill")
    if "flashin" in fx: ch.append("fade=t=in:st=0:d=0.22:color=white")
    if "flashout" in fx: ch.append(f"fade=t=out:st={max(0, D - 0.25):.3f}:d=0.25:color=white")
    if "fadein" in fx: ch.append("fade=t=in:st=0:d=0.45")
    if "fadein_fast" in fx: ch.append("fade=t=in:st=0:d=0.2")
    if "fadeout" in fx: ch.append(f"fade=t=out:st={max(0, D - 0.4):.3f}:d=0.4")
    return ch

def timer_chain(s):
    if "timer" not in s: return []
    o = s["a"] - s["timer"]; sp = s.get("sp", 1)
    T = f"({o}+t*{sp})"
    txt = (r"TIME STUCK  %{eif\:floor(" + T + r"/60)\:d\:2}\:%{eif\:mod(floor(" + T + r")\,60)\:d\:2}")
    return [f"drawtext=fontfile='C\\:/Windows/Fonts/impact.ttf':text='{txt}':x=w-tw-60:y=150:fontsize=58:"
            f"fontcolor=white:borderw=5:bordercolor=black"]

def build(i, s):
    out = os.path.join(SEG, f"{i:03d}.mp4")
    N = seg_frames(s); D = N / FPS
    args = ["ffmpeg", "-v", "error", "-y"]
    if s["t"] == "clip":
        sp = s.get("sp", 1)
        args += ["-ss", f"{s['a']:.3f}", "-t", f"{(s['b'] - s['a']) + 0.5:.3f}", "-i", SRC]
        head = [f"setpts=(PTS-STARTPTS)/{sp}", f"fps={FPS}"]
    elif s["t"] == "freeze":
        still = os.path.join(GFX, f"still_{s['a']:.2f}.png")
        if not os.path.exists(still):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s['a']:.3f}", "-i", SRC, "-frames:v", "1", still], check=True)
        args += ["-loop", "1", "-framerate", str(FPS), "-t", f"{D + 0.2:.3f}", "-i", still]
        head = ["setpts=PTS-STARTPTS"]
    elif s["t"] == "meme":
        args += ["-ss", f"{s['a']:.3f}", "-t", f"{D + 0.3:.3f}", "-i", os.path.join(MEMEDIR, s["file"])]
        head = [f"fps={FPS}", f"scale={W}:{H}:force_original_aspect_ratio=decrease", f"pad={W}:{H}:(ow-iw)/2:(oh-ih)/2", "setsar=1", "setpts=PTS-STARTPTS", "tpad=stop_mode=clone:stop_duration=2"]
    else:  # card
        args += ["-loop", "1", "-framerate", str(FPS), "-t", f"{D + 0.2:.3f}", "-i", os.path.join(GFX, s["img"] + ".png")]
        head = ["setpts=PTS-STARTPTS"]
    chain = head + zoom_chain(s, D)
    if s["t"] not in ("meme", "card"): chain.append(GRADES[s.get("g", "base")])
    chain += fx_chain(s, D) + timer_chain(s)
    if s.get("ff"):
        cap = s.setdefault("cap", [])
        cap.append((0.0, D, f">> x{s['sp']}", "tag"))
    graph = [f"[0:v]{','.join(chain)}[v0]"]; last = "v0"; k = 1
    for (t0, dur, txt, style) in s.get("cap", []):
        p, x, y, (iw, ih), anim = text_png(txt, style)
        if style == "tag" and txt.startswith(">>"):
            x, y = W - iw - 40, 36
        args += ["-loop", "1", "-framerate", str(FPS), "-t", f"{D + 0.2:.3f}", "-i", p]
        t1 = min(t0 + dur, D); f = 0.12
        dy = {"slam": -40, "rise": 22, "fade": 0}[anim]
        graph.append(f"[{k}:v]format=rgba,fade=t=in:st={t0:.3f}:d={f}:alpha=1,fade=t=out:st={max(t0, t1 - 0.12):.3f}:d=0.12:alpha=1[c{k}]")
        graph.append(f"[{last}][c{k}]overlay=x={x}:y='{y}+({dy})*max(0,1-(t-{t0:.3f})/{f})':enable='between(t,{t0:.3f},{t1:.3f})':eval=frame[v{k}]")
        last = f"v{k}"; k += 1
    for (t0, dur, name) in s.get("ov", []):
        fn, ox, oy = OVL[name]; p = os.path.join(GFX, fn); iw, ih = Image.open(p).size
        x = (W - iw) // 2 if ox is None else ox; y = oy if oy >= 0 else 18
        args += ["-loop", "1", "-framerate", str(FPS), "-t", f"{D + 0.2:.3f}", "-i", p]
        t1 = min(t0 + dur, D)
        graph.append(f"[{k}:v]format=rgba,fade=t=in:st={t0:.3f}:d=0.08:alpha=1[c{k}]")
        graph.append(f"[{last}][c{k}]overlay=x={x}:y={y}:enable='between(t,{t0:.3f},{t1:.3f})'[v{k}]")
        last = f"v{k}"; k += 1
    graph.append(f"[{last}]format=yuv420p[out]")
    gfile = os.path.join(SEG, f"{i:03d}.graph.txt")
    open(gfile, "w", encoding="utf-8").write(";\n".join(graph))
    args += ["-/filter_complex", gfile, "-map", "[out]", "-frames:v", str(N), "-an",
             "-c:v", "h264_nvenc", "-preset", "p5", "-rc", "vbr", "-cq", "19", "-b:v", "0", "-maxrate", "40M",
             "-bufsize", "80M", "-profile:v", "high", "-g", "120", "-r", str(FPS), "-video_track_timescale", "60000", out]
    r = subprocess.run(args, capture_output=True, text=True)
    if r.returncode != 0:
        print(f"[{i}] FAILED\n{r.stderr[-1500:]}"); return None
    return N

def main():
    os.makedirs(SEG, exist_ok=True)
    force = "--force" in sys.argv
    only = [int(a) for a in sys.argv[1:] if a.isdigit()]
    if not os.path.exists(os.path.join(GFX, "title.png")) or "--gfx" in sys.argv: static_gfx()
    tl, t = [], 0.0
    for i, s in enumerate(EDL):
        N = seg_frames(s); out = os.path.join(SEG, f"{i:03d}.mp4")
        sig = hashlib.md5(json.dumps(s, sort_keys=True, default=str).encode()).hexdigest()
        sigf = out + ".sig"
        stale = force or not os.path.exists(out) or not os.path.exists(sigf) or open(sigf).read() != sig
        if (not only or i in only) and stale:
            if build(i, dict(s)) is None: sys.exit(1)
            open(sigf, "w").write(sig)
            print(f"[{i:03d}] {s['t']:6s} {N/FPS:6.2f}s  rendered", flush=True)
        tl.append(dict(i=i, start=t, frames=N, **{k: v for k, v in s.items() if k not in ("cap",)}))
        t += N / FPS
    json.dump(tl, open(os.path.join(ROOT, "timeline.json" if VER != "v2" else "timeline_v2.json"), "w"), indent=1, default=str)
    with open(os.path.join(SEG, "concat.txt"), "w") as f:
        for i in range(len(EDL)): f.write(f"file '{i:03d}.mp4'\n")
    print(f"TOTAL {t/60:.2f} min, {len(EDL)} segments")

if __name__ == "__main__":
    main()
