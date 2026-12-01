"""Pick the best voice take per line by listening back: transcribe every take (Whisper), keep the most expressive
take whose words match the script, then rebuild vo.wav / vo.json. Run with the KIT venv (not the voice venv).

Usage:  python voice_pick.py <script.txt> <out_dir> [--lang hi] [--min-sim 0.75]
Prints each take's word match (0-1) and the chosen one. Lines with no take above --min-sim are flagged: regenerate
them (voice.py --only N --takes 4) or rephrase.
"""
import sys as _s; _s.stdout.reconfigure(encoding="utf-8", errors="replace")
import os, sys, glob, json, re, subprocess, difflib
import numpy as np
from _common import setup_cuda, load_audio, WHISPER, write_wav

arg = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
script, out = sys.argv[1], sys.argv[2]; lang = arg("--lang", "hi"); min_sim = float(arg("--min-sim", 0.75))
lines = [l.strip() for l in open(script, encoding="utf-8") if l.strip() and not l.startswith("#")]
setup_cuda()
from faster_whisper import WhisperModel
model = WhisperModel(WHISPER, device="cuda", compute_type="float16")
norm = lambda t: re.sub(r"[^\w\s]", " ", t.lower()).split()

def expressiveness(x, sr=24000):
    hop, n = int(sr * 0.02), int(sr * 0.04); f0 = []
    for i in range(0, len(x) - n, hop):
        fr = x[i:i + n] * np.hanning(n)
        if np.sqrt((fr ** 2).mean()) < 0.01: continue
        ac = np.correlate(fr, fr, "full")[n - 1:]; lo, hi = sr // 400, sr // 70; k = lo + int(np.argmax(ac[lo:hi]))
        if ac[k] > 0.3 * ac[0]: f0.append(sr / k)
    return float(np.std(12 * np.log2(np.array(f0) / np.median(f0)))) if len(f0) > 10 else 0.0

SR = 24000; pieces, meta, t, flagged = [], [], 0.0, []
for n, line in enumerate(lines):
    if line.startswith("pause"):
        d = float(line.split()[1]); pieces.append(np.zeros(int(SR * d), np.float32)); t += d; continue
    emo, lg, text = [p.strip() for p in line.split("|", 2)]
    takes = sorted(glob.glob(os.path.join(out, f"line_{n:02d}_t*.wav"))) or [os.path.join(out, f"line_{n:02d}.wav")]
    best = None
    for f in takes:
        x = load_audio(f, SR)
        # the script as Whisper's spelling hint: a correct take then spells like the script (incl. transliterated
        # English), while missing / extra / garbled words still show up as mismatches
        heard = " ".join(s.text for s in model.transcribe(load_audio(f, 16000), language=lg, beam_size=5,
                                                          initial_prompt=text)[0])
        sim = difflib.SequenceMatcher(None, norm(text), norm(heard)).ratio()
        dur = len(x) / SR; exp = 0.072 * len(text.replace(" ", ""))      # ~speech length of the line
        over = max(0.0, dur / exp - 1.35)                                # runaway tails / long silences
        e = expressiveness(x); score = (sim >= min_sim) * 10 + sim * 6 + e * 0.25 - 6 * over
        print(f"line {n:02d} {os.path.basename(f)}: match {sim:.2f} expr {e:4.2f} {dur:4.1f}s/{exp:3.1f}s | {heard.strip()[:60]}")
        if best is None or score > best[0]: best = (score, x, f, sim)
    if best[3] < min_sim: flagged.append(n)
    print(f"  -> {os.path.basename(best[2])}")
    x = best[1]; d = len(x) / SR; write_wav(os.path.join(out, f"line_{n:02d}.wav"), x, SR)
    meta.append(dict(n=n, start=round(t, 3), end=round(t + d, 3), emotion=float(emo), lang=lg, text=text, match=round(best[3], 2)))
    pieces += [x, np.zeros(int(SR * 0.12), np.float32)]; t += d + 0.12
raw = os.path.join(out, "vo_raw.wav"); write_wav(raw, np.concatenate(pieces), SR)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af",
                "highpass=f=70,equalizer=f=180:t=q:w=1:g=1.5,equalizer=f=3500:t=q:w=1.2:g=2,"
                "acompressor=threshold=-20dB:ratio=2.5:attack=6:release=90,loudnorm=I=-16:TP=-1.5",
                "-ar", "48000", os.path.join(out, "vo.wav")], check=True)
json.dump(meta, open(os.path.join(out, "vo.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"done: {t:.1f}s" + (f"  FLAGGED lines {flagged}: regenerate or rephrase" if flagged else "  all lines match"))
