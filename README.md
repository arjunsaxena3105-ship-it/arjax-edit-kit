# ARJAX Edit Kit

**Turn a raw gameplay recording into a finished, meme-heavy YouTube episode and Shorts by talking to Claude Code.**

This is the exact toolkit used to edit the *Where Winds Meet* Hinglish gameplay series: voice/game audio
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
tools\venv\Scripts\python scripts\fetch_mixkit_sfx.py      # free Mixkit SFX (optional, ~30 MB)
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
| **Your meme clips** | reaction memes after punchlines | `indian memes/` |
| **Meme sound effects** (vine boom, bruh, oof, among us…) | comedy accents | `sfx/` |
| **Overlays** (green-screen hands/arrows/loading, ink & paper-tear transitions, flashes) | visual gags and transitions | `VEC ASSETS/` |
| **Music beds** (no-copyright or licensed) | serious / emotional stretches | `VEC ASSETS/Music/` |
| **Your game's logo** | title card | `VEC ASSETS/Flags/wwm logo.png` |
| **A brief** (what the episode is, must-keep moments, the previous episode for a recap, a reference edit if you have one) | so the edit matches what you want | just tell Claude |

**Media is not included** in this repo: memes, SFX and overlays belong to their creators and most free packs
forbid re-sharing. [docs/ASSETS.md](docs/ASSETS.md) lists every file name the engine knows, and
`scripts/check_assets.py` shows what you have and what's missing. You don't need everything: the engine only
opens what your edit actually uses, and Claude can remap it to your own files (`asset-library` skill).

## What Claude does for you

- **Sets everything up** — venv, models, GPU check, asset report (`kit-setup`).
- **Edits full episodes** (`episode-edit`): separates voice from game audio, transcribes (Hindi / Hinglish / English),
  reads the whole transcript, storyboards a teaser + recap + acts, then writes the edit list:
  - dialogue kept whole, dead air trimmed
  - reaction memes right after punchlines, trimmed to the catchphrase
  - B&W + eased zoom + SFX on every punchline
  - Impact captions timed to the word, lowercase asides, glow text, black text cards, HUD text on bosses / moves
  - fast-forwards with a run SFX, "A Few Moments Later", green-screen overlays, ink / paper-tear / flash transitions
  - bleeps on every swear word (Hindi too) with `#` in captions
  - music beds, voice cleanup, game-audio ducking, −14 LUFS master, 1080p60 export
- **Takes revision notes** by timestamp ("at 12:34 the caption is early") and re-renders only what changed.
- **QCs its own work** before handing over (`episode-qc`): caption sync, black frames, bleeps, lengths, frames at every edit.
- **Cuts Shorts** (`episode-shorts`): hook-first vertical clips under 60 s, plus an upload report with titles and hashtags.
- **Manages your library** (`asset-library`): registers new memes (finds their punchline automatically), SFX, overlay packs.
- **Optional automatic clipping** (`clips-studio-setup`): installs and connects the open-source
  [Clips Studio / Clips Kitty](https://github.com/ColinGPT9/clips-studio) to find clip-worthy moments in long streams.

Claude never uploads or posts anything; publishing stays your call.

## The style

The defaults are in [docs/STYLE.md](docs/STYLE.md) (long-form meme comedy, Hinglish, dense SFX, serious acts
without memes, 1080p60). **Edit that file to make the kit edit like you.** Claude reads it before every job.
The QC rules it checks against are in [docs/QC_CHECKLIST.md](docs/QC_CHECKLIST.md).

## Folder layout

```
arjax-edit-kit/
├─ README.md  CLAUDE.md  setup.ps1
├─ .claude/skills/        kit-setup, episode-edit, episode-qc, episode-shorts, asset-library, clips-studio-setup
├─ docs/                  STYLE.md, QC_CHECKLIST.md, ENGINE.md (how the engine + edit list work), ASSETS.md
├─ scripts/               check_assets.py, fetch_mixkit_sfx.py
├─ tools/
│  ├─ bin/                separate_voice, transcribe, words_lookup, verify_separation, audio_stats, match_reference, meme_punchlines
│  ├─ editing/            episode_engine/ (latest), ep3_engine/ (+ Shorts renderer), ep2_engine/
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
| a meme / SFX file not found | run `scripts/check_assets.py`; add the file or ask Claude to remap it |
| renders are slow | lower `JOBS` (`$env:JOBS=2`) if the GPU runs out of memory; keep the kit off OneDrive |

## Credits and licences

- Kit code and skills: MIT ([LICENSE](LICENSE)).
- [faster-whisper](https://github.com/SYSTRAN/faster-whisper) + OpenAI Whisper large-v3-turbo (MIT).
- Kim_Vocal_2 MDX-Net model from the [Ultimate Vocal Remover](https://github.com/Anjok07/ultimatevocalremovergui) model repo.
- SFX in `sfx/LIBRARY.md` from [Mixkit](https://mixkit.co/free-sound-effects/) under the Mixkit Sound Effects Free License (downloaded by each user, not redistributed).
- Clips Studio / Clips Kitty by ColinGPT9, AGPL-3.0, cloned separately and not included here.
