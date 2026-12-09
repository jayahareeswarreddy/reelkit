"""__TITLE__: vertical 1080x1920 Manim explainer, v2 style (built with reelkit; see SKILL.md "House style v2").
- S0 is the INTRO: the first spoken sentence names the topic, over a big title card (new wording every reel).
- One new visual per sentence (self.swap), real UI (window / terminal / browser / card / chip), one accent per scene.
- One light section in the middle (go_light ... go_dark). No header, no bottom captions: the kit draws the kinetic
  captions at the top, so keep every visual below STAGE_TOP.
- The ending asks the viewers a question and acts it out in a comment box. Every scene ends with self.finish().
"""
import pathlib, sys
sys.path.insert(0, r"__KIT__")  # the reelkit skill folder
from kit.style import *
from kit.beat import Beat, use_scene_end

T = init(__file__)


def scene_end(i):
    """fresh mobjects for the LAST frame of scene i; the next scene starts from exactly this (no visible cuts)"""
    m = {}
    if i == 1:
        m["w"] = terminal([("$ example", FG)], title="terminal").move_to(UP * 0.6)
    return m


use_scene_end(scene_end)


class Cover(Scene):
    """the first 0.6 s and the thumbnail: the topic's name big + the key visual, inside |y| < 6"""
    def construct(self):
        self.camera.background_color = BG
        top = VGroup(txt("__TOP1__", 96, FG, True), txt("__TOP2__", 96, ACCENT, True)).arrange(DOWN, buff=0.15)
        top.move_to(UP * 4.4)
        vis = terminal([("$ example", FG)], title="terminal").next_to(top, DOWN, buff=0.6)
        self.add(top, vis)


class S0_Intro(Beat):
    KEY, I = "S0_Intro", 0

    def construct(self):
        title = VGroup(txt("__TOP1__", 110, FG, True), txt("__TOP2__", 110, ACCENT, True)).arrange(DOWN, buff=0.1)
        title.move_to(UP * 1.2)
        self.sfx("whoosh", gain=0.6)
        self.play(enter(title, 0.6))
        self.wait(max(0.04, self.left(0.4)))
        self.play(FadeOut(title, shift=UP * 0.4, rate_func=EASE), run_time=0.35)
        self.finish()


class S1_Idea(Beat):
    KEY, I = "S1_Idea", 1

    def construct(self):
        self.restore()
        a = card(6.8, 2.0).move_to(UP * 0.6)
        a.add(ui("the analogy", 34, FG, True).move_to(a[1]))
        self.sfx("pop")
        self.play(enter(a))
        self.until("example")
        b = terminal([("$ example", FG)], title="terminal").move_to(UP * 0.6)
        self.swap(a, b)                                  # one new visual per sentence
        self.finish()


class S2_Light(Beat):
    KEY, I = "S2_Light", 2

    def construct(self):
        self.restore()
        self.play(FadeOut(self.m["w"]), run_time=0.25)
        self.go_light()                                  # the one light section
        w = window(6.8, 3.4, "app", light=True).move_to(UP * 0.6)
        w.add(ui("a real screen", 30, INK, True).move_to(w[0][1]))
        self.play(enter(w))
        self.wait(max(0.04, self.left(1.0)))
        self.play(FadeOut(w), run_time=0.3)
        self.go_dark()
        self.finish()


class S3_End(Beat):
    KEY, I = "S3_End", 3

    def construct(self):
        pl = poll("The case to solve?", ["Option one", "Option two", "Option three"]).move_to(UP * 1.2)
        card_, lab, q, rows = pl
        self.sfx("pop", pitch=1.3)
        self.play(enter(VGroup(card_, lab, q)))
        self.until("question")
        self.sfx_run("pop", len(rows), 0.45)
        self.play(LaggedStart(*[FadeIn(r, shift=UP * 0.15) for r in rows], lag_ratio=0.25), run_time=0.45)
        panel, anchor = comment_box()
        panel.next_to(pl, DOWN, buff=0.4)
        self.play(enter(panel))
        self.type_in("my answer: ", anchor, 24, DIM)     # act out the comment; never type the real answer
        self.finish()
