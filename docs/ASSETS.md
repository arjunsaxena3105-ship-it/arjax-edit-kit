# Assets: what you need to provide

The repo ships **code, skills and lists only, no media**. Meme clips, sound effects, overlays and music belong to
their creators, and most free packs (Mixkit included) forbid re-sharing the raw files. So everyone builds their
own library in three top-level folders:

```
sfx/            meme sounds (flat, numbered) + Mixkit SFX in category subfolders
indian memes/   short reaction-meme clips (mp4) — any language works, the folder name is just what the engine expects
VEC ASSETS/     overlays: green-screen hands/arrows/loading, ink + paper-tear transitions, flashes, UI sounds, music, logo
```

**You do not need every file.** The engine only opens what your edit list actually uses. Run this any time to
see what is present and what is missing:

```powershell
tools\venv\Scripts\python scripts\check_assets.py
```

### Fastest way to a working library

1. `tools\venv\Scripts\python scripts\fetch_mixkit_sfx.py` gets all 78 Mixkit SFX (free licence, ~30 MB).
2. Collect 10–20 meme clips you like into `indian memes/`. Then run
   `tools\venv\Scripts\python tools\bin\meme_punchlines.py "indian memes" --out memes.json`, which finds where each
   catchphrase lands. Ask Claude to add them to the `MW` table in `engine.py` (the `asset-library` skill does this).
