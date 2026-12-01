"""Example: shared settings for gameplay Shorts with the reels engine (16:9 game footage -> 9:16).
Copy this folder + ../render.py into `Episode N/shorts/edit/`, point SRC / WORDS at your episode, write one edl per Short.
Render: python render.py --edl edl_lvl   (FIT = True shows the whole frame on a blurred fill; default is a centre crop)."""
import os
EDIT = os.path.dirname(os.path.abspath(__file__))
SHORTS = os.path.dirname(EDIT); EP = os.path.dirname(SHORTS); MEMES = os.path.dirname(EP)
SX = os.path.join(MEMES, "sfx"); VS = os.path.join(MEMES, "VEC ASSETS", "sound effect")
SRC = os.path.join(EP, "episode 4 raw clip.mov")
WORDS = os.path.join(EP, "work", "trA", "words.json")
CROP = "608:1080:656:0"          # centre 9:16 slice of the 1920x1080 gameplay
FOCUS = (0.5, 0.45)
ACCENT = (242, 107, 29)
AUTO_WB = False                  # game footage: keep the game's own colour
KEY = None
DENOISE = "hqdn3d=1:1:2:2"
LOOK = "eq=contrast=1.06:saturation=1.06,cas=0.5"
CAP_Y = 1380
END_HOLD = 2.8
TOP_BAR = True
BLEEPS = []
MUSIC = None
GAME = "EP 4 • WHERE WINDS MEET"

def endcard():
    return dict(kind="cta", t0=("end", 0.0), t1=("end", 9.0), y=600, stages=[0.1, 0.3, 0.55, 0.9, 1.1],
                top="FULL EPISODE", word="EP 4", line="on the channel \U0001F446",
                rows=["Where Winds Meet • Hinglish", "subscribe for EP 5 \U0001F514"])
def sfx(name): return os.path.join(SX, name)
