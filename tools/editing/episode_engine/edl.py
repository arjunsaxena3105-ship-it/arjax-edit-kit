"""EP4 edit list: teaser -> EP3 recap (from the surviving Shorts) -> title -> Act I (chaos) -> Act II (consequences:
Ruby, Killer Blade) -> Act III (the prologue ends). Single source "A" = Episode 4/episode 4 raw clip.mov.
All anchors are ABSOLUTE source seconds. Block edges snap out of speech, caption starts snap to the voice onset,
B&W beats extend to the end of the spoken line (engine.blk). Caption times were taken from word timings (work/lk.txt)."""
import os, sys, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import blk, expand, S_meme, card, ff, EP, MEMES

A = "A"
def F(t, d, z=1.28, cx=0.5, cy=0.45): return (t, d, z, cx, cy)            # B&W + eased zoom on a funny beat
AFML = lambda: S_meme("A-Few-Moments-Later.mp4", -4)
def L(t, d, txt): return (t, d, txt, "lsub")
def S(t, d, txt): return (t, d, txt, "sub")
def G(t, d, txt): return (t, d, txt, "glow")
def HUD(t, d, txt): return (t, d, txt, "hud")
def CT(text, dur=1.4): return card(text, dur=dur, sfx=[(0.02, "badum", -8)])   # c*tiyapa cards always get the drum

# 1 kHz bleeps (source seconds), checked word by word
BLEEPS = {"A": [[323.40, 323.95], [345.05, 345.40], [377.00, 377.55], [377.90, 378.35], [379.80, 380.15], [381.15, 381.50],
                [1366.31, 1366.73], [2397.12, 2397.54], [2495.60, 2496.05], [2665.79, 2666.51], [3722.70, 3723.15],
                [3760.27, 3760.60], [3824.70, 3825.20],
                [2186.35, 2186.75], [2187.45, 2187.90], [2189.05, 2189.40], [3780.15, 3780.65]]}

# ───────────────────────── TEASER (~40 s) ─────────────────────────
TEASER = [
    # hook: breaking the fourth wall at the editor (callback to EP3's "editor yeh part kaat do")
    blk(A, 1364.7, 1373.7, 1.0, g="teaser", nosnap=True, fun=[F(1367.6, 6.0, 1.3)],
        cap=[S(1367.6, 2.6, "EDITOR... *MAARUNGA* TEREKO"), L(1372.0, 1.6, "sahi mein maarunga, jhooth nahi bol raha")],
        sfx=[(1369.7, "boom2", -9), (1373.2, "mk2893", -12)]),
    blk(A, 961.2, 972.1, 1.0, g="teaser", fx=["flash"], nosnap=True, fun=[F(963.6, 3.0, 1.3)],
        cap=[L(961.2, 1.4, "guys hum mar chuke hai"), S(963.6, 2.6, "THE TERRAIN IS *TRASH-E-RUS*"), L(966.3, 2.0, "pronunciation bhool gaya")],
        sfx=[(962.0, "oof", -10), (966.4, "huh", -11)]),
    blk(A, 381.5, 386.9, 1.0, g="teaser", fx=["flash2"], nosnap=True, fun=[F(381.6, 5.2, 1.28)],
        cap=[S(381.8, 4.9, "LOCK SAARE *MANMAANI* CHALA RAHE HAI")], sfx=[(385.7, "winerr", -12)]),
    blk(A, 4106.6, 4117.2, 1.0, g="teaser", fx=["flash"], nosnap=True,
        cap=[S(4106.8, 3.4, "WHO THE HECK IS *SHE?*"), S(4111.2, 1.5, "WHO THE HECK ARE *WE?*")], sfx=[(4112.2, "WHAT", -12)]),
    blk(A, 4711.0, 4718.2, 1.0, g="teaser", fx=["flash2"], nosnap=True, fun=[F(4715.9, 2.2, 1.3)],
        cap=[S(4715.9, 2.2, "HUM *GHODE* BAN GAYE DOSTO")], sfx=[(4716.8, "boing", -11)]),
    # dramatic tease: tone shift (no deaths shown)
    blk(A, 3126.8, 3131.2, 1.0, g="cold", fx=["letterbox", "fadein_fast"], nosnap=True,
        cap=[L(3127.3, 3.6, "aaj ki video mein zyada mazak nahi karenge... bahut serious mahaul hai")], sfx=[(3126.8, "mk790", -14)]),
    blk(A, 3747.6, 3752.2, 1.0, g="cold", fx=["letterbox"], nosnap=True, sfx=[(3747.6, "mk1143", -12)]),
    # final punch, then a hard cut to black
    blk(A, 4547.9, 4553.6, 1.0, g="teaser", fx=["flash"], nosnap=True, fun=[F(4549.4, 4.1, 1.3)],
        cap=[S(4549.4, 4.1, "INDIA MEIN LOGON SE *GAADI* NAHI CHAL RAHI")], sfx=[(4553.4, "scratch", -10)]),
    card(" ", dur=0.6),
]

# ───────────────────────── EP3 RECAP (from the surviving Shorts) ─────────────────────────
SH = os.path.join(MEMES, "Ep 3", "shorts")
def R(name, a, b, tag=True):
    import glob
    f = glob.glob(os.path.join(SH, f"WWM_EP3_SHORT_{name}_*.mp4"))[0]
    return dict(t="ext", file=f, a=a, b=b, mg=-1, cap=[(0.0, b - a, "EPISODE 3 RECAP", "tag")] if tag else [])
RECAP = [
    card("as previously told in the community post...\nhere's what happened in episode 3", dur=3.4, sfx=[(0.05, "mk1489", -14)]),
    R("11", 1.0, 6.9), R("06", 1.8, 9.0), R("07", 0.0, 4.7), R("02", 0.0, 8.6), R("05", 0.0, 6.1),
    R("09", 0.0, 6.5), R("10", 2.7, 9.9), R("01", 0.0, 4.9), R("08", 0.0, 6.7), R("03", 0.0, 3.1), R("04", 2.6, 11.6),
]
TITLE = [card("WHERE WINDS MEET\nEPISODE 4", dur=2.8, style="title", sfx=[(0.1, "kawaii", -10)])]

