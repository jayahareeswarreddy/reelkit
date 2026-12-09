"""Start a new video from the template.
usage:  python <skill dir>/new_video.py <folder-name> "<Topic Title>"     (run it from your videos folder)
e.g.    python ~/.claude/skills/reelkit/new_video.py precision-recall "Precision vs Recall"
Creates ./<folder-name>/ with script.py, voice.py, build.py ready to edit; they import the kit from this skill.
"""
import pathlib, re, sys

HERE = pathlib.Path(__file__).resolve().parent


def main():
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    name, title = sys.argv[1], sys.argv[2]
    dest = pathlib.Path.cwd() / name
    if dest.exists():
        raise SystemExit(f"{dest} already exists")
    dest.mkdir()
    words = title.upper().split()
    half = (len(words) + 1) // 2
    subs = {"__TITLE__": title, "__TOPIC__": title.lower(), "__topic__": title.lower().split()[0],
            "__TOP1__": " ".join(words[:half]), "__TOP2__": " ".join(words[half:]) or " ",
            "__KIT__": str(HERE).replace("\\", "/"),
            "__OUT__": re.sub(r"[^A-Za-z0-9]+", "_", title).strip("_")}
    for f in ("script.py", "voice.py", "build.py"):
        s = (HERE / "template" / f).read_text(encoding="utf-8")
        for k, v in subs.items():
            s = s.replace(k, v)
        (dest / f).write_text(s, encoding="utf-8")
    print(f"created {dest}\nnext: edit voice.py SCRIPT -> python voice.py -> write scenes in script.py "
          f"-> python build.py draft (check build/contact.png) -> python build.py final")


main()
