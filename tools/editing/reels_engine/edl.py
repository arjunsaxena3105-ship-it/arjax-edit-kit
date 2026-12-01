"""Edit list template: talking-head reel (1080x1920). Copy reels_engine/ into `Reel N/edit/` and fill this in.

All times are SOURCE seconds in the raw recording unless written ("end", x) = x s into the end card.
The engine maps source times onto the cut timeline, so trimming a range never breaks the anchors.
Run:  ..\\..\\tools\\venv\\Scripts\\python render.py            (full render, ~20 s for a 45 s reel)
      ... render.py --plan                                    (prints the length)
      ... render.py --skip-shots                              (text / SFX / music changes only)
      ... render.py --stills 1.0,9.5,20                       (QC frames at OUTPUT times -> work/edl/still_*.jpg)
"""
import os
REEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))      # Reel N/
KIT = os.path.dirname(REEL)
SX = os.path.join(KIT, "sfx")
VEC = os.path.join(KIT, "VEC ASSETS")

SRC = os.path.join(REEL, "raw clip.mov")
WORDS = os.path.join(REEL, "work", "words.json")          # tools/bin/transcribe.py output
OUT = os.path.join(REEL, "Reel.mp4")
CROP = "1080:1920:0:0"            # region of the source that holds the 9:16 picture (w:h:x:y); find it with cropdetect
FOCUS = (0.5, 0.30)               # zoom focus point (0-1); face usually sits in the upper third
ACCENT = (242, 107, 29)           # active-word box / brand colour
# Grade: AUTO_WB balances each shot from the face colour (great under RGB / mixed light), KEY lifts the face
# through a soft oval mask (virtual key light), LOOK is the creative grade. Per shot: wb="..." overrides, box=, wbs=.
AUTO_WB = True
WB_STRENGTH = 0.45                # pull skin toward neutral, not all the way (natural)
KEY = "curves=all='0/0 0.3/0.36 0.6/0.66 1/1'"     # soft face lift
DENOISE = "hqdn3d=2.5:2.5:5:5"
# Natural default. Creators usually want "a good camera", not a filter: no vibrance, saturation ~1.0, light sharpening.
LOOK = ("curves=all='0/0.01 0.5/0.515 1/0.995',eq=saturation=0.97:contrast=1.02,cas=0.45,vignette=angle=PI/7")
# Punchy alternative (only if asked): vibrance=intensity=0.4,eq=saturation=1.12:contrast=1.04,cas=0.85

RANGES = [(0.0, 10.0)]            # kept source ranges, dead air trimmed between them
END_HOLD = 3.5                    # seconds of end card (frozen last frame, blurred) for the CTA; 0 = none

# Shots: jump-zoom cuts inside RANGES (must tile them exactly). z=(start, end) eased zoom, shake=px decaying.
# Layouts: split=True (cards on a dark panel above, face below SPLIT_Y), pip=True (full-frame cards, face bubble
# bottom-right, see PIP in render.py). Captions follow: SPLIT_CAP_Y / PIP_CAP_Y.
SHOTS = [
    dict(a=0.0, b=4.0, z=(1.00, 1.08)),
    dict(a=4.0, b=10.0, z=(1.18, 1.22), shake=0),
]

BLEEPS = []                       # [(src_start, src_end)] swear words: voice muted + 1 kHz tone

# Captions: (first word index, last word index, text) from words.json. *word* = keyword colour.
# Shown word by word with the active word on an ACCENT box. Use '#' for censored letters.
CAPS = [
    # (0, 2, "bhai agar tum"),
]
CAP_Y = 1330

# Popup cards. kinds: title, pill, repo, terminal, folder, progress, chips, badge2, emoji, image, cta
# (see render.py draw_card for each kind's fields). y = top edge on the 1080x1920 frame.
CARDS = [
    # dict(kind="title", t0=0.0, t1=4.0, y=150, lines=["small line", "BIG LINE \U0001F480"]),
    # dict(kind="image", t0=9.4, t1=12.2, y=700, path="shots/page.png", width=940),
    # dict(kind="cta", t0=("end", 0.0), t1=("end", 9.0), y=560, stages=[0.15, 0.4, 0.7, 1.1, 1.35],
    #      word="KIT", line="and I'll send it to ur DM \U0001F4E9", rows=["⭐ star the repo"]),
]
FLASH = [0.0]                     # white flash frames (src time or ("end", x))
TOP_BAR = True                    # thin progress bar along the top edge

# SFX: (time, file, gain dB, max duration or None)
SFX = [
    # (0.0, os.path.join(SX, "whoosh.mp3"), -10, None),
]

MUSIC = None   # dict(file=..., offset=0.0, under=0.13, end=0.42, fout=1.0); parts=[(a, b), ...] stitches ranges
# To borrow a reference reel's bed: tools/bin/separate_voice.py ref.mp4 reference/stems -> reference/stems/game48k.wav
