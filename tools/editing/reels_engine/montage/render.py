"""Montage reel engine (many short clips -> one 9:16 reel): segments -> concat -> text/SFX/music pass -> final MP4.
Usage: python render.py [--edl edl_name] [--only seg1,seg2] [--skip-segments] [--plan]
"""
import os, sys, glob, json, subprocess, importlib
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
sys.path.insert(0, HERE)
EDL = sys.argv[sys.argv.index("--edl") + 1] if "--edl" in sys.argv else "edl"
edl = importlib.import_module(EDL)
WORK = os.path.join(HERE, "work", "render" if EDL == "edl" else "render_" + EDL); os.makedirs(WORK, exist_ok=True)

W, H, FPS = 1080, 1920, "60000/1001"
GRADE = {   # named looks; add your own
    "gym":   "eq=contrast=1.10:saturation=1.06:gamma=0.97,colorbalance=rs=-0.02:bs=0.035:rh=0.03:bh=-0.015,vignette=angle=PI/5",
    "night": "eq=contrast=1.06:saturation=1.10:gamma=1.02,vignette=angle=PI/5",
    "home":  "eq=contrast=1.05:saturation=1.05",
}

def clip(c): return sorted(glob.glob(os.path.join(SRC, f"*{c}*.[mM][pPoO][4vV]")))[0]   # clip id = any unique part of the file name
def dur(s): return (s["b"] - s["a"]) / s.get("sp", 1.0) + (s["freeze"][0] if s.get("freeze") else 0)

# timeline
T = {}; t = 0.0
for s in edl.SEG:
    T[s["n"]] = (t, t + dur(s)); t += dur(s)
TOTAL = t

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: raise RuntimeError(" ".join(cmd) + "\n" + r.stderr[-2000:])

def render_seg(s):
    out = os.path.join(WORK, f"{s['n']}.mp4")
    f = clip(s["c"]); sp = s.get("sp", 1.0); d = (s["b"] - s["a"]) / sp
    z0, z1 = s.get("z", (1.0, 1.0))
    fz = s.get("freeze")
    vf = [f"setpts=(PTS-STARTPTS)/{sp}", f"fps={FPS}"]
    if "cx" in s:   # 16:9 source -> 9:16 crop
        vf.append(f"crop=ih*9/16:ih:(iw-ih*9/16)*{s['cx']}:0")
    # eased punch-in (smoothstep), frozen at z1 during the freeze tail
    p = f"min(t/{d:.4f},1)"; e = f"({p}*{p}*(3-2*{p}))"
    Z = f"({z0}+({z1}-{z0})*{e})"
    sh = s.get("shake", 0)
    vf.append(f"scale=w='2*trunc({W}*{Z}/2+0.5)':h='2*trunc({H}*{Z}/2+0.5)':eval=frame:flags=bicubic")
    xs = f"+{sh}*sin(t*47)" if sh else ""; ys = f"+{sh}*cos(t*39)" if sh else ""
    fx, fy = s.get("f", (0.5, 0.5))   # zoom focus point (0-1)
    vf.append(f"crop={W}:{H}:'(iw-{W})*{fx}{xs}':'(ih-{H})*{fy}{ys}'")
    vf.append(GRADE[s["grade"]])
    if s.get("lift"): vf.append(f"eq=brightness={s['lift']}:gamma=1.12")
    if fz:
        vf.append(f"tpad=stop_mode=clone:stop_duration={fz[0]}")
        if fz[1]:
            vf.append(f"hue=s='if(gte(t,{d:.4f}),0,1)'")
            vf.append(f"eq=contrast='1.0':eval=frame")
    vf.append("format=yuv420p")
    total = dur(s)
    cmd = ["ffmpeg", "-v", "error", "-y", "-ss", f"{s['a']:.3f}", "-t", f"{s['b'] - s['a'] + 0.1:.3f}", "-i", f,
           "-vf", ",".join(vf), "-t", f"{total:.4f}", "-an",
           "-c:v", "h264_nvenc", "-preset", "p6", "-rc", "vbr", "-cq", "16", "-b:v", "0", out]
    run(cmd); return s["n"]

