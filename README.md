# ARJAX Edit Kit

**Turn raw footage into a finished video by talking to Claude Code: Instagram Reels, YouTube Shorts, TikToks,
talking-head explainers, product promos, tutorials, vlogs, podcasts and full YouTube episodes.**

This is the exact toolkit I edit with: Whisper transcription with word timings (Hinglish in Roman letters too),
voice clean-up and voice/background separation, and Python + ffmpeg edit engines:

- **Reels engine** (9:16): word-by-word animated captions, punch-in jump zooms, colour grade, popup cards
  (real screenshots, scrolling web pages, terminal, folders, progress bars, emoji), SFX, ducked music, bleeps,
  a "comment X" CTA end card, -14 LUFS. A 45 s reel renders in about 20 s.
- **Montage engine** (9:16): many short clips cut to a music drop, speed ramps, freeze frames, text punches.
- **Episode engine** (16:9, long form): teaser, punchline zooms, reaction memes, captions, bleeps, music beds, 1080p60.
- **MG engine** (9:16, Remotion): motion graphics over a talking-head raw cut, MG panel on top / face below, captions on
  the seam, full-screen MG over reading glances; price hook, beat-stepped list, dial, self-typing doc, comparison table,
  comment-keyword CTA with a live voice waveform, share sheet. A 50 s reel renders in about a minute.
- A Shorts cutter, a QC checklist, and Claude Code **skills** that run the whole workflow for you.

You give Claude raw footage, a brief and (optionally) a reference video. Claude transcribes it, writes the edit
list, renders, mixes, checks its own work and hands you the video. Works for any niche: the style lives in
`docs/STYLE.md` and in the reference you give it.

---

## Quick start (paste this into Claude Code)

Open Claude Code (desktop app, CLI or VS Code) in an empty folder where you want the kit, and paste:

> Clone https://github.com/arjunsaxena3105-ship-it/arjax-edit-kit into this folder, open it, read its README and CLAUDE.md, and run the kit-setup skill.

Claude clones the repo, installs the Python environment, downloads the AI models (~1.7 GB), and tells you
which media you still need to add. Then:

> I put my clip in `Reel 1/`. Make it a reel like my reference, captions in Hinglish, CTA "comment KIT".

or, for long form:

> I put my recording in `Episode 1/`. Edit episode 1.

### Or by hand

```powershell
git clone https://github.com/arjunsaxena3105-ship-it/arjax-edit-kit
cd arjax-edit-kit
powershell -ExecutionPolicy Bypass -File .\setup.ps1
claude                                                      # start Claude Code here
```

---

## What YOU have to provide

| You provide | Why | Where it goes |
|---|---|---|
| **A Windows PC with an NVIDIA GPU** (RTX recommended, recent driver) | rendering uses NVENC; Whisper and voice separation use CUDA | — |
| **Python 3.11–3.13, ffmpeg, git** | `winget install Python.Python.3.13 Gyan.FFmpeg Git.Git` | — |
| **Node.js 18+** (only for the MG engine) | `winget install OpenJS.NodeJS.LTS`; Remotion renders the motion graphics | — |
| **Claude Code** with a Claude plan | it runs the skills and writes the edits | — |
| **~5 GB free disk** + room for your recordings (a 1-hour 1080p60 raw can be 30 GB) | venv + models + renders | — |
| **Your raw footage** (.mov / .mkv / .mp4: phone, camera, screen or game recordings) | the source | `Reel N/raw clip.mov` or `Episode N/episode N raw clip.mov` |
| **B-roll / screenshots** (optional) | popup cards in reels | `Reel N/shots/` |
| **A reference video** (optional) | Claude matches its pacing and look | `Reel N/reference/` |
| **Your reaction clips** | cut in right after punchlines | `indian memes/` |
| **Sound effects** (boom, record scratch, bonk, crowd aww…) | comedy accents | `sfx/` |
| **Overlays** (green-screen hands/arrows/loading, ink & paper-tear transitions, flashes) | visual gags and transitions | `VEC ASSETS/` |
| **Music beds** you have the rights to | serious / emotional stretches | `VEC ASSETS/Music/` |
| **Your logo** | title card | `VEC ASSETS/Flags/logo.png` |
| **A brief** (what the episode is, must-keep moments, the previous episode for a recap, a reference edit if you have one) | so the edit matches what you want | just tell Claude |

**No media is included** in this repo, only code and instructions. You build your own library from files you
made or are licensed to use. [docs/ASSETS.md](docs/ASSETS.md) walks you through it, and
`scripts/check_assets.py` shows what you have and what's missing. You don't need everything: the engine only
opens what your edit actually uses. Your real file names go in a private, git-ignored `assets_local.py`
(the `asset-library` skill writes it).

## What Claude does for you

