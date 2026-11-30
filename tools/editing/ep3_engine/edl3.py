"""EP3 v2 edit list (revision notes applied): teaser + recording A (21-03-10) + recording B (00-02-54), chronological.
All anchors are ABSOLUTE source seconds of the block's own recording. Block edges snap out of speech automatically,
caption starts snap to the voice onset, B&W beats extend to the end of the spoken line (engine.blk).
Caption times were re-checked word by word against the transcript (work/capcheck.txt)."""
import os, sys, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import blk, expand, S_meme, card, ff, EP

A, B = "A", "B"
def F(t, d, z=1.28, cx=0.5, cy=0.45): return (t, d, z, cx, cy)            # B&W + eased zoom on a funny beat
AFML = lambda: S_meme("A-Few-Moments-Later.mp4", -4)
def L(t, d, txt): return (t, d, txt, "lsub")                               # reference-style lowercase subtitle
def S(t, d, txt): return (t, d, txt, "sub")
def G(t, d, txt): return (t, d, txt, "glow")
def HUD(t, d, txt): return (t, d, txt, "hud")
def CT(text, dur=1.4): return card(text, dur=dur, sfx=[(0.02, "badum", -8)])   # c*tiyapa cards always get the drum

_bp = os.path.join(EP, "work", "bleeps_final.json")
BLEEPS = json.load(open(_bp)) if os.path.exists(_bp) else {"A": [], "B": []}

# ───────────────────────── TEASER ─────────────────────────
TEASER = [
    blk(A, 2485.0, 2503.5, 1.0, g="teaser", fx=["flashin"], fun=[F(2499.5, 3.0, 1.32)],
        cap=[L(2487.3, 3.0, "we have already died friends"), S(2500.2, 2.6, "GAME THODA *G###MARA* HAI")],
        sfx=[(2488.0, "oof", -10), (2499.4, "boom2", -9)]),
    blk(B, 256.8, 266.3, 1.0, g="teaser", fx=["flash"], fun=[F(263.0, 3.2, 1.35, 0.5, 0.40)],
        cap=[S(263.1, 3.0, "I MEAN... *HARAM KE GHODE*")], sfx=[(266.0, "badum", -10)]),
    blk(A, 1004.0, 1012.8, 1.0, g="teaser", fx=["flash2"], fun=[F(1004.3, 6.4, 1.25)],
        cap=[(1004.5, 6.0, "BHALU KA *BHALA* BANA DIYA", "glow_side")], sfx=[(1006.8, "boom2", -10)],
        pip=[(1006.6, "Salman-Khan-Laughing.mp4", 3.8, "br", -9)]),
    blk(A, 1788.8, 1792.2, 1.0, g="teaser", fx=["flash"], fun=[F(1789.2, 2.8, 1.3)],
        cap=[S(1790.0, 2.2, "\"EDITOR YEH PART *KAAT DO*\"")], sfx=[(1792.0, "troll", -12, 1.6)]),
    blk(A, 771.5, 777.0, 1.0, g="teaser", fx=["flash2"], fun=[F(772.7, 4.3, 1.3)],
        cap=[S(773.8, 3.0, "17 LEVEL KE PLAYERS... *MUMMY*")], sfx=[(776.4, "faah", -9)]),
    blk(B, 335.0, 340.6, 1.0, g="teaser", fx=["flash"], fun=[F(337.4, 3.0, 1.3)], cap=[S(337.7, 2.6, "DALANG BHAI *CHHALANG* MAARKE...")]),
    blk(A, 2782.0, 2790.2, 1.0, g="teaser", fx=["flash2", "fadeout"], fun=[F(2782.4, 7.6, 1.3)],
        cap=[S(2782.9, 7.0, "MAIN GAMES SIRF *MARNE* KE LIYE KHELTA HU?")], sfx=[(2789.9, "violin", -12, 2.5)]),
    card("WHERE WINDS MEET\nEPISODE 3", dur=2.6, style="title"),
]

