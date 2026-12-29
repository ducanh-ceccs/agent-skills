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
the texts, the READMEs and the marketplace file name the skills of others as skills-lock.json has them and the programs in the
version that docs/companions.md lists, README.md names every skill, no long dashes, the
tests of tools/ pass, and a note says which sections of a long SKILL.md are lost when a session is summarized.

Status 0 when everything holds, 1 otherwise, 2 for a skill that is not there. It checks form only. Whether a skill helps is a question for tools/run_eval.py
and for use.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import site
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
        r = subprocess.run([sys.executable, "-B", str(test)], capture_output=True, text=True, cwd=cwd, timeout=300, env={**os.environ, "HOME": str(cwd), "PYTHONUSERBASE": site.getuserbase()})
    except subprocess.TimeoutExpired:
        return f"{name}: {test.name}: no end after 300 seconds"
    if r.returncode or not re.search("all checks passed|^PASS|skipped", r.stdout):
        return f"{name}: {test.name} failed in a folder of its own\n{(r.stdout + r.stderr)[-600:]}"
    if "all checks passed" not in r.stdout and not r.stdout.startswith("PASS"):
        return f"SKIPPED {name}: {test.name} did not test anything: {r.stdout.strip()[-200:]}"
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
    if m and re.search(r"^description:\s*([>|].*)?$|^description:.*\n\s+\S", m.group(1), re.M):
        bad.append(f"{name}: the description has to stand on one line, or its length is not seen")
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
    says = {f: f.read_text(encoding="utf-8", errors="ignore") for f in d.rglob("*") if f.suffix in (".md", ".py", ".sh") and "evals" not in f.parts}
    for f in sorted(d.rglob("*")):
        rel = f.relative_to(d)
        if f.is_dir() or rel.parts[0] not in PARTS or f.name.startswith("test_"):
            continue
        prose = "\n".join(t for g, t in says.items() if g != f)      # a file that names itself is not named
        if f.name not in prose and not (len(rel.parts) > 2 and f"{rel.parent.name}/" in prose):
            bad.append(f"{name}: {rel} is named nowhere")
        if rel.parts[0] == "scripts" and f.name not in text:
            bad.append(f"{name}: {rel} is not named in SKILL.md")
    for f in sorted(d.rglob("*")):
        if f.suffix in (".md", ".py", ".sh") and "evals" not in f.parts and "\u2014" in f.read_text(encoding="utf-8"):
            bad.append(f"{name}: {f.relative_to(d)}: long dash")
    for other in names:
        if other != name and re.search(rf"(?:\.\./|skills/){other}/(?:scripts|references|templates|assets)/", "\n".join(says.values())):
            bad.append(f"{name}: it needs a file of {other}, so it cannot be installed alone")
    return bad, notes


def fetched(text: str) -> list[tuple[str, str]]:
    """Every program that a call in the text fetches by itself (uvx, npx, uv run, the dependency lines of a script), with the version it names."""
    calls = []
    for line in re.findall(r"\b(?:uvx|npx|uv run|uv tool run|pipx run)((?: +(?:-[\w-]+(?:=\S+)?|'[^'\n]*'|\"[^\"\n]*\"|[^\s`'\"|;&()]+))+)", text):
        words = [w.strip("'\"") for w in re.findall(r"'[^']*'|\"[^\"]*\"|\S+", line)]
        # options that take a value of their own go first; what is fetched is the first word that is none, and every --from and --with
        named = [words[i + 1] for i, w in enumerate(words[:-1]) if w in ("--from", "--with", "-p", "--package", "--spec") and not re.match(r"\d", words[i + 1])]
        skip = {i + 1 for i, w in enumerate(words) if w in ("--from", "--with", "-p", "--package", "--spec", "--python", "--index-url")}
        first = next((w for i, w in enumerate(words) if i not in skip and not w.startswith("-")), "")
        calls += named + ([] if {"--from", "-p", "--package", "--spec"} & set(words) and named else [first])
    for body in re.findall(r"(?ms)^# dependencies = \[(.*?)\]\s*$", text):
        calls += re.findall(r"[\"']([^\"']+)[\"']", body)
    found = [m.groups() for c in calls if (m := re.match(r"(@[\w.-]+/[\w.-]+|[A-Za-z][\w.-]*)(?![\w.-]*/)(?:\[[^\]]*\])?(?:(?:==|@)([\d.]+\d)$)?", c))]
    # pandas and numpy: the version is that of the project whose code is being tried
    return [(n.lower(), v or "") for n, v in found if not n.endswith((".py", ".sh")) and n not in ("scripts", "templates", "fetches", "that", "python", "pandas", "numpy")]


