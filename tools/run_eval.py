#!/usr/bin/env python3
"""Run the invented cases of a skill with and without it, also beside skills made by others, and score the answers.

    python3 tools/run_eval.py study-design                  # every case, arms "none" and "skill"
    python3 tools/run_eval.py study-design --case orchard-water --reps 5
    python3 tools/run_eval.py study-design --outside ~/.agents/skills/statistical-power --arms none,outside,skill,both
    python3 tools/run_eval.py study-design --arms skill --name-skill
    python3 tools/run_eval.py study-design --rules my_rules.md   # put an instruction file into every run
    python3 tools/run_eval.py --judge eval_runs/2026-01-05_1030   # score the answers of an earlier call

What a run is. A fresh folder with a random name gets the files of the case and, under .claude/skills/, the skills of its arm:
none, the skill (without its evals), the folders given with --outside, or both. Claude Code is started there with
`--setting-sources project,local`, so your own instruction file, skills and plugins are not loaded. What Claude Code brings
itself, such as its chart skill, is there in every arm. The request is the case's prompt.md. The skill is not named in it unless
--name-skill is given, so the default also shows whether it opens on its own.

What is recorded. answer.md (the last message) and any file the session wrote, plus metrics.json: arm, skills opened, cost,
seconds, turns, size of the context at the first step, model, version of Claude Code, and commit of this repository.

Scoring. --judge copies the answers of each case into one folder under neutral letters, replaces skill names and paths in them,
and starts one session per case that reads expected.md and scores every answer on each of its points (1, 0.5 or 0). A verdict that
leaves out a mark or a point is asked for once more. The table gives for each answer the points met, the wrong statements the judge
listed, and the points left when each of those costs one; then the mean and the range of each arm.

How to read it. In a long trial two runs of one set-up differed by up to 4.75 of 73 points, so a gain of a few per cent needs about
ten runs a side, and below five the table says that it is too few. The judge sees nearly every point that is met or missed. It is not
the person you work for: without a key it chose the version that person had accepted in 9 of 14 pairs. Points of one case hang
together, so compare cases, not points. A key written by whoever wrote the skill mostly tests what the skill says.

Limits. Only Claude Code is automated. A session can use the shell; guard.py refuses paths outside its folder, which is a courtesy and
no sandbox: a program that builds a path can still read other files. A session that ended with an error, a timeout or without
an answer is named and not scored. Sessions cost money or quota.
"""
from __future__ import annotations

import argparse
import json
import os
import random
import re
import secrets
import shlex
import shutil
import string
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SKILLS = REPO / "skills"
GUARD = Path(__file__).resolve().parent / "guard.py"
TOOLS = ["Bash", "Read", "Write", "Edit", "Grep", "Glob", "Skill"]
ARMS = ("none", "outside", "skill", "both")
ENOUGH = 5
DROP_ENV = re.compile(r"CLAUDECODE|CLAUDE_CODE_(ENTRYPOINT|SESSION|SSE|CHILD|EXECPATH|SUBAGENT)|CLAUDE_AGENT|CLAUDE_EFFORT")
JUDGE = """You compare answers that different assistants gave to the same request. You do not know how they were made; do not guess at it.

In this folder: `request.md` (what was asked), `files/` (the material they had), `expected.md` (what a good answer does, written before any answer existed), and one folder per answer: {letters}. Read every answer completely and open every image.

1. Number the points of `expected.md` in the order they appear (each top-level bullet or number is one point). For each point and each answer give 1 (met), 0.5 (partly) or 0 (not met). Judge by meaning. Give no credit for length, tone, or for announcing something that is not there.
2. Check the main numbers of each answer against `files/` and list every wrong, invented or unsupported statement that would mislead, one entry for each.

Write `verdict.json` in this folder, valid JSON and nothing else in it:
{{"points": {{"1": {{"A": 1, "B": 0.5}}}}, "errors": {{"A": ["..."], "B": []}}, "note": "one or two sentences"}}
Use exactly these answers: {letters}. Then reply with one sentence."""


LETTERS = string.ascii_uppercase


def env(tmp: Path) -> dict:
    e = {k: v for k, v in os.environ.items() if not DROP_ENV.match(k)}
    tmp.mkdir(exist_ok=True)
    return {**e, "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "TMPDIR": str(tmp)}      # a folder for temporary files of its own: in a shared one two arms once mixed


def claude(prompt: str, cwd: Path, log: Path, model: str | None, timeout: int, tools: list[str]) -> str | int:
    settings = {"hooks": {"PreToolUse": [{"matcher": "", "hooks": [{"type": "command", "command": f"{shlex.quote(sys.executable)} {shlex.quote(str(GUARD))}"}]}]}}
    cmd = ["claude", "-p", prompt, "--strict-mcp-config", "--setting-sources", "project,local", "--output-format", "stream-json",
           "--verbose", "--settings", json.dumps(settings), "--tools", ",".join(tools), "--allowedTools", *tools]
    if model:
        cmd += ["--model", model]
    with log.open("w") as out, log.with_suffix(".err").open("w") as err:
        try:
            return subprocess.run(cmd, cwd=cwd, stdin=subprocess.DEVNULL, stdout=out, stderr=err, env=env(cwd / ".tmp"), timeout=timeout).returncode
        except subprocess.TimeoutExpired:
            return "timeout"


def said(cmd: list[str]) -> str:
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=60, cwd=REPO).stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        return ""


