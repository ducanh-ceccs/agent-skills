#!/usr/bin/env python3
"""Checks of in_source.py on invented texts. Run: python3 test_in_source.py"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

SCRIPT = Path(__file__).with_name("in_source.py")

SOURCE = """The reservoir fills in the wet season and is drawn down
in the dry months, so that the turbines can run when in-
flow is low. Storage doesn\u2019t create energy, it moves it.
The \ufb01rst \ufb02ood of the year arrives in late spring.
The survey covered 12345 households and found a mean of 3.14159 units.
Losses were \u22122.5 units in RUN-12 and RUN-3. A well-
known rule applies. The plant has 1 250 staff.
"""

DOCUMENT = """# 2.1 Findings

The note says "the reservoir fills in the wet season and is drawn down in the dry months" and
that "the turbines can run when inflow is low". It adds: "Storage doesn't create energy, it moves it."
Also \u201cthe first flood of the year arrives\u201d and "The survey covered 12345 households".
Shortened: "The reservoir fills in the wet season ... so that the turbines can run".
Wrong: "the reservoir empties in the wet season and is drawn down". A "well-known rule applies".
Added: "the turbines [of the plant] can run", and a short "late spring".

> Losses were \u22122.5 units in RUN-12

There were 12,345 households, mean 3.14 (exactly 3.14159), and 77 sites. Loss -2.5. Share 4.5.
See `code 999`, https://example.org/2024/55 and [@lee2019]. RUN-12 and RUN-1 ran. Staff: 1250.
An open "mark is left here.
"""


def run(*args, cwd, env=None):
    r = subprocess.run([sys.executable, str(SCRIPT), *args], cwd=cwd, capture_output=True, text=True, env=env)
    return r.returncode, r.stdout + r.stderr


def row(out, start):
    """The first line of the report that starts with this line number, kind and text."""
    rows = [l for l in out.splitlines() if " ".join(l.split()).startswith(start)]
    assert rows, f"no line starts with {start!r} in:\n{out}"
    return rows[0]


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


W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006"'


def word(path: Path, *paragraphs: str) -> None:
    """A .docx from paragraphs. {tab}, {br} and {hyphen} are Word's own marks, {box:...} a text box as Word stores it, twice, and {from:...} text moved away."""
    run = lambda t: f'<w:r><w:t xml:space="preserve">{t}</w:t></w:r>'
    body = ""
    for p in paragraphs:
        inner = ""
        for t in re.split(r"(\{.*?\})", p):
            kind, _, words = t.strip("{}").partition(":")
            box = f"<w:txbxContent><w:p>{run(words)}</w:p></w:txbxContent>"
            inner += run(t) if t[:1] != "{" else {"tab": "<w:r><w:tab/></w:r>", "br": "<w:r><w:br/></w:r>", "hyphen": "<w:r><w:noBreakHyphen/></w:r>", "from": f"<w:moveFrom>{run(words)}</w:moveFrom>",
                     "box": f"<w:r><mc:AlternateContent><mc:Choice>{box}</mc:Choice><mc:Fallback>{box}</mc:Fallback></mc:AlternateContent></w:r>"}[kind]
        body += f"<w:p>{inner}</w:p>"
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("word/document.xml", f"<w:document {W}><w:body>{body}</w:body></w:document>")


