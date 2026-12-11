"""Voice-over: one take (edge-tts AndrewNeural, +0%), cut per scene -> audio/*.wav + timings.json, then the Whisper pronunciation check.
Rules: the FIRST sentence is a question that names the topic (new form every reel, see openings_endings.md); one idea per sentence;
explain every technical word on the spot; the last scene asks the viewers a question. Fix every pronunciation flag before rendering."""
import sys
sys.path.insert(0, r"__SKILL__")
from kit.voice import run

SCRIPT = {
    "S0_Intro": "What actually is this template? It's the starting point for every new reel.",
    "S1_Chat": "A chat scene shows the before, with a red cross. Then the after, with a green tick.",
    "S2_Source": "A paper scene shows a real source. Here, a number counts up to forty five percent.",
    "S3_End": "Now a question for you. Which scene will you use first? Comment A, B or C.",
}

if __name__ == "__main__":
    run(SCRIPT, __file__)
