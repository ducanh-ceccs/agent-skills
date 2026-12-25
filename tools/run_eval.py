#!/usr/bin/env python3
"""Run the invented cases of a skill with and without the skill, and score the answers.

    python3 tools/run_eval.py study-design                  # every case, arms "none" and "skill"
    python3 tools/run_eval.py study-design --case orchard-water --reps 2
    python3 tools/run_eval.py study-design --arms skill --name-skill
    python3 tools/run_eval.py study-design --rules my_rules.md   # put an instruction file into every run
    python3 tools/run_eval.py --judge eval_runs/2026-01-05_1030   # score the answers of an earlier call

What a run is. A fresh folder gets the files of the case and, in the arm "skill", a copy of the skill
under .claude/skills/ without its evals folder. Claude Code is started there with
`--setting-sources project,local`, so your own instruction file, skills and plugins are not loaded and the
skill is tried by itself. The request is the case's prompt.md. The skill is not named in it unless
--name-skill is given, so the default also shows whether the skill opens on its own.

What is recorded. answer.md (the last message) and any file the session wrote, plus metrics.json:
which skills were opened, cost, seconds, turns, and the size of the context at the first step.

Scoring. --judge copies the answers of each case into one folder under neutral letters, removes skill
names from them, and starts one session per case that reads expected.md and scores every answer on each
of its points (1, 0.5 or 0). The table at the end gives one number per answer: the share of points met.
Points of one case hang together, so compare cases, not points, and repeat a case before reading a small
difference as real. A session that ended with an error, a timeout or without an answer is named and not scored.

Limits. Only Claude Code is automated. A session can use the shell; guard.py keeps it inside its folder
by refusing paths outside, which is a courtesy and not a sandbox. Sessions cost money or quota.
"""
from __future__ import annotations

import argparse
import json
import os
import random
import re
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
NO_TOOLS = ["Agent", "Task", "Workflow", "WebSearch", "WebFetch", "AskUserQuestion", "ScheduleWakeup"]
DROP_ENV = re.compile(r"CLAUDECODE|CLAUDE_CODE_(ENTRYPOINT|SESSION|SSE|CHILD|EXECPATH|SUBAGENT)|CLAUDE_AGENT|CLAUDE_EFFORT")
JUDGE = """You compare answers that different assistants gave to the same request. You do not know how they were made; do not guess at it.

In this folder: `request.md` (what was asked), `files/` (the material they had), `expected.md` (what a good answer does, written before any answer existed), and one folder per answer: {letters}. Read every answer completely and open every image.

1. Number the points of `expected.md` in the order they appear (each bullet is one point). For each point and each answer give 1 (met), 0.5 (partly) or 0 (not met). Judge by meaning. Give no credit for length, tone, or for announcing something that is not there.
2. Check the main numbers of each answer against `files/` and list every wrong or unsupported statement that would mislead.

Write `verdict.json` in this folder, valid JSON and nothing else in it:
{{"points": {{"1": {{"A": 1, "B": 0.5}}}}, "errors": {{"A": ["..."], "B": []}}, "note": "one or two sentences"}}
Use exactly these answers: {letters}. Then reply with one sentence."""


LETTERS = string.ascii_uppercase


def env() -> dict:
    e = {k: v for k, v in os.environ.items() if not DROP_ENV.match(k)}
    e["CLAUDE_CODE_DISABLE_AUTO_MEMORY"] = "1"
    return e


def claude(prompt: str, cwd: Path, log: Path, model: str | None, timeout: int, tools: list[str]) -> str | int:
    settings = {"hooks": {"PreToolUse": [{"matcher": "", "hooks": [{"type": "command", "command": f"{shlex.quote(sys.executable)} {shlex.quote(str(GUARD))}"}]}]}}
    cmd = ["claude", "-p", prompt, "--strict-mcp-config", "--setting-sources", "project,local", "--output-format", "stream-json",
           "--verbose", "--settings", json.dumps(settings), "--allowedTools", *tools, "--disallowedTools", *NO_TOOLS]
    if model:
        cmd += ["--model", model]
    with log.open("w") as out, log.with_suffix(".err").open("w") as err:
        try:
            return subprocess.run(cmd, cwd=cwd, stdin=subprocess.DEVNULL, stdout=out, stderr=err, env=env(), timeout=timeout).returncode
        except subprocess.TimeoutExpired:
            return "timeout"


