"""Check that this machine can build reelkit videos.   usage: python doctor.py
Prints one line per requirement and exits 1 if anything required is missing."""
import importlib, pathlib, shutil, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
ok = True


def line(good, what, fix=""):
    global ok
    ok &= good or not fix.startswith("required")
    print(f"  {'OK ' if good else 'NO '} {what}" + ("" if good else f"   -> {fix}"))


print("reelkit doctor")
line(sys.version_info >= (3, 9), f"Python {sys.version.split()[0]}", "required: Python 3.9+")
for exe in ("ffmpeg", "ffprobe"):
    line(shutil.which(exe) is not None, exe, "required: install ffmpeg and put it on PATH (https://ffmpeg.org)")
if shutil.which("ffmpeg"):
    filters = subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True).stdout
    line(" ass " in filters, "ffmpeg built with libass (burns the captions)", "required: use an ffmpeg build with libass")
for mod, pip in (("manim", "manim"), ("edge_tts", "edge-tts"), ("PIL", "Pillow"), ("numpy", "numpy")):
    try:
        importlib.import_module(mod)
        line(True, f"python package {pip}")
    except Exception:
        line(False, f"python package {pip}", f"required: pip install {pip}")
for f in ("Montserrat[wght].ttf", "InstrumentSerif-Italic.ttf"):
    line((HERE / "assets" / "fonts" / f).exists(), f"caption font {f}", "required: restore assets/fonts from the repo")
try:
    sys.path.insert(0, str(HERE))
    import manimpango
    from kit.style import MONO, UI
    have = set(manimpango.list_fonts())
    for name, var in ((MONO, "REELKIT_MONO_FONT"), (UI, "REELKIT_UI_FONT")):
        line(name in have, f"scene font '{name}'", f"optional: install it or set {var} to a font you have")
except Exception as e:  # manim missing is already reported above
    print(f"  --  scene fonts not checked ({type(e).__name__})")
line(shutil.which("latex") is not None, "LaTeX (only for MathTex)", "optional: install MiKTeX / TeX Live for MathTex")
print("ready" if ok else "fix the NO lines marked required, then run again")
sys.exit(0 if ok else 1)