def hurt(good: Path, part: str, bad: Path) -> list[Path]:
    """Copies of an Office file that cannot be read: a damaged part, one that says it unpacks to 2 GB, one behind a password."""
    with zipfile.ZipFile(good) as z:
        at, parts = z.getinfo(part).header_offset + 30 + len(part) + 20, {n: z.read(n) for n in z.namelist()}
    data = bytearray(good.read_bytes())
    data[at:at + 40] = b"\xff" * 40
    out = [bad.with_name(f"{k}{bad.suffix}") for k in ("damaged", "bomb", "locked")]
    out[0].write_bytes(bytes(data))
    with zipfile.ZipFile(out[1], "w", zipfile.ZIP_DEFLATED) as z:
        for n, content in parts.items():
            z.writestr(n, content)
        z.getinfo(part).file_size = 2 << 30
    out[2].write_bytes(b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1" + bytes(600))
    return out


def main() -> None:
    skipped = ""
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        (d / "src.txt").write_text(SOURCE, encoding="utf-8")
        (d / "table.csv").write_text("site;share\nA;4,5\nB;1,234\n", encoding="utf-8")
        (d / "cells.csv").write_text("low,high\n12,345\n", encoding="utf-8")
        (d / "doc.md").write_text(DOCUMENT, encoding="utf-8")

        code, out = run("doc.md", "--source", "cells.csv", "--source", "src.txt", "--source", "table.csv", "--id-pattern", r"RUN-\d+", cwd=d)
        assert code == 1, out
        # Quotations: each difference of typesetting is named, and only the one that was needed.
        assert row(out, 'line 3 quote "the reservoir fills').endswith("found after normalisation (whitespace and line breaks, capital letters) in src.txt"), out
        assert row(out, 'line 4 quote "the turbines can run when inflow').endswith("(hyphenation at a line end) in src.txt"), out
        assert row(out, 'line 4 quote "Storage').endswith("(quote style) in src.txt"), out
        assert row(out, 'line 5 quote "the first flood').endswith("(ligatures, capital letters) in src.txt"), out
        assert row(out, 'line 5 quote "The survey covered').endswith("found as written in src.txt"), out
        assert "(ellipsis standing for left-out words) in src.txt; words left out or replaced between the parts: 8" in row(out, "line 6 quote"), out
        assert 'NOT FOUND (nearest: words 4 to 11 of 11 stand in src.txt; it starts after "empties")' in row(out, 'line 7 quote "the reservoir empties'), out
        assert row(out, 'line 7 quote "well-known').endswith("(hyphenation at a line end) in src.txt"), out
        assert "(words in square brackets added by the writer) in src.txt" in row(out, 'line 8 quote "the turbines [of'), out
        assert row(out, "line 10 quote").endswith("found as written in src.txt"), out
        assert '"late spring"' not in out and "quotations shorter than 4 words, not checked (see --min-quote-words): 1" in out, out
        assert "a quotation mark without its partner on line 14" in out, out
        # Numbers: by value, with the way the source writes them.
        assert row(out, "line 12 number 12,345").endswith('(thousands separator) in src.txt; the source has "12345"'), out
        assert row(out, "line 12 number 3.14 ").endswith('(rounding to the digits shown) in src.txt; the source has "3.14159"'), out
        assert row(out, "line 12 number 3.14159").endswith("found as written in src.txt"), out
        assert row(out, "line 12 number 77").endswith("NOT FOUND"), out
        assert row(out, "line 12 number -2.5").endswith('(minus sign style) in src.txt; the source has "\u22122.5"'), out
        assert row(out, "line 12 number 4.5").endswith('(decimal comma) in table.csv; the source has "4,5"'), out
        assert "may be two numbers" in row(out, "line 13 number 1250"), out
        # Not numbers of the text: heading number, code, link, citation key. Cells 12 and 345 of the CSV are not 12,345.
        for absent in ("number 2.1", "number 999", "number 2024", "number 55", "number 2019"):
            assert absent not in out, (absent, out)
        assert "numbers in code, HTML tags, links, citation keys, dates, powers, heading and list numbers, not checked: 4" in out, out
        assert "numbers inside a quotation or identifier, checked with it: 2" in out, out
        # Identifiers: RUN-1 is not found inside RUN-12.
        assert row(out, "line 13 id RUN-12").endswith("found as written in src.txt"), out
        assert row(out, "line 13 id RUN-1 ").endswith("NOT FOUND"), out
        # The summary counts each class and lists again what needs a look.
        assert "quotes   10: 2 found as written, 7 found after normalisation, 1 not found" in out, out
        assert "numbers  7: 1 found as written, 5 found after normalisation, 1 not found" in out, out
        assert "ids      3: 2 found as written, 0 found after normalisation, 1 not found" in out, out
        assert "Needed normalisation: 12" in out and "Not found: 3" in out, out
        assert out.count("NOT FOUND") == 6, out

        # --what and --min-quote-words choose what is checked.
        code, out = run("doc.md", "--source", "src.txt", "--what", "quotes", "--min-quote-words", "2", cwd=d)
        assert 'quote   "late spring"  found as written in src.txt' in out and " number  " not in out, out

        # Everything found gives status 0 and still the counts, never a bare "all found".
        (d / "fine.md").write_text('It says "found a mean of 3.14159 units" for 12345 households.\n', encoding="utf-8")
        code, out = run("fine.md", "--source", "src.txt", cwd=d)
        assert code == 0, out
        assert "quotes   1: 1 found as written, 0 found after normalisation, 0 not found" in out, out
        assert "numbers  1: 1 found as written" in out and "Not found: 0" in out and "all found" not in out, out

        # A document without items says that nothing was checked.
        (d / "bare.md").write_text("Nothing to look up here.\n", encoding="utf-8")
        code, out = run("bare.md", "--source", "src.txt", cwd=d)
        assert code == 0 and out.count("none were taken from the document, so none were checked") == 2, out

        # 1,234 and 1.234: read by the flag, and the other reading is named when the number is not found.
        (d / "amb.md").write_text("The share is 1.234 here.\n", encoding="utf-8")
        code, out = run("amb.md", "--source", "table.csv", cwd=d)
        assert code == 1 and 'the source has "1,234" in table.csv, which is this value only when its comma or point is read the other way' in out, out
        # A document with decimal points checked against a source with decimal commas: each side is read its own way.
        code, out = run("amb.md", "--source", "table.csv", "--decimal-comma", "sources", cwd=d)
        assert code == 0 and "number  1.234  found after normalisation (decimal comma) in table.csv" in out, out
        (d / "amb2.md").write_text("The share is 1,234 here.\n", encoding="utf-8")
        code, out = run("amb2.md", "--source", "table.csv", "--decimal-comma", cwd=d)
        assert code == 0 and "number  1,234  found as written in table.csv" in out, out
        (d / "sign.md").write_text("The loss was 2.5 units.\n", encoding="utf-8")
        code, out = run("sign.md", "--source", "src.txt", cwd=d)
        assert code == 1 and "with the other sign" in out, out

        # Small numbers and years are found in almost any source, and the report says so instead of counting them as support.
        (d / "weak.md").write_text("In 2021 the 3 teams made 12345 visits.\n", encoding="utf-8")
        (d / "weak.txt").write_text("Founded 2021. Page 3. There were 12345 visits.\n", encoding="utf-8")
        code, out = run("weak.md", "--source", "weak.txt", cwd=d)
        assert code == 0 and out.count("(weak: so short a number, or a year, stands in almost any source)") == 2, out
        assert "of the numbers found, 2 are weak (under 100 without decimals, or a year) and 1 are not" in out, out
        assert "Not checked: that a number is the one for its sentence" in out, out
        # Dates, powers, digits inside codes and HTML tags are not numbers of the text.
        (d / "odd.md").write_text('On 2031-03-09 and 09/03/2031 about 10^6 doses, run a1b2c3 at 5h30, <span data-n="77">ok</span>, 4096 left.\n', encoding="utf-8")
        code, out = run("odd.md", "--source", "weak.txt", cwd=d)
        assert code == 1 and out.count(" number  ") == 2 and "number  4096  NOT FOUND" in out, out
        (d / "area.md").write_text("Rooms of 412m2, 7km2 and 5h30.\n", encoding="utf-8")
        code, out = run("area.md", "--source", "weak.txt", cwd=d)
        assert "number  412  NOT FOUND" in out and "number  7  NOT FOUND" in out and out.count(" number  ") == 4, out
        # Letters stored in another Unicode form, the place of a Vietnamese tone mark, raised digits, and a quotation in a quotation.
        (d / "vi.txt").write_text("Nha\u0300 ma\u0301y th\u1ee7y \u0111i\u1ec7n nh\u1ecf c\u1ea5p n\u01b0\u1edbc cho 40 ha/km2. She said \"come back 'soon' please\" twice.\n", encoding="utf-8")
        (d / "vi.md").write_text("Ghi: \"nh\u00e0 m\u00e1y thu\u1ef7 \u0111i\u1ec7n nh\u1ecf c\u1ea5p n\u01b0\u1edbc cho 40 ha/km\u00b2\" and \u201ccome back \u201csoon\u201d please\u201d.\n", encoding="utf-8")
        code, out = run("vi.md", "--source", "vi.txt", "--what", "quotes", cwd=d)
        assert code == 0 and "raised or lowered digits, Unicode form or place of a Vietnamese tone mark" in out, out
        # A document or a set of sources without text stops with status 2: nothing was checked.
        (d / "none.md").write_text("\n", encoding="utf-8")
        code, out = run("none.md", "--source", "src.txt", cwd=d)
        assert code == 2 and "has no text" in out, out
        code, out = run("doc.md", "--source", "none.md", cwd=d)
        assert code == 2 and "no source has any text" in out, out

        # LaTeX: quotes in ``...'' and a quote environment, numbers of the preamble, labels and comments left out.
        (d / "note.tex").write_text(
            "\\documentclass[11pt]{article}\n\\begin{document}\n\\section{Results}\\label{sec:4}\n"
            "They write ``the \\emph{turbines} can run when inflow is low'' \\cite{lee2019}. % 31 runs\n"
            "\\begin{quote}\nThe survey covered 12345 households\n\\end{quote}\nMean 3.1416.\n\\end{document}\n", encoding="utf-8")
        code, out = run("note.tex", "--source", "src.txt", cwd=d)
        assert code == 0, out
        assert "(hyphenation at a line end, markup in the document) in src.txt" in row(out, "line 4 quote"), out
        assert row(out, "line 6 quote").endswith("found as written in src.txt"), out
        assert "numbers  1: 0 found as written, 1 found after normalisation" in out and "number  3.1416" in out, out

        # Chapters that a LaTeX file pulls in are not read, and that is said.
        (d / "main.tex").write_text("\\begin{document}\nA mean of 3.14159. \\\\% 31 runs\n\\input{ch/two} \\include{ch/three}\n\\end{document}\n", encoding="utf-8")
        code, out = run("main.tex", "--source", "src.txt", cwd=d)
        assert code == 0 and "numbers  1: 1 found" in out and "not read, so give each by itself: ch/two, ch/three" in out, out

        # A cell of 200,000 letters is read like any other.
        (d / "long.csv").write_text("a,b\n" + "x" * 200000 + ",4096\n", encoding="utf-8")
        assert "number  4096  found as written in long.csv" in run("odd.md", "--source", "long.csv", cwd=d)[1]

        # Files that cannot be read stop the check with status 2.
        code, out = run("doc.md", "--source", "absent.txt", cwd=d)
        assert code == 2 and "cannot be read" in out, out
        code, out = run("absent.md", "--source", "src.txt", cwd=d)
        assert code == 2 and "cannot be read" in out, out
        code, out = run("doc.md", "--source", "src.txt", "--what", "ids", cwd=d)
        assert code == 2 and "--id-pattern" in out, out

        # Word and Excel files, written here from their XML so that no library is needed.
        w = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
        x = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
        rel = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
        with zipfile.ZipFile(d / "draft.docx", "w") as z:
            z.writestr("word/document.xml", f'<w:document xmlns:w="{w}"><w:body><w:p><w:r><w:t>Visits rose by 12.5 to </w:t></w:r><w:r><w:t>1,340.</w:t></w:r></w:p>'
                       '<w:p><w:r><w:t>The nurse said \u201cwe had no chairs left in March\u201d.</w:t></w:r><w:del><w:r><w:delText>777</w:delText></w:r></w:del></w:p></w:body></w:document>')
        with zipfile.ZipFile(d / "book.xlsx", "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("xl/workbook.xml", f'<workbook xmlns="{x}" xmlns:r="{rel}"><sheets><sheet name="Visits" r:id="a"/><sheet name="Notes" r:id="b"/></sheets></workbook>')
            z.writestr("xl/_rels/workbook.xml.rels", '<R><Relationship Id="a" Target="worksheets/s1.xml"/><Relationship Id="b" Target="/xl/worksheets/s2.xml"/></R>')
            z.writestr("xl/sharedStrings.xml", f'<sst xmlns="{x}"><si><t>total</t></si><si><r><t>we had no chairs </t></r><r><t>left in March</t></r></si></sst>')
            z.writestr("xl/worksheets/s1.xml", f'<worksheet xmlns="{x}"><sheetData><row><c t="s"><v>0</v></c><c><v>1340</v></c><c><v>12.499999999999998</v></c></row></sheetData></worksheet>')
            z.writestr("xl/worksheets/s2.xml", f'<worksheet xmlns="{x}"><sheetData><row><c t="s"><v>1</v></c></row></sheetData></worksheet>')
        code, out = run("draft.docx", "--source", "book.xlsx", cwd=d)
        assert code == 0, out
        assert "in book.xlsx, sheet Visits" in row(out, "line 1 number 1,340"), out
        assert row(out, "line 1 number 12.5"), out
        assert "sheet Notes" in row(out, "line 2 quote") and "777" not in out, out
        code, out = run("draft.docx", "--source", "src.txt", cwd=d)
        assert code == 1 and "NOT FOUND" in row(out, "line 2 quote"), out
        (d / "bad.docx").write_text("no zip", encoding="utf-8")
        code, out = run("bad.docx", "--source", "src.txt", cwd=d)
        assert code == 2 and "cannot be read" in out, out

        # Word's own tab, line break and hyphen, a text box (stored twice), and text moved away with tracked changes.
        word(d / "marks.docx", "Total{tab}12.5 kg, change {hyphen}2.5, in 31{hyphen}35 rooms.{box:The box has 941 beds.}", "{from:And 777 cooks.}End.")
        (d / "marks.txt").write_text("12.5 and -2.5 and 31 to 35 and 941\n", encoding="utf-8")
        code, out = run("marks.docx", "--source", "marks.txt", "--what", "numbers", cwd=d)
        assert code == 0 and "numbers  5: 5 found as written" in out, out
        for good, part, source in (("marks.docx", "word/document.xml", False), ("book.xlsx", "xl/worksheets/s1.xml", True)):
            for f in hurt(d / good, part, d / f"x{Path(good).suffix}"):
                code, out = run(*(("draft.docx", "--source", f.name) if source else (f.name, "--source", "src.txt")), cwd=d)
                assert code == 2 and "cannot be read" in out and "Traceback" not in out, (f, out)
            assert "password" in out, out

        # A PDF source without pdftotext on the path: a clear message and status 2.
        make_pdf(d / "paper.pdf", [
            ["The valve opens when the level passes the upper", "mark, and the oper-", "ator records 4,820 readings. The gauge is read"],
            [],
            ["at noon each day by a well-", "known crew of 12 people."]])
        empty = d / "no_programs"
        empty.mkdir()
        code, out = run("doc.md", "--source", "paper.pdf", cwd=d, env={**os.environ, "PATH": str(empty)})
        try:
            import fitz  # noqa: F401  (PyMuPDF stands in for the program when it is installed, and says so)
            assert code == 1 and "pdftotext is not on the path, so paper.pdf was read with PyMuPDF" in out, out
        except ImportError:
            assert code == 2 and "pdftotext" in out and "not on the path" in out, out

        if shutil.which("pdftotext"):
            (d / "pdf.md").write_text(
                'They say "the level passes the upper mark, and the operator records" 4820 readings,\n'
                'that "the gauge is read at noon each day" by a "well-known crew of 12 people",\n'
                'and that "the valve never opens at night".\n', encoding="utf-8")
            code, out = run("pdf.md", "--source", "paper.pdf", cwd=d)
            assert code == 1, out
            assert "source paper.pdf (3 pages; no text layer on page 2 (a scan needs OCR))" in out, out
            assert " found " in row(out, "line 1 quote") and row(out, "line 1 quote").split(";")[0].endswith("in paper.pdf p.1"), out
            assert row(out, "line 1 number 4820").endswith('(thousands separator) in paper.pdf p.1; the source has "4,820"'), out
            # A sentence that runs over a page break names both pages.
            assert " found " in row(out, "line 2 quote \"the gauge") and row(out, 'line 2 quote "the gauge').endswith("in paper.pdf p.1-3"), out
            assert " found " in row(out, 'line 2 quote "well-known') and row(out, 'line 2 quote "well-known').endswith("in paper.pdf p.3"), out
            assert "NOT FOUND" in row(out, "line 3 quote"), out
            # A PDF without any text layer says so.
            make_pdf(d / "scan.pdf", [[], []])
            code, out = run("pdf.md", "--source", "scan.pdf", cwd=d)
            assert code == 2 and "no source has any text" in out and "NOT FOUND" not in out, out
            code, out = run("pdf.md", "--source", "scan.pdf", "--source", "paper.pdf", cwd=d)
            assert code == 1 and "NO page has a text layer" in out and "a source without any text, in which nothing could be found: scan.pdf" in out, out

            # A quotation with a page footer and header between its halves, and one whose word carries a reference number.
            make_pdf(d / "ward.pdf", [["Each morning the night nurse wrote down each", "Ward report, page 12"],
                                      ["Clinic of the north, 2031", "visit in the blue book of the ward.", "Waiting fell in every ward41. Staff agreed."]])
            (d / "ward.md").write_text('It says "the night nurse wrote down each visit in the blue book" and\n"waiting fell in every ward. Staff agreed".\n', encoding="utf-8")
            code, out = run("ward.md", "--source", "ward.pdf", "--what", "quotes", cwd=d)
            assert code == 0, out
            assert "(text between its two halves at a page break) in ward.pdf p.1-2" in row(out, "line 1 quote"), out
            assert 'the source text has "ward report, page 12 clinic of the north, 2031"' in row(out, "line 1 quote"), out
            assert "a reference or footnote number joined to a word in the source) in ward.pdf p.2" in row(out, "line 2 quote"), out
            # A page number and a running line of the journal between two columns do not make a true quotation a false one, other words do.
            make_pdf(d / "columns.pdf", [[f"The {a} column ends when the night bus", f"Annals of buses, 2031, {n}", "", "", f"{n}", "", "", f"stops at the {b} on its way home."]
                                        for n, (a, b) in enumerate((("first", "mill"), ("long", "school"), ("other", "river"), ("last", "bridge")), 11)])
            make_pdf(d / "once.pdf", [["The night bus", "", "", "which is red", "", "", "stops at the school."]] + [["Other text.", "", "", str(n)] for n in range(3)])
            (d / "col.md").write_text('It says "when the night bus stops at the school".\n', encoding="utf-8")
            code, out = run("col.md", "--source", "columns.pdf", "--what", "quotes", cwd=d)
            assert code == 0 and "running line of the layout in the middle of it) in columns.pdf p.2" in row(out, "line 1 quote"), out
            (d / "col.md").write_text('It says "The night bus stops at the school".\n', encoding="utf-8")
            assert run("col.md", "--source", "once.pdf", "--what", "quotes", cwd=d)[0] == 1
        else:
            skipped = "the checks on a PDF source were skipped, because pdftotext is not on the path"
    if skipped:
        print(f"in_source.py: {skipped}")
        print("in_source.py: all other checks passed")
    else:
        print("in_source.py: all checks passed")


if __name__ == "__main__":
    main()
