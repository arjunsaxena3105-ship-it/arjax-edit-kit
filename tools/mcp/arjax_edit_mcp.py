"""ARJAX Edit MCP: lets Claude (Desktop, Code, or any MCP app) edit talking-head videos with the kit's engine.

Tools: video_info, cut_pauses, add_captions, export_reel. Each one writes a NEW file next to the input
(<name>_cut.mp4, <name>_captions.mp4, <name>_reel.mp4) and never touches the original.

Run:      python arjax_edit_mcp.py                      (stdio; the MCP app starts it for you)
Connect:  claude mcp add arjax-edit -- <venv>\\Scripts\\python.exe <kit>\\tools\\mcp\\arjax_edit_mcp.py
Needs:    ffmpeg on PATH, `pip install mcp faster-whisper`, the Whisper model from setup.ps1 (captions only).
"""
import json, os, re, subprocess, sys
from mcp.server.mcpserver import MCPServer

BIN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bin")
HDR_TM = ("zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:param=0.35:desat=0,"
          "zscale=t=bt709:m=bt709:r=tv,format=yuv420p")
mcp = MCPServer("arjax-edit", instructions="Edit talking-head videos: cut pauses, burn captions, export a 9:16 reel. "
                "Pass absolute file paths. Each tool returns the path of the new file it made.")


def _run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if p.returncode:
        raise RuntimeError(p.stderr[-1500:])
    return p


def _probe(path):
    j = json.loads(_run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                         "stream=width,height,r_frame_rate,color_transfer:stream_side_data=rotation:format=duration",
                         "-of", "json", path]).stdout)
    s = j["streams"][0]
    rot = next((int(d["rotation"]) for d in s.get("side_data_list", []) if "rotation" in d), 0)
    w, h = (s["height"], s["width"]) if abs(rot) == 90 else (s["width"], s["height"])   # phone clips stored sideways
    return dict(duration=round(float(j["format"]["duration"]), 2), width=w, height=h,
                fps=round(eval(s["r_frame_rate"]), 2), hdr=s.get("color_transfer") in ("arib-std-b67", "smpte2084"))


def _out(path, tag):
    base, _ = os.path.splitext(os.path.abspath(path))
    return f"{base}_{tag}.mp4"


def _encode(src, dst, vf=None, af=None, extra=None, script=None):
    cmd = ["ffmpeg", "-y", "-hide_banner", "-i", src]
    cmd += ["-/filter_complex", script] if script else []        # ffmpeg 7+: option value read from a file
    cmd += ["-vf", vf] if vf else []
    cmd += ["-af", af] if af else []
    tail = ["-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", dst]
    gpu = ["-c:v", "h264_nvenc", "-preset", "p5", "-rc", "vbr", "-cq", "18", "-b:v", "0"]
    cpu = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18"]
    try:
        _run(cmd + (extra or []) + gpu + tail)
    except RuntimeError:                                   # no NVIDIA GPU: fall back to the CPU encoder
        _run(cmd + (extra or []) + cpu + tail)
    return dst


@mcp.tool()
def video_info(video_path: str) -> dict:
    """Duration (s), size, fps and HDR flag of a video."""
    return _probe(video_path)


