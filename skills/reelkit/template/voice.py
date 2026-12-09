"""Voiceover: one continuous take (reelkit: kit/voice.py) -> audio/*.wav + timings.json
Scene keys must match the Beat classes in script.py (KEY = "S1_Idea", ...)."""
import pathlib, sys
sys.path.insert(0, r"__KIT__")  # the reelkit skill folder
from kit.voice import run

SCRIPT = {
    "S0_Intro": "Meet the topic: a first sentence that names it, in new words every reel.",
    "S1_Idea": "The real life analogy, then one example.",
    "S2_Light": "The technical definition, on a real screen.",
    "S3_End": "Now, a question for you. The case to solve. A, B or C? Tell me in the comments.",
}

if __name__ == "__main__":
    run(SCRIPT, __file__)
