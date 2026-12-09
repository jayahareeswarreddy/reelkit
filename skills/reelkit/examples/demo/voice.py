"""Voiceover: one continuous take (reelkit: kit/voice.py) -> audio/*.wav + timings.json
Scene keys must match the Beat classes in script.py (KEY = "S1_Idea", ...)."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))  # the reelkit skill folder
from kit.voice import run

SCRIPT = {
    "S0_Intro": "Meet reelkit: write a script, get a finished explainer reel.",
    "S1_Voice": "You write the narration. One take comes back, with every word timed.",
    "S2_Sync": "Scenes wait for those words, on real screens, while captions build as you speak.",
    "S3_End": "Now, a question for you. What should the next reel explain? Tell me in the comments.",
}

if __name__ == "__main__":
    run(SCRIPT, __file__)
