# One-time setup for the edit kit (Windows, PowerShell).
#   powershell -ExecutionPolicy Bypass -File .\setup.ps1
# Creates tools\venv, installs the Python packages, downloads the two AI models (~1.7 GB),
# and checks that ffmpeg and an NVIDIA GPU are available.

$ErrorActionPreference = "Stop"
$Root  = Split-Path -Parent $MyInvocation.MyCommand.Path
$Tools = Join-Path $Root "tools"
$Venv  = Join-Path $Tools "venv"
$Py    = Join-Path $Venv "Scripts\python.exe"
$Models = Join-Path $Tools "models"

function Step($msg) { Write-Host "`n==> $msg" -ForegroundColor Cyan }

Step "Checking ffmpeg"
if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) {
    Write-Host "ffmpeg not found. Install it with:  winget install Gyan.FFmpeg   (then open a new terminal and re-run)" -ForegroundColor Yellow
    exit 1
}
ffmpeg -hide_banner -encoders 2>$null | Select-String "h264_nvenc" | Out-Null
if (-not $?) { Write-Host "Warning: this ffmpeg has no h264_nvenc encoder. The renderer needs an NVIDIA GPU + NVENC." -ForegroundColor Yellow }

Step "Checking NVIDIA GPU"
if (Get-Command nvidia-smi -ErrorAction SilentlyContinue) { nvidia-smi --query-gpu=name,driver_version --format=csv,noheader }
else { Write-Host "Warning: nvidia-smi not found. Transcription/separation will fall back to CPU (slow) and rendering will fail." -ForegroundColor Yellow }

Step "Creating Python venv (Python 3.13 preferred)"
if (-not (Test-Path $Py)) {
    $made = $false
    foreach ($v in @("3.13", "3.12", "3.11")) {
        try { py -$v -m venv $Venv; if (Test-Path $Py) { $made = $true; break } } catch {}
    }
    if (-not $made) { python -m venv $Venv }
}
& $Py -m pip install --upgrade pip
& $Py -m pip install -r (Join-Path $Tools "requirements.txt")

Step "Downloading Whisper large-v3-turbo (speech-to-text, ~1.6 GB)"
$Whisper = Join-Path $Models "whisper-large-v3-turbo"
if (-not (Test-Path (Join-Path $Whisper "model.bin"))) {
    & $Py -c "from faster_whisper.utils import download_model; download_model('large-v3-turbo', output_dir=r'$Whisper')"
} else { Write-Host "already there" }

Step "Downloading Kim_Vocal_2.onnx (voice / game-audio separation, ~65 MB)"
$Kim = Join-Path $Models "Kim_Vocal_2.onnx"
if (-not (Test-Path $Kim)) {
    New-Item -ItemType Directory -Force $Models | Out-Null
    Invoke-WebRequest "https://github.com/TRvlvr/model_repo/releases/download/all_public_uvr_models/Kim_Vocal_2.onnx" -OutFile $Kim
} else { Write-Host "already there" }

Step "Creating asset folders"
foreach ($d in @("sfx", "indian memes", "VEC ASSETS")) { New-Item -ItemType Directory -Force (Join-Path $Root $d) | Out-Null }

Step "Checking which assets the engine expects"
& $Py (Join-Path $Root "scripts\check_assets.py")

Write-Host "`nSetup done. Open this folder in Claude Code and say: 'edit my new episode' (see README.md)." -ForegroundColor Green
