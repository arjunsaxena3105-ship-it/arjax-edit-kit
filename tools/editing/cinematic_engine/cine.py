"""Cinematic engine: many phone clips + one song -> a graded, beat-cut cinematic film (16:9 by default).

Usage:  python cine.py edl.json out.mp4                  full render (song mixed in)
        python cine.py edl.json qc.jpg --stills 3.2,7.5   QC contact sheet of frames at those song times
        python cine.py edl.json qc.jpg --stills 9.4 --crop   full-size PNG per time (check sharpness at 100%)

The edit list (edl.json) is the timeline, in SONG time:
  footage   folder with the camera originals (relative to the edl file or absolute). A shot's "clip" is a file
            name with or without extension ("4" finds 4.MOV).
  song, song_in, audio_out, video_out   the track and the slice of it the film uses.
  segments  one entry per shot: a, b (song seconds it is on screen), clip, src (second in the clip),
            speed (<1 slow-mo, >1 fast, shutter blur added), look, cx/cy [start,end] in source px,
            z [start,end] zoom, flash, punch, shake, pulses [song times], leak, rays, target/expo, satm,
            dn (denoise override), fade_out (frames).
Everything between segments is pure black: put segments only inside the song's sound windows
(tools/bin/silences.py prints them) and start them on beats (tools/bin/beats.py).

Quality path (why it doesn't pixelate): each shot streams 16-bit RGB straight from the camera original.
HDR (HLG / PQ) is tone mapped with mobius after a temporal denoise, SDR is converted at 16 bit, and only then
is exposure raised. The grade runs in float32; Lanczos reframing, luma sharpening, fine full-res grain.
Portrait (rotated) clips are detected and fill the frame by their middle (pick the slice with cy).

Looks: "warm" (golden), "dusk" (amber highs, teal-ish shadows), "cold" (steel blue). Override or add
looks with "looks": {"name": {...}} in the edl. God rays: "rays": {"x","y" (light source, output px),
"s" strength, "th" highlight threshold, "reach", "len"}; built from the frame's own highlights, so
silhouettes block them.
"""
import sys, os, json, math, subprocess, glob
import numpy as np, cv2

arg = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
EDL_PATH = sys.argv[1]
EDL = json.load(open(EDL_PATH, encoding="utf-8"))
BASE = os.path.dirname(os.path.abspath(EDL_PATH))
rel = lambda p: p if os.path.isabs(p) else os.path.join(BASE, p)
OUT = sys.argv[2]
FPS = EDL.get("fps", 24)
W, H = EDL.get("size", [1920, 1080])
OFF, END = EDL["song_in"], EDL["video_out"]
NFR = int(round((END - OFF) * FPS))
rng = np.random.default_rng(7)
FOOTAGE = rel(EDL["footage"])
SONG = rel(EDL["song"])
DN = EDL.get("denoise", "hqdn3d=3:2.5:8:7")
HDR_TM = ("zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:param=0.35:desat=0,"
          "zscale=t=bt709:m=bt709:r=pc,format=rgb48le")
SDR = "format=rgb48le"

_probe = {}
def probe(clip):
    """Path, fps, output size (after rotation) and HDR flag of a clip."""
    if clip in _probe: return _probe[clip]
    path = clip if os.path.isfile(clip) else None
    if not path:
        hits = [p for p in glob.glob(os.path.join(FOOTAGE, clip + ".*")) + [os.path.join(FOOTAGE, clip)] if os.path.isfile(p)]
        if not hits: sys.exit(f"clip '{clip}' not found in {FOOTAGE}")
        path = hits[0]
    j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                   "stream=width,height,r_frame_rate,color_transfer:stream_side_data=rotation",
                                   "-of", "json", path], capture_output=True, text=True).stdout)["streams"][0]
    a, b = j["r_frame_rate"].split("/")
    rot = next((int(sd["rotation"]) for sd in j.get("side_data_list", []) if "rotation" in sd), 0)
    w, h = j["width"], j["height"]
    if abs(rot) % 180 == 90: w, h = h, w
    hdr = j.get("color_transfer") in ("arib-std-b67", "smpte2084")
    _probe[clip] = (path, float(a) / float(b), w, h, hdr)
    return _probe[clip]

