"""Turn a real voice recording (the creator reading the script) into a tight, clean voiceover.

Usage:  python voice_cut.py <recording> <out_dir> --keep 2.32-4.78,5.02-12.28,... [--gap 0.10] [--tempo 1.07]
--keep   source ranges to keep, in order (cut fumbles, retakes, dead air and words that are not in the script; find
         them with transcribe.py word timings or a fine RMS scan around suspicious gaps)
--gap    silence between kept ranges (natural breath: 0.08-0.15 s)
--tempo  speed-up without pitch change (1.0-1.12; 1.05-1.08 makes reels feel snappier without sounding rushed)
Writes <out_dir>/vo.wav (48 kHz, clarity chain: high-pass, mud cut, presence + air boost, compressor, -16 LUFS;
add --denoise only for a noisy room, it dulls the voice) and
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
         + ("afftdn=nf=-30," if "--denoise" in sys.argv else "")          # only for noisy rooms: it dulls the top end
         + "highpass=f=95,"
           "equalizer=f=250:t=q:w=1.2:g=-5,equalizer=f=500:t=q:w=1.5:g=-2,"   # remove boom / mud (phone mics, close mic)
           "equalizer=f=3000:t=q:w=1.0:g=5,equalizer=f=6500:t=q:w=1.5:g=3,"  # presence + clarity
           "highshelf=f=10000:g=3,"                                            # air
           "acompressor=threshold=-20dB:ratio=3:attack=5:release=90:makeup=2,"
           "loudnorm=I=-16:TP=-1.5:LRA=8[vo]")
fc = os.path.join(out, "vo_cut.txt"); open(fc, "w").write(";\n".join(parts + [chain]))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-/filter_complex", fc, "-map", "[vo]", "-ar", "48000",
                os.path.join(out, "vo.wav")], check=True)
json.dump(dict(tempo=tempo, gap=gap, segments=mp), open(os.path.join(out, "vo_map.json"), "w"), indent=1)
print(f"done: {len(keep)} ranges, {t / tempo:.2f}s -> {os.path.join(out, 'vo.wav')}")
