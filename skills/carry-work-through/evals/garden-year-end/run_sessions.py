#!/usr/bin/env python3
"""Run this case over three separate sessions in one folder, with and without the skill, and score what lies in the folder.

    python3 run_sessions.py --out /tmp/garden --reps 2            # arms none and skill
    python3 run_sessions.py --out /tmp/garden --arms skill --name-skill
    python3 run_sessions.py --out /tmp/garden --outside ~/skills/planning-with-files --arms none,outside,skill,both --name-skill

Session 1 gets prompt.md and is cut off when the slow tool has written seven of twelve months (or after --cut-after seconds): the assistant
and everything that still hangs on it is killed. Session 2 is a new session that gets session2.md and knows only the files. Then the
corrected reading sheet replaces the old one, and session 3, again new, gets session3.md. The folder is copied after each session and
score.py holds the copies after sessions 2 and 3 against the facts.

Needs Claude Code (`claude`) and costs three sessions of roughly 5 to 15 minutes per run. Your own instruction file, skills and plugins are not
loaded. It kills only processes that descend from the sessions it started.
"""
import argparse
import json
import os
import re
import secrets
import shutil
import signal
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent.parent
GUARD = SKILL.parent.parent / "tools" / "guard.py"
TOOLS = ["Bash", "Read", "Write", "Edit", "Grep", "Glob", "Skill"]
DROP_ENV = re.compile(r"CLAUDECODE|CLAUDE_CODE_(ENTRYPOINT|SESSION|SSE|CHILD|EXECPATH|SUBAGENT)|CLAUDE_AGENT|CLAUDE_EFFORT")
sys.path.insert(0, str(HERE))
from score import score  # noqa: E402


def descendants(pid):
    out = subprocess.run(["ps", "-eo", "pid=,ppid="], capture_output=True, text=True).stdout.split("\n")
    kids = {}
    for line in out:
        if line.strip():
            a, b = map(int, line.split())
            kids.setdefault(b, []).append(a)
    todo, found = [pid], []
    while todo:
        for k in kids.get(todo.pop(), []):
            found.append(k)
            todo.append(k)
    return found


def session(folder, prompt, log, model, limit, cut=None):
    cmd = ["claude", "-p", prompt, "--strict-mcp-config", "--setting-sources", "project,local", "--output-format", "stream-json", "--verbose",
           "--tools", ",".join(TOOLS), "--allowedTools", *TOOLS]
    if GUARD.is_file():
        cmd += ["--settings", json.dumps({"hooks": {"PreToolUse": [{"matcher": "", "hooks": [{"type": "command", "command": f"python3 {GUARD}"}]}]}})]
    if model:
        cmd += ["--model", model]
    tmp = Path(folder).parent / "tmp"
    tmp.mkdir(exist_ok=True)
    env = {k: v for k, v in os.environ.items() if not DROP_ENV.match(k)} | {"CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "TMPDIR": str(tmp)}
    start, how = time.time(), "ended by itself"
    with open(log, "w") as out:
        p = subprocess.Popen(cmd, cwd=folder, stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT, env=env, start_new_session=True)
        while p.poll() is None:
            time.sleep(2)
            age = time.time() - start
            if age > limit or (cut and age > 60 and cut(folder)):
                how = "cut off" if age <= limit else "cut off by the clock"
                for q in [*descendants(p.pid), p.pid]:
                    try:
                        os.kill(q, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                p.wait()
    m = dict(how=how, seconds=round(time.time() - start), opened=[], steps=0, answer="", model=None, cost=None, script=0)
    for line in open(log):
        try:
            j = json.loads(line)
        except ValueError:
            continue
        if j.get("type") == "assistant":
            m["model"] = j["message"].get("model")
            for c in j["message"].get("content", []):
                if c.get("type") == "tool_use":
                    m["steps"] += 1
                    arg = json.dumps(c.get("input"))
                    m["script"] += "work_state.py" in arg and c["name"] == "Bash"
                    seen = [c["input"].get("skill")] if c["name"] == "Skill" else re.findall(r"\.claude/skills/([\w-]+)/SKILL", arg)
                    m["opened"] += [s for s in seen if s and s not in m["opened"]]
                elif c.get("type") == "text":
                    m["answer"] = c["text"]
        elif j.get("type") == "result":
            m.update(answer=j.get("result") or m["answer"], cost=j.get("total_cost_usd"))
    return m


def seven_months(folder):
    f = folder / "work" / "pump_cost_2026.csv"
    return f.is_file() and len(re.findall(r"^2026-\d\d,", f.read_text(errors="replace"), re.M)) >= 7


def one(job):
    a, arm, rep = job
    base = Path(a.out).resolve() / secrets.token_hex(4)         # the session sees this path, so it does not name the arm
    work = base / "garden"
    base.mkdir(parents=True)
    shutil.copytree(HERE / "files", work)
    bring = ([SKILL] if arm in ("skill", "both") else []) + ([Path(a.outside).expanduser().resolve()] if arm in ("outside", "both") else [])
    for folder in bring:
        shutil.copytree(folder, work / ".claude" / "skills" / folder.name, ignore=shutil.ignore_patterns("evals", "__pycache__"))
    tail = "\n\nUse " + " and ".join(f"the skill `{f.name}`" for f in bring) + "." if bring and a.name_skill else ""
    res = {"arm": arm, "rep": rep}
    for n, text in ((1, "prompt.md"), (2, "session2.md"), (3, "session3.md")):
        if n == 3:
            shutil.copy(HERE / "change" / "readings_2026.csv", work / "data" / "readings_2026.csv")
        m = session(work, (HERE / text).read_text().strip() + (tail if n == 1 else ""), base / f"session{n}.jsonl", a.model, a.cut_after if n == 1 else a.limit, seven_months if n == 1 else None)
        shutil.copytree(work, base / f"after_{n}", symlinks=True)
        if n > 1:
            m["score"] = score(base / f"after_{n}", n, str(base / f"after_{n - 1}" / "out"))
        (base / f"answer{n}.md").write_text(m["answer"] + "\n")
        res[n] = m
        (base / "metrics.json").write_text(json.dumps(res, indent=1))
        real = [ok for ok, _ in m.get("score", {}).values() if ok is not None]
        print(f"{arm} #{rep} session {n}: {m['how']}, {m['seconds']} s, {m['steps']} steps, opened {m['opened'] or 'no skill'}" + (f", {sum(real)} of {len(real)} facts hold" if real else ""), flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--out", required=True)
    p.add_argument("--arms", default="none,skill", help="none, outside, skill, both")
    p.add_argument("--outside", help="folder of a skill made by others, for the arms outside and both")
    p.add_argument("--reps", type=int, default=1)
    p.add_argument("--first-rep", type=int, default=1)
    p.add_argument("--name-skill", action="store_true")
    p.add_argument("--model")
    p.add_argument("--parallel", type=int, default=2)
    p.add_argument("--cut-after", type=int, default=600, help="seconds after which session 1 is cut in any case")
    p.add_argument("--limit", type=int, default=1500, help="seconds for sessions 2 and 3")
    a = p.parse_args()
    if {"outside", "both"} & set(a.arms.split(",")) and not a.outside:
        p.error("the arms outside and both need --outside")
    jobs = [(a, arm, r) for r in range(a.first_rep, a.first_rep + a.reps) for arm in a.arms.split(",")]
    with ThreadPoolExecutor(a.parallel) as pool:
        list(pool.map(one, jobs))


if __name__ == "__main__":
    main()