# ---------- text cards (PIL) ----------
_FD = os.environ.get("FONT_DIR", r"C:\Windows\Fonts")
FONTS = {"impact": os.path.join(_FD, "impact.ttf"), "blk": os.path.join(_FD, "ariblk.ttf")}
def text_png(kind, txt, path, yo=None):
    if kind == "cap":
        font = ImageFont.truetype(FONTS["blk"], 64); fill = (255, 255, 255); stroke = 9; y = 1250
        txt = txt.lower()
    elif kind == "hook":
        font = ImageFont.truetype(FONTS["impact"], 104); fill = (255, 255, 255); stroke = 10; y = 300
    elif kind == "small":
        font = ImageFont.truetype(FONTS["blk"], 56); fill = (255, 230, 90); stroke = 8; y = 470
    else:  # punch
        font = ImageFont.truetype(FONTS["impact"], 118); fill = (255, 222, 40); stroke = 11; y = 330
    if yo is not None: y = yo
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(img)
    # wrap to 940 px
    words, lines, cur = txt.split(), [], ""
    for w_ in words:
        tst = (cur + " " + w_).strip()
        if dr.textlength(tst, font=font) > 940 and cur: lines.append(cur); cur = w_
        else: cur = tst
    lines.append(cur)
    lh = font.size * 1.12
    # soft shadow
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    for i, ln in enumerate(lines):
        x = (W - dr.textlength(ln, font=font)) / 2
        sd.text((x + 6, y + i * lh + 8), ln, font=font, fill=(0, 0, 0, 150), stroke_width=stroke, stroke_fill=(0, 0, 0, 150))
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(7))); dr = ImageDraw.Draw(img)
    for i, ln in enumerate(lines):
        x = (W - dr.textlength(ln, font=font)) / 2
        dr.text((x, y + i * lh), ln, font=font, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0))
    img.save(path)

