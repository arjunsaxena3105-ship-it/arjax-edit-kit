# Add your own assets

The kit ships with **code and instructions only, no media**. The reaction clips, sound effects, overlays and
music in your edits are yours to choose. That keeps your videos safe from copyright claims and lets the edits
look like you, not like everyone else using the kit.

You don't need everything on day one. The engine only opens files your edit list uses, and your agent will
only use what you have registered. Start with a handful of sounds and clips, then grow the library over time.

## The folders

After setup, three empty folders sit in the kit's root:

```
sfx/            sound effects (short .mp3 files)
indian memes/   short reaction clips (.mp4). The folder name is fixed, but any language works
VEC ASSETS/     overlays, transitions, UI sounds, music and your logo
  Arrows/  Green screen/  INK transition/  Paper Tear Overlays/  Transition/
  sound effect/  Music/  Flags/
```

## 1. Sound effects → `sfx/`

What works: short hits for punchlines (boom, record scratch, cartoon bonk, sad trombone, crowd "aww", whoosh).

Where to get them safely:
- **Make your own.** Record with your phone or mic, or generate them with an AI sound-effect tool whose terms
  allow commercial use.
- **Royalty-free libraries.** Use sites whose licence explicitly allows use in YouTube videos. Read the licence
  page, not just the "free" label.
- **YouTube Audio Library** (in YouTube Studio) is free to use on YouTube.

Name them `01_Boom.mp3`, `02_Scratch.mp3`… and tell your agent: *"I added sounds to sfx/, register them."*

## 2. Reaction clips → `indian memes/`

What works: 1–4 second clips with a single reaction or line ("a few moments later", a laugh, a shocked face).

Where to get them safely:
- **Film your own.** Your own face reacting, your friends, your pets. These are 100% yours and they become your
  channel's running jokes.
- **Clips from your own past episodes.** Your best lines make great callbacks.
- **Stock footage** with a licence that allows use in videos.

Be careful with clips from films, TV, streamers or celebrities. Whether they're allowed depends on your
country's fair-use / fair-dealing rules and on YouTube's Content ID, and that's your call. When in doubt, film
your own.

Then tell your agent: *"I added reaction clips, register them."* It finds the spoken line in each clip and sets
the window to play.

## 3. Overlays and transitions → `VEC ASSETS/`

What works: green-screen hand gestures and arrows, a loading spinner (to cover black loading screens), ink or
paper-tear transitions, a camera flash, a film burn.

Where to get them safely:
- **Overlay packs** with a licence that allows use in videos (search for "green screen overlay pack", "ink
  transition pack", "paper tear transition").
- **Make your own** in any editor or motion tool, exported as green-screen (keyed) or white-on-black (luma) video.

Drop them in any of the `VEC ASSETS/` subfolders and tell your agent: *"Use my overlay pack in VEC ASSETS."* It
maps your files to the engine's slots, so you don't need to rename anything.

## 4. Music → `VEC ASSETS/Music/`

Use only music you have the rights to: the YouTube Audio Library, a paid music-licence subscription, or tracks
you made. Background beds work best: calm for story stretches, upbeat for the teaser.

## 5. Your logo → `VEC ASSETS/Flags/`

Put your channel logo (PNG with a transparent background) here. It pops up on the title card. Tell your agent
the file name.

## Check what you have

Any time, ask your agent to *"check my assets"*, or run:

```powershell
tools\venv\Scripts\python scripts\check_assets.py
```

It lists what's registered and what's missing. Anything missing just won't be used.

## Keep your own tables private

Your real file names live in `assets_local.py` next to `engine.py` (in `tools/editing/episode_engine/` and in each
`Episode N/edit/`). It overrides the neutral example tables in the engine and is git-ignored, so your library
never ends up in a public repo. The `asset-library` skill writes it for you. It can hold `MW` (reaction clips),
`SFX`, `VSFX_F` (UI sounds), `MK` (an extra SFX library), `VECF` / `TRANS` (overlays), `LOGO` (path to your logo)
and `AFML_CLIP` (your "a few moments later" clip).

## Ground rules

- Keep a note of where each file came from and its licence, in case YouTube ever asks.
- Never upload your asset folders to GitHub or share them as a pack. Licences usually forbid re-sharing.
- If your channel is monetised, make sure licences cover commercial use.
