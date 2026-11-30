"""Re-transcribe source ranges in romanised Hinglish (Latin) for exact caption wording + profanity."""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "tools", "bin"))
sys.stdout.reconfigure(encoding="utf-8")
from _common import setup_cuda, load_audio, WHISPER
setup_cuda()
from faster_whisper import WhisperModel
V = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "work", "stems", "voice48k.wav")
m = WhisperModel(WHISPER, device="cuda", compute_type="float16")
R = [tuple(map(float, a.split("-"))) for a in sys.argv[1:]]
out = {}
for a, b in R:
    x = load_audio(V, 16000, start=a, dur=b - a)
    segs, _ = m.transcribe(x, language="hi", beam_size=5, word_timestamps=True, condition_on_previous_text=False,
        initial_prompt="Bhai yeh kya ho raha hai yaar, chutiya, gaand, bhains ki aankh, khela macha denge, controller kharab hai, haramkhor, laude, bhoot bana denge. Hinglish gaming commentary in Roman script.")
    ws = [[round(a + w.start, 2), round(a + w.end, 2), w.word.strip()] for s in segs for w in (s.words or [])]
    out[f"{a}-{b}"] = ws
    print(f"== {a}-{b}: " + " ".join(f"{w}@{s:.1f}" for s, e, w in ws))
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "work", "retr.json")
old = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
old.update(out); json.dump(old, open(p, "w", encoding="utf-8"), ensure_ascii=False)
