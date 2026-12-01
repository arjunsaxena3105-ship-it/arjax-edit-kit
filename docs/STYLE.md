# House style (the defaults Claude edits to)

This is the style the kit was built for: long Hinglish gameplay commentary episodes with meme
comedy. **Change this file to your own taste.** Claude reads it before every edit, so whatever you
write here becomes the default.

## Long-form episodes

- **Keep dialogue whole.** Never cut mid-sentence. Only trim dead air and long pauses (over ~1.2 s). Runtime is
  flexible: a 47-minute episode is fine if the talk is good.
- **Structure:** a strong teaser (~40 s of the best beats, text on every beat) → recap of the last episode →
  title card (game logo pop + anime "wow") → acts. Serious story stretches (deaths, emotional beats) get no memes,
  letterbox, a cooler grade and quiet music.
- **Meme density:** in comedy stretches, about one comedic beat every 5–40 s. A reaction meme goes right AFTER the
  punchline (never inside it), trimmed to its catchphrase. "A Few Moments Later" covers skipped walking.
- **Every punchline:** black-and-white + eased keyframed zoom + an SFX, held until the spoken line ends.
- **Fast-forwards** carry a dramatic "run" SFX.
- **Text:** Impact captions, lowercase subtitles for asides (`lsub`), purple glow text, black text cards (with a
  drum hit on each chapter card), HUD text on named moves and bosses, a running "WOAH xN" counter.
- **Censoring:** bleep ALL profanity, Hindi included, with a 1 kHz tone, and write the censored word in the caption
  with its middle letters replaced by `#`. Never emoji or █ in captions; Impact cannot draw them.
- **No circle / oval highlights.** Use punch zooms on UI elements instead.
- **Export:** 1080p60 H.264 (NVENC), AAC 320k, loudness −14 LUFS. No 4K.

## Shorts

- Built from the RAW recording, under 60 s, silences trimmed to 0.45 s.
- Open on the punchline (hook) with headline text from frame 1 and a punch-in. Then tell the story in order and
  replay the payoff. End on a "watch the full episode" card.
- Write an upload report: titles, posting order, hashtags.

## Workflow rule

Edit to the brief first, then run the QC checklist ([QC_CHECKLIST.md](QC_CHECKLIST.md)) yourself before
handing anything over. The creator should only have to flag what slipped through.

## Reels / Shorts defaults

- Hook in the first 2 s: the boldest line of the clip + a title card; no intros.
- Dead air trimmed, sentences whole. A new zoom level on every sentence; punch-ins + shake on the jokes.
- Captions word by word, 2-4 words per chunk, Roman script for Hinglish, active word on an orange box,
  keywords yellow, in the lower-middle (never over the face).
- Something new on screen every 2-4 s: screenshots, a page scrolling, terminal, file icons, emoji.
- SFX on every visual entry, music bed low under the voice, -14 LUFS.
- CTA twice: a pill mid-video when the value lands, and a 3-4 s end card ("comment KIT and I'll DM it").

## Retention rules (every project, from docs/PLAYBOOK.md)

- Name the format first (funny moments / tutorial / comparison / challenge / cinematic) and edit to its focus.
- Cold open on the best moment (`tools/bin/cold_open.py`), then rewind.
- Speed up travel and dead stretches; cuts on the beat, the big moment on a hit (`tools/bin/beats.py`).
- Punch-ins, arrows and labels on details the viewer would miss (no circles in this house style).
- Each stretch has a chosen emotion (funny / serious / epic) and music to match; licensed music only.
- Keep what makes the video different, cut the repetition, never cut the funny bit.
- Client / general work: about one meme per 1-2 min in long form. This channel's own comedy density above wins
  for its episodes.
