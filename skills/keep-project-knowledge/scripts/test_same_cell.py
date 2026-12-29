#!/usr/bin/env python3
"""Checks of same_cell.py on small notes. Run: python3 test_same_cell.py"""
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).parent
TABLE = "| Depot | Buses | Riders |\n|---|---:|---|\n| Harbour | 4 | 1,240 |\n| **Mill Lane** | {} | 0.50 % |\n"


def run(folder):
    r = subprocess.run([sys.executable, str(HERE / "same_cell.py"), str(folder)], capture_output=True, text=True)
    return r.returncode, r.stdout


def test_two_values(tmp_path):
    (tmp_path / "fleet.md").write_text(TABLE.format(5))
    (tmp_path / "survey.md").write_text("Text.\n\n" + TABLE.format("~3").replace("1,240", "1240").replace("0.50", "0,5"))
    code, out = run(tmp_path)
    assert code == 1 and "mill lane / buses:" in out and "survey.md:6" in out and "harbour" not in out and "riders" not in out and "1 of those with different" in out, out


def test_shares(tmp_path):
    (tmp_path / "a.md").write_text("| Depot | full |\n|---|---|\n| Harbour | 46 % |\n| Mill | 46 % |\n| Lane | 40 % |\n")
    (tmp_path / "b.md").write_text("| Depot | full |\n|---|---|\n| Harbour | 0.46 |\n| Mill | 46 |\n| Lane | 0.46 |\n")
    code, out = run(tmp_path)
    assert code == 1 and "lane / full" in out and "harbour" not in out and "mill" not in out, out


def test_what_is_no_clash(tmp_path):
    (tmp_path / "archive").mkdir()
    (tmp_path / "fleet.md").write_text(TABLE.format(5) + "\n" + TABLE.format(5))
    (tmp_path / "archive" / "plan.md").write_text(TABLE.format(9))
    (tmp_path / "years.md").write_text("| Year | Buses |\n|---|---|\n| 2030 | 4 |\n")
    (tmp_path / "years2.md").write_text("| Year | Buses |\n|---|---|\n| 2030 | 5 |\n```\n| Depot | Buses |\n|---|---|\n| Harbour | 8 |\n```\n")
    assert run(tmp_path)[0] == 2                              # no cell stands in two files, so nothing was compared
    (tmp_path / "copy.md").write_text(TABLE.format(5))
    assert run(tmp_path)[0] == 0


if __name__ == "__main__":
    for test in (test_two_values, test_shares, test_what_is_no_clash):
        with tempfile.TemporaryDirectory() as tmp:
            test(Path(tmp))
    print("same_cell.py: all checks passed")
