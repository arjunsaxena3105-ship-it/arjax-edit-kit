"""Report which media files the episode engine expects and which are missing.

usage: tools\\venv\\Scripts\\python scripts\\check_assets.py [episode_edit_folder]

Reads the asset tables straight out of the engine source (MW, VECF, TRANS in engine.py; SFX, VSFX_F, MK in
audio.py; MUSIC in edl.py) without running them, then checks the files under sfx/, indian memes/ and VEC ASSETS/.
Missing files are fine as long as your edit list never uses them; rename the table entries to your own files.
"""
import ast, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENG = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "tools", "editing", "episode_engine")
SFX, MEMES, VEC = (os.path.join(ROOT, d) for d in ("sfx", "indian memes", "VEC ASSETS"))


def tables(path, names):
    out = {}
    if not os.path.exists(path):
        return out
    tree = ast.parse(open(path, encoding="utf-8").read())
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            n = node.targets[0].id
            if n in names:
                try:
                    out[n] = ast.literal_eval(node.value)
                except Exception:
                    pass
    return out


eng = tables(os.path.join(ENG, "engine.py"), {"MW", "VECF", "TRANS"})
aud = tables(os.path.join(ENG, "audio.py"), {"SFX", "VSFX_F", "MK"})
edl = tables(os.path.join(ENG, "edl.py"), {"MUSIC"})

checks = []  # (group, key, path)
checks += [("meme clips  -> indian memes/", k, os.path.join(MEMES, k)) for k in eng.get("MW", {})]
checks += [("SFX pack    -> sfx/", k, os.path.join(SFX, v + ".mp3")) for k, v in aud.get("SFX", {}).items()]
checks += [("Mixkit SFX  -> sfx/<category>/", k, os.path.join(SFX, v)) for k, v in aud.get("MK", {}).items()]
checks += [("VEC overlays-> VEC ASSETS/", k, os.path.join(VEC, v[0])) for k, v in eng.get("VECF", {}).items()]
checks += [("transitions -> VEC ASSETS/", k, os.path.join(VEC, v[0])) for k, v in eng.get("TRANS", {}).items()]
checks += [("UI sounds   -> VEC ASSETS/sound effect/", k, os.path.join(VEC, "sound effect", v)) for k, v in aud.get("VSFX_F", {}).items()]
checks += [("music beds  -> VEC ASSETS/Music/", m[2][:40], os.path.join(VEC, "Music", m[2])) for m in edl.get("MUSIC", [])]
checks += [("logo        -> VEC ASSETS/Flags/", "wwm logo.png", os.path.join(VEC, "Flags", "wwm logo.png"))]

groups = {}
for g, k, p in checks:
    groups.setdefault(g, [0, 0, []])
    ok = os.path.exists(p)
    groups[g][0 if ok else 1] += 1
    if not ok:
        groups[g][2].append(os.path.relpath(p, ROOT))

print(f"engine: {os.path.relpath(ENG, ROOT)}\n")
for g, (ok, miss, lst) in groups.items():
    print(f"{g:42s} {ok:3d} found  {miss:3d} missing")
    for p in lst[:8]:
        print("      missing:", p)
    if len(lst) > 8:
        print(f"      ... and {len(lst) - 8} more")
total_miss = sum(v[1] for v in groups.values())
print("\nAll assets present." if not total_miss else
      f"\n{total_miss} files missing. That is normal on a fresh clone: add your own files (see docs/ASSETS.md) "
      "or point the engine tables at the files you have.")
