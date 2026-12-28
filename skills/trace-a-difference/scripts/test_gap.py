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


def without_options() -> None:
    """Two files and nothing else: the key is found, every column is compared, wide tables are taken apart by cell."""
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        rows = [(s, y) for s in ("north", "south", "east") for y in (2023, 2024, 2025, 2026)]
        head = "site,year,visits,cost,open,kind\n"
        (d / "a.csv").write_text(head + "".join(f"{s},{y},{100 + i},{10.5 * (i + 1)},1,{'x' if i % 2 else 'y'}\n" for i, (s, y) in enumerate(rows)))
        # In b: cost 20 % up everywhere, one visit count lost and written as 0, one label changed, one new case.
        (d / "b.csv").write_text(head + "".join(f"{s},{y},{0 if i == 5 else 100 + i},{12.6 * (i + 1):.4f},1,{'z' if i == 3 else 'x' if i % 2 else 'y'}\n"
                                                for i, (s, y) in enumerate(rows)) + "west,2026,7,1,1,x\n")
        code, out = run("a.csv", "b.csv", cwd=d)
        assert code == 1 and "key, found by trying: site, year" in out, out
        assert "in both 12, only old 0, only new 1" in out and "only in new: west / 2026" in out, out
        assert "+20.0 %" in out and "look: visits: 1 cases are exactly 0 on one side" in out and "south / 2024" in out, out
        assert "text differs in kind: 1 cases, for example north / 2026: 'x' -> 'z'" in out and "unchanged in all shared cases: open" in out, out
        assert "next: gap.py a.csv b.csv --key site --key year --value cost" in out, out
        # The command it proposes runs, and says that one factor stands behind the change.
        code, out = run("a.csv", "b.csv", "--key", "site", "--key", "year", "--value", "cost", cwd=d)
        assert "new / old: middle value 1.2, half of the cases between 1.2 and 1.2" in out, out
        code, out = run("a.csv", "a.csv", cwd=d)
        assert code == 0 and "agree in every shared column" in out, out

        # Months as columns: a case is a row and a column, without being told.
        months = [f"month_{m}" for m in range(1, 13)]
        table = lambda f, sites: "line," + ",".join(months) + "\n" + "".join(f"L{s}," + ",".join(str(f(s, m)) for m in range(1, 13)) + "\n" for s in sites)
        (d / "w1.csv").write_text(table(lambda s, m: 1000 * s + 10 * m, (1, 2, 3)))
        (d / "w2.csv").write_text(table(lambda s, m: 0 if (s, m) == (3, 10) else 0.8 * (1000 * s + 10 * m), (1, 2, 3, 4)))
        code, out = run("w1.csv", "w2.csv", cwd=d)
        assert code == 1 and "read as a wide table: 12 columns" in out and "in both 36, only old 0, only new 12" in out, out
        assert "1 in new, 0 in old), adding to -3,100: L3 / month_10" in out and "middle value 0.8" in out and "by line" in out, out
        # Forced the other way, each month is a column of its own.
        code, out = run("w1.csv", "w2.csv", "--long", cwd=d)
        assert "columns with numbers that differ in the 3 shared cases" in out, out
        # Sites as columns have no pattern in their names, so it has to be said.
        (d / "s1.csv").write_text("day,Mill,Quay,Hill\n1,5,6,7\n2,5,6,8\n")
        (d / "s2.csv").write_text("day,Mill,Quay,Hill,Dock\n1,5,6,7,1\n2,5,9,8,1\n")
        code, out = run("s1.csv", "s2.csv", "--wide", cwd=d)
        assert "in both 6, only old 0, only new 2" in out and "2 / Quay" in out, out

        # Nothing names the rows: it stops and lists the columns.
        (d / "r.csv").write_text("kind,cost\nx,1.5\nx,2.5\nx,1.5\n")
        code, out = run("r.csv", "r.csv", cwd=d)
        assert code == 2 and "Say which with --key" in out and "kind, cost" in out, out


