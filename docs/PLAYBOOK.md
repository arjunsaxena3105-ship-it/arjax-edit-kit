# Retention & money playbook

What makes an edit hold viewers, and how editing skill turns into income. Claude applies the **editing rules on
every project** (reels, shorts, episodes, client work); the creator's own `STYLE.md` wins wherever they differ.

Source: lessons distilled (in our own words) from a gaming-editing career guide by Abhay PS Rajawat
(YouTube, "How to Learn Gaming Video Editing & Start Earning Money", Nov 2026), merged with what this kit already
does. Most of it applies to any talking-head, tutorial or gameplay video, not just games.

## 1. Why editing is still worth learning

- Gaming video demand keeps growing (huge watch time, tens of millions of gaming Shorts a year); new games
  (GTA 6 and after) bring new creators for a year or more, and old games keep getting videos for a decade.
- Streamers, gaming YouTubers, esports teams and brands all need editors: hours of raw footage have to become a
  story with sound design and music.
- **What AI does not replace:** judging what is funny, where the punchline is, what to highlight, and whether the
  story flows. AI handles silence removal and auto-captions. This kit automates the mechanics so the human (or
  Claude, working from the brief and references) spends time on that judgment.

## 2. Pick the format first (it decides the editing focus)

| Format | Where it works | Editing focus | Kit tools |
|---|---|---|---|
| **Funny / chaotic moments** (NPC reactions, fails, glitches) | Shorts / Reels | timing: the beat must land exactly on the moment, good humour | `cold_open.py`, punch zooms, SFX, memes |
| **Guides & tutorials** (best settings, lag fix, mission walkthrough) | long + short | clarity: arrows, text, lines, callouts on exactly what to look at | reels `image` / `scroll` / `terminal` cards, arrows from `VEC ASSETS/Arrows` |
| **Comparisons** (old vs new, weapon vs weapon, GTA 5 vs 6) | long + short | before/after in split screen, visual callouts saying what is being compared | `split` layout, `badge2`, labels |
| **Challenges** (24 h without dying, one weapon only) | long | story: the viewer must feel the stakes, music and SFX carry the tension | teaser, act structure, music beds, risers |
| **Cinematic edits** (game visuals, new story) | short + long | music, sound design, colour grading, pacing | `beats.py`, grade, speed changes |

Write the format into the brief at the top of every `edl.py`.

## 3. The six techniques (always on)

1. **Cold open.** Start on the most interesting moment (crash, glitch, scream, punchline) so there is a reason to
   stay within 3 s, then rewind ("kuch ghante pehle..." / "you might be wondering how I got here").
   Find candidates with `tools/bin/cold_open.py <raw> --words work/words.json`.
2. **Speed ramps + beat sync.** Long travel and boring stretches get sped up; slow down into the impact, then
   snap back. Put cuts on the music's beats and the biggest moment on a hit (`tools/bin/beats.py <music>` gives
   the beat grid, the hits and `--snap` to move a cut onto the nearest beat). In the montage engine a ramp is
   consecutive segments with rising/falling `sp`.
3. **Punches & callouts.** Small details the viewer would miss get a punch-in zoom, an arrow or a text label.
   (House style: no circle/oval highlights, use zooms and arrows.)
4. **Music & sound design.** Decide the emotion of each stretch (funny / serious / epic) and pick music that matches
   its pace; funny SFX for comedy, impacts and risers for epic. Music must be licensed (see rules).
5. **Memes with restraint.** Memes make a video funny; too many make it cringe. Client / general default: about one
   meme every 1-2 minutes in long videos, never every 15-30 s. (The creator's STYLE.md may ask for denser comedy;
   it wins for their own channel.) Shorts: one or two beats.
6. **Know what to cut.** Many people play the same game, so keep what makes this video different (reactions,
   jokes, the creator's personality) and cut the repetition. Never cut the moment that would have made it funny.

## 4. Rules every edit follows

- **Copyright:** music and SFX only from libraries the creator is licensed for (their `VEC ASSETS/Music`, the
  Mixkit packs, a paid library such as Epidemic Sound). Note the source of every track in the handoff. A
  reference reel's separated music is fine for matching vibe in a draft, but flag it: platforms may claim it.
- **18+ content:** blur or cut nudity, gore close-ups and slurs on screen; bleep swear words when the brief asks.
  Strikes on a client's channel are the editor's fault.
- **Publisher policies:** some games restrict monetised footage, spoilers or leaks; check before publishing.
- **Retention QC before every handoff:** `tools/bin/retention_qc.py <final> --kind short|long` (hook, pacing,
  dead stretches, silence, loudness, length).

## 5. 30-day learning roadmap (for students, and for the kit's demo content)

| Week | Do | Kit support |
|---|---|---|
| 1 | Pick a tool (phone: VN / CapCut; PC: DaVinci / Premiere). Cut 10 min of gameplay into a 60 s video. | `reel-edit`, `episode-shorts` |
| 2 | Same video: many SFX, music synced to beats, animated captions. | `beats.py`, word-by-word captions |
| 3 | Recreate a favourite creator's viral video exactly: cut speed, zooms, SFX, caption animation. | `match_reference.py`, reference workflow |
| 4 | Post one short every day for 7 days, each trying something new. That is the portfolio. | `episode-shorts`, retention QC |

## 6. Five ways to earn (best last)

5. **YouTube ad revenue** from your own channel: slow at first, Indian gaming RPM is low; real money only at scale.
4. **Clipping:** streamers / creators / brands run campaigns that pay per view (e.g. about $1 per 1,000 views) for
   clips posted on your pages. No guarantee; payment stops when the campaign ends. Strong right after big launches.
3. **Direct deals:** once your clips perform, pitch the creator a fixed monthly retainer (e.g. N shorts per month
   for a fixed fee). Removes the dependence on views and campaigns.
2. **Digital products:** presets, overlays, SFX packs, templates, courses. (This kit is one; 1:1 setup calls are
   the service on top.)
1. **Freelance editing:** portfolio, then reach out to YouTubers, gaming creators and brands for shorts, long form
   and stream highlights. Start with Indian clients (faster to close), move to international once the portfolio
   is strong.