# ───────────────────────── ACT I · THE CHAOS (v2: looser cuts, context restored) ─────────────────────────
T = 1.3   # silence trim threshold: only pauses longer than ~2.8 s go
def CNT(t, txt): return (t, 2.2, txt, "counter")
ACT1 = [
# intro: let it finish (note 2:39), then straight to the grind without the repeated line (note 2:51)
blk(A, 0.0, 41.6, T, g="warm", fx=["ink"], cap=[(1.6, 3.4, "", "logo"), L(15.1, 1.6, "who is this? very cute"),
    HUD(24.0, 3.5, "OBJECTIVE: BREAKTHROUGH TO LEVEL 3"), S(40.2, 1.4, "LET'S START THE *BREAKTHROUGH*")],
    sfx=[(1.6, "kawaii", -10), (24.0, "pop", -13), (40.2, "horn", -15, 1.2)]),
blk(A, 54.8, 60.6, T, g="night", fx=["flash"], nosnap=True, cap=[L(54.8, 3.4, "ab level 3 ke liye grind karenge"), HUD(58.9, 1.7, "3... 2... 1...")],
    sfx=[(58.9, "mk2047", -12)]),
blk(A, 105.0, 128.0, T, g="night", cap=[L(109.6, 6.0, "charge ability... abhi tak maine apna jutsu, taichi use kiya")]),
ff(A, 128.0, 178.5, 8, g="night"),
blk(A, 178.5, 200.0, T, g="night", fun=[F(183.5, 2.0, 1.28)], cap=[L(181.6, 1.8, "why is this level 20?"), S(183.5, 2.0, "OKAY WE ARE *ALSO* LEVEL 20"),
    HUD(243.1, 2.0, "WAVE 3 INCOMING")], sfx=[(185.3, "bruh", -10), (243.1, "mk2289", -14)], meme=[(185.9, "Are-you-comedy-me.mp4", -6)]),
ff(A, 200.0, 240.0, 8, g="night"),
blk(A, 240.0, 265.5, T, g="night", cap=[HUD(243.1, 2.0, "WAVE 3 INCOMING")], sfx=[(243.1, "mk2289", -14)]),
ff(A, 265.5, 288.0, 6, g="night"),
blk(A, 288.0, 299.0, T, g="night", fun=[F(294.1, 4.0, 1.25)], cap=[L(272.9, 9.0, "yeh bahut zyada dheema chalta hai... isliye ab sword use karne wale hai"),
    L(289.9, 3.9, "maarna bhai... yeh maar nahi rahi, yeh bandi kya hai"), S(294.1, 3.9, "MERA BUTTON *KAAM NAHI* KAR RAHA")],
    sfx=[(298.0, "winerr", -12)], meme=[(298.4, "Main-kya-karu-fir-job-chod-du.mp4", -6)]),
blk(A, 299.0, 420.0, T, g="night", vg=-4, fun=[F(323.0, 6.8, 1.25), F(381.6, 5.3, 1.3), F(416.2, 2.6, 1.3)],
    cap=[L(318.6, 3.6, "lock kar le yaar... yeh lock hi nahi ho raha"), S(323.0, 1.2, "WHAT THE #### BRO"),
         L(326.4, 3.4, "yeh kaam hi nahi kar raha... aaj mera controller"), CNT(328.4, "CONTROLLER KHARAB x1"),
         L(371.5, 1.4, "lock to ho nahi raha na"), S(377.0, 4.4, "KYA HAI ######, ### BHAI ### BHAI"),
         S(381.8, 3.8, "LOCK SAARE *MANMAANI* CHALA RAHE HAI"), S(385.7, 1.3, "*BHAINS KI TAANG*"), S(416.2, 2.6, "OH MY GOD, *KILL ME*")],
    sfx=[(329.9, "damage", -12, 1.6), (377.0, "WHAT", -14), (385.8, "boing", -11), (418.7, "faah", -10)],
    meme=[(387.0, "Angry-Grandpa-Shouts-OH-HELL-NAH.mp4", -7)]),
ff(A, 420.0, 494.0, 8, g="night"),
blk(A, 494.0, 545.0, T, g="night", vg=-4, fun=[F(501.4, 3.6, 1.28), F(538.4, 2.4, 1.22)], cap=[S(501.4, 3.6, "TERI *BHENG KI AANKH*"),
    L(533.8, 3.8, "is baar to hum hara hi denge, main samajh gaya"), S(538.4, 2.4, "YEH *AUTO LOCK* NAHI KARTA KYA?")],
    sfx=[(505.0, "slap", -10), (540.6, "huh", -11)], meme=[(505.6, "akshay-kumar-slapping-rajpal-yadav.mp4", -6)]),
ff(A, 545.0, 625.0, 9, g="night"),
blk(A, 625.0, 661.9, T, g="night", nosnap=True, fun=[F(655.8, 6.0, 1.22)], cap=[L(640.9, 4.4, "kya hamara quest complete hua? bol do..."),
    G(647.2, 2.6, "BREAKTHROUGH COMPLETE"), S(655.8, 6.0, "MERA *CONTROLLER* KAAM NAHI KAR RAHA"), CNT(656.2, "CONTROLLER KHARAB x2")],
    sfx=[(647.3, "mk2062", -10), (661.0, "winerr", -12)], vec=[(647.4, 2.6, "money", 0, 0, 1920)]),
CT("c*tiyapa :) controller edition", 1.5),
# loot, then the reason we go down: our belongings are in the Sweet Wine Tower hideout
blk(A, 662.0, 700.0, T, g="warm", fun=[F(678.5, 9.4, 1.2)], cap=[HUD(666.2, 3.5, "QUEST: RETRIEVE OUR BELONGINGS (SWEET WINE TOWER)"),
    S(678.5, 3.4, "NEECHE KAR LE *MERI JAAN*"), L(682.0, 5.9, "in log kitne irritating hai... jo cheez karni nahi hai woh bhi karwa ke rahenge")],
    sfx=[(666.2, "pop", -13), (687.9, "bruh", -11)]),
ff(A, 700.0, 880.0, 14, g="menu", run=False, cap=[(0.2, 3.5, "LOOT, UPGRADES, TALENTS...", "tag")]),
blk(A, 880.0, 946.0, T, g="warm", cap=[L(885.6, 4.0, "ab hum chal rahe hai hamara saamaan recover karne"),
    L(902.5, 11.4, "mere recording ka bhi... part 3 ka record maine kal kiya tha, but edit abhi kiya"), L(914.2, 4.0, "ek ghante ka break liya hoga mushkil se"),
    L(925.0, 6.0, "yeh log yahan kyun jaa rahe hai mujhe bhi nahi pata... kuch to scene hone wala hai")]),
# the hideout: dying, pronunciation, finding the key, the zipline
blk(A, 946.0, 1101.0, T, g="night", fx=["tear"], fun=[F(963.6, 3.0, 1.3), F(1069.5, 4.6, 1.22)],
    cap=[L(954.5, 3.0, "mujhe lag raha hum marne wale hai"), L(961.2, 1.4, "guys hum mar chuke hai"),
         S(963.6, 2.6, "THE TERRAIN IS *TRASH-E-RUS*"), L(966.3, 2.0, "pronunciation bhool gaya"), L(968.1, 4.0, "the terrain is treacherous, so tread carefully"),
         HUD(980.0, 3.2, "GO DOWN INTO THE HIDEOUT"), L(1009.0, 2.8, "ab humein kahan jaana hoga? neeche"),
         L(1035.3, 4.0, "mystic abilities tumhari barbaad ho jaati hai... then what's the purpose"), HUD(1043.0, 3.0, "FIND THE HIDDEN KEY"),
         L(1062.6, 4.2, "saamaan chhupa ke rakha didi... aisa kya keemti saamaan hai aapka"),
         S(1069.5, 4.6, "KOI MERI *ENGLISH* KO NAZAR LAGA RAHA HAI"), CNT(1070.6, "NAZAR x1"), L(1089.1, 4.0, "kuch bhi bolo lekin hai to crazy cheez bhai")],
    sfx=[(962.0, "oof", -10), (966.4, "huh", -11), (980.0, "pop", -13)],
    meme=[(972.4, "Gajab-bejjati-hai-yaar.mp4", -6), (1074.3, "hehehe-zakir-khan-funny-laugh.mp4", -6)]),
ff(A, 1101.0, 1228.0, 20, g="menu", run=False, cap=[(0.2, 3.0, "SETTINGS...", "tag")]),
# the secret haven
blk(A, 1228.0, 1362.0, T, g="night", fx=["ink3"], fun=[F(1242.6, 6.0, 1.22), F(1352.0, 4.0, 1.22)],
    cap=[L(1231.4, 5.2, "maine color profile intense kar diya... achhe colors dikhne chahiye"), HUD(1242.6, 3.0, "ENTER THE SECRET HAVEN"),
         S(1244.4, 4.2, "SECRET *HEAVEN* NAHI, HAVEN LIKHA HAI"), L(1265.2, 3.8, "arey didi, sabse pehle yeh uthana hai"),
         L(1274.7, 6.2, "yeh uncle zhang ka hi tha... chest mil raha hai, sab uthate chalte hai"),
         HUD(1321.0, 3.0, "LEAVE A LETTER, PREPARE TO DEPART"), L(1339.3, 3.0, "humein wapas jahan se aaye the wahin jaana chahiye"),
         S(1350.7, 2.8, "YAHAN SE *SUBSCRIBE* KARENGE UPAR KI AUR")],
    sfx=[(1236.0, "mk2638", -14), (1247.0, "bruh", -12), (1353.5, "kaching", -12)]),
blk(A, 1362.0, 1458.0, T, g="night", fun=[F(1367.6, 6.0, 1.3), F(1376.6, 6.0, 1.28)],
    cap=[L(1364.8, 2.4, "yeh part to main kaatne wala nahi hoon"), S(1367.6, 2.6, "EDITOR... *MAARUNGA* TEREKO"),
         L(1372.0, 1.6, "sahi mein maarunga, jhooth nahi bol raha"), (1373.8, 2.4, "editor: dekhte hai", "glow_low"),
         S(1376.6, 3.2, "INTENSE COLOR... *KUCH DIKHAI NAHI DE RAHA*"), L(1384.7, 1.5, "hum aaye kaise the bhai?"),
         L(1388.4, 3.6, "hum aaye kaise the? please mujhe koi yeh batao"), HUD(1410.0, 3.0, "NOW: GET BACK TO THE TOP"),
         L(1425.7, 6.0, "bhai pehle mujhe yeh samjhao upar jaane kaise wale hai"), L(1453.3, 2.4, "i guess mujhe door jaana chahiye")],
    sfx=[(1369.7, "boom2", -9), (1373.8, "troll", -13, 2.0), (1379.8, "crickets", -12, 2.4), (1410.0, "pop", -13)],
    meme=[(1385.9, "Ghajini-Forgetting.mp4", -6)]),
blk(A, 1497.0, 1543.0, T, g="night", cap=[L(1500.9, 2.8, "mujhe samajh nahi aa raha game ka kya scene hai"), S(1507.7, 1.6, "DESKTOP *QUIT* HO GAYA"),
    L(1517.6, 3.0, "finally mil gaya tarika upar jaane ka"), HUD(1531.6, 2.2, "300 M BELOW"), L(1536.7, 2.0, "chalo bhi fatak se upar chalte hai"),
    CNT(1540.0, "CHALO x67")], sfx=[(1507.8, "xp", -11), (1541.0, "running", -12, 2.0)], vec=[(1509.4, 3.0, "loading", 610, 420, 700)]),
ff(A, 1543.0, 1606.0, 9, g="night", cap=[(0.2, 2.0, "chalo chalo chalo chalo...", "tag")]),
# out into the world, the letter
blk(A, 1606.0, 1700.0, T, g="gold", fx=["flash"], cap=[L(1607.3, 5.0, "ab bhai finally aage hai... kuch baatcheet ho rahi hai, main jaa raha hoon"),
    L(1628.0, 4.6, "to be really honest, abhi thoda zyada better lag raha hai"), L(1661.3, 1.4, "kya baat hai bhai"),
    L(1677.8, 2.2, "but man, aisa sahi lag raha hai")], sfx=[(1668.0, "running", -14, 2.2)]),
blk(A, 1700.0, 1781.0, T, g="warm", fx=["tear"], fun=[F(1769.2, 2.8, 1.28)],
    cap=[L(1737.5, 5.0, "specific letter writing table hai bhai, ancient china wali"), HUD(1749.5, 3.0, "A LETTER TO AUNT HAN"),
         L(1754.9, 5.0, "yeh part skip karte hai, main tumhe iski summary batata hoon"), S(1769.2, 2.8, "THIS IS NOT THE WAY TO *SKIP IT* FRIENDS"),
         L(1774.4, 5.0, "so i guess we are not going to skip it, this is the main part"), HUD(1810.2, 2.8, "TALENT POINT UNLOCKED")],
    sfx=[(1810.2, "mk2062", -12)], meme=[(1772.4, "Kya-Bola-Tune.mp4", -6)]),
blk(A, 1806.0, 1815.0, T, g="warm", cap=[HUD(1810.2, 2.8, "TALENT POINT UNLOCKED")], sfx=[(1810.2, "mk2062", -12)]),
ff(A, 1815.0, 1833.0, 6, g="menu", run=False),
blk(A, 1833.0, 1846.0, T, g="night", fun=[F(1833.3, 6.0, 1.2)], cap=[S(1833.3, 6.0, "THODA *NASHE* MEIN GHOOM RAHA HOON, BEAR WITH ME"),
    L(1887.5, 6.0, "yeh game zyada hi vast hai... itna kuch hai karne ko")], sfx=[(1839.0, "sus", -12)]),
blk(A, 1885.0, 1900.0, T, g="night", cap=[L(1887.5, 6.0, "yeh game zyada hi vast hai... itna kuch hai karne ko")]),
ff(A, 1900.0, 1940.0, 10, g="menu", run=False, cap=[(0.2, 2.5, "SENSITIVITY SETTINGS...", "tag")]),
# to the ruined temple: why we go
blk(A, 1966.0, 2118.0, T, g="night", fun=[F(1967.1, 7.2, 1.22), F(2092.8, 2.4, 1.2), F(2113.6, 3.2, 1.25)],
    cap=[S(1968.5, 5.6, "MAIN *FIRST YEAR* MEIN HOON... ULTE KAAM NAHI KARTA"), L(1985.1, 4.4, "i mean, it's like something, i don't know, i'm just clueless"),
         HUD(1992.1, 3.0, "MEET YI DAO AT THE RUINED TEMPLE"), L(2005.0, 5.4, "ek minute, ruined temple pe milna tha... bhaag bhi nahi sakta is mandir mein"),
         L(2027.5, 4.0, "jhooth nahi bolunga, mujhe yahan kuch nahi dikha"), S(2047.9, 1.6, "*PROGRESS* KYA HOTA HAI BHAI?"),
         L(2070.6, 5.0, "apparently yeh wahi jagah hai jahan pichle episode mein fight kari thi"),
         S(2092.8, 2.4, "SAHI MEIN *NAYA CONTROLLER* LENA PADEGA"), CNT(2093.6, "CONTROLLER KHARAB x3"),
         S(2114.4, 2.4, "KITNA *CHALATE* HAI GAME WALE, KASAM SE"), L(2144.9, 6.0, "intense color profile mein game realistic lag rahi thi"),
         G(2170.6, 2.4, "yes yes yes, let's go gang")],
    sfx=[(1974.3, "sus", -11), (1992.1, "pop", -13), (2049.2, "huh", -11), (2095.4, "kaching", -12), (2116.8, "bruh", -11)],
    meme=[(1976.3, "Samajh-Rahe-Ho-Harsh-Beniwal.mp4", -6), (2097.3, "Oh-God-Ek-Baar-Dila-De.mp4", -6)]),
blk(A, 2140.0, 2181.0, T, g="night", cap=[L(2144.9, 6.0, "intense color profile mein game realistic lag rahi thi"), G(2170.6, 2.4, "yes yes yes, let's go gang")]),
blk(A, 2181.0, 2201.0, T, g="night", fun=[F(2185.5, 7.2, 1.25)], cap=[L(2181.3, 3.4, "yeh headphones... dusre khareedne padenge"),
    S(2185.5, 3.0, "YEH ####### IDHAR KYUN BAITHA HAI, ######## KA"), S(2188.5, 4.2, "MERI #### LAG GAYI... 10 MINUTE LAGE")],
    sfx=[(2184.0, "violin", -14, 1.6), (2192.6, "bonk", -11)]),
# the campfire: Killer Blade, the mentor
blk(A, 2201.0, 2242.0, T, g="warm", fx=["ink5"], fun=[F(2207.9, 5.5, 1.2), F(2384.2, 3.2, 1.22), F(2448.5, 2.0, 1.3)],
    cap=[HUD(2201.5, 3.0, "CAMPFIRE WITH KILLER BLADE"), S(2207.9, 5.5, "ISSE TO *SHAADI* NAHI KARNI"),
         L(2228.6, 4.8, "look, if i'm in real life, i just drink and chat... but we are in the game"),
         L(2330.5, 3.8, "bro, mera achha friend sahi tha yaar, lekin woh mar gaya"),
         S(2384.2, 3.2, "KOI *NAZAR* LAGA RAHA HAI... HARAMKHORO"), CNT(2385.0, "NAZAR x2"),
         L(2410.1, 5.6, "kaafi lamba cutscene tha... dono kaise dost the"), L(2430.4, 1.6, "nothing important by the way"),
         S(2448.5, 2.0, "OH *BHAINS KI AANKH*"), L(2450.0, 1.2, "this is an important scene")],
    sfx=[(2213.0, "boing", -13), (2387.4, "slap", -11), (2431.5, "badum", -13), (2449.7, "huh", -11)],
    meme=[(2213.6, "Womenmemetemplate.mp4", -6)]),
blk(A, 2316.0, 2452.0, T, g="warm"),
]

