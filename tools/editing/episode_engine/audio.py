"""Build the episode mix from timeline.json + separated stems (two sources). Writes audio/mix_master.wav
Censorship: every BLEEPS range (source seconds) mutes the voice stem, dips game audio and lays a 1 kHz bleep."""
import os, sys, json, wave, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import STEMS, MEMEDIR, MEMES, VEC, MW, FPS
from edl import BLEEPS, MUSIC
ROOT = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(ROOT, "audio"); os.makedirs(A, exist_ok=True)
SR = 48000
SFXD = os.path.join(MEMES, "sfx"); VSFX = os.path.join(VEC, "sound effect")
# sound effects: short name -> file in sfx/ (without .mp3). Neutral examples; register your own (see docs/ASSETS.md).
SFX = {"boom": "01_Boom", "scratch": "02_Record_Scratch", "badum": "03_Drum_Sting", "run": "04_Run_Riser",
       "fail": "05_Fail", "bonk": "06_Bonk", "aww": "07_Crowd_Aww", "wow": "08_Wow", "boing": "09_Boing",
       "tada": "10_Tada", "laugh": "11_Laugh", "crickets": "12_Crickets"}
VSFX_F = {"whoosh": "whoosh.mp3", "woosh": "woosh_soft.mp3", "pop": "pop.mp3", "flashsnd": "camera_flash.wav",
          "trans": "transition.mp3", "shutter": "shutter.wav", "riser": "riser.wav", "glitch": "glitch.mp3",
          "click": "click.mp3", "typing": "typing.mp3"}
TRANS_SFX = {"ink": ("woosh", -14), "ink3": ("woosh", -14), "ink5": ("woosh", -14), "tear": ("trans", -12), "tear2": ("trans", -12),
             "flash": ("flashsnd", -14), "flash2": ("flashsnd", -14), "burn": ("whoosh", -15)}

def readwav(p):
    w = wave.open(p); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, w.getnchannels())
    assert w.getframerate() == SR, p
    return x.astype(np.float32) / 32768.0

_dec = {}
def decode(p, a=0.0, d=None):
    k = (p, a, d)
    if k not in _dec:
        cmd = ["ffmpeg", "-v", "error", "-ss", str(a)] + (["-t", str(d)] if d else []) + ["-i", p, "-vn", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]
        _dec[k] = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
    return _dec[k].copy()

def writewav(p, x):
    o = wave.open(p, "wb"); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR)
    o.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); o.close()

