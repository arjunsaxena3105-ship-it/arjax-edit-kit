# tools/

```
tools/
├─ venv/                 created by setup.ps1 (faster-whisper, onnxruntime-gpu, numpy, pillow, CUDA 12 wheels)
├─ models/               downloaded by setup.ps1 (Whisper large-v3-turbo, Kim_Vocal_2.onnx)
├─ bin/                  command-line tools (below)
└─ editing/
   ├─ episode_engine/    latest engine (EP4): copy into Episode N/edit/ for every new episode
   ├─ ep3_engine/        EP3 engine + the Shorts renderer (shorts3.py) + qc_sheets.py
   └─ ep2_engine/        first engine (kept for reference)
```

Run everything with `tools\venv\Scripts\python <script> <args>`.

## bin/

| Tool | What it does | Usage |
|---|---|---|
| `separate_voice.py` | Splits the recording into `voice48k.wav` (mic + NPC speech) and `game48k.wav` (music + SFX). ~5 min per 70 min on an RTX GPU. | `separate_voice.py <recording> <out_dir>` |
| `verify_separation.py` | Checks the split: voice vs game level (want >15 dB), leakage, exact reconstruction. | `verify_separation.py <out_dir> [words.json]` |
| `transcribe.py` | Whisper turbo on the GPU. Writes `transcript.txt` and word-level `words.json`. | `transcribe.py <recording or voice48k.wav> <out_dir> [--lang hi]` |
| `words_lookup.py` | Prints exact word times in a range, for frame-exact cuts and caption timing. | `words_lookup.py words.json 2:20-3:05 17:10-18:35` |
| `audio_stats.py` | Diagnoses mic audio: loudness spread, clipping, tone balance, hum. | `audio_stats.py <recording>` |
| `match_reference.py` | Analyses a reference edit: which source moments it keeps, which memes/SFX it uses and when. | `match_reference.py <reference> <recording>` |
| `meme_punchlines.py` | Finds where each meme's catchphrase lands, so inserts are trimmed to the punchline. | `meme_punchlines.py [folder] [--out file.json]` |
| `map_final.py` | Maps a finished export back to source timestamps. | see the file header |

## Notes

- **GPU:** `_common.setup_cuda()` loads CUDA 12 / cuDNN 9 DLLs from the `nvidia-*` pip wheels in the venv, or from
  DaVinci Resolve if it is installed.
- **Speed:** separation uses `cudnn_conv_algo_search=HEURISTIC`; the default was ~40× slower on an RTX 5060.
- **onnxruntime-gpu is pinned to 1.22.0**: newer builds need CUDA 13.
- **OneDrive:** keep the kit outside a synced folder if you can; the venv + models are ~2.3 GB.
