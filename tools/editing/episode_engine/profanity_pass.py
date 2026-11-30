"""Second whisper pass biased toward profanity (Latin Hinglish prompt) to raise recall for the censor list.
Usage: profanity_pass.py <voice48k.wav> <out_words.json>"""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "tools", "bin"))
from _common import setup_cuda, load_audio, WHISPER
setup_cuda()
from faster_whisper import WhisperModel
audio = load_audio(sys.argv[1], 16000)
m = WhisperModel(WHISPER, device="cuda", compute_type="float16")
segs, _ = m.transcribe(audio, language="hi", beam_size=5, word_timestamps=True, vad_filter=True,
                       vad_parameters=dict(min_silence_duration_ms=300), condition_on_previous_text=False,
                       initial_prompt="Bhai gaming gaali: bhenchod, behenchod, madarchod, chutiya, gaand, gand lag jayegi, lode, lavde, lauda, maar lenge, bsdk, fuck, fucking. Yaar kya kar raha hai.")
ws = [[round(w.start, 2), round(w.end, 2), w.word.strip()] for s in segs for w in (s.words or [])]
json.dump(ws, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False); print("words", len(ws))
