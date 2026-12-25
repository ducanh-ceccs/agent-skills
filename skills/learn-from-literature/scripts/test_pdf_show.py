#!/usr/bin/env python3
"""Checks of pdf_show.py on a small PDF with invented text. Run: python3 test_pdf_show.py"""
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import time
import zlib
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pdf_show  # noqa: E402
from test_pdf_find import make_pdf  # noqa: E402

SCRIPT = Path(__file__).with_name("pdf_show.py")
PAGES = [
    ["The two waiting rooms were compared over a sum-", "mer month. Waiting fell from 35 to 3.5 minutes", "in the room with numbered tickets.12 No other", "change was made during", "7"],
    ["Annals of waiting rooms, page 8", "the whole of that month, apart from the clock."],
    [],
    ["Figure 2. Waiting by hour ........ 5"],
    ["Figure 2. Waiting by hour", "The curve falls."],
]


def run(*args, env=None):
    r = subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], capture_output=True, text=True, env=env)
    return r.returncode, r.stdout, r.stderr


def pixels(path):
    """Width, height and the bytes of a PNG as this script writes it (no row filter)."""
    data = Path(path).read_bytes()
    width, height = struct.unpack(">II", data[16:24])
    at, body = 8, b""
    while at < len(data):
        n, kind = struct.unpack(">I4s", data[at:at + 8])
        body += data[at + 8:at + 8 + n] if kind == b"IDAT" else b""
        at += n + 12
    raw = zlib.decompress(body)
    rows = [raw[y * (width * 3 + 1) + 1:(y + 1) * (width * 3 + 1)] for y in range(height)]
    return width, height, rows


def yellow_rows(path):
    """Rows of the picture, in points from the top of the page, that hold marked paper."""
    width, height, rows = pixels(path)
    paper = bytes(pdf_show.YELLOW)
    return {round(y * 792 / height) for y, r in enumerate(rows) if any(r[x:x + 3] == paper for x in range(0, width * 3, 3))}


def main() -> None:
    assert pdf_show.letters("3.5") == "3.5" and pdf_show.letters("(35)") == "35" and pdf_show.letters("\ufb01rst,") == "first"
    assert pdf_show.letters("-5") == "-5" and pdf_show.letters("well-") == "well" and pdf_show.letters("3\u20135") == "3-5"

    engines = [e for e, there in (("poppler", shutil.which("pdftotext") and shutil.which("pdftoppm")),
                                  ("pymupdf", pdf_show.pdf_find.pymupdf())) if there]
    if not engines:
        print("pdf_show.py: neither poppler nor PyMuPDF is here, so only the text part was checked")
        return
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        pdf = d / "note.pdf"
        make_pdf(pdf, PAGES)
        for e in engines:
            out = d / e
            use = ("--engine", e, "--dpi", 72)
            # A word broken at the line end, a passage over two lines, and the mark on the right lines only.
            code, text, err = run(pdf, "compared over a summer month", "-o", out, *use)
            assert code == 0 and "page 1 of 5" in text, (e, text, err)
            marked = yellow_rows(out / "note_p1.png")
            assert marked and min(marked) > 16 and max(marked) < 52, (e, sorted(marked))  # lines at 32 and 46 points
            # An existing picture is kept unless --force is given.
            assert run(pdf, "compared over", "-o", out, *use)[0] == 2
            # A raised number and a page header in the middle are passed over, and said.
            code, text, err = run(pdf, "numbered tickets. No other change was made during the whole of that month", "-o", out / "b.png", *use)
            assert code == 0 and "page 1 of 5" in text and "page 2 of 5" in text and "Annals of waiting rooms" in text, (e, text, err)
            assert (out / "b_p1.png").exists() and (out / "b_p2.png").exists()
            # 3.5 is not 35, and a wrong word is reported with the part that is there.
            code, text, err = run(pdf, "35", "-o", out / "c.png", "--crop", *use)
            assert code == 0 and "fell from >>35<< to 3.5" in text and "places have" not in text, (e, text)
            assert pixels(out / "c.png")[1] < 792 / 2
            code, text, err = run(pdf, "Waiting fell from 35 to 4.5 minutes", "-o", out / "d.png", *use)
            assert code == 1 and 'is "Waiting fell from 35 to", on page 1' in err and not (out / "d.png").exists(), (e, err)
            # A caption is taken from the figure and not from the list of figures.
            code, text, err = run(pdf, "Figure 2. Waiting by hour", "-o", out / "e.png", *use)
            assert code == 0 and "page 5 of 5" in text and "others are on page 4" in text, (e, text)
            # Of two places, the one on the page of another passage of the same call.
            code, text, err = run(pdf, "Waiting by hour", "The curve falls.", "-o", out / "h.png", *use)
            assert code == 0 and "page 5 of 5" in text and "page 4 of 5" not in text, (e, text)
            # A page without text: said when searched, drawn when only the page is asked for.
            assert run(pdf, "anything", "--page", 3, "-o", out / "f.png", *use)[0] == 2
            code, text, err = run(pdf, "--page", 3, "-o", out / "f.png", *use)
            assert code == 0 and not yellow_rows(out / "f.png"), (e, text, err)
        # A page that repeats itself, such as a table, does not make the search for the parts of a passage endless.
        make_pdf(d / "rep.pdf", [["yes no 12 kg " * 8] * 45] * 2)
        begin = time.time()
        assert run(d / "rep.pdf", " ".join(["yes no kg"] * 8), "-o", d / "r.png")[0] == 1 and time.time() - begin < 8
        # The lines of Markdown also work for a file whose name holds spaces and brackets.
        make_pdf(d / "my paper (1).pdf", PAGES[:1])
        code, text, err = run(d / "my paper (1).pdf", "numbered tickets", "-o", d / "my shots")
        assert code == 0 and f"](<{d / 'my shots' / 'my paper (1)_p1.png'}>)" in text, text
        (d / "x.pdf").write_text("not a PDF")
        assert run(d / "x.pdf", "word", "-o", d)[0] == 2
        assert run(d / "none.pdf", "word", "-o", d)[0] == 2
        # Without poppler on the path the library is used, and without both the script says what to install.
        code, text, err = run(pdf, "numbered tickets", "-o", d / "g.png", env={**os.environ, "PATH": str(d)})
        assert code == (0 if "pymupdf" in engines else 2) and ("page 1" in text or "poppler-utils" in err), (text, err)
    print(f"pdf_show.py: all checks passed ({' and '.join(engines)})")


if __name__ == "__main__":
    main()
