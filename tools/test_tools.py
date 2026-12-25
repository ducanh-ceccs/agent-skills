#!/usr/bin/env python3
"""Checks of run_eval.py and guard.py, with a stand-in for the `claude` command, so no session is started. Run: python3 tools/test_tools.py"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
STAND_IN = r"""#!/usr/bin/env python3
import json, os, re, subprocess, sys
from pathlib import Path
prompt, here, how = sys.argv[sys.argv.index("-p") + 1], Path.cwd(), os.environ.get("HOW", "")
if "verdict.json" in prompt:
    letters = re.findall(r"\b[A-Z]\b", prompt.split("one folder per answer: ")[1].split(".")[0])
    if not (how == "no verdict" and "two" in here.name):
        met = "yes" if how == "odd verdict" and "two" in here.name else 1
        Path("verdict.json").write_text(json.dumps({"points": {"1": {x: met for x in letters}}, "errors": {}}))
    print(json.dumps({"type": "result", "result": "judged"}))
elif how == "skill fails" and here.name.startswith("skill"):
    print(json.dumps({"type": "result", "result": "", "is_error": True}))
    sys.exit(1)
else:
    hook = json.loads(sys.argv[sys.argv.index("--settings") + 1])["hooks"]["PreToolUse"][0]["hooks"][0]["command"]
    r = subprocess.run(hook, shell=True, input=json.dumps({"tool_input": {"command": "cat notes.md"}}), text=True)
    print(json.dumps({"type": "result", "result": f"the guard ended with {r.returncode}", "total_cost_usd": 0.1, "duration_ms": 1000, "num_turns": 1}))
"""


def scores(d: Path) -> None:
    repo = d / "a repository"                       # with a space, which the hook has to survive
    shutil.copytree(TOOLS, repo / "tools", ignore=shutil.ignore_patterns("__pycache__"))
    for case in ("one", "two"):
        e = repo / "skills" / "demo" / "evals" / case
        (e / "files").mkdir(parents=True)
        (e / "files" / "a.txt").write_text("1")
        (e / "prompt.md").write_text("do it")
        (e / "expected.md").write_text("- a point")
    (repo / "skills" / "demo" / "SKILL.md").write_text("---\nname: demo\ndescription: x\n---\n")
    (d / "bin").mkdir()
    (d / "bin" / "claude").write_text(STAND_IN)
    (d / "bin" / "claude").chmod(0o755)

    def run(*args, how=""):
        r = subprocess.run([sys.executable, str(repo / "tools" / "run_eval.py"), *args], cwd=d, capture_output=True, text=True,
                           env={**os.environ, "HOW": how, "PATH": f"{d / 'bin'}{os.pathsep}{os.environ['PATH']}"})
        return r.returncode, r.stdout + r.stderr
    code, out = run("demo", "--out", "plain")
    assert code == 0 and out.count("1.0/1") == 4, out
    assert (d / "plain/demo/one/none_1/answer.md").read_text() == "the guard ended with 0\n"
    # Scoring again after a verdict was missing; a verdict of another shape loses only its own case.
    run("demo", "--out", "again", how="no verdict")
    code, out = run("--judge", "again")
    assert code == 0 and out.count("1.0/1") == 4, out
    code, out = run("demo", "--out", "odd", how="odd verdict")
    assert code == 0 and out.count("1.0/1") == 2 and "no usable verdict for demo__two" in out, out
    # A session that failed is no answer with zero points. Every one of many answers is scored, or it is refused before it costs anything.
    code, out = run("demo", "--case", "one", "--out", "failed", how="skill fails")
    assert "0.0/1" not in out and "no answer, so not scored: demo/one/skill_1 (exit 1)" in out, out
    code, out = run("demo", "--case", "one", "--reps", "7", "--out", "many")
    assert out.count("1.0/1") == 14, out
    assert run("demo", "--reps", "14", "--out", "more")[0] and not (d / "more").exists()
    code, out = run("demmo")
    assert code and "no cases for 'demmo'" in out, out


def fence(d: Path) -> None:
    run, other = d / "case" / "none_1", d / "case" / "skill_1"
    (run / "files").mkdir(parents=True)
    (run / "files" / "x.md").write_text("1")
    other.mkdir()
    (other / "answer.md").write_text("1")

    def asks(tool_input, cwd=run):
        r = subprocess.run([sys.executable, str(TOOLS / "guard.py")], input=json.dumps({"cwd": str(cwd), "tool_input": tool_input}), capture_output=True, text=True,
                           env={**os.environ, "CLAUDE_PROJECT_DIR": str(run)})
        return r.returncode
    for command in ("cat ../skill_1/answer.md", "cat files/../../skill_1/answer.md", "ls ..", f"cat {other}/answer.md", "cat ~/notes.md", "cat /etc/hostname", "cat $HOME/x"):
        assert asks({"command": command}) == 2, command
    assert asks({"file_path": "../skill_1/answer.md"}) == 2
    for command in ("cat files/x.md", "cd files && cat ../files/x.md", "awk '/total/ {print}' files/x.md", "sed -n '/a/,/b/p' files/x.md", "echo 1...2 a..b",
                    f"cat {run}/files/x.md", "ls /usr/bin > /dev/null"):
        assert asks({"command": command}) == 0, command
    assert asks({"command": "cat ../files/x.md"}, cwd=run / "files") == 0


if __name__ == "__main__":
    for part in (scores, fence):
        with tempfile.TemporaryDirectory() as tmp:
            part(Path(tmp).resolve())
    print("run_eval.py, guard.py: all checks passed")
