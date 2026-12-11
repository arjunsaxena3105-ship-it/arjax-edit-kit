"""Shared helpers for the toolkit: paths, GPU (CUDA) setup, ffmpeg audio I/O."""
import os, sys, glob, wave, subprocess
import numpy as np

TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MEMES = os.path.dirname(TOOLS)
MODELS = os.environ.get("ARJAX_MODELS") or os.path.join(TOOLS, "models")   # env: share one model folder
WHISPER = os.path.join(MODELS, "whisper-large-v3-turbo")
VOCAL_MODEL = os.path.join(MODELS, "Kim_Vocal_2.onnx")
RESOLVE = r"C:\Program Files\Blackmagic Design\DaVinci Resolve"   # ships CUDA 12 + cuDNN 9 DLLs we reuse

def setup_cuda():
    """Make CUDA 12 / cuDNN 9 DLLs visible (from DaVinci Resolve, or nvidia pip wheels if installed)."""
    dirs = [RESOLVE] if os.path.isdir(RESOLVE) else []
    venv = os.path.dirname(os.path.dirname(sys.executable))
    dirs += glob.glob(os.path.join(venv, "Lib", "site-packages", "nvidia", "*", "bin"))
    for d in dirs:
        os.add_dll_directory(d); os.environ["PATH"] = d + os.pathsep + os.environ["PATH"]

def load_audio(path, sr=16000, mono=True, start=None, dur=None):
    """Decode any audio/video file with ffmpeg -> float32 numpy (mono: [n], stereo: [n,2])."""
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", str(start)] if start else []) + (["-t", str(dur)] if dur else []) + \
          ["-i", path, "-vn", "-ac", "1" if mono else "2", "-ar", str(sr), "-f", "f32le", "-"]
    x = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).copy()
    return x if mono else x.reshape(-1, 2)

def read_wav(path):
    w = wave.open(path); x = np.frombuffer(w.readframes(w.getnframes()), np.int16)
    return x.reshape(-1, w.getnchannels()).astype(np.float32) / 32768, w.getframerate()

def write_wav(path, x, sr):
    x = np.atleast_2d(x.T).T if x.ndim == 1 else x
    o = wave.open(path, "wb"); o.setnchannels(x.shape[1]); o.setsampwidth(2); o.setframerate(sr)
    o.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); o.close()
