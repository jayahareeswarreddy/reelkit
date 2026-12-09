"""Look of reelkit videos (v2): palette, text, the plot canvas, real-UI pieces (card, window, terminal, browser,
chip, comment box), a value row with one shared baseline, and the poll-card ending (poll; save_cta is the
older sticker + pill).

    from kit.style import *          # also does `from manim import *`
    T = init(__file__)               # frame setup + timings.json of the video's folder
"""
import json, os, pathlib, sys
import numpy as np
from manim import *

BG = "#0B0C0F"            # v2 (2026-12-09): near-black, muted; ONE accent colour per scene, little glow
CYAN = "#4FD1FF"; VIOLET = "#B388FF"; AMBER = "#FFC857"
GREEN = "#5EE6A0"; RED = "#FF6B6B"; FG = "#ECEEF1"; DIM = "#8A9099"; PINK = "#FF8FB1"
ACCENT = "#5B8CFF"         # the selection-box blue the captions use; default accent for UI
CARD = "#15171C"; LINE = "#2A2E36"     # real-UI cards on the dark background
PAPER = "#EEEDEA"; INK = "#14161A"     # the light-mode section (switch with Beat.go_light / go_dark)
_WIN, _MAC = os.name == "nt", sys.platform == "darwin"
MONO = os.environ.get("REELKIT_MONO_FONT", "Consolas" if _WIN else "Menlo" if _MAC else "DejaVu Sans Mono")
SANS = "Montserrat"

# v2 layout: the top ~4.3 units belong to the kinetic headline captions (kit/build.py), so there is no header
# and the stage sits lower. There are no bottom captions any more; Instagram's own UI covers y < -5.3.
SC, CY = 3.0, 0.6          # the plot square: box coords (u, v) in [-1.1, 1.1]^2 -> 6.6 x 6.6 at (0, 0.6)
ROW_Y = -3.45              # value row / CTA row under the stage
STAGE_TOP = 4.2            # keep every visual below this line (the captions live above it)
DRAFT = os.environ.get("VID_DRAFT") == "1"


def init(script_file):
    """vertical 9:16 frame. Draft: 540x960, final: 1080x1920. Both at 30 fps, so timing problems show in drafts."""
    config.pixel_width, config.pixel_height = (540, 960) if DRAFT else (1080, 1920)
    config.frame_rate = 30
    config.frame_height = 16.0
    config.frame_width = 9.0
    config.background_color = BG
    here = pathlib.Path(script_file).parent
    from kit import beat
    beat.HERE = here
    beat.T = json.loads((here / "timings.json").read_text())
    return beat.T


def Q(u, v):
    """box coordinates -> scene point"""
    return np.array([SC * u, CY + SC * v, 0.0])


def txt(s, size=40, color=FG, bold=False, **kw):
    return Text(s, font=MONO, font_size=size, color=color, weight=BOLD if bold else NORMAL, **kw)


def box(w, h, color, fill=0.08, r=0.2, sw=3):
    return RoundedRectangle(corner_radius=r, width=w, height=h, stroke_color=color, stroke_width=sw,
                            fill_color=color, fill_opacity=fill)


def bubble(s, color, size=34, fill=0.10):
    t = txt(s, size, color, True)
    return VGroup(box(t.width + 0.8, t.height + 0.6, color, fill, 0.35), t)


def glow(mob, color, w=5):
    layers = [mob.copy().set_stroke(color, w * k, opacity=op) for k, op in ((5, 0.06), (3.2, 0.12), (2, 0.24))]
    return VGroup(*layers, mob.copy().set_stroke(color, w, 1))


def canvas():
    side = 2.2 * SC
    fr = Square(side).move_to(Q(0, 0)).set_stroke(DIM, 2, 0.35)
    ticks = np.linspace(-1.1, 1.1, 12)[1:-1]
    grid = VGroup(*[Line(Q(t, -1.1), Q(t, 1.1)) for t in ticks],
                  *[Line(Q(-1.1, t), Q(1.1, t)) for t in ticks]).set_stroke(FG, 1, 0.06)
    return VGroup(grid, fr).set_z_index(-3)


def axis_labels(ylab, xlab, size=24):
    """outside the plot (top-left, bottom-right), so curves and boundaries never cross them"""
    yl = txt(ylab, size, DIM, True).next_to(Q(-1.1, 1.1), UR, buff=0.12)
    xl = txt(xlab, size, DIM, True).next_to(Q(1.1, -1.1), DL, buff=0.12)
    return VGroup(yl, xl).set_z_index(4)


def header(s, color):
    return txt(s, 44, color, True).move_to(UP * 5.4)


