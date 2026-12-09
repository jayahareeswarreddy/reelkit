"""Render -> mux VO per scene -> cover clip -> exact concat -> captions -> music + sound effects -> -14 LUFS
-> cover as thumbnail -> contact sheet + overrun report.

In the video's build.py:
    from kit.build import main
    main(__file__, "Gradient_Descent", key_terms={"gradient", "loss", ...})
usage: python build.py draft | final [--skip-render]
"""
import json, os, pathlib, re, subprocess, sys

COVER_DUR = 0.6  # seconds the cover image is held as the very first frames
FINAL_KBPS = "8M"  # final bitrate target (a ceiling in practice: it buys near-lossless QP); drafts stay CRF 23
FONTS = pathlib.Path(__file__).resolve().parents[1] / "assets" / "fonts"   # Montserrat (OFL)


class Build:
    def __init__(self, build_file, out_name, key_terms, mode):
        self.here = pathlib.Path(build_file).resolve().parent
        self.out_name = out_name
        self.key = {k.lower() for k in key_terms}
        self.draft = mode == "draft"
        self.T = json.loads((self.here / "timings.json").read_text())
        self.scenes = list(self.T)
        self.W, self.H = (540, 960) if self.draft else (1080, 1920)
        self.fps = 30

    def run(self, cmd, **kw):
        print(">", " ".join(map(str, cmd))[:160], flush=True)
        subprocess.run(cmd, check=True, cwd=self.here, **kw)

    def dur(self, p):
        return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                              "-of", "csv=p=0", str(p)], cwd=self.here).decode().strip())

    # ---------------------------------------------------------------- steps
    def render(self):
        env = dict(os.environ, VID_DRAFT="1" if self.draft else "0")
        q = "-ql" if self.draft else "-qh"
        self.run(["manim", q, "--disable_caching", "script.py", *self.scenes], env=env)
        self.run(["manim", q, "--disable_caching", "-s", "script.py", "Cover"], env=env)
        png = max((self.here / "media" / "images" / "script").glob("Cover*.png"), key=lambda p: p.stat().st_mtime)
        (self.here / "cover.png").write_bytes(png.read_bytes())

    def scene_file(self, name):
        want = f"{self.H}p{self.fps}"
        return self.here / "media" / "videos" / "script" / want / f"{name}.mp4"

    def mux(self):
        out = self.here / "build"; out.mkdir(exist_ok=True)
        lst = []
        for n in self.scenes:
            o = out / f"{n}.mp4"
            self.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", str(self.scene_file(n)), "-i", f"audio/{n}.wav",
                      "-filter_complex", "[1:a]aresample=48000,apad[a]", "-map", "0:v", "-map", "[a]",
                      "-shortest", "-c:v", "copy", "-c:a", "aac", "-aac_coder", "twoloop", "-b:a", "192k", str(o)])
            lst.append(o)
        durs = [self.dur(p) for p in lst]
        # cover clip: the cover image held for COVER_DUR, silent, placed first
        # (-aac_coder twoloop everywhere: ffmpeg 9.1's default AAC coder "nmr" hangs forever on this audio)
        self.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-loop", "1", "-framerate", str(self.fps),
                  "-t", str(COVER_DUR), "-i", "cover.png", "-f", "lavfi", "-t", str(COVER_DUR),
                  "-i", "anullsrc=r=48000:cl=mono", "-vf", f"scale={self.W}:{self.H},setsar=1,format=yuv420p",
                  "-c:v", "libx264", "-crf", "12", "-c:a", "aac", "-aac_coder", "twoloop", "-shortest",
                  "build/cover_clip.mp4"])
        lst = [out / "cover_clip.mp4"] + lst
        # exact join (concat filter, re-encoded); the copy-concat demuxer drifts ~1 frame per seam
        ins = sum([["-i", str(p)] for p in lst], [])
        norm = "".join(f"[{i}:v]setsar=1,fps={self.fps},format=yuv420p[v{i}];"
                       f"[{i}:a]aresample=48000,aformat=channel_layouts=mono[a{i}];" for i in range(len(lst)))
        fc = norm + "".join(f"[v{i}][a{i}]" for i in range(len(lst))) + f"concat=n={len(lst)}:v=1:a=1[v][a]"
        self.run(["ffmpeg", "-nostdin", "-y", "-v", "error", *ins, "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
                  "-c:v", "libx264", "-crf", "12", "-preset", "fast", "-c:a", "pcm_s16le", "build/joined.mkv"])
        return durs

    def captions(self, durs):
        """Kinetic headline captions at the TOP (v2 style, 2026-12-09): the spoken phrase builds word by word,
        each word blurs in, earlier words settle to grey, key terms switch to an italic serif in a blue
        selection box with corner handles. Every word is placed with measured font widths (PIL), so boxes fit."""
        from PIL import ImageFont
        W, H = self.W, self.H
        k = W / 1080
        FS, FK = int(64 * k), int(98 * k)                 # s of normal words / key terms (ASS line height)
        TOP, MAXW, LINE = int(250 * k), int(940 * k), int(92 * k)
        fonts = {"n": ImageFont.truetype(str(FONTS / "Montserrat[wght].ttf"), 200),
                 "k": ImageFont.truetype(str(FONTS / "InstrumentSerif-Italic.ttf"), 200)}
        fonts["n"].set_variation_by_name("Bold")

        def em(kind, fs):                                 # ASS s is ascent+descent; convert to an em size
            a, d = fonts[kind].getmetrics()
            return fs * 200 / (a + d)

        def width(s, kind, fs):
            return fonts[kind].getlength(s) * em(kind, fs) / 200

        def desc(kind, fs):
            return fonts[kind].getmetrics()[1] * em(kind, fs) / 200

        space = width(" ", "n", FS)
        # colours per section: dark (default) and the light paper section (Beat.go_light / go_dark)
        PAL = {"dark": {"w": "&HFFFFFF&", "g": "&HB4ADA6&", "k": "&HFFE2D2&"},
               "light": {"w": "&H1A1614&", "g": "&H968F8A&", "k": "&HFF7D4C&"}}
        switches, o2, state = [], COVER_DUR, "dark"   # global (time, mode) list from the scenes' cue files
        for n, d in zip(self.scenes, durs):
            f = self.here / "build" / "cues" / f"{n}.json"
            for t_, mode in (json.loads(f.read_text()).get("modes", []) if f.exists() else []):
                switches.append((o2 + t_, mode))
            o2 += d

        def mode_at(t_):
            m_ = "dark"
            for ts_, md in switches:
                if ts_ <= t_ + 1e-3:
                    m_ = md
            return m_
        head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: W,Montserrat,{FS},&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,1,0,0,0,1
