#!/usr/bin/env python3
"""Check that the repository is in order. Run from anywhere: python3 tools/check_repo.py

For every skill:
- SKILL.md starts with frontmatter that has `name` and `description` and nothing else, and the name is
  the folder name;
- SKILL.md has no long dash, and a note is printed when it is longer than about 200 lines (a default, since
  the file is read whole each time; not a fault);
- every file under references/, templates/ and scripts/ is named in SKILL.md (test files excepted), and
  every such path named in SKILL.md exists, so nothing is orphaned and nothing points nowhere;
- every scripts/test_*.py passes.
For the repository: scripts that exist in two skills are byte-identical copies, and README.md and
docs/skills.md name every skill.

Status 0 when everything holds, 1 otherwise. It checks form only. Whether a skill helps is a question for
tools/run_eval.py and for use.
"""
from __future__ import annotations

import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SKILLS = REPO / "skills"


def main() -> int:
    bad: list[str] = []
    notes: list[str] = []
    copies: dict[str, list[Path]] = defaultdict(list)
    names = sorted(p.name for p in SKILLS.iterdir() if p.is_dir())
    tests = 0
    for name in names:
        d = SKILLS / name
        text = (d / "SKILL.md").read_text(encoding="utf-8")
        m = re.match(r"---\n(.*?)\n---\n", text, re.S)
        keys = re.findall(r"^([A-Za-z_-]+):", m.group(1), re.M) if m else []
        if sorted(keys) != ["description", "name"]:
            bad.append(f"{name}: frontmatter should hold name and description only, found {keys}")
        elif re.search(r"^name:\s*(.+)$", m.group(1), re.M).group(1).strip() != name:
            bad.append(f"{name}: the name in the frontmatter is not the folder name")
        if text.count("\n") > 220:
            notes.append(f"{name}: SKILL.md has {text.count(chr(10))} lines; could a part move to references/?")
        for f in d.rglob("*.md"):
            if "evals" not in f.parts and "\u2014" in f.read_text(encoding="utf-8"):
                bad.append(f"{f.relative_to(REPO)}: long dash")
        for folder in ("references", "templates", "scripts"):
            for f in sorted((d / folder).glob("*")) if (d / folder).is_dir() else []:
                if f.name.startswith("test_") or f.name == "__pycache__":
                    continue
                if f"{folder}/{f.name}" not in text:
                    bad.append(f"{name}: {folder}/{f.name} is not named in SKILL.md")
                if folder == "scripts":
                    copies[f.name].append(f)
        for folder, fname in set(re.findall(r"\b(references|templates|scripts)/([\w.-]+\.\w+)", text)):
            if not (d / folder / fname).exists():
                bad.append(f"{name}: SKILL.md names {folder}/{fname}, which does not exist")
        for t in sorted((d / "scripts").glob("test_*.py")) if (d / "scripts").is_dir() else []:
            r = subprocess.run([sys.executable, str(t)], capture_output=True, text=True)
            tests += 1
            if r.returncode != 0 or "all checks passed" not in r.stdout and "skipped" not in r.stdout:
                bad.append(f"{t.relative_to(REPO)}: failed\n{(r.stdout + r.stderr)[-600:]}")
    for fname, files in copies.items():
        if len(files) > 1 and len({f.read_bytes() for f in files}) > 1:
            bad.append(f"{fname}: the copies differ: " + ", ".join(str(f.relative_to(REPO)) for f in files))
    for doc in ("README.md", "docs/skills.md"):
        if (REPO / doc).exists():
            body = (REPO / doc).read_text(encoding="utf-8")
            missing = [n for n in names if f"`{n}`" not in body]
            if missing:
                bad.append(f"{doc}: does not name {missing}")
    for line in notes:
        print("note    " + line)
    for line in bad:
        print("NOT OK  " + line)
    print(f"{len(names)} skills, {tests} test files run, {len(bad)} problems")
    return int(bool(bad))


if __name__ == "__main__":
    raise SystemExit(main())