def read_log(log: Path) -> dict:
    m: dict = {"skills_opened": [], "context_at_first_step": None}
    for line in log.open(encoding="utf-8", errors="replace"):
        try:
            j = json.loads(line)
        except ValueError:
            continue
        if j.get("type") == "assistant":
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
    if job["arm"] == "skill":
        shutil.copytree(SKILLS / job["skill"], d / ".claude" / "skills" / job["skill"], ignore=shutil.ignore_patterns("evals"))
    prompt = (job["case_dir"] / "prompt.md").read_text(encoding="utf-8").strip()
    if job["arm"] == "skill" and job["name_skill"]:
        prompt += f"\n\nUse the skill `{job['skill']}`."
    before = time.time()
    rc = claude(prompt, d, d / "session.jsonl", job["model"], job["timeout"], TOOLS)
    m = read_log(d / "session.jsonl")
    (d / "answer.md").write_text(m.pop("answer", "") + "\n", encoding="utf-8", errors="replace")
    m.update(skill=job["skill"], case=job["case"], arm=job["arm"], rep=job["rep"], exit=rc,
             files_written=sorted(str(p.relative_to(d)) for p in d.rglob("*") if p.is_file() and ".claude" not in p.parts
                                  and p.stat().st_mtime > before and p.name not in ("session.jsonl", "session.err", "answer.md")))
    (d / "metrics.json").write_text(json.dumps(m, indent=1))
    print(f"  {job['skill']}/{job['case']} {job['arm']} #{job['rep']}: exit {rc}, {m.get('seconds')} s, opened {m['skills_opened'] or 'no skill'}", flush=True)
    return m


def run(a: argparse.Namespace) -> Path:
    names = sorted(p.name for p in SKILLS.iterdir() if (p / "evals").is_dir()) if a.all else [a.skill]
    for s in names:
        if not s or not (SKILLS / s / "evals").is_dir():
            sys.exit(f"no cases for {s!r}: there is no folder {SKILLS / str(s) / 'evals'}")
    if len(a.arms.split(",")) * a.reps > len(LETTERS):
        sys.exit(f"at most {len(LETTERS)} answers to one case can be scored together; use fewer --reps")
    out = Path(a.out or f"eval_runs/{time.strftime('%Y-%m-%d_%H%M')}").resolve()
    jobs = []
    for s in names:
        for c in sorted(p for p in (SKILLS / s / "evals").iterdir() if p.is_dir()):
            if a.case and c.name != a.case:
                continue
            for arm in a.arms.split(","):
                for r in range(1, a.reps + 1):
                    d = out / s / c.name / f"{arm}_{r}"
                    if d.exists():
                        sys.exit(f"{d} exists; choose another --out")
                    d.mkdir(parents=True)
                    jobs.append(dict(skill=s, case=c.name, case_dir=c, arm=arm, rep=r, dir=str(d), rules=a.rules, name_skill=a.name_skill, model=a.model, timeout=a.timeout))
    if not jobs:
        sys.exit("no case found")
    print(f"{len(jobs)} sessions, {a.parallel} at a time, into {out}")
    with ThreadPoolExecutor(a.parallel) as pool:
        list(pool.map(one_run, jobs))
    return out