# ───────────────────────── ACT II · THE CONSEQUENCES (v2) ─────────────────────────
ACT2 = [
# the ambush
blk(A, 2452.0, 2600.0, T, g="cold", fx=["fadein"], vg=-3, fun=[F(2500.9, 1.2, 1.25), F(2504.4, 2.0, 1.3), F(2539.9, 1.6, 1.3), F(2547.8, 4.0, 1.25),
        F(2563.4, 3.6, 1.25), F(2684.4, 1.6, 1.3), F(2690.7, 3.0, 1.3), F(2699.1, 3.4, 1.28), F(2711.2, 3.2, 1.28)],
    cap=[HUD(2452.5, 3.0, "AURELLE PAVILION AMBUSH"), S(2500.9, 1.2, "O BHAI, *ISKI TAANG*"), S(2504.4, 2.0, "MAIN *VILLAIN* KO BHI HERO BANA DU"),
         L(2508.0, 3.0, "serious mood hai yaar... serious mahaul hai"), S(2539.9, 1.6, "*HARASSMENT* CASE, BRO"),
         S(2547.8, 4.0, "BHAI BHAI BHAI... *MAT LADO* YAAR"), HUD(2563.4, 3.0, "PRONUNCIATION: 0/10"), S(2565.8, 1.4, "*REALITY CHECK* THE DOSTO"),
         L(2571.3, 3.0, "pure heaven's pier ki aisi taisi kar di"), L(2580.6, 3.0, "ab yeh dono aapas mein showdown kar rahe hai"),
         L(2589.7, 7.0, "itne pyaar se rok raha hai... full power pe ladti to mar gayi hoti abhi tak"),
         HUD(2667.5, 3.0, "FIGHT ALONGSIDE KILLER BLADE"), G(2674.2, 2.4, "bhaijaan hai hamare"),
         S(2684.4, 1.6, "ARE BHAAG, *ARE BHAAG JA!*"), S(2690.7, 3.0, "WHAT THE #### IS GOING ON?"), L(2691.6, 2.0, "yeh seedha ghode pe baith gaya?"),
         S(2699.1, 3.4, "WOAH WOAH... *25 LEVEL* KE BANDE"), L(2705.8, 5.0, "please mat kehna ki killer blade marne wala hai"),
         S(2711.2, 3.2, "*KHELA* HO JAYEGA... KHELA MACHA DIYA"), CNT(2712.7, "KHELA x1")],
    sfx=[(2667.5, "mk3111", -14), (2501.6, "boing", -12), (2506.0, "kawaii", -12), (2541.3, "sus", -11), (2551.5, "bonk", -11),
         (2566.3, "what", -11), (2685.4, "running", -12, 1.8), (2693.6, "WHAT", -11), (2702.3, "WHAT", -12), (2713.4, "boom2", -10)],
    vec=[(2707.6, 7.4, "loading", 610, 420, 700)],
    meme=[(2506.3, "Kya-Baat-Hai-Sir.mp4", -6), (2555.3, "Oh-Bhai-Maaro-Mujhe-Maaro.mp4", -6), (2694.0, "james-mcavoy-laughing-in-toilet.mp4", -7)]),
blk(A, 2638.0, 2720.0, T, g="cold", vg=-3),
blk(A, 2720.0, 2780.0, T, g="cold", vg=-3, fun=[F(2727.9, 3.0, 1.2), F(2742.5, 1.2, 1.3), F(2771.1, 5.2, 1.25), F(2817.1, 2.4, 1.28), F(2831.6, 3.2, 1.3)],
    cap=[L(2727.9, 7.0, "lag raha hai blade mar chuka hai... ya to aage scene mein milega"), S(2742.5, 1.2, "AAO, *BHAINS KI TAANG*"),
         L(2749.1, 1.8, "ab hum sabko bacha lenge dosto"), S(2759.2, 5.2, "AAJ *HALKE MEIN* NAHI LOGE"),
         HUD(2771.1, 3.0, "PRONUNCIATION: 0/10"), L(2775.3, 1.4, "yahi pronunciation hai"),
         S(2817.1, 2.4, "IS BAAR TO *POORA KHELA* MACHA DENGE"), CNT(2817.1, "KHELA x2"),
         L(2828.0, 2.6, "abhi tak hum spear se lad rahe hai bro"), S(2831.6, 3.2, "INKA TO *KHELA* MACHA DUNGA"), CNT(2832.2, "KHELA x3"),
         L(2847.7, 2.4, "wow wow, mar gaya almost main")],
    sfx=[(2729.0, "hit", -14), (2743.2, "boing", -12), (2759.2, "mk2780", -15), (2776.5, "huh", -11), (2818.0, "horn", -14, 1.4), (2833.0, "rizz", -12)],
    meme=[(2834.8, "abhishek-upmanyu-aa-gaya-swaad.mp4", -6)]),
ff(A, 2780.0, 2815.0, 6, g="cold", run=False),
blk(A, 2815.0, 2852.0, T, g="cold", vg=-3),
blk(A, 2852.0, 2900.0, T, g="cold", vg=-3, fun=[F(2864.4, 4.8, 1.25)], cap=[S(2864.4, 4.8, "JALDI AAJA *HARAMKHOR*, ITNA TIME LIYA")], sfx=[(2869.2, "slap", -11)]),
ff(A, 2900.0, 2990.0, 8, g="cold", run=False, cap=[(0.2, 3.0, "RESCUE THE TRAPPED VILLAGERS", "tag")]),
blk(A, 2990.0, 3030.0, T, g="cold", vg=-3, fun=[F(3014.9, 3.4, 1.28)], cap=[S(3014.9, 3.4, "AAJ ISKA *POORA KHELA* MACHA DENGE"), CNT(3017.3, "KHELA x4"),
    L(3021.0, 3.2, "aaj matlab aisa maarunga isko")], sfx=[(3017.5, "thug", -14, 2.0)]),
ff(A, 3030.0, 3085.0, 8, g="cold", run=False),
blk(A, 3085.0, 3160.0, T, g="cold", vg=-2, fun=[F(3091.2, 2.0, 1.25), F(3108.3, 2.8, 1.25), F(3141.0, 5.0, 1.25), F(3152.3, 2.6, 1.3)],
    cap=[L(3087.6, 3.0, "bhai apan crazy shit kar rahe hai lekin"), S(3091.2, 2.0, "APNA BHI YAHAN *KHEL* HO JAYEGA"), CNT(3092.2, "KHELA x5"),
         L(3099.0, 7.0, "yeh episode kaafi zyada banger hone wala hai, main story ki taraf progress kar rahe hai"),
         S(3108.3, 2.8, "MERI *HINDI* KO BHI NAZAR LAG RAHI HAI"), CNT(3109.5, "NAZAR x3"),
         L(3127.3, 3.4, "aaj ki video mein zyada mazak nahi karenge... bahut serious mahaul hai"), L(3130.6, 1.6, "ye bol ke zyada mazak karunga"),
         S(3141.0, 5.0, "ACHHA *CONTROLLER* LENA HI PADEGA"), CNT(3145.2, "CONTROLLER KHARAB x4"), S(3152.3, 2.6, "CHAL CHAL CHAL *CHAL*")],
    sfx=[(3092.4, "boom2", -11), (3110.0, "huh", -11), (3146.0, "winerr", -12), (3152.3, "running", -12, 2.0)],
    meme=[(3111.4, "two-indian-uncles-laughing.mp4", -6), (3146.2, "Pedro-Pascal-Laughing-Then-Crying.mp4", -6)]),
ff(A, 3160.0, 3233.0, 8, g="cold", run=False),
blk(A, 3233.0, 3260.0, T, g="cold", cap=[L(3234.1, 2.6, "abe saale, tu kya maarega"), HUD(3245.8, 3.0, "TAKE RUBY TO SAFETY")]),
ff(A, 3260.0, 3296.0, 6, g="cold", run=False),
blk(A, 3296.0, 3376.0, T, g="cold", fun=[F(3303.6, 2.6, 1.28), F(3312.7, 3.2, 1.22)],
    cap=[S(3303.6, 2.6, "IS BAAR TO *KHELA* MACHA DIYA"), CNT(3305.0, "KHELA x6"), L(3312.7, 3.2, "abe tum khud aate nahi aur makeup bolte ho"),
         L(3356.1, 4.6, "array basically magic circles... as far as i am concerned"), L(3361.1, 2.9, "black clover episode 9, by the way"),
         HUD(3365.7, 3.0, "HEAD BACK TO SWEET WINE TOWER")],
    sfx=[(3305.2, "horn", -14, 1.4), (3315.9, "bruh", -12)], meme=[(3306.1, "Crowd-Clapping-meme-video.mp4", -6)]),
# Ruby: why she matters
blk(A, 3376.0, 3512.0, T, g="cold", cap=[HUD(3400.0, 3.0, "ONE TUNNEL OUT. BARRICADE IT."),
    L(3442.2, 4.0, "oh bhai, yeh to crazy idea de rahi hai"), L(3456.2, 2.6, "yeh already crack se nikal chuki hai"),
    L(3471.1, 3.0, "ekdum hero banne ki koshish kar rahi hai"), L(3484.0, 8.0, "ruby is here... he's saying, you're a child, you should be back")]),
ff(A, 3512.0, 3570.0, 8, g="cold", run=False, cap=[(0.2, 3.0, "WITHSTAND THE SIEGE", "tag")]),
blk(A, 3570.0, 3644.0, T, g="cold", cap=[L(3599.6, 3.2, "what is that? yeh sach mein hai kya bhai"), L(3611.9, 2.0, "ruby... ruby yahin chuki hai"),
    L(3618.6, 1.8, "yeh to brad bhai hai hamare"), L(3627.0, 3.4, "iska naam beard hai but main brad bol raha hoon"),
    L(3637.6, 4.2, "hamari cutie ruby-chan heroine bhi hai, sach mein")]),
blk(A, 3644.0, 3700.0, 0, g="cold", fx=["letterbox"], fun=[F(3686.0, 4.0, 1.25)], cap=[L(3649.6, 2.2, "i also feel bad for ruby-chan"),
    L(3664.5, 6.0, "we are going for ruby-chan... ruby-chan, we are going for you"), S(3686.0, 4.0, "*SASTA* INFINITY CASTLE")],
    sfx=[(3689.4, "nani", -12, 1.8)]),
blk(A, 3700.0, 3760.6, 0, g="cold", fx=["letterbox"], vg=-3, fun=[F(3746.9, 2.0, 1.3), F(3750.4, 2.0, 1.33), F(3756.1, 2.0, 1.36)],
    cap=[L(3720.8, 1.6, "please, ruby-chan nahi marni chahiye"), L(3729.0, 4.4, "mujhe lag raha hai woh marne wali hai"),
         L(3734.9, 2.8, "ya to hum ise bacha lenge... ya to... ruby"), L(3742.7, 3.0, "no way... no way"),
         S(3746.9, 2.0, "RUBY-CHAN *CAN NOT DIE*"), S(3750.4, 2.0, "RUBY-CHAN *CAN NOT DIE*"), S(3756.1, 2.0, "RUBY-CHAN *CAN NOT DIE*")],
    sfx=[(3746.9, "mk498", -11), (3750.4, "mk788", -12), (3756.1, "mk1143", -11)]),
blk(A, 3760.6, 3827.1, 0, g="cold", fx=["letterbox"], vg=-4, nosnap=True, fun=[F(3779.6, 1.8, 1.25), F(3796.9, 4.6, 1.25), F(3802.1, 2.6, 1.28)],
    cap=[L(3765.9, 6.8, "kuch to karo yaar... resurrect her, do something about it"), L(3776.8, 2.6, "mujhe bhi bura lag raha hai"),
         S(3779.6, 1.8, "IN LOGON KI MAIN *####* PHAAD DUNGA"), L(3791.5, 2.6, "ruby-chan ko kyun maara?"),
         S(3796.9, 4.6, "KASAM SE *BHOOT* BANA DUNGA"), S(3802.1, 2.6, "I DON'T KNOW *HOW*... BUT I AM GONNA DO THIS"),
         L(3810.3, 6.0, "ruby-chan was so cute... woh bahut adorable thi"), L(3824.1, 2.0, "mujhe b####### ke mood mein nahi abhi")],
    sfx=[(3781.2, "boom2", -12), (3798.0, "mk2623", -13), (3803.0, "rizz", -13)]),
# the last stand with Yi Dao
blk(A, 3827.0, 3950.0, T, g="cold", vg=-3, fun=[F(3895.5, 4.3, 1.28)], cap=[L(3827.3, 5.8, "yidao saale... ise maar de nahi to aaj khoon kharaba"),
    HUD(3848.0, 3.0, "MAKE A LAST STAND WITH YI DAO"), L(3885.6, 2.4, "why did he kill her? she was a child"),
    S(3895.5, 2.0, "MAR JA *HARAMKHOR*"), L(3897.4, 2.4, "teri aisi ki taisi, mar kaise nahi raha tu"),
    L(3906.6, 4.0, "ruby-chan... please bol do ruby zinda hai, she must survive"), L(3923.8, 2.2, "iska naam ruby tha"),
    L(3946.5, 1.8, "ab main serious ho chuka hoon"), L(3983.0, 5.0, "iske last thoughts ruby ke baare mein")],
    sfx=[(3848.0, "mk2289", -15), (3896.8, "slap", -11)], meme=[(3900.0, "Bahut-tez-ho-rahe-ho-saalo.mp4", -6)]),
blk(A, 3980.0, 3994.0, T, g="cold", vec=[(3982.0, 8.6, "loading", 610, 420, 700)]),
blk(A, 3994.0, 4122.0, T, g="cold", fun=[F(4034.2, 2.4, 1.28), F(4106.8, 5.8, 1.22)],
    cap=[L(3998.1, 6.0, "killer blade aa chuka hai hamari help karne ke liye"), L(4012.9, 4.0, "bhai yahan par yeh bhi mar sakta hai"),
         HUD(4020.0, 3.0, "BOSS: AURELLE COMMANDER"), S(4034.2, 2.4, "IS BAAR TO ISKA *BHOOT* BANA DENGE"),
         L(4077.1, 5.2, "ya to killer blade marne wala hai, ya hamare andar koi shakti jaagne wali hai"),
         S(4106.8, 3.4, "WHO THE HECK IS *SHE?*"), S(4111.2, 1.5, "WHO THE HECK ARE *WE?*")],
    sfx=[(4036.0, "boom2", -12), (4112.2, "WHAT", -14)]),
blk(A, 4122.0, 4200.0, T, g="cold", cap=[HUD(4123.0, 3.0, "THE RED REALM")]),
ff(A, 4200.0, 4300.0, 10, g="cold", run=False),
blk(A, 4300.0, 4330.0, T, g="cold"),
ff(A, 4330.0, 4374.0, 8, g="cold", run=False),
blk(A, 4374.0, 4470.0, T, g="cold", fun=[F(4429.2, 4.0, 1.25)], cap=[L(4384.1, 2.2, "inhone reality break kar di hai"),
    L(4407.1, 3.2, "killer blade marega ya to kuch hoga"), L(4411.1, 3.9, "killer blade nahi marna chahiye... already ruby-chan ko kho chuke"),
    L(4416.5, 6.0, "yeh dono cutscene mein lad rahe hai... killer blade somehow survive kar raha hai"),
    S(4429.2, 4.0, "ISKE *PADHNE*... I MEAN LADNE KA STYLE"), L(4438.0, 1.6, "isne apna hathiyar phenk diya"), L(4446.3, 2.4, "o bhai, hum bhi lad rahe hai, let's go")],
    sfx=[(4433.2, "huh", -11)]),
# Killer Blade's last fight
blk(A, 4470.0, 4547.9, T, g="cold", fx=["letterbox"], cap=[L(4472.6, 2.2, "wine wine ka scene"),
    L(4476.3, 4.1, "to yeh kya wine peeke paagal ho jaate hai in log"),
    L(4516.0, 5.6, "this is actually something good... this thing deserves an anime"), (4521.6, 2.6, "editor: call hai, achha la\\*de", "glow_low"),
    L(4525.7, 7.0, "please make an anime on it... so good story bhai"), L(4542.0, 3.6, "main bhi anime fan hoon, suggestion hai mera")],
    sfx=[(4521.6, "troll", -14, 2.0)]),
blk(A, 4547.9, 4580.0, 1.0, g="cold", fx=["letterbox"], vg=-2, cap=[L(4548.1, 5.4, "wine peeke maar rahe hai... yahan india mein logon se gaadi nahi chal rahi"),
    L(4557.4, 3.6, "please killer blade nahi marna chahiye"), L(4559.4, 1.8, "mara to phir mazaa nahi aayega")]),
blk(A, 4590.0, 4637.0, 0, g="cold", fx=["letterbox"], vg=-2, nosnap=True, cap=[L(4602.8, 4.6, "isne use bahar phenk diya, taaki woh bach ke jaa sake"),
    L(4619.3, 7.0, "no way... killer blade bhi dead"), L(4627.6, 3.8, "i actually started liking this character")],
    freeze=[(4637.0, 19.6, dict(a=4635.6, aud=4637.0, vg=-2, z=(1.0, 1.12), cx=0.5, cy=0.5, g="cold", fx=["letterbox", "fadeout"],
        cap=[L(2.4, 7.5, "two of my most favourite characters died in the same episode"), L(16.0, 3.4, "bahut zyada bura lag raha hai bhai")]))]),
]

