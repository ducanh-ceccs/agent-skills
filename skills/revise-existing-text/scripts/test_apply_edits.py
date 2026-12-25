#!/usr/bin/env python3
"""Checks of apply_edits.py on an invented note. Run: python3 test_apply_edits.py"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

try:
    import resource
except ImportError:     # Windows
    resource = None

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

        # A block file is read strictly. A line of ==== in the text itself (a heading underlined in Markdown)
        # once cut the old text short and put the rest into the file; a mistyped block was once dropped in silence.
        f.write_text("Visits\n====\n\nThe bus runs at 7.\nIt stops at 9.\n")
        (d / "h.txt").write_text("<<<<\nVisits\n====\n\nThe bus runs at 7.\n====\nRides\n====\n\nThe bus runs at 8.\n>>>>\n")
        code, out = run(f, "h.txt", "--no-backup", cwd=d)
        assert code == 2 and "a second ==== inside the block" in out and f.read_text().startswith("Visits\n====\n"), out
        (d / "m.txt").write_text("<<<<\nruns at 7\n====\nruns at 8\n>>>>\n\n<<<\nstops at 9\n====\nstops at 10\n>>>>\n")
        code, out = run(f, "m.txt", "--no-backup", cwd=d)
        assert code == 2 and "outside a block" in out and "runs at 7" in f.read_text(), out
        (d / "u.txt").write_text("<<<<\nruns at 7\n====\nruns at 8\n")
        code, out = run(f, "u.txt", "--no-backup", cwd=d)
        assert code == 2 and "not closed" in out, out

        # Edits that cannot be right are refused or stop with status 2, never applied as nothing.
        (d / "e.json").write_text(json.dumps([{"old": "absent", "new": "x", "count": 0}]))
        code, out = run(f, "e.json", cwd=d)
        assert code == 1 and "the expected count is 0" in out, out
        (d / "e.json").write_text(json.dumps([{"old": 7, "new": "x"}]))
        code, out = run(f, "e.json", cwd=d)
        assert code == 2 and "both as text" in out and "Traceback" not in out, out

        # A file with Windows line ends keeps them, also in the new text.
        f.write_bytes(b"one\r\ntwo\r\nthree\r\n")
        (d / "w.txt").write_text("<<<<\none\ntwo\n====\nONE\nand\nTWO\n>>>>\n")
        code, out = run(f, "w.txt", "--no-backup", cwd=d)
        assert code == 0 and "Windows line ends" in out and f.read_bytes() == b"ONE\r\nand\r\nTWO\r\nthree\r\n", out

        # Why a text was not found: the same letters in another Unicode form, or other quote and dash signs.
        f.write_text("Caf\u00e9 \u201copen\u201d \u2013 daily\n", encoding="utf-8")
        code, out = run(f, "--old", "Cafe\u0301", "--new", "x", cwd=d)
        assert code == 1 and "another Unicode form" in out, out
        code, out = run(f, "--old", '"open" - daily', "--new", "x", cwd=d)
        assert code == 1 and "other quote, dash or space signs" in out, out
        code, out = run(f, "--old", "caf\u00e9", "--new", "x", cwd=d)
        assert code == 1 and "other capital letters" in out, out

        # A second run does not write over the copy of the first: both earlier versions stay.
        f.write_text("v1\n")
        for name in ("note.md.before-edits", "note.md.before-edits.2"):
            (d / name).unlink(missing_ok=True)
        run(f, "--old", "v1", "--new", "v2", cwd=d)
        code, out = run(f, "--old", "v2", "--new", "v3", cwd=d)
        assert code == 0 and "1 place changed" in out and "Whether the new text is right was not checked" in out, out
        assert (d / "note.md.before-edits").read_text() == "v1\n" and (d / "note.md.before-edits.2").read_text() == "v2\n", out

        # Files that are not UTF-8 or cannot be written give status 2 and a message, not a traceback.
        f.write_bytes(b"caf\xe9\n")
        code, out = run(f, "--old", "caf", "--new", "x", cwd=d)
        assert code == 2 and "not UTF-8" in out and f.read_bytes() == b"caf\xe9\n", out

        # When writing fails half way (here a limit on the size of files, as with a full disk) the file is as it was, and nothing is left beside it.
        if resource:
            big = d / "big.md"
            big.write_text("start\n" + "x" * 99 * 1024)
            for flags in ((), ("--no-backup",)):
                r = subprocess.run([sys.executable, str(TOOL), str(big), "--old", "start", "--new", "begin", *flags], capture_output=True, text=True,
                                   preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_FSIZE, (50 * 1024, 50 * 1024)))
                assert r.returncode == 2 and "was not changed" in r.stderr and big.stat().st_size == 99 * 1024 + 6, (r.stdout, r.stderr, big.stat().st_size)
                assert [x.name for x in d.glob("*big.md*")] == ["big.md"], list(d.glob("*big.md*"))
            # A link stays a link, and the file it points to is changed and keeps its permissions. Folders with spaces and accents work.
            place = d / "b\u1ea3n nh\u00e1p 2"
            place.mkdir()
            (place / "real.md").write_text("v1\n")
            (place / "real.md").chmod(0o640)
            (place / "link.md").symlink_to("real.md")
            code, out = run(place / "link.md", "--old", "v1", "--new", "v2", cwd=d)
            assert code == 0 and (place / "link.md").is_symlink() and (place / "real.md").read_text() == "v2\n" and (place / "real.md").stat().st_mode & 0o777 == 0o640, out
        # A byte order mark, a missing line end at the close, and an edit at the very first letter leave the rest untouched.
        f.write_bytes(b"\xef\xbb\xbfone\r\ntwo")
        code, out = run(f, "--old", "one", "--new", "1", "--no-backup", cwd=d)
        assert code == 0 and f.read_bytes() == b"\xef\xbb\xbf1\r\ntwo", out
    print("apply_edits.py: all checks passed")


if __name__ == "__main__":
    main()
