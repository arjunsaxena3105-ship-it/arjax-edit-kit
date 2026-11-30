import os, sys, glob, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "tools", "bin"))
sys.stdout.reconfigure(encoding="utf-8")
from _common import setup_cuda, load_audio, WHISPER
setup_cuda()
from faster_whisper import WhisperModel
m = WhisperModel(WHISPER, device="cuda", compute_type="float16"); out = {}
for f in sorted(glob.glob(os.path.join(os.environ.get("RECAP_DIR", "."), "*.mp4"))):  # set RECAP_DIR to the previous episode Shorts folder
    a = load_audio(f, 16000, dur=16)
    segs, _ = m.transcribe(a, language="hi", word_timestamps=True, initial_prompt="Hinglish gaming. Bhai, yaar.")
    ws = [[round(w.start, 2), round(w.end, 2), w.word.strip()] for s in segs for w in (s.words or [])]
    out[os.path.basename(f)] = ws; print(os.path.basename(f)[14:-4], " ".join(f"{w}@{s:.1f}-{e:.1f}" for s, e, w in ws))
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "work", "recap_words.json"), "w", encoding="utf-8"), ensure_ascii=False)