- **Sets everything up** — venv, models, GPU check, asset report (`kit-setup`).
- **Voiceovers with emotion** (`voiceover`): your own cloned voice (or a stock one) in Hindi / Hinglish /
  English and 20+ languages, per-line emotion, best-take picking, caption timings. Local GPU, no subscription.
- **Cuts cinematic films to a song** (`cinematic-edit`): many phone clips + one track → shots mapped to your
  storyboard, cuts on the beat, black on the song's silences, warm / dusk / cold film looks, god rays from real
  light sources, slow motion from 60 fps clips. Reads the 10-bit camera originals, so dark night footage stays clean.
- **Edits reels / shorts** (`reel-edit`): crops to 9:16, trims dead air, transcribes, writes word-by-word
  captions, jump zooms, popup cards from your screenshots, SFX on every beat, music bed, CTA end card, QC stills.
- **Edits full episodes** (`episode-edit`): separates voice from game audio, transcribes (Hindi / Hinglish / English),
  reads the whole transcript, storyboards a teaser + recap + acts, then writes the edit list:
  - dialogue kept whole, dead air trimmed
  - your reaction clips right after punchlines, trimmed to the line
  - B&W + eased zoom + SFX on every punchline
  - Impact captions timed to the word, lowercase asides, glow text, black text cards, HUD text on bosses / moves
  - fast-forwards with a run SFX, "A Few Moments Later", green-screen overlays, ink / paper-tear / flash transitions
  - bleeps on every swear word (Hindi too) with `#` in captions
  - music beds, voice cleanup, game-audio ducking, −14 LUFS master, 1080p60 export
- **Takes revision notes** by timestamp ("at 12:34 the caption is early") and re-renders only what changed.
- **QCs its own work** before handing over (`episode-qc`): caption sync, black frames, bleeps, lengths, frames at every edit.
- **Cuts Shorts** (`episode-shorts`): hook-first vertical clips under 60 s, plus an upload report with titles and hashtags.
- **Manages your library** (`asset-library`): registers your reaction clips (finds the spoken line automatically), sound effects and overlay packs.

Claude never uploads or posts anything; publishing stays your call.

## The style

The defaults are in [docs/STYLE.md](docs/STYLE.md) (reels: fast captions + popups + CTA; long form: meme comedy,
Hinglish, dense SFX, 1080p60). **Edit that file to make the kit edit like you.** Claude reads it before every job.
The QC rules it checks against are in [docs/QC_CHECKLIST.md](docs/QC_CHECKLIST.md).

## Folder layout

```
arjax-edit-kit/
├─ README.md  CLAUDE.md  setup.ps1
├─ .claude/skills/        kit-setup, reel-edit, cinematic-edit, voiceover, episode-edit, episode-qc, episode-shorts, asset-library
├─ docs/                  STYLE.md, PLAYBOOK.md (retention + money), QC_CHECKLIST.md, ENGINE.md (how the engine + edit list work), ASSETS.md (add your own media), SAFE_SKILLS.md (checked skill list + the line to say before installing any skill)
├─ scripts/               check_assets.py
├─ tools/
│  ├─ bin/                separate_voice, transcribe, words_lookup, verify_separation, audio_stats, match_reference, meme_punchlines,
│  │                      cold_open (best hook moments), beats (beat grid + hits), retention_qc (hook / pacing / silence / loudness),
│  │                      contact_sheet (labelled clip sheets), silences (song stops + sound windows)
│  ├─ editing/            reels_engine/ (9:16 talking-head + montage/), cinematic_engine/ (films cut to a song), episode_engine/ (long form), ep3_engine/ (Shorts cutter)
│  ├─ models/  venv/      created by setup.ps1
├─ sfx/  indian memes/  VEC ASSETS/     your media library (git-ignored)
└─ Reel 1/  Episode 1/    one folder per video (git-ignored): raw, edit/, work/, shorts/
```

## How it works (short version)

Reels: `raw → transcribe --roman → Claude writes edit/edl.py → render.py (shots → audio → overlay pass) → render.py --stills (QC)`

Cinematic: `clips + song → contact_sheet + silences + beats → Claude writes edit/edl.json → cine.py --stills (QC) → cine.py`

Episodes: `raw → separate_voice → transcribe → Claude writes edit/edl.py → run.py (video segments) → audio.py (mix) → assemble.py → QC`

The edit list is plain Python in source timestamps, so every revision is a small text change and a re-render.
Full details and the edit-list vocabulary: [docs/ENGINE.md](docs/ENGINE.md).

## Troubleshooting

