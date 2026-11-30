---
name: asset-library
description: Add or remap the kit's media library - reaction meme clips, meme SFX, Mixkit SFX, green-screen / transition overlays, music, logo - so the engine can use them. Use when someone adds new memes or sounds, says assets are missing, wants to use their own overlay pack, or check_assets.py reports missing files.
---

# Asset library

The engine looks up media through tables in the episode's `edit/` folder (or `tools/editing/episode_engine/`
for the template). Nothing outside these tables is used.

| What | Folder | Table |
|---|---|---|
| reaction memes | `indian memes/` | `MW` in `engine.py`: `"file.mp4": (start, end)` catchphrase window in seconds |
| meme SFX | `sfx/` (flat) | `SFX` in `audio.py`: `"short": "file_without_.mp3"` |
| Mixkit SFX | `sfx/<category>/` | `MK` in `audio.py`, indexed in `sfx/LIBRARY.md`; used as `mkNNNN` |
| overlays | `VEC ASSETS/` | `VECF` in `engine.py`: `name: (path, "green"|"luma", start, dur)` |
| transitions | `VEC ASSETS/` | `TRANS` in `engine.py`: `name: (path, "mask"|"screen", speed)` |
| UI sounds | `VEC ASSETS/sound effect/` | `VSFX_F` in `audio.py` |
| music | `VEC ASSETS/Music/` | `MUSIC` in `edl.py` |
| logo | `VEC ASSETS/Flags/wwm logo.png` | `static_gfx()` in `engine.py` |

## New meme clips

1. Put them in `indian memes/`.
2. `tools\venv\Scripts\python tools\bin\meme_punchlines.py "indian memes" --out work/memes.json` finds where each
   catchphrase is spoken.
3. Add each to `MW` with a window that covers the catchphrase only (start a hair before the first word, end
   just after the last). Watch a frame or two if the clip has a visual gag.

## New SFX

Mixkit: add the line to `sfx/LIBRARY.md` (`category/Name_mkID.mp3`), run `scripts/fetch_mixkit_sfx.py`, add to `MK`.
Others: save as `sfx/NN_Name.mp3` and add a short name to `SFX`. Check loudness with
`tools/bin/audio_stats.py` and set a sensible default gain in the edit list (most meme SFX sit at −10 to −14 dB).

## Using someone else's overlay pack

Do not rename their files by hand. List what they have, pick the closest match for each `VECF` / `TRANS` entry
(green hand gestures, arrows, loading spinner, ink / paper-tear mattes, flash, film burn), and update the paths.
Test one: `python run.py <segment index>` on a block that uses it and look at a frame.

Always finish with `scripts/check_assets.py` and tell the user what is still missing.

Licences: never commit media to git (the `.gitignore` blocks it). Mixkit files are free to use in videos but
must not be re-shared as a pack.