def judge(out: Path, a: argparse.Namespace) -> None:
    cases = sorted(p for p in out.glob("*/*") if p.is_dir() and p.parent.name != "_judge" and any(p.glob("*/answer.md")))
    def answered(run: Path) -> bool:
        m = json.loads((run / "metrics.json").read_text())
        return m.get("exit") == 0 and not m.get("error") and bool((run / "answer.md").read_text(encoding="utf-8").strip())
    failed = [r for c in cases for r in sorted(c.iterdir()) if (r / "metrics.json").exists() and not answered(r)]
    names = re.compile("|".join(re.escape(p.name) for p in SKILLS.iterdir()))
    work = []
    for c in cases:
        skill, case = c.parent.name, c.name
        j = out / "_judge" / f"{skill}__{case}"
        if (j / "verdict.json").exists():
            continue
        if j.exists():
            shutil.rmtree(j)
        j.mkdir(parents=True)
        src = SKILLS / skill / "evals" / case
        shutil.copytree(src / "files", j / "files")
        shutil.copy(src / "prompt.md", j / "request.md")
        shutil.copy(src / "expected.md", j / "expected.md")
        runs = sorted(p for p in c.iterdir() if (p / "metrics.json").exists() and p not in failed)
        if not runs or len(runs) > len(LETTERS):
            shutil.rmtree(j)
            print(f"  {skill}/{case} not scored: {len(runs)} answers")
            continue
        random.shuffle(runs)
        key = {}
        for letter, r in zip(LETTERS, runs):
            (j / letter).mkdir()
            written = json.loads((r / "metrics.json").read_text()).get("files_written", [])
            for rel in ["answer.md", *written]:
                dst = j / letter / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                if rel.endswith((".md", ".txt")):
                    dst.write_text(names.sub("[a guide]", (r / rel).read_text(encoding="utf-8", errors="ignore")), encoding="utf-8")
                else:
                    shutil.copy(r / rel, dst)
            key[letter] = r.name
        (out / "_judge" / f"{skill}__{case}.key.json").write_text(json.dumps(key))
        work.append((j, ", ".join(key)))

    def go(w):
        j, letters = w
        rc = claude(JUDGE.format(letters=letters), j, j.parent / (j.name + ".jsonl"), a.model, a.timeout, ["Bash", "Read", "Write", "Grep", "Glob"])
        print(f"  judged {j.name}: exit {rc}", flush=True)

    with ThreadPoolExecutor(a.parallel) as pool:
        list(pool.map(go, work))
    rows = []
    for c in cases:
        tag = f"{c.parent.name}__{c.name}"
        mine = []
        try:
            v = json.loads((out / "_judge" / tag / "verdict.json").read_text(encoding="utf-8"))
            key = json.loads((out / "_judge" / f"{tag}.key.json").read_text())
            for letter, run_name in sorted(key.items(), key=lambda x: x[1]):
                pts = [p[letter] for p in v["points"].values() if letter in p]
                m = json.loads((c / run_name / "metrics.json").read_text())
                mine.append((c.parent.name, c.name, run_name, sum(pts), len(pts), len(v.get("errors", {}).get(letter, [])), m.get("seconds"), m.get("cost_usd"), ",".join(m["skills_opened"]) or "-"))
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as e:
            print(f"  no usable verdict for {tag} ({type(e).__name__}); delete {out / '_judge' / tag} and use --judge to try again")
            continue
        rows += mine
    (out / "scores.json").write_text(json.dumps(rows, indent=1))
    print(f"\n{'skill':24}{'case':24}{'run':10}{'points':>10}{'errors':>8}{'sec':>6}{'usd':>7}  opened")
    for s, c, r, got, n, e, sec, usd, op in rows:
        print(f"{s:24}{c:24}{r:10}{got:>5.1f}/{n:<4}{e:>8}{sec or 0:>6}{usd or 0:>7.2f}  {op}")
    for r in failed:
        print(f"no answer, so not scored: {r.relative_to(out)} (exit {json.loads((r / 'metrics.json').read_text()).get('exit')})")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("skill", nargs="?")
    p.add_argument("--all", action="store_true", help="every skill that has an evals folder")
    p.add_argument("--case")
    p.add_argument("--arms", default="none,skill", help="none, skill, or both (default)")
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
