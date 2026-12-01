"""Short 2: LEVEL 15 KE BANDE?! Format: funny moment. Cold open on "HUH? What is this?", rewind to the Killer Blade
pump-up, the run, the reveal."""
from shortbase import *

OUT = os.path.join(SHORTS, "WWM_EP4_SHORT_02_LEVEL_15_KE_BANDE.mp4")
RANGES = [(2689.6, 2692.0),
          (2667.35, 2678.5), (2681.75, 2685.8), (2687.95, 2689.6), (2698.9, 2703.1)]
SHOTS = [
    dict(a=2689.6, b=2690.6, z=(1.25, 1.32), shake=12), dict(a=2690.6, b=2692.0, z=(1.10, 1.12)),
    dict(a=2667.35, b=2672.0, z=(1.00, 1.05)), dict(a=2672.0, b=2678.5, z=(1.12, 1.16)),
    dict(a=2681.75, b=2685.8, z=(1.00, 1.06)), dict(a=2687.95, b=2689.6, z=(1.15, 1.18)),
    dict(a=2698.9, b=2700.7, z=(1.05, 1.10)), dict(a=2700.7, b=2703.1, z=(1.28, 1.36), shake=10),
]
CAPS = [
    (2689.7, 2690.5, "*HUH?*"), (2691.1, 2691.9, "what is this?"),
    (2667.4, 2668.6, "so now we fight *killer blade*"), (2670.8, 2672.0, "okay let's go"),
    (2672.0, 2674.0, "keep up, let's go killer blade"), (2674.1, 2676.6, "*bhaijaan* hai hamare"),
    (2677.8, 2678.4, "all right"), (2681.8, 2682.8, "okay we have to run here"), (2684.4, 2685.7, "oh *let's run!*"),
    (2688.0, 2689.6, "this is what we've done"), (2698.9, 2700.6, "woh woh woh woh"),
    (2700.7, 2702.9, "yeh *15 LEVEL* ke bande hain literally"),
]
CARDS = [
    dict(kind="title", t0=2689.6, t1=2692.0, y=150, lines=[GAME, "LEVEL 15 KE BANDE?! \U0001F62D"]),
    dict(kind="pill", t0=2667.35, t1=2670.0, y=170, text="⏪ 20 seconds earlier..."),
    dict(kind="pill", t0=2700.7, t1=2703.1, y=170, text="\U0001F4C8 me: level 3   them: level 15"),
    endcard(),
]
FLASH = [2689.6, 2667.35, 2700.7, ("end", 0.0)]
SFX = [
    (2689.7, sfx("20_Confused_Cat_HUH.mp3"), -8, None),
    (2667.35, sfx("whooshes_transitions/Fast_whoosh_transition_mk1490.mp3"), -12, None),
    (2684.6, sfx("07_Run_Dramatic_Drop.mp3"), -12, 2.4),
    (2700.75, sfx("02_Emotional_Damage_Auughhh.mp3"), -8, None),
    (("end", 0.0), sfx("cinematic_impacts/Drum_deep_impact_mk563.mp3"), -10, None),
]
