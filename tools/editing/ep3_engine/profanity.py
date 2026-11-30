"""Scan words.json of both sources for profanity (English + Hindi, Latin and Devanagari spellings).
Prints candidates with context; writes work/bleeps_auto.json {src: [[t0, t1, word], ...]}."""
import os, re, json, sys
sys.stdout.reconfigure(encoding="utf-8")
EP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAT = [r"f+u+c+k", r"\bfck", r"\bfuk", r"motherf", r"\bshit", r"bitch", r"\bass(hole)?\b", r"\bdick",
       r"g[a]+a*n+d", r"\bgand", r"gaand", r"l[ao]+u?d[ae]", r"lawd[ae]", r"lavd[ae]", r"l[ao]+de\b", r"\blun?d\b", r"lund",
       r"chut", r"chod", r"bhosd", r"bsdk", r"\bbc\b", r"\bmc\b", r"madar", r"behen?ch", r"\bpench", r"bhench", r"randi", r"jhaat", r"harami", r"kamina",
       # Devanagari
       r"गां?ड", r"गाँड", r"लौ?ड़", r"लौड", r"लोड़", r"लोडे", r"लवड़", r"लंड", r"लुंड", r"चूत", r"चुत", r"चोद", r"भोस", r"मादर", r"बहन\s*च", r"बेहेन?च", r"भेन?च",
       r"पेन्?च", r"रंडी", r"झाट", r"फ़क", r"फक", r"फ़‍क", r"मार\s*लें?गे", r"मार\s*लूं?गा", r"हरामी", r"कमीन", r"साल[ाे]\b", r"बीसी", r"एमसी"]
RX = re.compile("|".join(PAT), re.I)
out = {}
for src in ("A", "B"):
    W = json.load(open(os.path.join(EP, "work", f"tr{src}", "words.json"), encoding="utf-8")); out[src] = []
    for i, (a, b, w) in enumerate(W):
        if RX.search(w):
            ctx = " ".join(x[2] for x in W[max(0, i - 5):i + 5])
            out[src].append([a, b, w]); print(f"{src} {a:8.2f}-{b:7.2f} {w:14s} | {ctx}")
    # two-word phrases ("maar lenge", "gand lag")
    for i in range(len(W) - 1):
        two = W[i][2] + " " + W[i + 1][2]
        if re.search(r"मार\s*ले|maar\s*le", two, re.I):
            ctx = " ".join(x[2] for x in W[max(0, i - 5):i + 6]); print(f"{src} {W[i][0]:8.2f}-{W[i+1][1]:7.2f} PHRASE {two} | {ctx}")
json.dump(out, open(os.path.join(EP, "work", "bleeps_auto.json"), "w", encoding="utf-8"), ensure_ascii=False)
print({k: len(v) for k, v in out.items()})
