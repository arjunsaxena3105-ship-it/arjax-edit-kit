# sound effects: short name -> file in sfx/ (without .mp3). Neutral examples; register your own (see docs/ASSETS.md).
SFX = {"boom": "01_Boom", "scratch": "02_Record_Scratch", "badum": "03_Drum_Sting", "run": "04_Run_Riser",
       "fail": "05_Fail", "bonk": "06_Bonk", "aww": "07_Crowd_Aww", "wow": "08_Wow", "boing": "09_Boing",
       "tada": "10_Tada", "laugh": "11_Laugh", "crickets": "12_Crickets"}
VSFX_F = {"whoosh": "whoosh.mp3", "woosh": "woosh_soft.mp3", "pop": "pop.mp3", "flashsnd": "camera_flash.wav",
          "trans": "transition.mp3", "shutter": "shutter.wav", "riser": "riser.wav", "glitch": "glitch.mp3",
          "click": "click.mp3", "typing": "typing.mp3"}
try:   # your own tables from assets_local.py (git-ignored), if present
    import assets_local as _L
    SFX = getattr(_L, "SFX", SFX); VSFX_F = getattr(_L, "VSFX_F", VSFX_F); MK = getattr(_L, "MK", MK)
except ImportError:
    pass