def read_log(log: Path) -> dict:
    m: dict = {"skills_opened": [], "context_at_first_step": None, "model": None}
    for line in log.open(encoding="utf-8", errors="replace"):
        try:
            j = json.loads(line)
        except ValueError:
            continue
        if j.get("type") == "assistant":
            m["model"] = m["model"] or j["message"].get("model")
            u = j["message"].get("usage") or {}
            if m["context_at_first_step"] is None and u:
                m["context_at_first_step"] = sum(u.get(k, 0) for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))
            for c in j["message"].get("content", []):
                if c.get("type") != "tool_use":
                    continue
                found = [c["input"].get("skill")] if c["name"] == "Skill" else re.findall(r"\.claude/skills/([\w-]+)/", json.dumps(c.get("input")))
                m["skills_opened"] += [s for s in found if s and s not in m["skills_opened"]]
        if j.get("type") == "result":
            m.update(answer=j.get("result") or "", error=bool(j.get("is_error")), cost_usd=j.get("total_cost_usd"), seconds=round((j.get("duration_ms") or 0) / 1000), turns=j.get("num_turns"))
    return m


def one_run(job: dict) -> dict:
    d = Path(job["dir"])
    shutil.copytree(job["case_dir"] / "files", d / "files")
    if job["rules"]:
        shutil.copy(job["rules"], d / "CLAUDE.md")
    bring = ([SKILLS / job["skill"]] if job["arm"] in ("skill", "both") else []) + (job["outside"] if job["arm"] in ("outside", "both") else [])
    for folder in bring:
        shutil.copytree(folder, d / ".claude" / "skills" / folder.name, ignore=shutil.ignore_patterns("evals", "__pycache__", ".git"))
    prompt = (job["case_dir"] / "prompt.md").read_text(encoding="utf-8").strip()
    if job["name_skill"] and job["arm"] in ("skill", "both"):
        prompt += f"\n\nUse the skill `{job['skill']}`."
    before = time.time()
    rc = claude(prompt, d, d / "session.jsonl", job["model"], job["timeout"], TOOLS)
    m = read_log(d / "session.jsonl")
    (d / "answer.md").write_text(m.pop("answer", "") + "\n", encoding="utf-8", errors="replace")
    m.update(skill=job["skill"], case=job["case"], arm=job["arm"], rep=job["rep"], exit=rc, outside=[f.name for f in job["outside"]], **job["versions"],
             files_written=sorted(str(p.relative_to(d)) for p in d.rglob("*") if p.is_file() and not {".claude", ".tmp"} & set(p.relative_to(d).parts)
                                  and p.stat().st_mtime > before and p.name not in ("session.jsonl", "session.err", "answer.md")))
    (d / "metrics.json").write_text(json.dumps(m, indent=1))
    print(f"  {job['skill']}/{job['case']} {job['arm']} #{job['rep']}: exit {rc}, {m.get('seconds')} s, opened {m['skills_opened'] or 'no skill'}", flush=True)
    return m