def nothing_passed_over() -> None:
    """Agreement is said only when it is so, two cases are not taken for one, and a table that cannot be read is no difference."""
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)

        def pair(a, b, *options):
            for name, text in (("a.csv", a), ("b.csv", b)):
                (d / name).write_bytes(text if isinstance(text, bytes) else text.encode("utf-8"))
            return run("a.csv", "b.csv", *options, cwd=d)
        key = ("--key", "site", "--value", "n")
        # A cell that is no number on either side has changed; a column is gone; a text column beside a wide table has changed.
        code, out = pair("site,mass\nA,12 kg\nB,3\nC,4\n", "site,mass\nA,15 kg\nB,3\nC,4\n")
        assert code == 1 and "A: '12 kg' -> '15 kg'" in out and "the two tables differ" in out, out
        code, out = pair("site,x,y\nA,1.5,2.5\nB,3.5,4.5\n", "site,x\nA,1.5\nB,3.5\n")
        assert code == 1 and "columns only in old: y" in out and "do not have the same columns" in out, out
        head = "site," + ",".join(f"m_{i}" for i in range(6)) + ",state\n"
        code, out = pair(head + "A,1,2,3,4,5,6,open\n", head + "A,1,2,3,4,5,6,shut\n")
        assert code == 1 and "not the same in both tables: state" in out, out
        # How numbers were read is said without --value too, and the proposed command repeats the options.
        code, out = pair("site;n\nA;1.234\nB;3,5\n", "site;n\nA;1.234\nB;3,75\n", "--sep", ";")
        assert "decimal comma" in out and "point read as a thousands separator" in out and "--sep ';' --value n" in out, out
        # Shares have no total: by name, by percent sign or by values between 0 and 1. The cases come first, the sums last.
        rows = lambda f, head="site,n": head + "\n" + "".join(f"s{i},{f(i)}\n" for i in range(8))
        up = lambda i: 4 if i % 2 else -4
        for a, b, name in ((rows(lambda i: 60 + i, "site,occupancy_pct"), rows(lambda i: 60 + i + up(i), "site,occupancy_pct"), "occupancy_pct"),
                           (rows(lambda i: f"{60 + i} %"), rows(lambda i: f"{60 + i + up(i)} %"), "n"),
                           (rows(lambda i: 0.4 + i / 100), rows(lambda i: round(0.4 + (i + up(i)) / 100, 2)), "n"),
                           (rows(lambda i: 60 + i, "site,meanWait"), rows(lambda i: 60 + i + up(i), "site,meanWait"), "meanWait")):
            code, out = pair(a, b, "--key", "site", "--value", name)
            first, last = out.split("The sums, for the record")
            assert code == 1 and "have no total" in first and "total: old" not in first and "adding to" not in first and "s1 " in first, out
            assert "gap (new - old)" in last and "from -" in first, out
        for a, name in ((rows(lambda i: i % 2), "n"), (rows(lambda i: i + 0.5, "site,strategy"), "strategy"), (rows(lambda i: i + 0.5, "site,shares"), "shares")):
            code, out = pair(a, a, "--key", "site", "--value", name)
            assert code == 0 and "have no total" not in out, out
        code, out = pair(rows(lambda i: f"{i},{i}", "site,cost,error_rate"), rows(lambda i: f"{i + 1},{i + 1}", "site,cost,error_rate"))
        assert "so their sums mean nothing: error_rate" in out, out
        # Names in another script and long numbers are not run together.
        code, out = pair("site,n\n\u5317\u4eac,1\n", "site,n\n\u4e0a\u6d77,1\n", *key, "--fold-keys")
        assert "in both 0" in out, out
        code, out = pair("site,n\n12345678901234567,1\n", "site,n\n12345678901234568,1\n", *key, "--number-keys")
        assert "in both 0" in out, out
        code, out = pair("site,n\n12345678901234567,1\n", "site,n\n0012345678901234567.0,1\n", *key, "--number-keys")
        assert code == 0 and "in both 1" in out, out
        # Status 2 and a sentence: bytes of no known alphabet, numbers too large to add, a repeated key at the end of a long table.
        for a, b, options in ((b"site,n\nA\x81\x8d,1\n", "site,n\nA,1\n", ()), ("site,n\nA,1e308\nB,1e308\n", "site,n\nA,1e308\nB,1.1e308\n", key),
                              ("site,n\n" + "".join(f"k{i},1\n" for i in range(100_000)) + "k99999,2\n", "site,n\nA,1\n", ("--key", "site"))):
            code, out = pair(a, b, *options)
            assert code == 2 and "Traceback" not in out, out[-400:]
        # A separator that only the header has at its end is no reason to refuse, with or without --value; old Mac line ends are read.
        for options in ((), key):
            code, out = pair("site,n,\nA,1\nB,2\n", b"site,n\rA,1\rB,3\r", *options)
            assert code == 1 and "+1" in out, out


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
    without_options()
    nothing_passed_over()
    with tempfile.TemporaryDirectory() as t:
        d = Path(t)
        # Whole numbers only, and one case twice: what was counted must not become the name of a case.
        (d / "o.csv").write_text("stop,year,riders\n1,2020,40\n2,2020,55\n2,2020,60\n3,2020,71\n")
        (d / "n.csv").write_text("stop,year,riders\n1,2020,41\n2,2020,56\n2,2020,61\n3,2020,72\n")
        code, out = run("o.csv", "n.csv", cwd=d)
        assert code == 2 and "no columns were found that name each row once" in out, out
        # Rounding in the last digits is named and does not pass for a change of substance.
        (d / "o.csv").write_text("stop,cost\nA,0.1\nB,2.5\nC,3.5\n")
        (d / "n.csv").write_text("stop,cost\nA,0.10000000000000002\nB,2.5000000000000004\nC,4.5\n")
        code, out = run("o.csv", "n.csv", cwd=d)
        assert "2 of the 3 changes are smaller than a billionth" in out, out
    print("gap.py: all checks passed")


if __name__ == "__main__":
    main()
