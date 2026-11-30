"""Find where each meme clip's catchphrase lands, so inserts can be trimmed to the punchline.

Usage:  python meme_punchlines.py [memes_folder] [--out punchlines.json]
Default folder: memes/indian memes. Prints each clip with word timings; writes JSON if --out is given.
"""
import os, sys, glob, json
from _common import setup_cuda, load_audio, WHISPER, MEMES
sys.stdout.reconfigure(encoding="utf-8")
folder = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else os.path.join(MEMES, "indian memes")
setup_cuda()
from faster_whisper import WhisperModel
m = WhisperModel(WHISPER, device="cuda", compute_type="float16"); res = {}
for f in sorted(glob.glob(os.path.join(folder, "*.mp4"))):
    segs, _ = m.transcribe(load_audio(f, 16000), word_timestamps=True, vad_filter=False, condition_on_previous_text=False)
    ws = [[round(w.start, 2), round(w.end, 2), w.word.strip()] for s in segs for w in (s.words or [])]
    res[os.path.basename(f)] = ws
    print(f"{os.path.basename(f)}: " + " ".join(f"{w}@{a:.1f}-{b:.1f}" for a, b, w in ws)[:300], flush=True)
if "--out" in sys.argv: json.dump(res, open(sys.argv[sys.argv.index("--out") + 1], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
