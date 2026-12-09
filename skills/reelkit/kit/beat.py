"""Beat: the scene base class. Syncs animation to the voice's word timings, keeps one continuous canvas
(restore = the previous scene's last frame) and records sound-effect cues for the build.

In script.py:
    T = init(__file__)
    def scene_end(i): ...            # fresh mobjects for the last frame of scene i
    use_scene_end(scene_end)
    class S1_Data(Beat):
        KEY, I = "S1_Data", 1
        def construct(self):
            self.restore()
            self.until("spirals"); self.sfx("pop"); self.play(...)
            self.finish()
"""
import json, pathlib
from manim import Scene, FadeIn, FadeOut, UP

HERE = None      # set by kit.style.init()
T = None
_END = None
BG = "#0B0C0F"
PAPER = "#EEEDEA"


def use_scene_end(fn):
    global _END
    _END = fn


class Beat(Scene):
    KEY = ""
    I = 0
    LIGHT = False          # True for scenes that start in the light-mode section (after go_light)

    def setup(self):
        self.camera.background_color = PAPER if self.LIGHT else BG
        self.info = T[self.KEY]
        self.ws = [w["w"].lower().strip(".,:!?") for w in self.info["words"]]
        self.cues = []
        self.modes = [[0.0, "light" if self.LIGHT else "dark"]]   # for the captions' colours

    @property
    def now(self):
        return self.renderer.time

    # ---- timing
    def _idx(self, word, nth):
        idx = [i for i, w in enumerate(self.ws) if w == word.lower()]
        if len(idx) <= nth:
            raise KeyError(f"{self.KEY}: word '{word}' (#{nth}) is not in the narration: {' '.join(self.ws)}")
        return idx[nth]

    def at(self, word, nth=0):
        return self.info["words"][self._idx(word, nth)]["t"]

    def until(self, word, nth=0, lead=0.12):
        dt = self.at(word, nth) - lead - self.now
        if dt > 0.04:
            self.wait(dt)

    def left(self, margin=0.0):
        """seconds of this scene's audio still to come"""
        return self.info["scene_dur"] - margin - self.now

    def finish(self):
        dt = self.info["scene_dur"] - self.now
        over = 0.0
        if dt > 0.04:
            self.wait(dt)
        elif dt < -0.04:
            over = -dt
            print(f"!! OVERRUN {self.KEY}: animation {self.now:.2f}s > audio {self.info['scene_dur']:.2f}s")
        out = HERE / "build" / "cues"
        out.mkdir(parents=True, exist_ok=True)
        (out / f"{self.KEY}.json").write_text(json.dumps({"cues": self.cues, "overrun": round(over, 3),
                                                          "modes": self.modes}))

    # ---- sound effects (placed by the build; see kit/sfx.py for the sounds)
    def sfx(self, name, at=None, gain=1.0, pitch=1.0):
        self.cues.append({"t": round(self.now if at is None else at, 3), "s": name, "g": gain, "p": pitch})

    def sfx_run(self, name, n, span, gain=0.7, rise=0.25):
        """n cues spread over `span` seconds from now (for LaggedStart reveals), pitch rising a little"""
        for k in range(n):
            self.sfx(name, at=self.now + span * k / max(1, n), gain=gain, pitch=1 + rise * k / max(1, n - 1))

    # ---- canvas
    def restore(self):
        self.m = _END(self.I - 1)
        for v in self.m.values():
            self.add(v)

    # ---- v2 (2026-12-09): the reference-reel moves
    def swap(self, old, new, rt=0.45, sound=True):
        """change the visual (one new visual per sentence): the old one lifts away, the new one rises in"""
        from manim import FadeOut, FadeIn, DOWN
        from kit.style import EASE
        if sound:
            self.sfx("whoosh", gain=0.45)
        olds = [FadeOut(o, shift=UP * 0.4, scale=1.04, rate_func=EASE) for o in (old if isinstance(old, (list, tuple)) else [old]) if o is not None]
        self.play(*olds, FadeIn(new, shift=UP * 0.4, scale=0.96, rate_func=EASE), run_time=rt)

    def _iris(self, color, rt):
        from manim import Circle, ORIGIN
        c = Circle(0.01).set_fill(color, 1).set_stroke(width=0).move_to(ORIGIN).set_z_index(-50)
        self.add(c)
        self.sfx("whoosh", gain=0.6)
        self.play(c.animate.scale(1300), run_time=rt)
        self.camera.background_color = color
        self.remove(c)
        self.modes.append([round(self.now - rt / 2, 3), "light" if color == PAPER else "dark"])

    def go_light(self, rt=0.6):
        """circular wipe to the light (paper) section. Objects drawn for the dark section must be swapped for
        their light versions (card(light=True), window(light=True), INK text); the next scene sets LIGHT = True."""
        self._iris(PAPER, rt)

    def go_dark(self, rt=0.6):
        self._iris(BG, rt)

    def type_in(self, s, anchor, size=26, color=None, rt=None):
        """type text letter by letter at an anchor (left-aligned), with a tick per letter and a caret"""
        from manim import AddTextLetterByLetter, Rectangle, RIGHT, LEFT
        from kit.style import ui, FG
        t = ui(s, size, color or FG, True)
        t.move_to(anchor.get_center(), aligned_edge=LEFT) if hasattr(anchor, "get_center") else t.move_to(anchor)
        t.align_to(anchor, LEFT)
        rt = rt or max(0.25, 0.08 * len(s))
        self.sfx_run("tick", len(s), rt, gain=0.35, rise=0.1)
        self.play(AddTextLetterByLetter(t), run_time=rt)
        caret = Rectangle(width=0.035, height=t.height * 1.3).set_fill(color or FG, 1).set_stroke(width=0) \
            .next_to(t, RIGHT, buff=0.05)
        self.add(caret)
        return t, caret

    def swap_header(self, s, color, extra=(), rt=0.35, sound=True):
        """v1 only. The v2 style has NO header: the kinetic captions at the top are the headline."""
        from kit.style import header
        new = header(s, color)
        anims = [FadeOut(self.m["hd"], shift=UP * 0.25)] if "hd" in self.m else []
        if sound:
            self.sfx("whoosh", gain=0.6)
        self.play(*anims, FadeIn(new, shift=UP * 0.25), *extra, run_time=rt)
        self.m["hd"] = new
