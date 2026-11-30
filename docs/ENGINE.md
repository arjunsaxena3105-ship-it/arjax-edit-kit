# How the engine works

Everything is plain Python + ffmpeg. No editor timeline: the **edit list (`edl.py`) is the timeline**, written
in source timestamps. Claude writes and revises that file; the scripts render it.

## Pipeline

```
raw recording (.mov/.mkv/.mp4)
  │  tools/bin/separate_voice.py      → work/stems/voice48k.wav + game48k.wav   (MDX-Net Kim_Vocal_2, GPU)
  │  tools/bin/verify_separation.py   → checks the split (>15 dB voice/game, no leakage)
  │  tools/bin/transcribe.py          → work/trA/transcript.txt + words.json    (Whisper large-v3-turbo, word timings)
  │  edit/profanity_pass.py           → extra Whisper pass tuned to catch swear words (Hindi included) for the bleep list
  │  edit/sheets.py                   → contact sheets of the raw (one frame every N s) to see what happens
  ▼
edit/edl.py      ← the edit list: blocks, captions, memes, SFX, zooms, bleeps, music
  │  python edl.py                    → prints length per act + overlap / anchor warnings
  │  python capcheck.py               → every caption next to the words actually spoken (sync check)
  │  python run.py [--list|i ...]     → renders each segment to edit/segments/ (NVENC 1080p60, parallel; JOBS=3)
  │  python audio.py                  → builds the mix: voice EQ/denoise, game ducking, SFX, memes, bleeps, music, −14 LUFS
  │  python assemble.py               → <Episode folder>/<name>_edit.mp4
  ▼
QC (docs/QC_CHECKLIST.md) → where.py 12:34 maps an output time back to the source + nearby words for fixes
```

Re-running is incremental: `run.py` only re-renders segments whose settings changed (hash in the file name),
so a revision is "edit `edl.py`, run `run.py`, `audio.py`, `assemble.py`".

## Folder layout per episode

```
Episode 5/
  episode 5 raw clip.mov     raw recording (the engine picks the biggest video with "raw" in its name, or set $env:RAW)
  edit/                      copy of tools/editing/episode_engine/  (engine.py, edl.py, run.py, audio.py, ...)
    graphics/ segments/ audio/   generated
  work/
    stems/voice48k.wav game48k.wav
    trA/words.json transcript.txt
  shorts/                    shorts3.py + shorts_list3.py (from tools/editing/ep3_engine) + outputs
```

The engine finds the asset libraries two levels up (`../../sfx`, `../../indian memes`, `../../VEC ASSETS`), so
episode folders must sit in the repo root next to them.

## Edit list vocabulary (`edl.py`)

All times are **absolute seconds in the raw recording**. `A` is the source id (add `B` etc. in `engine.SRC` for
multi-file episodes).

```python
blk(A, a, b, tight=1.0, g="warm", fx=[...], cap=[...], sfx=[...], meme=[...], fun=[...], vec=[...], pip=[...], ...)
```

| Field | Meaning |
|---|---|
| `a, b` | block start/end in the source. Edges auto-snap out of speech (cap 7 s; `snapcap=`, `nosnap=True`) |
| `tight` | silences longer than this (s) are cut inside the block; `0` keeps everything |
| `g` | colour grade: `base`, `warm`, `night`, `cold`, `gold`, `teaser`, `menu`, `none` |
| `fx` | `letterbox`, `bw`, `fadein`, `fadeout`, `flashin`, `shake`, or a transition: `ink`, `ink3`, `ink5`, `tear`, `tear2`, `flash`, `flash2`, `burn` |
| `cap` | captions `(t, dur, text, style)`; helpers `S()` Impact subtitle, `L()` lowercase aside, `G()` purple glow, `HUD()` game-HUD text, `CNT()` counter. `*word*` = yellow highlight. Speech captions snap to the voice onset |
| `sfx` | `(t, name, gain_db[, dur])`; name = short name from `audio.py` that you registered (see `docs/ASSETS.md`) |
| `meme` | `(t, file, gain_db)`: cut away to the meme at `t` (put `t` right after the punchline); plays its `MW` window |
| `fun` | `F(t, dur, zoom, cx, cy)`: B&W + eased zoom punchline beat, auto-extended to the end of the spoken line |
| `punch` | `(t, zoom, cx, cy)` quick punch-in |
| `freeze` | `(t, dur, opts)` freeze frame |
| `vec` | `(t, dur, name, x, y, w)`: overlay from `VECF` (green-screen hands, arrows, loading, money rain, like button) |
| `pip` | `(t, meme, dur, pos, gain)`: meme picture-in-picture while gameplay keeps running |
| `keep` | `[(s, e), ...]` ranges that silence-trimming must not cut |
| `vg` | per-block voice gain (dB) |

Other building blocks: `card(text, dur, sfx, style)` black text card (`CT()` = card + drum hit),
`S_meme(file, gain)` stand-alone meme, `ff(A, a, b, speed)` fast-forward with the run SFX, `AFML()` "A Few
Moments Later". `BLEEPS = {"A": [[s, e], ...]}` lists censor ranges; `MUSIC = [...]` lists music beds.

`edl.py` is a template with a short placeholder example. For a new video, keep the helpers at the top and
replace the TEASER / RECAP / TITLE / ACT lists.

## Asset tables

The engine ships with neutral example tables (`MW` in `engine.py`; `SFX`, `VSFX_F`, `MK` in `audio.py`).
Your real ones go in `assets_local.py` next to `engine.py`, which overrides them and is git-ignored. See
`docs/ASSETS.md`.

## Shorts renderer

`tools/editing/ep3_engine/` holds the **Shorts renderer** (`shorts3.py`, the `shorts_list3.py` template,
`audio_maps.py`) and `qc_sheets.py`. It imports the episode engine from `Episode N/edit/`.

## Requirements baked into the code

- Windows fonts from `C:/Windows/Fonts/` (`impact.ttf`, `seguisb.ttf`, `segoeuib.ttf`).
- NVIDIA GPU: rendering uses `h264_nvenc`; Whisper and separation use CUDA. For a non-NVIDIA machine, swap
  `h264_nvenc` for `libx264` in `engine.py` (`build()`), much slower but works.
