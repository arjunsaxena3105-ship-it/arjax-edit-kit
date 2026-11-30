"""EP3 Shorts: what goes in each one. Times are ABSOLUTE source seconds (A = 21-03-10, B = 00-02-54), taken from the
word-checked EP3 v2 edit list. Each Short opens on its strongest beat (the hook) and then plays the story in order.
tight=0.7 trims silences over 0.7 s, so Shorts run faster than the episode; every spoken line stays whole."""
from engine import blk as _blk, S_meme, card
import json as _json, os as _os
_W = {s: _json.load(open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "work", f"tr{s}", "words.json"), encoding="utf-8")) for s in "AB"}
def _wordsafe(src, a, b):
    """never start or end a Short block inside a word: snap to the nearest word boundary"""
    for _ in range(6):
        for w in _W[src]:
            if w[0] + 0.03 < a < w[1] - 0.03: a = w[0] - 0.04 if (a - w[0]) < (w[1] - a) else w[1] + 0.02
            if w[0] + 0.03 < b < w[1] - 0.03: b = w[1] + 0.06 if (w[1] - b) < 0.6 else w[0] - 0.04
    return round(a, 3), round(b, 3)
def blk(*a, **k):
    k.setdefault("snapcap", 0.8); d = _blk(*a, **k)
    d["a"], d["b"] = _wordsafe(d["src"], d["a"], d["b"]); return d

A, B = "A", "B"
T = 0.45
def F(t, d, z=1.3, cx=0.5, cy=0.45): return (t, d, z, cx, cy)
def L(t, d, x): return (t, d, x, "lsub")
def S(t, d, x): return (t, d, x, "sub")
def G(t, d, x): return (t, d, x, "glow")
def HUD(t, d, x): return (t, d, x, "hud")
def M(name, g=-4): return S_meme(name, g)
# VEC overlays in 9:16 coordinates
CLAP = lambda t: (t, 2.2, "hand_clap", 220, 980, 640)
LOAD = lambda t, d=3.5: (t, d, "loading", 190, 760, 700)
MONEY = lambda t: (t, 2.2, "money", -420, 420, 1920)