class Reader:
    """Streams 16-bit frames from the original for one segment; keeps a short window in memory."""
    def __init__(self, clip, t0, t1, dn):
        path, self.fps, self.w, self.h, hdr = probe(clip)
        vf = (dn + "," if dn else "") + (HDR_TM if hdr else SDR)
        self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-t", f"{t1 - t0 + 0.4:.3f}",
                                   "-i", path, "-an", "-vf", vf, "-f", "rawvideo", "-"],
                                  stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        self.buf = {}; self.n = 0; self.sz = self.w * self.h * 3 * 2; self.last = None
    def get(self, i):
        i = max(0, i)
        while self.n <= i:
            b = self.p.stdout.read(self.sz)
            if len(b) < self.sz: break
            f = np.frombuffer(b, np.uint16).reshape(self.h, self.w, 3)[..., ::-1]   # RGB -> BGR
            self.buf[self.n] = f; self.last = self.n; self.n += 1
            for k in [k for k in self.buf if k < self.n - 8]: del self.buf[k]
        if self.last is None: sys.exit("no frames decoded: check the clip, src and speed of this segment")
        return self.buf.get(i, self.buf[self.last])
    def close(self):
        try: self.p.kill()
        except Exception: pass

# ---------- looks ----------
LOOKS = {   # BGR
    "warm": dict(wb=[0.86, 0.97, 1.07], sh=[0.018, 0.010, 0.000], hi=[-0.060, -0.012, 0.048],
                 sat=1.02, con=1.08, gam=0.94, rays=[0.40, 0.72, 1.0], hal=[0.20, 0.48, 1.0]),
    "dusk": dict(wb=[0.92, 0.98, 1.04], sh=[0.038, 0.020, -0.012], hi=[-0.050, -0.006, 0.040],
                 sat=0.94, con=1.10, gam=0.95, rays=[0.55, 0.80, 1.0], hal=[0.25, 0.50, 1.0]),
    "cold": dict(wb=[1.20, 1.02, 0.84], sh=[0.065, 0.032, -0.015], hi=[0.050, 0.025, -0.030],
                 sat=0.80, con=1.13, gam=0.95, rays=[1.0, 0.90, 0.70], hal=[1.0, 0.78, 0.55]),
}
LOOKS.update(EDL.get("looks", {}))
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
rr = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / math.sqrt(2)
VIG = (1 - 0.40 * np.clip(rr, 0, 1) ** 2.0)[..., None].astype(np.float32)
SHO, MAT = 1.25, 0.014
SW, SH_ = W // 4, H // 4
syy, sxx = np.mgrid[0:SH_, 0:SW].astype(np.float32)

def luma(x): return 0.0722 * x[..., 0] + 0.7152 * x[..., 1] + 0.2126 * x[..., 2]
def screen(x, a): return 1 - (1 - x) * (1 - np.clip(a, 0, 1))

def god_rays(x, R, color, t):
    sx, sy = R["x"] / 4.0, R["y"] / 4.0
    small = cv2.resize(x, (SW, SH_), interpolation=cv2.INTER_AREA)
    th = R.get("th", 0.55)
    m = np.clip((luma(small) - th) / (1 - th), 0, 1) ** 1.3
    reach = R.get("reach", 0.75)
    d = np.sqrt(((sxx - sx) / (SW * reach)) ** 2 + ((syy - sy) / (SH_ * reach)) ** 2)
    m = (m * np.exp(-d ** 2)).astype(np.float32)
    acc = np.zeros_like(m); wsum = 0.0; N = 40; ln = R.get("len", 0.6)
    for i in range(N):
        s = 1 - ln * i / N; w = 0.968 ** i
        M = np.float32([[s, 0, sx * (1 - s)], [0, s, sy * (1 - s)]])
        acc += w * cv2.warpAffine(m, M, (SW, SH_), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP,
                                  borderMode=cv2.BORDER_CONSTANT)
        wsum += w
    acc = cv2.GaussianBlur(acc / wsum, (0, 0), 1.5)
    flick = 1 + 0.05 * math.sin(t * 7.3) + 0.03 * math.sin(t * 13.1)
    a = cv2.resize(acc, (W, H), interpolation=cv2.INTER_CUBIC)[..., None] * R.get("s", 0.5) * flick * 2.2
    return screen(x, a * np.array(color, np.float32))