def db(g): return 10 ** (g / 20)
def fades(x, ms=8):
    n = min(len(x) // 2, int(SR * ms / 1000))
    if n > 0:
        r = np.linspace(0, 1, n, dtype=np.float32)[:, None]; x[:n] *= r; x[-n:] *= r[::-1]
    return x

MK = {}   # optional extra library: short name -> path inside sfx/
try:   # your own tables from assets_local.py (git-ignored), if present
    import assets_local as _L
    SFX = getattr(_L, "SFX", SFX); VSFX_F = getattr(_L, "VSFX_F", VSFX_F); MK = getattr(_L, "MK", MK)
except ImportError:
    pass
def sfx_path(key):
    if key in MK: return os.path.join(SFXD, MK[key])
    if key in SFX: return os.path.join(SFXD, SFX[key] + ".mp3")
    return os.path.join(VSFX, VSFX_F[key])

STEM = {}
for s in ("A",):
    full = readwav(os.path.join(STEMS[s], "full48k.wav")); voice = readwav(os.path.join(STEMS[s], "voice48k.wav"))
    n = min(len(full), len(voice)); STEM[s] = (voice[:n], full[:n] - voice[:n])
tl = json.load(open(os.path.join(ROOT, "timeline.json")))
total = int(round((tl[-1]["start"] + tl[-1]["frames"] / FPS) * SR)) + SR
V, G, X, M, MU = (np.zeros((total, 2), np.float32) for _ in range(5))

def place(dst, o, x):
    e = min(len(dst), o + len(x)); dst[o:e] += x[:e - o]

def take(src, a, cnt):
    i = int(round(a * SR)); seg = src[max(0, i):i + cnt]
    if len(seg) < cnt: seg = np.vstack([seg, np.zeros((cnt - len(seg), 2), np.float32)])
    return seg.copy()

bleep_out = []
for s in tl:
    o = int(round(s["start"] * SR)); cnt = int(round(s["frames"] / FPS * SR))
    vg, gg = db(s.get("vg", 0)), db(s.get("gg", 0)); t = s["t"]
    if t == "clip":
        voice, game = STEM[s["src"]]; sp = s.get("sp", 1); a = s["a"]
        if sp == 1:
            v = take(voice, a, cnt) * vg; g = take(game, a, cnt) * gg
            for (b0, b1) in BLEEPS[s["src"]]:
                if b1 > a and b0 < a + cnt / SR:
                    i0 = int(max(0, (b0 - a)) * SR); i1 = int(min(cnt / SR, b1 - a) * SR)
                    v[i0:i1] = 0; g[i0:i1] *= 0.2; bleep_out.append((o + i0, i1 - i0))
            place(V, o, fades(v)); place(G, o, fades(g))
        else:   # fast-forward: game audio only, sped up by resampling, quieter
            srcn = int(round((s["b"] - s["a"]) * SR)); seg = take(game, s["a"], srcn)
            idx = np.linspace(0, srcn - 1, cnt)
            st = np.stack([np.interp(idx, np.arange(srcn), seg[:, c]) for c in (0, 1)], 1).astype(np.float32)
            place(G, o, fades(st * db(-10), 30))
    elif t == "freeze" and s.get("aud") is not None:
        voice, game = STEM[s["src"]]
        place(V, o, fades(take(voice, s["aud"], cnt) * vg)); place(G, o, fades(take(game, s["aud"], cnt) * gg))
    elif t == "ext":
        m = decode(s["file"], s["a"], s["b"] - s["a"])[:cnt]
        place(M, o, fades(m * db(s.get("mg", -1)), 20))
    elif t == "meme":
        m = decode(os.path.join(MEMEDIR, s["file"]), s["a"], s["b"] - s["a"])[:cnt]
        place(M, o, fades(m * db(s.get("mg", -3)), 15))
    for tr in s.get("fx", []):
        if tr in TRANS_SFX:
            k, gdb = TRANS_SFX[tr]; place(X, o, fades(decode(sfx_path(k))[:int(1.5 * SR)] * db(gdb), 5))
    for (rel, name, off, dur, pos, gdb, first) in s.get("pip", []):
        a0 = MW.get(name, (0, 2.5))[0] + off
        m = decode(os.path.join(MEMEDIR, name), round(a0, 3), round(dur, 3))[:int(dur * SR)]
        place(M, o + int(rel * SR), fades(m * db(gdb), 15))
        if first: place(X, o + int(rel * SR), fades(decode(sfx_path("pop"))[:SR] * db(-16), 5))
    for v in s.get("vec", []):
        if v[2].startswith("hand_slap"): place(X, o + int((v[0] + 0.35) * SR), fades(decode(sfx_path("slap")) * db(-12), 5))
        elif v[2] in ("circle", "oval", "swirl", "arrow_r", "arrow_curve") or v[2].startswith("dot"):
            place(X, o + int(v[0] * SR), fades(decode(sfx_path("woosh"))[:int(0.8 * SR)] * db(-20), 5))
    for sx in s.get("sfx", []):
        rel, key, gdb = sx[:3]
        x = decode(sfx_path(key))
        if len(sx) > 3:
            L = int(sx[3] * SR); x = x[:L]; k = min(len(x), int(0.35 * SR))
            if k > 0: x[-k:] *= np.linspace(1, 0, k, dtype=np.float32)[:, None]
        place(X, o + int(rel * SR), fades(x * db(gdb), 5))
    if t == "card":
        for sx in s.get("sfx", []): pass
for (o, L) in bleep_out:
    tt = np.arange(L) / SR; tone = (0.2 * np.sin(2 * np.pi * 1000 * tt)).astype(np.float32)
    place(X, o, fades(np.stack([tone, tone], 1), 6))


# ── music beds: (src_t0, src_t1, file, file_offset, gain_db, fade_in, fade_out, region)  region "teaser" | "main"
from edl import NT
MUSDIR = os.path.join(VEC, "Music")
def out_time(t, region):
    best = None
    for s in tl:
        if s["t"] != "clip": continue
        if (region == "teaser") != (s["i"] < NT): continue
        if s["a"] - 1e-3 <= t <= s["b"] + 1e-3:
            return s["start"] + (t - s["a"]) / s.get("sp", 1)
        if s["a"] > t and best is None: best = s["start"]      # t fell in a trimmed gap: next kept piece
    return best
for (t0, t1, fn, off, gdb, fi, fo, reg) in MUSIC:
    o0, o1 = out_time(t0, reg), out_time(t1, reg)
    if o0 is None or o1 is None or o1 <= o0: print("MUSIC CUE UNMAPPED", t0, t1, fn); continue
    L = int((o1 - o0) * SR); p = fn if os.path.isabs(fn) else os.path.join(MUSDIR, fn)
    x = decode(p, off, (o1 - o0) + 0.1)[:L] * db(gdb)
    nfi, nfo = min(len(x), int(fi * SR)), min(len(x), int(fo * SR))
    if nfi: x[:nfi] *= np.linspace(0, 1, nfi, dtype=np.float32)[:, None]
    if nfo: x[-nfo:] *= np.linspace(1, 0, nfo, dtype=np.float32)[:, None]
    place(MU, int(o0 * SR), x)

for name, arr in (("voice_tl", V), ("game_tl", G), ("sfx_tl", X), ("meme_tl", M), ("music_tl", MU)):
    writewav(os.path.join(A, name + ".wav"), arr)
print("timeline stems written", round(total / SR / 60, 2), "min; bleeps:", len(bleep_out))

VOICE = ("highpass=f=80,equalizer=f=120:t=q:w=8:g=-10,equalizer=f=400:t=q:w=1:g=-2.5,equalizer=f=3500:t=q:w=1.2:g=3,"
         "highshelf=f=10000:g=1.5,afftdn=nr=8:nf=-42:tn=1,deesser=i=0.4:m=0.5:f=0.5,acompressor=threshold=-22dB:ratio=3:attack=10:release=120:makeup=3dB")
graph = (f"[0:a]{VOICE},asplit=3[v][vsc][vsc2];[3:a]asplit=2[m][msc];[vsc][msc]amix=inputs=2:normalize=0[sc];"
         f"[1:a][sc]sidechaincompress=threshold=0.025:ratio=4:attack=15:release=350[gd];"
         f"[4:a][vsc2]sidechaincompress=threshold=0.03:ratio=3:attack=40:release=600[mud];"
         f"[v][gd][2:a][m][mud]amix=inputs=5:normalize=0:weights='1 0.85 1 1 1',alimiter=limit=0.89:level=false[mix]")
ins = []
for nme in ("voice_tl", "game_tl", "sfx_tl", "meme_tl", "music_tl"): ins += ["-i", os.path.join(A, nme + ".wav")]
pre = os.path.join(A, "mix_pre.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y"] + ins + ["-filter_complex", graph, "-map", "[mix]", "-c:a", "pcm_s24le", pre], check=True)
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", pre, "-af", "loudnorm=I=-14:TP=-1:LRA=11:print_format=json", "-f", "null", "-"],
                   capture_output=True, text=True).stderr
js = json.loads(r[r.rfind("{"):r.rfind("}") + 1])
ln = (f"loudnorm=I=-14:TP=-1:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:"
      f"measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", pre, "-af", ln + ",aresample=48000", "-c:a", "pcm_s24le",
                os.path.join(A, "mix_master.wav")], check=True)
print("master written; pre-loudnorm:", js["input_i"], "LUFS", js["input_tp"], "dBTP")
