"""Montage edit list template (many short clips -> one 9:16 reel, cut to a music drop).

SEG: n=name, c=clip id (any unique part of the file name in the reel folder), a/b=source in/out (s),
     sp=speed, z=(z0,z1) eased zoom, f=(x,y) zoom focus, cx=crop centre for 16:9 clips, grade=GRADE key,
     vol=source audio dB (None = muted), aud=(a,b) other audio range, freeze=(sec, black&white), shake=px, lift
TEXT: (segment, start, end or None or (seg, off), kind hook|punch|cap|small, text[, y])
SFX:  (segment, offset, file, gain dB)
MUSIC_CUES: file, start/end=(seg, off), align=(track time, seg, off) puts a drop on a beat, lin, levels, duck
"""
import os
KIT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
S = os.path.join(KIT, "sfx")
SEG = [
    dict(n="hook", c="0001", a=0.0, b=2.0, sp=0.8, z=(1.04, 1.16), grade="gym", vol=None, freeze=(0.9, True)),
    dict(n="next", c="0002", a=3.0, b=5.0, grade="home", vol=0),
]
TEXT = [("hook", 0.05, None, "hook", "POV: your hook here")]
SFX = []
MUSIC_CUES = []
FLASH = [("hook", 0.0)]
OUT = "Reel.mp4"
