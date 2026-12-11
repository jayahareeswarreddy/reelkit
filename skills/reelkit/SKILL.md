---
name: reelkit
description: Make a 40-45 s vertical (1080x1920) explainer reel or short with Remotion (UI and concept reels) or Manim (maths and ML plots), in a modern motion-graphics style - the topic named in the first sentence, kinetic headline captions at the top, real-UI visuals (app windows, terminal, browser, cards) that change every sentence, a one-take voiceover with word-level sync, music and sound effects, a question for the viewers acted out in a comment box. Use when the user asks for an explainer reel, short, TikTok or YouTube Short about a tech, AI/ML or developer topic, "the next episode", or a re-render of one.
---

# reelkit

`<skill dir>` is the folder this file is in. The kit in `<skill dir>/kit/` does the plumbing: frame setup, the one-take voice with word timings, word-synced scene timing, kinetic captions, music, sound effects, −14 LUFS, the cover thumbnail and a contact sheet. A new video only needs its narration (`voice.py`) and its scenes (`script.py`).

Run `python <skill dir>/doctor.py` once on a new machine: it checks ffmpeg, Manim, edge-tts, Pillow and the fonts.

## Style rules

**Structure**
- **Intro = the FIRST spoken sentence is a strong question that names the topic** ("Can vibe coding really build you an app?"), shown big on the title card and answered in the next sentence. Use a different question form every reel (`openings_endings.md` lists them, with a log to keep them unique). Never open with a scenario ("Every time you check the weather…") even if the name comes later.
- **Ending = a question for the viewers, acted out.** Say it ("Now, a question for you…"), show the case on screen, give the answer choices in a poll card (`poll("Which code comes back?", ["200", "404", "500"])`), and type a placeholder into a comment box (`comment_box()` + `self.type_in("my answer: ", anchor)`). Never type the real answer. A case with a trap gets the most comments.
- **40-45 s**, about 110-130 words. The voice is `en-US-AndrewNeural` at normal speed `+0%` (about 180 words a minute, easy for beginners), recorded as one continuous take.
- **Analogy, then the technical definition** in one plain sentence ("Technically, an API is…"), then show it with real computations or real calls: sklearn fits, numpy, a real HTTP request to a local server. Never invent a number. If the data is made up for illustration, say "real fits" or "real calls", not "real data".

**Look**
- **Kinetic headline captions at the top** are automatic (`kit/build.py`): the spoken phrase builds word by word, each word blurs in, earlier words settle to grey, and each word in `KEY_TERMS` switches to an italic serif inside a blue selection box. Pick at most one key term per sentence. There is no header and there are no bottom captions, so keep every visual below `STAGE_TOP` (y = 4.2).
- **Real UI, not abstract boxes:** `window()`, `terminal()`, `browser()`, `card()` with soft shadows, `chip()` status pills. Plots are fine for ML topics; put them in a `card()`.
- **A new visual every sentence** (every 2-3 s) with `self.swap(old, new)`.
- **Muted palette, one accent per scene:** near-black `BG`, `CARD` surfaces, grey `DIM` text, one accent for the thing that matters.
- **One light section** in the middle: `self.go_light()` circle-wipes to `PAPER`; use `light=True` UI and `INK` text there; the next scene sets `LIGHT = True`; `self.go_dark()` wipes back. Captions switch colours by themselves.
- **Eased motion:** `enter(mob)` for entrances, counters with `ValueTracker`, stamps with `FadeIn(scale=1.6)` and a sound.
- **Cover:** held for 0.6 s and used as the thumbnail. Show the topic's name big plus the key visual, inside |y| < 6 (Instagram's 3:4 grid crop).

## Engines

- **Remotion** (`<skill dir>/remotion/`): for UI and concept reels (chats, apps, agents, tools). Needs Node.js 18+. See "Remotion workflow" below.
- **Manim** (`<skill dir>/kit/`, `new_video.py`): for maths and ML plots (curves, fits, training playback). See "Workflow" below.

Same structure, voice, captions and checks either way.

## Remotion workflow

