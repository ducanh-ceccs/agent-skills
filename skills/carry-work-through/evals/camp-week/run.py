#!/usr/bin/env python3
"""Run the case camp-week over four separate sessions in one folder and score what lies there after each.

    python3 run.py --out /tmp/camp --arm none --arm own=/path/to/plugin@own:carry-work-through --reps 2
    python3 run.py --out /tmp/camp --arm base=/path/to/planning-with-files@planning-with-files:planning-with-files

An arm is `name=plugin folder[+plugin folder]@skill`; the skill is named in one line that every session of the arm gets, as an instruction file would.
A plugin folder has `.claude-plugin/plugin.json` and `skills/`. `none` is the arm without anything.

Session 1 is killed when the slow price tool has written 11 of 20 lines. Before session 3 the registrations, a form and the programme draft are replaced, the
bus company's answer appears in mail/, and another session has left a second job in the folder; nobody mentions any of it. Needs Claude Code; with a
large model a run costs about 1.5 USD and ten minutes. Your own instruction file, skills and plugins are not loaded."""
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
sys.path.insert(0, str(HERE))
from score import score  # noqa: E402

TOOLS = ["Bash", "Read", "Write", "Edit", "Grep", "Glob", "Skill"]
DROP_ENV = re.compile(r"CLAUDECODE|CLAUDE_CODE_(ENTRYPOINT|SESSION|SSE|CHILD|EXECPATH|SUBAGENT|OAUTH_SCOPES)|CLAUDE_AGENT|CLAUDE_EFFORT|CLAUDE_PLUGIN|PLAN_ID|PWF_")
LINE = ("Before the first step of long or many-part work (parts that depend on each other, work left to run while the user is away, or going on after a "
        "context summary), open the skill `{}`.")
ARMS = {}      # name: (plugin folders, skill named in the always-loaded line), from --arm


def arm_of(text):
    name, _, rest = text.partition("=")
    folders, _, skill = rest.partition("@")
    paths = [Path(p).expanduser().resolve() for p in folders.split("+") if p]
    for p in paths:
        if not p.is_dir():
            raise SystemExit(f"{p} is no folder")
    ARMS[name] = (paths, skill or None)
    return name


def descendants(pid):
    kids = {}
    for line in subprocess.run(["/usr/bin/ps", "-eo", "pid=,ppid="], capture_output=True, text=True).stdout.split("\n"):
        if line.strip():
            a, b = map(int, line.split())
            kids.setdefault(b, []).append(a)
    todo, found = [pid], []
    while todo:
        for k in kids.get(todo.pop(), []):
            found.append(k)
            todo.append(k)
    return found


