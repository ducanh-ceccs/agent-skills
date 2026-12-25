#!/usr/bin/env python3
"""Checks of apply_edits.py on an invented note. Run: python3 test_apply_edits.py"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

TOOL = Path(__file__).with_name("apply_edits.py")
TEXT = """# Clinic waiting times

Median wait fell from 42 to 35 minutes.
The 35 minutes include triage.
Staff were not surveyed.
"""


def run(*args, cwd):
    r = subprocess.run([sys.executable, str(TOOL), *map(str, args)], cwd=cwd, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        f = d / "note.md"

        # One edit that matches nothing stops the whole list, and the file stays as it was.
        f.write_text(TEXT)
        (d / "e.json").write_text(json.dumps([{"old": "from 42 to", "new": "from 44 to"}, {"old": "Staff was not", "new": "Staff were"}]))
        code, out = run(f, "e.json", cwd=d)
        assert code == 1 and "found 0 times, expected 1" in out and "nothing written" in out, out
        assert f.read_text() == TEXT and not (d / "note.md.before-edits").exists()

        # Text that occurs twice is refused unless the count says so.
        (d / "e.json").write_text(json.dumps([{"old": "35 minutes", "new": "36 minutes"}]))
        code, out = run(f, "e.json", cwd=d)
        assert code == 1 and "found 2 times, expected 1 (lines 3, 4)" in out, out
        (d / "e.json").write_text(json.dumps([{"old": "35 minutes", "new": "36 minutes", "count": 2}]))
        code, out = run(f, "e.json", "--dry-run", cwd=d)
        assert code == 0 and "2 places would change" in out and f.read_text() == TEXT, out

        # Block format, several lines, applied; the earlier version is kept.
        (d / "e.txt").write_text("<<<<\nMedian wait fell from 42 to 35 minutes.\nThe 35 minutes include triage.\n====\nMedian wait fell from 42 to 35 minutes, triage included.\n>>>>\n\n<<<<\nStaff were not surveyed.\n====\nStaff were surveyed in May.\n>>>>\n")
        code, out = run(f, "e.txt", cwd=d)
        assert code == 0 and "2 places changed" in out, out
        assert f.read_text() == "# Clinic waiting times\n\nMedian wait fell from 42 to 35 minutes, triage included.\nStaff were surveyed in May.\n"
        assert (d / "note.md.before-edits").read_text() == TEXT

        # Two edits on the same place, a hint about spacing, and the short form.
        f.write_text(TEXT)
        (d / "e.json").write_text(json.dumps([{"old": "42 to 35", "new": "44 to 35"}, {"old": "to 35 minutes.", "new": "to 36 minutes."}]))
        code, out = run(f, "e.json", cwd=d)
        assert code == 1 and "touch the same place" in out and f.read_text() == TEXT, out
        code, out = run(f, "--old", "fell from  42 to", "--new", "x", cwd=d)
        assert code == 1 and "other spacing" in out, out
        code, out = run(f, "--old", "not surveyed", "--new", "surveyed", "--no-backup", cwd=d)
        assert code == 0 and "Staff were surveyed." in f.read_text(), out
        code, out = run(d / "missing.md", "--old", "a", "--new", "b", cwd=d)
        assert code == 2, out
    print("apply_edits.py: all checks passed")


if __name__ == "__main__":
    main()
