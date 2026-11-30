"""Build EP2 audio from timeline.json + separated stems. Writes audio/mix_master.wav"""
import os, sys, json, wave, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from edl2 import BLEEPS
ROOT = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(ROOT, "audio")
SR = 48000; FPS = 60
STEMS = sys.argv[1]  # dir with full48k.wav and voice48k.wav
MEMES = os.path.join(ROOT, "..", "..")
SFXD = os.path.join(MEMES, "sfx"); MEMED = os.path.join(MEMES, "indian memes")
SFX = {"violin": "29_Tiny_Sad_Violin", "scratch": "43_Record_Scratch_Freeze", "winerr": "12_Windows_Error_Crash",
       "whoosh": "18_YEET_Throw_Swoosh", "hit": "41_Dramatic_Shocked_Hit", "oof": "14_Roblox_Death_Oof",
       "awww": "44_Crowd_Disappointed_Awwww", "what": "06_Confused_Reverb_What", "boom": "36_Tactical_Explosion",
       "bonk": "13_Cartoon_Bonk_Doge", "xfiles": "37_Illuminati_X_Files_Whistle", "huh": "20_Confused_Cat_HUH",
       "jump": "33_Super_Mario_Jump", "slap": "25_Crisp_Face_Slap", "tada": "45_Victory_Tadaaaaa",
       "sus": "24_The_Rock_Sus_Eyebrow", "kaching": "42_Cash_Register_Ka_Ching", "kawaii": "11_Anime_Kawaii_Wow",
       "bruh": "03_Bruh_Sound_Effect", "boing": "27_Cartoon_Spring_Boing", "xp": "39_Windows_XP_Shutdown",
       "crickets": "10_Crickets_Awkward_Silence", "badum": "09_Ba_Dum_Tss_Punchline", "run": "07_Run_Dramatic_Drop", "kill": "16_Among_Us_Imposter_Kill",
       "trombone": "28_Sad_Trombone_Womp_Womp", "faah": "30_Faahhhh_Funny_Scream", "running": "08_Why_Are_You_Running",
       "damage": "02_Emotional_Damage_Auughhh"}

def readwav(p):
    w = wave.open(p); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, w.getnchannels())
    assert w.getframerate() == SR, p
    return x.astype(np.float32) / 32768.0

def decode(p, a=0.0, d=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(a)] + (["-t", str(d)] if d else []) + ["-i", p, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)

def writewav(p, x):
    o = wave.open(p, "wb"); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR)
    o.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); o.close()

