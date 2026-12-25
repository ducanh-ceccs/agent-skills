#!/usr/bin/env python3
"""Checks of kept_facts.py on an invented paragraph. Run: python3 test_kept_facts.py"""
import os
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

TOOL = Path(__file__).with_name("kept_facts.py")
BEFORE = """# Night flow in the district

Night flow fell from 1,240 to 1,020 litres per second after the valves were replaced [@okuda2018; @hallam2014].
The drop was not seen in the two districts without new valves. About 35 % of the pipes are older than 40 years.
Hallam et al. (2014) report a similar drop.
"""
AFTER = """# Night flow in the district

After the valves were replaced, night flow fell from 1240 to 1,020 litres per second [@okuda2018].
The drop was seen in the two districts without new valves. About 35 of the pipes are older than 40 years.
The repair took 1.9 days on average. Hallam et al. (2014) report a similar drop.
"""


def run(*args):
    r = subprocess.run([sys.executable, str(TOOL), *map(str, args)], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def docx(path: Path, text: str) -> None:
    ns = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
    body = "".join(f"<w:p><w:r><w:t>{line}</w:t></w:r></w:p>" for line in text.splitlines())
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("word/document.xml", f"<w:document {ns}><w:body>{body}</w:body></w:document>")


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
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        (d / "b.md").write_text(BEFORE)
        (d / "a.md").write_text(AFTER)
        code, out = run(d / "b.md", d / "a.md")
        assert code == 1, out
        assert "numbers no longer there: 1" in out and "35 %" in out, out          # the percent sign went
        assert "numbers that are new: 2" in out and "1.9" in out, out              # 35 without sign, and 1.9
        assert "\n  1240" not in out, out                                           # 1,240 and 1240 are the same number
        assert "citations no longer there: 1" in out and "hallam2014" in out, out
        assert "negation word no longer there: 1" in out and "was >>not<< seen" in out, out
        assert "Hallam et al. 2014" not in out, out                                 # the author-year citation is in both

        code, out = run(d / "b.md", d / "b.md")
        assert code == 0 and "are in both versions" in out and "was not checked" in out, out

        docx(d / "b.docx", BEFORE)
        docx(d / "a.docx", AFTER)
        code, out = run(d / "b.docx", d / "a.docx")
        assert code == 1 and "1.9" in out and "negation word no longer there" in out, out

        (d / "b.tex").write_text(r"Losses were 3,5 \% in 2019 \cite{okuda2018, hallam2014}.")
        (d / "a.tex").write_text(r"Losses were 3,5 \% in 2019 \cite{okuda2018}.")
        code, out = run(d / "b.tex", d / "a.tex", "--decimal-comma", "--ignore-years")
        assert code == 1 and "hallam2014" in out and "numbers" not in out.split("\n", 2)[2], out

        # Chapters that a LaTeX file pulls in are not compared, and that is said.
        (d / "a.tex").write_text(r"Losses were 3,5 \% in 2019 \cite{okuda2018}. \input{ch/two}")
        code, out = run(d / "a.tex", d / "a.tex")
        assert code == 0 and "pulls in ch/two" in out, out

        def pair(before, after, *flags):
            (d / "p.md").write_text(before, encoding="utf-8")
            (d / "q.md").write_text(after, encoding="utf-8")
            return run(d / "p.md", d / "q.md", *flags)

        # One year changed in a list of years. The list was once read as a single number, and the change was lost.
        code, out = pair("Counts for 2019, 2020, 2021 and 100 visits.\n", "Counts for 2019, 2020, 2022 and 100 visits.\n")
        assert code == 1 and "numbers no longer there: 1\n  2021" in out and "numbers that are new: 1\n  2022" in out, out
        # The counts of a number that is in both versions are given in the right order.
        code, out = pair("Ward A has 12 beds.\n\nWard B has 30 beds.\n", "Ward A has 12 beds.\n\nWard B has 12 beds.\n")
        assert "numbers that are new: 1\n  12 (1 times before, 2 after)" in out and ">>12<< beds" in out, out
        # 1.234,5 has one reading, whatever the flag. A date is three numbers. Digits inside a code are left out.
        code, out = pair("Cost 1.234,5 on 2031-03-09, run a1b2c3 at 5h30.\n", "Cost 1.234,6 on 2031-03-10, run a1b2c4 at 5h40.\n")
        assert "  1234.5\n" in out and "  1234.6\n" in out and "  9\n" in out and "  10\n" in out and out.count("\n      in: ") == 4, out
        # 12m2 is a number with its unit and no code.
        code, out = pair("A room of 12m2 and run a1b2.\n", "A room of 15m2 and run a1b3.\n")
        assert "numbers no longer there: 1\n  12\n" in out and "numbers that are new: 1\n  15\n" in out, out
        # The number is shown in a sentence that changed, also when the same number stands earlier in the text.
        code, out = pair("We saw 40 cats.\n\nLater 40 dogs came, and many more people than on any day before that one.\n",
                         "We saw 40 cats.\n\nLater 41 dogs came, and many more people than on any day before that one.\n")
        assert "Later >>40<< dogs" in out and "cats" not in out, out
        # "et al." does not end a sentence, so the citation is kept whole, and a changed author is seen.
        code, out = pair("Lee et al. (2020) found it.\n", "Roe et al. (2020) found it.\n")
        assert "citations no longer there: 1\n  Lee et al. 2020" in out and "Roe et al. 2020" in out, out
        # A month, a label or a unit before a year is not an author. A numbered citation and a DOI are citations.
        code, out = pair("In March 2021 the plan for Route 2050 used 600 MW 2030 [3] (10.1234/ab.5).\n", "The plan stands.\n")
        assert "citations no longer there: 2" in out and "[3]" in out and "10.1234/ab.5" in out and "March" not in out.split("citations")[1], out
        # Negation words: Vietnamese, the "n't" ending, and "No. 7" which is a number.
        code, out = pair("Tr\u1ea1m kh\u00f4ng m\u1edf c\u1eeda v\u00e0o ch\u1ee7 nh\u1eadt.\n", "Tr\u1ea1m m\u1edf c\u1eeda v\u00e0o ch\u1ee7 nh\u1eadt.\n")
        assert code == 1 and "negation word no longer there: 1" in out, out
        code, out = pair("The door isn't locked at night.\n", "The door is locked at night.\n")
        assert code == 1 and "negation word no longer there: 1" in out, out
        code, out = pair("Rule No. 7 holds for the ward.\n", "Rule 7 holds for the ward.\n")
        assert code == 0, out
        # Words of strength, and an old word beside a new number.
        code, out = pair("The drug may shorten the stay of some patients.\n", "The drug shortens the stay of all patients.\n")
        assert code == 1 and "gone: may, some; new: all" in out, out
        code, out = pair("The share of late buses fell slightly, from 21 % to 18 %.\n", "The share of late buses fell slightly, from 46 % to 12 %.\n")
        assert "does it still fit: fell, slightly" in out and "words of strength" not in out, out
        code, out = pair("Bác sĩ có thể rút ngắn thời gian chờ của phần lớn bệnh nhân.\n", "Bác sĩ rút ngắn thời gian chờ của tất cả bệnh nhân.\n")
        assert "gone: có thể, phần lớn; new: tất cả" in out, out
        code, out = pair("The buses may be late.\n", "The buses may be very late.\n")
        assert code == 0, out
        # A tab or a line break of Word stands between a word and a number. Without it "Total12" was a code, and 12 could become 15 unseen.
        for mark in ("{tab}", "{br}"):
            word(d / "t1.docx", f"Total{mark}12 kg of bread.")
            word(d / "t2.docx", f"Total{mark}15 kg of bread.")
            code, out = run(d / "t1.docx", d / "t2.docx")
            assert code == 1 and "numbers no longer there: 1\n  12" in out and "numbers that are new: 1\n  15" in out, out
        # Paragraphs of Word stay apart, also without a full stop, and a paragraph wrapped in another way is the same.
        word(d / "p1.docx", "Beds", "Ward A has 12", "Ward B has 30")
        word(d / "p2.docx", "Beds", "Ward A has 12", "Ward B has 31")
        code, out = run(d / "p1.docx", d / "p2.docx")
        assert "that differ: 1 before, 1 after" in out and "in: Ward B has >>30<<" in out, out
        code, out = pair("The night nurse counted\nthe 12 beds twice.\n", "The night nurse\ncounted the 12 beds twice.\n")
        assert code == 0 and "that differ: 0 before, 0 after" in out, out
        # Word's own hyphen is a minus or a range; a text box counts once; what was moved with tracked changes is not there twice.
        word(d / "h1.docx", "The change was {hyphen}5 in 3{hyphen}5 rooms.{box:The box has 9 beds.}", "{from:Ten 77 cooks.}Other text.")
        code, out = run(d / "h1.docx", d / "h1.docx")
        assert "before: 14 words, 4 numbers" in out, out
        (d / "h2.md").write_text("The change was -5 in 3-5 rooms.\n\nThe box has 9 beds.\n\nOther text.\n", encoding="utf-8")
        code, out = run(d / "h1.docx", d / "h2.md")
        assert code == 0, out
        # A space that does not break stands inside a number.
        code, out = pair("In all 1\u00a0240 visits, 1\u202f500 calls.\n", "In all 1,240 visits and 1500 calls.\n")
        assert "numbers" not in out.split("differ:")[1].split("same numbers")[0], out
        for f in hurt(d / "h1.docx", "word/document.xml", d / "x.docx"):
            code, out = run(d / "h1.docx", f)
            assert code == 2 and "cannot read" in out and "Traceback" not in out, (f, out)
        assert "password" in out, out
        r = subprocess.run([sys.executable, str(TOOL), str(d / "p.md"), str(d / "h2.md")], capture_output=True, env={**os.environ, "PYTHONIOENCODING": "cp1252"})
        assert b"Traceback" not in r.stderr, r.stderr      # as in a pipe on Windows
        # What cannot be compared says so with status 2: a missing file, bytes that are not UTF-8, an empty version.
        code, out = run(d / "absent.md", d / "a.md")
        assert code == 2 and "cannot read" in out, out
        (d / "latin.md").write_bytes(b"caf\xe9 12\n")
        code, out = run(d / "latin.md", d / "a.md")
        assert code == 2 and "not UTF-8" in out, out
        (d / "empty.md").write_text("")
        code, out = run(d / "empty.md", d / "a.md")
        assert code == 2 and "nothing to compare" in out, out
        # A long text is compared in seconds: only the sentences that differ are matched with each other.
        long_b = "".join(f"Site {i} was not visited in week {i % 52}, and its {i * 7} forms were kept.\n\n" for i in range(4000))
        code, out = pair(long_b, long_b.replace("Site 3999 was not visited", "Site 3999 was visited"))
        assert code == 1 and "that differ: 1 before, 1 after" in out and "negation word no longer there: 1" in out, out
    print("kept_facts.py: all checks passed")


if __name__ == "__main__":
    main()
