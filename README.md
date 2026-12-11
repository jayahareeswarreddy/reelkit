# reelkit

**Write a script, get a finished explainer reel.** reelkit is a Remotion + Manim toolkit and an agent skill that turns narration plus a few scenes into a 1080x1920 reel: a one-take voiceover with word-level timing, kinetic headline captions, real-UI motion graphics, music, sound effects and a loudness-normalised export with its cover built in.

<p align="center"><img src="docs/demo.gif" width="300" alt="reelkit demo: a title card, a terminal showing the voice take, a light section with a keyword in a selection box, and a question typed into a comment box"></p>

[![ci](https://github.com/jayahareeswarreddy/reelkit/actions/workflows/ci.yml/badge.svg)](https://github.com/jayahareeswarreddy/reelkit/actions/workflows/ci.yml)
![python](https://img.shields.io/badge/python-3.9%2B-blue)
![license](https://img.shields.io/badge/license-MIT-green)

The demo above is [`examples/demo`](skills/reelkit/examples/demo), built by reelkit itself. Everything it shows is real: the terminal lists that reel's own voice take and the chips show its words' measured timings.

## What it does

1. **Voice in one take.** The whole script is spoken in a single [edge-tts](https://github.com/rany2/edge-tts) call, so the voice flows from line to line, then it is cut into scenes at the pauses. Every word gets a timestamp (`timings.json`). Then a **pronunciation check** has Whisper listen to each scene and lists any word it heard differently ("GET" heard as "git", "crashed" as "crash"), so you fix it before rendering.
2. **Scenes that wait for words.** `self.until("timed")` waits for a word in the narration, so animation lands exactly on the voice. Each scene starts from the previous scene's last frame, so there are no visible cuts.
3. **Kinetic headline captions.** The spoken phrase builds word by word at the top of the frame. Each word blurs in, earlier words settle to grey, and key terms switch to an italic serif inside a blue selection box with handles. Captions recolour themselves in light sections.
4. **Real-UI building blocks.** App windows, a terminal, a browser bar, cards with soft shadows, status chips and a comment box, in dark and light versions, plus a circle wipe between them.
5. **Sound.** A code-generated music bed ducked under the voice, and synced sound effects (`pop`, `tick`, `whoosh`, `chime`, `thud`, `flip`) cued from the scenes. Nothing to license.
6. **Finish.** Exact scene joins, −14 LUFS, a near-lossless final encode, the cover held for 0.6 s and attached as the thumbnail, a contact sheet of every scene and an overrun report.

## Install

You need Python 3.9+, [ffmpeg](https://ffmpeg.org/download.html) built with libass (most builds are), and Manim's system requirements ([Manim install guide](https://docs.manim.community/en/stable/installation.html)).

```bash
git clone https://github.com/jayahareeswarreddy/reelkit
pip install -r reelkit/requirements.txt
python reelkit/skills/reelkit/doctor.py      # checks ffmpeg, libass, Manim, fonts
```

**As an agent skill** (Claude Code, Codex, Cursor and others, via [skills.sh](https://skills.sh)):

```bash
npx skills add jayahareeswarreddy/reelkit
```

**Claude Code plugin:**

```bash
claude plugin marketplace add jayahareeswarreddy/reelkit
claude plugin install reelkit@reelkit
```

Then ask your agent for a reel: *"Make a reelkit explainer about vector databases"*. The skill tells it the workflow, the style rules and the kit reference.

## Remotion engine (UI and concept reels)

For reels made of chats, apps and diagrams, `skills/reelkit/remotion/` has a React component library (chat bubbles, app windows, code streams, terminals, loop rings, hub-and-spoke diagrams, polls, comment boxes, 36 icons), a working template reel and a one-command pipeline. It uses the same voice, captions, sound and checks as the Manim kit.

<p align="center"><img src="skills/reelkit/media/gallery.png" width="560" alt="reelkit component gallery: question title, chat bubbles with stamps, steps and code, loop ring, paper source card with a donut chart, quote card, tiles and a permission dialog, poll and comment box, toasts and stamps, icon set"></p>

```bash
python reelkit/skills/reelkit/remotion/rv.py new vibe-coding "Vibe Coding"   # template + npm install
cd vibe-coding && python voice.py                                           # one take + timings
python ../reelkit/skills/reelkit/remotion/rv.py draft                       # sound mix, quick render, contact sheet
python ../reelkit/skills/reelkit/remotion/rv.py final Vibe-Coding           # full render, cover embedded, verified
```

Needs Node.js 18+. Scenes time themselves to spoken words with `at("S1_Chat", "after")`. [`remotion/STYLE.md`](skills/reelkit/remotion/STYLE.md) maps common scene patterns to components.

## Quick start by hand (Manim)

```bash
python reelkit/skills/reelkit/new_video.py vector-db "Vector Databases"
cd vector-db
# 1. write the narration in voice.py (one key per scene), then:
python voice.py              # one take -> audio/*.wav + timings.json
# 2. write the scenes in script.py (the template shows every move), then:
python build.py draft        # 540x960 preview + build/contact.png + overrun report
python build.py final        # 1080x1920, -14 LUFS, cover attached
```

A scene looks like this:

```python
class S1_Voice(Beat):
    KEY, I = "S1_Voice", 1

    def construct(self):
        term = terminal([("$ python voice.py", FG)], title="reelkit").move_to(UP * 0.6)
        self.play(enter(term))
        self.until("timed")                    # wait for the word in the voiceover
        self.swap(term, words_card())          # a new visual for the next sentence
        self.finish()                          # pad to the audio, report overruns
```

## The style it is built for

reelkit's defaults follow what works in short-form explainers:

- the **first sentence is a question that names the topic**, over a title card;
- **a new visual every sentence** (every 2-3 s), real screens rather than abstract boxes;
- **one accent colour per scene**, one light section in the middle;
- a clear voice at normal speed (about 180 words a minute), 40-45 s in total;
- an ending that **asks the viewers a question**, acted out by typing into a comment box.

The full rules, the workflow and the kit reference are in [`skills/reelkit/SKILL.md`](skills/reelkit/SKILL.md). Opening and ending patterns are in [`openings_endings.md`](skills/reelkit/openings_endings.md).

## Layout

```
skills/reelkit/
  SKILL.md            the agent skill: style rules, workflow, kit reference
  kit/                voice, beat (timing + moves), style (palette + UI pieces), build, music, sfx, check, rvmix (Remotion audio)
  remotion/           rv.py pipeline, template/ (Remotion reel + component library), STYLE.md
  media/gallery.png   every Remotion component drawn once
  template/           what new_video.py copies into a new reel
  examples/demo/      the reel in the GIF above
  assets/fonts/       Montserrat and Instrument Serif (SIL Open Font License)
  new_video.py        scaffold a reel
  doctor.py           check the machine
tests/                captions, colours, voice helpers, scaffolder (no Manim needed)
```

## Notes

- The voice uses Microsoft's online neural voices through edge-tts, so `voice.py` needs a network connection. Everything else runs locally.
- Scene fonts default to Consolas and Segoe UI on Windows, Menlo and Helvetica Neue on macOS, and DejaVu on Linux. Set `REELKIT_MONO_FONT` and `REELKIT_UI_FONT` to use others.
- The pronunciation check needs `pip install faster-whisper` (the model downloads once, then runs offline). Without it, `voice.py` prints a note and skips the check.
- Tests: `python -m unittest discover -s tests -v`.

## License

MIT for the code. The fonts in `assets/fonts` keep their own SIL Open Font License (included next to them).