# ───────────────────────── RECORDING A ─────────────────────────
BLOCKS_A = [
# 1 · intro (reference 0:00–0:35)
blk(A, 1.7, 14.7, 1.0, g="night", fx=["ink"], cap=[(6.4, 3.4, "", "logo"), L(9.8, 4.4, "har video mein ek hi cheez bolta hai")],
    sfx=[(6.4, "kawaii", -9), (12.6, "troll", -14, 2.0)]),
blk(A, 15.2, 25.0, 1.0, g="night", cap=[HUD(17.5, 6.5, "OBJECTIVE: REACH LEVEL 2")], sfx=[(17.5, "pop", -14)],
    meme=[(25.0, "Kya-Baat-Hai-Sir.mp4", -5)]),
blk(A, 25.5, 36.9, 1.0, g="night", fun=[F(32.4, 2.0, 1.22)], cap=[L(30.7, 3.6, "level 2 reach karna hai... kaise? i don't know")],
    sfx=[(30.7, "titanic", -12, 2.0), (32.5, "boom2", -11)], meme=[(36.9, "chalo.mp4", -5)]),
blk(A, 37.3, 40.0, 1.0, g="night", punch=[(37.6, 2.2, 0.505, 0.0)], sfx=[(37.7, "duck", -9), (39.8, "running", -10, 2.0)]),
CT("c*tiyapa :)"),
blk(A, 52.0, 56.8, 1.0, g="cold", fx=["fadein_fast"], cap=[L(52.4, 4.2, "prove karna hai ki hum worthy hai ki nahi")]),
blk(A, 61.5, 65.4, 1.0, g="cold", sfx=[(64.6, "xfiles", -16, 2.2)]),
blk(A, 97.8, 103.1, 1.0, g="cold", fx=["hit"], cap=[S(98.1, 1.9, "AAJ TO *FAAD DENGE*")], sfx=[(98.1, "horn", -14, 1.4)],
    fun=[F(101.2, 1.9, 1.2)]),
blk(A, 116.6, 124.0, 1.0, g="cold", fun=[F(121.1, 2.8, 1.25)], cap=[L(121.1, 2.8, "sab hamare upar ek saath kyun aa chuke dosto")],
    sfx=[(123.8, "bruh", -9)]),
blk(A, 156.7, 159.5, 1.0, g="cold", cap=[S(157.4, 2.0, "*TAI CHI* USE KAR DI!")], sfx=[(157.7, "rizz", -12)]),
AFML(),
blk(A, 162.8, 179.0, 1.0, g="cold", cap=[L(165.9, 4.3, "develop talent? yeh cheez kahan se aa gayi")],
    fun=[F(172.0, 3.0, 1.25)], sfx=[(168.6, "damage", -12, 1.6), (168.7, "winerr", -14), (175.6, "badum", -10)],
    meme=[(179.0, "Bahut-tez-ho-rahe-ho-saalo.mp4", -5)]),
blk(A, 206.3, 226.6, 1.0, g="cold", fx=["flash"], cap=[L(207.7, 4.6, "mujhe nahi pata kya karna hai, bas kuch to kare jaa raha hu"),
    G(219.2, 3.4, "jeet gaye p#nch0!")], sfx=[(213.0, "horn", -12, 2.2), (218.9, "tada", -12)],
    vec=[(220.0, 2.0, "money", 0, 0, 1920)]),
blk(A, 229.6, 240.0, 1.0, g="cold", cap=[S(238.7, 1.6, "### JA PADA")], sfx=[(239.6, "bonk", -12)]),
blk(A, 251.0, 252.2, 1.0, g="menu"),
blk(A, 255.0, 261.0, 1.0, g="menu"),
blk(A, 285.2, 301.0, 1.0, g="menu", cap=[L(286.7, 3.6, "ab lambi wali talwar...")],
    fun=[F(294.9, 3.2, 1.2)], punch=[(299.4, 2.4, 0.67, 0.08)], sfx=[(297.7, "huh", -10), (299.5, "WHAT", -12)],
    meme=[(301.0, "Main-kya-karu-fir-job-chod-du.mp4", -5)]),
# 2 · first steps into the world (reference 1:27–2:18)
blk(A, 374.0, 398.5, 1.0, g="warm", fx=["tear"], cap=[L(382.8, 3.6, "aunt han ko humne defeat kar diya tha")],
    fun=[F(389.4, 3.0, 1.25)], sfx=[(389.5, "bruh", -9), (392.3, "faah", -10)],
    meme=[(398.5, "akshay-kumar-slapping-rajpal-yadav.mp4", -6)]),
CT("c*tiyapa :) x2"),
blk(A, 411.0, 427.5, 1.0, g="warm", sfx=[(425.6, "bonk", -12)], cap=[L(425.6, 1.9, "isa saale fool kare mere ko")]),
blk(A, 441.9, 456.0, 1.0, g="warm", sfx=[(452.0, "kawaii", -12)]),
AFML(),
blk(A, 513.0, 517.5, 1.0, g="warm"),
blk(A, 530.0, 541.5, 1.0, g="warm", cap=[L(534.9, 2.6, "utarte kaise hai is par?")], fun=[F(535.5, 2.5, 1.2)],
    sfx=[(536.0, "bruh", -10)]),
blk(A, 552.0, 566.5, 1.0, g="warm", fun=[F(556.8, 1.8, 1.25)], cap=[S(556.8, 2.4, "HOW DO YOU GET OFF THIS?!")],
    sfx=[(558.8, "oof", -9)]),
blk(A, 566.5, 612.5, 1.0, g="warm", cap=[L(576.2, 3.2, "aaj zyada cutscenes nahi daalunga"), G(594.2, 2.6, "in love with this game")],
    sfx=[(594.2, "kawaii", -12)], meme=[(612.5, "Hey-I-have-seen-this-one-this-is-a-classic.mp4", -6)]),
blk(A, 614.5, 632.0, 1.0, g="warm", fun=[F(627.4, 2.8, 1.25)], cap=[S(627.4, 2.8, "*STILL* CAN'T GET OFF")], sfx=[(630.0, "crickets", -12, 2.5)]),
blk(A, 633.0, 642.0, 1.0, g="warm", cap=[L(633.4, 2.4, "mujhe utarna sikha do please koi")],
    vec=[(637.4, 2.0, "hand_clap", 1180, 420, 640)], sfx=[(637.5, "tada", -14)]),
blk(A, 658.0, 684.85, 1.0, g="warm", nosnap=True, cap=[L(675.5, 6.0, "yeh music, yeh serenity, yeh world... kya baat hai")]),
# 3 · cat gossip, level-17 players, bear
blk(A, 717.25, 771.0, 1.0, g="warm", fx=["ink3"], fun=[F(735.6, 3.4, 1.22)],
    cap=[L(753.3, 1.7, "inn log cat se bak#### kar rahe hai"), L(764.5, 2.6, "mujhe nahi karna, main chala main mission karne")],
    sfx=[(735.7, "boing", -11), (739.0, "goofy", -13), (749.4, "huh", -12)],
    pip=[(724.0, "kid-laughing-in-a-car.mp4", 2.0, "tr", -14)]),
blk(A, 771.5, 778.0, 1.0, g="warm", fun=[F(772.7, 4.3, 1.32)], cap=[S(773.8, 3.0, "17 LEVEL KE PLAYERS... *MUMMY*")],
    sfx=[(777.0, "faah", -9)], meme=[(778.0, "Arey-Maiya-Wo-Kaa-Dekh-Liyo.mp4", -6)]),
blk(A, 783.0, 800.0, 1.0, g="warm", fx=["hit"], cap=[S(784.2, 2.0, "AUR KARO #### PANGA")], sfx=[(786.4, "boom2", -10)]),
blk(A, 815.0, 846.0, 1.0, g="warm", cap=[L(820.7, 1.8, "kaise lada tu mujhse")], fun=[F(833.3, 3.0, 1.3, 0.5, 0.4)],
    sfx=[(833.3, "slap", -9), (836.0, "goofy", -12)], vec=[(833.4, 1.6, "hand_slap", 1250, 380, 600)],
    meme=[(846.0, "Oh-Bhai-Maaro-Mujhe-Maaro.mp4", -6)]),
blk(A, 866.0, 875.0, 1.0, g="warm", cap=[S(867.8, 2.8, "AAJ TO *KHATAM* KAR DENGE")], sfx=[(866.8, "rizz", -14)]),
blk(A, 884.0, 912.0, 1.0, g="warm", cap=[L(896.3, 6.0, "8806... yeh paanch billion ki xp"), S(904.6, 4.0, "5 BILLION KO *KUCH SAMAJHTE NAHI?*")],
    fun=[F(904.6, 4.0, 1.28)], sfx=[(897.5, "kaching", -12), (904.6, "WHAT", -11), (908.6, "bruh", -11)]),
blk(A, 929.0, 937.0, 1.0, g="warm", sfx=[(934.5, "yeehaw", -15, 1.5)]),
blk(A, 942.5, 990.0, 1.0, g="gold", fx=["flash"], cap=[HUD(962.0, 3.0, "WILD BEAR APPEARED"), (964.0, 3.2, "", "img:bhalu"),
    L(979.9, 3.0, "main pitna nahi chahunga bhalu bhai")],
    fun=[F(979.9, 3.0, 1.25)], keep=[(961.5, 967.4)], sfx=[(962.0, "WHAT", -12), (964.0, "pop", -12), (982.0, "ohno", -12, 2.5)]),
blk(A, 1001.5, 1013.0, 1.0, g="gold", fun=[F(1004.3, 6.4, 1.25)],
    cap=[(1004.5, 6.0, "BHALU KA *BHALA* BANA DIYA", "glow_side"), L(1010.9, 1.9, "aaj hamare video ka title yahi rahega")],
    sfx=[(1006.8, "boom2", -10)], pip=[(1006.6, "Salman-Khan-Laughing.mp4", 3.8, "br", -8)],
    meme=[(1013.0, "Crowd-Clapping-meme-video.mp4", -6)]),
blk(A, 1020.0, 1036.0, 1.0, g="gold", cap=[L(1021.2, 5.8, "main maan raha hu... lekin iska matlab yeh nahi ki tum woh karoge"),
    L(1032.6, 3.2, "basically main apni galat samay pe kya kar raha hu")], fun=[F(1021.2, 5.8, 1.2)],
    sfx=[(1027.2, "huh", -10)], meme=[(1027.4, "Kya-Baat-Kar-Raha-Hai.mp4", -6)]),
# 4 · bandits, ignoring NPCs, hollow peak, main quest
blk(A, 1081.5, 1147.5, 1.0, g="gold", fx=["tear"], fun=[F(1082.0, 7.9, 1.25), F(1141.1, 4.8, 1.22)],
    cap=[L(1082.0, 7.8, "aaj to aisa bhaitreen kaam karenge... aisa bhaitreen maarunga"), S(1119.4, 2.2, "YE *PEL DO* PEL DO"),
         G(1134.9, 2.2, "divine power tagda hai"), L(1141.1, 4.7, "ise lagta hai humein haal dega... or bhai")],
    sfx=[(1083.8, "rizz", -12), (1119.4, "horn", -14, 1.5), (1134.9, "kawaii", -12), (1143.2, "WHAT", -11)],
    pip=[(1104.0, "yeah-boi.mp4", 1.6, "tl", -10)]),
blk(A, 1150.5, 1160.0, 1.0, g="gold", cap=[L(1151.5, 8.2, "ghode se travel nahi karna chahiye... humein kya farak padta hai")],
    meme=[(1160.0, "Kaisa-laga-mera-majak.mp4", -6)]),
blk(A, 1164.5, 1202.0, 1.0, g="gold", fun=[F(1194.2, 4.6, 1.22)], cap=[L(1165.3, 3.0, "yeh kaun aayi bhai, mujhe baat nahi karni"),
    S(1194.2, 4.4, "MUJHE *BAAT NAHI KARNI*")], sfx=[(1198.8, "bruh", -10)]),
blk(A, 1214.5, 1237.5, 1.0, g="gold", cap=[HUD(1218.5, 2.8, "HOLLOW PEAK"), L(1228.9, 5.0, "yeh to wahi jagah hai jo trailer mein dikhate hai")]),
blk(A, 1238.5, 1272.0, 1.0, g="gold", cap=[HUD(1239.0, 4.0, "MAIN QUEST: AUNT HAN'S ROOM"), L(1265.7, 3.5, "main jara fatak se bhaagna chalu karta hu")],
    fun=[F(1269.0, 3.0, 1.2)], sfx=[(1239.0, "pop", -13), (1269.2, "duck", -12)]),
ff(A, 1272.0, 1310.0, 10, g="gold"),
blk(A, 1593.0, 1606.0, 1.0, g="warm", fx=["ink5"], fun=[F(1594.3, 2.5, 1.2)], cap=[L(1594.3, 2.5, "i didn't know you can even climb a tree")],
    vec=[(1594.0, 2.2, "dot_up", 900, 120, 700)], sfx=[(1593.5, "jump", -12)]),
blk(A, 1697.0, 1712.0, 1.0, g="warm", fun=[F(1709.3, 2.6, 1.2)], cap=[L(1709.3, 2.6, "yeh wala part main daalunga nahi... but")],
    sfx=[(1711.0, "sus", -11)]),
blk(A, 1721.0, 1732.0, 1.0, g="warm", cap=[L(1724.1, 2.0, "ab hum naha lenge yahan par")], vec=[(1724.0, 2.0, "arrow_curve", 1250, 240, 520)]),
# 5 · OBS / headphone breakdown
blk(A, 1773.0, 1832.0, 1.0, g="warm", fx=["flash"], cap=[L(1773.1, 3.4, "ek minute guys, mera OBS thoda dikkat kar raha hai"),
    S(1790.0, 2.2, "\"EDITOR YEH PART *KAAT DO*\""), (1792.4, 2.6, "editor: nahi kaatunga", "glow_low"),
    L(1829.3, 2.4, "naye headphone bhi dila do yaar koi")],
    fun=[F(1789.3, 2.8, 1.3)], sfx=[(1792.2, "troll", -12, 2.4), (1829.5, "violin", -13, 2.2)],
    vec=[(1801.0, 4.0, "loading", 610, 420, 700)]),
blk(A, 1841.0, 1846.0, 1.0, g="warm", cap=[HUD(1841.2, 3.6, "1 KM FROM AUNT HAN'S ROOM")]),
ff(A, 1846.0, 1906.0, 8, g="warm"),
blk(A, 1907.0, 1916.0, 1.0, g="warm", fun=[F(1911.9, 3.4, 1.22)], cap=[S(1911.9, 3.3, "MUJHE KISI SE *BAAT NAHI KARNI*")], sfx=[(1915.0, "bruh", -11)]),
blk(A, 1929.0, 1941.0, 1.0, g="warm", cap=[L(1930.1, 4.6, "iske gharwalon ko pata hai kitni agility hai is bandi mein?")], sfx=[(1934.0, "sus", -12)]),
# 6 · Aunt Han's room, ambush, Killer Blade
blk(A, 1948.0, 1985.0, 1.0, g="night", fx=["ink"], cap=[HUD(1949.0, 3.0, "AUNT HAN'S ROOM"), L(1982.0, 2.0, "a broken mirror...")],
    sfx=[(1982.0, "xfiles", -16, 2.5)]),
blk(A, 1988.0, 2000.0, 1.0, g="night", vec=[(1989.0, 3.2, "loading", 610, 420, 700)], cap=[L(1988.9, 3.6, "sister ya brother ya relationship partner")], sfx=[(1990.0, "sus", -12)]),
blk(A, 2018.0, 2026.0, 1.0, g="night", cap=[L(2023.5, 2.4, "i guess we have to fight with them")]),
blk(A, 2052.0, 2064.0, 1.0, g="night", fun=[F(2058.9, 2.4, 1.2)], cap=[L(2058.9, 2.4, "mujhe nahi pata kya karna hai bhai")]),
blk(A, 2064.0, 2092.0, 1.0, g="night", cap=[L(2066.7, 2.0, "iske reflexes achhe hai bhai"), S(2085.7, 3.0, "DON'T SAY *SHAADI* KARNE WALI HAI")],
    fun=[F(2088.9, 2.4, 1.3)], sfx=[(2089.0, "fart", -14)], meme=[(2092.0, "Womenmemetemplate.mp4", -6)]),
blk(A, 2116.0, 2150.0, 1.0, g="night", fx=["flash"], cap=[HUD(2118.0, 3.0, "FIGHT ALONGSIDE YI DAO"), S(2144.3, 2.4, "EK DO BANDE *PEL DIYE*")],
    sfx=[(2145.8, "kill", -12)]),
blk(A, 2153.5, 2170.5, 1.0, g="night", fun=[F(2166.3, 3.6, 1.25)], cap=[L(2166.9, 3.2, "mera wifi disconnect kar raha hai... yeh main tumhe kyun bata raha hu")],
    sfx=[(2169.6, "crickets", -12, 2.5)]),
blk(A, 2190.0, 2205.0, 1.0, g="night", vec=[(2191.0, 4.0, "loading", 610, 420, 700)], cap=[L(2193.4, 4.0, "villain hai... but abhi hero banne ka kaam kar raha hai")]),
blk(A, 2263.0, 2292.0, 1.0, g="night", vec=[(2263.6, 4.0, "loading", 610, 420, 700)], cap=[HUD(2264.0, 3.0, "STEALTH MISSION"),
    L(2271.4, 2.0, "iski nazron mein nahi aana hai"), L(2284.8, 2.6, "hum iska peecha kyun kar rahe hai, mujhe nahi pata")],
    fun=[F(2270.8, 2.4, 1.22), F(2287.0, 2.6, 1.2)], sfx=[(2264.0, "xfiles", -15, 2.5), (2273.3, "crickets", -12, 2.4), (2289.7, "bong", -10)]),
blk(A, 2350.0, 2358.0, 1.0, g="night", fun=[F(2352.4, 4.0, 1.22)], cap=[L(2352.4, 3.8, "logon mein dimaag nahi kya? banda record kar raha hai")]),
blk(A, 2383.0, 2413.0, 1.0, g="night", fx=["ink3"], cap=[L(2386.3, 2.2, "yeh gate inhone khol diya"), HUD(2397.5, 3.5, "YI DAO: TRAPPED"),
    L(2397.9, 2.6, "yeh peeche ho gaya... aur humein door contraption hai")], sfx=[(2397.5, "hit", -12)],
    vec=[(2397.6, 2.2, "dot_down", 780, 180, 520)]),
blk(A, 2426.0, 2503.5, 1.0, g="night", fun=[F(2427.1, 4.0, 1.22), F(2438.7, 3.0, 1.2), F(2499.5, 3.2, 1.32)],
    cap=[S(2427.2, 4.0, "PLEASE *CONTRAPTION* MAT BOLNA"), L(2438.7, 3.0, "abe yeh idhar kyun aa raha hai mere paas"),
         L(2475.7, 3.0, "oh bhai bhai bhai bhai..."), L(2487.3, 3.0, "we will die... we have already died friends"),
         S(2500.2, 2.6, "GAME THODA *G###MARA* HAI")],
    sfx=[(2431.0, "bruh", -10), (2441.5, "huh", -11), (2488.0, "oof", -9), (2499.5, "boom2", -9)],
    meme=[(2503.5, "Gajab-bejjati-hai-yaar.mp4", -6)]),
blk(A, 2526.0, 2532.0, 1.0, g="night", cap=[S(2526.6, 2.4, "BIGGEST DRAWBACK IN THIS GAME")], sfx=[(2526.6, "winerr", -14)]),
blk(A, 2559.0, 2575.0, 1.0, g="night", cap=[L(2559.3, 3.6, "hum jalte-jalte aa gaye... kha lete hai, pee lete hai")]),
blk(A, 2606.0, 2618.5, 1.0, g="night", fun=[F(2615.8, 2.2, 1.25)], cap=[S(2615.8, 2.2, "MAIN INSAAN THODI HU!")], sfx=[(2611.4, "ohno", -12, 2.2)]),
blk(A, 2652.0, 2672.5, 1.0, g="night", cap=[S(2653.1, 2.4, "UPGRADE KAR DO BHAI *PLEASE*")], sfx=[(2656.6, "bruh", -11)]),
blk(A, 2678.5, 2693.0, 1.0, g="night", cap=[L(2682.0, 5.0, "please mujhe batao yahan se mujhe kya karna hai, time limited hai")]),
blk(A, 2707.0, 2715.0, 1.0, g="night", fun=[F(2709.2, 2.4, 1.2)], cap=[L(2709.2, 2.4, "yeh itna sensitive kyun hai mera controller")], sfx=[(2712.5, "bonk", -12)]),
blk(A, 2773.0, 2803.0, 1.0, g="night", fun=[F(2782.4, 7.6, 1.25)],
    cap=[L(2775.9, 5.6, "agar main mar gaya... wapis mar gaya"), S(2782.9, 7.0, "MAIN GAMES SIRF *MARNE* KE LIYE KHELTA HU?"),
         S(2798.3, 2.2, "WHAT THE #### BRO")], sfx=[(2789.9, "violin", -12, 2.6)],
    meme=[(2803.0, "Ek-Dum-Inhone-Waqt-Badal-Diya-Jazbaat-Badal-Diye-Zindagi-Badal-Di.mp4", -6)]),
blk(A, 2833.0, 2840.0, 1.0, g="night", cap=[L(2834.5, 3.2, "har chhoti si cheez se damage padne lagta hai")]),
AFML(),
blk(A, 2930.0, 2955.0, 1.0, g="night", cap=[L(2931.6, 4.0, "bhai mujhe yeh samjhao na, main kaise leke aau")], fun=[F(2951.6, 3.0, 1.25)],
    sfx=[(2951.8, "tada", -11)]),
blk(A, 2960.0, 2972.0, 1.0, g="night", cap=[HUD(2960.5, 3.0, "FLAME CONTRAPTION ✓")]),
blk(A, 2983.0, 3000.0, 1.0, g="night", vec=[(2994.4, 4.0, "loading", 610, 420, 700)], fun=[F(2988.0, 2.5, 1.28)],
    cap=[S(2988.0, 2.6, "BEWI KE *FAREBI*, BHAAG JA!"), L(2994.6, 3.0, "killer blade saath mein nahi to meri to killi ho jaati")],
    sfx=[(2990.1, "yeet", -11), (2998.0, "goofy", -13)]),
blk(A, 3011.0, 3037.0, 1.0, g="night", fun=[F(3022.6, 3.0, 1.3)], cap=[S(3022.8, 2.6, "WHAT THE #### BHAI"), L(3025.5, 3.2, "i am unable to do this")],
    sfx=[(3025.6, "damage", -12, 1.6)], meme=[(3037.0, "Oh-God-Ek-Baar-Dila-De.mp4", -6)]),
ff(A, 3045.0, 3160.0, 12, g="menu", cap=[(0.2, 3.0, "UPGRADES, TALENTS, GEAR...", "tag")]),
blk(A, 3172.0, 3196.0, 1.0, g="night", cap=[L(3190.4, 4.0, "yeh to wahi dragon wala mark hai jo part 1 mein dikha tha")]),
blk(A, 3279.0, 3292.0, 1.0, g="night", fun=[F(3281.3, 3.4, 1.3)], cap=[S(3281.3, 3.3, "HUM DONO EK HI BANDI PE KYUN HAI")], sfx=[(3285.0, "sus", -11)]),
blk(A, 3336.0, 3356.0, 1.0, g="night", fx=["hit"], cap=[G(3338.6, 2.8, "bhoot bana denge aaj"), L(3352.4, 3.0, "har######... ### lag jaati mere saath")],
    sfx=[(3338.0, "rizz", -13)]),
blk(A, 3361.0, 3383.0, 1.0, g="night", fun=[F(3374.5, 3.0, 1.22)], cap=[S(3374.5, 3.0, "BANDI SE *DUM LAGWA RAHA* HAI")], sfx=[(3377.5, "bruh", -10)]),
blk(A, 3389.0, 3400.0, 1.0, g="night", cap=[L(3391.9, 3.4, "yidao saale, yede yidao ke bachche")], sfx=[(3395.0, "bonk", -12)]),
blk(A, 3440.0, 3462.0, 1.0, g="night", cap=[L(3457.0, 2.0, "explore nahi de raha bhai")]),
blk(A, 3478.0, 3511.0, 1.0, g="night", fun=[F(3480.1, 3.0, 1.2)], cap=[S(3480.1, 3.0, "BAAR BAAR UPAR NEECHE KYUN, SIR?"), L(3504.0, 3.0, "ancient china mein itni mashakkat...")],
    sfx=[(3483.0, "boing", -12)]),
blk(A, 3529.0, 3545.0, 1.0, g="night", cap=[G(3542.7, 2.2, "band baja di aaj")], sfx=[(3542.7, "horn", -14, 1.4)]),
blk(A, 3554.0, 3585.0, 1.0, g="night", fun=[F(3574.7, 6.0, 1.2)], cap=[S(3576.7, 5.0, "ITITE LOG KO MAARNA PADEGA BHAI")], sfx=[(3582.5, "faah", -10)],
    pip=[(3576.0, "Are-Bete-Tujhe-Thakan-Nahi-Lag-Rahi-Kya.mp4", 3.2, "tr", -10)]),
# 7 · horse, ambush, rescue at the ruined temple, roof
blk(A, 3633.0, 3645.0, 1.0, g="cold", fx=["tear"], fun=[F(3637.3, 2.2, 1.2)], cap=[S(3637.3, 2.2, "WE HAVE TO KILL THIS *HORSE*")], sfx=[(3640.0, "huh", -10)]),
blk(A, 3677.0, 3802.5, 1.0, g="cold", cap=[L(3692.5, 2.4, "yeh charging kar gaya bhai"), L(3696.9, 2.6, "yeh to hum bacha lenge... mujhe nahi pata"),
    HUD(3705.0, 3.5, "AMBUSH! ENTER THE RUINED TEMPLE"), HUD(3751.0, 4.0, "RESCUE RUBY & BEARD GUANG"),
    L(3794.1, 3.0, "i'm just a merchant, no fighting skill")],
    fun=[F(3794.1, 3.0, 1.2)], sfx=[(3699.3, "badum", -11), (3705.0, "hit", -12), (3751.0, "pop", -13), (3797.0, "bruh", -11)]),
blk(A, 3803.0, 3907.2, 1.0, g="cold", cap=[HUD(3812.1, 3.0, "ENTER THE MAIN HALL"), L(3818.0, 2.5, "which one is main hall?"),
    S(3865.6, 2.6, "UPAR CHADH JAO *GANG*"), L(3881.2, 2.6, "yeh upar nahi jayegi, mujhe pata hai"),
    L(3898.8, 3.6, "jab main bhaag ke aa raha hu, tabhi iske upar chadh sakta hu"), G(3902.8, 2.2, "YES!")],
    fun=[F(3816.2, 2.4, 1.2)], fx=["fadeout"], sfx=[(3818.5, "huh", -12), (3876.0, "jump", -12), (3902.8, "tada", -11)]),
CT("baad mein...", 1.4),
]

