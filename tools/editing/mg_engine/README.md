# MG engine (Remotion): motion graphics over a talking-head raw cut

Renders the WHOLE finished reel in one pass: your raw cut (face + its own audio mix) + an MG panel + pill captions on the
seam + an optional money-notes overlay. 1080×1920, 30 fps, BT.709. A 50 s reel renders in about 1 minute.

Look (the "Free setup" series): MG panel on top (0–960 px), the face slid into the bottom half, the caption pill riding the
line between them; full-screen MG where you want to hide the face (reading glances, cards). Every layout change eases over
0.3 s, so nothing hard-cuts.

## Use it

```
Reel N/edit/mg/            <- copy of tools/editing/mg_engine (keep ONE node_modules: copy once, reuse for every reel)
  npm install              (first time only; the first render downloads Chrome headless once, ~4 min)
  ..\..\..\tools\venv\Scripts\python prep.py --draft "..\..\work\trA\words.json" > captions.txt   # then clean it by hand
  ..\..\..\tools\venv\Scripts\python prep.py --video "..\..\Reel N raw cut.mp4" --captions captions.txt [--voice voice.wav]
  edit src/edl.json        (layout + scenes + every word and time)
  npx remotion still src/index.ts Reel13 out/check.png --frame=300 --scale=0.4      # ~10 s each
  npx remotion render src/index.ts Reel13 "..\..\Reel N MG.mp4" --codec=h264 --crf=16 --color-space=bt709 --concurrency=8
```

Always pass `--color-space=bt709` (otherwise Remotion writes BT.601 full range and skin tones shift on phones).
For checking, one low-res render (`--scale=0.4`, ~50 s for 50 s of video) beats a batch of stills (each still restarts Chrome: 22 stills took ~4 min).

## `captions.txt`

`<onset seconds> <word>` pairs on the raw-cut timeline. `|` after a word ends the phrase (2–4 words), `*` marks a highlight
word (mint when spoken). See `captions.example.txt`.

## `src/edl.json`

| key | meaning |
|---|---|
| `video` | file in `public/` (prep.py copies it there) |
| `faceShift` | px the face slides down in split (640 puts a seated head just under the seam) |
| `series` | top-left chrome label |
| `layout` | `[[seconds, "face" \| "split" \| "full"], ...]` |
| `lists` | named lists for `list` scenes (shared across windows so the list keeps its state) |
| `scenes` | `{ "type", "t0", "t1", ...its own fields, "at": {...times} }`; adjacent scenes crossfade (blur-slide style) |
| `notes` | optional `{ "start", "label", "symbol" }` money notes over the face |

Scene types (all times are raw-cut seconds; put each on the spoken word):

| type | card (video-shotcraft) | fields |
|---|---|---|
| `hook` | blur-slide | `eyebrow price unit hero number sub1 sub2 accent chips[] at.{price strike hero number sub chips}` |
| `list` | beat-step-list-theme-cycle | `list` (name in `lists`: `enter beats[] words[] startIdx themes[{sub pill bg ink font weight ls}]`) |
| `slides` | (custom) | `prompt ready badge deckTitle deckSub chartTitle listTitle bullets[] at.{send deal ready}` |
| `app` | (custom) | `lead[[word,t]] leadAccent title titleMid titleAccent prompt appName totalLabel totalFrom totalTo currency cats[[name,value]] growCat growBy catMax newEntry[3] entries[[name,date,value]] stamp at.{title accent bubble window type add stamp}` |
| `dial` | countdown-arc-scatter | `label labelRight nums[9] (hero = nums[6]) title[] titleEm chipA chipB chipC at.hero` |
| `doc` | document-typewriter-reveal | `title section lines[3] files[≤3] chats[≤5] chatTag tag tagAccent[] at.{write files chats tag}` |
| `table` | (custom) | `title[[word,accent]] free[name,price] pro[name,price,unit] rows[[name,free,pro]] ("y"/"n"/text) highlightRow chips[[laptop\|case,text,t]] chipTag stamp at.{highlight other stamp pulse}` |
| `voice` | voice-waveform-live | `hint keyword label posted note dmName dmText at.{keyword submit note dm}`; bars follow the voice envelope from prep.py |
| `share` | (custom) | `title[[word,accent]] sub people[[name,colour]] heroIdx heroTag send sent at.{hero send sent}` |

Every scene also takes `chrome` (top-right label). `dial`, `list` are full-screen designs; the others follow the layout
(content centre 480 in split, 800 in full, keeping the lower-third caption band free).

Palette = mint `#3DDC97` + ink + white (red only for strikes). Fonts = Inter, Space Grotesk, JetBrains Mono (Google Fonts).

## Credits and licences

- Motion recipes adapted from **video-shotcraft** by Vincent Wei (Apache-2.0, `LICENSE-video-shotcraft.txt`):
  `src/fx/Polish.tsx` and `src/fx/Look.tsx` are copied unchanged; `scenes/Hook` (blur-slide), `ListBeat`
  (beat-step-list-theme-cycle), `Countdown` (countdown-arc-scatter), `ProjectDoc` (document-typewriter-reveal) and
  `VoiceCTA` (voice-waveform-live) are modified versions of its demo scenes (portrait re-layout, new palette, props from
  `edl.json`, real voice envelope).
- Rendering uses [Remotion](https://github.com/remotion-dev/remotion/blob/main/LICENSE.md): free for individuals and
  small teams; companies may need a paid licence.
