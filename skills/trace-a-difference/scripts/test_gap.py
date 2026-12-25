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
    print("gap.py: all checks passed")


if __name__ == "__main__":
    main()
