---
name: episode-edit
description: Edit a long gameplay / commentary recording into a finished YouTube episode with the kit's engine - voice separation, transcription, teaser, meme and SFX comedy beats, B&W punchline zooms, captions, bleeps, music, 1080p60 export. Use when someone says "edit episode N", drops a raw recording, asks for a gaming video edit in this style, or sends revision notes on an episode.
---

# Episode edit

Read `docs/STYLE.md` (the creator's taste), `docs/QC_CHECKLIST.md` and `docs/ENGINE.md` before starting. Those
override anything generic you would do.

## 0. Get the brief

Ask only what you cannot find: which raw file(s), the episode number and title, anything that must be in or
out, the previous episode (for a recap), target length if they care. If they give a reference edit, analyse it
with `tools/bin/match_reference.py <reference> <raw>` and match its pacing.

## 1. Set up the episode folder

```
Episode N/                    raw recording here (name it "... raw ....mov", or set $env:RAW)
Episode N/edit/   ← copy of tools/editing/episode_engine/*
Episode N/work/
```

Python for everything: `tools\venv\Scripts\python` (absolute path from the episode folder: `..\..\tools\venv\Scripts\python`).

## 2. Prep (run long steps in the background)

1. `tools/bin/separate_voice.py "<raw>" "Episode N/work/stems"` (~5 min per 70 min on an RTX card)
2. `tools/bin/verify_separation.py "Episode N/work/stems"` — want >15 dB voice vs game. If it fails, transcribe the raw mix instead and say so.
3. `tools/bin/transcribe.py "Episode N/work/stems/voice48k.wav" "Episode N/work/trA"` (add `--lang hi` for Hinglish)
4. `edit/profanity_pass.py work/stems/voice48k.wav work/trA/profanity_words.json` for the bleep list.
5. `edit/sheets.py 15` → contact sheets of the raw so you can SEE what happens (look at them).
6. `tools/bin/audio_stats.py "<raw>"` if the mic sounds off.

## 3. Storyboard, then edit list

1. Read the transcript end to end. Write a short storyboard (teaser beats, recap, acts, serious stretches,
   every comedic beat with its punchline time) and show it to the user if the brief was loose.
2. Rewrite `edit/edl.py`: keep the helper section at the top, replace TEASER / RECAP / TITLE / ACT lists and
   `BLEEPS` / `MUSIC`. Use `tools/bin/words_lookup.py work/trA/words.json 12:10-13:40` for exact word times:
   captions, memes, SFX and bleeps land ON delivery, never before the line.
3. Only use assets that exist (`scripts/check_assets.py "Episode N/edit"`). New meme or SFX files → `asset-library` skill.
4. `python edl.py` → fix every OVERLAP / ANCHOR OUTSIDE warning. `python capcheck.py > ../work/capcheck.txt` → fix every flagged caption.

## 4. Render

From `Episode N/edit/`: `python run.py` (background; `JOBS=3` parallel NVENC), then `python audio.py`, then
`python assemble.py` → `Episode N/Episode_N_edit.mp4`. For revisions re-run the same three; only changed
segments re-render.

## 5. QC gate (mandatory)

Run every point of `docs/QC_CHECKLIST.md` (the `episode-qc` skill). Fix what fails, re-render, re-check. Only
then hand over: path, runtime, loudness, a short list of what is where, and anything you were unsure about.

## Revision notes

Use `python where.py 12:34 15:02` to map the creator's timestamps back to source blocks and words, change
`edl.py`, re-render, QC again, and report each note as fixed or not.

## Retention pass (every episode, docs/PLAYBOOK.md)

- Teaser = cold open: pick beats with `tools/bin/cold_open.py <raw> --words work/trA/words.json`, best first.
- Speed up travel / loading / grinding (with the run SFX); slow into the big moment.
- Music beds: run `tools/bin/beats.py` and land act changes and big moments on hits.
- Callouts (punch zoom, arrow, label) on details viewers would miss.
- After assembling: `tools/bin/retention_qc.py <final> --kind long`; fix dead stretches over 12 s.
