"""Contact sheet per Short: 18 frames (dense at the start, where the hook lives)."""
import os, sys, glob, subprocess
from PIL import Image, ImageDraw
for f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "WWM_EP3_SHORT_*.mp4"))):
    if len(sys.argv) > 1 and not any(a in f for a in sys.argv[1:]): continue
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
    ts = [0.1, 0.8, 1.6, 2.6] + [3.5 + i * (d - 6.0) / 13 for i in range(14)]
    S = Image.new("RGB", (9 * 216, 2 * 384))
    for k, t in enumerate(ts):
        p = os.path.join("qc", "x.jpg")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", f, "-frames:v", "1", "-vf", "scale=216:-2", p], check=True)
        S.paste(Image.open(p), ((k % 9) * 216, (k // 9) * 384)); ImageDraw.Draw(S).text(((k % 9) * 216 + 4, (k // 9) * 384 + 4), f"{t:.1f}", fill=(255, 0, 255))
    out = os.path.join("qc", os.path.basename(f)[14:-4] + ".jpg"); S.save(out); print(out, round(d, 1))
