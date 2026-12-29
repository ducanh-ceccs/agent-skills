#!/usr/bin/env python3
"""Checks of check_against.py on a small paper it makes itself. Run: python3 test_check_against.py"""
import subprocess
import sys
import tempfile
from pathlib import Path

try:
    import pymupdf
except ImportError:
    raise SystemExit(print("check_against.py: skipped, PyMuPDF is missing") or 0)

HERE = Path(__file__).parent


def folder(tmp_path):
    doc = pymupdf.open()
    for number, text in ((311, "Buses came 12.4 minutes late in 38 of 46 weeks. We do not claim an effect of rain. The benches were\npainted green in the\nsecond year, and"),
                         (312, "nobody complained about the co-\nlour. Water fell from 41.3 to 35.8 litres in summer.")):
        page = doc.new_page()
        page.insert_text((72, 60), f"City Transport\n{number}")
        page.insert_text((72, 120), text)
    for number in (313, 314):
        doc.new_page().insert_text((72, 60), f"City Transport\n{number}")
    doc.save(tmp_path / "paper.pdf")
    (tmp_path / "counts.csv").write_text("line,riders,made with 3.2.2\nA,1240\nB,77\n")
    return tmp_path


def run(folder, text, *sources):
    (folder / "draft.md").write_text(text, encoding="utf-8")
    r = subprocess.run([sys.executable, str(HERE / "check_against.py"), "draft.md", *(sources or ["paper.pdf"])], cwd=folder, capture_output=True, text=True)
    return r.returncode, r.stdout


def test_what_stands_there_is_silent(folder):
    code, out = run(folder, 'Buses came 12.4 minutes late in 38 of 46 weeks (p. 311). They write "nobody complained about the colour" (p. 312), and\n'
                            '"painted green in the second year, and nobody complained" (pp. 311-312). Water fell from 41.3 to 35.8 (p. 2).\n')
    assert code == 0 and "0 to look at" in out, out


FAULTS = [
    ("Late in 36 of 46 weeks (p. 311).", "36  NOWHERE; 35.8 would round to it"),
    ("Late by 14.2 minutes (p. 311).", "14.2  NOWHERE"),
    ("Water fell to 35.8 litres (p. 311).", "35.8  NOT ON p. 311, but on 312"),
    ("p. 311: water fell to 35.8 litres.", "35.8  NOT ON p. 311, but on 312"),
    ('They "claim an effect of rain" (p. 311).', 'CUT after "not"'),
    ('"nobody complained about the smell" (p. 312).', "NOWHERE"),
    ('Late in "8 of 46 weeks" (p. 311).', "ONLY INSIDE"),
    ('"ate in 38 of 46 weeks" (p. 311).', "ONLY INSIDE"),
    ("Water fell to 358 litres (p. 312).", "358  NOWHERE"),
    ("Late by 4 % (p. 311).", "4 %  NOWHERE"),
    ("| Study | Late |\n|---|---|\n| City 2030 | 41.3 (p. 311) |", "line 3: 41.3  NOT ON p. 311, but on 312"),
]


def test_faults(folder, text, said):
    code, out = run(folder, text)
    assert code == 1 and said in out, out


def test_table_as_source_and_thousands(folder):
    assert run(folder, "Line A had 1,240 riders.", "counts.csv")[0] == 0
    assert run(folder, "Line A had 1.240 riders.", "counts.csv")[0] == 0
    for wrong in ("1,420", "124", "12.40", "7.7"):                   # a slip by a factor of ten is what the check is for
        assert run(folder, f"Line A had {wrong} riders.", "counts.csv")[0] == 1, wrong


def test_numbers_that_are_no_facts(folder):
    assert run(folder, "## 12. Method\n1. See Table 77 and section 3.15, in 2031, at https://x.org/88 (p. 311).\n")[0] == 0


def test_wrapped_lines(folder):
    code, out = run(folder, 'Text.\n\nWater, they say, "fell from 41.3 to\n35.8 litres in\nsummer" (p.\n312), and buses came 12.4 minutes late\n(p. 312).\n- 38 of 46 weeks (p. 311)\n')
    assert code == 1 and out.count("line ") == 1 and "line 3: 12.4  NOT ON p. 312, but on 311" in out, out
    assert run(folder, "\n")[0] == 2


def test_scan(folder):
    doc = pymupdf.open()
    doc.new_page()
    doc.save(folder / "scan.pdf")
    assert run(folder, "12.4", "scan.pdf")[0] == 2


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        here = folder(Path(tmp))
        for text, said in FAULTS:
            test_faults(here, text, said)
        for test in (test_what_stands_there_is_silent, test_table_as_source_and_thousands, test_numbers_that_are_no_facts, test_wrapped_lines, test_scan):
            test(here)
    print("check_against.py: all checks passed")
