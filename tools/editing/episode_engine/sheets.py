"""Contact sheets of the raw: one frame every STEP s, 6x5 grid per sheet, timestamp burned in."""
import os, sys, subprocess
from PIL import Image, ImageDraw, ImageFont
from engine import SRC as _SRC
SRC = _SRC["A"]
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "work", "sheets")
STEP = float(sys.argv[1]) if len(sys.argv) > 1 else 15; DUR = 4835.9; T0 = float(sys.argv[2]) if len(sys.argv) > 2 else 0; T1 = float(sys.argv[3]) if len(sys.argv) > 3 else DUR
fnt = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 26)
ts = []; t = T0
while t < T1: ts.append(t); t += STEP
TW, TH, C, R = 320, 180, 6, 5
for s in range(0, len(ts), C * R):
    chunk = ts[s:s + C * R]; S = Image.new("RGB", (C * TW, R * TH)); d = ImageDraw.Draw(S)
    for k, t in enumerate(chunk):
        p = os.path.join(OUT, "_f.jpg")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", SRC, "-frames:v", "1", "-vf", f"scale={TW}:{TH}", p], check=True)
        x, y = (k % C) * TW, (k // C) * TH; S.paste(Image.open(p), (x, y))
        lab = f"{int(t//60)}:{t%60:04.1f}"; d.rectangle([x, y, x + 110, y + 32], fill=(0, 0, 0)); d.text((x + 4, y + 1), lab, font=fnt, fill=(255, 255, 0))
    name = os.path.join(OUT, f"sheet_{STEP:g}_{int(chunk[0]):05d}.jpg"); S.save(name, quality=80); print(name, flush=True)
