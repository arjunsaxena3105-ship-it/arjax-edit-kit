---
name: kit-setup
description: First-time setup of this edit kit on a new computer - Python venv, Whisper and voice-separation models, ffmpeg, GPU check, empty asset folders. Use when someone has just cloned the repo, says "set this up", "install", "get started", or when any tool fails because tools/venv or tools/models is missing.
---

# Kit setup

Goal: after this, `tools/venv` exists, both models are in `tools/models`, ffmpeg works, and the user knows which
assets they still have to add.

## Steps

0. **Get the kit.** If the current folder is not already the kit (no `setup.ps1` / `tools/editing/`), tell the
   user you will clone it, then run `git clone https://github.com/arjunsaxena3105-ship-it/arjax-edit-kit` and `cd arjax-edit-kit`. Everything below runs from there.

1. **Check the machine** (report each result in one line):
   - Windows 10/11. The engine uses `C:/Windows/Fonts/impact.ttf` and NVENC. On macOS/Linux, say the renderer
     needs changes (fonts path, `libx264` instead of `h264_nvenc`) and ask before going on.
   - `nvidia-smi` → GPU name. No NVIDIA GPU means slow CPU transcription and rendering needs `libx264`.
   - `ffmpeg -version`. If missing, tell the user to run `winget install Gyan.FFmpeg` (it is their machine; ask
     before installing anything), then open a new terminal.
   - Python 3.11–3.13 via `py -0`.
2. **Run the setup script** from the repo root, in the background (the model download is ~1.7 GB):
   `powershell -ExecutionPolicy Bypass -File .\setup.ps1`
   It creates `tools\venv`, installs `tools\requirements.txt`, downloads Whisper large-v3-turbo and
   `Kim_Vocal_2.onnx`, creates `sfx/`, `indian memes/`, `VEC ASSETS/`, and runs the asset check.
3. **Verify the GPU path works:**
   `tools\venv\Scripts\python -c "import sys; sys.path.insert(0,'tools/bin'); from _common import setup_cuda; setup_cuda(); import onnxruntime as o; print(o.get_available_providers())"`
   Want `CUDAExecutionProvider` in the list. If not: the `nvidia-cublas-cu12` / `nvidia-cudnn-cu12` wheels did not
   install, or the driver is too old for CUDA 12.
4. **Explain the asset folders:** the kit ships with no media. Walk the user through `docs/ASSETS.md`
   (what goes in `sfx/`, `indian memes/` and `VEC ASSETS/`, and where to get files they are allowed to use).
5. **Asset report:** `tools\venv\Scripts\python scripts\check_assets.py`. Explain that missing memes / meme SFX /
   overlays are expected on a fresh clone. Offer the `asset-library` skill to
   register the user's own files.

## Finish

Tell the user, in plain words: what is installed, what is missing (assets), and the one thing to do next:
"put your raw recording in a folder like `Episode 1/` and say *edit episode 1*".
