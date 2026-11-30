"""Render the episode: python run.py [indices...] [--force] [--list]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from edl import EDL
from engine import render
if "--list" in sys.argv:
    for i, s in enumerate(EDL):
        keys = [k for k in ("fx", "cap", "vec", "pip", "sfx") if s.get(k)]
        print(i, s["t"], s.get("src", ""), s.get("a"), s.get("b"), s.get("file", s.get("text", "")), {k: (s[k] if k == "fx" else len(s[k])) for k in keys}, s.get("z", ""))
    sys.exit()
only = [int(a) for a in sys.argv[1:] if a.isdigit()]
render(EDL, only=only or None, force="--force" in sys.argv, jobs=int(os.environ.get("JOBS", 3)))
