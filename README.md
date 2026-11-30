# ARJAX Edit Kit

**Turn a raw gameplay recording into a finished, meme-heavy YouTube episode and Shorts by talking to Claude Code.**

This is the exact toolkit I use to edit my own Hinglish gameplay series: voice/game audio
separation, Whisper transcription with word timings, a Python + ffmpeg edit engine (teaser, B&W punchline
zooms, reaction memes, SFX, Impact captions, bleeps, music beds, 1080p60 export), a Shorts renderer, a QC
checklist, and Claude Code **skills** that run the whole workflow for you.

You give Claude a raw recording and a brief. Claude transcribes it, writes the edit list, renders, mixes,
checks its own work and hands you the video.

---

## Quick start (paste this into Claude Code)

Open Claude Code (desktop app, CLI or VS Code) in an empty folder where you want the kit, and paste:

> Clone https://github.com/arjunsaxena3105-ship-it/arjax-edit-kit into this folder, open it, read its README and CLAUDE.md, and run the kit-setup skill.

Claude clones the repo, installs the Python environment, downloads the AI models (~1.7 GB), and tells you
which media you still need to add. Then:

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
| **Claude Code** with a Claude plan | it runs the skills and writes the edits | — |
| **~5 GB free disk** + room for your recordings (a 1-hour 1080p60 raw can be 30 GB) | venv + models + renders | — |
| **Your raw recording(s)** (.mov / .mkv / .mp4, mic + game audio mixed is fine) | the source | `Episode N/episode N raw clip.mov` |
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

The defaults are in [docs/STYLE.md](docs/STYLE.md) (long-form meme comedy, Hinglish, dense SFX, serious acts
without memes, 1080p60). **Edit that file to make the kit edit like you.** Claude reads it before every job.
The QC rules it checks against are in [docs/QC_CHECKLIST.md](docs/QC_CHECKLIST.md).

## Folder layout

```
arjax-edit-kit/
├─ README.md  CLAUDE.md  setup.ps1
├─ .claude/skills/        kit-setup, episode-edit, episode-qc, episode-shorts, asset-library
├─ docs/                  STYLE.md, QC_CHECKLIST.md, ENGINE.md (how the engine + edit list work), ASSETS.md (add your own media)
├─ scripts/               check_assets.py
├─ tools/
│  ├─ bin/                separate_voice, transcribe, words_lookup, verify_separation, audio_stats, match_reference, meme_punchlines
│  ├─ editing/            episode_engine/ (edit engine + edit-list template), ep3_engine/ (Shorts renderer)
│  ├─ models/  venv/      created by setup.ps1
├─ sfx/  indian memes/  VEC ASSETS/     your media library (git-ignored)
└─ Episode 1/             one folder per episode (git-ignored): raw, edit/, work/, shorts/
```

## How it works (short version)

`raw → separate_voice → transcribe → Claude writes edit/edl.py → run.py (video segments) → audio.py (mix) → assemble.py → QC`

The edit list is plain Python in source timestamps, so every revision is a small text change and a re-render.
Full details and the edit-list vocabulary: [docs/ENGINE.md](docs/ENGINE.md).

## Troubleshooting

| Problem | Fix |
|---|---|
| `CUDAExecutionProvider` missing / Whisper runs on CPU | update the NVIDIA driver; re-run `setup.ps1` (installs the CUDA 12 wheels) |
| `h264_nvenc` not found | your ffmpeg build lacks NVENC or there's no NVIDIA GPU; install `Gyan.FFmpeg`, or swap to `libx264` in `engine.py` |
| `cannot open resource` for a font | the engine uses Windows fonts (`impact.ttf`, `seguisb.ttf`); on other OSes change `F` in `engine.py` |
| a clip / SFX file not found | run `scripts/check_assets.py`; add the file or ask Claude to register it |
| renders are slow | lower `JOBS` (`$env:JOBS=2`) if the GPU runs out of memory; keep the kit off OneDrive |

## Credits and licences

- Kit code and skills: MIT ([LICENSE](LICENSE)).
- [faster-whisper](https://github.com/SYSTRAN/faster-whisper) + OpenAI Whisper large-v3-turbo (MIT).
- Kim_Vocal_2 MDX-Net model from the [Ultimate Vocal Remover](https://github.com/Anjok07/ultimatevocalremovergui) model repo.
- No media of any kind is included or downloaded by this kit.