# ───────────────────────── RECORDING B ─────────────────────────
BLOCKS_B = [
blk(B, 40.0, 66.0, 1.0, g="warm", fx=["ink"], cap=[HUD(41.0, 3.0, "BACK IN THE GAME")]),
AFML(),
blk(B, 139.4, 156.0, 1.0, g="cold", fun=[F(148.1, 7.5, 1.2)], cap=[L(148.1, 6.0, "yeh kuch to kar raha hai bhai... yeh paagal ho raha hai")],
    sfx=[(155.0, "nani", -12, 2.0)]),
blk(B, 157.5, 195.0, 1.0, g="cold", cap=[S(165.8, 2.6, "OH ####, YEH TO..."), HUD(171.0, 3.0, "BOSS: DALANG (A HORSE)"),
    L(191.5, 3.0, "bahut moti chamdi ka ghoda lag raha hai")],
    fun=[F(171.2, 5.0, 1.25)], sfx=[(171.2, "WHAT", -12)]),
blk(B, 205.0, 244.0, 1.0, g="cold", cap=[L(211.9, 7.0, "fights bahut hai is game mein, top fighting wali game hai")],
    sfx=[(227.0, "bonk", -12)], pip=[(234.0, "yeah-boi.mp4", 1.6, "tl", -10)]),
blk(B, 247.8, 283.0, 1.0, g="cold", cap=[S(263.1, 1.9, "I MEAN... *HARAM KE GHODE*"), L(265.0, 1.9, "sorry lol"),
    G(270.4, 3.0, "DALANG DEFEATED"), L(274.5, 6.0, "o o yeh paagal ho gaya... bhai yeh gussa kar raha hai")],
    fun=[F(263.0, 3.4, 1.35, 0.5, 0.4)], sfx=[(266.2, "badum", -11), (270.4, "tada", -12), (276.0, "WHAT", -11)]),
blk(B, 284.4, 290.5, 1.0, g="cold", cap=[L(286.0, 2.0, "humne dalang bhai ko itna maara to...")]),
blk(B, 312.4, 341.0, 1.0, g="cold", cap=[S(314.0, 4.0, "DONO *FUSE* HO GAYE"), G(320.5, 3.0, "MYSTIC DALANG"), L(337.7, 2.4, "dalang bhai chhalang maar ke...")],
    fun=[F(337.4, 3.0, 1.3)], sfx=[(314.0, "nani", -12, 2.0), (320.5, "boom", -14), (340.4, "ohno", -12, 2.0)],
    meme=[(341.0, "Arey-Maiya-Wo-Kaa-Dekh-Liyo.mp4", -6)]),
blk(B, 383.0, 433.0, 1.0, g="cold", fx=["flash"], cap=[S(383.5, 1.8, "OYE OYE OYE!"), L(385.5, 2.0, "mujhe yeh use karna chahiye"),
    S(395.1, 3.0, "DALANG BHAI, *MAINE AAPKO MAARA*"), L(400.0, 4.5, "aap mere gharwalon ko kuch nahi karoge"), L(422.5, 2.4, "dalang i'm sorry"),
    L(429.5, 2.8, "dialogue khatam nahi hai lol")], fun=[F(428.3, 4.0, 1.22)], sfx=[(383.5, "boing", -12), (395.1, "hit", -12), (431.0, "badum", -12)],
    meme=[(433.0, "Kya-Bola-Tune.mp4", -6)]),
blk(B, 433.0, 476.5, 1.0, g="cold", cap=[HUD(441.2, 3.0, "AUNT HAN ARRIVES"), S(451.3, 1.8, "MYSTERY HAI... AUR *MYSTERY* HAI"),
    S(463.5, 2.6, "AB JAAKE THODA *KHOON* MILA")],
    fun=[F(451.3, 1.8, 1.3), F(463.5, 2.9, 1.25)], sfx=[(441.2, "xfiles", -15, 2.5), (452.9, "huh", -11), (466.4, "rizz", -12)]),
blk(B, 479.0, 521.5, 1.0, g="cold", cap=[L(486.5, 3.5, "kuch to gadbad hai, mujhe aisa feel ho chuka hai"), S(506.5, 3.0, "GUSSA KAR RAHI HAI BHAI"),
    L(515.5, 5.5, "lol bhai yeh to sab karte hai, bade hoke bhi")], fun=[F(515.5, 5.5, 1.2)], sfx=[(491.8, "xfiles", -15, 2.0), (521.0, "goofy", -12)]),
AFML(),
blk(B, 576.0, 590.0, 1.0, g="warm", fx=["tear"], cap=[S(580.9, 4.0, "*DELUSIONAL*-ITY DIKHA RAHI HO")], sfx=[(588.5, "bruh", -10)]),
blk(B, 632.0, 681.0, 1.0, g="warm", cap=[L(668.7, 3.2, "lend him the jar vs give him a jar?")], fun=[F(668.7, 3.2, 1.22)],
    sfx=[(672.0, "huh", -10)], vec=[(669.0, 2.0, "dot_down", 600, 300, 700)]),
blk(B, 705.5, 741.0, 1.0, g="warm", cap=[S(718.6, 3.6, "PITIFUL... AUR SUNDAR BHI"), L(724.5, 1.4, "interesting..."),
    L(730.8, 6.0, "ab bhaag ja bhai... mera controller ya to kharab hai ya kuch aur scene hai")],
    sfx=[(724.5, "sus", -10)], fun=[F(733.0, 4.0, 1.2)]),
blk(B, 745.0, 769.0, 1.0, g="warm", cap=[S(746.4, 2.4, "KYA *TOD* DIYA HUMNE?"), L(763.3, 3.6, "i'm completely clueless about this thing yaar")],
    sfx=[(748.4, "boom2", -11)]),
AFML(),
blk(B, 869.0, 904.0, 1.0, g="warm", cap=[L(871.2, 2.2, "shu mar chuka hai yahan par"), S(900.5, 2.0, "JJ BHAI. YES, JJ BHAI.")], sfx=[(900.6, "thug", -14, 2.5)]),
blk(B, 911.5, 927.0, 1.0, g="warm", cap=[L(912.0, 3.0, "ya to iska koi purana pyaar hai"), S(922.9, 3.5, "ISKI *NASEIN* TOD DI HAI")], sfx=[(912.0, "kawaii", -13), (926.0, "bruh", -11)]),
blk(B, 947.0, 972.0, 1.0, g="warm", cap=[L(961.0, 3.6, "har 5 minute mein aa jayegi, mujhe remove nahi karna")]),
ff(B, 972.0, 1013.0, 6, g="menu"),
blk(B, 1013.0, 1031.0, 1.0, g="warm", vec=[(1021.2, 2.8, "loading", 610, 420, 700)], cap=[HUD(1017.3, 3.0, "NEW FEATURE: GUILD"),
    L(1024.6, 4.2, "itna kuch hai to guild bhi hogi... kitti load hai yaar")]),
blk(B, 1153.5, 1182.0, 1.0, g="warm", fx=["ink3"], cap=[L(1173.5, 5.2, "dekho mujhe naam nahi pata iska, so bear it with me")], fun=[F(1173.5, 5.2, 1.2)],
    sfx=[(1179.3, "crickets", -12, 2.2)]),
blk(B, 1240.0, 1283.0, 1.0, g="warm", cap=[L(1259.7, 5.6, "yeh bandi to 16 saal ki hai... nahi 19 saal ki"), S(1280.0, 2.6, "I DON'T KNOW WHAT'S GOING ON")],
    fun=[F(1268.9, 4.6, 1.25), F(1280.0, 2.6, 1.25)], sfx=[(1269.2, "huh", -10), (1273.0, "what", -12), (1282.0, "huh", -11)],
    meme=[(1283.0, "Ghajini-Forgetting.mp4", -6)]),
blk(B, 1291.0, 1321.5, 1.0, g="warm", cap=[L(1291.5, 2.6, "yeh paagal ho rahi hai"), L(1299.1, 2.6, "arey main kyun nahi bol paa raha")],
    sfx=[(1300.0, "huh", -12)]),
blk(B, 1326.5, 1331.0, 1.0, g="warm", fun=[F(1327.5, 3.2, 1.22)], cap=[S(1327.5, 3.2, "BADA SAWAAL, CHHOTI SI BACHCHI SE")], sfx=[(1330.7, "bruh", -11)]),
blk(B, 1364.5, 1405.0, 1.0, g="warm", fx=["flash"], cap=[L(1368.3, 9.0, "yeh wahi jagah hai jahan se hamari main story chalu hui thi"),
    S(1381.4, 2.0, "YIDAO ####"), L(1385.0, 2.0, "yidao ab leta hua hai")], fun=[F(1381.0, 2.6, 1.3)], sfx=[(1383.5, "boom2", -10)]),
blk(B, 1423.0, 1446.5, 1.0, g="warm", cap=[S(1433.7, 5.0, "DAMN BHAI, JHOOTH BOL RAHA THA")], sfx=[(1438.0, "sus", -11)]),
blk(B, 1543.5, 1588.0, 1.0, g="warm", cap=[L(1567.2, 5.4, "koi bhi hero jo hai... tough arrow se darta hoga bhai"), G(1575.9, 4.0, "socho socho betu")],
    fun=[F(1575.9, 3.0, 1.22)], sfx=[(1572.6, "badum", -11)], pip=[(1576.2, "Samajh-Rahe-Ho-Harsh-Beniwal.mp4", 2.7, "tr", -10)]),
blk(B, 1602.5, 1629.0, 1.0, g="warm", cap=[L(1627.4, 1.8, "brother, what the #### is she doing?")], fun=[F(1625.4, 3.0, 1.25)], sfx=[(1628.5, "WHAT", -11)]),
blk(B, 1651.0, 1663.0, 1.0, g="warm", fun=[F(1659.6, 2.6, 1.2)], cap=[S(1659.6, 2.6, "KITTI *BAATCHEET* KARWATE HAI YAAR")], sfx=[(1662.0, "bruh", -11)]),
blk(B, 1677.0, 1699.0, 1.0, g="warm", cap=[L(1683.3, 2.4, "abhi iska dil tod rahi hai"), S(1696.8, 1.8, "PLEASE BAND KARO")], sfx=[(1683.3, "violin", -13, 2.4)]),
blk(B, 1739.0, 1773.5, 1.0, g="warm", cap=[L(1739.0, 3.6, "alright to bhai... kya bolna tha"), L(1769.7, 3.2, "arey nahi yaar, crazy she bhai")],
    fun=[F(1739.0, 3.6, 1.2)], sfx=[(1742.7, "crickets", -13, 2.0)]),
blk(B, 1816.5, 1862.0, 1.0, g="warm", fx=["fadeout"], cap=[HUD(1834.6, 4.0, "NEXT: BREAKTHROUGH"),
    L(1846.3, 3.0, "i know is video mein kuch zyada nahi tha"), (1855.3, 4.0, "LIKE · SHARE · SUBSCRIBE", "glow_low")],
    vec=[(1855.4, 3.0, "like", 820, 560, 300)], sfx=[(1855.4, "pop", -12)]),
card("WHERE WINDS MEET\nEPISODE 4 SOON", dur=3.0, style="title"),
]

