---
name: cinematic-edit
description: Cut many phone clips + one song into a graded, beat-synced cinematic film (16:9 by default, any size) with the kit's cinematic engine - storyboard beats mapped to shots, cuts on the beat, black on the song's silences, warm / dusk / cold film looks, god rays from the real light sources, slow motion from 60 fps clips, decoded at 16 bit from the camera originals so dark night footage doesn't pixelate. Use when someone drops a folder of B-roll / routine / travel / product clips plus a track and asks for a cinematic edit, a "night routine" or "aesthetic" film, B-roll for a reel, or a beat-synced montage with a film grade.
---

# Cinematic edit

Read `docs/STYLE.md` and `docs/PLAYBOOK.md` first (copyright: the song must be the creator's or licensed, or
added from the platform's own audio library at upload).

## 0. Brief

Find (or ask only for what's missing): the clips folder, the song, the storyboard (one line per beat, in order),
the aspect ratio (16:9 default; `"size": [1080, 1920]` for vertical), the look(s) and the target length. With no
length given, end on the song's first natural stop (a stab followed by silence).

## 1. Folder

```
Reel N/
  raw shots/            camera originals (never re-encode them; the engine reads them directly)
  music/song.mp3
  edit/                 copy of tools/editing/cinematic_engine/  (cine.py + edl.json from edl.example.json)
  sheets/               contact sheets
```

## 2. Read the footage and the song

1. `tools\venv\Scripts\python tools/bin/contact_sheet.py "Reel N/raw shots" --out "Reel N/sheets"` and look
   at every sheet. Map each storyboard line to a clip. Note which clips are portrait (they fill 16:9 by their
   middle, pick the slice with `cy`), which are 60 fps (real slow motion) and which are very dark.
2. Zoom into the exact action: `contact_sheet.py <clip> --from 18 --to 22 --step 0.25 --lift 1.8` (door opens,
   pour starts, flame lights).
3. `tools/bin/silences.py <song> --to 60`: silences (black), strong onsets (stabs, drops), sound windows.
   `tools/bin/beats.py <song>`: the beat grid. After a drop, the beat is usually regular (e.g. 0.72 s): cut on it.

## 3. Write `edit/edl.json`

Everything is in SONG seconds. One segment per shot, inside the sound windows only (the engine shows pure black
everywhere else, which is the look). Rules that made the coffee film work:

- Opening stabs get one striking frame each (light through a door, a flame), not a story beat.
- The biggest visual (a slow-mo pour, a reveal) lands on the drop; give it 1.5-2.5 s.
- `speed` 1.3-2.4 compresses walking; above ~1.35 the engine adds shutter blur. `speed` < 1 only on 60 fps clips.
- `pulses` on the hits inside a long shot; `flash` + `punch` on cuts that start a section; `shake`/`leak` only on the drop.
- `rays` only where a real light source is in frame (window, lamp, flame, monitor, ring light); `x, y` = that source in output px.
- Looks carry the story: e.g. `warm` for the comforting part (kitchen, coffee), `dusk`/`cold` for night rooms.
- `target` sets auto exposure (0.15 night silhouettes, 0.20 normal); `satm` < 1 tames over-saturated close-ups.

## 4. QC, then render

```
cd "Reel N/edit"
..\..\tools\venv\Scripts\python cine.py edl.json qc.jpg --stills 1.2,5.5,8.4,11.4,22.3,32.0
..\..\tools\venv\Scripts\python cine.py edl.json crop.jpg --stills 15.4 --crop     # full-size PNG: check sharpness at 100%
..\..\tools\venv\Scripts\python cine.py edl.json "..\Film.mp4"                      # background job, ~2 fps at 1080p
```

Look at every still: is the action readable, is anything mirrored at the edges (wrong `cx`/`cy`), too yellow,
too dark? After the render, make a 2-fps contact sheet of the output (`contact_sheet.py "..\Film.mp4" --step 0.5`)
and check the order against the storyboard. Report what you could not verify (you cannot hear the sync; say so).

## 5. Hand over

Tell the creator the length, the shot order, where the looks change, and anything the footage didn't have
(e.g. no shot of a step in the storyboard). Never post it.
