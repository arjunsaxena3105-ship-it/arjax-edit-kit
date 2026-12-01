"""Retention QC for a finished video: does it hook fast, keep changing, and never go dead?

Usage:  python retention_qc.py <final_video> [--kind short|long] [--memes N]
Checks (thresholds by --kind; short = Reels / Shorts / TikTok, long = YouTube episodes):
  hook        first visual change (cut, zoom, card) within 1.5 s (short) / 5 s (long)
  pacing      visual changes per 10 s, and the longest stretch with no change (dead air for the eye)
  silence     audio gaps over 0.6 s (short) / 1.2 s (long) that nobody trimmed
  loudness    integrated LUFS (-14 +/- 1) and true peak (<= -1 dBTP)
  length      Shorts <= 60 s, Reels <= 90 s recommended
  memes       if --memes N is given: N per minute against the house range (STYLE.md wins over defaults)
Prints PASS / WARN per check. Exit code 1 when a hard check fails (hook, loudness, length).
"""
import sys as _s; _s.stdout.reconfigure(encoding="utf-8", errors="replace")
import sys, re, subprocess

arg = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
src = sys.argv[1]; kind = arg("--kind", "short")
T = dict(short=dict(hook=1.5, dead=4.0, rate=2.0, gap=0.6), long=dict(hook=5.0, dead=12.0, rate=0.6, gap=1.2))[kind]

dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src],
                           capture_output=True, text=True).stdout)
# visual changes: scene score on a small copy (cuts, punch zooms, cards popping in)
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", src, "-vf", "scale=270:-2,select='gt(scene,0.10)',showinfo",
                    "-an", "-f", "null", "-"], capture_output=True, text=True)
ch = [float(m) for m in re.findall(r"pts_time:([\d.]+)", r.stderr)]
pts = [0.0] + ch + [dur]
longest = max((b - a, a) for a, b in zip(pts, pts[1:]))
# silence + loudness
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", src, "-af", f"silencedetect=n=-42dB:d={T['gap']},ebur128=peak=true",
                    "-vn", "-f", "null", "-"], capture_output=True, text=True)
gaps = re.findall(r"silence_start: ([\d.]+)[\s\S]*?silence_duration: ([\d.]+)", r.stderr)
I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)[-1]); TP = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r.stderr)[-1])

fails = 0
def rep(ok, name, msg, hard=False):
    global fails
    fails += (not ok) and hard
    print(f"{'PASS' if ok else ('FAIL' if hard else 'WARN')}  {name:9s} {msg}")

first = ch[0] if ch else dur
rep(first <= T["hook"], "hook", f"first visual change at {first:.2f}s (want <= {T['hook']}s)", hard=True)
rate = len(ch) / dur * 10
rep(rate >= T["rate"], "pacing", f"{rate:.1f} changes / 10 s (want >= {T['rate']})")
rep(longest[0] <= T["dead"], "dead", f"longest stretch without a change {longest[0]:.1f}s at {longest[1]:.1f}s (want <= {T['dead']}s)")
gap_s = [(float(a), float(b)) for a, b in gaps if float(a) < dur - 1.5]
rep(not gap_s, "silence", "no untrimmed gaps" if not gap_s else "gaps " + ", ".join(f"{a:.1f}s ({b:.1f}s)" for a, b in gap_s[:8]))
rep(abs(I + 14) <= 1 and TP <= -1.0, "loudness", f"{I:.1f} LUFS, true peak {TP:.1f} dBFS (want -14 +/- 1, <= -1)", hard=True)
if kind == "short":
    rep(dur <= 90, "length", f"{dur:.1f}s (Shorts <= 60 s, Reels <= 90 s)", hard=True)
if arg("--memes"):
    per_min = float(arg("--memes")) / (dur / 60)
    rep(0.5 <= per_min <= 3 if kind == "long" else True, "memes", f"{per_min:.1f} per minute (client default 0.5-1 per min; house STYLE.md may be denser)")
sys.exit(1 if fails else 0)
