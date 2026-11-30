---
name: asset-library
description: Register the creator's own media with the kit's engine - reaction clips, sound effects, green-screen / transition overlays, music, logo - so edits can use them. Use when someone adds new clips or sounds, says assets are missing, wants to use an overlay pack they downloaded, or check_assets.py reports missing files.
---

# Asset library

The kit ships with **no media**. Everything here is the user's own files. Read `docs/ASSETS.md`
for what each folder is for and where to get files safely.

The engine only uses media listed in these tables, in the episode's `edit/` folder (or
`tools/editing/episode_engine/` for the template):

| What | Folder | Table |
|---|---|---|
| reaction clips | `indian memes/` (folder name is fixed; any language works) | `MW` in `engine.py`: `"file.mp4": (start, end)` window in seconds |
| sound effects | `sfx/` | `SFX` in `audio.py`: `"shortname": "file_without_.mp3"` |
| overlays | `VEC ASSETS/` | `VECF` in `engine.py`: `name: (path, "green"|"luma", start, dur)` |
| transitions | `VEC ASSETS/` | `TRANS` in `engine.py`: `name: (path, "mask"|"screen", speed)` |
| UI sounds | `VEC ASSETS/sound effect/` | `VSFX_F` in `audio.py` |
| music | `VEC ASSETS/Music/` | `MUSIC` in `edl.py` |
| logo | `VEC ASSETS/Flags/` | `static_gfx()` in `engine.py` (point it at the user's logo file) |

## Register new reaction clips

1. The user puts them in `indian memes/`.
2. `tools\venv\Scripts\python tools\bin\meme_punchlines.py "indian memes" --out work/memes.json` finds where the
   spoken line in each clip is.
3. Add each to `MW` with a window that covers just the line (start a hair before the first word, end just after
   the last). Look at a frame or two if the clip's joke is visual.

Write the user's real tables into `assets_local.py` next to `engine.py` (git-ignored; it overrides the neutral
examples), never into the public engine files.

## Register new sound effects

Save as `sfx/NN_Name.mp3` (e.g. `sfx/01_Boom.mp3`) and add a short name to `SFX` (e.g. `"boom": "01_Boom"`).
Check loudness with `tools/bin/audio_stats.py` and set a sensible default gain in the edit list (most short
SFX sit around −10 to −14 dB).

## Use an overlay pack the user downloaded

Do not rename their files by hand. List what they have, pick the closest match for each `VECF` / `TRANS` entry
(hand gestures, arrows, loading spinner, ink / paper-tear mattes, flash, film burn), and update the paths.
Remove entries they have nothing for, and don't use those names in the edit list. Test one:
`python run.py <segment index>` on a block that uses it and look at a frame.

## Finish

Run `scripts/check_assets.py` and tell the user what is registered and what is still missing.

## Rights

Only register files the user made, bought or downloaded under a licence that allows use in videos (and
monetised videos, if their channel is monetised). If they are unsure where a file came from, say so and suggest
a replacement. Never commit media to git (the kit's `.gitignore` blocks it) and never re-share packs.
