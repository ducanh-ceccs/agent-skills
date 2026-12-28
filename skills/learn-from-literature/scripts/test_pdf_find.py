#!/usr/bin/env python3
"""Checks of pdf_find.py on a small PDF with invented text. Run: python3 test_pdf_find.py"""
import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

SCRIPT = Path(__file__).with_name("pdf_find.py")

PAGES = [
    ["Storage and the reser-", "voir rule", "A well-", "known method is used here.", "The office keeps a long record of the daily"],
    [],
    ["inflow at the upper gauge. The change was -5 units, then 5 more.", "Losses by evapo-"],
    ["ration are small. See Table 7 and Table 12."],
]


def run(*args, cwd, env=None):
    r = subprocess.run([sys.executable, str(SCRIPT), *args], cwd=cwd, capture_output=True, text=True, env=env)
    return r.returncode, r.stdout + r.stderr


def make_pdf(path, pages):
    """A PDF written by hand, one list of text lines for each page. An empty list gives a page without text."""
    objs = ["<< /Type /Catalog /Pages 2 0 R >>",
            "<< /Type /Pages /Kids [%s] /Count %d >>" % (" ".join(f"{4 + 2 * i} 0 R" for i in range(len(pages))), len(pages)),
            "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    for i, lines in enumerate(pages):
        body = "".join("(%s) Tj T*\n" % l.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)") for l in lines)
        stream = "BT /F1 11 Tf 14 TL 72 760 Td\n" + body + "ET" if lines else ""
        objs.append(f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 3 0 R >> >> /Contents {5 + 2 * i} 0 R >>")
        objs.append(f"<< /Length {len(stream)} >>\nstream\n{stream}\nendstream")
    out, offsets = b"%PDF-1.4\n", []
    for k, o in enumerate(objs, 1):
        offsets.append(len(out))
        out += f"{k} 0 obj\n{o}\nendobj\n".encode("latin-1")
    xref = len(out)
    out += f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode() + b"".join(f"{o:010d} 00000 n \n".encode() for o in offsets)
    out += f"trailer\n<< /Size {len(objs) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    Path(path).write_bytes(out)


def main() -> None:
    # The text clean-up itself needs no PDF: line-end hyphens, ligatures, quotes, dashes, spaces.
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("pdf_find", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert mod.plain("the \ufb01rst  \u201c\ufb02ood\u201d \u2013 it\u2019s\nlate") == "the first \"flood\" - it's late"
    assert mod.plain("exam-\nple and COVID-\n19").replace(mod.M, "") == "example and COVID-19"
    assert mod.plain("the pump \u2013 an old one \u2013 stood\u2014\nand it still") == mod.plain("the pump \u2013 an old one \u2013 stood\u2014and it still")
    text, starts = mod.join(["a long evapo-\n", "", "ration term\n"])
    assert text.replace(mod.M, "") == "a long evaporation term" and len(starts) == 3, (text, starts)
    assert mod.hits(text, "evaporation", False, False) == mod.hits(text, "evapo-?ration", True, False) == [(7, 19)]
    assert mod.ranges([1, 2, 3, 7, 9, 10]) == "1-3, 7, 9-10"
    # Letters stored as letter plus accent, the two places of a Vietnamese tone mark, and raised digits.
    assert mod.plain("cafe\u0301") == mod.plain("caf\u00e9")
    assert mod.plain("h\u00f2a b\u00ecnh, th\u1ee7y tri\u1ec1u") == mod.plain("ho\u00e0 b\u00ecnh, thu\u1ef7 tri\u1ec1u")
    assert mod.plain("12 beds per km\u00b2") == "12 beds per km2"
    # The printed number is believed when it runs on over neighbouring pages, and a year on every page is not one.
    book = [f"Annals 2016 text of 30 wards {n}" for n in range(211, 218)]
    assert mod.seen_numbers(book) == [str(n) for n in range(211, 218)], mod.seen_numbers(book)
    assert mod.seen_numbers(["in 2016", "with 5 of", "and 12", "or 2016", "no"]) == [""] * 5

    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        make_pdf(d / "note.pdf", PAGES)
        (d / "words.pdf").write_text("this is not a PDF\n")

        # Without pdftotext on the path: a clear message and status 2.
        empty = d / "no_programs"
        empty.mkdir()
        code, out = run("note.pdf", "rule", cwd=d, env={**os.environ, "PATH": str(empty)})
        if mod.pymupdf() is None:
            assert code == 2 and "needs the program pdftotext" in out and "poppler" in out, out
        else:  # the library stands in for the program, and says so
            assert code == 0 and "read with PyMuPDF" in out and ">>rule<<" in out, out

        # Text files: the line number, a phrase over a line break, several files at once, a file that is no text.
        (d / "log.md").write_text("# Ward notes\n\nThe night nurse counted the\nbeds twice. Th\u1ee7y came at six.\n", encoding="utf-8")
        (d / "plan.txt").write_text("No beds were counted here.\n", encoding="utf-8")
        (d / "old.txt").write_bytes(b"caf\xe9 beds\n")
        code, out = run("log.md", "counted the beds twice", cwd=d)
        assert code == 0 and "line 3-4: " in out and ">>counted the beds twice<<" in out and "on line 3-4." in out, out
        code, out = run("log.md", "Thu\u1ef7 came", cwd=d)
        assert code == 0 and "line 4: " in out, out
        code, out = run("log.md", "plan.txt", "beds", cwd=d)
        assert code == 0 and "log.md: line 4: " in out and "plan.txt: line 1: " in out and "2 hits in 2 of 2 files." in out, out
        code, out = run("log.md", "plan.txt", "ambulance", cwd=d)
        assert code == 1 and "0 hits in 2 of 2 files." in out and out.rstrip().splitlines()[-1].startswith("No hit is not proof of absence"), out
        code, out = run("log.md", "old.txt", "beds", cwd=d)
        assert code == 2 and "old.txt: not UTF-8 text" in out and "1 hit in 1 of 2 files." in out and "Not searched: old.txt" in out, out
        code, out = run("log.md", "plan.txt", "-e", "plan.txt", cwd=d)
        assert code == 1 and "No hit for 'plan.txt'" in out, out
        code, out = run("log.md", "beds", "nurse", cwd=d)
        assert code == 2 and "only one can be the text to find" in out, out
        code, out = run("log.md", "--pages", "3-4", cwd=d)
        assert code == 0 and out.splitlines()[0] == "3: The night nurse counted the" and len(out.splitlines()) == 2, out
        # A regular expression is written in the same letters as the text it is held against: a dash, a tone mark, a raised digit.
        (d / "rx.txt").write_text("Pages 3\u20135 of th\u1ee7y tri\u1ec1u, 12 km\u00b2, a \ufb01rst \u2018look\u2019.\n", encoding="utf-8")
        for rx in ("\\d+\u2013\\d+", "\\d[\u2013\u2212]\\d", "th\u1ee7y tri\u1ec1u|x", "thu\u1ef7 tri\u1ec1u|x", unicodedata.normalize("NFD", "th\u1ee7y tri"), "km\u00b2", "\ufb01rst", "\u2018l\\w+\u2019"):
            code, out = run("rx.txt", rx, "--regex", cwd=d)
            assert code == 0 and "1 hit" in out, (rx, out)
        if not shutil.which("pdftotext"):
            print("pdf_find.py: the checks on a PDF were skipped, because pdftotext is not on the path")
            print("pdf_find.py: the other checks passed (text clean-up, message for the missing program)")
            return

        # A word broken at a line end is found whole, and a real hyphen at a line end is found too.
        code, out = run("note.pdf", "reservoir rule", cwd=d)
        assert code == 0 and "p.1: Storage and the >>reservoir rule<< A well" in out, out
        assert "1 hit for 'reservoir rule' in the 4 pages of note.pdf, on page 1." in out, out
        code, out = run("note.pdf", "well-known method", cwd=d)
        assert code == 0 and "p.1: " in out and "method<<" in out, out
        # A page without a text layer is named, in a search with hits and in one without.
        assert "No text layer on page 2: a scan needs OCR" in out, out

        # A phrase that runs over a page break names both pages, also across the page without text.
        code, out = run("note.pdf", "Losses by evaporation are small", cwd=d)
        assert code == 0 and "p.3-4: " in out and ">>Losses by evaporation are small<<" in out and "on page 3-4." in out, out
        code, out = run("note.pdf", "record of the daily inflow", "--context", "10", cwd=d)
        assert code == 0 and "p.1-3: ...ps a long >>record of the daily inflow<< at the up..." in out, out

        # Regular expressions, capital letters, and a hyphen that is a minus sign.
        code, out = run("note.pdf", r"Table \d+", "--regex", cwd=d)
        assert code == 0 and ">>Table 7<<" in out and ">>Table 12<<" in out and "2 hits" in out, out
        code, out = run("note.pdf", "evaporation|well-?known", "--regex", cwd=d)
        assert code == 0 and "p.1: " in out and "p.3-4: " in out and "2 hits" in out, out
        code, out = run("note.pdf", "storage AND", cwd=d)
        assert code == 1 and out.rstrip().splitlines()[-1].startswith("No hit is not proof of absence. Try a shorter phrase"), out
        assert "No hit for 'storage AND' in the 4 pages of note.pdf." in out and "No text layer on page 2" in out, out
        code, out = run("note.pdf", "storage AND", "--ignore-case", cwd=d)
        assert code == 0 and ">>Storage and<<" in out, out
        code, out = run("note.pdf", "-5", cwd=d)
        assert code == 0 and "1 hit " in out and ">>-5<<" in out, out
        code, out = run("note.pdf", "the", "--max", "2", cwd=d)
        assert code == 0 and out.count(">>the<<") == 2 and "the first 2 shown" in out, out

        # --pages limits a search and names the pages searched.
        code, out = run("note.pdf", "reservoir", "--pages", "3-4", cwd=d)
        assert code == 1 and "No hit for 'reservoir' in pages 3-4 of note.pdf." in out and "No text layer" not in out, out
        # Pages that do not follow each other are not joined into one sentence.
        code, out = run("note.pdf", "daily inflow", "--pages", "1,3", cwd=d)
        assert code == 1, out

        # --pages alone prints the pages, each with a header, and says when a page has no text.
        code, out = run("note.pdf", "--pages", "2-3", cwd=d)
        assert code == 0 and "===== page 2 of 4 =====\n(no text layer on this page" in out, out
        assert "===== page 3 of 4 =====\ninflow at the upper gauge." in out and "page 1 of" not in out and "page 4 of" not in out, out
        code, out = run("note.pdf", "--pages", "4-", cwd=d)
        assert code == 0 and "===== page 4 of 4 =====" in out and "Table 12" in out, out

        # What cannot be used stops with status 2.
        code, out = run("note.pdf", "--pages", "9", cwd=d)
        assert code == 2 and "there is no page 9, the PDF has 4 pages" in out, out
        code, out = run("note.pdf", "rule", "--context", "-1", cwd=d)
        assert code == 2 and "0 or more" in out, out
        code, out = run("note.pdf", "--pages", "x", cwd=d)
        assert code == 2 and "--pages takes numbers" in out, out
        code, out = run("note.pdf", "(", "--regex", cwd=d)
        assert code == 2 and "not a regular expression" in out, out
        code, out = run("absent.pdf", "rule", cwd=d)
        assert code == 2 and "cannot be read" in out, out
        code, out = run("words.pdf", "rule", cwd=d)
        assert code == 2 and "not a PDF file" in out, out
        code, out = run("note.pdf", cwd=d)
        assert code == 2 and "give a PATTERN" in out, out

        # A damaged file loses pages in silence: the page then looks like a scan. This is said.
        data = (d / "note.pdf").read_bytes()
        (d / "hurt.pdf").write_bytes(data.replace(b"/MediaBox [0 0 612 792] /Resources", b"/MediaBox [0 0 612 792 /Resources", 1))
        code, out = run("hurt.pdf", "ration", cwd=d)
        assert "has faults" in out and "may be missing" in out, out
        assert "has faults" not in run("note.pdf", "ration", cwd=d)[1]

        # A PDF without any text layer was not searched at all: status 2, not "no hit".
        make_pdf(d / "scan.pdf", [[], []])
        code, out = run("scan.pdf", "rule", cwd=d)
        assert code == 2 and "no text layer on any of its 2 pages" in out and "could not be run" in out and "No hit" not in out, out

        # A phrase with a page footer and a page header between its halves is found in two halves, and says so.
        make_pdf(d / "ward.pdf", [["Each morning the night nurse wrote down each", "Ward report, page 12"],
                                  ["Clinic of the north, 2031", "visit in the blue book of the ward."]])
        code, out = run("ward.pdf", "the night nurse wrote down each visit in the blue book", cwd=d)
        assert code == 0 and "p.1-2: " in out and "<< [Ward report, page 12 Clinic of the north, 2031] >>visit in the blue book<<" in out, out
        assert "does not stand there in one piece" in out, out
        # Between the foot of one column and the head of the next stand a page number and the running line of the journal.
        make_pdf(d / "columns.pdf", [[f"The {a} column ends when the night bus", f"Annals of buses, 2031, {n}", "", "", f"{n}", "", "", f"stops at the {b} on its way home."]
                                        for n, (a, b) in enumerate((("first", "mill"), ("long", "school"), ("other", "river"), ("last", "bridge")), 11)])
        code, out = run("columns.pdf", "when the night bus stops at the school", cwd=d)
        assert code == 0 and "p.2 (printed 12): " in out and ">>when the night bus stops at the school<<" in out and "running line" in out, out
        # Words that the layout does not repeat are not passed over, and what it repeats can still be looked for.
        make_pdf(d / "once.pdf", [["The night bus", "", "", "which is red", "", "", "stops at the school."]] + [["Other text.", "", "", str(n)] for n in range(3)])
        assert run("once.pdf", "The night bus stops at the school", cwd=d)[0] == 1
        assert run("columns.pdf", "Annals of buses", cwd=d)[0] == 0
        # No hit: what was tried besides, capital letters and the longest part that is there.
        code, out = run("ward.pdf", "ward REPORT", cwd=d)
        assert code == 1 and "With capital letters set aside there is 1 hit, the first on p.1" in out, out
        code, out = run("ward.pdf", "visit in the green book of the ward", cwd=d)
        assert code == 1 and 'words 5 to 8 of 8, on p.2; it starts only after "green"' in out, out
    print("pdf_find.py: all checks passed")


if __name__ == "__main__":
    main()
