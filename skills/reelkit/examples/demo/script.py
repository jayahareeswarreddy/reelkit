"""reelkit demo: a 17 s reel about reelkit itself, in the v2 style. Everything it shows is real: the terminal lists
this reel's own voice take (scene lengths and word counts from timings.json) and the chips show its first words'
real timings. Build it with:  python voice.py && python build.py draft
"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))  # the reelkit skill folder
from kit.style import *
from kit.beat import Beat, use_scene_end

T = init(__file__)


def take_lines():
    return [("$ python voice.py", FG)] + [(f"{k}: {v['scene_dur']:.2f}s, {len(v['words'])} words", GREEN)
                                          for k, v in T.items()]


def words_card():
    ws = T["S0_Intro"]["words"][:4]
    c = card(6.8, 2.2).move_to(UP * 0.6)
    chips = VGroup(*[chip(f"{w['w'].strip(':,.')} {w['t']:.2f}s", ACCENT, 22) for w in ws]) \
        .arrange_in_grid(rows=2, buff=(0.25, 0.3)).move_to(c[1])
    return VGroup(c, chips)


def scene_end(i):
    return {"c": words_card()} if i == 1 else {}


use_scene_end(scene_end)


class Cover(Scene):
    def construct(self):
        self.camera.background_color = BG
        top = VGroup(txt("REEL", 120, FG, True), txt("KIT", 120, ACCENT, True)).arrange(DOWN, buff=0.1)
        top.move_to(UP * 4.3)
        term = terminal(take_lines(), title="reelkit").next_to(top, DOWN, buff=0.6)
        self.add(top, term)


class S0_Intro(Beat):
    KEY, I = "S0_Intro", 0

    def construct(self):
        title = VGroup(txt("REEL", 130, FG, True), txt("KIT", 130, ACCENT, True)).arrange(DOWN, buff=0.1)
        title.move_to(UP * 0.8)
        self.sfx("whoosh", gain=0.6)
        self.play(enter(title, 0.6))
        sub = ui("script in, finished reel out", 30, DIM, True).next_to(title, DOWN, buff=0.5)
        self.until("finished")
        self.play(enter(sub, 0.4))
        if self.left(0.4) > 0.04:
            self.wait(self.left(0.4))
        self.play(FadeOut(VGroup(title, sub), shift=UP * 0.4, rate_func=EASE), run_time=0.35)
        self.finish()


class S1_Voice(Beat):
    KEY, I = "S1_Voice", 1

    def construct(self):
        lines = take_lines()
        term = terminal(lines, title="reelkit").move_to(UP * 0.6)
        body = term[1]
        for ln in body[1:]:
            ln.set_opacity(0)
        self.sfx("pop")
        self.play(enter(term[0]), FadeIn(body[0]), run_time=0.45)
        self.until("take")
        self.sfx_run("tick", len(body) - 1, 0.6)
        self.play(LaggedStart(*[ln.animate.set_opacity(1) for ln in body[1:]], lag_ratio=0.3), run_time=0.6)
        self.until("timed")
        self.swap(term, words_card(), rt=0.4)
        self.finish()


class S2_Sync(Beat):
    KEY, I = "S2_Sync", 2

    def construct(self):
        self.restore()
        self.play(FadeOut(self.m["c"], shift=UP * 0.3), run_time=0.25)
        self.go_light(0.5)
        code = [('self.until("words")', INK), ("self.swap(old, new)", INK), ("self.go_light()", "#2F5BD3")]
        w = window(6.8, 3.0, "script.py", light=True).move_to(UP * 0.6)
        tl = VGroup(*[Text(s, font=MONO, font_size=26, color=c) for s, c in code]) \
            .arrange(DOWN, aligned_edge=LEFT, buff=0.22).next_to(w[2], DR, buff=0)
        self.play(enter(w, 0.4))
        self.sfx_run("tick", 3, 0.6)
        self.play(LaggedStart(*[FadeIn(t, shift=RIGHT * 0.2) for t in tl], lag_ratio=0.35), run_time=0.6)
        self.until("captions")
        self.play(Indicate(tl[2], color=ACCENT, scale_factor=1.08), run_time=0.4)
        if self.left(0.85) > 0.04:
            self.wait(self.left(0.85))
        self.play(FadeOut(VGroup(w, tl)), run_time=0.25)
        self.go_dark(0.5)
        self.finish()


class S3_End(Beat):
    KEY, I = "S3_End", 3

    def construct(self):
        save, cta = save_cta("QUESTION", "Your topic?", y=0.9)
        self.until("question")
        self.sfx("pop", pitch=1.2)
        self.play(FadeIn(save, scale=1.6), FadeIn(cta, shift=UP * 0.3), run_time=0.4)
        case = card(6.8, 1.2).move_to(UP * 2.6)
        case.add(ui("Q: what should the next reel explain?", 26, FG, True).move_to(case[1]))
        self.until("what")
        self.play(enter(case, 0.4))
        panel, anchor = comment_box()
        panel.move_to(DOWN * 1.7)
        self.until("tell")
        self.play(enter(panel, 0.35))
        self.type_in("my answer: ", anchor, 24, DIM, rt=0.6)
        self.finish()
