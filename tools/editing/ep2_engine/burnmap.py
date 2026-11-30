"""Map every caption/overlay burned into WWM_EP2_v2.mp4 -> burn_v2.json [(t0, t1, x, y, w, h)] in v2 time, 1920x1080 coords."""
import os, sys, json
EDIT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "project", "ep2_edit")
os.environ["EP2VER"] = "v2"; sys.path.insert(0, EDIT); os.chdir(EDIT)
import render
from PIL import Image
tl = json.load(open("timeline_v2.json")); out = []
for s, row in zip(render.EDL, tl):
    if row["i"] < 13: continue
    st = row["start"]; D = row["frames"] / 60
    for (t0, dur, txt, style) in s.get("cap", []):
        p, x, y, (iw, ih), anim = render.text_png(txt, style)
        if style == "tag" and txt.startswith(">>"): continue
        y0 = y - 45 if anim == "slam" else y
        out.append((st + t0, st + min(t0 + dur, D) + 0.05, x, y0, iw, ih + 50, txt, style))
    for (t0, dur, nm) in s.get("ov", []):
        fn, ox, oy = render.OVL[nm]; iw, ih = Image.open(os.path.join(render.GFX, fn)).size
        x = (1920 - iw) // 2 if ox is None else ox; y = oy if oy >= 0 else 18
        out.append((st + t0, st + min(t0 + dur, D) + 0.05, x, y, iw, ih, '', 'ov'))
    if s.get("timer") is not None:
        out.append((st, st + D, 1380, 140, 520, 80, '', 'timer'))
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "burn_v2.json"), "w"))
print(len(out), "burned overlays mapped")