def grade(x, look, ex, flash, rays, t, leak=0.0, leak_ph=0.0, satm=1.0):
    L = LOOKS[look]
    x = np.power(np.clip(x * ex, 0, None), L["gam"]) * np.array(L["wb"], np.float32)
    l = np.clip(luma(x), 0, 1)[..., None]
    x = x + (1 - l) ** 2 * np.array(L["sh"], np.float32) + l ** 2 * np.array(L["hi"], np.float32)
    l = luma(x)[..., None]
    x = l + (x - l) * L["sat"] * satm
    x = np.clip(x, 0, 1.5)
    x = 0.5 + (x - 0.5) * L["con"]
    x = (1 - np.exp(-np.clip(x, 0, None) * SHO)) / (1 - math.exp(-SHO))
    # luma sharpening (unsharp on detail, not on noise floor)
    l = luma(x)
    det = l - cv2.GaussianBlur(l, (0, 0), 1.1)
    x = x + (np.clip(det, -0.08, 0.08) * 0.55)[..., None]
    # halation + bloom
    l = luma(x)
    m = np.clip((l - 0.60) / 0.40, 0, 1) ** 1.6
    hi = cv2.resize((np.clip(x, 0, 1) * m[..., None]).astype(np.float32), (SW, SH_), interpolation=cv2.INTER_AREA)
    h1 = cv2.resize(cv2.GaussianBlur(hi, (0, 0), 3), (W, H), interpolation=cv2.INTER_CUBIC)
    h2 = cv2.resize(cv2.GaussianBlur(hi, (0, 0), 14), (W, H), interpolation=cv2.INTER_CUBIC)
    x = screen(np.clip(x, 0, 1), h1 * np.array(L["hal"], np.float32) * 0.45 + h2 * 0.22)
    if rays: x = god_rays(x, rays, L["rays"], t)
    if flash > 0: x = screen(x, flash * np.array([0.78, 0.90, 1.0], np.float32))
    if leak > 0:
        cx = W * (-0.3 + 1.6 * leak_ph); cy = H * 0.35
        d = np.sqrt(((xx - cx) / (W * 0.55)) ** 2 + ((yy - cy) / (H * 0.6)) ** 2)
        x = screen(x, (np.exp(-d ** 2 * 1.4) * leak)[..., None] * np.array([0.10, 0.45, 1.0], np.float32))
    x = x * VIG
    x = MAT + x * (0.97 - MAT)
    # fine film grain, full resolution, mostly in mids, also dithers 8-bit banding
    g = rng.normal(0, 1, (H, W)).astype(np.float32)
    g = cv2.GaussianBlur(g, (0, 0), 0.6)
    l = luma(x)
    x = x + (g * 0.014 * (1.1 - np.abs(l - 0.40) * 1.4).clip(0.2, 1))[..., None]
    return np.clip(x * 255 + 0.5, 0, 255).astype(np.uint8)

def ease(p): return p * p * (3 - 2 * p)

SEGS = EDL["segments"]
_cur = {"i": None, "r": None}
def seg_reader(si):
    if _cur["i"] == si: return _cur
    if _cur["r"]: _cur["r"].close()
    s = SEGS[si]; spd = s.get("speed", 1.0); dur = s["b"] - s["a"]
    r = Reader(s["clip"], s["src"], s["src"] + dur * spd + 0.2, s.get("dn", DN))
    f0 = r.get(0).astype(np.float32) / 65535
    ex = s.get("expo")
    if ex is None:
        ex = float(np.clip((s.get("target", 0.20) / max(float(luma(f0).mean()), 1e-3)) ** 0.8, 0.5, 2.0))
    _cur.update(i=si, r=r, ex=ex)
    print(f"  seg {si:2d} {s.get('name')}: clip {s['clip']} @ {r.fps:.2f}fps expo {ex:.2f}", flush=True)
    return _cur

def sample(r, trel, spd):
    f = trel * r.fps
    step = spd * r.fps / FPS
    if step > 1.35:                         # 180-degree shutter: blend the frames the shutter would see
        n = int(min(4, round(step * 0.6)))
        if n >= 2:
            return np.mean([r.get(int(f) + k).astype(np.float32) for k in range(n)], axis=0) / 65535
    i = int(f); a = f - i
    if a < 0.12 or step >= 0.95: return r.get(i).astype(np.float32) / 65535
    return (r.get(i).astype(np.float32) * (1 - a) + r.get(i + 1).astype(np.float32) * a) / 65535

