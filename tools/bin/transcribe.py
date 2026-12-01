"""Transcribe a recording (any language; Hindi/Hinglish tuned) on the GPU with Whisper large-v3-turbo.

Usage:  python transcribe.py <video_or_audio> <out_dir> [--lang hi|en|...] [--roman] [--prompt "names, jargon"] [--cpu]
        --roman   Hindi/Hinglish speech written in Roman letters (what Reels / Shorts captions use)
Writes: <out_dir>/transcript.txt   one line per phrase  [hh:mm:ss.ss - hh:mm:ss.ss] text
        <out_dir>/words.json       [[start, end, word], ...]  (word-level timings for frame-exact cuts)
"""
import os, sys, json, time
from _common import setup_cuda, load_audio, WHISPER

src, out = sys.argv[1], sys.argv[2]
lang = sys.argv[sys.argv.index("--lang") + 1] if "--lang" in sys.argv else "hi"
roman = "--roman" in sys.argv
extra = sys.argv[sys.argv.index("--prompt") + 1] if "--prompt" in sys.argv else ""
if roman:   # decoding as English with a Roman-Hinglish prompt keeps the Hindi words, spelled in Latin script
    lang, prompt = "en", "Bhai, agar tum video edit kar rahe ho, toh yaar matlab bas ek baar dekh lena. "
else:
    prompt = "Hinglish commentary. Bhai, yaar, kya, matlab, okay, wait. "
device = "cpu" if "--cpu" in sys.argv else "cuda"
os.makedirs(out, exist_ok=True); setup_cuda()
from faster_whisper import WhisperModel

audio = load_audio(src, 16000)
model = WhisperModel(WHISPER, device=device, compute_type="float16" if device == "cuda" else "int8")
t0 = time.time()
segs, _ = model.transcribe(audio, language=lang, beam_size=5, word_timestamps=True, vad_filter=True,
                           vad_parameters=dict(min_silence_duration_ms=300), condition_on_previous_text=roman,
                           initial_prompt=prompt + extra)
hms = lambda t: "%02d:%02d:%05.2f" % (t // 3600, t % 3600 // 60, t % 60)
words = []
with open(os.path.join(out, "transcript.txt"), "w", encoding="utf-8") as f:
    for s in segs:
        f.write(f"[{hms(s.start)} - {hms(s.end)}] {s.text.strip()}\n")
        words += [[round(w.start, 2), round(w.end, 2), w.word.strip()] for w in (s.words or [])]
json.dump(words, open(os.path.join(out, "words.json"), "w", encoding="utf-8"), ensure_ascii=False)
print(f"done: {len(words)} words in {time.time() - t0:.0f}s -> {out}")
