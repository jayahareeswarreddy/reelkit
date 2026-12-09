"""Build (reelkit: kit/build.py).  usage: python build.py draft | final [--skip-render]"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))  # the reelkit skill folder
from kit.build import main

KEY_TERMS = {"reelkit", "timed", "captions", "question"}   # words shown in colour in the captions (lower case)

if __name__ == "__main__":
    main(__file__, "Reel_Kit", KEY_TERMS)
