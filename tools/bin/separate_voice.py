"""Split a recording's single mixed track into VOICE (mic + NPC speech) and GAME (music/SFX) stems.
MDX-Net Kim_Vocal_2 via onnxruntime-gpu (~5 min for 70 min of audio on the RTX 5060).

Usage:  python separate_voice.py <video_or_audio> <out_dir> [--cpu]
Writes: <out_dir>/full48k.wav  voice48k.wav  game48k.wav   (48 kHz stereo; full = voice + game exactly)
"""
import os, sys, time, subprocess, numpy as np
from _common import setup_cuda, load_audio, write_wav, VOCAL_MODEL

src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True); setup_cuda()
import onnxruntime as ort
ort.set_default_logger_severity(3)

N_FFT, HOP, DIM_F, DIM_T, COMP = 7680, 1024, 3072, 256, 1.009
NB, TRIM = N_FFT // 2 + 1, N_FFT // 2
CHUNK = HOP * (DIM_T - 1); GEN = CHUNK - 2 * TRIM
WIN = (0.5 - 0.5 * np.cos(2 * np.pi * np.arange(N_FFT) / N_FFT)).astype(np.float32)

def stft(x):
    xp = np.pad(x, ((0, 0), (N_FFT // 2, N_FFT // 2)), mode="reflect")
    idx = np.arange(DIM_T)[:, None] * HOP + np.arange(N_FFT)[None, :]
    S = np.fft.rfft(xp[:, idx] * WIN, axis=-1).transpose(0, 2, 1)[:, :DIM_F]
    return np.stack([S[0].real, S[0].imag, S[1].real, S[1].imag]).astype(np.float32)

def istft(y):
    S = np.zeros((2, NB, DIM_T), np.complex64); S[0, :DIM_F] = y[0] + 1j * y[1]; S[1, :DIM_F] = y[2] + 1j * y[3]
    fr = np.fft.irfft(S.transpose(0, 2, 1), n=N_FFT, axis=-1) * WIN
    L = N_FFT + HOP * (DIM_T - 1); o = np.zeros((2, L), np.float32); ws = np.zeros(L, np.float32)
    for t in range(DIM_T): o[:, t * HOP:t * HOP + N_FFT] += fr[:, t]; ws[t * HOP:t * HOP + N_FFT] += WIN ** 2
    return (o / np.maximum(ws, 1e-8))[:, N_FFT // 2:N_FFT // 2 + CHUNK]

full48 = load_audio(src, 48000, mono=False); write_wav(os.path.join(out, "full48k.wav"), full48, 48000)
mix = load_audio(src, 44100, mono=False).T            # model is trained at 44.1 kHz
n = mix.shape[1]; pad = GEN - n % GEN
mixp = np.concatenate([np.zeros((2, TRIM), np.float32), mix, np.zeros((2, pad + TRIM), np.float32)], 1)
# HEURISTIC conv search matters: the default exhaustive search made this ~40x slower on this GPU
prov = ["CPUExecutionProvider"] if "--cpu" in sys.argv else \
       [("CUDAExecutionProvider", {"cudnn_conv_algo_search": "HEURISTIC", "cudnn_conv_use_max_workspace": "1"}), "CPUExecutionProvider"]
sess = ort.InferenceSession(VOCAL_MODEL, providers=prov); name = sess.get_inputs()[0].name
print("provider:", sess.get_providers()[0], flush=True)
voc = np.zeros((2, n + pad), np.float32); starts = range(0, n + pad, GEN); t0 = time.time()
for k, s in enumerate(starts):
    X = stft(mixp[:, s:s + CHUNK])[None]
    Y = (sess.run(None, {name: X})[0] - sess.run(None, {name: -X})[0]) * 0.5      # UVR-style denoise pass
    voc[:, s:s + GEN] = istft(Y[0])[:, TRIM:TRIM + GEN]
    if k % 100 == 0: print(f"{k}/{len(starts)} chunks, {time.time() - t0:.0f}s", flush=True)
v441 = os.path.join(out, "_voice441.wav"); write_wav(v441, (voc[:, :n] * COMP).T, 44100)
v48 = os.path.join(out, "voice48k.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v441, "-af", "aresample=48000:resampler=soxr:precision=28", "-c:a", "pcm_s16le", v48], check=True)
os.remove(v441)
from _common import read_wav
v, _ = read_wav(v48); m = min(len(v), len(full48))
write_wav(os.path.join(out, "game48k.wav"), full48[:m] - v[:m], 48000)
print(f"done in {time.time() - t0:.0f}s -> {out}")