@mcp.tool()
def cut_pauses(video_path: str, min_pause: float = 0.45, noise_db: float = -35.0) -> dict:
    """Remove pauses longer than min_pause seconds from a talking-head video. Keeps 0.1 s of air around every
    word so nothing is clipped mid-syllable. Returns the new file and how much time was removed."""
    info = _probe(video_path)
    log = _run(["ffmpeg", "-hide_banner", "-i", video_path, "-af",
                f"silencedetect=noise={noise_db}dB:d={min_pause}", "-f", "null", "-"]).stderr
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)] + [info["duration"]]
    keep, t = [], 0.0
    for a, b in zip(starts, ends):                         # speech = everything between silences, padded 0.1 s
        if a - t > 0.05:
            keep.append((max(0.0, t - 0.1 if t else 0.0), min(info["duration"], a + 0.1)))
        t = b
    if info["duration"] - t > 0.05:
        keep.append((max(0.0, t - 0.1), info["duration"]))
    if not keep:
        return {"output": None, "note": "no speech found; try a lower noise_db like -45"}
    vf0 = HDR_TM + "," if info["hdr"] else ""
    parts = [f"[0:v]trim={a:.3f}:{b:.3f},setpts=PTS-STARTPTS[v{i}];[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,"
             f"afade=t=in:d=0.01,afade=t=out:st={b - a - 0.015:.3f}:d=0.015[a{i}]" for i, (a, b) in enumerate(keep)]
    joined = "".join(f"[v{i}][a{i}]" for i in range(len(keep)))
    script = _out(video_path, "cut") + ".filter.txt"
    open(script, "w").write(";\n".join(parts) + f";\n{joined}concat=n={len(keep)}:v=1:a=1[vc][ac];[vc]{vf0}null[vo]")
    dst = _encode(video_path, _out(video_path, "cut"), script=script, extra=["-map", "[vo]", "-map", "[ac]"])
    os.remove(script)
    new = _probe(dst)["duration"]
    return {"output": dst, "before_s": info["duration"], "after_s": new, "removed_s": round(info["duration"] - new, 2),
            "pieces_kept": len(keep)}


@mcp.tool()
def add_captions(video_path: str, words_per_caption: int = 3, roman_hinglish: bool = True) -> dict:
    """Transcribe the video with Whisper (Hindi/Hinglish written in Roman letters by default) and burn in
    short pill-style captions (2-3 words, dark box, lower third inside the Reels safe zone)."""
    work = _out(video_path, "captions")[:-4] + "_work"
    _run([sys.executable, os.path.join(BIN, "transcribe.py"), video_path, work] + (["--roman"] if roman_hinglish else []))
    words = json.load(open(os.path.join(work, "words.json"), encoding="utf-8"))
    groups, cur = [], []
    for w in words:                                        # new caption every N words or at a 0.35 s gap
        if cur and (len(cur) >= words_per_caption or w[0] - cur[-1][1] > 0.35):
            groups.append(cur); cur = []
        cur.append(w)
    groups += [cur] if cur else []
    info = _probe(video_path)
    ts = lambda t: "%d:%02d:%05.2f" % (t // 3600, t % 3600 // 60, t % 60)
    size, margin = round(info["height"] * 0.036), round(info["height"] * 0.27)
    ass = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {info['width']}", f"PlayResY: {info['height']}", "",
           "[V4+ Styles]", "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, "
           "BorderStyle, Outline, Shadow, Alignment, MarginV",
           f"Style: Pill,Arial,{size},&H00FFFFFF,&H40101010,&H40101010,1,3,{round(size * 0.35)},0,2,{margin}", "",
           "[Events]", "Format: Layer, Start, End, Style, Text"]
    for g in groups:
        ass.append(f"Dialogue: 0,{ts(g[0][0])},{ts(g[-1][1] + 0.05)},Pill," + " ".join(w[2] for w in g).strip())
    open(os.path.join(work, "captions.ass"), "w", encoding="utf-8").write("\n".join(ass))
    vf = (HDR_TM + "," if info["hdr"] else "") + "subtitles=captions.ass"
    cwd = os.getcwd(); os.chdir(work)                      # relative .ass path: no Windows drive-letter escaping
    try:
        dst = _encode(video_path, _out(video_path, "captions"), vf=vf)
    finally:
        os.chdir(cwd)
    return {"output": dst, "captions": len(groups), "words": len(words), "transcript": os.path.join(work, "transcript.txt")}


@mcp.tool()
def export_reel(video_path: str) -> dict:
    """Export a 1080x1920 (9:16) 30 fps reel: centre crop if needed, loudness at -14 LUFS for Instagram."""
    info = _probe(video_path)
    vf = (HDR_TM + "," if info["hdr"] else "") + "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30"
    dst = _encode(video_path, _out(video_path, "reel"), vf=vf, af="loudnorm=I=-14:TP=-1.5:LRA=9")
    return {"output": dst, **{k: v for k, v in _probe(dst).items() if k != "hdr"}}


if __name__ == "__main__":
    mcp.run()
