# QC checklist (run before every handoff)

Claude runs this against every episode and Short before calling it done. Each point comes from a real revision note.

1. **Caption sync.** No caption may appear before the voice. Time each from word-level timings (`capcheck.py`
   prints the words around every caption into `work/capcheck.txt`). Whisper phrase starts can run up to ~4 s
   early; snap starts to the voice onset.
2. **Steady text.** A caption that spans a jump cut carries on across the pieces without re-animating (otherwise it
   "jumps up/down, back/forth").
3. **Complete B&W.** A B&W/zoom beat lasts until the spoken line ends; no part of the line stays in colour.
4. **No cut-off dialogue at block edges.** When speech runs past the snap cap, end the block on a word boundary by hand.
5. **Memes after the full line.** Never cut into the end of a sentence.
6. **Overlays hold their full duration.** Silence trimming must not cut a graphic short; add `keep=[...]` around
   image overlays.
7. **No circle highlights.** Punch zooms on UI instead.
8. **Story context.** Show how a situation started before its payoff; don't over-cut entrances and rescues.
9. **Captions match the actual words.** Whisper mishears Hinglish ("bhai bhai" → "boy boy"); check by ear. No
   emoji or █ in captions; use `#` for censored letters.
10. **Recurring elements present:** drum hit on every chapter card, logo pop + anime wow in the intro, WOAH
    counter, text + SFX on named moves and bosses, text on every teaser beat, B&W + zoom + SFX on every punchline.
11. **Before delivery:**
    - grab frames at every edited spot (`sheets.py` / QC contact sheets) and look at them
    - scan for black stretches; cover game loading / cutscene blacks with the VEC loading graphic
    - confirm every bleep lands on its word (check against voice activity)
    - check that audio and video lengths match
12. **Shorts:** under 60 s, hook first, headline from frame 1, story in order, payoff replay, end card, upload report.
13. **Retention QC** (`tools/bin/retention_qc.py <final> --kind short|long`): hook within 1.5 s (short) / 5 s (long),
    no dead stretch over 4 s (short) / 12 s (long) without a cut, zoom or card, no untrimmed silences,
    -14 LUFS and true peak <= -1 dBFS, Reels <= 90 s / Shorts <= 60 s. Fix FAILs; explain WARNs in the handoff.
14. **Format focus delivered:** tutorials have callouts on what to look at; comparisons show both sides with labels;
    challenges make the stakes felt; funny clips land the beat on the frame.
15. **Rights and safety:** every music / SFX source is licensed (list them); 18+ visuals blurred or cut; swear words
    bleeped if the brief asks; game publisher rules respected.