SHORTS = {
# 1 ── the Yi Dao trap death ───────────────────────────────────────────────────────────
"died": ("WWM_EP3_SHORT_01_WE_ALREADY_DIED", "THIS GAME *TROLLED* ME", [
    blk(A, 2499.15, 2503.2, T, g="night", fx=["hit"], fun=[F(2499.2, 3.4, 1.32)], cap=[S(2500.2, 2.6, "GAME THODA *G###MARA* HAI")],
        sfx=[(2499.4, "boom2", -9)]),
    blk(A, 2426.0, 2442.0, T, g="night", fx=["flash"], fun=[F(2427.1, 4.0, 1.22), F(2438.7, 3.0, 1.2)],
        cap=[HUD(2426.3, 2.0, "EARLIER..."), S(2427.2, 4.0, "PLEASE *CONTRAPTION* MAT BOLNA"), L(2438.7, 3.0, "abe yeh idhar kyun aa raha hai mere paas")],
        sfx=[(2431.0, "bruh", -10), (2441.5, "huh", -11)]),
    blk(A, 2474.6, 2499.0, T, g="night", fun=[F(2486.8, 6.4, 1.28)],
        cap=[L(2475.7, 3.0, "oh bhai bhai bhai bhai..."),
             S(2487.3, 2.6, "WE HAVE *ALREADY DIED* FRIENDS"), S(2491.9, 1.5, "HUM *MAR CHUKE* HAI"), L(2494.4, 3.2, "let's retry, let's retry, let's retry")],
        sfx=[(2476.0, "WHAT", -12), (2488.0, "oof", -9), (2493.3, "trombone", -12, 2.0)]),
    blk(A, 2499.15, 2503.5, T, g="night", fun=[F(2499.2, 3.4, 1.32)], cap=[S(2500.2, 2.6, "GAME THODA *G###MARA* HAI")],
        sfx=[(2502.9, "badum", -10)], meme=[(2503.5, "Gajab-bejjati-hai-yaar.mp4", -5)]),
]),
# 2 ── the bear ──────────────────────────────────────────────────────────────────────────
"bear": ("WWM_EP3_SHORT_02_BHALU_SE_BHALU", "I FOUGHT A *BEAR* IN THIS GAME", [
    blk(A, 1004.2, 1010.9, T, g="gold", fx=["hit"], fun=[F(1004.3, 6.4, 1.25)], cap=[G(1004.5, 6.2, "BHALU KA *BHALA* BANA DIYA")],
        sfx=[(1006.8, "boom2", -10)]),
    blk(A, 958.0, 990.0, T, g="gold", fx=["flash"], keep=[(961.5, 967.4)],
        cap=[HUD(961.0, 3.0, "WILD BEAR APPEARED"), (964.0, 3.2, "", "img:bhalu"), L(975.8, 3.6, "saale teri aisi ki taisi..."),
             S(979.9, 3.0, "MAIN *PITNA* NAHI CHAHUNGA BHALU BHAI")],
        fun=[F(979.9, 3.0, 1.25)], sfx=[(961.0, "WHAT", -12), (964.0, "pop", -12), (982.5, "ohno", -12, 2.5)]),
    blk(A, 1001.5, 1013.0, T, g="gold", fun=[F(1004.3, 6.4, 1.25)],
        cap=[(1004.5, 6.0, "BHALU KA *BHALA* BANA DIYA", "glow_side"), S(1010.9, 1.9, "VIDEO KA *TITLE* YAHI RAHEGA")],
        sfx=[(1006.8, "boom2", -10)], pip=[(1006.6, "Salman-Khan-Laughing.mp4", 3.8, "c", -8)],
        meme=[(1013.0, "Crowd-Clapping-meme-video.mp4", -5)]),
]),
# 3 ── Dalang, part 1: the horse boss ────────────────────────────────────────────────────
"ghode": ("WWM_EP3_SHORT_03_HARAM_KE_GHODE", "BOSS FIGHT WITH A *HORSE*", [
    blk(B, 262.95, 266.6, T, g="cold", fx=["hit"], fun=[F(263.0, 3.4, 1.35, 0.5, 0.4)], cap=[S(263.1, 2.0, "I MEAN... *HARAM KE GHODE*"), L(265.0, 1.6, "sorry lol")],
        sfx=[(266.2, "badum", -10)]),
    blk(B, 163.5, 177.0, T, g="cold", fx=["flash"], cap=[S(165.8, 2.6, "OH ####, YEH TO..."), HUD(171.0, 3.0, "BOSS: DALANG (A HORSE)")],
        fun=[F(171.2, 5.0, 1.25)], sfx=[(171.2, "WHAT", -12)]),
    blk(B, 260.6, 281.6, T, g="cold", cap=[L(261.2, 1.8, "haram ke p##le"), S(263.1, 1.9, "I MEAN... *HARAM KE GHODE*"), L(265.0, 1.9, "sorry lol"),
        G(270.4, 3.0, "DALANG DEFEATED"), L(274.5, 6.0, "o o yeh paagal ho gaya... bhai yeh gussa kar raha hai")],
        fun=[F(263.0, 3.4, 1.35, 0.5, 0.4)], sfx=[(266.2, "badum", -11), (270.4, "tada", -12), (276.0, "WHAT", -11)],
        meme=[(283.0, "Angry-Grandpa-Shouts-OH-HELL-NAH.mp4", -6)]),
]),
# 4 ── Dalang, part 2: mystic Dalang & the apology ───────────────────────────────────────
"sorry": ("WWM_EP3_SHORT_04_DALANG_IM_SORRY", "I *APOLOGISED* TO A BOSS", [
    blk(B, 421.0, 425.3, T, g="cold", fx=["hit"], fun=[F(422.5, 2.4, 1.25)], cap=[S(422.5, 2.4, "DALANG, *I'M SORRY*")], sfx=[(424.9, "violin", -12, 1.4)]),
    blk(B, 312.4, 324.5, T, g="cold", fx=["flash"], cap=[S(314.0, 4.0, "DONO *FUSE* HO GAYE"), G(320.5, 3.0, "MYSTIC DALANG")],
        sfx=[(314.0, "nani", -12, 2.0), (320.5, "boom", -14)]),
    blk(B, 336.6, 341.0, T, g="cold", cap=[S(337.7, 2.4, "DALANG BHAI *CHHALANG* MAARKE...")],
        fun=[F(337.4, 3.0, 1.3)], sfx=[(340.4, "ohno", -12, 2.0)],
        meme=[(341.0, "Arey-Maiya-Wo-Kaa-Dekh-Liyo.mp4", -6)]),
    blk(B, 383.0, 388.0, T, g="cold", cap=[S(383.5, 1.8, "OYE OYE OYE!"), L(385.5, 2.0, "mujhe yeh use karna chahiye")], sfx=[(383.5, "boing", -12)]),
    blk(B, 394.6, 404.8, T, g="cold", cap=[S(395.1, 3.0, "DALANG BHAI, *MAINE AAPKO MAARA*"), L(400.0, 4.5, "aap mere gharwalon ko kuch nahi karoge")],
        sfx=[(395.1, "hit", -12)]),
    blk(B, 420.5, 433.0, T, g="cold", cap=[S(422.5, 2.4, "DALANG, *I'M SORRY*"), L(429.5, 2.8, "dialogue khatam nahi hai lol")],
        fun=[F(428.3, 4.0, 1.22)], sfx=[(431.0, "badum", -12)], meme=[(433.0, "Kya-Bola-Tune.mp4", -5)]),
]),
# 5 ── "editor, cut this part" ───────────────────────────────────────────────────────────
"editor": ("WWM_EP3_SHORT_05_EDITOR_CUT_THIS", "I TOLD MY EDITOR TO *CUT THIS*", [
    blk(A, 1788.9, 1795.2, T, g="warm", fx=["hit"], fun=[F(1789.3, 2.8, 1.3)],
        cap=[S(1790.0, 2.2, "\"EDITOR YEH PART *KAAT DO*\""), (1792.4, 2.6, "editor: nahi kaatunga", "glow_low")], sfx=[(1792.2, "troll", -12, 2.4)]),
    blk(A, 1773.0, 1798.0, T, g="warm", fx=["flash"], z=(1.0, 1.14), cap=[L(1773.1, 3.4, "ek minute guys, mera OBS thoda dikkat kar raha hai"),
        L(1778.5, 6.0, "yeh mera headphone... itna dard hota hai"),
        S(1790.0, 2.2, "\"EDITOR YEH PART *KAAT DO*\""), (1792.4, 2.6, "editor: nahi kaatunga", "glow_low")],
        fun=[F(1789.3, 2.8, 1.3)], sfx=[(1792.2, "troll", -12, 2.4)], vec=[LOAD(1794.6, 3.0)]),
    blk(A, 1828.6, 1832.5, T, g="warm", fx=["flash"], z=(1.0, 1.1), fun=[F(1829.3, 2.4, 1.25)],
        cap=[S(1829.3, 2.4, "NAYE *HEADPHONE* BHI DILA DO YAAR")], sfx=[(1829.5, "violin", -12, 2.4)],
        meme=[(1832.5, "Pedro-Pascal-Laughing-Then-Crying.mp4", -6)]),
]),
# 6 ── how do you get off a horse ───────────────────────────────────────────────────────
"getoff": ("WWM_EP3_SHORT_06_HOW_DO_I_GET_OFF", "HOW DO YOU GET OFF A *HORSE?*", [
    blk(A, 552.0, 559.6, T, g="warm", fx=["hit"], fun=[F(556.8, 1.8, 1.28)], cap=[S(556.8, 2.4, "HOW DO YOU GET OFF THIS?!")], sfx=[(558.8, "oof", -9)]),
    blk(A, 530.0, 541.5, T, g="warm", fx=["flash"], cap=[L(530.8, 3.6, "mujhe yeh nahi pata ki kaise karte hai"), S(534.9, 2.6, "UTARTE *KAISE* HAI IS PAR?")],
        fun=[F(534.9, 2.6, 1.22)], sfx=[(537.5, "bruh", -10)]),
    blk(A, 626.8, 632.0, T, g="warm", fun=[F(627.4, 2.8, 1.25)], cap=[S(627.4, 2.8, "*STILL* CAN'T GET OFF")], sfx=[(630.0, "crickets", -12, 2.5)]),
    blk(A, 633.0, 642.0, T, g="warm", cap=[S(633.4, 2.6, "MUJHE *UTARNA SIKHA DO* PLEASE KOI"), L(637.1, 3.0, "okay to mujhe pata chal gaya hai")],
        vec=[CLAP(637.4)], sfx=[(637.5, "tada", -12)], meme=[(642.0, "Crowd-Clapping-meme-video.mp4", -6)]),
]),
# 7 ── level 17 players ─────────────────────────────────────────────────────────────────
"level17": ("WWM_EP3_SHORT_07_LEVEL_17_MUMMY", "LEVEL 16 ME vs LEVEL *17* PLAYERS", [
    blk(A, 771.5, 777.6, T, g="warm", fx=["hit"], fun=[F(772.7, 4.3, 1.32)], cap=[S(773.8, 3.0, "17 LEVEL KE PLAYERS... *MUMMY*")], sfx=[(776.4, "faah", -9)]),
    blk(A, 771.5, 778.0, T, g="warm", fun=[F(772.7, 4.3, 1.32)], cap=[S(773.8, 3.0, "17 LEVEL KE PLAYERS... *MUMMY*")],
        sfx=[(777.0, "faah", -9)], meme=[(778.0, "Arey-Maiya-Wo-Kaa-Dekh-Liyo.mp4", -6)]),
    blk(A, 783.0, 800.0, T, g="warm", fx=["hit"], cap=[S(784.2, 2.0, "AUR KARO #### PANGA")], sfx=[(786.4, "boom2", -10)]),
    blk(A, 815.0, 846.0, T, g="warm", cap=[S(820.7, 1.8, "KAISE LADA TU *MUJHSE*"), L(829.6, 2.6, "aise kaise lad lega tu bhai mujhse"),
        S(833.3, 2.8, "MOTU! *MOTU!*"), L(838.5, 4.0, "pel diya hai apanne isko")],
        fun=[F(833.3, 3.0, 1.3, 0.5, 0.4)], sfx=[(833.3, "slap", -9), (836.0, "goofy", -12)], vec=[(832.6, 2.6, "hand_slap", 240, 980, 600)],
        meme=[(846.0, "Oh-Bhai-Maaro-Mujhe-Maaro.mp4", -6)]),
]),
# 8 ── I only play games to die ─────────────────────────────────────────────────────────
"deaths": ("WWM_EP3_SHORT_08_I_PLAY_TO_DIE", "I ONLY PLAY GAMES TO *DIE*", [
    blk(A, 2782.0, 2790.0, T, g="night", fx=["hit"], fun=[F(2782.4, 7.6, 1.3)], cap=[S(2782.9, 7.0, "MAIN GAMES SIRF *MARNE* KE LIYE KHELTA HU?")],
        sfx=[(2789.9, "violin", -12, 2.5)]),
    blk(A, 2773.0, 2801.0, T, g="night", fx=["flash"], fun=[F(2782.4, 7.6, 1.25)],
        cap=[L(2775.9, 5.6, "agar main mar gaya... wapis mar gaya"), S(2782.9, 7.0, "MAIN GAMES SIRF *MARNE* KE LIYE KHELTA HU?"),
             L(2790.0, 3.0, "shayad meri kismat hi kharab hai"), S(2798.3, 2.2, "WHAT THE #### BRO")], sfx=[(2789.9, "violin", -12, 2.6)]),
    blk(A, 3018.0, 3030.0, T, g="night", fun=[F(3022.6, 3.0, 1.3)], cap=[S(3022.8, 2.6, "WHAT THE #### BHAI"), L(3025.5, 3.2, "i am unable to do this")],
        sfx=[(3025.6, "damage", -12, 1.6)], meme=[(3030.0, "Oh-God-Ek-Baar-Dila-De.mp4", -6)]),
]),
# 9 ── I don't want to talk to NPCs ─────────────────────────────────────────────────────
"nobaat": ("WWM_EP3_SHORT_09_NPCS_WONT_STOP_TALKING", "WHEN NPCs WANT TO *TALK*", [
    blk(A, 1194.0, 1199.5, T, g="gold", fx=["hit"], fun=[F(1194.2, 4.6, 1.22)], cap=[S(1194.2, 4.4, "MUJHE *BAAT NAHI KARNI*")], sfx=[(1198.8, "bruh", -10)]),
    blk(A, 1164.5, 1169.5, T, g="gold", fx=["flash"], cap=[S(1165.3, 3.0, "YEH KAUN AAYI? *MUJHE BAAT NAHI KARNI*")], sfx=[(1168.6, "bruh", -10)]),
    blk(A, 1196.6, 1202.0, T, g="gold", cap=[L(1197.2, 3.6, "mujhe mere mission se matlab hai")]),
    blk(A, 1907.0, 1916.0, T, g="warm", fun=[F(1911.9, 3.4, 1.22)], cap=[S(1911.9, 3.3, "MUJHE KISI SE *BAAT NAHI KARNI*"), L(1914.1, 1.6, "please mujhe chhod do bhai")],
        sfx=[(1915.0, "bruh", -11)]),
    blk(B, 1657.0, 1663.0, T, g="warm", fun=[F(1659.6, 2.6, 1.22)], cap=[S(1659.6, 2.6, "KITTI *BAATCHEET* KARWATE HAI YAAR")], sfx=[(1662.0, "bruh", -11)]),
    blk(B, 1694.0, 1699.0, T, g="warm", fun=[F(1696.8, 1.8, 1.25)], cap=[S(1696.8, 1.8, "PLEASE *BAND KARO*")], sfx=[(1698.4, "badum", -10)],
        meme=[(1699.0, "Main-kya-karu-fir-job-chod-du.mp4", -6)]),
]),
# 10 ── my teammate Yi Dao ──────────────────────────────────────────────────────────────
"yidao": ("WWM_EP3_SHORT_10_USELESS_TEAMMATE", "MY TEAMMATE IS *USELESS*", [
    blk(A, 3373.0, 3378.6, T, g="night", fx=["hit"], fun=[F(3374.5, 3.0, 1.25)], cap=[S(3374.5, 3.0, "BANDI SE *DUM LAGWA RAHA* HAI")], sfx=[(3377.5, "bruh", -10)]),
    blk(A, 2284.0, 2291.0, T, g="night", fx=["flash"], cap=[L(2284.8, 2.6, "hum iska peecha kyun kar rahe hai, mujhe nahi pata"),
        S(2288.3, 2.0, "YIDAO, TU NAHI *AA RAHA?*")], fun=[F(2288.3, 2.0, 1.25)], sfx=[(2289.7, "bong", -10)]),
    blk(A, 3279.0, 3292.0, T, g="night", fun=[F(3281.3, 3.4, 1.3)], cap=[S(3281.3, 3.3, "HUM DONO EK HI BANDI PE *KYUN* HAI")], sfx=[(3285.0, "sus", -11)]),
    blk(A, 3373.0, 3383.0, T, g="night", fun=[F(3374.5, 3.0, 1.22)], cap=[S(3374.5, 3.0, "BANDI SE *DUM LAGWA RAHA* HAI"), L(3376.6, 2.6, "kitna ganda aadmi hai")],
        sfx=[(3377.5, "bruh", -10)]),
    blk(A, 3391.3, 3399.0, T, g="night", cap=[S(3391.9, 3.4, "YIDAO SAALE, *YEDE* YIDAO KE BACHCHE")], sfx=[(3395.0, "bonk", -12)]),
    blk(B, 1379.5, 1389.0, T, g="warm", cap=[S(1381.4, 2.0, "YIDAO ####"), L(1385.0, 2.0, "yidao ab leta hua hai")], fun=[F(1381.0, 2.6, 1.3)],
        sfx=[(1383.5, "boom2", -10)], meme=[(1389.0, "Kaisa-laga-mera-majak.mp4", -6)]),
]),
# 11 ── level 2 in 10 minutes ───────────────────────────────────────────────────────────
"level2": ("WWM_EP3_SHORT_11_LEVEL_2_IN_10_MIN", "REACH LEVEL 2 IN *10 MINUTES*", [
    blk(A, 17.2, 24.6, T, g="night", fx=["hit"], cap=[HUD(17.5, 6.5, "OBJECTIVE: REACH LEVEL 2")], sfx=[(17.5, "pop", -14)]),
    blk(A, 25.5, 36.9, T, g="night", fun=[F(32.4, 2.0, 1.22)], cap=[S(30.7, 3.6, "KAISE? *I DON'T KNOW*")],
        sfx=[(30.7, "titanic", -12, 2.0), (32.5, "boom2", -11)]),
    blk(A, 37.3, 40.0, T, g="night", punch=[(37.6, 2.2, 0.505, 0.0)], cap=[S(37.6, 2.2, "*10 MINUTE* KA TIMER?!")], sfx=[(37.7, "duck", -9), (39.8, "running", -10, 2.0)]),
    blk(A, 116.6, 124.0, T, g="cold", fx=["flash"], fun=[F(121.1, 2.8, 1.25)], cap=[S(121.1, 2.8, "SAB HAMARE UPAR *EK SAATH* KYUN?")], sfx=[(123.8, "bruh", -9)]),
    blk(A, 165.6, 176.0, T, g="cold", cap=[L(165.9, 4.3, "develop talent? yeh cheez kahan se aa gayi")], fun=[F(172.0, 3.0, 1.25)],
        sfx=[(168.6, "damage", -12, 1.6), (175.6, "badum", -10)]),
    blk(A, 207.5, 222.6, T, g="cold", cap=[L(207.7, 4.6, "mujhe nahi pata kya karna hai, bas kuch to kare jaa raha hu"),
        G(219.2, 3.4, "jeet gaye p#nch0!")], sfx=[(213.0, "horn", -12, 2.2), (218.9, "tada", -12)], vec=[MONEY(220.0)]),
]),
}
