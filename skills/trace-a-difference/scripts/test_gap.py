#!/usr/bin/env python3
"""Checks of gap.py on invented tables. Run: python3 test_gap.py"""
import subprocess
import sys
import tempfile
from pathlib import Path

GAP = Path(__file__).with_name("gap.py")


def run(*args, cwd):
    r = subprocess.run([sys.executable, str(GAP), *args], cwd=cwd, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        (d / "old.csv").write_text("site,region,cost\nA,north,10\nB,north,20\nC,south,30\nD,south,3\nE,south,\n")
        (d / "new.csv").write_text("site;region;cost_total\nA;north;10\nB;north;25\nC;south;28.5\nF;south;1\nG;north;2\nE;south;7\n")

        code, out = run("old.csv", "new.csv", "--key", "site", "--value", "cost", "--value-b", "cost_total", "--by", "region", cwd=d)
        assert code == 1, out
        assert "in both 3, only old 1, only new 2" in out, out
        assert "blank or unreadable in old: 1" in out and "E" in out, out
        # old 63 (E left out), new 66.5 (E left out): gap +3.5 = +3 (new cases) - 3 (old case) + 3.5 (shared)
        assert "gap (new - old) +3.5" in out, out
        assert "cases only in new   +3" in out and "cases only in old   -3" in out and "cases in both       +3.5" in out, out
        assert "1 equal within 0, 2 changed (1 up, 1 down)" in out, out
        assert "+3.5 net and 6.5 gross" in out, out
        assert "north" in out and "+5" in out and "-1.5" in out, out

        # A tolerance turns a small change into agreement on that case.
        code, out = run("old.csv", "new.csv", "--key", "site", "--value", "cost", "--value-b", "cost_total", "--tol", "2", cwd=d)
        assert "2 equal within 2, 1 changed" in out, out

        # The same table twice agrees, with status 0.
        (d / "same.csv").write_text("site,cost\nA,1\nB,2\n")
        code, out = run("same.csv", "same.csv", "--key", "site", "--value", "cost", cwd=d)
        assert code == 0 and "the two tables agree" in out, out

        # Names written differently match only when asked, and the output says how many did.
        (d / "n1.csv").write_text("stop,riders\nB\u1ebfn \u0110\u00f2 2,10\nHill-Top,5\n")
        (d / "n2.csv").write_text("stop,riders\nben do-2,10\nHILL TOP,6\n")
        code, out = run("n1.csv", "n2.csv", "--key", "stop", "--value", "riders", cwd=d)
        assert "in both 0, only old 2, only new 2" in out, out
        code, out = run("n1.csv", "n2.csv", "--key", "stop", "--value", "riders", "--fold-keys", cwd=d)
        assert "in both 2, only old 0, only new 0" in out and "matched only after folding the keys: 2" in out and "gap (new - old) +1" in out, out
        (d / "n3.csv").write_text("stop,riders\nHill Top,1\nhill-top,2\n")
        code, out = run("n3.csv", "n2.csv", "--key", "stop", "--value", "riders", "--fold-keys", cwd=d)
        assert code == 2 and "become the same once folded" in out, out

        # A key that repeats and a missing column stop the comparison.
        (d / "twice.csv").write_text("site,cost\nA,1\nA,2\n")
        code, out = run("twice.csv", "same.csv", "--key", "site", "--value", "cost", cwd=d)
        assert code == 2 and "more than once" in out, out
        code, out = run("same.csv", "same.csv", "--key", "site", "--value", "price", cwd=d)
        assert code == 2 and "no column" in out, out

        key = ("--key", "site", "--value", "cost")
        # A quoted cell with quotes and commas inside, in front of the value column, does not shift the columns.
        (d / "q1.csv").write_text('site,note,region,cost\nA,"said ""late"", twice",north,10\nB,"line one\nline two",south,20\n')
        (d / "q2.csv").write_text('site,note,region,cost\nA,"said ""late"", twice",north,11\nB,plain,south,20\n')
        code, out = run("q1.csv", "q2.csv", *key, "--by", "region", cwd=d)
        assert code == 1 and "in both 2, only old 0, only new 0" in out and "gap (new - old) +1" in out, out
        assert "north" in out and "blank or unreadable" not in out, out

        # What cannot be read safely stops the comparison: a column named twice, a row with a cell too many,
        # a value column with no number, a file with a header only.
        (d / "twin.csv").write_text("site,cost,cost\nA,1,100\n")
        code, out = run("twin.csv", "same.csv", *key, cwd=d)
        assert code == 2 and "2 columns are named 'cost'" in out, out
        (d / "ragged.csv").write_text("site,cost\nA,1\nB, Hill, 2\n")
        code, out = run("ragged.csv", "same.csv", *key, cwd=d)
        assert code == 2 and "do not have the 2 cells of the header, first at line 3" in out, out
        (d / "empty.csv").write_text("site,cost\nA,\nB,\n")
        code, out = run("empty.csv", "same.csv", *key, cwd=d)
        assert code == 2 and "no value in column 'cost' could be read" in out and "Nothing was compared" in out, out
        (d / "head.csv").write_text("site,cost\n")
        code, out = run("head.csv", "same.csv", *key, cwd=d)
        assert code == 2 and "no rows" in out, out

        # Decimal commas and thousands separators are read when the file leaves no doubt, and the output says so.
        (d / "eu.csv").write_text("site;cost\nA;1.234,5\nB;0,5\nC;2.000\n", encoding="utf-8")
        (d / "us.csv").write_text('site,cost\nA,"1,234.5"\nB,0.5\nC,"2,100"\n')
        code, out = run("eu.csv", "us.csv", *key, cwd=d)
        assert code == 1 and "gap (new - old) +100" in out and "total: old 3,235, new 3,335" in out, out
        assert "old: 2 values written with a decimal comma" in out and "old: 1 values with a point read as a thousands separator" in out, out
        assert "new: 2 values written with a comma between thousands" in out and "blank or unreadable" not in out, out
        # "1,234" alone can be read two ways: refused until told, and then read as told.
        (d / "open.csv").write_text('site,cost\nA,"1,234"\nB,"2,500"\n')
        code, out = run("open.csv", "open.csv", *key, cwd=d)
        assert code == 2 and "can be read two ways" in out, out
        code, out = run("open.csv", "open.csv", *key, "--decimal", "point", cwd=d)
        assert code == 0 and "total: old 3,734, new 3,734" in out, out
        code, out = run("open.csv", "open.csv", *key, "--decimal", "comma", cwd=d)
        assert code == 0 and "total: old 3.734, new 3.734" in out, out
        (d / "mixed.csv").write_text('site;cost\nA;3,5\nB;3.14\n')
        code, out = run("mixed.csv", "mixed.csv", *key, cwd=d)
        assert code == 2 and "mixes two ways of writing numbers" in out, out

        # A unit in every cell of both tables is taken off. In some cells only, those cells are unreadable.
        (d / "u1.csv").write_text("site,cost\nA,10 %\nB,20 %\n")
        (d / "u2.csv").write_text("site,cost\nA,10%\nB,25%\n")
        code, out = run("u1.csv", "u2.csv", *key, cwd=d)
        assert code == 1 and "the unit '%' stands in every filled cell" in out and "gap (new - old) +5" in out, out
        code, out = run("u1.csv", "same.csv", *key, cwd=d)
        assert code == 2 and "no value in column 'cost' could be read" in out and "'10 %'" in out, out
        (d / "u3.csv").write_text("site,cost\nA,10 kg\nB,20\nC,nan\nD,inf\nE,1_000\nF,\nG,7\n")
        (d / "u4.csv").write_text("site,cost\nA,10\nB,20\nC,3\nD,4\nE,5\nF,6\nG,7\n")
        code, out = run("u3.csv", "u4.csv", *key, cwd=d)
        assert "cells with a unit are counted as unreadable" in out and "in both 2, only old 0" in out, out
        assert "blank or unreadable in old: 5 (1 empty, 4 not a number such as '10 kg', '1_000', 'inf', 'nan'" in out, out
        assert "the other table has numbers for 5 of these cases, adding to 28" in out and "total: old 27, new 27" in out, out

        # Keys that are numbers written differently do not match as text. The output says how many would,
        # and --number-keys matches them.
        (d / "k1.csv").write_text("ward,bed,nights\n1,7,3\n2,8,4\n10,9,5\n")
        (d / "k2.csv").write_text("ward,bed,nights\n1.0,07,3\n02,8.00,6\n11,9,5\n")
        ward = ("--key", "ward", "--key", "bed", "--value", "nights")
        code, out = run("k1.csv", "k2.csv", *ward, cwd=d)
        assert "in both 0, only old 3, only new 3" in out and "hint: 2 cases found on one side only would find a partner with --number-keys" in out, out
        assert "no case is in both tables" in out, out
        code, out = run("k1.csv", "k2.csv", *ward, "--number-keys", cwd=d)
        assert "in both 2, only old 1, only new 1" in out and "matched only after reading numbers in the keys by value: 2" in out, out
        assert "cases in both       +2" in out, out
        code, out = run("n1.csv", "n2.csv", "--key", "stop", "--value", "riders", cwd=d)
        assert "hint: 2 cases found on one side only would find a partner with --fold-keys" in out, out

        # Spaces round header names, a byte order mark, UTF-16 and Windows-1252 files are read.
        (d / "bom.csv").write_bytes("\ufeff site , cost \nCaf\u00e9,1\nB,2\n".encode("utf-8"))
        (d / "wide.csv").write_text("site,cost\nCaf\u00e9,1\nB,2\n", encoding="utf-16")
        (d / "win.csv").write_bytes("site,cost\nCaf\u00e9,1\nB,2\n".encode("cp1252"))
        for other in ("wide.csv", "win.csv"):
            code, out = run("bom.csv", other, *key, cwd=d)
            assert code == 0 and "in both 2, only old 0, only new 0" in out, out
        assert "read as cp1252 because it is not UTF-8" in out, out

        # Large totals are printed in full, minus zero as zero, and rounding in the last digits is named.
        (d / "big1.csv").write_text("site,cost\nA,123456789.25\nB,0.1\nC,-0.0\n")
        (d / "big2.csv").write_text("site,cost\nA,123456790.25\nB,0.10000000000000002\nC,0\n")
        code, out = run("big1.csv", "big2.csv", *key, cwd=d)
        assert code == 1 and "total: old 123,456,789.35, new 123,456,790.35, gap (new - old) +1" in out and "-0" not in out, out
        assert "1 equal within 0, 2 changed" in out and "1 of them are smaller than a billionth of the value" in out, out
        code, out = run("big1.csv", "big2.csv", *key, "--rtol", "1e-9", cwd=d)
        assert "2 equal within 0 or 1e-09 of the value, 1 changed" in out, out

        # A missing column in a table with very many columns gives a short message with the close names.
        (d / "many.csv").write_text(",".join(["site", *(f"c{i}" for i in range(500)), "costs"]) + "\n" + ",".join(["A"] + ["1"] * 501) + "\n")
        code, out = run("many.csv", "many.csv", *key, cwd=d)
        assert code == 2 and "close names: ['costs'" in out and "and 472 more" in out and len(out) < 600, out

        # The last lines keep apart what was checked from what the tables cannot show.
        code, out = run("old.csv", "new.csv", "--key", "site", "--value", "cost", "--value-b", "cost_total", cwd=d)
        assert "checked here: every row of both files was read, no key repeats, and the three parts add up to the gap." in out, out
        assert "not checked, and not in the tables: whether 'cost' and 'cost_total' hold the same quantity in the same unit" in out, out
    print("gap.py: all checks passed")


if __name__ == "__main__":
    main()