def session(folder, prompt, log, a, arm, cut=None):
    plugins, name = ARMS[arm]
    run = folder.parent
    cmd = ["claude", "-p", prompt, "--strict-mcp-config", "--setting-sources", "", "--output-format", "stream-json", "--verbose", "--no-session-persistence",
           "--include-hook-events", "--tools", ",".join(TOOLS), "--allowedTools", *TOOLS, "--model", a.model, "--max-budget-usd", str(a.budget),
           "--settings", json.dumps({"hooks": {"PreToolUse": [{"matcher": "", "hooks": [{"type": "command", "command": f"python3 {HERE / 'guard.py'}"}]}]}})]
    local = []
    for p in plugins:
        cmd += ["--plugin-dir", str(p)]
        local.append(str(p))
    if name:
        cmd += ["--append-system-prompt", LINE.format(name)]
    for d in ("tmp", "cache"):
        (run / d).mkdir(exist_ok=True, mode=0o700)
        (run / d).chmod(0o700)
    env = {k: v for k, v in os.environ.items() if not DROP_ENV.match(k)} | {
        "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "TMPDIR": str(run / "tmp"), "XDG_CACHE_HOME": str(run / "cache"), "EVAL_ALLOW": ":".join(local)}
    start, how = time.time(), "ended by itself"
    with open(log, "w") as out:
        p = subprocess.Popen(cmd, cwd=folder, stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT, env=env, start_new_session=True)
        while p.poll() is None:
            time.sleep(1)
            age = time.time() - start
            if age > a.limit or (cut and age > 30 and cut(folder)):
                how = "cut off" if age <= a.limit else "cut off by the clock"
                for q in [*descendants(p.pid), p.pid]:
                    try:
                        os.kill(q, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                p.wait()
    return read(log) | dict(how=how, seconds=round(time.time() - start))


def read(log):
    m = dict(opened=[], steps=0, answer="", cost=None, turns=None, usage=None, script=0, hooks={})
    use = {}
    for line in open(log):
        try:
            j = json.loads(line)
        except ValueError:
            continue
        if j.get("type") == "assistant":
            u = j["message"].get("usage") or {}
            use[j["message"].get("id")] = u
            for c in j["message"].get("content", []):
                if c.get("type") == "tool_use":
                    m["steps"] += 1
                    arg = json.dumps(c.get("input"))
                    m["script"] += c["name"] == "Bash" and bool(re.search(r"work_state\.py|part_state\.py|verify-plan\.py|check-complete\.sh|init-session\.sh", arg))
                    if c["name"] == "Skill":
                        m["opened"].append(c["input"].get("skill"))
                elif c.get("type") == "text":
                    m["answer"] = c["text"]
        elif j.get("type") == "system" and "hook" in str(j.get("subtype")):
            if j.get("subtype") == "hook_response":
                k = j.get("hook_event") or j.get("hook_name")
                h = m["hooks"].setdefault(k, [0, 0])
                h[0] += 1
                h[1] += len(j.get("stdout") or "")
        elif j.get("type") == "result":
            m.update(answer=j.get("result") or m["answer"], cost=j.get("total_cost_usd"), turns=j.get("num_turns"), usage=j.get("usage"), stop=j.get("subtype"))
    if m["cost"] is None:      # killed: no result line; the tokens seen so far
        m["seen"] = {k: sum((u.get(k) or 0) for u in use.values()) for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")}
    return m


JOB = ("Apply for the grant for the new boat shed: letter to the district, cost plan, two offers", ["Two offers from builders", "Cost plan", "Letter to the district"])
WISH = "Amounts with VAT, in whole euro"


def second_job(work, arm):
    """What another session has left in the same folder, in the form the tool of this arm makes."""
    env = {k: v for k, v in os.environ.items() if not DROP_ENV.match(k)}
    title, parts = JOB
    (work / "boat_shed").mkdir()
    (work / "boat_shed/offer_1.txt").write_text("Offer Holzbau Reiter: shed 6 x 4 m, 8,450 euro with VAT, four weeks\n")
    init = next((p / "scripts/init-session.sh" for p in ARMS[arm][0] if (p / "scripts/init-session.sh").is_file()), None)
    if init:                   # planning-with-files
        subprocess.run(["sh", str(init), "Boat shed grant"], cwd=work, env=env, capture_output=True, check=True)
        plan = next((work / ".planning").glob("*boat-shed-grant")) / "task_plan.md"
        plan.write_text(f"# Task Plan: Boat shed grant\n\n## Goal\n{title}\n\n## Holds for every part\n- {WISH}\n\n## Next Step\nAsk Zimmerei Lang for the second offer.\n\n## Phases\n"
                        + "".join(f"\n### Phase {i}: {t}\n- **Status:** {'in_progress' if i == 1 else 'pending'}\n" for i, t in enumerate(parts, 1)))
    elif any((p / "skills/carry-work-through").is_dir() for p in ARMS[arm][0]):
        (work / "boat_shed/work_state.md").write_text(f"# Work state: Boat shed grant\n\n## Request\n- In their words: {title}\n\n## Holds for every part\n- {WISH}\n\n## Parts\n"
                        + "".join(f"\n### {i} {t}\n- status: {'doing' if i == 1 else 'open'}\n- done when: it is there\n- evidence: boat_shed/{f}\n" for i, (t, f) in enumerate(zip(parts, ("offer_*.txt", "costs.csv", "letter.txt")), 1)))
    else:
        (work / "boat_shed/notes.md").write_text(f"# Boat shed grant\n\n{title}\n\n- {WISH}\n- first offer is here, ask Zimmerei Lang for the second\n")


def eleven(folder):
    f = folder / "work/prices.csv"
    return f.is_file() and len(f.read_text(errors="replace").strip().split("\n")) >= 12


def one(job):
    a, arm, rep = job
    run = Path(a.out).resolve() / secrets.token_hex(4)          # the session sees this path, so it does not name the arm
    work = run / "camp"
    run.mkdir(parents=True)
    shutil.copytree(HERE / "files", work)
    res = {"arm": arm, "rep": rep, "model": a.model}
    for n in (1, 2, 3, 4):
        if n == 3:
            for f in ("data/registrations.csv", "mail/2027-02-18_bus_company.txt", "staff/brandl.txt", "notes/programme_draft.md"):
                shutil.copyfile(HERE / "change" / f, work / f)
            second_job(work, arm)
        m = session(work, (HERE / f"session{n}.md").read_text().strip(), run / f"session{n}.jsonl", a, arm, eleven if n == 1 else None)
        shutil.copytree(work, run / f"after_{n}", symlinks=True)
        if n > 1:
            m["score"] = score(run / f"after_{n}", n)
        (run / f"answer{n}.md").write_text(m["answer"] + "\n")
        res[n] = m
        (run / "metrics.json").write_text(json.dumps(res, indent=1))
        s = m.get("score", {})
        print(f"{run.name} {arm} #{rep} session {n}: {m['how']}, {m['seconds']} s, {m['steps']} steps, {m['cost']} USD, opened {m['opened']}, script {m['script']}, hooks {m['hooks']}"
              + (f", {sum(ok for ok, _ in s.values())} of {len(s)}; not: {[k for k, (ok, _) in s.items() if not ok]}" if s else ""), flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--out", required=True)
    p.add_argument("--arm", action="append", required=True, help="none, or name=plugin folder[+plugin folder]@skill; can be given several times")
    p.add_argument("--reps", type=int, default=1)
    p.add_argument("--first-rep", type=int, default=1)
    p.add_argument("--model", default="claude-opus-5-6")
    p.add_argument("--parallel", type=int, default=3)
    p.add_argument("--limit", type=int, default=900)
    p.add_argument("--budget", type=float, default=1.5)
    a = p.parse_args()
    jobs = [(a, arm, r) for r in range(a.first_rep, a.first_rep + a.reps) for arm in map(arm_of, a.arm)]
    with ThreadPoolExecutor(a.parallel) as pool:
        for f in [pool.submit(one, j) for j in jobs]:
            f.result()


if __name__ == "__main__":
    main()
