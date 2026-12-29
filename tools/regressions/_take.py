"""Shared by the files beside it: where the repository is, and a block of code taken out of its text as it stands today.

Each of these files is one fault that gave a wrong answer without a sign, found on 29 December 2026 in a program or in a block that a
session is meant to copy. It passes as long as the fault is gone. `python3 tools/regressions/<name>.py` runs one of them;
REPO_TO_TRY=/path/to/a/copy tries another copy, for instance an old one in which it should fail.
"""
import os
import re
import shutil  # noqa: F401
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = Path(os.environ.get("REPO_TO_TRY") or HERE.parent.parent).resolve()
SKILLS = REPO / "skills"
PY = sys.executable
TEMP = tempfile.TemporaryDirectory()

for name in ("pandas", "matplotlib", "pymupdf", "pptx", "hypothesis"):
    try:
        __import__(name)
    except ImportError:
        raise SystemExit(print(f"skipped, {name} is missing") or 0)


def block(file, marker):
    """The first fenced block of a Markdown file that holds `marker`, without its indentation."""
    text = (SKILLS / file).read_text(encoding="utf-8")
    for m in re.finditer(r"(?ms)^([ \t]*)```\w*\n(.*?)^\1```", text):
        if marker in m[2]:
            return re.sub(rf"(?m)^{m[1]}", "", m[2])
    raise SystemExit(f"FAIL  no block with {marker!r} in {file}; was it moved?")


def folder():
    return Path(tempfile.mkdtemp(dir=TEMP.name))


def run(cmd, cwd, **more):
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", **more.pop("env", {})}
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, env=env, stdin=subprocess.DEVNULL, timeout=240, **more)
    return r.returncode, r.stdout, r.stderr


def verdict(ok, right, got):
    print(("PASS  " if ok else "FAIL  ") + right + ("" if ok else "\n      got: " + " | ".join(str(got).strip().splitlines())[:600]))
    raise SystemExit(0 if ok else 1)
