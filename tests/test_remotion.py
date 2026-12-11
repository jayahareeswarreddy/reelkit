"""Remotion kit tests that need no Node, no network and no scipy: the scaffolder, the template's data, word timing lookups.
Run:  python -m unittest discover -s tests -v"""
import ast, json, os, pathlib, re, shutil, subprocess, sys, tempfile, unittest

SKILL = pathlib.Path(__file__).resolve().parents[1] / "skills" / "reelkit"
RV = SKILL / "remotion" / "rv.py"
TEMPLATE = SKILL / "remotion" / "template"
sys.path.insert(0, str(SKILL))

from kit.rvmix import Timings  # noqa: E402


class Scaffold(unittest.TestCase):
    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_new_copies_the_template_and_fills_the_skill_path(self):
        env = {**os.environ, "REELKIT_PROJECTS": str(self.tmp)}
        env.pop("REELKIT_NODE_MODULES", None)
        subprocess.run([sys.executable, str(RV), "new", "t", "Vector Databases", "--no-install"], cwd=self.tmp, env=env,
                       check=True, capture_output=True)
        p = self.tmp / "t"
        for f in ("voice.py", "cues.py"):
            src = (p / f).read_text(encoding="utf-8")
            self.assertNotIn("__SKILL__", src, f)
            ast.parse(src)
        for f in ("Reel.tsx", "Scenes.tsx", "ui.tsx", "lib.tsx", "reel.config.ts", "Cover.tsx", "Root.tsx"):
            self.assertTrue((p / "rv" / "src" / f).exists(), f)
        self.assertFalse((p / "rv" / "src" / "timings.json").exists(), "a new reel must not inherit the demo's timings")
        self.assertFalse((p / "rv" / "node_modules").exists())
        self.assertTrue(list((p / "rv" / "public").glob("*.ttf")))
        self.assertIn("Vector Databases", (p / "facts.md").read_text(encoding="utf-8"))
        self.assertEqual(json.loads((p / "rv" / "package.json").read_text(encoding="utf-8"))["name"], "t")

    def test_new_refuses_an_existing_folder(self):
        (self.tmp / "t").mkdir()
        r = subprocess.run([sys.executable, str(RV), "new", "t", "X", "--no-install"], cwd=self.tmp,
                           env={**os.environ, "REELKIT_PROJECTS": str(self.tmp)}, capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)


class Template(unittest.TestCase):
    def setUp(self):
        self.T = json.loads((TEMPLATE / "src" / "timings.json").read_text(encoding="utf-8"))

    def script(self):
        src = (TEMPLATE / "voice.py").read_text(encoding="utf-8")
        tree = ast.parse(src)
        for node in tree.body:
            if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "SCRIPT":
                return ast.literal_eval(node.value)
        self.fail("no SCRIPT in template voice.py")

    def test_demo_timings_match_the_demo_script(self):
        S = self.script()
        self.assertEqual(list(S), list(self.T))
        for k, text in S.items():
            words = [re.sub(r"[^a-z0-9']", "", w.lower()) for w in re.findall(r"[\w']+", text)]
            got = [re.sub(r"[^a-z0-9']", "", w["w"].lower()) for w in self.T[k]["words"]]
            self.assertEqual(words, got, k)

    def test_scene_list_matches_the_script_keys(self):
        cfg = (TEMPLATE / "src" / "reel.config.ts").read_text(encoding="utf-8")
        line = next(l for l in cfg.splitlines() if l.startswith("export const SCENE_LIST"))
        keys = re.findall(r'\["(S\d+_\w+)",', line)
        self.assertEqual(keys, list(self.script()))

    def test_every_word_the_scenes_wait_for_is_spoken(self):
        words = {k: [re.sub(r"[^a-z0-9']", "", w["w"].lower()) for w in v["words"]] for k, v in self.T.items()}
        src = (TEMPLATE / "src" / "Scenes.tsx").read_text(encoding="utf-8")
        blocks = re.split(r'const K = "(S\d+_\w+)";', src)   # [before, key1, body1, key2, body2, ...]
        n = 0
        for key, body in zip(blocks[1::2], blocks[2::2]):
            for word, nth in re.findall(r'\bat\(K, "([^"]+)"(?:, (\d+))?\)', body):
                n += 1
                self.assertGreater(words[key].count(word), int(nth or 0), f'{key}: at(K, "{word}", {nth or 0}) is never spoken')
        self.assertGreater(n, 10)


class WordLookup(unittest.TestCase):
    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp())
        shutil.copy(TEMPLATE / "src" / "timings.json", self.tmp / "timings.json")
        (self.tmp / "cues.py").write_text("")
        self.T = Timings(str(self.tmp / "cues.py"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_finds_a_word_and_its_second_occurrence(self):
        first, second = self.T.w("S3_End", "a"), self.T.w("S3_End", "a", 1)
        self.assertLess(first, second)

    def test_a_missing_word_lists_the_scene_words(self):
        with self.assertRaises(SystemExit) as e:
            self.T.w("S3_End", "banana")
        self.assertIn("question", str(e.exception))


if __name__ == "__main__":
    unittest.main()
