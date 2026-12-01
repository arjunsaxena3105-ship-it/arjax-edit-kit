---
name: episode-shorts
description: Cut YouTube Shorts / Reels (1080x1920, under 60 s) from an episode's raw recording with the kit's Shorts renderer - hook-first, headline text, B&W punchlines, bleeps, end card - plus an upload report with titles, order and hashtags. Use when someone asks for Shorts, Reels or vertical clips from an episode edited with this kit.
---

# Episode Shorts

Built from the RAW recording (not the finished episode) so every Short gets clean framing and audio, reusing
the episode engine's snapping, bleeps and B&W beats.

## Setup

```
Episode N/shorts/  ← copy tools/editing/ep3_engine/shorts3.py, shorts_list3.py, audio_maps.py
```

`shorts3.py` imports the episode engine from `Episode N/edit/` and reads bleeps from
`Episode N/work/bleeps_final.json` (write the episode's `BLEEPS` there as JSON: `{"A": [[s, e], ...]}`).
`shorts_list3.py` is a template with one placeholder Short for source `A`; replace it with this episode's
moments (add sources in its `for s in "A"` line if the episode has more than one recording). Check `audio_maps.py` matches the SFX names in the episode's `audio.py`.

## Pick the moments

From the transcript and the episode's comedic beats, choose 4–11 moments that work with no context. Each:
- **under 60 s**, silences trimmed at 0.45 s (`tight=0.45`), edges snapped to word boundaries (snap cap 0.8 s)
- **opens on the punchline** (hook) with headline text from frame 1 and a punch-in (no white flash)
- then tells the story in order and **replays the payoff**
- ends on a "watch the full episode" card

Write them into `shorts_list3.py` as engine blocks, then `python shorts3.py` (or `python shorts3.py name1 name2`).

## Deliver

QC each Short (`episode-qc` skill: captions, bleeps, length < 60 s), then write `shorts/UPLOAD_REPORT.md`: per Short the
file, a title (under 60 characters, hook-first), description line, 3–5 hashtags, and a posting order (strongest
first, one a day). Do not upload anything: posting is the creator's call.

## Retention pass (every Short, docs/PLAYBOOK.md)

- Pick the strongest moments with `tools/bin/cold_open.py`; open on the payoff, then tell it in order.
- One clear format per Short (funny moment / tip / comparison); one or two meme beats at most.
- `tools/bin/retention_qc.py <short> --kind short` on each file before the upload report.
