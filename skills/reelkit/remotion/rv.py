"""One command per step for a Remotion explainer reel (reelkit).

  python rv.py new <folder> "<Topic Title>"   scaffold <projects>/<folder> from the template (fonts + node_modules)
  python voice.py                              (in the project) record the one-take voice -> audio/ + timings.json
  python rv.py draft                           (in the project) timings -> rv/src, type-check, sound mix, 0.4x render, contact sheet
  python rv.py final <Readable-Name>           (in the project) cover still, full render, mux (cover embedded), verify
  python rv.py publish <Readable-Name>         (in the project) copy the final MP4 to <projects>/Finished-Videos
  python rv.py gallery                         render the component gallery to <skill>/media/gallery.png
  python rv.py check                           (in the project) type-check only
Project commands find the project from the current folder (or pass --dir <project>).

Optional environment variables:
  REELKIT_PROJECTS      where `new` creates projects (default: the current folder)
  REELKIT_FINISHED      where `publish` copies finals (default: <projects>/Finished-Videos)
  REELKIT_NODE_MODULES  one shared Remotion install (a folder NAMED node_modules) that every project links to,
                        instead of `npm install` per project (~400 MB each)
  REELKIT_TMP           temp folder for Remotion (e.g. on a roomier drive)
"""
import json, os, pathlib, re, shutil, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent          # <skill>/remotion
SKILL = HERE.parent
TEMPLATE = HERE / "template"
FONTS = SKILL / "assets" / "fonts"
ROOT = pathlib.Path(os.environ.get("REELKIT_PROJECTS") or pathlib.Path.cwd())
# must be named node_modules: Node resolves the link to its real path and finds packages from there
SHARED_NM = pathlib.Path(os.environ["REELKIT_NODE_MODULES"]) if os.environ.get("REELKIT_NODE_MODULES") else None
FINISHED = pathlib.Path(os.environ.get("REELKIT_FINISHED") or ROOT / "Finished-Videos")
TMP = os.environ.get("REELKIT_TMP", "")
COVER_S, TAIL_F = 0.6, 24
RV_FILES = ["package.json", "tsconfig.json", "remotion.config.ts", "src"]
TOP_FILES = ["voice.py", "cues.py", "facts.md"]


def env():
    e = dict(os.environ)
    if TMP and pathlib.Path(TMP).exists():
        e["TMP"] = e["TEMP"] = TMP
    return e


def sh(cmd, cwd, **kw):
    print("$", " ".join(str(c) for c in cmd))
    return subprocess.run([str(c) for c in cmd], cwd=cwd, env=env(), check=True, **kw)


def npx():
    p = shutil.which("npx.cmd") or shutil.which("npx")
    if not p:
        raise SystemExit("npx not found: install Node.js")
    return p


def link_node_modules(rv):
    nm = rv / "node_modules"
    if nm.exists():
        return
    if SHARED_NM is None:   # no shared install: a normal per-project install
        npm = shutil.which("npm.cmd") or shutil.which("npm")
        if not npm:
            raise SystemExit("npm not found: install Node.js 18+")
        sh([npm, "install", "--no-audit", "--no-fund"], rv)
        return
    if not (SHARED_NM / "remotion").exists():
        raise SystemExit(f"REELKIT_NODE_MODULES has no Remotion install: {SHARED_NM}\n"
                         f"  fix: npm install in any project, then move its node_modules there")
    if os.name == "nt":
        subprocess.run(["cmd", "/c", "mklink", "/J", str(nm), str(SHARED_NM)], check=True, capture_output=True)
    else:
        nm.symlink_to(SHARED_NM, target_is_directory=True)
    print("node_modules ->", SHARED_NM)


def project(args):
    if "--dir" in args:
        i = args.index("--dir"); d = pathlib.Path(args[i + 1]); del args[i:i + 2]
    else:
        d = pathlib.Path.cwd()
    for p in [d, *d.parents]:
        if (p / "voice.py").exists() and (p / "rv").is_dir():
            return p.resolve()
    raise SystemExit(f"not inside a reel project (no voice.py + rv/ above {d})")


