# Voice venv for tools/bin/voice.py (Chatterbox TTS, voice cloning with emotion). ~6 GB with model weights.
# chatterbox-tts pins torch 2.6, which has no RTX 50-series kernels; we install torch 2.7.1 + CUDA 12.8 instead
# and add Chatterbox's other dependencies by hand (its Gradio web UI is not needed).
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$py311 = (py -3.11 -c "import sys; print(sys.executable)")
& $py311 -m venv "$root\voice-venv"
$v = "$root\voice-venv\Scripts\python.exe"
& $v -m pip install --upgrade pip
& $v -m pip install torch==2.7.1 torchaudio==2.7.1 --index-url https://download.pytorch.org/whl/cu128
& $v -m pip install chatterbox-tts==0.1.7 --no-deps
& $v -m pip install "numpy<2.0" librosa==0.11.0 s3tokenizer transformers==5.2.0 diffusers==0.29.0 "resemble-perth>=1.0.0" `
    conformer==0.3.2 safetensors==0.5.3 spacy-pkuseg pykakasi==2.3.0 pyloudnorm omegaconf
& $v -c "import torch, chatterbox; print('voice venv ready:', torch.__version__, 'CUDA', torch.cuda.is_available())"
