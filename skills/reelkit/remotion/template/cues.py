"""Sound effects per scene, timed to spoken words. (sound, seconds into the scene, gain[, pitch]).
pop = something appears, tick = typing / a step, whoosh = a scene or big move, chime = the payoff, thud = a failure, flip = a label changes.
Run by rv.py draft/final; or alone: python cues.py"""
import sys
sys.path.insert(0, r"__SKILL__")
from kit.rvmix import Timings, mix

T = Timings(__file__)
w = T.w
F = 1 / 30  # one frame

CUES = {
    "S0_Intro": [("thud", 0.03, 0.7), ("pop", w("S0_Intro", "template") - 0.07, 1.0, 1.1), ("chime", w("S0_Intro", "it's"), 0.8), ("whoosh", w("S0_Intro", "starting") - 0.2, 0.6)],
    "S1_Chat": [("whoosh", 0.0, 0.7), ("pop", w("S1_Chat", "before") - 0.2, 0.7), ("thud", w("S1_Chat", "cross"), 0.9), ("pop", w("S1_Chat", "after") - 0.13, 0.7), ("chime", w("S1_Chat", "tick"), 0.8)],
    "S2_Source": [("whoosh", 0.0, 0.9, 0.8), ("pop", w("S2_Source", "paper") - 0.2, 0.8), ("thud", w("S2_Source", "forty"), 0.8)],
    "S3_End": [("whoosh", w("S3_End", "which") - 0.2, 0.8), ("pop", w("S3_End", "a", 1) - 0.13, 0.7), ("pop", w("S3_End", "b") - 0.13, 0.7, 1.1), ("pop", w("S3_End", "c") - 0.13, 0.7, 1.2)]
              + [("tick", w("S3_End", "comment") + (4 + 3 * i) * F, 0.35, 1 + 0.03 * i) for i in range(11)],
}

if __name__ == "__main__":
    mix(__file__, CUES)