def value_row(groups, x=-3.3, y=ROW_Y, size=26, gap=2):
    """A row like  "step 12   loss 0.31   accuracy 96%"  built as ONE Text, so every word sits on one baseline.
    groups: [[(text, color), ...], ...]. Returns a VGroup with one sub-group per group, so row[1] can be
    boxed or indicated. Pad values to a fixed width (f"{k:<3}") so the columns don't move as numbers change."""
    s, t2c, cuts, glyphs = "", {}, [], 0
    for gi, g in enumerate(groups):
        if gi:
            s += " " * gap
        for pi, (p, col) in enumerate(g):
            if pi:
                s += " "
            a = len(s)
            s += p
            if col != DIM:
                t2c[f"[{a}:{len(s)}]"] = col
            glyphs += len(p.replace(" ", ""))
        cuts.append(glyphs)
    full = txt(s, size, DIM, True, t2c=t2c)
    row, a = VGroup(), 0
    for b in cuts:
        row.add(VGroup(*full[a:b]))
        a = b
    row.shift([x - full.get_left()[0], y - full.get_y(), 0])
    return row.set_z_index(6)


def save_cta(sticker="SAVE THIS", text="Follow me for more", y=ROW_Y):
    """the ending: a tilted sticker + a pill, centred under the plot. Give each reel its own words
    (see openings_endings.md); the defaults are the retired lines."""
    lab = txt(sticker, 26, AMBER, True)
    save = VGroup(box(max(2.3, lab.width + 0.5), 0.75, AMBER, 0.15, 0.2, 4), lab)
    save[1].move_to(save[0])
    cta = bubble(text, AMBER, 30, 0.15)
    VGroup(save, cta).arrange(RIGHT, buff=0.25).move_to(UP * y)
    save.rotate(-0.08)
    return save, cta


def poll(question, options, w=6.8, label="QUESTION FOR YOU"):
    """the ending's answer choices: a poll card like an Instagram poll sticker. A small label, the question in bold,
    then one row per option with a letter badge. Neutral colours (the UI palette), one accent on the badges.
    Returns VGroup(card, label, question, rows); rows[i] is option i (reveal them one by one, Indicate one when the
    voice names it); rows[i][0] is its background: outline that one (rows[i][0].animate.set_stroke(ACCENT, 2)), not
    the whole row, or the text gets an outline too. Never mark the right answer.
    Keep options short (1-4 words) so each fits one row. A long question wraps onto two lines."""
    q = ui(question, 30, FG, True)
    if q.width > w - 0.9:                     # too long for one line: wrap onto two balanced lines, don't shrink
        words = question.split()
        best = min(range(1, len(words)), key=lambda k: abs(len(" ".join(words[:k])) - len(" ".join(words[k:]))))
        q = VGroup(ui(" ".join(words[:best]), 30, FG, True), ui(" ".join(words[best:]), 30, FG, True))             .arrange(DOWN, buff=0.12)
        if q.width > w - 0.9:
            q.scale_to_fit_width(w - 0.9)
    lab = ui(label, 18, DIM, True)
    rows = VGroup()
    for k, o in enumerate(options):
        bg = RoundedRectangle(corner_radius=0.32, width=w - 0.7, height=0.78).set_fill("#1D2027", 1)             .set_stroke(LINE, 1.2)
        badge = VGroup(Circle(0.22).set_fill(ACCENT, 0.18).set_stroke(ACCENT, 1.2),
                       ui("ABCDEF"[k], 20, ACCENT, True))
        badge[1].move_to(badge[0])
        badge.move_to(bg).align_to(bg, LEFT).shift(RIGHT * 0.25)
        t = ui(o, 24, FG, True).next_to(badge, RIGHT, buff=0.25)
        rows.add(VGroup(bg, badge, t))
    rows.arrange(DOWN, buff=0.2)
    body = VGroup(lab, q, rows).arrange(DOWN, buff=0.32)
    body[1].shift(UP * 0.05)
    c = card(w, body.height + 0.9)
    body.move_to(c[1])
    return VGroup(c, lab, q, rows)


def loop_ring(items, r=2.0, c=None, size=32):
    """GUESS -> LOSS -> ... style loop: items = [(text, color), ...] placed clockwise from the top.
    Returns (labels, arcs); labels start dimmed (opacity 0.25)."""
    c = Q(0, 0) if c is None else c
    n = len(items)
    angs = [PI / 2 - k * TAU / n for k in range(n)]
    labels = [txt(s, size, col, True).move_to(c + r * np.array([np.cos(a), np.sin(a), 0])).set_z_index(10)
              .set_opacity(0.25) for a, (s, col) in zip(angs, items)]
    gap = 0.42 if n == 4 else 0.5
    arcs = VGroup(*[Arc(radius=r, start_angle=a - gap, angle=-(TAU / n - 2 * gap), arc_center=c, color=DIM,
                        stroke_width=3).add_tip(tip_length=0.18) for a in angs]).set_z_index(10)
    return labels, arcs


def scrim():
    return Square(2.2 * SC).move_to(Q(0, 0)).set_stroke(width=0).set_fill(BG, 0.86).set_z_index(9)


# ---------------------------------------------------------------- v2: real-UI building blocks (2026-12-09)
# The reference reel looked premium because it showed things people recognise (app windows, a terminal, a
# browser bar, cards with soft shadows, a comment box) instead of neon boxes. Use these; one accent per scene.
UI = os.environ.get("REELKIT_UI_FONT", "Segoe UI" if _WIN else "Helvetica Neue" if _MAC else "DejaVu Sans")  # MONO for code
EASE = rate_functions.ease_out_cubic