def build():
    only = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None
    if "--skip-segments" not in sys.argv:
        todo = [s for s in edl.SEG if not only or s["n"] in only]
        with ThreadPoolExecutor(3) as ex:
            for n in ex.map(render_seg, todo): print("seg", n, flush=True)
    # concat video
    lst = os.path.join(WORK, "list.txt")
    with open(lst, "w") as fh:
        for s in edl.SEG: fh.write(f"file '{os.path.join(WORK, s['n'] + '.mp4')}'\n")
    vcat = os.path.join(WORK, "video_cat.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", vcat])

    # ---------- audio graph ----------
    ins, fl, mix = [], [], []
    def add_in(args): ins.extend(args); return len([a for a in ins if a == "-i"]) - 1
    # source audio of segments
    for s in edl.SEG:
        if s.get("vol") is None: continue
        a0, a1 = s.get("aud", (s["a"], s["b"]))
        k = add_in(["-ss", f"{a0:.3f}", "-t", f"{a1 - a0:.3f}", "-i", clip(s["c"])])
        st = T[s["n"]][0]
        # speech-forward EQ for dialogue clips, gentle fades at the edges
        eq = "highpass=f=90,equalizer=f=2500:t=q:w=1.2:g=3," if s["vol"] >= 6 else "highpass=f=40,"
        fl.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,{eq}volume={s['vol']}dB,"
                  f"afade=t=in:d=0.02,afade=t=out:st={a1 - a0 - 0.03:.3f}:d=0.03,adelay={int(st * 1000)}|{int(st * 1000)}[s{k}]")
        mix.append(f"[s{k}]")
    # SFX
    for seg, off, fpath, g in edl.SFX:
        k = add_in(["-i", fpath]); st = T[seg][0] + off
        fl.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume={g}dB,adelay={int(st * 1000)}|{int(st * 1000)}[x{k}]")
        mix.append(f"[x{k}]")
    # Music cues: start/end anchored to segments; track offset either fixed or aligned so
    # track time `align[0]` lands on timeline point (align[1], align[2]).
    P = lambda sp: min(T[sp[0]][0] + sp[1], T[sp[0]][1])
    for i, m in enumerate(getattr(edl, "MUSIC_CUES", [])):
        t0 = P(m["start"]); t1 = P(m["end"]) if m.get("end") else TOTAL
        off = m["align"][0] - (P(m["align"][1:]) - t0) if "align" in m else m.get("offset", 0.0)
        k = add_in(["-ss", f"{off:.3f}", "-t", f"{t1 - t0 + 0.2:.3f}", "-i", m["file"]])
        expr = f"{m.get('lin', 0.5)}"
        for sp, lin in m.get("levels", []):          # piecewise level changes (local time)
            expr = f"if(gte(t,{P(sp) - t0:.3f}),{lin},{expr})"
        for a_, b_, lin in m.get("duck", []):          # duck windows override
            expr = f"if(between(t,{P(a_) - t0:.3f},{P(b_) - t0:.3f}),{lin},{expr})"
        fl.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume='{expr}':eval=frame,"
                  f"afade=t=in:d={m.get('fin', 0.05)},afade=t=out:st={t1 - t0 - m.get('fout', 0.1):.3f}:d={m.get('fout', 0.1)},"
                  f"adelay={int(t0 * 1000)}|{int(t0 * 1000)}[m{i}]")
        mix.append(f"[m{i}]")
    fl.append(f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0:dropout_transition=0,"
              f"alimiter=limit=0.89:attack=3:release=60,atrim=0:{TOTAL:.4f}[mixed]")
    afc = os.path.join(WORK, "audio.txt"); open(afc, "w").write(";\n".join(fl))
    araw = os.path.join(WORK, "mix_raw.wav")
    run(["ffmpeg", "-v", "error", "-y", *ins, "-/filter_complex", afc, "-map", "[mixed]", "-ar", "48000", araw])
    # loudness -14 LUFS (two-pass)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", araw, "-af", "loudnorm=I=-14:TP=-1.2:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    j = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])
    afin = os.path.join(WORK, "mix.wav")
    run(["ffmpeg", "-v", "error", "-y", "-i", araw, "-af",
         f"loudnorm=I=-14:TP=-1.2:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:"
         f"measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true", "-ar", "48000", afin])

    # ---------- text overlay + final encode ----------
    vins, vfl, last = ["-i", vcat], [], "[0:v]"
    for i, (seg, a, b, kind, txt, *yo) in enumerate(edl.TEXT):
        png = os.path.join(WORK, f"txt{i}.png"); text_png(kind, txt, png, yo[0] if yo else None)
        st = T[seg][0] + a
        en = T[seg][1] if b is None else (min(T[b[0]][0] + b[1], T[b[0]][1]) if isinstance(b, tuple) else T[seg][0] + b)
        vins += ["-loop", "1", "-t", f"{TOTAL:.3f}", "-i", png]
        k = i + 1
        # pop-in: fade 0.08 s (no movement once on screen)
        vfl.append(f"[{k}:v]format=rgba,fade=t=in:st={st:.3f}:d=0.08:alpha=1[t{k}]")
        vfl.append(f"{last}[t{k}]overlay=0:0:enable='between(t,{st:.3f},{en:.3f})'[v{k}]"); last = f"[v{k}]"
    # white flash on the reveal drop and the hook hit
    for seg, off in getattr(edl, "FLASH", []):
        st = T[seg][0] + off
        vfl.append(f"{last}drawbox=x=0:y=0:w=iw:h=ih:color=white@0.55:t=fill:enable='between(t,{st:.3f},{st + 0.05:.3f})',"
                   f"drawbox=x=0:y=0:w=iw:h=ih:color=white@0.25:t=fill:enable='between(t,{st + 0.05:.3f},{st + 0.11:.3f})'[f{seg}]"); last = f"[f{seg}]"
    vfc = os.path.join(WORK, "video.txt"); open(vfc, "w").write(";\n".join(vfl))
    final = os.path.join(SRC, edl.OUT)
    run(["ffmpeg", "-v", "error", "-y", *vins, "-i", afin, "-/filter_complex", vfc,
         "-map", last, "-map", f"{len(edl.TEXT) + 1}:a", "-t", f"{TOTAL:.4f}",
         "-c:v", "h264_nvenc", "-preset", "p7", "-rc", "vbr", "-cq", "18", "-b:v", "0", "-maxrate", "25M", "-bufsize", "50M",
         "-profile:v", "high", "-pix_fmt", "yuv420p", "-r", FPS,
         "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", final])
    print(f"done {TOTAL:.2f}s -> {final}")

if __name__ == "__main__":
    for s in edl.SEG: print(f"{T[s['n']][0]:6.2f}-{T[s['n']][1]:6.2f} {s['n']}")
    print("TOTAL", round(TOTAL, 2))
    if "--plan" not in sys.argv: build()
