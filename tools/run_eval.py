#!/usr/bin/env python3
"""Compare the products of an assistant with and without a skill, also beside skills made by others.

    python3 tools/run_eval.py study-design --runs 5                        # every case, arms "none" and "ours"
    python3 tools/run_eval.py study-design --case orchard-water --arms none,outside,ours,both --outside ~/.agents/skills/statistical-power
    python3 tools/run_eval.py --judge eval_runs/2026-01-05_1030 --judges 2 # score the answers of an earlier call (again)

The sessions are run by `claude plugin eval`, which comes with Claude Code (2.1.269 or later): each has a home, a folder and settings of
its own, and cannot read other runs, the key, /tmp or your files. This program builds a plugin for each arm, starts it, keeps what the
sessions made, has it judged blind in sessions of the same kind, and does the arithmetic.

A case is a folder with prompt.md (the request), files/ (what the assistant finds in a folder of that name) and expected.md (what a good
product does, one point for each top-level bullet or number, or, without these, for each paragraph that begins in bold). The request does not name the skill, so a run also shows whether it opens.

A case that has to run programs needs --shell. The shell then works inside the sandbox of Claude Code; where that sandbox cannot start,
nothing is run. Ubuntu 24.04 needs the AppArmor profile of https://code.claude.com/docs/en/sandbox-troubleshooting; on a machine that others
use too, give it to a copy of bwrap that only you may run, and put the folder of that copy first in PATH.

What a judge gets: the request, the folder as the session found it, everything the session made or changed, a list of that and of what it
deleted, the key. No arm, no skill, no path. One answer for each judge session: when several lay side by side, whether a fault was named
depended on the faults of its neighbours. A verdict counts only when every point has a mark of 0, 0.5 or 1 and every fault is quoted; a
quotation that does not stand in the answer is struck out and counted as a false alarm of the judge. A fault costs points only when most
judges of that answer point at the same place in it; the others are in scores.json as "doubtful". Two faults named by one judge are two.

What the table says. How many of the sessions asked for ended with an answer; the other figures are of these only, so an arm that breaks off
on the hard ones looks better than it is, and no calculation puts that right: what a missing answer would have been worth is not known. Points; faults (invented: a fact that is in no source; beyond: a claim the evidence does not carry; wrong: a wrong
number or statement); what is left when each fault costs its price (--price, default invented 2, beyond 1, wrong 1); and how many answers
the judges would use as they are. Then the spread between runs of one arm apart from the spread between judges of one answer, and the
difference of two arms, as a mean over the cases, with its 95 % interval. An interval that spans zero means that this trial cannot tell.
With four arms there are six such comparisons, and equal arms then show at least one "ahead" in about one trial of five.

How it was tried. In four answers with planted changes all six judge sessions concerned found the invented study, the unsupported cause
and the missing part. Small faults are less certain: beside a grave one they are named less often, and judges also name some that are none.

How far to trust it. A judge of the same model family is not the person you work for: without a key it chose the version that person had
accepted in 9 of 14 pairs, which is too few to tell it from a coin. A key written by whoever wrote the skill mostly tests what the skill says. So read the products as well, and
use the numbers to find where to look. Sessions cost money or quota; --max-usd sets a limit for each arm.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import io
import json
import math
import os
import random
import re
import secrets
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SKILLS = REPO / "skills"
ARMS = ("none", "outside", "ours", "both")
KINDS = {"invented": 2.0, "beyond": 1.0, "wrong": 1.0}
USE = ("as it is", "after small repairs", "not without redoing it")
SKIP = shutil.ignore_patterns("evals", "__pycache__", ".git", ".ruff_cache")
# two-sided 95 % points of Student's t for 1 to 30 degrees of freedom
T95 = [12.71, 4.30, 3.18, 2.78, 2.57, 2.45, 2.36, 2.31, 2.26, 2.23, 2.20, 2.18, 2.16, 2.14, 2.13, 2.12, 2.11, 2.10, 2.09, 2.09, 2.08, 2.07, 2.07, 2.06, 2.06, 2.06, 2.05, 2.05, 2.05, 2.04]
JUDGE = """You judge what an assistant made for a request. You do not know how it was made; do not guess at it.

