# Edit kit: instructions for Claude

This repo turns raw gameplay / commentary recordings into finished YouTube episodes and Shorts with a
Python + ffmpeg engine. The edit list (`edl.py`) is the timeline; you write it, the scripts render it.

## Before any editing work

1. Read `docs/STYLE.md` (the creator's taste: it wins over your defaults), `docs/QC_CHECKLIST.md`, `docs/ENGINE.md`.
2. If `tools/venv` or `tools/models/whisper-large-v3-turbo` is missing, use the `kit-setup` skill first.
3. Use the skills in `.claude/skills/`:
   - `kit-setup` — first-time install
   - `episode-edit` — raw recording → finished episode (also revision notes)
   - `episode-qc` — mandatory self-check before every handoff
   - `episode-shorts` — vertical Shorts + upload report
   - `asset-library` — register the user's memes, SFX, overlays, music
   - `clips-studio-setup` — optional automatic clip finder (separate open-source project)

## Rules

- Run every Python tool with `tools\venv\Scripts\python` (Windows). Long jobs (separation, transcription,
  rendering) go in the background; never sit in a polling loop.
- Each episode lives in its own folder at the repo root (`Episode N/` with `edit/`, `work/`, `shorts/`). Copy
  `tools/editing/episode_engine/` into `Episode N/edit/` to start; never edit the template for one episode.
- Captions, memes, SFX and bleeps land on the spoken delivery, never before it: take times from
  `work/trA/words.json` via `tools/bin/words_lookup.py`.
- Keep dialogue whole; trim only dead air.
- Never commit media (raw recordings, renders, memes, SFX, music). `.gitignore` blocks them; do not override it.
- Never upload or post anything; publishing is the creator's decision.
- Run the QC checklist and look at frames before saying an edit is done. Report what you could not verify.
