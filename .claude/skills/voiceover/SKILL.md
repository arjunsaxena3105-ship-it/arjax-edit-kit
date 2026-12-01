---
name: voiceover
description: Generate voiceovers with real emotion, in the creator's own cloned voice or a stock voice, locally on the GPU (Chatterbox, MIT) - Hindi / Hinglish, English and 20+ more languages, per-line emotion intensity, automatic best-take picking, captions timing file. Use when someone wants narration, an AI voice, "use my voice", a voiceover with emotion / hype / drama, a dub, or a reel or Short explained in voice without recording.
---

# Voiceover (cloned or stock voice, with emotion)

## 0. Consent first

Clone only a voice whose owner asked for it (normally the creator themself). Never clone a client's, friend's or
public figure's voice without their explicit OK. Content that uses a realistic AI voice gets the platform's AI label
(Instagram "AI label", YouTube "altered or synthetic content") when it is posted.

## 1. Setup (once, ~6 GB)

Ask before downloading. Then run `powershell -ExecutionPolicy Bypass -File tools\setup_voice.ps1`: it makes
`tools\voice-venv` (Python 3.11) with PyTorch CUDA 12.8 (works on RTX 20-50 series) and `chatterbox-tts`;
the model weights (~3 GB) download from huggingface.co/ResembleAI/chatterbox on first use.

## 2. Voice sample

8-15 s of the speaker ALONE, natural speech at the energy you want (a hype take gives a hype clone). Cut it from
any clean recording, e.g.
`ffmpeg -ss 9.2 -t 12 -i raw.mov -vn -ac 1 -ar 24000 -af "highpass=f=80,afftdn=nf=-30,loudnorm=I=-20:TP=-2" voice\me.wav`.
If the recording has music or game audio, run `tools/bin/separate_voice.py` first and cut from `voice48k.wav`.
Keep samples in `voice/` (git-ignored).

## 3. Script

One line per take, `emotion | lang | text`, in a `.txt` file:

```
1.0 | hi | भाई, अस्सी मिनट की गेमिंग रिकॉर्डिंग, और मैंने एक भी सेकंड खुद नहीं देखा।
0.7 | hi | क्लॉड कोड ने पूरी वीडियो सुनी, और सबसे पागल मोमेंट्स खुद ढूंढ निकाले।
pause 0.3
0.8 | en | Comment KIT and I'll send it to your DMs.
```

- **Emotion** (exaggeration): 0.3 calm, 0.6 lively, 0.8-1.0 hype / shocked / emotional, 1.2 over the top. Vary it
  line by line like a real speaker: the hook and the payoff high, explanations medium. Flat 0.5 everywhere is
  what makes AI voices sound dead.
- **Hinglish:** write it in Devanagari with `hi` (English words transliterated: क्लॉड कोड, रिव्यू, डीएम); pure
  English lines use `en`. Spell acronyms with dots in English ("A.I.").
- Short lines (one breath, 4-12 words) sound more natural than long ones.

## 4. Generate

```
tools\voice-venv\Scripts\python tools\bin\voice.py --ref voice\me.wav --script vo.txt --out work\vo --takes 3
```

Each line is generated `--takes` times; the most expressive take (pitch + loudness movement) that is not
garbled is kept. Output: `work/vo/vo.wav` (-16 LUFS, light EQ), `line_XX.wav`, and `vo.json` with every line's
start / end in `vo.wav`.

## 5. Check (mandatory)

1. Pick takes by listening back: `tools\venv\Scripts\python tools\bin\voice_pick.py vo.txt work\vo` transcribes every
   take (with the script as Whisper's spelling hint), keeps the most expressive take whose words match and whose length
   is sane (garbled tails get rejected), and rebuilds `vo.wav` / `vo.json`. For any FLAGGED line run
   `voice.py ... --only N --takes 4` and pick again, or rephrase the line.
2. Tell the user it is a clone and that you checked words, not how close the voice sounds; they judge the likeness.

## 6. Use it in an edit

- Reels engine: build a b-roll track whose audio is the VO (`ffmpeg ... amix` with game audio at about -20 dB),
  set it as `SRC`, and time captions from `vo.json` with timed `CAPS` entries `(start, end, "text")`.
- Episodes: drop `line_XX.wav` files in as narration cards; duck music under them.

## 7. The creator's own recording (best option when they can record)

A real read beats any clone. When the creator records the script (phone voice memo is fine):
1. Transcribe with word timings twice: `--lang hi` with the script as prompt (to match lines) and Roman Hinglish
   for captions. Whisper may skip or translate a stretch of mixed speech: re-transcribe that range on its own.
2. Line up every script line with the recording. Cut: leading / trailing silence, dead air over ~0.4 s,
   repeated words and false starts (e.g. "and... aur uske" -> keep one), anything said by mistake that is not in
   the script. Keep natural additions that improve it (e.g. "aur main ye tumhe bhej dunga" in a CTA) and put them
   in the captions too. Find exact edges with an RMS scan (50 ms windows) around each suspect gap.
3. `tools\venv\Scripts\python tools\bin\voice_cut.py rec.wav work\vo --keep a-b,c-d,... --gap 0.12 --tempo 1.07`
   (cleans, levels to -16 LUFS, speeds up without pitch change, writes `vo_map.json`).
4. Transcribe `vo.wav` back to confirm nothing was clipped, then map caption times from the recording with
   `vo_map.json` (out = out_a + (t - src_a) / tempo) so captions sit exactly on the words.
5. Clarity, not cleaning: phone / close-mic recordings are bottom-heavy. `voice_cut.py` cuts mud (250 / 500 Hz), lifts
   presence (3 kHz) and air (6.5 / 10 kHz) and skips denoise unless the room is noisy (`--denoise` dulls the voice).
   In the reels engine set `VOICE_FX = "highpass=f=60,"` so the VO is not processed a second time, and keep game
   audio under the VO low-passed (~900 Hz) at about -24 dB so the voice is the only bright thing in the mix.
No AI label is needed for the creator's real voice.