| Problem | Fix |
|---|---|
| `CUDAExecutionProvider` missing / Whisper runs on CPU | update the NVIDIA driver; re-run `setup.ps1` (installs the CUDA 12 wheels) |
| `h264_nvenc` not found | your ffmpeg build lacks NVENC or there's no NVIDIA GPU; install `Gyan.FFmpeg`, or swap to `libx264` in `engine.py` |
| `cannot open resource` for a font | the engines use Windows fonts (Impact, Segoe UI Black/Bold/Emoji, Consolas); on other OSes set `$env:FONT_DIR` or change `F` in `engine.py` |
| a clip / SFX file not found | run `scripts/check_assets.py`; add the file or ask Claude to register it |
| renders are slow | lower `JOBS` (`$env:JOBS=2`) if the GPU runs out of memory; keep the kit off OneDrive |

## Credits and licences

- Kit code and skills: MIT ([LICENSE](LICENSE)).
- [faster-whisper](https://github.com/SYSTRAN/faster-whisper) + OpenAI Whisper large-v3-turbo (MIT).
- Kim_Vocal_2 MDX-Net model from the [Ultimate Vocal Remover](https://github.com/Anjok07/ultimatevocalremovergui) model repo.
- No media of any kind is included or downloaded by this kit.

## Changelog

- **2026-12-11** MCP server (`tools/mcp/arjax_edit_mcp.py`): Claude Desktop / Code / any MCP app can call the kit as
  tools: `video_info`, `cut_pauses`, `add_captions` (Roman-Hinglish Whisper + pill captions), `export_reel` (9:16, -14 LUFS).
  HDR phone clips tone-mapped, NVENC with CPU fallback. Setup in `tools/mcp/README.md`. `ARJAX_MODELS` env lets tools share one model folder.
- **2026-12-10** MG engine (`tools/editing/mg_engine/`, skill `mg-edit`): Remotion project that renders the whole reel
  over a raw cut from one edit list (`edl.json`): face / split / full layout with eased 0.3 s changes, pill captions on
  the seam, 9 scene types (5 adapted from video-shotcraft cards, Apache-2.0), voice-driven waveform, BT.709 output.
  `prep.py` builds captions + voice envelope and drafts captions from Whisper words. Speed notes in ENGINE.md.
- **2026-12-08** Cinematic engine (`tools/editing/cinematic_engine/`, skill `cinematic-edit`): many clips + one
  song → beat-cut film, black on the song's silences, warm / dusk / cold looks, god rays, 60 fps slow motion,
  16-bit decode from HDR / SDR camera originals with denoise before exposure (no pixelated night shots).
  New tools `contact_sheet.py` and `silences.py`; `opencv-python-headless` added to requirements.
- **2026-12-01** Crisp voice: clarity EQ instead of denoise in `voice_cut.py`, `VOICE_FX` to skip the engine's
  second voice pass, muffled game audio under VO.
- **2026-12-03** `docs/SAFE_SKILLS.md`: the Claude skills I use and checked, the one line to say before installing
  any skill, and 3 rules (padhwao, naam se bulao, kam rakho).
- **2026-12-01** `voice_cut.py`: the creator's own recording -> tight, clean VO (fumbles / dead air cut, gentle
  speed-up, time map for frame-exact captions).
- **2026-12-01** `voice_pick.py` (listens back to every take, keeps the expressive one that matches the script),
  title cards auto-fit their width, reel-edit storyboard arc (hook / context / evidence / climax / CTA).
- **2026-12-01** `voiceover` skill + `tools/bin/voice.py` + `tools/setup_voice.ps1` (cloned voice with emotion, Chatterbox);
  reels engine: fit layout for gameplay, per-shot crop, timed captions, emoji / keyword fixes; gameplay Shorts example.
- **2026-12-01** Retention playbook (`docs/PLAYBOOK.md`: formats, cold open, speed ramps + beat sync, callouts,
  sound design, meme restraint, copyright / 18+ rules, 30-day roadmap, 5 ways to earn) applied by every skill;
  new tools `cold_open.py`, `beats.py`, `retention_qc.py`; QC checklist items 13-15.
- **2026-12-01** Natural grade is the default (gentle skin white balance + soft key light, no vibrance boost).
- **2026-12-01** Kinetic titles (letter-by-letter slam + glitch) and side-by-side variants (`--edl edl_v2`).
- **2026-12-01** Pro colour: per-shot auto white balance from skin, virtual key light, vibrance + CAS sharpening;
  PiP layout (face bubble); music beds stitched from parts (e.g. a reference reel's separated instrumental).
- **2026-12-01** Split layout for reels (graphics panel on a GitHub-dark backdrop above, face below), card `scale`,
  clearer encoder errors.
- **2026-12-01** Reels engine (`tools/editing/reels_engine/`): talking-head reels with word-by-word captions,
  jump zooms, popup cards (image / scrolling page / terminal / folder / progress / chips / emoji), CTA end card;
  montage engine for multi-clip reels; `reel-edit` skill; `transcribe.py --roman` for Hinglish captions in
  Roman letters; kit repositioned from gaming-only to any kind of video.
- **2026-11-30** First release: episode engine, Shorts cutter, voice separation, skills, QC checklist.
