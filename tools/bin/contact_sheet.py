"""Contact sheets of camera clips, so you (or Claude) can pick shot ranges without scrubbing.

Usage:  python contact_sheet.py <clip or folder> [--out sheets] [--step 1.0] [--from 0] [--to 0] [--cols 6] [--lift 1.0]
One JPEG per clip: a frame every --step seconds, each labelled "clip: time". HDR (HLG / PQ) clips are tone mapped,
rotated phone clips come out upright. --from/--to zoom into a range with a small --step (e.g. 0.25) to find the
exact frame a door opens or a pour starts; --lift brightens dark night footage for viewing only.
"""
import sys as _s; _s.stdout.reconfigure(encoding="utf-8", errors="replace")
import sys, os, glob, json, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

arg = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
SRC = sys.argv[1]
OUT = arg("--out", "sheets"); os.makedirs(OUT, exist_ok=True)
STEP, T0, T1 = float(arg("--step", 1.0)), float(arg("--from", 0)), float(arg("--to", 0))
COLS, LIFT = int(arg("--cols", 6)), float(arg("--lift", 1.0))
TW, TH = 384, 216
HDR_TM = ("zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:param=0.35:desat=0,"
          "zscale=t=bt709:m=bt709:r=tv,format=yuv420p,")
VID = (".mov", ".mp4", ".mkv", ".m4v", ".avi", ".webm")
files = [SRC] if os.path.isfile(SRC) else sorted(
    (p for p in glob.glob(os.path.join(SRC, "*")) if p.lower().endswith(VID)),
    key=lambda p: (len(os.path.basename(p)), os.path.basename(p).lower()))
try: font = ImageFont.truetype("consola.ttf", 20)
except OSError: font = ImageFont.load_default()

for path in files:
    j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                   "stream=color_transfer:format=duration", "-of", "json", path],
                                  capture_output=True, text=True).stdout)
    hdr = j["streams"][0].get("color_transfer") in ("arib-std-b67", "smpte2084")
    dur = float(j["format"]["duration"]); t1 = min(T1, dur) if T1 else dur
    vf = (HDR_TM if hdr else "") + f"fps=1/{STEP},scale={TW}:{TH}:force_original_aspect_ratio=decrease," \
         f"pad={TW}:{TH}:(ow-iw)/2:(oh-ih)/2,format=rgb24"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(T0), "-t", str(t1 - T0), "-i", path, "-an",
                          "-vf", vf, "-f", "rawvideo", "-"], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, TH, TW, 3)
    if not len(fr): print("no frames:", path); continue
    rows = -(-len(fr) // COLS)
    sheet = Image.new("RGB", (TW * COLS, TH * rows))
    name = os.path.splitext(os.path.basename(path))[0]
    for k, f in enumerate(fr):
        im = Image.fromarray(np.clip(f.astype(np.float32) * LIFT, 0, 255).astype(np.uint8))
        ImageDraw.Draw(im).text((8, 6), f"{name}: {T0 + k * STEP:.2f}s", fill=(255, 230, 0), font=font,
                                stroke_width=2, stroke_fill=(0, 0, 0))
        sheet.paste(im, ((k % COLS) * TW, (k // COLS) * TH))
    out = os.path.join(OUT, f"{name}{'_' + format(T0, 'g') if T0 else ''}.jpg")
    sheet.save(out, quality=80)
    print(f"{out}  ({len(fr)} frames, {dur:.1f} s{', HDR' if hdr else ''})")
