---
name: episode-qc
description: Self-check a rendered episode or Short against the kit's QC checklist before handing it over - caption sync, steady text, complete B&W beats, bleeps on their words, black frames, audio/video length, recurring elements. Use before delivering any edit, or when someone asks to "check", "QC" or "review" an export.
---

# Episode QC

The creator wants to flag only what slipped past you. Go through `docs/QC_CHECKLIST.md` point by point and
write the result of each (pass / fixed / could not check) in your handoff.

## Checks you can automate

- **Caption sync:** `python capcheck.py > ../work/capcheck.txt` in `Episode N/edit/`; every line flagged
  "voice before caption?" or "NO WORDS" needs a fix.
- **Length match:** `ffprobe -v error -show_entries stream=codec_type,duration -of csv=p=0 "<export>"` → audio and
  video durations within 0.1 s.
- **Black stretches:** `ffmpeg -i "<export>" -vf blackdetect=d=0.4:pix_th=0.1 -an -f null - 2>&1 | findstr black_start`
  → cover each with the `loading` VEC overlay or trim it.
- **Loudness:** `ffmpeg -i "<export>" -af loudnorm=print_format=summary -f null - 2>&1` → about −14 LUFS integrated.
- **Bleeps:** for every range in `BLEEPS`, print the words from `work/trA/words.json` around it and confirm the
  word is inside the range.
- **Frames at every edit:** grab a frame at each caption / meme / zoom start
  (`ffmpeg -ss <t> -i <export> -frames:v 1 qc/<t>.jpg`, or `qc_sheets.py` from `tools/editing/ep3_engine`) and
  LOOK at them: text on screen, nothing cut off, B&W covering the full line, no circle highlights.

## Things only listening and watching catch

Captions that mishear Hinglish, memes cutting into a sentence, missing story context, over-cut entrances. Watch
the teaser and each act's first and last minute at least.

## Retention QC

Run `tools/bin/retention_qc.py <final> --kind long|short` and include its PASS / WARN / FAIL lines in the report.
Also check the playbook rules: format focus delivered, music sources licensed, 18+ content handled.