# ---------------------------------------------------------------- new
def cmd_new(args):
    if len(args) < 2:
        raise SystemExit('usage: rv.py new <folder> "<Topic Title>" [--no-install]')
    install = "--no-install" not in args
    args = [x for x in args if x != "--no-install"]
    name, title = args[0], args[1]
    dest = (ROOT / name) if not pathlib.Path(name).is_absolute() else pathlib.Path(name)
    if dest.exists():
        raise SystemExit(f"{dest} already exists")
    rv = dest / "rv"
    rv.mkdir(parents=True)
    for f in RV_FILES:
        s = TEMPLATE / f
        (shutil.copytree if s.is_dir() else shutil.copy2)(s, rv / f)
    (rv / "src" / "timings.json").unlink(missing_ok=True)
    for f in TOP_FILES:
        txt = (TEMPLATE / f).read_text(encoding="utf-8").replace("__SKILL__", str(SKILL))
        (dest / f).write_text(txt, encoding="utf-8")
    fm = dest / "facts.md"
    fm.write_text(fm.read_text(encoding="utf-8").replace("# Facts and sources", f"# {title}: facts and sources"), encoding="utf-8")
    pub = rv / "public"; pub.mkdir()
    for f in FONTS.glob("*.ttf"):
        shutil.copy2(f, pub / f.name)
    pj = rv / "package.json"
    pj.write_text(pj.read_text(encoding="utf-8").replace('"name": "reel"', f'"name": "{re.sub("[^a-z0-9-]", "-", name.lower())}"'), encoding="utf-8")
    (dest / "caption.txt").write_text("", encoding="utf-8")
    if install:
        link_node_modules(rv)
    print(f"\nnew reel: {dest}  ({title})\nnext:\n  1. facts.md: real sources first\n  2. voice.py SCRIPT -> python voice.py (fix every pronunciation flag)\n"
          f"  3. rv/src/Scenes.tsx + reel.config.ts, cues.py\n  4. python {HERE / 'rv.py'} draft  -> read build/contact.png\n"
          f"  5. python {HERE / 'rv.py'} final <Readable-Name>  -> publish")


# ---------------------------------------------------------------- shared steps
def sync_timings(p):
    t = p / "timings.json"
    if not t.exists():
        raise SystemExit("no timings.json: run python voice.py first")
    shutil.copy2(t, p / "rv" / "src" / "timings.json")
    return json.loads(t.read_text())


def typecheck(p):
    link_node_modules(p / "rv")
    sh([npx(), "tsc", "--noEmit"], p / "rv")
    print("types OK")


def mix(p):
    sh([sys.executable, "cues.py"], p)


def render(p, out, scale=None):
    cmd = [npx(), "remotion", "render", "src/index.ts", "Reel", out, "--concurrency=3", "--timeout=120000", "--codec=h264", "--crf=12", "--log=warn"]
    if scale:
        cmd.append(f"--scale={scale}")
    sh(cmd, p / "rv")


def scene_times(T):
    """(key, start s, end s) on the reel's clock"""
    out, t = [], COVER_S
    for k, v in T.items():
        out.append((k, t, t + v["audio_dur"])); t += v["audio_dur"]
    return out


def contact(p, video, T):
    d = p / "build" / "frames"
    shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True)
    shots = [0.3] + [x for _, a, b in scene_times(T) for x in (a + 0.45 * (b - a), b - 0.05)]
    for i, t in enumerate(shots):
        sh(["ffmpeg", "-nostdin", "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", video, "-frames:v", "1", "-vf", "scale=270:-2", d / f"f{i:03d}.png"], p)
    cols = min(len(shots), 7)
    rows = -(-len(shots) // cols)
    sh(["ffmpeg", "-nostdin", "-y", "-v", "error", "-framerate", "1", "-i", d / "f%03d.png", "-vf", f"tile={cols}x{rows}:padding=6:color=white",
        "-frames:v", "1", p / "build" / "contact.png"], p)
    print("contact sheet:", p / "build" / "contact.png", "(cover, then each scene at 45% and its last frame)")


# ---------------------------------------------------------------- draft / final / publish
def cmd_draft(args):
    p = project(args)
    T = sync_timings(p)
    typecheck(p)
    mix(p)
    (p / "build").mkdir(exist_ok=True)
    out = p / "build" / "draft.mp4"
    render(p, out, scale=0.4)
    contact(p, out, T)


def ffprobe_streams(f):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_name,width,height:format=duration", "-of", "json", str(f)],
                       capture_output=True, text=True, check=True)
    return json.loads(r.stdout)