# ───────────────────────── ACT III · THE PROLOGUE ENDS ─────────────────────────
ACT3 = [
card("several days later...", dur=2.4),
blk(A, 4657.0, 4692.0, 0, g="gold", fx=["fadein"]),
blk(A, 4711.0, 4749.0, 1.0, g="gold", cap=[L(4711.2, 6.4, "hum ghode hai... hum ghode ban gaye dosto"), L(4729.0, 1.6, "yeh ruby ka..."),
    G(4742.3, 5.0, "ab jaake story chalu hui hai"), L(4746.0, 2.4, "yeh abhi tak prologue tha")]),
blk(A, 4749.0, 4818.0, 0, g="gold"),
blk(A, 4818.0, 4835.0, 1.0, g="gold", fx=["fadeout"], cap=[L(4818.5, 7.5, "yahan se hamari main tale chalu hoti hai... aur end hota hai hamara prologue"),
    L(4828.6, 4.6, "episode 5 mein... so if you are liking this, stay tuned")]),
card("THE PROLOGUE IS OVER.\nTHE JOURNEY BEGINS.", dur=3.2),
card("WHERE WINDS MEET\nEPISODE 5 SOON", dur=3.0, style="title"),
]

# music beds: (src_t0, src_t1, file in VEC ASSETS/Music, file_offset, gain_db, fade_in, fade_out, region)
MUSIC = [
    (1364.7, 4718.2, "Book_The_Rental_Wit_It_-_RAGE (1).mp3", 8.0, -21, 0.3, 0.6, "teaser"),
    (1626.6, 1680.0, "(No Copyright) Cinematic Background Music - Into The Nature Vol. 01 [TubeRipper.com].m4a", 0.0, -20, 2.0, 3.0, "main"),
    (3700.0, 3827.0, "Art of silence by uniq (without Synth ) - Cinematic - Ambient - No Copyright Music [TubeRipper.com].m4a", 0.0, -19, 4.0, 5.0, "main"),
    (4590.0, 4692.0, "Inspiring Emotional Music - Melody Of My Dreams (Copyright Free Music) [TubeRipper.com].m4a", 0.0, -19, 4.0, 5.0, "main"),
    (4742.0, 4834.9, "Music Fantasy Trailer.mp3", 0.0, -18, 3.0, 4.0, "main"),
]

