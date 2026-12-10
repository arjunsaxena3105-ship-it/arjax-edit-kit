---
name: mg-edit
description: Put motion graphics on a finished talking-head raw cut with the kit's Remotion MG engine - MG panel on top with the face slid into the bottom half, pill captions on the seam, full-screen MG over reading glances, and ready scenes (price hook with strike, numbered list that steps on the beat, dial that lands on a number, a document that types itself, comparison table with stamp, comment-keyword CTA whose waveform follows the real voice, share sheet, money notes). Use when someone has a raw cut (cuts done, audio mixed) and asks for motion graphics, a "Free setup"-style split look, captions between the graphics and the face, or wants MG to cover the moments they look away.
---

# MG edit (Remotion)

Read `docs/STYLE.md`, `docs/PLAYBOOK.md` and `tools/editing/mg_engine/README.md` first.

## 0. Inputs

- The raw cut (`.mp4`, cuts done, audio mixed with SFX). The engine renders over it; it never re-cuts.
- Word timings on the RAW-CUT timeline (Whisper `words.json` of the raw cut, or mapped from the recorder).
- A clean voice track on the same timeline if you have one (the waveform card follows it).
- The brief: which beats get which graphic, and which moments must be hidden (reading glances, stumbles).

## 1. Folder

Copy `tools/editing/mg_engine/` into `Reel N/edit/mg/` (or reuse the last reel's folder so `node_modules` and the
Chrome download are reused: a fresh folder costs ~4 min on its first render).

## 2. Captions

`prep.py --draft words.json > captions.txt`, then clean it: real spelling (Hinglish in Roman letters, sentence case),
2-4 words per phrase, `*` on the money words. Then `prep.py --video <raw cut> --captions captions.txt [--voice v.wav]`.

## 3. Edit list (`src/edl.json`)

1. `layout`: `face` while the face carries the line, `split` for most graphics, `full` over every reading glance.
   Keep 0.3 s between layout changes.
2. One scene per beat, `t0`/`t1` on sentence boundaries, every `at.*` on the spoken word (and on the existing SFX hit
   when there is one). Look at the README's scene table for each type's fields.
3. Captions sit at y 960 (seam) in split/face and in the lower third over full-screen MG: keep scene content out of
   y 915-1005 (split) and 1420-1580 (full).

## 4. Check, render, QC

```
npx tsc --noEmit -p .
npx remotion render src/index.ts Reel13 out/low.mp4 --scale=0.4 --concurrency=8          # ~50 s, check this, not 20 stills
npx remotion render src/index.ts Reel13 "..\..\Reel N MG.mp4" --codec=h264 --crf=16 --color-space=bt709 --concurrency=8
```

QC: contact sheet every 0.5 s and 12-frame strips around each layout change (smooth, no hard cut, nothing clipped);
every reading glance hidden; captions readable and on the seam; audio peak unchanged vs the raw cut; colour tags BT.709
limited. Then run `episode-qc` items that apply.
