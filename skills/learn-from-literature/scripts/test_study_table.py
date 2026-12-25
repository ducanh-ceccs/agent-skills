#!/usr/bin/env python3
"""Checks of study_table.py on an invented table and two invented papers. Run: python3 test_study_table.py"""
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pdf_find  # noqa: E402
import study_table  # noqa: E402
from test_pdf_find import make_pdf  # noqa: E402

SCRIPT = Path(__file__).with_name("study_table.py")
TEMPLATE = SCRIPT.parent.parent / "templates" / "study-table.md"

GOOD = """
| Study | File | Read | Setting | What was compared | Finding | For us |
|---|---|---|---|---|---|---|
| Marlow 2019 | marlow_2019.pdf | full | 14 libraries (p. 1) | evening hours against none, same towns (p. 1) | loans up 6.5 % (p. 2); "no change on Sundays" (p. 2) | the Sunday part |
| Osei & Lind 2021 | | methods and results | 1,200 readers (p. 12) | not reported (p. 11-12 read) | visits, not loans, rose (Fig. 2) | |
"""


def run(*args):
    r = subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def main() -> None:
    same = lambda a, b: study_table.re.fullmatch(study_table.printed_ways(a), b) is not None
    assert same("11,7", "11.7") and same("14.9", "14.90") and same("14.90", "14.9") and same("1200", "1,200") and same("1.200", "1200")
    assert not same("11.7", "117") and not same("12", "1.2")
    place = lambda s: study_table.PLACE.search(s) is not None
    assert all(map(place, ("p. 4", "pp. 4-6", "Fig. 3", "Table S2", "Section 3.1", "\u00a7 2", "Eq. 5", "abstract", "tr. 7", "H\u00ecnh 3", "B\u1ea3ng 2", "Appendix B")))
    assert not any(map(place, ("14 libraries", "a table of loans", "the figure falls", "in line with others")))

    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        t = d / "t.md"
        t.write_text(GOOD, encoding="utf-8")
        code, out = run(t)
        assert code == 0 and "2 studies, 6 filled cells: 6 name their place" in out, out

        # Each fault once.
        bad = GOOD.replace("14 libraries (p. 1)", "14 libraries").replace("| methods and results |", "| abstract |") \
            .replace("not reported (p. 11-12 read)", "n/a") + "| Marlow 2019 | | | | | | |\n"
        t.write_text(bad, encoding="utf-8")
        code, out = run(t)
        for said in ('no place is named: "Setting"', "read only as an abstract", '"n/a" does not say', "this study also has line 4", "does not say how far"):
            assert said in out, (said, out)
        assert code == 1, out

        # A table of something else is passed over; a file without a table of studies cannot be used.
        t.write_text(GOOD + "\n| Source | Why wanted |\n|---|---|\n| Bell 1999 | cited everywhere |\n", encoding="utf-8")
        assert "Passed over, not a table of studies: line 7" in run(t)[1]
        t.write_text("no table here\n", encoding="utf-8")
        assert run(t)[0] == 2
        # The same table as CSV, with a place for the whole row and headings of its own.
        (d / "t.csv").write_text('Work,Depth of reading,Setting,Locator\n"Marlow 2019",full,"14 libraries","p. 1"\n', encoding="utf-8")
        code, out = run(d / "t.csv", "--study", "Work")
        assert code == 0 and "1 rest on a place for the whole row" in out, out
        # Authors in other scripts are different studies, headings may be stored as letter plus accent, outer bars may be missing.
        def table(rows, name="v.md"):
            (d / name).write_text(rows, encoding="utf-8")
            return run(d / name)
        for pair in (("\u738b", "\u674e"), ("\u0418\u0432\u0430\u043d\u043e\u0432", "\u041f\u0435\u0442\u0440\u043e\u0432")):
            code, out = table("| Study | Read | Size |\n|---|---|---|\n" + "".join(f"| {who} 2019 | full | 20 rooms (p. 3) |\n" for who in pair))
            assert code == 0, out
        assert table(unicodedata.normalize("NFD", "| B\u00e0i | M\u1ee9c \u0111\u1ecdc | C\u1ee1 |\n|---|---|---|\n| Marlow 2019 | full | 20 (tr. 1) |\n"))[0] == 0
        assert '"Size"' in table("Study | Read | Size\n---|---|---\nMarlow 2019 | full | 20 rooms\n")[1]
        # A cell beyond the last heading was once left out without a word.
        code, out = table("| Study | Read | Size |\n|---|---|---|\n| Marlow 2019 | full | 20 (p. 1) | 999 beds |\n")
        assert code == 1 and "line 3, Marlow 2019: 4 cells under 3 headings" in out, out
        # CSV with semicolons, and with a line break in a cell: the line is that of the file.
        code, out = table('Study;Read;Size\n"Marlow\n2019";full;20 rooms (p. 1)\nBell 2001;full;30 rooms\n', "v.csv")
        assert code == 1 and "line 4, Bell 2001: filled" in out, out
        assert table('Study,Read,Size\n"Marlow 2019,full,20\nBell 2001,full,30\n', "q.csv")[0] == 2
        # The filled example of the template keeps its own rules.
        if TEMPLATE.exists():
            code, out = run(TEMPLATE)
            assert code == 0, out

        if not (shutil.which("pdftotext") or pdf_find.pymupdf()):
            print("study_table.py: checks of the form passed; nothing is here to read a PDF with")
            return
        pdfs = d / "pdfs"
        pdfs.mkdir()
        make_pdf(pdfs / "marlow_2019.pdf", [["We follow 14 libraries. Evening hours are set against", "none in the same towns."],
                                            ["Loans rose by 6.50 %, with no change on Sun-", "days. Costs rose by 8.1 %."]])
        # Printed pages 11 to 14, so that p. 12 is the second page of the file.
        make_pdf(pdfs / "osei_2021_reading.pdf", [["Evening readers", "11"], ["We asked 1 200 readers", "12"], ["Results", "13"], ["Discussion", "14"]])
        t.write_text(GOOD, encoding="utf-8")
        code, out = run(t, "--papers", pdfs)
        assert code == 0 and "4 stand on the page named" in out and "Not opened" not in out, out
        t.write_text(GOOD.replace("14 libraries (p. 1)", "7 % of 14 libraries (p. 1)"), encoding="utf-8")
        assert '7 % is nowhere' in run(t, "--papers", pdfs)[1]
        t.write_text(GOOD.replace("6.5 % (p. 2)", "8.1 % (p. 1)").replace("1,200", "1,300").replace("no change on Sundays", "a change on Sundays"), encoding="utf-8")
        code, out = run(t, "--papers", pdfs)
        assert code == 1 and "8.1 is not on page 1 but on page 2" in out and "1,300 is nowhere" in out and '"a change on Sundays" is nowhere' in out, out
        # A row made from another version of the paper: everything is there, on other pages.
        moved = GOOD.replace("14 libraries (p. 1)", "14 libraries (p. 2)").replace("6.5 % (p. 2)", "6.5 % (p. 1)").replace('Sundays" (p. 2)', 'Sundays" (p. 1)')
        t.write_text(moved, encoding="utf-8")
        assert "Perhaps not the version" in run(t, "--papers", pdfs)[1] and "Marlow 2019 (its 2 decimal" in run(t, "--papers", pdfs)[1]
        # A letter with a stroke is found under its plain name, and thousands beside a decimal comma are one number.
        make_pdf(pdfs / "Dang_2020.pdf", [["In all 1.234,5 kg in 14 rooms."]])
        t.write_text("| Study | Read | Size |\n|---|---|---|\n| \u0110\u1eb7ng 2020 | full | 1234.5 kg (p. 1), 1,234.5 kg (p. 1), 1.234,5 kg (p. 1), 14 rooms (p. 1) |\n", encoding="utf-8")
        code, out = run(t, "--papers", pdfs)
        assert code == 0 and "4 stand on the page named" in out and "Not opened" not in out, out
    assert not same("1234.5", "12345") and not same("1.234,5", "1.234")
    print("study_table.py: all checks passed")


if __name__ == "__main__":
    main()