`<skill dir>/remotion/` holds `rv.py` (one command per step), `template/` (a working 4-scene demo reel), `STYLE.md` (layout zones, palette, motion presets, scene patterns mapped to components, sound cues, lessons; **read it before writing scenes**) and `<skill dir>/media/gallery.png` (every component drawn once; look at it to pick visuals). The component library is `template/src/ui.tsx`; `lib.tsx` holds timing (`at(scene, word, nth)`), palette and fonts; `Reel.tsx` draws the captions, the light wipe, the cover and the scene cuts from `reel.config.ts`.

```bash
python <skill dir>/remotion/rv.py new <folder> "<Topic Title>"   # template + fonts + npm install (or a link to REELKIT_NODE_MODULES)
cd <folder>
# 1. facts.md: the real sources and numbers first; illustrative bits listed as such
# 2. SCRIPT in voice.py -> python voice.py; fix every pronunciation flag
# 3. rv/src/Scenes.tsx (one component per SCRIPT key, timed with at()), rv/src/reel.config.ts, rv/src/Cover.tsx, cues.py
python <skill dir>/remotion/rv.py draft                   # timings -> rv/src, tsc, sound mix, 0.4x render, build/contact.png (read it)
python <skill dir>/remotion/rv.py final <Readable-Name>   # cover still, full render, mux with the embedded cover, VERIFY line
python <skill dir>/remotion/rv.py publish <Readable-Name> # copy to Finished-Videos (never overwrites)
```
- The template's demo scenes and cover are examples: replace them, keep the patterns. Start every scene from a pattern in `STYLE.md` section 4.
- A word spoken twice ("Now **a** question… Comment **A**") needs `at(scene, "a", 1)` and `w(scene, "a", 1)`.
- Sound: `cues.py` maps words to `pop/tick/whoosh/chime/thud/flip` through `kit/rvmix.py`, which also makes the music bed, ducks it under the voice and normalises to −14 LUFS.
- One shared install instead of ~400 MB per project: set `REELKIT_NODE_MODULES` to a folder **named `node_modules`** holding a Remotion 4.0.534 install; `rv.py` links each project to it. Before deleting a project, remove its `rv/node_modules` link first (`rmdir` on Windows, `rm` on the link elsewhere); a recursive delete through the link empties the shared install.
- Preview without rendering: `npx remotion studio src/index.ts` in `rv/`. After changing `ui.tsx`, `rv.py gallery` redraws the gallery.

## Workflow (Manim)

1. **Pick the topic.** If asked for options, give 5 one-line ideas, each with the visual that carries it, and recommend one.
2. **Scaffold** from the folder where videos should live:
   ```bash
   python <skill dir>/new_video.py <folder> "<Topic Title>"
   ```
3. **Compute the real data first** (fits, runs, real calls) and check the numbers tell the story before writing scenes. Save one run to a file (e.g. `calls.json`) so every scene shows the same numbers.
4. **Narration:** write `SCRIPT` in `voice.py`, one key per scene (`S0_Intro`, `S1_...`). Keys must match the `KEY` values in `script.py`. Run `python voice.py` (one take → `audio/*.wav` + `timings.json`). Write numbers as words without hyphens ("twenty six", not "twenty-six"): hyphens break the word timings. The run ends with a **pronunciation check** (`kit/pron.py`, needs `pip install faster-whisper`): Whisper listens to each scene and lists script words it heard differently or barely heard (also in `pronunciation.txt`). Fix every flag before rendering: reword the line (code read aloud like "GET slash weather" mumbles; a quoted question mid-sentence runs together; "tried to" can lose its ending) or respell the word in the `SAY` map, then re-record. Numbers written as digits and compounds written as two words ("local host") are not flagged.
5. **Scenes:** write them in `script.py` (start from the template; `examples/demo/` is a complete reel).
6. **Draft:** `python build.py draft` (540x960, 30 fps). Read `build/contact.png` (the cover, plus each scene 2 s in and at its end) and look for overlaps and leftovers. The build prints `OVERRUNS:` if a scene's animation outlasts its audio; fix those. Captions are burned into the draft video, not the contact sheet, so also grab a few frames from the draft MP4.
7. **Style check:** the first sentence names the topic; nothing above y = 4.2; the visual changes at least every ~3 s; one accent per scene; one light section; the ending types into a comment box.
8. **Final:** `python build.py final` (1080x1920). `--skip-render` re-mixes audio and captions only.
9. **Verify:** zero decode errors (`ffmpeg -v error -i X.mp4 -f null -`), about −14 LUFS (`ebur128`), streams h264 1080x1920 + aac + an attached mjpeg cover.

