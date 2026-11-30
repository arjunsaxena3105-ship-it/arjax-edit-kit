"""Download the Mixkit sound effects listed in sfx/LIBRARY.md into sfx/<category>/ (about 30 MB).

usage: tools\\venv\\Scripts\\python scripts\\fetch_mixkit_sfx.py

Mixkit (mixkit.co) sound effects are free for personal and commercial video under the Mixkit Sound Effects
Free License, with no attribution needed. The licence does not allow re-sharing the raw files as a pack,
which is why this repo ships the list and not the files: each user downloads them from Mixkit directly.
"""
import os, re, sys, time, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SFX = os.path.join(ROOT, "sfx")
URL = "https://assets.mixkit.co/active_storage/sfx/{id}/{id}-preview.mp3"

entries = re.findall(r"`([\w/]+_mk(\d+)\.mp3)`", open(os.path.join(SFX, "LIBRARY.md"), encoding="utf-8").read())
got = skip = fail = 0
for rel, mid in entries:
    dst = os.path.join(SFX, *rel.split("/"))
    if os.path.exists(dst) and os.path.getsize(dst) > 1000:
        skip += 1; continue
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    try:
        req = urllib.request.Request(URL.format(id=mid), headers={"User-Agent": "edit-kit-sfx-fetch"})
        with urllib.request.urlopen(req, timeout=30) as r, open(dst, "wb") as f:
            f.write(r.read())
        got += 1; print("ok  ", rel)
        time.sleep(0.2)
    except Exception as e:
        fail += 1; print("FAIL", rel, e, file=sys.stderr)
print(f"\n{got} downloaded, {skip} already present, {fail} failed (of {len(entries)})")