def ui(s, size=26, color=FG, bold=False, **kw):
    return Text(s, font=UI, font_size=size, color=color, weight=BOLD if bold else NORMAL, **kw)


def card(w, h, light=False, r=0.28, stroke=None):
    """a rounded card with a soft drop shadow (four stacked translucent layers under it)"""
    face = RoundedRectangle(corner_radius=r, width=w, height=h).set_fill("#FFFFFF" if light else CARD, 1) \
        .set_stroke(stroke or ("#D9D7D2" if light else LINE), 1.5)
    n = 4 if not light else 7
    sh = VGroup(*[RoundedRectangle(corner_radius=r + 0.05 * i, width=w + 0.12 * i, height=h + 0.12 * i)
                  .set_fill(BLACK, 0.18 if not light else 0.022).set_stroke(width=0).move_to(face)
                  .shift(DOWN * (0.1 + 0.04 * i)) for i in range(1, n + 1)])
    return VGroup(sh, face)


def window(w, h, title="", light=False):
    """an app window: card + title bar with the three dots and a centred title. win[2] is the body anchor
    (a point just under the bar, left-aligned): put content with .next_to(win[2], DR, buff=0) or .move_to."""
    c = card(w, h, light)
    top = c[1].get_top()
    dots = VGroup(*[Circle(0.07).set_fill(col, 1).set_stroke(width=0) for col in ("#FF5F57", "#FEBC2E", "#28C840")]) \
        .arrange(RIGHT, buff=0.12).move_to(top + DOWN * 0.3).align_to(c[1], LEFT).shift(RIGHT * 0.3)
    bar = VGroup(dots, Line(c[1].get_left() + DOWN * 0, c[1].get_right()).set_y(top[1] - 0.6)
                 .set_stroke("#D9D7D2" if light else LINE, 1.2))
    if title:
        bar.add(ui(title, 20, "#6B6F76" if light else DIM).move_to(top + DOWN * 0.3))
    body = Dot(c[1].get_corner(UL) + RIGHT * 0.35 + DOWN * 0.85, radius=0.001).set_opacity(0)
    return VGroup(c, bar, body)


def terminal(lines, w=6.8, h=None, title="terminal", light=False):
    """lines: [(text, color), ...] in MONO; returns VGroup(window, text_lines)"""
    tl = VGroup(*[Text(s, font=MONO, font_size=22, color=col) for s, col in lines]).arrange(DOWN, aligned_edge=LEFT,
                                                                                           buff=0.16)
    h = h or tl.height + 1.4
    win = window(w, h, title, light)
    tl.next_to(win[2], DR, buff=0).shift(LEFT * 0.01)
    return VGroup(win, tl)


def browser(url, w=6.8, h=4.2, light=False):
    """a browser window with the address in a pill; returns VGroup(window, url_pill)"""
    win = window(w, h, "", light)
    t = Text(url, font=MONO, font_size=20, color="#3A3D42" if light else FG)
    pill = VGroup(RoundedRectangle(corner_radius=0.2, width=min(w - 2.2, t.width + 0.6), height=0.4)
                  .set_fill("#F1F0ED" if light else "#1D2027", 1).set_stroke(width=0), t)
    pill[1].move_to(pill[0])
    pill.move_to(win[0][1].get_top() + DOWN * 0.3).shift(RIGHT * 0.45)
    return VGroup(win, pill)


def chip(s, color=ACCENT, size=20):
    t = ui(s, size, color, True)
    return VGroup(RoundedRectangle(corner_radius=0.18, width=t.width + 0.4, height=t.height + 0.24)
                  .set_fill(color, 0.16).set_stroke(color, 1.2, 0.6), t.copy()).arrange(ORIGIN)


def comment_box(w=6.8):
    """an Instagram-style comment panel for the acted-out ending. Returns (panel, input_anchor):
    type the answer at input_anchor with Beat.type_in."""
    c = card(w, 2.6)
    title = ui("Comments", 24, FG, True).move_to(c[1].get_top() + DOWN * 0.4)
    av = Circle(0.24).set_fill("#2A2E36", 1).set_stroke(width=0).move_to(c[1].get_corner(DL) + UR * 0.55 + UP * 0.1)
    field = RoundedRectangle(corner_radius=0.3, width=w - 1.5, height=0.6).set_fill("#1D2027", 1) \
        .set_stroke(LINE, 1).next_to(av, RIGHT, buff=0.25)
    send = Circle(0.2).set_fill(ACCENT, 1).set_stroke(width=0).move_to(field.get_right() + LEFT * 0.35)
    anchor = Dot(field.get_left() + RIGHT * 0.3, radius=0.001).set_opacity(0)
    return VGroup(c, title, av, field, send, anchor), anchor


def enter(mob, rt=0.45):
    """the default entrance: rise + settle with an ease-out (no linear moves)"""
    return FadeIn(mob, shift=UP * 0.3, scale=0.96, rate_func=EASE, run_time=rt)