Style: K,Instrument Serif,{FK},&H00FFE2D2,&H00FFE2D2,&H00000000,&H00000000,0,-1,0,0,100,100,0,0,1,0,0,1,0,0,0,1
Style: B,Montserrat,{FS},&HC0FF7D4C,&HC0FF7D4C,&H00FF7D4C,&H00000000,0,0,0,0,100,100,0,0,1,{max(1, int(2 * k))},0,7,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
        ev, off = [], COVER_DUR
        for n, d in zip(self.scenes, durs):
            words = self.T[n]["words"]
            toks = self.T[n]["text"].split()
            if len(toks) != len(words):
                toks = [w["w"] for w in words]
            groups, cur = [], []
            for w, tok in zip(words, toks):
                cur.append((w, tok))
                if len(cur) == 4 or re.search(r"[.,:!?]$", tok):
                    groups.append(cur); cur = []
            if cur:
                groups.append(cur)
            for gi, g in enumerate(groups):
                st = off + g[0][0]["t"]
                en = off + (groups[gi + 1][0][0]["t"] if gi + 1 < len(groups) else g[-1][0]["t"] + g[-1][0]["d"] + 0.35)
                en = min(en, off + d)
                # lay the phrase out: measured widths, greedy wrap to a second line, each line centred
                items = []
                for w, tok in g:
                    clean = tok.strip(".,:!?\"'")
                    low = clean.lower()
                    kind = "k" if low in self.key or re.sub(r"'s$", "", low) in self.key else "n"
                    fs = FK if kind == "k" else FS
                    items.append({"w": w, "s": tok.rstrip(",:") if kind == "n" else clean, "kind": kind, "fs": fs,
                                  "wd": width(tok if kind == "n" else clean, kind, fs)})
                lines, cur_l, cur_w = [], [], 0.0
                for it in items:
                    add = it["wd"] + (space if cur_l else 0)
                    if cur_l and cur_w + add > MAXW:
                        lines.append(cur_l); cur_l, cur_w = [], 0.0
                        add = it["wd"]
                    cur_l.append(it); cur_w += add
                lines.append(cur_l)
                for li, ln in enumerate(lines):
                    total = sum(it["wd"] for it in ln) + space * (len(ln) - 1)
                    x = (W - total) / 2
                    base = TOP + FS + li * LINE
                    for it in ln:
                        it["x"], it["base"] = x, base
                        x += it["wd"] + space
                for i, it in enumerate(items):
                    t0 = off + it["w"]["t"]
                    nxt = off + items[i + 1]["w"]["t"] if i + 1 < len(items) else None
                    y = it["base"] + desc(it["kind"], it["fs"])
                    pal = PAL[mode_at(t0)]
                    col = pal["k"] if it["kind"] == "k" else pal["w"]
                    fx = (rf"\an1\pos({it['x']:.0f},{y:.0f})\c{col}\blur{int(10 * k)}\alpha&HFF&"
                          r"\t(0,150,\blur0\alpha&H00&)\fad(0,120)")
                    if it["kind"] == "n" and nxt is not None:
                        dim = int((nxt - t0) * 1000)
                        fx += rf"\t({dim},{dim + 180},\c{pal['g']})"
                    for ts_, md in switches:                # a wipe while the word is on screen: recolour it
                        if t0 < ts_ < en and md != mode_at(t0):
                            p2, ms = PAL[md], int((ts_ - t0) * 1000)
                            c2 = p2["k"] if it["kind"] == "k" else (p2["g"] if nxt is not None and nxt <= ts_ else p2["w"])
                            fx += rf"\t({ms},{ms + 200},\c{c2})"
                    ev.append(f"Dialogue: 1,{ts(t0)},{ts(en)},{'K' if it['kind'] == 'k' else 'W'},,0,0,0,,{{{fx}}}{it['s']}")
                    if it["kind"] == "k":             # selection box + two corner handles, like a design tool
                        pad, top = 10 * k, it["base"] - it["fs"] * 0.78
                        bw, bh = it["wd"] + 2 * pad, it["fs"] * 0.98
                        x0, y0 = it["x"] - pad, top
                        box = f"m 0 0 l {bw:.0f} 0 {bw:.0f} {bh:.0f} 0 {bh:.0f}"
                        ev.append(rf"Dialogue: 0,{ts(t0)},{ts(en)},B,,0,0,0,,{{\pos({x0:.0f},{y0:.0f})\1a&HD0&\fad(90,120)\p1}}{box}")
                        r = 6 * k
                        h = (f"m {-r:.0f} {-r:.0f} l {r:.0f} {-r:.0f} {r:.0f} {r:.0f} {-r:.0f} {r:.0f} "
                             f"m {bw - r:.0f} {bh - r:.0f} l {bw + r:.0f} {bh - r:.0f} {bw + r:.0f} {bh + r:.0f} {bw - r:.0f} {bh + r:.0f}")
                        ev.append(rf"Dialogue: 2,{ts(t0)},{ts(en)},B,,0,0,0,,{{\pos({x0:.0f},{y0:.0f})\1c&HFFFFFF&\1a&H00&\fad(90,120)\p1}}{h}")
            off += d
        (self.here / "build" / "captions.ass").write_text(head + "\n".join(ev) + "\n", encoding="utf-8")

    def finish(self, durs):
        from kit import music, sfx
        out = f"{self.out_name}_DRAFT.mp4" if self.draft else f"{self.out_name}.mp4"
        music.make(self.here, COVER_DUR + sum(durs))
        n = sfx.render(self.here, self.scenes, durs, COVER_DUR)
        print(f"sound effects: {n} cues", flush=True)
        # music ducked under the voice (sidechain), sound effects on their own bus, mixed before loudnorm
        self.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", "build/joined.mkv", "-i", "music.wav",
                  "-i", "build/sfx.wav", "-filter_complex",
                  "[0:a]aresample=48000,aformat=channel_layouts=stereo,asplit=2[v1][v2];"
                  "[1:a]aresample=48000,aformat=channel_layouts=stereo[m];"
                  "[2:a]aresample=48000,aformat=channel_layouts=stereo[s];"
                  "[m][v1]sidechaincompress=threshold=0.02:ratio=6:attack=15:release=350[md];"
                  "[v2][md][s]amix=inputs=3:duration=first:normalize=0[a]",
                  "-map", "[a]", "-c:a", "pcm_s16le", "build/mixed.wav"])
        # two-pass loudnorm so the result actually lands on -14 LUFS
        meas = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", "build/mixed.wav", "-af",
                               "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                              cwd=self.here, capture_output=True, text=True).stderr
        m = json.loads(meas[meas.rindex("{"):meas.rindex("}") + 1])
        ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}"
              f":measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}"
              f":offset={m['target_offset']}:linear=true")
        fonts = os.path.relpath(FONTS, self.here).replace("\\", "/")
        # audio first, on its own (seconds): ffmpeg 9.1's twoloop AAC coder can abort ("Assertion diff >= 0 &&
        # diff <= 120 failed at aacenc.c") on some loudness-normalised mixes; then the "fast" coder encodes the same
        # audio fine ("nmr" hangs, so never that). Doing it apart keeps a retry from re-running the video encode
        def audio(coder):
            self.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", "build/mixed.wav", "-af", ln,
                      "-c:a", "aac", "-aac_coder", coder, "-b:a", "192k", "-ar", "48000", "build/audio.m4a"])
        try:
            audio("twoloop")
        except subprocess.CalledProcessError:
            print("twoloop AAC encode failed, retrying with -aac_coder fast")
            audio("fast")
        def video():
            self.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", "build/joined.mkv", "-i", "build/audio.m4a",
                      "-map", "0:v", "-map", "1:a", "-vf", f"ass=build/captions.ass:fontsdir={fonts}",
                      # final: an 8 Mbps target (not CRF 18) drives x264 to QP ~1, near lossless, so Instagram's
                      # re-encode starts from the cleanest glow lines and gradients. Flat graphics still land near
                      # 1-2 Mbps: x264 won't pad, so a low bitrate here is expected, not a fault
                      "-c:v", "libx264", *(["-crf", "23", "-preset", "fast"] if self.draft else
                                           ["-b:v", FINAL_KBPS, "-maxrate", "12M", "-bufsize", "16M", "-preset", "slow"]),
                      "-pix_fmt", "yuv420p", "-c:a", "copy", "-shortest", "-movflags", "+faststart", "build/nocover.mp4"])
        try:
            video()
        except subprocess.CalledProcessError:
            # ffmpeg 9.1 sometimes crashes in this step (exit 0xDFABA7BB, no message) and the identical command
            # passes on the next run; one retry, and a second failure still stops the build
            print("video encode crashed, retrying once")
            video()
        # the cover as the MP4's thumbnail too (attached picture), and cover.jpg for uploads
        self.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", "cover.png", "-q:v", "2", "cover.jpg"])
        self.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", "build/nocover.mp4", "-i", "cover.jpg",
                  "-map", "0", "-map", "1", "-c", "copy", "-disposition:v:1", "attached_pic",
                  "-movflags", "+faststart", out])
        return self.here / out

    def report(self, out, durs):
        from kit import check
        sheet = check.contact_sheet(self.here, out, self.scenes, durs, COVER_DUR)
        over = []
        for n in self.scenes:
            f = self.here / "build" / "cues" / f"{n}.json"
            if f.exists() and json.loads(f.read_text()).get("overrun", 0) > 0:
                over.append(f"{n} +{json.loads(f.read_text())['overrun']:.2f}s")
        print("done:", out, f"{self.dur(out):.2f}s")
        print("contact sheet:", sheet)
        print("OVERRUNS: " + ", ".join(over) if over else "overruns: none")


def ts(t):
    h, r = divmod(max(t, 0), 3600); m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def main(build_file, out_name, key_terms=()):
    mode = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else "draft"
    b = Build(build_file, out_name, key_terms, mode)
    if "--skip-render" not in sys.argv:
        b.render()
    durs = b.mux()
    b.captions(durs)
    out = b.finish(durs)
    b.report(out, durs)