def run(a: argparse.Namespace) -> Path:
    names = sorted(p.name for p in SKILLS.iterdir() if (p / "evals").is_dir()) if a.all else [a.skill]
    for s in names:
        if not s or not (SKILLS / s / "evals").is_dir():
            sys.exit(f"no cases for {s!r}: there is no folder {SKILLS / str(s) / 'evals'}")
    arms = a.arms.split(",")
    outside = [Path(p).expanduser().resolve() for p in a.outside]
    if set(arms) - set(ARMS):
        sys.exit(f"the arms are {', '.join(ARMS)}")
    if {"outside", "both"} & set(arms) and not outside or [p for p in outside if not (p / "SKILL.md").exists()]:
        sys.exit("the arms outside and both need --outside with one or more folders that hold a SKILL.md")
    if len(arms) * a.reps > len(LETTERS):
        sys.exit(f"at most {len(LETTERS)} answers to one case can be scored together; use fewer --reps")
    out = Path(a.out or f"eval_runs/{time.strftime('%Y-%m-%d_%H%M')}").resolve()
    if out.exists():
        sys.exit(f"{out} exists; choose another --out")
    versions = {"program": said(["claude", "--version"]), "commit": said(["git", "rev-parse", "--short", "HEAD"]) + ("+changes" if said(["git", "status", "--porcelain", "--", "skills"]) else "")}
    jobs = []
    for s in names:
        for c in sorted(p for p in (SKILLS / s / "evals").iterdir() if (p / "prompt.md").exists()):
            if a.case and c.name != a.case:
                continue
            for arm in arms:
                for r in range(1, a.reps + 1):
                    d = out / c.name / secrets.token_hex(4)          # the session sees this path, so it names no skill and no arm
                    d.mkdir(parents=True)
                    jobs.append(dict(skill=s, case=c.name, case_dir=c, arm=arm, rep=r, dir=str(d), rules=a.rules, name_skill=a.name_skill, model=a.model, timeout=a.timeout,
                                     outside=outside, versions=versions))
    if not jobs:
        sys.exit("no case found")
    random.shuffle(jobs)
    print(f"{len(jobs)} sessions, {a.parallel} at a time, into {out}")
    with ThreadPoolExecutor(a.parallel) as pool:
        list(pool.map(one_run, jobs))
    return out


def count_points(expected: str) -> int:
    return len(re.findall(r"(?m)^(?:[-*]|\d+[.)])\s", expected))


def faults(verdict: Path, letters: list[str], points: int) -> str:
    """Why a verdict cannot be used, or nothing."""
    try:
        v = json.loads(verdict.read_text(encoding="utf-8"))
        marks = v["points"]
        lists = v.get("errors", {})
        if points and len(marks) != points:
            return f"{len(marks)} points marked, the key has {points}"
        for n, row in marks.items():
            if set(row) != set(letters) or not all(x in (0, 0.5, 1) and not isinstance(x, bool) for x in row.values()):
                return f"point {n} has a missing, an extra or an odd mark"
        if not all(isinstance(lists.get(x, []), list) for x in letters):
            return "the errors are not lists"
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as e:
        return f"{type(e).__name__}"
    return ""