def outside() -> list[str]:
    """Do all places that name a skill or program of others name the same one?

    skills-lock.json is written by the installer `skills` itself and is the one list of skills, commits and checksums; the table in
    docs/companions.md is the one list of programs. The texts, the READMEs and the marketplace file are held against these two."""
    out: list[str] = []
    read = lambda f: f.read_text(encoding="utf-8")                                                                                 # noqa: E731
    lock, page = json.loads(read(REPO / "skills-lock.json"))["skills"], read(REPO / "docs/companions.md")
    ours = {p.parent.name for p in SKILLS.glob("*/SKILL.md")}
    text = {n: "\n".join(read(f) for f in [SKILLS / n / "SKILL.md", *(SKILLS / n / "references").rglob("*.md")]) for n in ours}
    says = {f"{f.relative_to(REPO)}": read(f) for f in [REPO / "README.md", *(REPO / "docs").glob("*.md"), *(x for x in SKILLS.rglob("*") if x.suffix in (".md", ".py", ".sh") and "evals" not in x.parts)]}
    rows = [[c.strip() for c in line.strip("|\n").split("|")] for line in page.splitlines() if line.startswith("| ")]
    skills = {r[0].strip("`"): r for r in rows if len(r) == 6 and r[3] in ("often", "on occasion")}
    programs = {r[0].lower(): r for r in rows if not r[0].startswith("`") and re.match(r"[\d.]+$|[0-9a-f]{40}$", r[1])}

    # who calls what
    for n in sorted(ours):
        for said in {s for m in re.findall(r"\bskills? (`[a-z0-9-]+`(?:(?:, | and | or )`[a-z0-9-]+`)*)", text[n]) for s in re.findall(r"`([^`]+)`", m)} - ours - set(lock):
            out.append(f"{n} names the skill {said}, which is not in skills-lock.json")
    if set(skills) != set(lock):
        out.append(f"docs/companions.md and skills-lock.json differ on {sorted(set(skills) ^ set(lock))}")
    out += [f"docs/companions.md has {n} from {r[1].split(',')[0]}, skills-lock.json from {lock[n]['source']}" for n, r in skills.items() if n in lock and r[1].split(",")[0] != lock[n]["source"]]
    out += [f"skills-lock.json: {n} has two commits" for n, s in lock.items() if s["ref"] != s["commit"]]
    for name, row in [*skills.items(), *programs.items()]:
        there = {n for n in ours if (re.search(rf"`{name}[`/]", text[n]) if name in skills else re.search(rf"(?i)(?<![\w-]){re.escape(name)}(?![\w-])", text[n]))}
        users = set(re.findall(r"`([a-z-]+)`", row[2])) & ours
        if not there and name != "skills":
            out.append(f"docs/companions.md lists {name}, and no skill here calls it")
        elif name != "skills" and (users - there or (name in skills and there - users)):
            out.append(f"docs/companions.md says that {name} is called by {sorted(users)}, the texts of {sorted(there)} name it")
        for n in users if name in skills else ():
            if name not in says[f"skills/{n}/README.md"]:
                out.append(f"skills/{n}/README.md does not say that the skill calls {name}")

    # which version is fetched
    for f, t in says.items():
        for name, version in fetched(t):
            if name not in programs:
                out.append(f"{f}: {name} is fetched and is not in docs/companions.md")
            elif version != programs[name][1]:
                out.append(f"{f}: {name} is called {'in version ' + version if version else 'without a version'}, docs/companions.md says {programs[name][1]} was tried")
        for owner, name in re.findall(r"git clone [^\n]*?github\.com/([\w.-]+)/([\w.-]+)", t):
            if name.lower() in programs and not (f"{owner}/{name}" in page and re.search(rf"git clone [^\n]*/{re.escape(name)}\b[^\n]*checkout[^\n]*{programs[name.lower()][1]}", t)):
                out.append(f"{f}: {owner}/{name} is cloned from another place or commit than docs/companions.md says was tried")
        for name, version in re.findall(r"pip install [^\n`]*?\b([A-Za-z][\w.-]*)==([\d.]+\d)", t):
            if version != programs.get(name.lower(), [name, version])[1]:
                out.append(f"{f}: pip installs {name} {version}, docs/companions.md says {programs[name.lower()][1]} was tried")
    # which skills are installed, from where, at which commit
    told: dict[str, set[str]] = defaultdict(set)
    groups = []
    for f, t in says.items():
        for source, commit, rest in re.findall(r"skills@[\d.]+ add ([\w.-]+/[\w.-]+)(?:#(\w+))?((?:\\\n|[^\n`])*)", t):
            if source == "ducanh-ceccs/agent-skills":
                out += [f"{f}: installs {n}, which is no skill here" for n in re.findall(r"-s ([\w-]+)", rest) if n not in ours]
                groups += [sorted(re.findall(r"-s ([\w-]+)", rest))] if f == "README.md" and rest.count("-s ") > 1 else []
                continue
            theirs = {n for n, s in lock.items() if s["source"] == source}
            names = set(re.findall(r"-s ([\w-]+)", rest)) or theirs
            told[f] |= names
            if not theirs or {commit} != {lock[n]["commit"] for n in theirs} or names - theirs:
                out.append(f"{f}: installs {sorted(names)} from {source}#{commit}, skills-lock.json says otherwise")
    shop = {p["name"]: p for p in json.loads(read(REPO / ".claude-plugin/marketplace.json"))["plugins"]}
    parts = [s.split("/")[-1] for p in shop.values() if p["source"] == "./" for s in p["skills"]]
    if sorted(parts) != sorted(ours):
        out.append(f"marketplace.json: a skill of ours is in no plugin or in two: {sorted(set(parts) ^ ours) or sorted({n for n in parts if parts.count(n) > 1})}")
    if sorted(groups) != sorted(sorted(s.split("/")[-1] for s in p["skills"]) for p in shop.values() if p["source"] == "./"):
        out.append("README.md and marketplace.json put our skills into different groups")
    in_plugins = set()
    for p in shop.values():
        if isinstance(p["source"], dict):
            for n in (s.split("/")[-1] for s in p["skills"]):
                in_plugins.add(n)
                s = lock.get(n, {})
                if p["source"].get("url") != f"https://github.com/{s.get('source')}.git" or p["source"].get("sha") != s.get("commit") or f"{p['source']['path']}/{n}/SKILL.md" != s.get("skillPath"):
                    out.append(f"marketplace.json: {p['name']} takes {n} from another place or commit than skills-lock.json")
    if in_plugins != {n for n, r in skills.items() if r[3] == "often"}:
        out.append(f"docs/companions.md and marketplace.json differ on what is used often: {sorted(in_plugins ^ {n for n, r in skills.items() if r[3] == 'often'})}")
    if told["README.md"] != in_plugins:
        out.append(f"README.md and marketplace.json install different skills of others: {sorted(told['README.md'] ^ in_plugins)}")
    if told["docs/companions.md"] | told["README.md"] != set(lock):
        out.append(f"no command in README.md or docs/companions.md installs {sorted(set(lock) - told['docs/companions.md'] - told['README.md'])}")
    whole = json.loads(read(REPO / ".claude-plugin/research-everything/.claude-plugin/plugin.json"))["dependencies"]
    if sorted(whole) != sorted(set(shop) - {"research-everything"}):
        out.append(f"research-everything does not bring {sorted((set(shop) - {'research-everything'}) ^ set(whole))}")
    return out


def main() -> int:
    names = sorted(p.name for p in SKILLS.iterdir() if (p / "SKILL.md").exists())
    unknown = [n for n in sys.argv[1:] if n not in names]
    if unknown:
        print(f"no such skill: {', '.join(unknown)}", file=sys.stderr)
        return 2
    chosen = sys.argv[1:] or names
    bad: list[str] = [f"{p.name}: a folder without SKILL.md" for p in sorted(SKILLS.iterdir()) if p.is_dir() and p.name not in names]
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
            jobs += [("tools", f, Path(tmp)) for f in [REPO / "tools" / "test_tools.py", *sorted((REPO / "tools" / "regressions").glob("[a-z]*.py"))]]
        with ThreadPoolExecutor(6) as pool:
            said = [r for r in pool.map(run_test, jobs) if r]
        bad += [r for r in said if not r.startswith("SKIPPED")]
        skipped = [r for r in said if r.startswith("SKIPPED")]
        notes += skipped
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
    print(f"{len(chosen)} skills, each copied alone; {len(jobs) - len(skipped)} test files run there, {len(skipped)} skipped; {len(bad)} problems")
    return int(bool(bad))


if __name__ == "__main__":
    raise SystemExit(main())