def render(n):
    ts = OFF + n / FPS
    for si, s in enumerate(SEGS):
        if s["a"] - 0.021 <= ts < s["b"] - 0.021: break
    else:
        return None
    C = seg_reader(si); r = C["r"]
    k = max(0, ts - s["a"]); dur = s["b"] - s["a"]; p = min(1, k / max(dur, 1e-3)); nk = k * FPS
    spd = s.get("speed", 1.0)
    src = sample(r, k * spd, spd)
    SWs, SHs = src.shape[1], src.shape[0]
    z0, z1 = s.get("z", [1.0, 1.04]); z = z0 + (z1 - z0) * (1 - (1 - p) ** 2)
    z *= 1 + s.get("punch", 0) * math.exp(-nk / 3.0)
    cx = s.get("cx", [SWs / 2, SWs / 2]); cx = cx[0] + (cx[1] - cx[0]) * ease(p)
    cy = s.get("cy", [SHs / 2, SHs / 2]); cy = cy[0] + (cy[1] - cy[0]) * ease(p)
    sh = s.get("shake", 0) * math.exp(-nk / 4.0)
    if sh > 0.05: cx += sh * rng.normal(); cy += sh * rng.normal() * 0.7
    sc = max(W / SWs, H / SHs) * z
    cw, ch = W / sc, H / sc
    cx = min(max(cx, cw / 2), SWs - cw / 2); cy = min(max(cy, ch / 2), SHs - ch / 2)
    M = np.float32([[sc, 0, -sc * (cx - cw / 2)], [0, sc, -sc * (cy - ch / 2)]])
    img = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
    fl = s.get("flash", 0.12) * math.exp(-nk / 1.6)
    for pt in s.get("pulses", []):
        if ts >= pt - 0.02: fl += 0.16 * math.exp(-(ts - pt) * FPS / 1.6)
    lk, lph = 0.0, 0.0
    if s.get("leak"):
        L_D = s.get("leak_dur", 0.9); lph = min(1, k / L_D)
        lk = s["leak"] * math.sin(math.pi * lph) if k < L_D else 0
    out = grade(img, s.get("look", "warm"), C["ex"], fl, s.get("rays"), ts, lk, lph, s.get("satm", 1.0))
    fo = s.get("fade_out", 0); left = (s["b"] - ts) * FPS
    if fo and left < fo: out = (out.astype(np.float32) * max(0, left) / fo).astype(np.uint8)
    return out

if arg("--stills"):
    outs = []; full = "--crop" in sys.argv
    for ts in (float(v) for v in arg("--stills").split(",")):
        _cur["i"] = None
        pic = render(int(round((ts - OFF) * FPS)))
        pic = pic if pic is not None else np.zeros((H, W, 3), np.uint8)
        if full:
            cv2.imwrite(OUT.replace(".jpg", f"_{ts:.2f}.png"), pic); continue
        pic = cv2.resize(pic, (W // 3, H // 3), interpolation=cv2.INTER_AREA)
        cv2.putText(pic, f"{ts:.2f}", (8, 24), 0, 0.7, (0, 255, 255), 2); outs.append(pic)
    if outs:
        rows = [np.hstack(outs[i:i + 4] + [np.zeros_like(outs[0])] * (4 - len(outs[i:i + 4]))) for i in range(0, len(outs), 4)]
        cv2.imwrite(OUT, np.vstack(rows))
    print("stills done"); sys.exit()

cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
       "-i", SONG,
       "-filter_complex",
       f"[1:a]atrim={OFF}:{EDL['audio_out']},asetpts=PTS-STARTPTS,volume=-1dB,afade=t=in:d=0.01,"
       f"afade=t=out:st={EDL['audio_out'] - OFF - 0.08:.3f}:d=0.08,apad[a]",
       "-map", "0:v", "-map", "[a]", "-shortest",
       "-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p",
       "-c:v", "libx264", "-preset", "slow", "-crf", "13", "-tune", "film", "-profile:v", "high",
       "-x264-params", "aq-mode=3:deblock=-1,-1",
       "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
       "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", OUT]
pipe = subprocess.Popen(cmd, stdin=subprocess.PIPE)
BLACK = np.zeros((H, W, 3), np.uint8)
for n in range(NFR):
    pic = render(n)
    pipe.stdin.write((BLACK if pic is None else pic).tobytes())
    if n % 48 == 0: print(f"frame {n}/{NFR}", flush=True)
pipe.stdin.close(); pipe.wait()
print("wrote", OUT, f"{NFR / FPS:.2f}s")