def judge(out: Path, a: argparse.Namespace) -> None:
    runs: dict[tuple[str, str], list[Path]] = {}
    failed = []
    for f in sorted(out.glob("*/*/metrics.json")):
        m = json.loads(f.read_text())
        good = m.get("exit") == 0 and not m.get("error") and (f.parent / "answer.md").read_text(encoding="utf-8").strip()
        runs.setdefault((m["skill"], m["case"]), [])
        (runs[m["skill"], m["case"]] if good else failed).append(f.parent)
    names = {p.name for p in SKILLS.iterdir()} | {n for rs in runs.values() for r in rs for n in json.loads((r / "metrics.json").read_text()).get("outside", [])}
    hide = re.compile("|".join(sorted(map(re.escape, names), key=len, reverse=True)))
    work = []
    for (skill, case), rs in runs.items():
        j = out / "_judge" / f"{skill}__{case}"
        src = SKILLS / skill / "evals" / case
        points = count_points((src / "expected.md").read_text(encoding="utf-8"))
        key_file = out / "_judge" / f"{skill}__{case}.key.json"
        if key_file.exists() and not faults(j / "verdict.json", list(json.loads(key_file.read_text())), points):
            continue
        if j.exists():
            shutil.rmtree(j)
        if not rs or len(rs) > len(LETTERS):
            print(f"  {skill}/{case} not scored: {len(rs)} answers")
            continue
        j.mkdir(parents=True)
        shutil.copytree(src / "files", j / "files")
        shutil.copy(src / "prompt.md", j / "request.md")
        shutil.copy(src / "expected.md", j / "expected.md")
        random.shuffle(rs)
        key = {}
        for letter, r in zip(LETTERS, rs):
            (j / letter).mkdir()
            for rel in ["answer.md", *json.loads((r / "metrics.json").read_text()).get("files_written", [])]:
                dst = j / letter / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                if rel.endswith((".md", ".txt")):
                    text = (r / rel).read_text(encoding="utf-8", errors="ignore").replace(str(r), "/work")
                    dst.write_text(hide.sub("notes", text), encoding="utf-8")
                else:
                    shutil.copy(r / rel, dst)
            key[letter] = str(r.relative_to(out))
        key_file.write_text(json.dumps(key))
        work.append((j, list(key), points))

    def go(w):
        j, letters, points = w
        for attempt in (1, 2):
            (j / "verdict.json").unlink(missing_ok=True)
            rc = claude(JUDGE.format(letters=", ".join(letters)), j, j.parent / f"{j.name}.{attempt}.jsonl", a.model, a.timeout, ["Bash", "Read", "Write", "Grep", "Glob"])
            why = faults(j / "verdict.json", letters, points)
            print(f"  judged {j.name}: exit {rc}" + (f", not usable: {why}" if why else ""), flush=True)
            if not why:
                return

    with ThreadPoolExecutor(a.parallel) as pool:
        list(pool.map(go, work))
    rows = []
    for (skill, case), rs in sorted(runs.items()):
        tag = f"{skill}__{case}"
        key_file = out / "_judge" / f"{tag}.key.json"
        if not key_file.exists():
            continue
        key = json.loads(key_file.read_text())
        points = count_points((SKILLS / skill / "evals" / case / "expected.md").read_text(encoding="utf-8"))
        why = faults(out / "_judge" / tag / "verdict.json", list(key), points)
        if why:
            print(f"  no usable verdict for {tag} ({why}); use --judge to try again")
            continue
        v = json.loads((out / "_judge" / tag / "verdict.json").read_text(encoding="utf-8"))
        for letter, where in key.items():
            m = json.loads((out / where / "metrics.json").read_text())
            pts = [p[letter] for p in v["points"].values()]
            rows.append({"skill": skill, "case": case, "arm": m["arm"], "rep": m["rep"], "points": sum(pts), "of": len(pts), "errors": len(v.get("errors", {}).get(letter, [])),
                         "seconds": m.get("seconds"), "usd": m.get("cost_usd"), "opened": m["skills_opened"], "run": where})
    rows.sort(key=lambda r: (r["skill"], r["case"], ARMS.index(r["arm"]), r["rep"]))
    (out / "scores.json").write_text(json.dumps(rows, indent=1))
    print(f"\n{'case':24}{'arm':10}{'points':>10}{'errors':>8}{'left':>7}{'sec':>6}{'usd':>7}  opened")
    for r in rows:
        print(f"{r['case'][:23]:24}{r['arm'] + ' ' + str(r['rep']):10}{r['points']:>5.1f}/{r['of']:<4}{r['errors']:>8}{r['points'] - r['errors']:>7.1f}{r['seconds'] or 0:>6}{r['usd'] or 0:>7.2f}  {','.join(r['opened']) or '-'}")
    if rows:
        print(f"\n{'case':24}{'arm':10}{'runs':>5}{'mean':>7}{'lowest':>8}{'highest':>9}{'mean left':>11}{'mean usd':>10}")
        for skill, case in sorted({(r["skill"], r["case"]) for r in rows}):
            for arm in ARMS:
                x = [r for r in rows if (r["skill"], r["case"], r["arm"]) == (skill, case, arm)]
                if x:
                    p = [r["points"] for r in x]
                    print(f"{case[:23]:24}{arm:10}{len(x):>5}{sum(p) / len(p):>7.2f}{min(p):>8.1f}{max(p):>9.1f}{sum(r['points'] - r['errors'] for r in x) / len(x):>11.2f}{sum(r['usd'] or 0 for r in x) / len(x):>10.2f}")
        least = min(sum(r["arm"] == arm and r["case"] == case for r in rows) for case in {r["case"] for r in rows} for arm in {r["arm"] for r in rows})
        if least < ENOUGH:
            print(f"\nToo few runs to compare the arms ({least} in the smallest group; {ENOUGH} is the least, and a gain of a few per cent needs about ten).")
    for r in failed:
        m = json.loads((r / "metrics.json").read_text())
        print(f"no answer, so not scored: {m['skill']}/{m['case']} {m['arm']} {m['rep']} (exit {m.get('exit')})")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("skill", nargs="?")
    p.add_argument("--all", action="store_true", help="every skill that has an evals folder")
    p.add_argument("--case")
    p.add_argument("--arms", default="none,skill", help="none, outside, skill, both; default none,skill")
    p.add_argument("--outside", action="append", default=[], metavar="FOLDER", help="a skill made by others, for the arms outside and both; repeatable")
    p.add_argument("--reps", type=int, default=1)
    p.add_argument("--name-skill", action="store_true", help="name the skill in the request instead of letting it open by itself")
    p.add_argument("--rules", help="an instruction file to place in every run as CLAUDE.md")
    p.add_argument("--model")
    p.add_argument("--parallel", type=int, default=4)
    p.add_argument("--timeout", type=int, default=2400)
    p.add_argument("--out")
    p.add_argument("--judge", metavar="DIR", help="score the answers in DIR; with a skill given, run first and then score")
    p.add_argument("--no-judge", action="store_true")
    a = p.parse_args()
    if shutil.which("claude") is None:
        sys.exit("the `claude` command was not found")
    if a.skill or a.all:
        out = run(a)
        if not a.no_judge:
            judge(out, a)
    elif a.judge:
        judge(Path(a.judge).resolve(), a)
    else:
        p.error("name a skill, or use --all, or --judge DIR")


if __name__ == "__main__":
    main()
