"""Build (reelkit: kit/build.py).  usage: python build.py draft | final [--skip-render]"""
import pathlib, sys
sys.path.insert(0, r"__KIT__")  # the reelkit skill folder
from kit.build import main

KEY_TERMS = {"__topic__"}   # words shown in colour in the captions (lower case)

if __name__ == "__main__":
    main(__file__, "__OUT__", KEY_TERMS)
