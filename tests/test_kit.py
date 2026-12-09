"""reelkit tests that need no Manim and no network: captions, light/dark colours, the voice helpers, the scaffolder.
Run:  python -m unittest discover -s tests -v"""
import ast, json, pathlib, re, shutil, subprocess, sys, tempfile, unittest

SKILL = pathlib.Path(__file__).resolve().parents[1] / "skills" / "reelkit"
sys.path.insert(0, str(SKILL))

from kit import build as kb  # noqa: E402

WORDS_A = ["Meet", "the", "API,", "the", "invisible", "waiter", "behind", "every", "app."]
WORDS_B = ["Now,", "a", "question", "for", "you."]


def timings(words, start=0.2, step=0.3):
    return [{"w": w.strip(",."), "t": round(start + i * step, 3), "d": 0.25} for i, w in enumerate(words)]


def make_project(tmp, modes_b=None):
    T = {"S0_Intro": {"text": " ".join(WORDS_A), "audio_dur": 3.5, "scene_dur": 3.5, "words": timings(WORDS_A)},
         "S1_End": {"text": " ".join(WORDS_B), "audio_dur": 2.5, "scene_dur": 2.5, "words": timings(WORDS_B)}}
    (tmp / "timings.json").write_text(json.dumps(T))
    cues = tmp / "build" / "cues"
    cues.mkdir(parents=True)
    (cues / "S0_Intro.json").write_text(json.dumps({"cues": [], "overrun": 0, "modes": [[0.0, "dark"]]}))
    (cues / "S1_End.json").write_text(json.dumps({"cues": [], "overrun": 0, "modes": modes_b or [[0.0, "dark"]]}))
    (tmp / "build.py").write_text("")
    return [3.5, 2.5]


def captions(tmp, key=("api", "question"), mode="final"):
    b = kb.Build(str(tmp / "build.py"), "Test", set(key), mode)
    b.captions(make_project.durs)
    return (tmp / "build" / "captions.ass").read_text(encoding="utf-8")


class Captions(unittest.TestCase):
    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def build(self, modes_b=None, mode="final"):
        make_project.durs = make_project(self.tmp, modes_b)
        return captions(self.tmp, mode=mode)

    def dialogues(self, ass):
        return [l for l in ass.splitlines() if l.startswith("Dialogue:")]

    def test_one_event_per_spoken_word(self):
        ev = [l for l in self.dialogues(self.build()) if ",W,," in l or ",K,," in l]
        self.assertEqual(len(ev), len(WORDS_A) + len(WORDS_B))

    def test_key_terms_use_serif_style_and_get_a_selection_box(self):
        ass = self.build()
        keys = [l for l in self.dialogues(ass) if ",K,," in l]
        self.assertEqual(sorted(l.rsplit("}", 1)[1] for l in keys), ["API", "question"])
        boxes = [l for l in self.dialogues(ass) if ",B,," in l]
        self.assertEqual(len(boxes), 2 * len(keys))          # a box and its handles per key term
        self.assertIn("Instrument Serif", ass)

    def test_words_stay_inside_the_frame_and_near_the_top(self):
        for res in ("final", "draft"):
            ass = self.build(mode=res)
            W, H = (1080, 1920) if res == "final" else (540, 960)
            for l in self.dialogues(ass):
                m = re.search(r"\\pos\((-?\d+),(-?\d+)\)", l)
                x, y = int(m.group(1)), int(m.group(2))
                self.assertTrue(0 <= x < W, l)
                self.assertTrue(0 < y < H * 0.3, l)               # the headline lives in the top 30 %
            shutil.rmtree(self.tmp / "build")

    def test_phrases_hold_at_most_four_words(self):
        ass = self.build()
        starts = {}
        for l in self.dialogues(ass):
            if ",W,," in l or ",K,," in l:
                end = l.split(",")[2]
                starts.setdefault(end, 0)
                starts[end] += 1
        self.assertLessEqual(max(starts.values()), 4)

    def test_light_section_uses_dark_ink(self):
        ass = self.build(modes_b=[[0.0, "light"]])
        end_words = [l for l in self.dialogues(ass) if ",W,," in l][-len(WORDS_B) + 1:]
        for l in end_words:
            self.assertIn(r"\c&H1A1614&", l)

    def test_wipe_during_a_phrase_recolours_the_words(self):
        # the wipe back to dark lands inside the phrase "a question for you." (words at 0.5, 0.8, 1.1, 1.4 s)
        ass = self.build(modes_b=[[0.0, "light"], [1.0, "dark"]])
        dark = ("&HFFFFFF&", "&HB4ADA6&", "&HFFE2D2&")
        lit = [l for l in self.dialogues(ass) if (",W,," in l or ",K,," in l) and
               (r"\c&H1A1614&" in l or r"\c&HFF7D4C&" in l)]
        self.assertTrue(lit)
        recoloured = [l for l in lit if any(rf"\c{c})" in l for c in dark)]
        self.assertEqual(len(recoloured), 2)        # "a" (already grey) and "question" were on screen at 1.0 s


class Voice(unittest.TestCase):
    def test_say_map_and_word_normalising(self):
        from kit import voice
        self.assertEqual(voice.spoken("RAG and RAGs", voice.SAY), "rag and RAGs")
        self.assertEqual(voice.norm("Here’s,"), "here's")



class Pronunciation(unittest.TestCase):
    """kit/pron.compare(): script words vs what Whisper heard (no Whisper needed for these)."""

    def setUp(self):
        from kit import pron
        self.compare = pron.compare

    def test_a_clean_take_has_no_flags(self):
        self.assertEqual(self.compare(["The", "server", "answers"], [("The", 0.9), ("server", 0.95), ("answers.", 0.9)]), [])

    def test_a_changed_word_is_flagged(self):
        flags = self.compare(["a", "crashed", "server"], [("a", 0.9), ("crash", 0.9), ("server", 0.9)])
        self.assertEqual([(f[0], f[1]) for f in flags], [("crashed", "crash")])

    def test_digits_compounds_and_respellings_pass(self):
        self.assertEqual(self.compare(["twenty", "six", "degrees"], [("26", 0.9), ("degrees", 0.9)]), [])
        self.assertEqual(self.compare(["open", "localhost", "now"], [("open", 0.9), ("local", 0.9), ("host", 0.9),
                                                                      ("now", 0.9)]), [])
        self.assertEqual(self.compare(["say", "rag", "here"], [("say", 0.9), ("RAG", 0.9), ("here", 0.9)],
                                      also={"rag": "rag"}), [])

    def test_a_barely_heard_word_is_flagged_but_short_words_are_not(self):
        flags = self.compare(["a", "slash", "key"], [("a", 0.05), ("slash", 0.05), ("key", 0.9)])
        self.assertEqual([f[0] for f in flags], ["slash"])


class Scaffold(unittest.TestCase):
    def test_new_video_fills_every_placeholder(self):
        tmp = pathlib.Path(tempfile.mkdtemp())
        try:
            subprocess.run([sys.executable, str(SKILL / "new_video.py"), "t", "Vector Databases"], cwd=tmp, check=True,
                           capture_output=True)
            for f in ("script.py", "voice.py", "build.py"):
                src = (tmp / "t" / f).read_text(encoding="utf-8")
                self.assertNotRegex(src, r"__[A-Z]+__", f)
                ast.parse(src)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
