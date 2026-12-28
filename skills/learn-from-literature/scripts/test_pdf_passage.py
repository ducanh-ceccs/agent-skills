#!/usr/bin/env python3
"""Checks of pdf_passage.py on small PDFs made here. Run: python3 test_pdf_passage.py"""
import subprocess
import sys
import tempfile
from pathlib import Path

try:
    import pymupdf
except ImportError:
    raise SystemExit(print("pdf_passage.py: skipped, PyMuPDF is not installed") or 0)

TOOL = Path(__file__).with_name("pdf_passage.py")
HEAD = "Journal of Wards 12"
CASES = {      # pages as lists of (x, y, text), the passage, the pages it stands on
    "hyphen": ([[(72, 100, "Losses by evapo-"), (72, 114, "ration are small here.")]], "losses by evaporation are small", "1"),
    "columns": ([[(72, 600, "beds were counted"), (330, 100, "twice before noon and")]], "beds were counted twice before noon", "1"),
    "pages": ([[(72, 700, "The office keeps a record of the"), (300, 800, "17")], [(72, 40, HEAD), (72, 100, "daily inflow at the gauge.")]], "a record of the daily inflow at", "1, 2"),
    "quotes": ([[(72, 100, 'It was "late" - by 1.5 hours')]], "it was \u201clate\u201d \u2013 by 1.5 hours", "1"),
    "point": ([[(72, 100, "It was late by 1.5 hours")]], "late by 15 hours", ""),
    "word": ([[(72, 100, "The programme did not reduce sick days")]], "the programme did marmalade reduce sick days", ""),
}


def run(*args):
    r = subprocess.run([sys.executable, str(TOOL), *map(str, args)], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


with tempfile.TemporaryDirectory() as tmp:
    d = Path(tmp)
    for name, (pages, phrase, where) in CASES.items():
        doc = pymupdf.open()
        for lines in pages:
            p = doc.new_page()
            for x, y, t in lines:
                p.insert_text((x, y), t)
        doc.save(d / f"{name}.pdf")
        code, out = run(d / f"{name}.pdf", phrase, "--png", d / name)
        if where:
            assert code == int(name == "pages") and f"-> page {where} " in out and ("17 Journal of Wards 12" in out) == (name == "pages"), (name, out)
            assert len(list((d / name).glob("*.png"))) == len(where.split(",")), (name, out)
        else:
            assert code == 1 and "NOT FOUND" in out and not (d / name).exists(), (name, out)
    code, out = run(d / "word.pdf", "the programme did reduce sick days")          # a quotation that lost its "not"
    assert code == 1 and 'between its parts stands: "not"' in out, out
    blank = pymupdf.open()
    blank.new_page()
    blank.save(d / "scan.pdf")
    assert "needs OCR first: pages 1" in run(d / "scan.pdf", "any words")[1]
print("pdf_passage.py: all checks passed")
