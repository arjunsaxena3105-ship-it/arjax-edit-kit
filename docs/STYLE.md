# House style (the defaults Claude edits to)

This is the style the kit was built for: long Hinglish gameplay commentary episodes (Where Winds Meet series)
with meme comedy. **Change this file to your own taste.** Claude reads it before every edit, so whatever you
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
- **Fast-forwards** carry the `07_Run_Dramatic_Drop` SFX.
- **Text:** Impact captions, lowercase subtitles for asides (`lsub`), purple glow text, black text cards (with a
  drum hit on each "c*tiyapa" card), HUD text on named moves and bosses, a running "WOAH xN" counter.
- **Censoring:** bleep ALL profanity, Hindi included, with a 1 kHz tone, and write the censored word in the caption
  with `#` (for example `b#nchod`). Never emoji or █ in captions; Impact cannot draw them.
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