def merge_touching(blocks):
    out = []
    for b in blocks:
        p = out[-1] if out else None
        if p and p.get("kind") == "blk" and b.get("kind") == "blk" and p["src"] == b["src"] and b["a"] < p["b"] + 0.3:
            for k, v in b.items():
                if isinstance(v, list) and k != "fx": p[k] = p.get(k, []) + v
            p["fx"] = p.get("fx", []) + [f for f in b.get("fx", []) if f in ("fadeout", "flashout")]
            p["b"] = max(p["b"], b["b"]); continue
        out.append(b)
    return out
BLOCKS_A, BLOCKS_B = merge_touching(BLOCKS_A), merge_touching(BLOCKS_B)

# ── "woah" counter: every "wo wo / oye oye / whoa" run in the kept footage gets an incrementing  WOAH xN  badge ──
WOAH = {"वो", "वह", "ओ", "ओए", "oye", "whoa", "woah", "वोव", "वाओ", "wow", "ओव", "वाउ"}
def add_counter(blocks):
    W = {s: json.load(open(os.path.join(EP, "work", f"tr{s}", "words.json"), encoding="utf-8")) for s in "AB"}
    n = 0
    for b in blocks:
        if b.get("kind") != "blk": continue
        ws = [w for w in W[b["src"]] if b["a"] <= w[0] < b["b"]]
        i = 0
        while i < len(ws):
            j = i
            norm = lambda w: re.sub(r"[^\wऀ-ॿ]", "", w[2]).lower()
            while j + 1 < len(ws) and norm(ws[j]) in WOAH and norm(ws[j + 1]) in WOAH and ws[j + 1][0] - ws[j][1] < 0.7: j += 1
            run = ws[i:j + 1]
            if len(run) >= 2 and norm(ws[i]) in WOAH and (len(run) >= 3 or norm(ws[i]) != "वह"):
                n += 1; b.setdefault("cap", []).append((run[0][0], 1.8, f"WOAH x{n}", "counter")); i = j + 1
            else: i += 1
    return n
WOAH_COUNT = add_counter(BLOCKS_A + BLOCKS_B)
EDL = expand(TEASER + BLOCKS_A + BLOCKS_B)

if __name__ == "__main__":
    from engine import seg_frames, FPS
    tot = sum(seg_frames(s) for s in EDL) / FPS
    print(len(EDL), "segments,", round(tot / 60, 2), "min; woah counter:", WOAH_COUNT)
    for blocks in (BLOCKS_A, BLOCKS_B):
        prev = None
        for b in blocks:
            if b.get("kind") != "blk": continue
            if prev and b["a"] < prev["b"] - 0.01: print("OVERLAP", prev["src"], prev["a"], prev["b"], "->", b["a"], b["b"])
            for key in ("cap", "sfx", "meme", "vec", "fun", "pip", "freeze"):
                for x in b.get(key, []):
                    if not (b["a"] - 0.01 <= x[0] <= b["b"] + 0.01): print("ANCHOR OUTSIDE", key, b["src"], b["a"], b["b"], x[:3])
            prev = b