# ── WOAH counter (Act I only, the comedy half) ──
WOAH = {"वो", "वोव", "वाओ", "wow", "woah", "whoa", "वाउ"}
def add_counter(blocks):
    W = json.load(open(os.path.join(EP, "work", "trA", "words.json"), encoding="utf-8")); n = 0
    norm = lambda w: re.sub(r"[^\wऀ-ॿ]", "", w[2]).lower()
    for b in blocks:
        if b.get("kind") != "blk": continue
        ws = [w for w in W if b["a"] <= w[0] < b["b"]]; i = 0
        while i < len(ws):
            j = i
            while j + 1 < len(ws) and norm(ws[j]) in WOAH and norm(ws[j + 1]) in WOAH and ws[j + 1][0] - ws[j][1] < 0.7: j += 1
            if j > i and norm(ws[i]) in WOAH:
                n += 1; b.setdefault("cap", []).append((ws[i][0], 1.8, f"WOAH x{n}", "counter")); i = j + 1
            else: i += 1
    return n
def fix_touching(blocks):
    prev = None
    for b in blocks:
        if b.get("kind") != "blk": continue
        if prev and b["a"] < prev["b"]: b["a"] = prev["b"]
        prev = b
fix_touching(ACT1 + ACT2 + ACT3)
def redistribute(blocks):
    """Move every anchor into the block whose (snapped) range contains it; drop exact duplicates."""
    B = [b for b in blocks if b.get("kind") == "blk"]
    keys = ("cap", "sfx", "meme", "vec", "fun", "pip")
    pool = {k: [] for k in keys}
    for b in B:
        for k in keys:
            for x in b.get(k, []):
                if x not in pool[k]: pool[k].append(x)
            b[k] = []
    for k in keys:
        for x in pool[k]:
            home = [b for b in B if b["a"] - 0.01 <= x[0] <= b["b"] + 0.01]
            if home: home[0][k].append(x)
            else: print("DROPPED", k, x[:3])
