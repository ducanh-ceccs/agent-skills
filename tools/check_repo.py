#!/usr/bin/env python3
"""Check that the repository is in order. Run from anywhere: python3 tools/check_repo.py [skill ...]

Each skill folder is copied alone into an empty directory and checked there, from another working folder, because the
repository says that a skill can be installed by itself:
- SKILL.md starts with frontmatter that has `name` and `description` and nothing else, the name is the folder name, and
  the description has at most 300 characters (both tools cut the list of skills; what stands after that is lost);
- README.md is there;
- every path under references/, templates/, scripts/, assets/ and examples/ that SKILL.md or README.md names exists, and
  every file there is named in one of the Markdown files of the skill, so nothing points nowhere and nothing is orphaned;
- no file names another skill's folder as a path it needs;
- every test_*.py passes in the copy.
For the repository: scripts that exist in two skills are byte-identical,
companions.json, the skills and marketplace.json agree on the parts made by others, README.md names every skill, no long dashes, the
tests of tools/ pass, and a note says which sections of a long SKILL.md are lost when a session is summarized.

Status 0 when everything holds, 1 otherwise, 2 for a skill that is not there. It checks form only. Whether a skill helps is a question for tools/run_eval.py
and for use.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SKILLS = REPO / "skills"
PARTS = ("references", "templates", "scripts", "assets", "examples")
PATH = re.compile(r"(?<![\w/.-])((?:%s)/[\w./-]*[\w/])" % "|".join(PARTS))
SKIP = shutil.ignore_patterns("__pycache__", "*.pyc", "runs", "eval_runs")
LIMIT = 300
KEPT = 20000          # 5,000 tokens, https://code.claude.com/docs/en/skills


def run_test(job: tuple[str, Path, Path]) -> str:
    name, test, cwd = job
    try:
        # with an empty home folder, as on a machine where nothing has been set up yet
        r = subprocess.run([sys.executable, "-B", str(test)], capture_output=True, text=True, cwd=cwd, timeout=300, env={**os.environ, "HOME": str(cwd)})
    except subprocess.TimeoutExpired:
        return f"{name}: {test.name}: no end after 300 seconds"
    if r.returncode or not re.search("all checks passed|skipped", r.stdout):
        return f"{name}: {test.name} failed in a folder of its own\n{(r.stdout + r.stderr)[-600:]}"
    return ""


def look(name: str, d: Path, names: list[str]) -> tuple[list[str], list[str]]:
    bad: list[str] = []
    notes: list[str] = []
    text = (d / "SKILL.md").read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    fields = dict(re.findall(r"^([A-Za-z_-]+):\s*(.*)$", m.group(1), re.M)) if m else {}
    if sorted(fields) != ["description", "name"]:
        bad.append(f"{name}: frontmatter should hold name and description only, found {sorted(fields)}")
    elif fields["name"] != name:
        bad.append(f"{name}: the name in the frontmatter is not the folder name")
    elif len(fields["description"]) > LIMIT:
        bad.append(f"{name}: the description has {len(fields['description'])} characters, more than {LIMIT}")
    if ": " in fields.get("description", "") and fields["description"][:1] not in "\"'":
        bad.append(f"{name}: the description holds a colon and a space, which strict YAML readers refuse")
    if len(text) > KEPT:
        cut = [h for h in re.findall(r"(?m)^## (.+)", text) if text.index(f"## {h}") + len(h) > KEPT]
        notes.append(f"{name}: after a context summary Claude Code keeps about the first {KEPT} of {len(text)} characters. Lost would be: {'; '.join(cut) or 'the end of the last section'}")
    readme = d / "README.md"
    if not readme.exists():
        bad.append(f"{name}: no README.md")
    front = text + (readme.read_text(encoding="utf-8") if readme.exists() else "")
    for p in sorted(set(PATH.findall(front))):
        if not (d / p).exists() and not re.search(re.escape(p) + r"[\w-]*[<{*]", front):
            bad.append(f"{name}: SKILL.md or README.md names {p}, which does not exist")
    prose = "\n".join(f.read_text(encoding="utf-8", errors="ignore") for f in d.rglob("*") if f.suffix in (".md", ".py", ".sh") and "evals" not in f.parts)
    for f in sorted(d.rglob("*")):
        rel = f.relative_to(d)
        if f.is_dir() or rel.parts[0] not in PARTS or f.name.startswith("test_"):
            continue
        if f.name not in prose and not (len(rel.parts) > 2 and f"{rel.parent.name}/" in prose):
            bad.append(f"{name}: {rel} is named nowhere")
        if rel.parts[0] == "scripts" and f.name not in text:
            bad.append(f"{name}: {rel} is not named in SKILL.md")
    for f in sorted(d.rglob("*")):
        if f.suffix in (".md", ".py", ".sh") and "evals" not in f.parts and "\u2014" in f.read_text(encoding="utf-8"):
            bad.append(f"{name}: {f.relative_to(d)}: long dash")
    for other in names:
        if other != name and re.search(rf"(?:\.\./|skills/){other}/(?:scripts|references|templates|assets)/", text):
            bad.append(f"{name}: SKILL.md needs a file of {other}, so it cannot be installed alone")
    return bad, notes


def outside() -> list[str]:
    """Do companions.json, the skills and the marketplace file say the same about what comes from others?"""
    d, out = json.loads((REPO / "companions.json").read_text(encoding="utf-8")), []
    ours = {p.parent.name for p in (REPO / "skills").glob("*/SKILL.md")}
    text = {n: "\n".join(f.read_text(encoding="utf-8") for f in [REPO / "skills" / n / "SKILL.md", *(REPO / "skills" / n / "references").glob("*.md")]) for n in ours}
    calls = {**{n: u for s in d["skills"] for n, u in s["take"].items()}, **{c["name"]: c["for"] for c in d["programs"]}}
    for name, users in calls.items():
        for u in users:
            if u not in ours:
                out.append(f"companions.json: {name} is for {u}, which is no skill here")
            elif not re.search(rf"(?<![\w-]){re.escape(name)}(?![\w-])", text[u]):
                out.append(f"companions.json says that {u} calls {name}, and neither its SKILL.md nor its references name it")
    for n in ours:
        for said in re.findall(r"\bskills? `([a-z0-9-]+)`", text[n]):
            if said not in ours and said not in calls:
                out.append(f"{n} names the skill {said}, which is not in companions.json")
    shop = {p["name"]: p for p in json.loads((REPO / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))["plugins"]}
    for s in d["skills"]:
        if s["plugin"].startswith("companions-"):
            p = shop.get(s["plugin"])
            if not p or p["source"].get("sha") != s["commit"] or sorted(p["skills"]) != sorted(f"./{n}" for n in s["take"]):
                out.append(f"marketplace.json and companions.json differ on {s['plugin']}")
    return out


def main() -> int:
    names = sorted(p.name for p in SKILLS.iterdir() if (p / "SKILL.md").exists())
    unknown = [n for n in sys.argv[1:] if n not in names]
    if unknown:
        print(f"no such skill: {', '.join(unknown)}", file=sys.stderr)
        return 2
    chosen = sys.argv[1:] or names
    bad: list[str] = []
    notes: list[str] = []
    with tempfile.TemporaryDirectory() as tmp:
        jobs = []
        for name in chosen:
            alone = Path(tmp) / f"only-{name}" / name
            shutil.copytree(SKILLS / name, alone, ignore=SKIP)
            elsewhere = Path(tmp) / f"cwd-{name}"
            elsewhere.mkdir()
            b, n = look(name, alone, names)
            bad += b
            notes += n
            jobs += [(name, t, elsewhere) for t in sorted(alone.rglob("test_*.py"))]
        if chosen == names:
            jobs.append(("tools", REPO / "tools" / "test_tools.py", Path(tmp)))
        with ThreadPoolExecutor(6) as pool:
            bad += [r for r in pool.map(run_test, jobs) if r]
    copies: dict[str, list[Path]] = defaultdict(list)
    for f in SKILLS.glob("*/scripts/*.py"):
        copies[f.name].append(f)
    for fname, files in sorted(copies.items()):
        if len({f.read_bytes() for f in files}) > 1:
            bad.append(f"{fname}: the copies differ: " + ", ".join(str(f.relative_to(REPO)) for f in files))
    bad += outside()
    front = (REPO / "README.md").read_text(encoding="utf-8")
    bad += [f"{f.relative_to(REPO)}: long dash" for f in [REPO / "README.md", *sorted((REPO / "docs").glob("*.md"))] if "\u2014" in f.read_text(encoding="utf-8")]
    missing = [n for n in names if f"skills/{n}" not in front]
    if missing:
        bad.append(f"README.md: does not link to {missing}")
    for line in notes:
        print("note    " + line)
    for line in bad:
        print("NOT OK  " + line)
    print(f"{len(chosen)} skills, each copied alone; {len(jobs)} test files run there; {len(bad)} problems")
    return int(bool(bad))


if __name__ == "__main__":
    raise SystemExit(main())
