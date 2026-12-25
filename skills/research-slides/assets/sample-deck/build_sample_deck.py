#!/usr/bin/env python3
"""Build the two sample decks: the same invented study as a first draft (draft.pptx) and reworked (reworked.pptx).

    python3 build_sample_deck.py [--out FOLDER] [--sheets]

Everything here is invented: the city, the trees, the numbers and the three earlier studies. Charts are native
charts and drawings are native shapes, so every slide can be edited by hand. --sheets also renders each deck
with LibreOffice and pdftoppm and writes a contact sheet, draft.png and reworked.png.

Needs python-pptx (pip install python-pptx). --sheets also needs LibreOffice, pdftoppm and Pillow.
The script is kept so that the decks can be rebuilt; it is not a template engine for other talks.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

try:
    from pptx import Presentation
    from pptx.chart.data import CategoryChartData, XyChartData
    from pptx.dml.color import RGBColor
    from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_MARKER_STYLE, XL_TICK_LABEL_POSITION
    from pptx.enum.dml import MSO_LINE
    from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
    from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
    from pptx.oxml.ns import qn
    from pptx.util import Emu, Inches, Pt
except ImportError:
    sys.exit("python-pptx is missing: pip install python-pptx")

# The invented study: 1,840 trees planted 2016 to 2019, 460 a year (280 in closed pits, 180 in open strips),
# looked at every autumn for five years. Share still alive after each summer, in per cent.
CLOSED = [96, 93, 66, 59, 54]
OPEN = [97, 95, 91, 89, 88]
N_CLOSED, N_OPEN = 1120, 720
ALL = [(N_CLOSED * c + N_OPEN * o) / (N_CLOSED + N_OPEN) for c, o in zip(CLOSED, OPEN)]
LOST = [round(a - b, 1) for a, b in zip([100] + ALL, ALL)]                    # lost in each summer, points
THIRD_BY_YEAR = {"2018": 33, "2019": 31, "2020": 30, "2021": 14}             # closed pits, lost in their third summer
MOIST_CLOSED = [31, 24, 18, 14, 11, 9, 8, 7.5, 7]                             # soil water, % of volume, weeks without rain
MOIST_OPEN = [31, 28, 25, 22.5, 20, 18, 16, 14, 12]
WILT = 14
assert round(ALL[-1]) == 67 and sum(round(v) for v in LOST) == 33 and MOIST_CLOSED[3] == MOIST_OPEN[7] == WILT and sum(THIRD_BY_YEAR.values()) / 4 == CLOSED[1] - CLOSED[2]

INK, GREY, PALE, RUST, GREEN, WATER, SOIL, WHITE = (RGBColor.from_string(x) for x in
    ("1F2933", "6B7785", "E6E9ED", "C2512B", "2F7D5B", "2B6CB0", "9A6B43", "FFFFFF"))
FONT = "Calibri"
SIDE = 0.7   # inches left free at both sides


def inch(*v):
    return [Inches(x) for x in v]


def write(frame, lines, size=20, color=INK, bold=False, align=None, gap=6):
    """Fill a text frame. A line is a string or a list of (text, options) runs."""
    frame.word_wrap = True
    for k, line in enumerate(lines if isinstance(lines, list) else [lines]):
        p = frame.paragraphs[0] if k == 0 else frame.add_paragraph()
        p.space_after = Pt(gap)
        if align:
            p.alignment = align
        for text, opt in ([(line, {})] if isinstance(line, str) else line):
            r = p.add_run()
            r.text = text
            r.font.name, r.font.size = FONT, Pt(opt.get("size", size))
            r.font.bold, r.font.color.rgb = opt.get("bold", bold), opt.get("color", color)


def text(slide, x, y, w, h, lines, anchor=MSO_ANCHOR.TOP, **kw):
    b = slide.shapes.add_textbox(*inch(x, y, w, h))
    f = b.text_frame
    f.margin_left = f.margin_right = f.margin_top = f.margin_bottom = 0
    f.vertical_anchor = anchor
    write(f, lines, **kw)
    return b


def block(slide, kind, x, y, w, h, fill=None, line=None, width=1.0, name=""):
    s = slide.shapes.add_shape(kind, *inch(x, y, w, h))
    plain(s)
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid()
        s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb, s.line.width = line, Pt(width)
    if name:
        s.name = name
    return s


def plain(shape):
    """No shadow and no other effect taken from the theme."""
    style = shape._element.find(qn("p:style"))
    if style is not None:
        shape._element.remove(style)


def stroke(slide, x1, y1, x2, y2, color=GREY, width=1.5, dash=False, arrow=False):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, *inch(x1, y1, x2, y2))
    plain(c)
    c.line.color.rgb, c.line.width = color, Pt(width)
    if dash:
        c.line.dash_style = MSO_LINE.DASH
    if arrow:
        c.line._get_or_add_ln().append(c.line._ln.makeelement(qn("a:tailEnd"), {"type": "triangle", "w": "med", "len": "med"}))
    return c


def tree(slide, x, base, size=1.0, crown=GREEN, trunk=SOIL):
    """A small tree whose trunk stands on `base`; x is its middle."""
    block(slide, MSO_SHAPE.RECTANGLE, x - 0.045 * size, base - 0.62 * size, 0.09 * size, 0.62 * size, trunk)
    block(slide, MSO_SHAPE.OVAL, x - 0.36 * size, base - 1.25 * size, 0.72 * size, 0.78 * size, crown)


def new_deck():
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    return prs


def add(prs, title, notes="", size=30, y=0.45, h=1.0):
    s = prs.slides.add_slide(prs.slide_layouts[5])   # title only
    t = s.shapes.title
    t.left, t.top, t.width, t.height = inch(SIDE, y, 13.333 - 2 * SIDE, h)
    t.text_frame.vertical_anchor = MSO_ANCHOR.TOP
    t.text_frame.margin_left = t.text_frame.margin_right = 0
    write(t.text_frame, title, size=size, bold=True, align=PP_ALIGN.LEFT, gap=0)
    if notes:
        s.notes_slide.notes_text_frame.text = notes
    return s


def axis(a, size=16, line=True, grid=False, numbers=True):
    a.has_major_gridlines = grid
    a.tick_labels.font.size, a.tick_labels.font.name = Pt(size), FONT
    a.tick_labels.font.color.rgb = GREY
    a.format.line.color.rgb = GREY
    if grid:
        a.major_gridlines.format.line.color.rgb = PALE
    if not line:
        a.format.line.fill.background()
    if not numbers:
        a.tick_label_position = XL_TICK_LABEL_POSITION.NONE


def pin(chart, box, plot):
    """Fix the inside of the axes at `plot` (inches on the slide), so that shapes laid over it stay in place in every program."""
    x, y, w, h = box
    parts = [("x", (plot[0] - x) / w), ("y", (plot[1] - y) / h), ("w", plot[2] / w), ("h", plot[3] / h)]
    area = chart._chartSpace.chart.plotArea
    old = area.find(qn("c:layout"))
    if old is not None:
        area.remove(old)
    layout = area.makeelement(qn("c:layout"), {})
    manual = layout.makeelement(qn("c:manualLayout"), {})
    layout.append(manual)
    for tag, val in [("layoutTarget", "inner"), ("xMode", "edge"), ("yMode", "edge")] + [(k, f"{v:.4f}") for k, v in parts]:
        manual.append(manual.makeelement(qn(f"c:{tag}"), {"val": val}))
    area.insert(0, layout)


def describe(frame, name, words):
    """The name and the description that a screen reader gives for a chart."""
    c = frame._element.nvGraphicFramePr.cNvPr
    c.set("name", name)
    c.set("descr", words)


# ---------------------------------------------------------------------------------------------- reworked deck

def reworked() -> Presentation:
    prs = new_deck()

    s = add(prs, "Why street trees die in their third summer", size=44, y=2.3, h=0.9,
            notes="Good afternoon. In five weeks you renew the watering contract. I would like to show you one thing that contract could change.")
    text(s, SIDE, 3.35, 9.5, 1.2, ["Results of five autumn counts, for the parks committee of Arden"], size=24, color=GREY)
    text(s, SIDE, 6.55, 9, 0.4, ["An invented study, made to show how a deck can be reworked"], size=14, color=GREY)
    for k in range(6):
        tree(s, 7.75 + 0.95 * k, 6.45, 1.25, PALE if k in (2, 4) else GREEN, PALE if k in (2, 4) else SOIL)
    stroke(s, 7.2, 6.45, 13.0, 6.45, GREY, 1.5)

    s = add(prs, "One street tree in three is dead after five years. Can the new watering contract change that?",
            notes="We plant two thousand street trees a year. Five years on, a third are gone, and we pay again for each of them. "
                  "In March you renew the watering contract. By the end I will ask you for one change in it.\n\n"
                  "FOR YOU TO KNOW: 1,840 trees planted 2016 to 2019; 67 % alive after five summers. A replacement costs 900 with the pit left as it is.")
    for k in range(12):
        dead = k in (2, 5, 7, 10)
        tree(s, 1.35 + 0.96 * k, 4.6, 1.28, PALE if dead else GREEN, PALE if dead else SOIL)
    stroke(s, SIDE, 4.6, 12.6, 4.6, GREY, 1.5)
    text(s, SIDE, 5.2, 3.7, 1.3, [[("2,000", {"size": 32, "bold": True})], "street trees planted a year"], size=20, color=INK, gap=0)
    text(s, 4.9, 5.2, 3.7, 1.3, [[("900", {"size": 32, "bold": True})], "to replace one that dies"], size=20, gap=0)
    text(s, 9.1, 5.2, 3.7, 1.3, [[("March", {"size": 32, "bold": True, "color": WATER})], "the watering contract is renewed"], size=20, gap=0)

    s = add(prs, "Earlier counts tell us how many trees die, not when, and not where",
            notes="Others have counted before us. In four northern cities 28 per cent were gone after five years. And watering works: it cut the losses of the first summer by half. "
                  "But everyone counted once. So nobody could say in which summer the trees go, or whether the pit matters. We went back every autumn.\n\n"
                  "FOR YOU TO KNOW: if someone names a study we missed, ask whether it counted more than once.")
    y = 1.95
    for x, w, head, body, who, col in [
        (SIDE, 3.55, "28 %", "of street trees dead after five years, in four northern cities", "Halvorsen 2016", INK),
        (4.55, 3.55, "Half", "of the first summer's losses avoided by watering", "Abe 2019", INK)]:
        text(s, x, y, w, 2.6, [[(head, {"size": 40, "bold": True, "color": col})], body, [(who, {"size": 16, "color": GREY})]], size=20, gap=4)
    stroke(s, 8.25, y + 0.1, 8.25, y + 2.2, PALE, 2)
    text(s, 8.6, y, 4.1, 2.6, [[("Both counted once", {"size": 26, "bold": True, "color": RUST})], "so the summer in which trees die, and the pit they stood in, stayed unknown"], size=20, gap=6)
    block(s, MSO_SHAPE.RECTANGLE, SIDE, 4.75, 13.333 - 2 * SIDE, 1.75, RGBColor.from_string("EEF4F1"))
    text(s, SIDE + 0.35, 4.75, 11.2, 1.75, [[("We went back every autumn: ", {"bold": True, "color": GREEN}), ("1,840 trees, five autumns, two kinds of pit.", {})],
                                          "If most die in one summer and in one kind of pit, money can go there."], size=24, anchor=MSO_ANCHOR.MIDDLE, gap=4)

    s = add(prs, "The same tree is planted in two kinds of pit",
            notes="Left, the closed pit: a hole in the pavement with a kerb around it. Right, the open strip: one trench shared by the whole row, and the pavement drains into it. "
                  "Same species, same size of tree, same contractor, same watering for two summers. What differs is the soil, about five times as much, and where the rain goes.\n\n"
                  "FOR YOU TO KNOW: which street gets which pit is decided by the pipes under it, not by who lives there.")
    for x0, name, col in ((SIDE, "Closed pit", RUST), (7.0, "Open strip", GREEN)):
        text(s, x0, 1.45, 5.6, 0.5, [name], size=26, bold=True, color=col)
        block(s, MSO_SHAPE.RECTANGLE, x0, 3.75, 5.6, 0.16, GREY)                              # pavement
        block(s, MSO_SHAPE.RECTANGLE, x0, 3.91, 5.6, 1.0, PALE)                               # ground under it
        for k in range(3):
            stroke(s, x0 + 0.35 + 0.28 * k, 2.35, x0 + 0.2 + 0.28 * k, 2.8, WATER, 2)          # rain
    x = SIDE + 2.8
    block(s, MSO_SHAPE.RECTANGLE, x - 0.45, 3.75, 0.9, 0.85, SOIL)
    for k in (-0.52, 0.45):
        block(s, MSO_SHAPE.RECTANGLE, x + k, 3.6, 0.07, 0.4, INK)                             # kerb
    tree(s, x, 3.76, 1.25)
    stroke(s, SIDE + 0.3, 3.62, SIDE + 1.75, 3.62, WATER, 2.25, arrow=True)
    text(s, SIDE + 0.25, 3.05, 1.7, 0.5, ["to the drain"], size=16, color=WATER)
    block(s, MSO_SHAPE.RECTANGLE, SIDE + 1.85, 3.72, 0.3, 0.6, INK)
    block(s, MSO_SHAPE.RECTANGLE, 7.75, 3.75, 4.6, 0.95, SOIL)
    for k in (1.05, 2.5, 3.95):
        tree(s, 7.75 + k, 3.76, 1.25)
    stroke(s, 7.1, 3.62, 8.05, 3.62, WATER, 2.25, arrow=True)
    text(s, 7.0, 3.05, 1.6, 0.5, ["to the roots"], size=16, color=WATER)
    for x0, rows in ((SIDE, ("1.5 m³ of soil for one tree", "350 to build, in most old streets")), (7.0, ("8 m³ of soil for one tree", "1,000 to build, where no pipes are in the way"))):
        text(s, x0, 5.1, 5.7, 1.0, list(rows), size=20, gap=3)
    text(s, SIDE, 6.45, 12, 0.5, [[("The same for both: ", {"bold": True}), ("species, size, contractor, and a water truck for the first two summers", {})]], size=20, color=GREY)

    s = add(prs, "In which summer would you expect to lose most of them?",
            notes="Before I show you, a guess. The truck comes in the first two summers. Then the trees are on their own. Which summer is the worst? Hands up for the first. The second? A later one?\n\n"
                  "Wait for the hands. Most rooms say the first summer. That is the guess the contract was written on.")
    for k in range(5):
        x = 1.0 + 2.35 * k
        block(s, MSO_SHAPE.RECTANGLE, x, 3.1, 2.0, 1.9, WATER if k < 2 else PALE)
        text(s, x, 5.15, 2.0, 0.5, [f"Summer {k + 1}"], size=22, align=PP_ALIGN.CENTER, bold=True)
        text(s, x, 3.1, 2.0, 1.9, ["water truck"] if k < 2 else ["?"], size=20 if k < 2 else 40, color=WHITE if k < 2 else GREY, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    s = add(prs, "Most are lost in the third summer, not the first",
            notes="It is the third. Of every hundred trees, eighteen die in that one summer. That is more than in the four other summers together.\n\n"
                  "FOR YOU TO KNOW: 3.6, 2.6, 18.0, 5.0 and 3.4 of 100 planted. The count is in autumn, so a tree that died in winter is put down to the summer after it.")
    d = CategoryChartData()
    d.categories = [f"Summer {k}" for k in range(1, 6)]
    d.add_series("Trees lost, of 100 planted", LOST)
    g = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, *inch(SIDE, 2.0, 8.3, 4.75), d)
    describe(g, "Trees lost in each summer", "Columns: of 100 trees planted, 4 are lost in summer 1, 3 in summer 2, 18 in summer 3, 5 in summer 4 and 3 in summer 5.")
    ch = g.chart
    ch.has_legend = ch.has_title = False
    plot = ch.plots[0]
    plot.gap_width, plot.has_data_labels = 45, True
    plot.data_labels.font.size, plot.data_labels.font.name, plot.data_labels.font.bold = Pt(22), FONT, True
    plot.data_labels.number_format, plot.data_labels.number_format_is_linked = "0", False
    axis(ch.category_axis, 20)
    ch.value_axis.visible = False
    ch.value_axis.has_major_gridlines = False
    ch.value_axis.minimum_scale, ch.value_axis.maximum_scale = 0, 20
    for k in range(5):
        pt = plot.series[0].points[k]
        pt.format.fill.solid()
        pt.format.fill.fore_color.rgb = RUST if k == 2 else RGBColor.from_string("B8C0C9")
    text(s, SIDE, 1.5, 8, 0.4, ["Trees lost, of 100 planted"], size=18, color=GREY)
    text(s, 9.5, 2.7, 3.2, 3.2, [[("18 of the 33", {"size": 34, "bold": True, "color": RUST})], "trees lost in five years go in this one summer.",
                                [("It is the first summer without the water truck.", {"bold": True})]], size=22, gap=10)

    s = add(prs, "The closed pits lose them, once the truck stops coming",
            notes="Now the same trees, split by pit. For two summers the lines run together. The truck stops, and the closed pits lose 27 of every hundred trees in one year. The open strips hardly notice.\n\n"
                  "FOR YOU TO KNOW: 1,120 trees in closed pits, 720 in open strips. Each planting year shows the same picture, see the first appendix slide.")
    d = CategoryChartData()
    d.categories = ["planted"] + [f"summer {k}" for k in range(1, 6)]
    d.add_series("Closed pit", [100] + CLOSED)
    d.add_series("Open strip", [100] + OPEN)
    box, plot = (SIDE, 1.95, 10.2, 4.95), (1.35, 2.1, 9.3, 4.2)
    g = s.shapes.add_chart(XL_CHART_TYPE.LINE_MARKERS, *inch(*box), d)
    describe(g, "Trees alive, by kind of pit", "Two lines over five summers. Both stay above 92 of 100 for two summers. Closed pits then fall to 66, 59 and 54, open strips to 91, 89 and 88.")
    ch = g.chart
    pin(ch, box, plot)
    ch.has_legend = ch.has_title = False
    axis(ch.category_axis, 18)
    axis(ch.value_axis, 16, line=False, grid=True)
    ch.value_axis.minimum_scale, ch.value_axis.maximum_scale, ch.value_axis.major_unit = 0, 100, 25
    for ser, col in zip(ch.plots[0].series, (RUST, GREEN)):
        ser.smooth = False
        ser.format.line.color.rgb, ser.format.line.width = col, Pt(4)
        ser.marker.style, ser.marker.size = XL_MARKER_STYLE.CIRCLE, 10
        ser.marker.format.fill.solid()
        ser.marker.format.fill.fore_color.rgb = col
        ser.marker.format.line.color.rgb = col
    text(s, SIDE, 1.5, 8, 0.4, ["Trees alive, of 100 planted"], size=18, color=GREY)
    text(s, 11.0, 2.45, 2.0, 0.8, [[("Open strip", {"bold": True})], "88 after five years"], size=18, color=GREEN, gap=0)
    text(s, 11.0, 3.95, 2.0, 0.8, [[("Closed pit", {"bold": True})], "54 after five years"], size=18, color=RUST, gap=0)
    step = plot[2] / 6    # six positions on the axis; the truck comes from planting to the end of summer 2
    block(s, MSO_SHAPE.RECTANGLE, plot[0] + step / 2, 5.75, 2 * step, 0.36, WATER)
    text(s, plot[0] + step / 2, 5.75, 2 * step, 0.36, ["water truck"], size=16, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    text(s, plot[0] + 2.5 * step + 0.2, 5.76, 4, 0.4, ["no more watering"], size=16, color=GREY)

    s = add(prs, "A closed pit is dry before the rain comes back, an open strip is not",
            notes="Why? We put probes in the soil. Without rain, the closed pit has nothing left for the tree after three weeks. The open strip holds out for seven. "
                  "And how long did it stay dry in those summers? Four to six weeks. That is exactly between the two.\n\n"
                  "FOR YOU TO KNOW: 24 probes at 40 cm, 12 in each kind of pit. The dry line is the value below which this species wilts. The long dry spells are those of 2018, 2019 and 2020.")
    d = XyChartData()
    for name, vals in (("Closed pit", MOIST_CLOSED), ("Open strip", MOIST_OPEN)):
        ser = d.add_series(name)
        for k, v in enumerate(vals):
            ser.add_data_point(k, v)
    ser = d.add_series("Dry")
    ser.add_data_point(0, WILT)
    ser.add_data_point(8, WILT)
    box, plot = (SIDE, 1.9, 9.8, 4.95), (1.3, 2.05, 9.0, 3.85)
    week = plot[2] / 8
    block(s, MSO_SHAPE.RECTANGLE, plot[0] + 4 * week, plot[1], 2 * week, plot[3], RGBColor.from_string("F6E7DF"), name="Longest dry spells of the third summers")
    g = s.shapes.add_chart(XL_CHART_TYPE.XY_SCATTER_LINES_NO_MARKERS, *inch(*box), d)
    describe(g, "Soil water against weeks without rain", "Two falling lines and a dashed one at 14 per cent, where the tree wilts. The closed pit reaches it after three weeks, the open strip after seven. The dry spells of 2018 to 2020 lasted four to six weeks.")
    ch = g.chart
    pin(ch, box, plot)
    ch.has_legend = ch.has_title = False
    axis(ch.category_axis, 16)
    axis(ch.value_axis, 16, line=False)
    ch.category_axis.minimum_scale, ch.category_axis.maximum_scale, ch.category_axis.major_unit = 0, 8, 1
    ch.value_axis.minimum_scale, ch.value_axis.maximum_scale, ch.value_axis.major_unit = 0, 35, 7
    ch.category_axis.has_title = True
    write(ch.category_axis.axis_title.text_frame, "weeks without rain", size=18, color=GREY)
    for ser, col, wd in zip(ch.plots[0].series, (RUST, GREEN, INK), (4, 4, 1.75)):
        ser.smooth = False
        ser.format.line.color.rgb, ser.format.line.width = col, Pt(wd)
    ch.plots[0].series[2].format.line.dash_style = MSO_LINE.DASH
    text(s, SIDE, 1.5, 8, 0.4, ["Water in the soil, % of volume"], size=18, color=GREY)
    text(s, plot[0] + 4 * week, 2.15, 2 * week, 0.7, ["dry spells", "2018 to 2020"], size=16, color=RUST, align=PP_ALIGN.CENTER, gap=0)
    text(s, 10.45, 4.4, 2.2, 0.4, ["Open strip"], size=20, bold=True, color=GREEN)
    text(s, 10.45, 4.95, 2.2, 0.4, ["Closed pit"], size=20, bold=True, color=RUST)
    text(s, plot[0] + 0.15, 4.45, 3.2, 0.4, ["below this line the tree wilts"], size=16, color=INK)

    s = add(prs, "Where the truck came a third summer, the loss was less than half",
            notes="One district kept paying for the truck for a third summer. Same planting years, same closed pits. There, 15 of 100 trees were gone afterwards, against 34 elsewhere. "
                  "It is one district, and we did not draw it by lot. And less is at stake in a wet summer: in 2021 the closed pits lost 14 of 100 and not 31.\n\n"
                  "FOR YOU TO KNOW: 240 trees in that district. It has the same share of south-facing streets as the rest; its soil was not compared. If asked for proof: the new contract could draw the streets by lot.")
    rows = [("Closed pit, truck for two summers", 34, RUST), ("Closed pit, truck for three summers", 15, WATER), ("Open strip, truck for two summers", 9, GREEN)]
    text(s, SIDE, 1.5, 9, 0.4, ["Trees lost by the end of the third summer, of 100 planted"], size=18, color=GREY)
    for k, (name, v, col) in enumerate(rows):
        y = 2.15 + 1.12 * k
        text(s, SIDE, y, 4.1, 0.75, [name], size=20, bold=k == 1, anchor=MSO_ANCHOR.MIDDLE)
        block(s, MSO_SHAPE.RECTANGLE, 5.0, y, 6.8 * v / 34, 0.75, col, name=f"{name}: {v}")
        text(s, 5.0 + 6.8 * v / 34 - 0.85, y, 0.7, 0.75, [str(v)], size=26, bold=True, color=WHITE, align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE)
    text(s, SIDE, 5.75, 12, 1.0, [[("How far this goes: ", {"bold": True}), ("one district, 240 trees, not drawn by lot. And in a wet summer less is at stake: in 2021 closed pits lost 14 of 100, against about 31 in the dry years.", {})]], size=20, color=GREY)

    s = add(prs, "We ask for a third summer of watering for closed pits",
            notes="So this is what we ask. Keep everything as it is, and let the truck come one more summer, to the closed pits only. For a thousand trees that costs 40,000 and saves replacing about 190 of them. "
                  "Opening the pits is better for the trees, and worth it where a street is dug up anyway. In a wet summer the truck will save less. That is the risk you take.\n\n"
                  "FOR YOU TO KNOW: 40 for each tree planted is the present contractor's price for a summer. 190 times 900 is 171,000. Of the 2,000 trees a year about 1,220 go into closed pits, so 49,000 a year. "
                  "Likely question: why not water for good? After the third summer closed pits lose 5 to 7 of 100 a year, and nobody has tried a fourth.")
    heads = ["For 1,000 trees in closed pits", "Extra cost", "Lost by the end of the third summer", "Saved on replacing"]
    cells = [("As now: two summers", "0", "340", "0"), ("A third summer of watering", "40,000", "150", "171,000"), ("Open strips instead", "650,000", "90", "225,000")]
    xs, ws = [SIDE + 0.25, 5.35, 7.6, 10.45], [4.7, 2.1, 2.7, 2.2]
    y = 1.6
    for x, w, t in zip(xs, ws, heads):
        text(s, x, y, w, 0.7, [t], size=18, color=GREY, anchor=MSO_ANCHOR.BOTTOM)
    block(s, MSO_SHAPE.RECTANGLE, SIDE, y + 0.85 + 0.85, 13.333 - 2 * SIDE, 0.85, RGBColor.from_string("E4EEF8"))
    for k, row in enumerate(cells):
        for x, w, t in zip(xs, ws, row):
            text(s, x, y + 0.85 * (k + 1), w, 0.85, [t], size=24 if k == 1 else 20, bold=k == 1, color=WATER if k == 1 else INK, anchor=MSO_ANCHOR.MIDDLE)
    text(s, SIDE, 5.35, 12, 1.4, [[("For the vote in March: ", {"bold": True}), ("add one summer for closed pits, about 50,000 a year.", {})],
                                 [("It saves less in a wet summer. Open strips still pay where a street is dug up anyway.", {"color": GREY})]], size=24, gap=6)

    s = add(prs, "Appendix: every dry year shows it, the wet year shows less than half",
            notes="For the question: was it one bad year? Three of the four third summers were dry, and all three show it. The fourth was wet.")
    d = CategoryChartData()
    d.categories = [f"{int(y) - 2}, third summer {y}" for y in THIRD_BY_YEAR]
    d.add_series("Lost in the third summer", list(THIRD_BY_YEAR.values()))
    g = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, *inch(SIDE, 1.95, 9.2, 4.85), d)
    ch = g.chart
    ch.has_legend = ch.has_title = False
    plot = ch.plots[0]
    plot.gap_width, plot.has_data_labels = 60, True
    plot.data_labels.font.size, plot.data_labels.font.name, plot.data_labels.font.bold = Pt(22), FONT, True
    axis(ch.category_axis, 16)
    ch.value_axis.visible = False
    ch.value_axis.has_major_gridlines = False
    ch.value_axis.minimum_scale, ch.value_axis.maximum_scale = 0, 38
    for k in range(4):
        pt = plot.series[0].points[k]
        pt.format.fill.solid()
        pt.format.fill.fore_color.rgb = RUST if k < 3 else WATER
    text(s, SIDE, 1.5, 11, 0.4, ["Closed pits: trees lost in their third summer, of 100 planted, by year of planting"], size=18, color=GREY)
    text(s, 10.2, 2.6, 2.6, 3, ["280 trees in each planting year.", "Longest spell without rain: 5, 6, 4 and 2 weeks."], size=20, gap=10)

    s = add(prs, "Appendix: how the trees were counted",
            notes="For questions about method. Not shown unless someone asks.")
    text(s, SIDE, 1.6, 12, 4.8, [
        [("Which trees. ", {"bold": True}), ("Every street tree planted by the city from 2016 to 2019: 1,120 in closed pits, 720 in open strips.", {})],
        [("What counts as dead. ", {"bold": True}), ("No living bud on any branch in the autumn round. Trees knocked over by cars, 31 in all, are left out.", {})],
        [("What was compared. ", {"bold": True}), ("Kinds of pit within the same planting year, so that both met the same weather.", {})],
        [("What was not measured. ", {"bold": True}), ("Leaks from pipes, and watering by neighbours.", {})],
        [("Earlier counts. ", {"bold": True}), ("Halvorsen 2016, four cities, one count at five years. Abe 2019, one city, first summer only. Both invented, like everything here.", {})]], size=20, gap=14)
    return prs


# ---------------------------------------------------------------------------------------------- first draft

def bullets(prs, title, lines, size=18, notes=""):
    s = prs.slides.add_slide(prs.slide_layouts[1])
    for sh, box in ((s.shapes.title, (0.7, 0.35, 11.9, 0.9)), (s.placeholders[1], (0.7, 1.45, 11.9, 5.5))):
        sh.left, sh.top, sh.width, sh.height = inch(*box)
    write(s.shapes.title.text_frame, title, size=32, align=PP_ALIGN.LEFT, gap=0)
    write(s.placeholders[1].text_frame, lines, size=size, gap=6)
    if notes:
        s.notes_slide.notes_text_frame.text = notes
    return s


def table(slide, rows, x, y, w, h, size=13, widths=None):
    t = slide.shapes.add_table(len(rows), len(rows[0]), *inch(x, y, w, h)).table
    for j, wd in enumerate(widths or []):
        t.columns[j].width = Inches(wd)
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            f = t.cell(i, j).text_frame
            write(f, v, size=size, bold=i == 0, color=WHITE if i == 0 else INK, gap=0)


def draft() -> Presentation:
    prs = new_deck()
    s = add(prs, "Urban Street Tree Mortality in Arden: Analysis of Survival Outcomes by Pit Typology", size=36, y=2.3, h=1.4)
    text(s, SIDE, 3.95, 11, 1, ["WP2 final results, v3 (revised after the committee's comments)"], size=20, color=GREY)

    bullets(prs, "Outline", ["Introduction", "Literature review", "Research gaps and contributions", "Methodology", "Soil moisture results", "Survival results", "District trial results", "Limitations", "Conclusions and next steps"], 20)
    bullets(prs, "Introduction", [
        "Urban trees provide multiple ecosystem services, including shading, cooling, air quality improvement and stormwater retention",
        "Street trees are exposed to numerous stressors such as drought, compaction, heat, de-icing salt and mechanical damage",
        "High mortality of newly planted trees is a challenge for municipalities worldwide",
        "Climate change is expected to exacerbate these pressures",
        "Understanding mortality is therefore important for sustainable urban green infrastructure"])
    s = bullets(prs, "Literature Review", [
        "Establishment and mortality of street trees have been widely studied",
        "Halvorsen (2016) investigated mortality in four northern cities",
        "Abe (2019) analysed the effect of irrigation in the first growing season",
        "Costa (2020) reviewed pit design guidelines in Europe",
        "Several studies emphasise the role of species selection and planting stock",
        "Overall, results are heterogeneous and context dependent"])
    text(s, SIDE, 6.85, 12, 0.4, ["Sources: Halvorsen 2016; Abe 2019; Costa 2020; internal literature note, section 3"], size=12, color=GREY)
    bullets(prs, "Research Gaps and Contributions", [
        "Gap 1: lack of repeated observations over several years", "Gap 2: limited consideration of pit typology", "Gap 3: no assessment for the local context",
        "Contribution 1: five annual surveys", "Contribution 2: comparison of CP and OS", "Contribution 3: evidence base for local decision makers"], 20)
    s = add(prs, "Methodology", size=32, y=0.35, h=0.8)
    table(s, [["Item", "CP", "OS", "Source", "Status"],
              ["Number of trees", "1,120", "720", "Tree register 2016-2019", "final"],
              ["Soil volume per tree", "1.5 m3", "8.0 m3", "Design drawings", "final"],
              ["Watering", "2 growing seasons", "2 growing seasons", "Contract WC-14", "final"],
              ["Species mix", "5 species", "5 species", "Tree register", "final"],
              ["Survey", "annual, autumn", "annual, autumn", "WP2 field forms", "final"],
              ["Soil moisture probes", "12 at 40 cm", "12 at 40 cm", "WP3 loggers", "checked"],
              ["Statistical model", "GLMM, logit link", "GLMM, logit link", "R 4.2, lme4", "checked"],
              ["Random effects", "street, planting year", "street, planting year", "WP2 script 07", "checked"]], 0.7, 1.35, 11.9, 4.9, 14)
    text(s, SIDE, 6.5, 12, 0.5, ["CP = closed pit, OS = open strip, GLMM = generalised linear mixed model"], size=12, color=GREY)

    s = add(prs, "Soil Moisture Dynamics", size=32, y=0.35, h=0.8)
    d = CategoryChartData()
    d.categories = [str(k) for k in range(9)]
    d.add_series("CP", MOIST_CLOSED)
    d.add_series("OS", MOIST_OPEN)
    d.add_series("Wilting point", [WILT] * 9)
    ch = s.shapes.add_chart(XL_CHART_TYPE.LINE_MARKERS, *inch(0.7, 1.3, 7.6, 5.3), d).chart
    ch.has_legend, ch.legend.position, ch.legend.include_in_layout = True, XL_LEGEND_POSITION.BOTTOM, False
    ch.has_title = False
    text(s, 8.7, 1.6, 4.0, 5, ["Moisture in CP falls below the wilting point after 3.0 weeks without rain", "OS remains above the wilting point until week 7", "This may explain the higher mortality in CP shown in the next section", "Results should be interpreted with caution"], size=18, gap=12)

    s = add(prs, "Survival Results by Year and Pit Type", size=32, y=0.35, h=0.8)
    table(s, [["Pit type", "n", "Year 1", "Year 2", "Year 3", "Year 4", "Year 5"],
              ["CP"] + [f"{N_CLOSED:,}"] + [f"{v:.1f} %" for v in CLOSED], ["OS"] + [str(N_OPEN)] + [f"{v:.1f} %" for v in OPEN],
              ["All"] + [f"{N_CLOSED + N_OPEN:,}"] + [f"{v:.1f} %" for v in ALL], ["Difference OS - CP", ""] + [f"{o - c:.1f} pp" for c, o in zip(CLOSED, OPEN)],
              ["Odds ratio", "", "1.35", "1.43", "5.21", "5.62", "6.25"], ["p-value", "", "0.25", "0.07", "<0.001", "<0.001", "<0.001"]], 0.7, 1.35, 11.9, 3.9, 15)
    text(s, SIDE, 5.6, 12, 1.2, ["Survival in year 5 is 54.0 % for CP and 88.0 % for OS (difference 34.0 pp, p < 0.001)", "Overall survival is 67.3 %"], size=18)

    s = add(prs, "Survival Results by Year and Pit Type (cont.)", size=32, y=0.35, h=0.8)
    d = CategoryChartData()
    d.categories = [f"Year {k}" for k in range(1, 6)]
    for name, vals in (("CP", CLOSED), ("OS", OPEN), ("All", [round(v, 1) for v in ALL])):
        d.add_series(name, vals)
    ch = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, *inch(0.7, 1.3, 11.9, 5.5), d).chart
    ch.has_legend, ch.legend.position, ch.legend.include_in_layout = True, XL_LEGEND_POSITION.BOTTOM, False
    ch.has_title = False
    ch.plots[0].has_data_labels = True
    ch.plots[0].data_labels.font.size = Pt(12)

    bullets(prs, "District Trial: 85.0 % vs 66.0 % Survival in Year 3 (n = 240 / 1,120)", [
        "In District 4 watering was extended to a third growing season", "Survival of CP trees in year 3 was 85.0 % compared with 66.0 % without extension",
        "The difference of 19.0 pp is statistically significant (p < 0.001)", "The effect size is comparable to that of pit typology", "Cost of watering: 40 per tree and season"], 20)
    bullets(prs, "Limitations", ["Results are preliminary and should be interpreted with caution", "Only one city was considered", "The district trial was not randomised", "Weather conditions may differ in the future", "Species-specific effects were not analysed in detail", "Further research is needed"], 20)
    bullets(prs, "Conclusions and Next Steps", [
        "Mortality differs significantly between CP and OS", "The third year appears to be critical", "Soil moisture may be a relevant driver", "Extended watering appears to be promising",
        "Recommendation: consider extending watering for CP in contract WC-15", "Next steps: extend survey, analyse species effects, prepare manuscript"], 20)
    return prs


def sheet(deck: Path, out: Path, columns: int = 3) -> None:
    from PIL import Image
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", tmp, str(deck)], check=True, capture_output=True)
        subprocess.run(["pdftoppm", "-r", "50", "-png", str(Path(tmp) / f"{deck.stem}.pdf"), str(Path(tmp) / "p")], check=True)
        pages = [Image.open(p).convert("RGB") for p in sorted(Path(tmp).glob("p*.png"))]
        w, h, gap = pages[0].width, pages[0].height, 14
        rows = -(-len(pages) // columns)
        big = Image.new("RGB", (columns * (w + gap) + gap, rows * (h + gap) + gap), (150, 158, 168))
        for k, p in enumerate(pages):
            big.paste(p, (gap + (k % columns) * (w + gap), gap + (k // columns) * (h + gap)))
        big.quantize(96).save(out, optimize=True)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=Path(__file__).resolve().parent)
    ap.add_argument("--sheets", action="store_true", help="also render contact sheets")
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    for name, make in (("draft", draft), ("reworked", reworked)):
        path = a.out / f"{name}.pptx"
        make().save(path)
        print(path)
        if a.sheets:
            sheet(path, path.with_suffix(".png"))
            print(path.with_suffix(".png"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
