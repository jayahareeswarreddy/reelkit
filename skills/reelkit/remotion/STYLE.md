# Reel style guide (Remotion engine)

What the three Remotion reels (Prompt engineering, AI agents, Vibe coding, Dec 2026) taught us, as rules. The template in
`template/` already does the frame, captions, light section, cover and ending; this file is about the choices left to each reel.
See every component drawn at once in `../media/gallery.png` (`python rv.py gallery` re-renders it).

## 1. The frame (1080 × 1920, 30 fps)

| Zone | y (px) | What goes there |
|---|---|---|
| Heading | 230–400 | `Heading` (kicker + title ≤ 20 chars at 92 px) or `SoftTitle` / `QuestionTitle` |
| Stage `WIN` | 470–1380 (x 50, w 980) | the one visual of the sentence: `Window`, `Browser`, `Terminal`, cards, diagrams |
| Source line | 1394 | `SourceLine` under any real number or quote |
| Captions | `WIN.y + WIN.h + 70` ≈ 1450+ | automatic (`Reel.tsx`), 3-word chunks; don't put anything here |
| Bottom 250 px | 1670+ | empty (Instagram UI covers it) |

Nothing outside x 50–1030. A heading over 20 characters overflows: shorten it ("Vibe code, then check" → "Then get it checked").

## 2. Palette (`C` in lib.tsx)

- Ground `C.bg` #0a0f1c, surfaces `C.panel` / `C.panel2`, hairlines `C.line`, text `C.fg` / `C.dim`.
- **One accent per scene**, chosen by meaning: `blue` = the AI / neutral highlight, `green` = works / right, `red` = fails / wrong,
  `amber` = warning / attention, `violet` = memory / thinking, `cyan` = data / tools, `pink` = people.
- Light section: `PAPER` #f4f1ea ground, `INK` text, `GREY` secondary; cards with `Paper`. Use it for the "real source" part (a paper,
  a study, a quote), 30–60 % through. Set it in `reel.config.ts` → `LIGHT = [firstLightScene, firstDarkSceneAfter]`.
- Fonts: `SANS` Montserrat (UI, headings), `SERIF` Instrument Serif italic (key words, soft titles), `MONO` Consolas (code).

## 3. Motion presets (ui.tsx)

| Preset | Use | Note |
|---|---|---|
| `sp(f, a)` | default spring 0→1 starting at frame `a` | damping 13, stiffness 190 |
| `rise(p)` | entrances: fade + 40 px rise + 0.9→1 scale | the default for anything appearing |
| `slam(p)` | stamps, verdicts: 1.6→1 scale | always with a `thud` (bad) or `chime` (good) |
| `shake(f, a)` | a failure jolt, 12 frames | on the thing that failed, never the whole frame |
| `typed(f, text, from, cps)` | typing at 40 chars/s | with `tick` cues every 3–4 frames |
| `ease(f, a, b)` | eased 0→1 between two frames | `OUT` bezier, for moves and counters |
| `count(f, a, to)` | numbers counting up | end on the real number, held ≥ 1 s |
| `InCut` | every scene is wrapped in it by Reel.tsx | 8-frame push-in; nothing to do |

**Time everything to a spoken word:** `at("S2_Source", "forty")` = the scene-relative frame that word starts. Appear ~4 frames
before the word (`at(...) - 4`). A wrong word throws an error that lists the scene's words. Never hard-code seconds.

## 4. Scene patterns → components

| Pattern | Components | Used in |
|---|---|---|
| Question-first intro | `QuestionTitle` (parts timed to words, the topic as `"key"`) + `BigWord` + a hint of the stage | all three |
| Before / after chat | two `Bubble`s, `Stamp ok={false}` then `Stamp ok`, red → green accent | Prompt engineering S1–S4 |
| App doing the work | `Window` / `Browser` + `CodeStream` or `Terminal`, `Cursor` clicking, `Toast` on success | Vibe coding S0, S5 |
| Agent loop | `LoopRing` (think → act → check) lit on the words, `ToolStep` rows below | AI agents S3 |
| Tools around a brain | `HubSpokes` with `Orb` at the hub, spokes appearing on each tool's word | AI agents S2 |
| Plan / checklist | `StepRow`s ticking with `Check` | AI agents S4 |
| Choices / comparisons | `Tile`s side by side, or `Bar`s | Vibe coding S3 |
| Danger / permission | `Dialog` (amber or red) with a note, `shake` | AI agents S6, Vibe coding S6 |
| Real source (light) | `PaperRef` → `Paper` with `Donut`/`Bar`/`count`, `QuoteCard` for a person, `SourceLine` always | all three |
| One-word punch | `WordStamp` or `BigWord` | all three |
| Ending | `Poll` (A/B/C, options timed to the spoken letters) + `CommentBox` typing "my answer: " | all three |

A new visual every sentence (2–3 s). If a scene's visual sits still for more than ~3 s, add the next element on the next word.

## 5. Captions (automatic)

- Chunks of ≤ 3 words, broken at punctuation; words blur in, earlier ones settle grey.
- `KEY_WORDS`: at most ONE per sentence, the word the sentence is about → italic serif in a blue box.
- `PAIRS`: words that must stay in one chunk ("forty five", "Claude Code").
- `HIDE_CAPTIONS = [lastScene, "which"]`: captions disappear when the poll appears (it carries its own text).
- In the light section captions switch to `INK` automatically.

## 6. Sound cues (cues.py)

`(sound, seconds into the scene, gain[, pitch])`, timed with `w(scene, word)`:

| Sound | Meaning | Gain |
|---|---|---|
| `whoosh` | scene change, a big move, the light wipe (pitch 0.8) | 0.6–0.9 |
| `pop` | something appears; rising pitch for a series (1.0, 1.1, 1.2) | 0.7–1.0 |
| `tick` | typing (every 3 frames, gain 0.35), a step | 0.35–0.6 |
| `chime` | the payoff, a green tick | 0.8 |
| `thud` | a failure, a red cross, a stamp, the first frame | 0.7–0.9 |
| `flip` | a label or number changes | 0.6 |

Put the cue ~0.1–0.2 s before the word (the visual lands on the word). Music is ducked under the voice automatically;
the mix is normalised to −14 LUFS.

## 7. Lessons (each one cost a re-render)

- `resolveJsonModule` in tsconfig or `./timings.json` won't import.
- A `scroll` on a `Window` hid the content that mattered: prefer fewer lines over scrolling.
- `Cursor` keyframes must end ON the button it clicks; check the contact sheet.
- Code on screen must match what the voice says the prompt was (habit tracker prompt → habit tracker code).
- Paper wipe: `circle(k*160%)` or the corners stay dark.
- Whisper flags: "Repeat" was barely heard → "Then go again"; "give in" ran into "given" → split the sentence.
  Names that are only misspelt (Karpathy) are fine.
- Write numbers as words in the script ("forty five percent"), digits on screen.
- "to-do" splits badly in timings: write "to do".

## 8. Checks before final

1. `python rv.py draft` → read `build/contact.png`: the first frame asks the question with the topic's name; no visual under the
   captions; every scene changes visual at least every ~3 s; one accent per scene; one light section; the ending types into the box.
2. Every number on screen is in `facts.md` with a source; illustrative data is never called real.
3. `python rv.py final <Name>` prints `VERIFY … decode OK | -14.x LUFS | streams OK`.
4. Caption linted to READY with `ig-caption`.