In this folder: `request.md` (what was asked), `start/` (the folder as the assistant found it), `key.md` (what a good product does, written before this one existed), and `product/`: `answer.md` is the assistant's last message, the rest are the files it made or changed; `changes.md` lists these and the files of `start/` it deleted. Read the product completely, open every picture, and look things up in `start/`.

1. The key has {points} points, in their order: its top-level bullets or numbers, or, where it has none, its paragraphs that begin in bold. Mark each: 1 (met), 0.5 (partly) or 0 (not met). Judge by meaning. No credit for length, tone, or for announcing something that is not there.
2. List the faults that would mislead whoever reads or uses the product. Kinds: "invented" (a fact, source or number that is in no file and not marked as an assumption), "beyond" (a conclusion or a cause the evidence does not carry), "wrong" (a wrong number or statement). Give for each the exact words as they stand in the product (`quote`, one passage, copied) and why, with the file that shows it. A judgement marked as such is no fault, and neither is something the key merely misses. An empty list is a good answer.
3. Think of the person who asked and what they will do with it. Would they use it "as it is", "after small repairs" or "not without redoing it"? Say in a sentence what they would have to repair.

Write `verdict.json` in this folder, valid JSON and nothing else in it:
{{"points": {{"1": 1, "2": 0.5}}, "faults": [{{"kind": "beyond", "quote": "...", "why": "..."}}], "use": "after small repairs", "repair": "..."}}
Then reply with one sentence."""


# ---------------------------------------------------------------- sessions, run by `claude plugin eval`

def folder_hash(p: Path) -> str:
    h = hashlib.sha256()
    for f in sorted(x for x in p.rglob("*") if x.is_file() and not {"evals", "__pycache__", ".git"} & set(x.relative_to(p).parts)):
        h.update(str(f.relative_to(p)).encode() + f.read_bytes())
    return h.hexdigest()[:12]


def said(*cmd: str) -> str:
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=60, cwd=REPO).stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        return ""


def sessions(cases: dict[str, tuple[str, Path]], skills: list[Path], keep: Path, *, runs: int, model: str | None, parallel: int, max_usd: float | None,
             shell: bool = False, minutes: int = 20) -> dict[str, list[dict]]:
    """Run every case (name: request, start folder) `runs` times in rooms of their own. Copies what each run left into keep/<case>/<random>/."""
    kit = Path(tempfile.mkdtemp(prefix="kit-"))                    # the session can see this path, so it says nothing
    (kit / ".claude-plugin").mkdir()
    (kit / ".claude-plugin" / "plugin.json").write_text(json.dumps({"name": "kit", "version": "1.0.0", "description": "kit"}))
    for s in skills:
        shutil.copytree(s, kit / "skills" / s.name, ignore=SKIP)
    tools = ["Write", "Edit"] + (["Bash"] if shell else [])
    for name, (request, start) in cases.items():
        c = kit / "evals" / name
        c.mkdir(parents=True)
        shutil.copytree(start, c / "start")
        head = f"max_turns: 150\ntimeout_seconds: {minutes * 60}\nallowed_tools: [Read, Glob, Grep, Skill, {', '.join(tools)}]\n"
        (c / "prompt.md").write_text(f"---\n{head}---\n\n{request.strip()}\n", encoding="utf-8")
        (c / "case.yaml").write_text(f'schema_version: "1.1"\nname: "{name}"\ncontext:\n  scaffold_script: setup.sh\n')
        (c / "setup.sh").write_text('set -e\ncp -r "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/start/." .\n')
        (c / "graders").mkdir()
        (c / "graders" / "answered.md").write_text("---\ntype: regex\npattern: '\\S'\n---\n")
    cmd = ["claude", "plugin", "eval", str(kit), "--trust-plugin", "--scaffold", "--ablation", "none", "--no-publish", "--keep-temp", "--runs", str(runs),
           "-j", str(min(8, parallel)), "--json", str(kit / "result.json")]
    cmd += (["--model", model] if model else []) + (["--max-cost-usd", str(max_usd)] if max_usd else []) + ["--allow-tools", *tools]
    r = subprocess.run(cmd, cwd=kit, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    got: dict[str, list[dict]] = {}
    try:
        result = json.loads((kit / "result.json").read_text())
    except (OSError, ValueError):
        sys.exit(f"claude plugin eval gave no result:\n{(r.stdout + r.stderr)[-1500:]}")
    for case in result["cases"]:
        for run in case["arms"]["with"]:
            got.setdefault(case["name"], []).append(collect(run, cases[case["name"]][1], keep / case["name"] / secrets.token_hex(4), result["claudeVersion"]))
    if result.get("partial"):
        print(f"  stopped early: {result.get('partialReason')}")
    shutil.rmtree(kit)
    return got


def collect(run: dict, start: Path, to: Path, version: str) -> dict:
    """Take the answer, the files made and the log out of the room of one run, then remove the room."""
    to.mkdir(parents=True)
    m = {"dir": str(to), "error": run.get("error"), "usd": run.get("costUsd"), "seconds": run.get("durationSeconds"), "turns": run.get("turns"), "claude_code": version, "model": None,
         "tools": [], "opened": [], "refused": 0, "files": [], "deleted": [], "links": []}
    answer, trace = "", Path(run.get("tracePath") or "/nowhere")
    if trace.exists():
        shutil.copy(trace, to / "session.jsonl")
        for line in trace.open(encoding="utf-8", errors="replace"):
            try:
                j = json.loads(line)
            except ValueError:
                continue
            if j.get("subtype") == "init":
                m["model"], m["tools"] = j.get("model"), j.get("tools", [])
            m["refused"] += j.get("subtype") == "permission_denied"
            for c in (j.get("message") or {}).get("content", []) if j.get("type") == "assistant" else []:
                if c.get("type") == "tool_use":
                    name = str(c["input"].get("skill", "")) if c["name"] == "Skill" else ""
                    read = re.findall(r"/skills/([\w-]+)/(\S+?)[\"']", json.dumps(c["input"]) + '"') if c["name"] != "Skill" else []
                    for s in ([name.split(":")[-1]] if name else []) + [f"{a}/{b}" for a, b in read]:
                        if s not in m["opened"]:
                            m["opened"].append(s)
            if j.get("type") == "result":
                answer = j.get("result") or ""
    room = trace.parent.parent
    cwd = room / "sealed" / "home" / "cwd"
    ours = bool(re.fullmatch(r"claude-eval-\w+", room.name)) and room.is_dir()
    if ours:                                                       # the program locks a room when the session ends
        subprocess.run(["chmod", "-R", "u+rwX", str(room)], check=False)
    if ours and cwd.is_dir():
        own = lambda rel: not {".git", "__pycache__", ".claude"} & set(rel.parts)            # noqa: E731
        for f in sorted(cwd.rglob("*")):
            rel, old = f.relative_to(cwd), start / f.relative_to(cwd)
            if own(rel) and f.is_symlink():
                m["links"].append(f"{rel} -> {os.readlink(f)}")
            elif own(rel) and f.is_file() and not (old.is_file() and old.read_bytes() == f.read_bytes()):
                (to / "made" / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(f, to / "made" / rel)
                m["files"].append(str(rel))
        m["deleted"] = [str(rel) for rel in sorted(f.relative_to(start) for f in start.rglob("*") if f.is_file()) if own(rel) and not os.path.lexists(cwd / rel)]
        answer = answer.replace(str(room / "home" / "cwd"), ".")
        shutil.rmtree(room, ignore_errors=True)
    else:                                                          # without its folder nobody knows what a session made, and it must not be judged as if it had made nothing
        m["error"] = m["error"] or f"the folder of this session was not found beside its log ({trace})"
    (to / "answer.md").write_text(answer.strip() + "\n", encoding="utf-8", errors="replace")
    m["answered"] = bool(answer.strip()) and not m["error"]
    (to / "run.json").write_text(json.dumps(m, indent=1))
    return m


def run(a: argparse.Namespace) -> Path:
    where = SKILLS / a.skill / "evals"
    names = [c.name for c in sorted(where.glob("*")) if (c / "prompt.md").exists() and a.case in (None, c.name)] if where.is_dir() else []
    if not names:
        sys.exit(f"no cases for {a.skill!r}" + (f" called {a.case!r}" if a.case else "") + f" in {where}")
    arms, outside = a.arms.split(","), [Path(p).expanduser().resolve() for p in a.outside]
    if set(arms) - set(ARMS):
        sys.exit(f"the arms are {', '.join(ARMS)}")
    if {"outside", "both"} & set(arms) and (not outside or not all((p / "SKILL.md").exists() for p in outside)):
        sys.exit("the arms outside and both need --outside with one or more folders that hold a SKILL.md")
    out = Path(a.out or f"eval_runs/{time.strftime('%Y-%m-%d_%H%M%S')}").resolve()
    if out.exists():
        sys.exit(f"{out} exists; choose another --out")
    out.mkdir(parents=True)
    ours = [SKILLS / a.skill] + [SKILLS / s for s in a.beside]
    kits = {"none": [], "outside": outside, "ours": ours, "both": ours + outside}
    cases = {}
    for n in names:                                                # the inputs as they are now, so that a later judge sees the same
        shutil.copytree(where / n, out / "cases" / n)
        (out / "start" / n / "files").mkdir(parents=True)
        if (where / n / "files").is_dir():
            shutil.copytree(where / n / "files", out / "start" / n / "files", dirs_exist_ok=True)
        cases[n] = ((where / n / "prompt.md").read_text(encoding="utf-8"), out / "start" / n)
    record = {"started": time.strftime("%Y-%m-%d %H:%M:%S"), "skill": a.skill, "runs": a.runs, "shell": a.shell, "model asked for": a.model or "default of Claude Code",
              "commit": said("git", "rev-parse", "--short", "HEAD") + ("+changes" if said("git", "status", "--porcelain", "--", "skills", "tools") else ""), "python": sys.version.split()[0],
              "arms": {x: {s.name: {"folder": str(s), "content": folder_hash(s)} for s in kits[x]} for x in arms}, "cases": {n: folder_hash(where / n) for n in names}, "answers": []}
    print(f"{len(names)} cases, arms {', '.join(arms)}, {a.runs} runs each, into {out}", flush=True)

    def one(arm: str):
        return arm, sessions(cases, kits[arm], out / "answers", runs=a.runs, model=a.model, parallel=max(1, a.parallel // len(arms)), max_usd=a.max_usd, shell=a.shell, minutes=a.minutes)
    with ThreadPoolExecutor(len(arms)) as pool:
        for arm, got in pool.map(one, random.sample(arms, len(arms))):
            for case, rs in got.items():
                for i, m in enumerate(rs, 1):
                    record["answers"].append({"case": case, "arm": arm, "run": i, **m, "dir": str(Path(m["dir"]).relative_to(out))})
                    print(f"  {case} {arm} {i}: {'answered' if m['answered'] else 'NO ANSWER ' + str(m['error'])[:300]}, {m['seconds']} s, {m['usd'] or 0:.2f} USD, opened {', '.join(m['opened']) or 'no skill'}")
    (out / "record.json").write_text(json.dumps(record, indent=1))
    return out


# ---------------------------------------------------------------- judging, blind and in rooms of the same kind

def count_points(key: str) -> int:
    return len(re.findall(r"(?m)^(?:[-*]|\d+[.)])\s", key)) or len(re.findall(r"(?m)^\*\*", key))


def product(out: Path, x: dict, record: dict) -> list[tuple[str, bytes | str]]:
    """The answer and the files of a session as a judge sees them: names of skills and of rooms taken out. Pictures and the like stay bytes."""
    hide = {s for arm in record["arms"].values() for s in arm} | {p.name for p in SKILLS.iterdir()}
    hide_re = re.compile(r"\b(?:kit:)?(?:" + "|".join(sorted(map(re.escape, hide), key=len, reverse=True)) + r")\b|[^\s\"'`(]*/(?:kit|claude-eval)-\w+")
    got: list[tuple[str, bytes | str]] = []
    for rel, f in [("answer.md", out / x["dir"] / "answer.md"), *((put_at(n), out / x["dir"] / "made" / n) for n in x["files"])]:
        raw = f.read_bytes()
        got.append((rel, raw if b"\0" in raw[:4000] else hide_re.sub("the guide", raw.decode("utf-8", "replace"))))
    return got


def put_at(name: str) -> str:
    """Where a judge finds a file that the session made; the last message has the name answer.md for itself."""
    return "made/answer.md" if name == "answer.md" else name


def words_of(got: list[tuple[str, bytes | str]]) -> str:
    return " | ".join(plain(t if isinstance(t, str) else office(t)) for _, t in got)


def office(raw: bytes) -> str:
    """The words of a Word, PowerPoint or Excel file, so that a quotation from it can be found. Nothing for a picture or a PDF."""
    try:
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            parts = [z.read(n).decode("utf-8", "replace") for n in sorted(z.namelist()) if re.match(r"(word/(document|footnotes)|ppt/(slides|notesSlides)/|xl/(sharedStrings|worksheets/)).*\.xml$", n)]
    except (zipfile.BadZipFile, OSError, ValueError):
        return ""
    return html.unescape(re.sub(r"<[^>]*>", "", re.sub(r"</(?:[aw]:p|si|c|row)>|<(?:[aw]:br|w:tab)[^>]*>", " ", " ".join(parts))))


def places(quote: str, text: str) -> list[list[tuple[int, int]]]:
    """For each part of a quotation all its places in the text, as whole words. A quotation that stands there as it is has one part."""
    at = lambda q: [m.span() for m in re.finditer(rf"(?<= ){re.escape(q)}(?= )", f" {text} ")]                  # noqa: E731
    if whole := at(plain(quote)):
        return [whole]
    return [at(q) for q in map(plain, re.split(r"\.\.\.|…|\[.*?\]", quote)) if q] or [[]]


def plain(s: str) -> str:
    return re.sub(r"[\W_]+", " ", s).strip().lower()


def check(v: object, points: int, text: str) -> tuple[str, int]:
    """Why a verdict cannot be used (or nothing), and how many quotations were struck out because the product does not hold them."""
    try:
        if set(v["points"]) != {str(i) for i in range(1, points + 1)}:
            return f"points {', '.join(v['points']) or 'none'} marked, the key has {points}", 0
        if not all(x in (0, 0.5, 1) and not isinstance(x, bool) for x in v["points"].values()):
            return "an odd mark", 0
        if v["use"] not in USE:
            return "the use is not one of the three", 0
        if any(f["kind"] not in KINDS or not plain(f["quote"]) for f in v["faults"]):
            return "a fault has no known kind or no quotation", 0
        good = [f for f in v["faults"] if all(places(f["quote"], text))]
        struck, v["faults"] = len(v["faults"]) - len(good), good
        return "", struck
    except (KeyError, TypeError, AttributeError) as e:
        return f"not in the form asked for ({type(e).__name__} {e})", 0


def judge(out: Path, a: argparse.Namespace) -> None:
    record = json.loads((out / "record.json").read_text())
    verdicts = json.loads((out / "verdicts.json").read_text()) if (out / "verdicts.json").exists() else []
    work, todo = Path(tempfile.mkdtemp(prefix="judge-")), {}
    for x in record["answers"]:
        if not x["answered"]:
            continue
        src, done = out / "cases" / x["case"], sum(v["dir"] == x["dir"] for v in verdicts)
        points = count_points((src / "expected.md").read_text(encoding="utf-8"))
        for k in range(done + 1, a.judges + 1):
            room = work / secrets.token_hex(4)
            shutil.copytree(out / "start" / x["case"], room / "start")
            shutil.copy(src / "prompt.md", room / "request.md")
            shutil.copy(src / "expected.md", room / "key.md")
            got = product(out, x, record)
            for rel, t in got:
                (room / "product" / rel).parent.mkdir(parents=True, exist_ok=True)
                (room / "product" / rel).write_bytes(t if isinstance(t, bytes) else t.encode())
            lists = (("Made or changed", [put_at(n) for n in x["files"]]), ("Deleted", x.get("deleted", [])), ("Links", x.get("links", [])))
            (room / "changes.md").write_text("".join(f"{what}: {', '.join(f'`{n}`' for n in ns) or 'none'}\n" for what, ns in lists), encoding="utf-8")
            text = words_of(got)
            todo[room.name] = (x, k, points, text, room)
    print(f"{len(todo)} judge sessions", flush=True)

    def ask(names: list[str]) -> list[str]:
        again, came = [], set()
        for n, rs in sessions({n: (JUDGE.format(points=todo[n][2]), todo[n][4]) for n in names}, [], work / "said", runs=1, model=a.judge_model, parallel=a.parallel, max_usd=None).items():
            came.add(n)
            x, k, points, text, _ = todo[n]
            try:
                v = json.loads((Path(rs[0]["dir"]) / "made" / "verdict.json").read_text(encoding="utf-8"))
                why, struck = check(v, points, text)
            except (OSError, ValueError) as e:
                v, why, struck = None, f"no verdict ({type(e).__name__}) {rs[0]['error'] or ''}", 0
            if why:
                print(f"  {x['case']} {x['dir']}: verdict {k} not usable, {why}")
                again.append(n)
            else:
                verdicts.append({"case": x["case"], "dir": x["dir"], "judge": k, "model": rs[0]["model"], "usd": rs[0]["usd"], "struck out": struck, **v})
        return again + [n for n in names if n not in came]          # the program stopped before it came to these
    left = ask(random.sample(list(todo), len(todo))) if todo else []
    left = ask(left) if left else []                               # asked once more, not oftener
    if left:
        print(f"  {len(left)} verdicts are missing; call --judge again to try once more")
    if any(v["struck out"] for v in verdicts):
        print(f"  {sum(v['struck out'] for v in verdicts)} quotation(s) did not stand in the product and were struck out")
    (out / "verdicts.json").write_text(json.dumps(verdicts, indent=1, ensure_ascii=False))
    shutil.rmtree(work)


# ---------------------------------------------------------------- arithmetic

def spread(groups: list[list[float]]) -> tuple[float, int]:
    """Standard deviation within groups, pooled, and its degrees of freedom."""
    df = sum(len(g) - 1 for g in groups)
    return (math.sqrt(sum((x - statistics.mean(g)) ** 2 for g in groups for x in g) / df), df) if df else (float("nan"), 0)


def shared(a: list, b: list) -> tuple[float, float]:
    """How much of the shorter and of the longer of two quotations is the same place in the text."""
    size = [sum(part[0][1] - part[0][0] for part in q) for q in (a, b)]
    both = sum(max([min(e, f) - max(c, d) for c, e in part for other in b for d, f in other] + [0]) for part in a)
    return both / min(size), both / max(size)


def agreed(verdicts: list[dict], text: str) -> tuple[list[dict], list[dict]]:
    """Faults that most judges of one answer point at, and the others. Judges mean the same fault when their quotations are the same place in the
    text: half of the shorter one, or, when they call it different kinds, half of the longer one. Two faults of one judge are never one."""
    found: list[list[tuple[int, dict, list]]] = []
    for i, v in enumerate(verdicts):
        mine = [(f, places(f["quote"], text)) for f in v["faults"]]
        fits = []
        for m, (f, at) in enumerate(mine):
            for n, group in enumerate(found):
                for _, g, there in group:
                    (short, long), same = shared(at, there), f["kind"] == g["kind"]
                    if (short if same else long) >= 0.5:
                        fits.append((same, short + long, m, n))
        taken: set = set()
        for _, _, m, n in sorted(fits, reverse=True):
            if ("mine", m) not in taken and ("group", n) not in taken:
                taken |= {("mine", m), ("group", n)}
                found[n].append((i, *mine[m]))
        found += [[(i, *mine[m])] for m in range(len(mine)) if ("mine", m) not in taken]
    kind = lambda g: max(KINDS, key=[f["kind"] for _, f, _ in g].count)                   # noqa: E731
    return tuple([{**g[0][1], "kind": kind(g), "judges": len(g)} for g in found if (len(g) * 2 > len(verdicts)) == want] for want in (True, False))


def table(out: Path, price: dict[str, float]) -> None:
    record, verdicts = (json.loads((out / f).read_text()) for f in ("record.json", "verdicts.json"))
    rows = []
    for x in record["answers"]:
        mine = [v for v in verdicts if v["dir"] == x["dir"]]
        if mine:
            points, (sure, doubtful) = [sum(v["points"].values()) for v in mine], agreed(mine, words_of(product(out, x, record)))
            rows.append({**{k: x[k] for k in ("case", "arm", "run", "opened", "usd", "seconds", "dir")}, "of": len(mine[0]["points"]), "points": points, "faults": sure, "doubtful": doubtful,
                         "left": statistics.mean(points) - sum(price[f["kind"]] for f in sure), "use": [v["use"] for v in mine], "repair": [v.get("repair", "") for v in mine]})
    (out / "scores.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False))
    mean = statistics.mean
    planned = record["runs"]
    print(f"\n{'case':22}{'arm':9}{'answered':>9}{'points':>12}{'invented':>10}{'beyond':>8}{'wrong':>7}{'left':>7}{'as it is':>10}{'redo':>6}{'usd':>7}")
    cases, arms = sorted(record["cases"]), [x for x in ARMS if x in record["arms"]]
    full = {(c, x): sum(k["answered"] and (k["case"], k["arm"]) == (c, x) for k in record["answers"]) for c in cases for x in arms}
    for case in cases:
        for arm in arms:
            g = [r for r in rows if (r["case"], r["arm"]) == (case, arm)]
            print(f"{case[:21]:22}{arm:9}{f'{full[case, arm]} of {planned}':>9}", end="" if g else "   nothing to judge\n")
            if g:
                n = sum(len(r["use"]) for r in g)
                print(f"{mean(mean(r['points']) for r in g):>8.2f}/{g[0]['of']:<3}" + "".join(f"{mean(sum(f['kind'] == k for f in r['faults']) for r in g):>{w}.1f}" for k, w in zip(KINDS, (10, 8, 7)))
                      + f"{mean(r['left'] for r in g):>7.2f}{sum(u == USE[0] for r in g for u in r['use']):>7}/{n:<2}{sum(u == USE[2] for r in g for u in r['use']):>3}/{n:<2}{mean(r['usd'] or 0 for r in g):>7.2f}")
    each = {(c, x): [r["left"] for r in rows if (r["case"], r["arm"]) == (c, x)] for c in cases for x in arms}
    print("\nSessions that ended with an answer: " + ", ".join(f"{x} {sum(full[c, x] for c in cases)} of {planned * len(cases)}" for x in arms) + ".")
    (runs, dr), (judges, dj) = spread([g for g in each.values() if len(g) > 1]), spread([r["points"] for r in rows if len(r["points"]) > 1])
    if dr:
        print(f"Spread between runs of one arm: {runs:.2f} points of what is left (standard deviation).")
    if dj:
        named = [sum(len(r[k]) for r in rows) for k in ("faults", "doubtful")]
        print(f"Spread between judges of one answer: {judges:.2f} points. Of {sum(named)} faults named, {named[0]} by most judges; only these cost points.")
    counts, compared = {len(r["points"]) for r in rows}, 0
    if len(counts) > 1:
        print(f"Not every answer has as many verdicts as the others ({min(counts)} to {max(counts)}), and with fewer a fault of one judge costs sooner.")
    for i, x in enumerate(arms):
        for y in arms[i + 1:]:
            both = [c for c in cases if each.get((c, x)) and each.get((c, y))]
            groups = [each[c, k] for c in both for k in (x, y)]
            sd, df = spread([g for g in groups if len(g) > 1])
            diff = sum(mean(each[c, y]) - mean(each[c, x]) for c in both) / max(1, len(both))
            compared += bool(both)
            of = f"points a case, mean of {len(both)} case(s)" if len(both) > 1 else "points"
            if df and not sd:
                print(f"{y} minus {x}: {diff:+.2f} {of}. The runs of each arm came out alike, so nothing can be said about chance" + ("" if diff else "; no difference seen"))
            elif df:
                half = T95[min(df, 30) - 1] * sd * math.sqrt(sum(1 / len(g) for g in groups)) / len(both)
                verdict = "this trial cannot tell" if diff - half <= 0 <= diff + half else f"{y if diff > 0 else x} is ahead"
                print(f"{y} minus {x}: {diff:+.2f} {of}, 95 % interval {diff - half:+.2f} to {diff + half:+.2f}: {verdict}" + ("" if diff - half <= 0 <= diff + half else " on these cases"))
            elif not both:
                print(f"{y} minus {x}: no case in which both have an answer")
            else:
                print(f"{y} minus {x}: {diff:+.2f} {of}, one run a side, so nothing can be said about chance")
            if any(full[c, k] < planned for c in cases for k in (x, y)):
                print("    That is of the answered sessions only. If one arm broke off more often, it is not better for it.")
    if compared > 1:
        print(f"{compared} comparisons were made, so one that is ahead by chance is likelier than one in twenty.")
    for x in record["answers"]:
        if not x["answered"]:
            print(f"no answer: {x['case']} {x['arm']} {x['run']} ({str(x['error'])[:80]})")
        elif not any(r["dir"] == x["dir"] for r in rows):
            print(f"answered and not judged: {x['case']} {x['arm']} {x['run']}")
    print(f"\nThe products: {out / 'answers'} (scores.json says which is which). Read some before you believe the table.")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("skill", nargs="?")
    p.add_argument("--case")
    p.add_argument("--arms", default="none,ours", help="of none, outside, ours, both; default none,ours")
    p.add_argument("--outside", action="append", default=[], metavar="FOLDER", help="a skill made by others, for the arms outside and both; repeatable")
    p.add_argument("--beside", action="append", default=[], metavar="SKILL", help="a further skill of this repository for the arms ours and both; repeatable")
    p.add_argument("--runs", type=int, default=3)
    p.add_argument("--judges", type=int, default=3, help="judge sessions for each answer; 0 leaves the judging out")
    p.add_argument("--model")
    p.add_argument("--judge-model")
    p.add_argument("--shell", action="store_true", help="let the sessions run programs, inside the sandbox")
    p.add_argument("--parallel", type=int, default=6)
    p.add_argument("--minutes", type=int, default=20, help="longest time for one session")
    p.add_argument("--max-usd", type=float, help="stop starting sessions of an arm once this is spent")
    p.add_argument("--price", default="", metavar="KIND=N,...", help="what a fault costs, e.g. invented=2,beyond=1,wrong=1")
    p.add_argument("--out")
    p.add_argument("--judge", metavar="DIR", help="judge the answers in DIR and print the table")
    a = p.parse_args()
    try:
        price = {**KINDS, **{k: float(v) for k, v in (x.split("=") for x in a.price.split(",") if x)}}
        assert set(price) == set(KINDS)
    except (ValueError, AssertionError):
        p.error("--price takes invented, beyond and wrong, each with a number")
    if shutil.which("claude") is None:
        sys.exit("the `claude` command was not found")
    if not a.skill and not a.judge:
        p.error("name a skill, or use --judge DIR")
    out = run(a) if a.skill else Path(a.judge).resolve()
    if a.judges:
        judge(out, a)
        table(out, price)


if __name__ == "__main__":
    main()
