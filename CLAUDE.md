# Edit kit: instructions for Claude

This repo turns raw footage (talking heads, screen recordings, gameplay, vlogs, phone clips) into finished
Reels / Shorts / TikToks and long YouTube episodes with Python + ffmpeg engines. The edit list (`edl.py`) is the timeline; you write it, the scripts render it.

## Before any editing work

1. Read `docs/STYLE.md` (the creator's taste: it wins over your defaults), `docs/PLAYBOOK.md` (retention rules applied
   on every project: format, cold open, beat sync, callouts, sound, meme restraint, copyright), `docs/QC_CHECKLIST.md`,
   `docs/ENGINE.md`.
2. If `tools/venv` or `tools/models/whisper-large-v3-turbo` is missing, use the `kit-setup` skill first.
3. Use the skills in `.claude/skills/`:
   - `kit-setup` — first-time install
   - `reel-edit` — raw clip(s) → finished 9:16 reel / short (also revision notes)
   - `cinematic-edit` — many clips + a song → graded, beat-cut cinematic film (16:9 default)
   - `mg-edit` — motion graphics + seam captions over a finished talking-head raw cut (Remotion, `tools/editing/mg_engine/`)
   - `voiceover` — narration with emotion in a cloned or stock voice (Chatterbox, local GPU)
   - `episode-edit` — raw recording → finished episode (also revision notes)
   - `episode-qc` — mandatory self-check before every handoff
   - `episode-shorts` — vertical Shorts + upload report
   - `asset-library` — register the user's own clips, SFX, overlays, music (into the git-ignored `assets_local.py`)

## Rules

- Run every Python tool with `tools\venv\Scripts\python` (Windows). Long jobs (separation, transcription,
  rendering) go in the background; never sit in a polling loop.
- Each reel lives in `Reel N/` (`edit/` = copy of `tools/editing/reels_engine/`, `work/`, `shots/`, `reference/`).
- Each episode lives in its own folder at the repo root (`Episode N/` with `edit/`, `work/`, `shorts/`). Copy
  `tools/editing/episode_engine/` into `Episode N/edit/` to start; never edit the template for one episode.
- Captions, memes, SFX and bleeps land on the spoken delivery, never before it: take times from
  `work/trA/words.json` via `tools/bin/words_lookup.py`.
- Keep dialogue whole; trim only dead air.
- Never commit media (raw recordings, renders, clips, SFX, music) or `assets_local.py`. `.gitignore` blocks them; do not override it.
- Never upload or post anything; publishing is the creator's decision.
- Run the QC checklist and look at frames before saying an edit is done. Report what you could not verify.
- When you improve an engine inside a reel / episode folder (new card kind, better grade, a fix), port the change
  back into `tools/editing/` (keep paths and asset names generic), update the docs and the README changelog,
  and offer to commit and push. Never edit the templates only for one video.