3. Grab a free green-screen / transition pack (search "free green screen hands arrows pack", "ink transition
   free", "paper tear overlay free", "film burn transition free") and drop the files in `VEC ASSETS/` under the
   folder names below, or let Claude remap the `VECF` / `TRANS` tables to whatever you downloaded.
4. Put the game's logo at `VEC ASSETS/Flags/wwm logo.png` (or ask Claude to change the path).

Below is every name the engine currently knows, generated from the source.

## Meme clips the engine knows (`indian memes/`)

Name in the engine = file name. The two numbers are the catchphrase window (seconds into the clip) that gets played.

| File | Punchline window (s) |
|---|---|
| `chalo.mp4` | 0–1.55 |
| `Kya-Bola-Tune.mp4` | 0–1.6 |
| `A-Few-Moments-Later.mp4` | 0–1.85 |
| `Gajab-bejjati-hai-yaar.mp4` | 0–2.5 |
| `Arey-Maiya-Wo-Kaa-Dekh-Liyo.mp4` | 0–2.4 |
| `Kya-Baat-Kar-Raha-Hai.mp4` | 0–2.5 |
| `Are-Bete-Tujhe-Thakan-Nahi-Lag-Rahi-Kya.mp4` | 0–3.2 |
| `Are-you-comedy-me.mp4` | 1.7–3.4 |
| `Kya-Baat-Hai-Sir.mp4` | 0–2.3 |
| `Angry-Grandpa-Shouts-OH-HELL-NAH.mp4` | 2.9–4.1 |
| `Aaye-Haye-Itna-Sukoon.mp4` | 0–3.1 |
| `Not-Bad-Not-Bad-Now-You.mp4` | 0–2.3 |
| `Bahut-tez-ho-rahe-ho-saalo.mp4` | 0.5–3.7 |
| `Ghajini-Forgetting.mp4` | 0–2.2 |
| `Oh-Bhai-Maaro-Mujhe-Maaro.mp4` | 0–2.7 |
| `Main-kya-karu-fir-job-chod-du.mp4` | 0–1.5 |
| `Ye-badhiya-tha-guru.mp4` | 0–1.5 |
| `hehehe-zakir-khan-funny-laugh.mp4` | 1.5–3.6 |
| `two-indian-uncles-laughing.mp4` | 0–2.3 |
| `Crowd-Clapping-meme-video.mp4` | 0–2.4 |
| `abhishek-upmanyu-aa-gaya-swaad.mp4` | 2.4–6.0 |
| `kid-laughing-in-a-car.mp4` | 0–2.0 |
| `Ek-Dum-Inhone-Waqt-Badal-Diya-Jazbaat-Badal-Diye-Zindagi-Badal-Di.mp4` | 0–4.0 |
| `ruko-jara-sabar-karo.mp4` | 0–2.7 |
| `Abe-Jaldi-Bol-Kal-Subah-Panvel-Nikalna-Hai.mp4` | 0–2.45 |
| `Oh-God-Ek-Baar-Dila-De.mp4` | 0–3.0 |
| `Kaisa-laga-mera-majak.mp4` | 0–1.5 |
| `yeah-boi.mp4` | 0–1.6 |
| `Baat-to-sahi-hai.mp4` | 0–1.4 |
| `Bade-Harami-Ho-Beta.mp4` | 0–1.4 |
| `Explosion.mp4` | 0–2.0 |
| `Hey-I-have-seen-this-one-this-is-a-classic.mp4` | 1.6–4.3 |
| `Directed-by-Robert-B.-Weide.mp4` | 0–3.2 |
| `Salman-Khan-Laughing.mp4` | 0–2.4 |
| `streamer-Mutahar-laughing.mp4` | 0–2.6 |
| `akshay-kumar-slapping-rajpal-yadav.mp4` | 0.6–2.6 |
| `uday-shetty-laughing-at-majnu.mp4` | 0–2.3 |
| `Samajh-Rahe-Ho-Harsh-Beniwal.mp4` | 0–2.7 |
| `Womenmemetemplate.mp4` | 0–2.0 |
| `james-mcavoy-laughing-in-toilet.mp4` | 0–2.5 |
| `Boy-Drinking-Tea-And-Laughing.mp4` | 0–2.6 |
| `Pedro-Pascal-Laughing-Then-Crying.mp4` | 0–3.3 |
| `guy-singing-laughing.mp4` | 0–2.5 |
| `amit-shah-laughing-at-parliament.mp4` | 0–2.4 |
| `pankaj-tripathi-music-video-meme-template.mp4` | 0–1.6 |

## Meme SFX pack (`sfx/`, flat files)

Short name used in edit lists → file `sfx/<file>.mp3`. These are common internet meme sounds; get them from any meme-sound site and save them under these names.

| Short name | File |
|---|---|
| `boom2` | `01_Vine_Boom.mp3` |
| `damage` | `02_Emotional_Damage_Auughhh.mp3` |
| `bruh` | `03_Bruh_Sound_Effect.mp3` |
| `rizz` | `04_Rizz_Bass_Drop.mp3` |
| `bong` | `05_Taco_Bell_Bong.mp3` |
| `what` | `06_Confused_Reverb_What.mp3` |
| `run` | `07_Run_Dramatic_Drop.mp3` |
| `running` | `08_Why_Are_You_Running.mp3` |
| `badum` | `09_Ba_Dum_Tss_Punchline.mp3` |
| `crickets` | `10_Crickets_Awkward_Silence.mp3` |
| `kawaii` | `11_Anime_Kawaii_Wow.mp3` |
| `winerr` | `12_Windows_Error_Crash.mp3` |
| `bonk` | `13_Cartoon_Bonk_Doge.mp3` |
| `oof` | `14_Roblox_Death_Oof.mp3` |
| `nani` | `15_Omae_Wa_Mou_Shindeiru_NANI.mp3` |
| `kill` | `16_Among_Us_Imposter_Kill.mp3` |
| `horn` | `17_MLG_Air_Horn_Blasts.mp3` |
| `yeet` | `18_YEET_Throw_Swoosh.mp3` |
| `yeehaw` | `19_Yeehaw_Cowboy_Shout.mp3` |
| `huh` | `20_Confused_Cat_HUH.mp3` |
| `thug` | `21_Thug_Life_Snoop_Drop.mp3` |
| `titanic` | `22_Terrible_Recorder_Titanic.mp3` |
| `troll` | `23_Trollface_Laugh_Song.mp3` |
| `sus` | `24_The_Rock_Sus_Eyebrow.mp3` |
| `slap` | `25_Crisp_Face_Slap.mp3` |
| `boing` | `27_Cartoon_Spring_Boing.mp3` |
| `trombone` | `28_Sad_Trombone_Womp_Womp.mp3` |
| `violin` | `29_Tiny_Sad_Violin.mp3` |
| `faah` | `30_Faahhhh_Funny_Scream.mp3` |
| `fart` | `31_Reverb_Wet_Fart.mp3` |
| `duck` | `32_Squeaky_Rubber_Duck.mp3` |
| `jump` | `33_Super_Mario_Jump.mp3` |
| `ohno` | `34_Oh_No_No_No_Laugh.mp3` |
| `goofy` | `35_Goofy_Cartoon_Laugh.mp3` |
| `boom` | `36_Tactical_Explosion.mp3` |
| `xfiles` | `37_Illuminati_X_Files_Whistle.mp3` |
| `coda` | `38_Evil_Morty_Damaged_Coda.mp3` |
| `xp` | `39_Windows_XP_Shutdown.mp3` |
| `WHAT` | `40_WHAT_Loud_Shock.mp3` |
| `hit` | `41_Dramatic_Shocked_Hit.mp3` |
| `kaching` | `42_Cash_Register_Ka_Ching.mp3` |
| `scratch` | `43_Record_Scratch_Freeze.mp3` |
| `awww` | `44_Crowd_Disappointed_Awwww.mp3` |
| `tada` | `45_Victory_Tadaaaaa.mp3` |

## Mixkit SFX (`sfx/<category>/`)

All 78 are listed in [`sfx/LIBRARY.md`](../sfx/LIBRARY.md); edit lists address them as `mk<id>` (e.g. `mk788`). Download them all with `scripts/fetch_mixkit_sfx.py`.

## VEC overlays (`VEC ASSETS/`)

Green-screen (`green`, chroma-keyed) or white-on-black (`luma`) clips that pop on top of gameplay. Any similar free overlay pack works; keep the paths or edit `VECF` in `engine.py`.

| Name in edit list | Expected file | Key |
|---|---|---|
| `circle` | `Arrows/1 (1).mp4` | luma |
| `oval` | `Arrows/5 (1).mp4` | luma |
| `swirl` | `Arrows/2 (2).mp4` | luma |
| `arrow_r` | `Arrows/3 (1).mp4` | luma |
| `arrow_curve` | `Arrows/4 (1).mp4` | luma |
| `dot_up` | `Arrows/Arrow 1.mp4` | green |
| `dot_left` | `Arrows/Arrow 7.mp4` | green |
| `dot_down` | `Arrows/Arrow 3.mp4` | green |
| `dot_right` | `Arrows/Arrow 15.mp4` | green |
| `dot_loop` | `Arrows/Arrow 5.mp4` | green |
| `dot_vert` | `Arrows/Arrow 14.mp4` | green |
| `hand_slap` | `Green screen/Hand_[001] (1).mp4` | green |
| `hand_peace` | `Green screen/Hand_[002] (1).mp4` | green |
| `hand_point` | `Green screen/Hand_[004] (1).mp4` | green |
| `hand_thumb` | `Green screen/Hand_[006] (1).mp4` | green |
| `hand_fist` | `Green screen/Hand_[016] (1).mp4` | green |
| `hand_clap` | `Green screen/Hand_[034] (1).mp4` | green |
| `hand_rock` | `Green screen/Hand_[036] (1).mp4` | green |
| `hand_middle` | `Green screen/Hand_[022] (1).mp4` | green |
| `loading` | `Green screen/loading_-_111033 (540p).mp4` | green |
| `like` | `Green screen/Video-44.mp4` | green |
| `money` | `Green screen/Money_Rain_Explosion_Dollar_Bills_Green_Screen___Free_Stock_Footage(720p).mp4` | green |

## Block transitions (`VEC ASSETS/`)

`mask` = ink / paper-tear matte that reveals the shot; `screen` = flash or film burn blended on top.

| fx name | Expected file | Kind |
|---|---|---|
| `ink` | `INK transition/Ink Transition 1080p 01.mp4` | mask |
| `ink3` | `INK transition/Ink Transition 1080p 03.mp4` | mask |
| `ink5` | `INK transition/Ink Transition 1080p 05.mp4` | mask |
| `tear` | `Paper Tear Overlays/PaperRip2LeftToRight.mp4` | mask |
| `tear2` | `Paper Tear Overlays/PaperRip9LeftToRight.mp4` | mask |
| `flash` | `Transition/1.mp4` | screen |
| `flash2` | `Transition/2.mp4` | screen |
| `burn` | `Transition/Overlay 4K film-burn-transition-SOUND-EFFECTS.mp4` | screen |

## UI / transition sounds (`VEC ASSETS/sound effect/`)

| Short name | Expected file |
|---|---|
| `whoosh` | `fast-whoosh-118248.mp3` |
| `woosh` | `woosh-sound-effect.mp3` |
| `pop` | `pop-up-something-160353.mp3` |
| `pop2` | `pop_7e9Is8L.mp3` |
| `shutter` | `Cam shutter 1.wav` |
| `flashsnd` | `camera shot flash 2.wav` |
| `riser` | `Riser 1.wav` |
| `glitch` | `Glitch Sound Effect.mp3` |
| `click` | `mouse-click-sound.mp3` |
| `typing` | `keyboard-typing-5997.mp3` |
| `knock` | `crazy-realistic-knocking-sound-troll-twitch-streamers_small.mp3` |
| `trans` | `transition-base-121422.mp3` |
| `vboom` | `vine-boom.mp3` |
| `gears` | `Gears 1.wav` |

## Music beds (`VEC ASSETS/Music/`)

Only the example edit list uses these. Use any no-copyright / licensed music and put its file name in `MUSIC` in your `edl.py`.

- `Book_The_Rental_Wit_It_-_RAGE (1).mp3`
- `(No Copyright) Cinematic Background Music - Into The Nature Vol. 01 [TubeRipper.com].m4a`
- `Art of silence by uniq (without Synth ) - Cinematic - Ambient - No Copyright Music [TubeRipper.com].m4a`
- `Inspiring Emotional Music - Melody Of My Dreams (Copyright Free Music) [TubeRipper.com].m4a`
- `Music Fantasy Trailer.mp3`

## Logo

- `VEC ASSETS/Flags/wwm logo.png` — the game logo shown on the title card. Replace it with your own game's logo (same path), or change `static_gfx()` in `engine.py`.