def db(g): return 10 ** (g / 20)
def fades(x, ms=8):
    n = min(len(x) // 2, int(SR * ms / 1000))
    if n > 0:
        r = np.linspace(0, 1, n, dtype=np.float32)[:, None]; x[:n] *= r; x[-n:] *= r[::-1]
    return x

full = readwav(os.path.join(STEMS, "full48k.wav"))
PREVIEW = "preview" in sys.argv
voice = full.copy() if PREVIEW else readwav(os.path.join(STEMS, "voice48k.wav"))
n = min(len(full), len(voice)); full, voice = full[:n], voice[:n]; game = full - voice
tl = json.load(open(os.path.join(ROOT, "timeline_v2.json")))
total = int(round((tl[-1]["start"] + tl[-1]["frames"] / FPS) * SR)) + SR
V, G, X, M = (np.zeros((total, 2), np.float32) for _ in range(4))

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
        sp = s.get("sp", 1); a = s.get("aud") if s.get("aud") is not None else s["a"]
        if sp == 1:
            v = take(voice, a, cnt) * vg; g = take(game, a, cnt) * gg
            for (b0, b1) in BLEEPS:   # mute voice under bleeps (src-time → out-time)
                if b1 > a and b0 < a + cnt / SR:
                    i0 = int(max(0, (b0 - a)) * SR); i1 = int(min(cnt / SR, b1 - a) * SR)
                    v[i0:i1] = 0; g[i0:i1] *= 0.15; bleep_out.append((o + i0, i1 - i0))
            place(V, o, fades(v)); place(G, o, fades(g))
        elif sp < 1:  # slow-mo: pitched-down game audio
            srcn = int(round((s["b"] - s["a"]) * SR)); seg = take(game, s["a"], srcn)
            idx = np.linspace(0, srcn - 1, cnt)
            st = np.stack([np.interp(idx, np.arange(srcn), seg[:, c]) for c in (0, 1)], 1).astype(np.float32)
            place(G, o, fades(st * gg * db(-3), 30))
    elif t == "freeze" and s.get("aud") is not None:
        place(V, o, fades(take(voice, s["aud"], cnt) * vg)); place(G, o, fades(take(game, s["aud"], cnt) * gg))
    elif t == "meme":
        m = decode(os.path.join(MEMED, s["file"]), s["a"], s["b"] - s["a"])[:cnt]
        place(M, o, fades(m.copy() * db(s.get("mg", -4)), 15))
    elif t == "card" and s.get("gaud"):
        ga, gd = s["gaud"]; g = take(game, ga, cnt)
        ramp = np.ones(cnt, np.float32); k = min(cnt, SR * 2); ramp[-k:] = np.linspace(1, 0, k)
        place(G, o, fades(g * ramp[:, None] * db(-2), 200))
    for sx in s.get("sfx", []):
        rel, key, gdb = sx[:3]
        x = decode(os.path.join(SFXD, SFX[key] + ".mp3")).copy()
        if len(sx) > 3:  # trim to max length with a gentle fade-out
            L = int(sx[3] * SR); x = x[:L]; k = min(len(x), int(0.35 * SR))
            if k > 0: x[-k:] *= np.linspace(1, 0, k, dtype=np.float32)[:, None]
        place(X, o + int(rel * SR), fades(x * db(gdb), 5))
# bleep tones
for (o, L) in bleep_out:
    tt = np.arange(L) / SR; tone = (0.22 * np.sin(2 * np.pi * 1000 * tt)).astype(np.float32)
    place(X, o, fades(np.stack([tone, tone], 1), 6))

for name, arr in (("voice_tl2", V), ("game_tl2", G), ("sfx_tl2", X), ("meme_tl2", M)):
    writewav(os.path.join(A, name + ".wav"), arr)
print("timeline stems written", total / SR / 60, "min; bleeps:", len(bleep_out))

VOICE = ("highpass=f=80,equalizer=f=120:t=q:w=8:g=-12,equalizer=f=60:t=q:w=8:g=-6,"
         "equalizer=f=400:t=q:w=1:g=-2.5,equalizer=f=3500:t=q:w=1.2:g=3,highshelf=f=10000:g=1.5,"
         "afftdn=nr=8:nf=-42:tn=1,acompressor=threshold=-22dB:ratio=3:attack=10:release=120:makeup=3dB")
graph = (f"[0:a]{VOICE},asplit=2[v][vsc];"
         f"[1:a][vsc]sidechaincompress=threshold=0.025:ratio=4:attack=15:release=350[gd];"
         f"[v][gd][2:a][3:a]amix=inputs=4:normalize=0:weights='1 0.9 1 1',alimiter=limit=0.89:level=false[mix]")
ins = []
for nme in ("voice_tl2", "game_tl2", "sfx_tl2", "meme_tl2"): ins += ["-i", os.path.join(A, nme + ".wav")]
pre = os.path.join(A, "mix_pre2.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y"] + ins + ["-filter_complex", graph, "-map", "[mix]", "-c:a", "pcm_s24le", pre], check=True)
# two-pass loudnorm to -14 LUFS / -1 dBTP
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", pre, "-af", "loudnorm=I=-14:TP=-1:LRA=11:print_format=json", "-f", "null", "-"],
                   capture_output=True, text=True).stderr
js = json.loads(r[r.rfind("{"):r.rfind("}") + 1])
ln = (f"loudnorm=I=-14:TP=-1:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:"
      f"measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", pre, "-af", ln + ",aresample=48000", "-c:a", "pcm_s24le",
                os.path.join(A, "mix_preview2.wav" if PREVIEW else "mix_master_v2.wav")], check=True)
print("master written; pre-loudnorm:", js["input_i"], "LUFS", js["input_tp"], "dBTP")
