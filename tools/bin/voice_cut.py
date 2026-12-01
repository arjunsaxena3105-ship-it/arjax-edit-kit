"""Turn a real voice recording (the creator reading the script) into a tight, clean voiceover.

Usage:  python voice_cut.py <recording> <out_dir> --keep 2.32-4.78,5.02-12.28,... [--gap 0.10] [--tempo 1.07]
--keep   source ranges to keep, in order (cut fumbles, retakes, dead air and words that are not in the script; find
         them with transcribe.py word timings or a fine RMS scan around suspicious gaps)
--gap    silence between kept ranges (natural breath: 0.08-0.15 s)
--tempo  speed-up without pitch change (1.0-1.12; 1.05-1.08 makes reels feel snappier without sounding rushed)
Writes <out_dir>/vo.wav (48 kHz, cleaned: high-pass, denoise, presence EQ, de-harsh, compressor, -16 LUFS) and
<out_dir>/vo_map.json: [{"src_a", "src_b", "out_a", "out_b"}] so any source time maps to the voiceover timeline
(map(t) = out_a + (t - src_a) / tempo). Use it to time captions (from the recording's word timings) and cuts.
"""
import sys as _s; _s.stdout.reconfigure(encoding="utf-8", errors="replace")
import os, sys, json, subprocess

arg = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
keep = [tuple(float(v) for v in r.split("-")) for r in arg("--keep").split(",")]
gap = float(arg("--gap", 0.10)); tempo = float(arg("--tempo", 1.0))

parts, mp, t = [], [], 0.0
for i, (a, b) in enumerate(keep):
    d = b - a
    parts.append(f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={d - 0.02:.3f}:d=0.02[p{i}]")
    mp.append(dict(src_a=a, src_b=b, out_a=round(t / tempo, 4), out_b=round((t + d) / tempo, 4)))
    t += d
    if i < len(keep) - 1:
        parts.append(f"anullsrc=r=48000:cl=mono,atrim=0:{gap:.3f}[g{i}]"); t += gap
labels = "".join(f"[p{i}]" + (f"[g{i}]" if i < len(keep) - 1 else "") for i in range(len(keep)))
n = len(keep) * 2 - 1
chain = (f"{labels}concat=n={n}:v=0:a=1,aformat=sample_rates=48000:channel_layouts=mono,"
         + (f"atempo={tempo}," if abs(tempo - 1) > 1e-3 else "")
         + "highpass=f=80,afftdn=nf=-30,equalizer=f=200:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1.2:g=2.5,"
           "equalizer=f=7500:t=q:w=1.5:g=-2,acompressor=threshold=-22dB:ratio=3:attack=6:release=100:makeup=2,"
           "loudnorm=I=-16:TP=-1.5:LRA=8[vo]")
fc = os.path.join(out, "vo_cut.txt"); open(fc, "w").write(";\n".join(parts + [chain]))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-/filter_complex", fc, "-map", "[vo]", "-ar", "48000",
                os.path.join(out, "vo.wav")], check=True)
json.dump(dict(tempo=tempo, gap=gap, segments=mp), open(os.path.join(out, "vo_map.json"), "w"), indent=1)
print(f"done: {len(keep)} ranges, {t / tempo:.2f}s -> {os.path.join(out, 'vo.wav')}")
