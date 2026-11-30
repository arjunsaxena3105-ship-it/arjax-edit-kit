---
name: clips-studio-setup
description: Install Clips Studio / Clips Kitty (open-source, runs locally) next to this kit and connect it to Claude Code as an MCP server, so long streams and videos can be turned into ranked vertical clips automatically. Use when someone asks to set up clips studio, Clips Kitty, automatic clipping from YouTube/Twitch/Kick links, or the clips-kitty tools are missing.
---

# Clips Studio setup

[Clips Studio](https://github.com/ColinGPT9/clips-studio) (app name: Clips Kitty) is a separate open-source
project (AGPL-3.0) by ColinGPT9. It finds the best moments in a long video, crops to 9:16, captions and titles
them. This kit does not bundle it; this skill clones and connects it. Our own `episode-shorts` skill is for
hand-picked Shorts in the house style; Clips Studio is for fast, automatic clip discovery.

## Easiest route for non-coders

Point the user to the Microsoft Store build or the Web Setup installer on the project's Releases page: it
bundles Python, FFmpeg and the models. Then skip to **Connect to Claude Code** using `api.exe mcp` from the
app's `resources\backend` folder.

## From source (what this kit's author uses)

Needs Python 3.10+ (3.11 known good), Node.js 18+, FFmpeg on PATH, and [Ollama](https://ollama.com) with a model
pulled (`ollama pull gemma:7b`). Check each and report what is missing; installing software on their machine
is the user's call, so give the command and ask.

From the kit's root folder (the clone goes in `clips-studio/`, which this repo's `.gitignore` excludes):

```powershell
git clone https://github.com/ColinGPT9/clips-studio
cd clips-studio
py -3.11 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt     # long: torch + models, run in the background
cd ui; npm install; cd ..
```

Read its `README.md` and `KNOWN-ISSUES.md` after cloning: they are the source of truth if anything here is out
of date.

## Run it

- Desktop app: `cd ui; npm run dev` (starts its own Python engine), or
- Engine only: `.venv\Scripts\python main.py serve` (listens on `127.0.0.1:8765`).

## Connect to Claude Code

```powershell
claude mcp add clips-kitty -- "<kit>\clips-studio\.venv\Scripts\python.exe" "<kit>\clips-studio\main.py" mcp
```

Then copy its skill so Claude knows the tools:
`clips-studio\skills\clips-kitty\SKILL.md` → `.claude\skills\clips-kitty\SKILL.md` in this kit.
Restart Claude Code. Test with "list my Clips Kitty videos". The engine (app or `serve`) must be running, or
the tools report that it is not answering.

## Using it with this kit

Typical flow: queue the raw recording with `queue_local_file`, start the queue, later `list_clips` to see the
ranked moments, then either export the clips directly or use the timestamps as candidates for the
`episode-shorts` skill. Nothing is posted anywhere without the user's explicit yes.
