"""Voiceover with emotion, in a cloned voice (Chatterbox by Resemble AI, MIT; runs locally on the GPU).

Run with the voice venv (setup: see .claude/skills/voiceover/SKILL.md):
    tools\\voice-venv\\Scripts\\python tools\\bin\\voice.py --ref voice\\me.wav --script vo.txt --out work\\vo
    tools\\voice-venv\\Scripts\\python tools\\bin\\voice.py --ref voice\\me.wav --text "..." --lang hi --emotion 0.8 --out work\\line

--ref      8-15 s of the speaker alone (clean, natural, same energy you want). Only clone a voice with its owner's consent.
--script   one line per take:  emotion | lang | text     e.g.  0.9 | hi | भाई, अस्सी मिनट की रिकॉर्डिng...
           emotion 0.3 calm .. 0.6 lively .. 0.9 hype / shocked .. 1.2 over the top. lang: hi, en (or any listed below).
           Hinglish: write it in Devanagari with lang hi (English words transliterated, e.g. क्लॉड कोड); pure English lines use en.
           A line "pause 0.4" inserts silence.
--takes N  generate N takes per line and keep the most expressive one that is not garbled (default 2).
--only 3,6 regenerate just these line numbers (others keep their existing line_XX.wav).
All takes are kept as line_XX_tK.wav; then run voice_pick.py (kit venv) to transcribe every take and keep the
most expressive one whose words match the script, which also rebuilds vo.wav / vo.json.
Writes <out>/line_XX.wav, <out>/vo.wav (all lines joined, -16 LUFS, light EQ) and <out>/vo.json with each line's
start / end in vo.wav (use them to time captions and cuts).
"""
import sys as _s; _s.stdout.reconfigure(encoding="utf-8", errors="replace")
import os, sys, json, subprocess
import numpy as np

arg = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
ref, out = arg("--ref"), arg("--out", "vo_out"); takes = int(arg("--takes", 2))
os.makedirs(out, exist_ok=True)
if arg("--script"):
    lines = [l.strip() for l in open(arg("--script"), encoding="utf-8") if l.strip() and not l.startswith("#")]
else:
    lines = [f"{arg('--emotion', 0.6)} | {arg('--lang', 'hi')} | {arg('--text')}"]

import torch, torchaudio as ta
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
dev = "cuda" if torch.cuda.is_available() else "cpu"
model = ChatterboxMultilingualTTS.from_pretrained(device=torch.device(dev))
SR = model.sr

def expressiveness(w):
    """pitch movement (semitone std of voiced frames) + loudness movement: higher = more emotional delivery"""
    x = w.squeeze().cpu().numpy(); hop = int(SR * 0.02); n = int(SR * 0.04)
    f0, rms = [], []
    for i in range(0, len(x) - n, hop):
        fr = x[i:i + n] * np.hanning(n); r = np.sqrt((fr ** 2).mean()); rms.append(r)
        if r < 0.01: continue
        ac = np.correlate(fr, fr, "full")[n - 1:]; lo, hi = int(SR / 400), int(SR / 70)
        k = lo + int(np.argmax(ac[lo:hi]))
        if ac[k] > 0.3 * ac[0]: f0.append(SR / k)
    st = np.std(12 * np.log2(np.array(f0) / np.median(f0))) if len(f0) > 10 else 0.0
    rr = np.array(rms); rv = np.std(20 * np.log10(rr[rr > 0.01])) if (rr > 0.01).sum() > 10 else 0.0
    return st + 0.15 * rv

def trim(w, thr=0.012):
    x = w.squeeze(); idx = (x.abs() > thr).nonzero()
    if len(idx) == 0: return w
    a = max(0, int(idx[0]) - int(0.04 * SR)); b = min(len(x), int(idx[-1]) + int(0.08 * SR))
    return w[..., a:b]

only = {int(v) for v in arg("--only").split(",")} if arg("--only") else None
pieces, meta, t = [], [], 0.0
for n, line in enumerate(lines):
    if only is not None and n not in only and not line.startswith("pause"):
        w, sr = ta.load(os.path.join(out, f"line_{n:02d}.wav")); emo, lang, text = [p.strip() for p in line.split("|", 2)]
        d = w.shape[-1] / SR; meta.append(dict(n=n, start=round(t, 3), end=round(t + d, 3), emotion=float(emo), lang=lang, text=text))
        pieces.append(w); pieces.append(torch.zeros(1, int(SR * 0.12))); t += d + 0.12; continue
    if line.startswith("pause"):
        d = float(line.split()[1]); pieces.append(torch.zeros(1, int(SR * d))); t += d; continue
    emo, lang, text = [p.strip() for p in line.split("|", 2)]
    emo = float(emo)
    cfg = 0.5 if emo < 0.7 else 0.35 if emo < 1.0 else 0.25    # lower cfg = slower, more dramatic pacing at high emotion
    best = None
    for k in range(takes):
        w = model.generate(text, language_id=lang, audio_prompt_path=ref, exaggeration=emo, cfg_weight=cfg,
                           temperature=0.8 + 0.05 * k)
        w = trim(w.cpu()); e = expressiveness(w); dur = w.shape[-1] / SR
        ok = 0.25 * len(text.split()) < dur < 1.2 * len(text.split()) + 1.5   # reject garbled / runaway takes
        score = e if ok else e - 100
        ta.save(os.path.join(out, f"line_{n:02d}_t{k}.wav"), w, SR)
        print(f"line {n:02d} take {k}: {dur:5.2f}s expressiveness {e:5.2f}{'' if ok else '  (rejected: length)'}")
        if best is None or score > best[0]: best = (score, w)
    w = best[1]; p = os.path.join(out, f"line_{n:02d}.wav"); ta.save(p, w, SR)
    d = w.shape[-1] / SR; meta.append(dict(n=n, start=round(t, 3), end=round(t + d, 3), emotion=emo, lang=lang, text=text))
    pieces.append(w); pieces.append(torch.zeros(1, int(SR * 0.12))); t += d + 0.12

raw = os.path.join(out, "vo_raw.wav"); ta.save(raw, torch.cat(pieces, dim=-1), SR)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af",
                "highpass=f=70,equalizer=f=180:t=q:w=1:g=1.5,equalizer=f=3500:t=q:w=1.2:g=2,"
                "acompressor=threshold=-20dB:ratio=2.5:attack=6:release=90,loudnorm=I=-16:TP=-1.5",
                "-ar", "48000", os.path.join(out, "vo.wav")], check=True)
json.dump(meta, open(os.path.join(out, "vo.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"done: {len(meta)} lines, {t:.1f}s -> {os.path.join(out, 'vo.wav')}")
