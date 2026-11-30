"""Concat rendered segments + master mix -> Ep 3/WWM_EP3_v1.mp4"""
import os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); EP = os.path.dirname(ROOT)
seg = os.path.join(ROOT, "segments"); vid = os.path.join(ROOT, "video_only.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(seg, "concat.txt"), "-c", "copy", vid], check=True)
out = os.path.join(EP, "WWM_EP3_v1.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", os.path.join(ROOT, "audio", "mix_master.wav"), "-map", "0:v", "-map", "1:a",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-shortest", "-movflags", "+faststart", out], check=True)
print("wrote", out)
