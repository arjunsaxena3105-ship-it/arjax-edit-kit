"""MG engine prep: the raw cut + captions -> public/<video> and src/data.json (captions, voice envelope, length).

  tools\\venv\\Scripts\\python prep.py --video "..\\raw cut.mp4" --captions captions.txt [--voice voice.wav]
  tools\\venv\\Scripts\\python prep.py --draft ..\\work\\trA\\words.json > captions.txt      # first draft from Whisper words

captions.txt = "<onset seconds> <word>" pairs; "|" after a word ends the phrase (2-4 words reads best), "*" before a word
makes it a highlight (mint when spoken). Example:
  0.03 Bhai,| 0.40 tum 0.46 bhi 0.66 apne| 0.86 *2400 1.42 rupaye|
Onsets are on the RAW CUT timeline (the video you render over), not the recorder's.

--voice: a clean voice-only track on the same timeline (best, the waveform card follows it). Without it the video's own
audio is used, which means SFX also move the bars.
"""
import argparse, json, os, shutil, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 30


def audio(path, sr=16000):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True, check=True).stdout
    return float(out.strip())


def parse_caps(text, total):
    toks = text.split()
    if len(toks) % 2:
        sys.exit("captions: every word needs an onset ('<seconds> <word>' pairs)")
    caps, cur = [], []
    for i in range(0, len(toks), 2):
        t, w = float(toks[i]), toks[i + 1]
        end = w.endswith("|"); w = w.rstrip("|"); hi = w.startswith("*"); w = w.lstrip("*")
        cur.append({"t": t, "w": w, "hi": hi})
        if end:
            caps.append(cur); cur = []
    if cur:
        caps.append(cur)
    out = []
    for k, ph in enumerate(caps):
        nxt = caps[k + 1][0]["t"] if k + 1 < len(caps) else total
        last = ph[-1]["t"]
        # hold to the next phrase if it follows within 0.6 s (no flicker), else ~0.5 s after the last word
        t1 = nxt if nxt - last < 1.1 else last + 0.55
        out.append({"t0": round(ph[0]["t"], 3), "t1": round(min(t1, total), 3), "words": ph})
    return out


def draft(words_json):
    ws = json.load(open(words_json, encoding="utf-8"))
    out, n = [], 0
    for i, (s, e, w) in enumerate(ws):
        n += 1
        gap = ws[i + 1][0] - e if i + 1 < len(ws) else 9
        brk = n >= 3 or w[-1:] in ",.?!" or gap > 0.35
        out.append(f"{s:.2f} {w}{'|' if brk else ''}")
        if brk:
            n = 0
    print(" ".join(out))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video"); ap.add_argument("--captions"); ap.add_argument("--voice"); ap.add_argument("--draft")
    a = ap.parse_args()
    if a.draft:
        return draft(a.draft)
    if not (a.video and a.captions):
        sys.exit(__doc__)
    total = duration(a.video)
    os.makedirs(os.path.join(HERE, "public"), exist_ok=True)
    edl = json.load(open(os.path.join(HERE, "src", "edl.json"), encoding="utf-8"))
    dst = os.path.join(HERE, "public", edl.get("video", "raw.mp4"))
    if os.path.abspath(a.video) != os.path.abspath(dst):
        shutil.copyfile(a.video, dst)
    sr = 16000
    x = audio(a.voice or a.video, sr)
    if not a.voice:
        print("note: no --voice, using the video's own audio (SFX will move the waveform too)")
    n = int(np.ceil(total * FPS)); env = np.zeros(n)
    for f in range(n):
        c = int(f / FPS * sr); seg = x[max(0, c - 400):c + 400]
        env[f] = float(np.sqrt(np.mean(seg ** 2))) if len(seg) else 0.0
    nz = env[env > 0]
    env = np.clip(env / (np.percentile(nz, 95) + 1e-9 if len(nz) else 1), 0, 1.2)
    caps = parse_caps(open(a.captions, encoding="utf-8").read(), total)
    json.dump({"total": round(total, 3), "env": [round(float(v), 3) for v in env], "caps": caps},
              open(os.path.join(HERE, "src", "data.json"), "w", encoding="utf-8"), ensure_ascii=False)
    print(f"public/{os.path.basename(dst)}  src/data.json: {total:.2f} s, {n} frames, {len(caps)} caption phrases")


if __name__ == "__main__":
    main()
