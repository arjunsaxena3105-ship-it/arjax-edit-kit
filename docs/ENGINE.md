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

## Reels engine (9:16)

`tools/editing/reels_engine/render.py` + `edl.py` (talking head) and `montage/render.py` (many clips).

```
Reel N/
  raw clip.mov   shots/ (screenshots, page captures)   reference/ (reels to match)
  work/words.json                      tools/bin/transcribe.py <raw> "Reel N/work" --lang en --roman
  edit/  edl.py render.py              copy of tools/editing/reels_engine/
    work/edl/  shot00.mp4 ... base.mp4 mix.wav still_*.jpg
  Reel.mp4
```

`render.py` steps:

1. **Shots** — each `SHOTS` entry is cut from the raw (frame-accurate), cropped to the 9:16 picture (`CROP`),
   denoised, scaled to 1080x1920 (Lanczos), given an eased punch-in zoom (`z`), a decaying shake, the `LOOK`
   grade and a light sharpen. NVENC, 3 in parallel. An end card freezes the last frame, blurs and darkens it.
2. **Audio** — the kept `RANGES` of the voice (10 ms fades), high-pass, denoise, presence EQ, compressor,
   `BLEEPS` muted + 1 kHz tone, `SFX` (optional max length), `MUSIC` bed under the voice and up on the end
   card, limiter, two-pass loudnorm to -14 LUFS / -1.2 dBTP.
3. **Overlay pass** — every frame of captions and cards is drawn in Python (PIL) at 30 fps and piped straight
   into the final encode over the 60 fps base. Captions: chunks from word indices, the active word on an accent
   box, keywords in yellow, pop-in. Cards: back-out pop, fade-out, optional bob.

Times in `edl.py` are source times; `O()` maps them onto the cut timeline, and `("end", x)` addresses the end
card. **Colour**: `AUTO_WB` measures the face box in 3 frames per shot and pulls it toward a natural skin ratio
(fixes RGB / mixed lighting that changes over time), `KEY` lifts the face through a soft oval mask (virtual key
light), then `LOOK` (contrast curve, vibrance, CAS sharpening, vignette). Per shot: `wb=` manual override.

**PiP layout**: `pip=True` puts big full-frame cards on the backdrop and the face in a rounded bubble bottom-right.

**Music from a reference**: separate the reference reel with `tools/bin/separate_voice.py`, use its `game48k.wav`
as `MUSIC.file`, and line its hit up with your hook using `parts`.

**Fit layout** (`FIT = True` or per shot `fit=True`): the whole 16:9 frame centred on a blurred 9:16 fill, for
gameplay and cinematics; per-shot `crop=` picks a different slice of the source instead. Timed captions:
`CAPS` entries can be `(start_s, end_s, "text")` instead of word indices (for VO from `voice.py` or mixed-script
transcripts). Example gameplay Shorts: `tools/editing/reels_engine/gameplay_short/`.

**Split layout**: shots with `split=True` move the face into the bottom panel (below `SPLIT_Y`, crop from
`SPLIT_FACE_Y`) over a GitHub-dark backdrop (or `SPLIT_BG` image), so cards never cover the face; captions move
to `SPLIT_CAP_Y`. Any card takes `scale`.

Card kinds: `title`, `pill`, `repo`, `terminal`, `folder`, `progress`, `chips`, `badge2`, `emoji`,
`image` (`path`, `width`, `url` for a browser bar, `label`), `scroll` (tall page capture scrolled over the card's
life: `view_h`, `s=(from, to)`), `cta` (`word`, `line`, `rows`), `kinetic` (big titles: `lines=[(text, src_time, size, colour)]`, letters slam in
one by one with an RGB-split glitch, `stagger`). Variants: write `edl_v2.py` with `from edl import *` and override
what changes, render with `render.py --edl edl_v2` (own work folder, own OUT) to compare versions side by side.

## Cinematic engine (16:9 films cut to a song)

`tools/editing/cinematic_engine/cine.py` + `edl.json` (start from `edl.example.json`; skill: `cinematic-edit`).
Many camera clips + one song → a graded, beat-cut film. The edit list is JSON in **song seconds**:

| field | meaning |
|---|---|
| `footage`, `song` | clip folder and track (relative to the edl file or absolute) |
| `song_in`, `audio_out`, `video_out` | slice of the song the film uses |
| `size`, `fps`, `denoise` | default `[1920, 1080]`, 24, `hqdn3d=3:2.5:8:7` |
| `segments[]` | `a`, `b` (on screen), `clip` (file name, extension optional), `src`, `speed`, `look`, `cx`/`cy`/`z` `[start, end]`, `flash`, `punch`, `shake`, `pulses`, `leak`, `rays`, `target` / `expo`, `satm`, `dn`, `fade_out` |
| `looks` | optional overrides / new looks (`wb`, `sh`, `hi` BGR tints, `sat`, `con`, `gam`, `rays`, `hal`) |

Anything outside a segment is pure black: put segments only inside the song's sound windows
(`tools/bin/silences.py`) and start them on beats (`tools/bin/beats.py`).

**Quality path** (why night footage doesn't pixelate): each segment streams 16-bit RGB straight from the camera
original with ffmpeg. HDR (HLG / PQ, e.g. iPhone) gets a temporal denoise, then a mobius tone map that keeps
highlights; SDR is converted at 16 bit. Exposure is raised only after that (auto, toward `target` mean luma),
and the whole grade runs in float32: white balance and split tints, contrast, filmic shoulder, luma sharpening,
halation + bloom, god rays, flash / light leak, vignette, matte, fine full-resolution grain (also dithers the
8-bit encode). Reframing is Lanczos; portrait (rotated) clips are detected and fill the frame. `speed` > ~1.35
blends frames like a 180° shutter; slow motion should come from 60 fps clips. Encode: x264 CRF 13, film tune,
BT.709, AAC 320k.

**God rays**: a radial blur of the frame's own highlights toward the light source (`rays.x`, `rays.y` in output
px), masked to the area around it (`reach`) and screened in the look's ray colour, so a person walking through
the light blocks the beams.

QC: `cine.py edl.json qc.jpg --stills t1,t2,...` (contact sheet at song times), `--crop` for full-size PNGs.
Helpers: `tools/bin/contact_sheet.py` (labelled sheets of every clip, HDR tone mapped, `--from/--to/--step`
to find exact frames), `tools/bin/silences.py` (silences, stabs, sound windows).

## MG engine (Remotion motion graphics over a raw cut)

`tools/editing/mg_engine/` (skill `mg-edit`): renders the finished reel in one pass from the raw cut + `src/edl.json`
(layout face / split / full, scenes, every word and time) + `src/data.json` (captions and voice envelope from `prep.py`).
Scene types: hook, list, slides, app, dial, doc, table, voice, share, plus a money-notes overlay; five are adapted
video-shotcraft cards (Apache-2.0). Needs Node 18+; `npm install` once per folder. Full reference in its README.

Measured (Ryzen 5 9600X, 12 threads): full 50 s 1080×1920 render 56-78 s; a still ~10 s; first render in a new folder
~4 min (Chrome headless download). A `--scale=0.4` check render took 52 s (decode-bound), still far quicker than 20+ stills.

