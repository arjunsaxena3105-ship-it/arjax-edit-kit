---
name: reel-edit
description: Edit raw footage into a finished vertical Reel / Short / TikTok (1080x1920) with the kit's reels engine - talking-head explainers, product promos, tutorials, vlogs, montages. Word-by-word animated captions, punch-in jump zooms, colour grade, popup cards (screenshots, scrolling web pages, terminal, folders, progress bars, chips, emoji), SFX, ducked music, bleeps, a CTA end card, -14 LUFS. Use when someone drops a clip and asks for a reel / short / vertical edit, gives a reference reel to match, or sends revision notes on a reel.
---

# Reel edit

Read `docs/STYLE.md` and `docs/QC_CHECKLIST.md` first; the creator's taste wins over these defaults.

## 0. Brief

Find (or ask only for what's missing): the raw clip(s), the goal of the reel (sell / teach / entertain), the CTA
("comment KIT and I'll DM it"), the reference reel(s), and any B-roll (screen recordings, screenshots).
Reference links that need a login (Instagram) can't be opened: ask the user to drop the reference file in
`Reel N/reference/`, or work from their description. Analyse a local reference with `tools/bin/match_reference.py`.

## 0.5 Format and hook (docs/PLAYBOOK.md)

Name the format (funny moments / tutorial / comparison / challenge / cinematic) at the top of `edl.py` and edit to
its focus. Run `tools/bin/cold_open.py <raw> --words work/words.json` and open on the strongest moment (or the
boldest line). With music, run `tools/bin/beats.py <music>` and put cuts / card entries on beats and the hook or
reveal on a hit.

## 1. Pick the engine

| footage | engine | folder |
|---|---|---|
| one talking-head take (+ screenshots / screen recordings as popups) | `tools/editing/reels_engine/render.py` + `edl.py` | `Reel N/edit/` |
| gameplay / 16:9 footage → Shorts (cold open, captions, fit or crop) | `reels_engine/render.py` + `reels_engine/gameplay_short/` example | `Episode N/shorts/edit/` |
| many short clips cut to music (vlog, gym, travel) | `tools/editing/reels_engine/montage/render.py` + your `edl.py` | `Reel N/edit/` |

Copy the engine into `Reel N/edit/`; never edit the template for one reel.

## 2. Prepare

1. `ffprobe` the raw: resolution, fps, length. Phone footage inside a 16:9 recording is pillarboxed:
   find the 9:16 picture with `ffmpeg -ss 10 -i raw -t 2 -vf cropdetect=24:2:0 -f null -` and set `CROP`.
2. Contact sheet (`-vf fps=1,scale=384:-1,tile=6x7`) to see gestures, framing and light.
3. Transcribe with word timings: `tools/bin/transcribe.py <raw> <Reel N>/work --lang en --roman`
   (`--roman` writes Hindi/Hinglish speech in Roman letters, which is what Reels captions use).
   Read every line and correct the words yourself; Whisper mishears names and Hinglish.

## 3. Write `edl.py`

- `RANGES`: keep every sentence whole; trim only dead air (>0.3 s gaps), the false starts and the tail.
- `SHOTS`: a new zoom level on every sentence or beat (1.00 → 1.12-1.20 → 1.30+ on punchlines, `shake` on the
  joke hits). Alternate tight / wide so the cut reads as a jump cut.
- `CAPS`: 2-4 words per chunk from the word indices, Roman script, `*keyword*` for the 1-2 words that matter,
  `#` for censored letters (and add the word to `BLEEPS`).
- `CARDS`: something new on screen every 2-4 s. Show what is being said: real screenshots (`image`), a page
  scrolling (`scroll` with `url=`), commands (`terminal`), files (`folder`), work happening (`progress`), lists
  (`chips`), before/after (`badge2`), reactions (`emoji`). Hook title in the first 3 s (`kinetic` big letters landing on the spoken words, or `title`), and a `kinetic`
  slam on the biggest line mid-video. When trying a new idea, keep the last cut and render a variant edl to compare. Never put cards
  on the face: for walkthrough stretches set `split=True` on those shots (cards in the top panel, y 60-790,
  face below the seam, captions on `SPLIT_CAP_Y`); outside split, cards sit clear of the face.
- CTA: a `pill` mid-video when the value lands, and an end card (`cta`) with `END_HOLD` 3-4 s.
- `SFX`: whoosh on every card entry, pop on chips, click on "copy", typing under a terminal, impact on the hook
  and the end card, ding on "done". Gains -6 to -15 dB so the voice always wins.
- Colour: aim for natural, "good camera" colour, never a heavy filter (users call strong vibrance overkill).
  Keep `AUTO_WB` + `KEY` on; check skin in stills at several times (RGB room lights change colour),
  fix a stubborn shot with `wb="colorchannelmixer=rr=..:gg=..:bb=.."`.
- `MUSIC`: if the user gives a reference reel, separate it (`tools/bin/separate_voice.py`) and use its bed,
  hit aligned to the hook via `parts`; otherwise one bed at `under` 0.10-0.16 under the voice, swelling to `end` on the end card.

## 4. Render and QC

```
..\..\tools\venv\Scripts\python render.py          # shots + audio + overlay pass, ~20 s for 45 s
..\..\tools\venv\Scripts\python render.py --stills 0.5,4,9.8,...   # look at every card and caption
```
Run `tools/bin/retention_qc.py <Reel.mp4> --kind short` and fix any FAIL.
Check: captions on the spoken word, no card over the face, nothing past the frame edge, emoji in colour,
bleeps on the swear word, -14 LUFS / -1.2 dBTP (`tools/bin/audio_stats.py`), length, the end card readable.
Text-only revisions: `render.py --skip-shots`.

## 5. Hand over

Give the path, length, what is on screen when, and what you could not check (e.g. the reference reels if
they were behind a login). Never upload or post.

## Voice

No recording? Use the `voiceover` skill (cloned voice of the creator, with consent, or a stock voice) and build the reel on the VO.

## Scripting / storyboard (every reel with a message)

Shape the script and the on-screen layer as a story arc, one beat per card:
1. **Hook** (0-3 s): the line that creates curiosity or regret ("kaash ye pehle pata hota") over the strongest
   visual of the footage, with a title that already states the result (lead with the insight, not the topic).
2. **Context:** the honest baseline with real numbers (e.g. "raw recording: 80 min").
3. **Evidence:** show, don't claim: the real output (episode thumbnail, the Shorts, the actual tool output).
4. **Climax:** one callout with the takeaway ("my job: review").
5. **CTA:** what to comment / follow, matching what the creator can actually deliver (automation set up or not).
Only one new card at a time; never claim numbers you have not verified. Score the result on narrative structure,
opening, annotation, pattern fit, context, self-containedness and takeaway (1-5 each; revise below 3.5 average).
(Approach adapted from the visual-storytelling-design skill by lyndonkl, github.com/lyndonkl/claude.)