def verify(f):
    err = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(f), "-f", "null", "-"], capture_output=True, text=True).stderr.strip()
    lufs = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", str(f), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", lufs)
    info = ffprobe_streams(f)
    st = [(s["codec_name"], s.get("width"), s.get("height")) for s in info["streams"]]
    ok_streams = ("h264", 1080, 1920) in st and any(s[0] == "aac" for s in st) and any(s[0] == "mjpeg" for s in st)
    I = float(m[-1]) if m else None
    print(f"\nVERIFY {f.name}: {float(info['format']['duration']):.2f} s | decode {'OK' if not err else 'ERRORS: ' + err[:300]} | "
          f"{I} LUFS | streams {st} -> {'OK' if ok_streams else 'MISSING h264 1080x1920 / aac / mjpeg cover'}")
    if err or not ok_streams or I is None or abs(I + 14) > 1:
        raise SystemExit("verify FAILED")


def cmd_final(args):
    p = project(args)
    if not args:
        raise SystemExit("usage: rv.py final <Readable-Name>")
    name = args[0]
    T = sync_timings(p)
    typecheck(p)
    mix(p)
    b = p / "build"; b.mkdir(exist_ok=True)
    sh([npx(), "remotion", "still", "src/index.ts", "Cover", b / "cover.jpg", "--image-format=jpeg", "--jpeg-quality=92"], p / "rv")
    render(p, b / "video.mp4")
    out = p / f"{name}.mp4"
    sh(["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", b / "video.mp4", "-i", b / "audio.m4a", "-i", b / "cover.jpg",
        "-map", "0:v", "-map", "1:a", "-map", "2:v", "-c:v:0", "copy", "-c:a", "copy", "-c:v:1", "mjpeg",
        "-disposition:v:1", "attached_pic", "-movflags", "+faststart", out], p)
    contact(p, out, T)
    verify(out)
    print("final:", out)


def cmd_publish(args):
    p = project(args)
    if not args:
        raise SystemExit("usage: rv.py publish <Readable-Name>")
    src = p / f"{args[0]}.mp4"
    if not src.exists():
        raise SystemExit(f"{src} missing: run rv.py final {args[0]} first")
    verify(src)
    FINISHED.mkdir(parents=True, exist_ok=True)
    dst = FINISHED / src.name
    if dst.exists():
        raise SystemExit(f"{dst} already exists: pick another name or remove it yourself")
    shutil.copy2(src, dst)
    print("published:", dst, "\n(no separate cover file: the cover is the first 0.6 s + the embedded thumbnail)")


def cmd_check(args):
    p = project(args)
    sync_timings(p)
    typecheck(p)


# ---------------------------------------------------------------- gallery (renders a fresh copy of the template)
def cmd_gallery(args):
    rv = pathlib.Path(tempfile.gettempdir()) / "reelkit-gallery"   # outside the skill folder: no node_modules link ever lives in the skill
    shutil.rmtree(rv / "src", ignore_errors=True)
    rv.mkdir(parents=True, exist_ok=True)
    for f in RV_FILES:
        s = TEMPLATE / f
        (shutil.copytree if s.is_dir() else shutil.copy2)(s, rv / f)
    pub = rv / "public"; pub.mkdir(exist_ok=True)
    for f in FONTS.glob("*.ttf"):
        shutil.copy2(f, pub / f.name)
    link_node_modules(rv)
    media = SKILL / "media"; media.mkdir(exist_ok=True)
    sh([npx(), "tsc", "--noEmit"], rv)
    sh([npx(), "remotion", "still", "src/index.ts", "Gallery", media / "gallery.png", "--frame=90", "--image-format=png", "--scale=0.5"], rv)
    sh([npx(), "remotion", "still", "src/index.ts", "Cover", media / "template-cover.png", "--image-format=png", "--scale=0.5"], rv)
    print("gallery:", media / "gallery.png")


CMDS = {"new": cmd_new, "draft": cmd_draft, "final": cmd_final, "publish": cmd_publish, "gallery": cmd_gallery, "check": cmd_check}

if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in CMDS:
        print(__doc__); sys.exit(1)
    CMDS[sys.argv[1]](sys.argv[2:])
