#!/usr/bin/env python3
"""Checks of stamp.py on invented files. Run: python3 test_stamp.py"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

STAMP = Path(__file__).with_name("stamp.py")


def run(*args, cwd):
    r = subprocess.run([sys.executable, str(STAMP), *args], cwd=cwd, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        for name, text in [("a.csv", "x\n1\n"), ("b.csv", "x\n2\n"), ("run.csv", "y\n1\n"), ("run.png", "picture"), ("make.py", "print(1)\n")]:
            (d / name).write_text(text)

        # Two results that share a name keep their own inputs.
        assert run("write", "run.csv", "--input", "a.csv", cwd=d)[0] == 0
        assert run("write", "run.png", "--input", "b.csv", cwd=d)[0] == 0
        record = json.loads((d / "run.provenance.json").read_text())
        assert [o["path"] for o in record["stamp"]["outputs"]] == ["run.png"]
        assert [i["path"] for i in record["earlier"][0]["inputs"]] == ["a.csv"]
        code, out = run("uses", "a.csv", cwd=d)
        assert "run.csv" in out, out
        code, out = run("uses", "b.csv", cwd=d)
        assert "run.png" in out and "run.csv" not in out, out

        # Nothing changed: a stamp without a script gives a note and status 0.
        code, out = run("check", "run.png", cwd=d)
        assert code == 0 and "note: no script recorded" in out, (code, out)

        # A changed input of the earlier result is reported, with status 1.
        (d / "a.csv").write_text("x\n9\n")
        code, out = run("check", "run.png", cwd=d)
        assert code == 1 and "input has changed: a.csv" in out, (code, out)
        (d / "a.csv").write_text("x\n1\n")

        # Stamping one result again replaces its own stamp and keeps the other.
        assert run("write", "run.csv", "--input", "b.csv", "--script", "make.py", cwd=d)[0] == 0
        record = json.loads((d / "run.provenance.json").read_text())
        assert [o["path"] for o in record["stamp"]["outputs"]] == ["run.csv"]
        assert [o["path"] for b in record["earlier"] for o in b["outputs"]] == ["run.png"]
        assert "run.csv" not in run("uses", "a.csv", cwd=d)[1]

        # A result that is gone, a secret in the command, a folder given as input.
        assert run("write", "run.csv", "--input", "a.csv", "--command", "make --api-key abc123 --token=xyz", cwd=d)[0] == 0
        text = (d / "run.provenance.json").read_text()
        assert "abc123" not in text and "xyz" not in text
        (d / "run.png").unlink()
        code, out = run("check", ".", cwd=d)
        assert code == 1 and "result is gone: run.png" in out, (code, out)
        code, out = run("write", "run.csv", "--input", ".", cwd=d)
        assert code != 0 and "not files" in out, (code, out)

        # A sidecar written by the first version of this script is still read.
        old = {"stamp": {"outputs": [{"path": "run.csv", "size": 4, "sha256": None, "mtime": 0}], "inputs": [],
                         "stamped_earlier": [{"path": "old.png", "size": 1, "sha256": None, "mtime": 0}]}}
        (d / "run.provenance.json").write_text(json.dumps(old))
        code, out = run("check", "run.csv", cwd=d)
        assert "stamp again" in out and "result is gone: old.png" in out, out
    print("stamp.py: all checks passed")


if __name__ == "__main__":
    main()
