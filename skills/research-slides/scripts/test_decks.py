#!/usr/bin/env python3
"""Checks of decks.py on two versions of an invented talk. Run: python3 test_decks.py"""
import subprocess
import sys
import tempfile
from pathlib import Path

try:
    from pptx import Presentation
    from pptx.chart.data import CategoryChartData
    from pptx.enum.chart import XL_CHART_TYPE
    from pptx.util import Inches, Pt
except ImportError:
    raise SystemExit(print("decks.py: skipped, python-pptx is not installed") or 0)

TOOL = Path(__file__).with_name("decks.py")


def deck(path, slides):
    d = Presentation()
    for title, body, notes, chart, hidden in slides:
        s = d.slides.add_slide(d.slide_layouts[5 if title else 6])
        if title:
            s.shapes.title.text = title
        for i, (text, size) in enumerate(body):
            r = s.shapes.add_textbox(Inches(1), Inches(0.3 + i), Inches(6), Inches(1)).text_frame.paragraphs[0].add_run()
            r.text, r.font.size = text, Pt(size)
        if chart:
            c = CategoryChartData()
            c.categories = ["Harbour", "Market"]
            c.add_series("Minutes", chart)
            s.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(1), Inches(2), Inches(5), Inches(3), c)
        if notes:
            s.notes_slide.notes_text_frame.text = notes
        if hidden:
            s._element.set("show", "0")
    d.save(path)


START = ("Late trains cost the town", [("Where is the time lost?", 18)], "Welcome. We lose 3,400 minutes.", None, False)
LOST = ("Trains lose 3,400 minutes a week", [("Counted on 23 lines from May", 18)], "Counted by hand.", None, False)
DOORS = ("The doors open one by one", [("Drivers wait for the slowest door", 18)], "", None, False)
WHERE = ("Harbour loses most", [], "", (510, 300), False)
OLD = [START, ("What we measure", [("Dwell time is spent at a platform", 18)], "", None, False), LOST, WHERE, DOORS,
       ("", [("Trial", 12), ("Four weeks at Harbour, see slide 2", 30)], "", None, False)]
NEW = [START, DOORS, ("Trains lose 3,900 minutes a week", *LOST[1:]), ("Harbour loses most", [], "", (610, 300), False), (*OLD[5][:4], True),
       ("We ask for a decision", [("Two trains, one month", 18)], "", None, False)]

with tempfile.TemporaryDirectory() as tmp:
    a, b = Path(tmp) / "a.pptx", Path(tmp) / "b.pptx"
    deck(a, OLD)
    deck(b, NEW)

    def run(*args):
        r = subprocess.run([sys.executable, str(TOOL), *map(str, args)], capture_output=True, text=True)
        assert r.returncode == 0, r.stderr
        return " ".join(r.stdout.split())

    out = run(a)
    assert "3 Trains lose 3,400 minutes a week [12 words]" in out and "6 ? Four weeks at Harbour, see slide 2 [8 words]" in out, out      # the largest text near the top, marked as a guess
    assert "5 (hidden) ? Four weeks" in run(b)
    out = run(a, b)
    for said in ("GONE 2 What we measure", "NEW 6 We ask for a decision", "MOVED 5 -> 2 The doors", "HIDDEN 6 -> 5", "numbers gone ['3,400'] new ['3,900']",
                 "3,400 still stands on 1 notes", "NOTES AS BEFORE", "CHANGED 4 -> 4 Harbour loses most numbers gone ['510.0'] new ['610.0']"):
        assert said in out, (said, out)
    assert "CHANGED 1" not in out and "CHANGED 5" not in out and "POINTS TO" not in out, out
    assert "POINTS TO A SLIDE 6: Four weeks at Harbour, see slide 2" in run(b, a)
print("decks.py: all checks passed")