## Kit reference

```python
import pathlib, sys
sys.path.insert(0, r"<skill dir>")
from kit.style import *                  # manim *, palette, helpers below
from kit.beat import Beat, use_scene_end
T = init(__file__)                       # 9:16 frame, 30 fps, timings.json
```

**`kit.style`**

| Helper | What it does |
|---|---|
| Palette | `BG CARD LINE PAPER INK ACCENT FG DIM` + accents `CYAN VIOLET AMBER GREEN RED PINK` |
| Fonts | `MONO` (Consolas / Menlo / DejaVu Sans Mono) and `UI` (Segoe UI / Helvetica Neue / DejaVu Sans); override with `REELKIT_MONO_FONT`, `REELKIT_UI_FONT` |
| `card(w, h, light)` | Rounded surface with a soft shadow |
| `window(w, h, title, light)` | App window with the three dots and a title; `win[2]` is the body anchor |
| `terminal([(text, color), ...], title)` / `browser(url)` | A terminal, or a browser with the address in a pill |
| `chip(text, color)` / `ui(text, size, color, bold)` | Status pill / UI text |
| `poll(question, options, label)` | The ending's answer choices: a poll card (small label, bold question that wraps onto two lines when long, one row per option with an A/B/C badge, neutral colours). Returns `VGroup(card, label, question, rows)`; outline `rows[i][0]` to highlight one |
| `comment_box()` | Returns `(panel, input_anchor)` for the acted-out ending |
| `enter(mob)` | Default entrance: rise and settle with an ease-out |
| `txt`, `box`, `bubble`, `glow` | Mono text, rounded boxes, pills, a soft neon stroke |
| `Q(u, v)`, `canvas()`, `axis_labels()` | A 6.6×6.6 plot square centred at (0, 0.6), `u, v ∈ [-1.1, 1.1]`; write your own `P()` on top for data units |
| `value_row(groups, x, y, size)` | A stats row built as one Text so every word shares a baseline; `row[i]` is group i |
| `save_cta(sticker, text, y)` | A tilted sticker + a pill, e.g. `save_cta("EXAM TIP", "Comment SIGMOID")`. For a question's answer choices use `poll()` |
| `loop_ring`, `scrim` | A clockwise loop of labels; a dark veil over the plot |
| `STAGE_TOP`, `ROW_Y` | 4.2 (captions above it) and −3.45 (the row under the stage) |

**`kit.beat.Beat`**: set `KEY, I = "S3_Loss", 3` on each scene class.
- **Timing:** `self.until("word", nth=0, lead=0.12)` waits for a narration word; `self.at("word")` gives its time; `self.left(margin)` gives the seconds left; `self.finish()` must end every scene (it pads to the audio and records overruns).
- **Continuity:** write `scene_end(i)` returning fresh mobjects for the last frame of scene i, register it with `use_scene_end(scene_end)`, and start each scene with `self.restore()` (it fills `self.m`). Update `scene_end` whenever a scene adds or removes something.
- **Moves:** `self.swap(old, new)`, `self.go_light()` / `self.go_dark()` (with `LIGHT = True` on scenes that start light), `self.type_in(text, anchor)`.
- **Sound:** `self.sfx(name, at=None, gain=1, pitch=1)` adds one cue, `self.sfx_run(name, n, span)` adds n rising cues. Sounds: `pop`, `tick`, `whoosh`, `chime`, `thud`, `flip`. Call `sfx` right before the `play` it belongs to.

## Gotchas
- ffmpeg 9.1's default AAC coder hangs on this audio; every AAC encode needs `-aac_coder twoloop` (the kit passes it).
- `Text` with `t2c` slices uses indices into the original string, but `Text[i]` glyphs skip spaces.
- Objects added by separate `play` calls are not removed by `self.remove(group)`; use `self.remove(*group)`.
- `self.wait(0)` raises in Manim; guard computed waits (`if self.left(0.4) > 0.04: self.wait(...)`).
- Real measurements (timings, latencies) change every run: compute them once, save them, and load the file in `script.py`.
- edge-tts sometimes drops a request; the kit retries.
- `MathTex` needs a LaTeX install on PATH; plain `Text` does not.