redistribute(ACT1 + ACT2 + ACT3)
def clamp_ff(blocks):
    seq = [b for b in blocks if b.get("kind") == "blk" or b.get("ff")]
    for i, f in enumerate(seq):
        if not f.get("ff"): continue
        if i > 0 and seq[i - 1]["b"] > f["a"]: f["a"] = round(seq[i - 1]["b"], 3)
        if i + 1 < len(seq) and seq[i + 1]["a"] < f["b"]: f["b"] = round(seq[i + 1]["a"], 3)
        for sx in f.get("sfx", []):
            if sx[1] == "run": f["sfx"] = [(0.0, "run", -15, (f["b"] - f["a"]) / f["sp"])]
clamp_ff(ACT1 + ACT2 + ACT3)
WOAH_COUNT = add_counter([b for b in ACT1 + ACT2 if "letterbox" not in b.get("fx", [])])

TEASER_EDL = expand(TEASER)
NT = len(TEASER_EDL)
EDL = TEASER_EDL + expand(RECAP + TITLE + ACT1 + ACT2 + ACT3)

if __name__ == "__main__":
    from engine import seg_frames, FPS
    tot = sum(seg_frames(s) for s in EDL) / FPS
    print(len(EDL), "segments,", round(tot / 60, 2), "min; woah counter:", WOAH_COUNT)
    for name, blocks in (("ACT1", ACT1), ("ACT2", ACT2), ("ACT3", ACT3)):
        part = expand(blocks); print(name, round(sum(seg_frames(s) for s in part) / FPS / 60, 2), "min")
    prev = None
    for b in ACT1 + ACT2 + ACT3:
        if b.get("kind") != "blk": continue
        if prev and b["a"] < prev["b"] - 0.01: print("OVERLAP", prev["a"], prev["b"], "->", b["a"], b["b"])
        for key in ("cap", "sfx", "meme", "vec", "fun", "pip", "freeze"):
            for x in b.get(key, []):
                if not (b["a"] - 0.01 <= x[0] <= b["b"] + 0.01): print("ANCHOR OUTSIDE", key, b["a"], b["b"], x[:3])
        prev = b
