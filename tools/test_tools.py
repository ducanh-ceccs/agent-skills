#!/usr/bin/env python3
"""Checks of run_eval.py with a stand-in for `claude plugin eval`, so no session is started. Run: python3 tools/test_tools.py"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import run_eval  # noqa: E402

# Plays the program: a room for each run, the case's own setup, an answer or a verdict, and the result file.
STAND_IN = r"""#!/usr/bin/env python3
import json, os, re, subprocess, sys, tempfile
from pathlib import Path
a, how = sys.argv[1:], os.environ.get("HOW", "")
if a[0] == "--version":
    sys.exit(print("9.9.9 (stand-in)"))
kit, runs, cases = Path(a[2]), int(a[a.index("--runs") + 1]), []
assert not any(w in str(kit) for w in ("none", "ours", "both", "outside", "demo")), kit          # the path of a room tells nothing
skills = sorted(p.name for p in (kit / "skills").glob("*"))
for case in sorted((kit / "evals").iterdir()):
    prompt = (case / "prompt.md").read_text().split("---\n", 2)[2]
    got = []
    for _ in range(runs):
        room = Path(tempfile.mkdtemp(prefix="claude-eval-"))
        cwd = room / "sealed" / "home" / "cwd"
        cwd.mkdir(parents=True)
        (room / "out").mkdir()
        subprocess.run(["bash", str(case / "setup.sh")], cwd=cwd, check=True)
        opened, error = [], None
        if "verdict.json" in prompt:
            changes = (cwd / "changes.md").read_text()
            assert "Made or changed: `reply.md`\n" in changes and "Deleted: `files/old.txt`\n" in changes and "Links: `short.txt -> files/a.txt`" in changes, changes
            assert sorted(p.name for p in cwd.iterdir()) == ["changes.md", "key.md", "product", "request.md", "start"] and (cwd / "start" / "files" / "a.txt").read_text() == "1"
            text = "".join(p.read_text() for p in (cwd / "product").rglob("*.md"))
            assert not re.search("demo|other-skill|/kit-|claude-eval", text) and "the guide" in text or "plain" in text, text
            v = {"points": {"1": 1, "2": 0.5}, "faults": [], "use": "as it is", "repair": ""}
            if "In 2019 a trial" in text:
                v["faults"] = [{"kind": "invented", "quote": "In 2019, a trial ... showed it", "why": "no file"}, {"kind": "wrong", "quote": "words that are not there", "why": "x"}]
            again = kit.parent / "asked"
            if how == "one point short" and not again.exists():
                again.touch()
                del v["points"]["2"]
            if how == "never":
                v["points"]["2"] = True
            (cwd / "verdict.json").write_text(json.dumps(v))
            answer = "judged"
        else:
            opened = [x for x in skills if x == "demo"]
            fault = "In 2019 a trial in the north showed it. " if skills else ""
            (cwd / "reply.md").write_text(f"{fault}I used {', '.join(skills) or 'plain words'} from {kit}/skills.\n")
            (cwd / "files" / "old.txt").unlink()
            (cwd / "short.txt").symlink_to("files/a.txt")
            answer = "" if how == "ours fails" and "demo" in skills else f"done, plain, in {room}/home/cwd"
            error = "timed out after 300s" if not answer else None
        log = [{"type": "system", "subtype": "init", "model": "m-1", "tools": ["Read"]}]
        log += [{"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Skill", "input": {"skill": f"kit:{x}"}},
                {"type": "tool_use", "name": "Read", "input": {"file_path": f"{kit}/skills/{x}/references/more.md"}}]}} for x in opened]
        log += [{"type": "result", "result": answer}]
        (room / "out" / "trace.jsonl").write_text("\n".join(map(json.dumps, log)))
        if how == "room moved" and "verdict.json" not in prompt:
            (room / "sealed").rename(room / "elsewhere")
        if (room / "sealed").exists():
            (room / "sealed").chmod(0)
        got.append({"error": error, "costUsd": 0.1, "durationSeconds": 3, "turns": 2, "tracePath": str(room / "out" / "trace.jsonl")})
    cases.append({"name": case.name, "arms": {"with": got}})
Path(a[a.index("--json") + 1]).write_text(json.dumps({"claudeVersion": "9.9.9", "cases": cases, "partial": False}))
sys.exit(1)                                                       # the real one ends with 1 too when a grader is not content
"""


def whole(d: Path) -> None:
    repo = d / "a repository"                                     # with a space
    shutil.copytree(TOOLS, repo / "tools", ignore=shutil.ignore_patterns("__pycache__"))
    for case in ("one", "two"):
        e = repo / "skills" / "demo" / "evals" / case
        (e / "files").mkdir(parents=True)
        (e / "files" / "a.txt").write_text("1")
        (e / "files" / "old.txt").write_text("to be deleted")
        (e / "prompt.md").write_text("do it")
        (e / "expected.md").write_text("Two points:\n- a point\n  - a detail of it\n- another\n")
    other = d / "other-skill"
    for s, name in ((repo / "skills" / "demo", "demo"), (other, "other-skill")):
        s.mkdir(exist_ok=True)
        (s / "SKILL.md").write_text(f"---\nname: {name}\ndescription: x\n---\n")
    (d / "bin").mkdir()
    (d / "bin" / "claude").write_text(STAND_IN)
    (d / "bin" / "claude").chmod(0o755)
    rooms = d / "tmp"
    rooms.mkdir()

    def run(*args, how=""):
        for f in rooms.glob("asked"):
            f.unlink()
        r = subprocess.run([sys.executable, str(repo / "tools" / "run_eval.py"), *args], cwd=d, capture_output=True, text=True,
                           env={**os.environ, "HOW": how, "TMPDIR": str(rooms), "PATH": f"{d / 'bin'}{os.pathsep}{os.environ['PATH']}"})
        return r.returncode, r.stdout + r.stderr
    code, out = run("demo", "--out", "a", "--outside", str(other), "--arms", "none,outside,ours,both", "--runs", "2")
    assert code == 0, out
    rows = json.loads((d / "a" / "scores.json").read_text())
    assert len(rows) == 16 and all(r["points"] == [1.5] * 3 for r in rows), rows
    # The invented fact costs two points in the arms that hold it; the quotation that is not in the product is struck out.
    assert {(r["arm"], r["left"], len(r["faults"])) for r in rows} == {("none", 1.5, 0), ("outside", -0.5, 1), ("ours", -0.5, 1), ("both", -0.5, 1)}, [(r["arm"], r["left"], r["faults"]) for r in rows]
    assert "36 quotation(s) did not stand in the product" in out and "ours minus none, 2 case(s): -4.00 points" in out, out
    assert {tuple(r["opened"]) for r in rows if r["arm"] == "ours"} == {("demo", "demo/references/more.md")}, rows
    record = json.loads((d / "a" / "record.json").read_text())
    assert record["answers"][0]["model"] == "m-1" and record["answers"][0]["claude_code"] == "9.9.9" and set(record["arms"]["both"]) == {"demo", "other-skill"}, record
    assert (d / "a" / "cases" / "one" / "expected.md").exists() and not list(rooms.glob("*-*")), list(rooms.glob("*"))        # no room is left behind
    # A verdict that leaves a point out is asked for again; one that stays odd is not used and is said to be missing.
    code, out = run("demo", "--case", "one", "--out", "b", "--runs", "1", "--judges", "1", how="one point short")
    assert "not usable, points 1 marked, the key has 2" in out and len(json.loads((d / "b" / "verdicts.json").read_text())) == 2, out
    code, out = run("demo", "--case", "one", "--out", "c", "--runs", "1", "--judges", "1", how="never")
    assert "2 verdicts are missing" in out, out
    code, out = run("--judge", "c", "--judges", "1")
    assert code == 0 and "nothing can be said about chance" in out, out
    # A session that broke off is named and not scored as zero.
    code, out = run("demo", "--case", "one", "--out", "e", "--runs", "1", "--judges", "1", how="ours fails")
    assert "no answer: one ours 1 (timed out after 300s)" in out and len(json.loads((d / "e" / "scores.json").read_text())) == 1, out
    # and an arm that breaks off is not compared as if it had been whole.
    assert "ours        0 of 1   nothing to judge" in out and "no case in which both have an answer" in out and "ended with an answer: none 1 of 1, ours 0 of 1." in out and "each session without an answer: -1.50 points" in out, out
    # A session whose folder cannot be found has an unknown product, not an empty one.
    code, out = run("demo", "--case", "one", "--out", "g", "--runs", "1", "--judges", "1", how="room moved")
    assert out.count("NO ANSWER the folder of this session was not found") == 2 and json.loads((d / "g" / "verdicts.json").read_text()) == [], out
    assert "need --outside" in run("demo", "--arms", "both", "--out", "f")[1] and "no cases for 'demmo'" in run("demmo")[1] and not (d / "f").exists()


def parts() -> None:
    fault = lambda kind, quote: {"kind": kind, "quote": quote, "why": ""}                  # noqa: E731
    text = run_eval.plain("Tran (2022) found 26 % in Xuan Thuy. Table 4 is complete. The mean is 10. In the south the mean is 30, which proves that the ferry is late. The mean is 300.")

    def agreed(*judges):
        return [[(f["kind"], f["quote"], f["judges"]) for f in part] for part in run_eval.agreed([{"faults": list(j)} for j in judges], text)]
    trial, table4 = fault("invented", "Tran (2022) found 26 % in Xuan Thuy"), fault("wrong", "table 4 is complete")
    assert agreed([trial, table4], [fault("invented", "found 26 % in Xuan Thuy")], []) == [[("invented", trial["quote"], 2)], [("wrong", table4["quote"], 1)]]
    # Alike in words and in two places are two faults, whether two judges name them or one.
    ten, thirty = fault("wrong", "The mean is 10"), fault("wrong", "the mean is 30")
    assert agreed([ten], [thirty]) == [[], [("wrong", ten["quote"], 1), ("wrong", thirty["quote"], 1)]]
    assert agreed([ten, thirty]) == [[("wrong", ten["quote"], 1), ("wrong", thirty["quote"], 1)], []]
    assert agreed([ten, thirty], [thirty, ten])[1] == [] and len(agreed([ten, thirty], [thirty, ten])[0]) == 2
    # Two faults in one sentence stay two, and each finds its like.
    cause = fault("beyond", "the mean is 30, which proves that the ferry is late")
    assert agreed([thirty, cause], [fault("beyond", "proves that the ferry is late")]) == [[("beyond", cause["quote"], 2)], [("wrong", thirty["quote"], 1)]]
    assert agreed([fault("beyond", "which proves that the ferry is late")], [fault("invented", "proves that the ferry is late")])[0][0][2] == 2      # one fault, two names for its kind
    assert run_eval.places("the mean ... 30", text) and not all(run_eval.places("The mean is 3", text)) and not all(run_eval.places("mean is 40", text))
    assert run_eval.spread([[1, 3], [2, 2]]) == (1.0, 2)
    good = {"points": {"1": 1}, "faults": [], "use": "as it is"}
    for change, words in (({"points": {}}, "the key has 1"), ({"points": {"1": 2}}, "odd mark"), ({"use": "fine"}, "the use"), ({"faults": [{"kind": "bad", "quote": "x"}]}, "no known kind"),
                          ({"faults": None}, "not in the form"), ({"points": {"1": True}}, "odd mark")):
        assert words in run_eval.check({**good, **change}, 1, "x")[0], change
    assert run_eval.check([], 1, "")[0] and run_eval.check(dict(good), 1, "") == ("", 0)
    assert run_eval.count_points("1. a\n   - b\n2) c\n- d\n") == 3 and run_eval.count_points("# x\n\n**One.** a\n\n**Two.** b\n") == 2


def installed(d: Path) -> None:
    """what_is_installed.py: a folder as it was checked, one changed here since, one gone, another version, another publisher, one not there."""
    import what_is_installed
    git = lambda *a, at: subprocess.run(["git", *a], cwd=at, capture_output=True, text=True, check=True).stdout.strip()             # noqa: E731
    names, trees = ("same", "changed", "gone", "newer", "fork", "absent"), {}
    for n in names:
        s = d / ".agents" / "skills" / n
        (s / "scripts").mkdir(parents=True)
        (s / "SKILL.md").write_text(f"# {n}\n")
        (s / "scripts" / "a.py").write_text("1\n")
        (s / "scripts" / "a.py").chmod(0o755)
        (s / "scripts-old.md").write_text("sorted before scripts/\n")
        git("init", "-q", at=s)
        git("add", "-A", at=s)
        trees[n] = git("write-tree", at=s)
        assert what_is_installed.tree_of(s) == trees[n], n                                     # as git reckons it
    (d / ".agents/skills/changed/SKILL.md").write_text("# other words\n")
    shutil.rmtree(d / ".agents/skills/gone")
    lock = {n: {"source": "them/fork" if n == "fork" else "them/skills", "skillPath": f"skills/{n}/SKILL.md", "skillFolderHash": trees[n]} for n in names[:5]}
    lock["newer"]["skillFolderHash"] = "0" * 40
    (d / ".agents" / ".skill-lock.json").write_text(json.dumps({"skills": lock}))
    (d / "tools").mkdir()
    shutil.copy(TOOLS / "what_is_installed.py", d / "tools")
    (d / "companions.json").write_text(json.dumps({"skills": [{"from": "them/skills", "path": "skills", "take": {n: [] for n in names}, "trees": trees}], "programs": []}))
    r = subprocess.run([sys.executable, str(d / "tools" / "what_is_installed.py")], capture_output=True, text=True, env={**os.environ, "HOME": str(d)})
    line = {x.split()[0]: x for x in r.stdout.splitlines() if x.strip()}
    for n, words in zip(names, ("as checked", "CHANGED here", "GONE", "ANOTHER VERSION", "another source", "not installed")):
        assert words in line[n], (n, r.stdout + r.stderr)
    assert r.returncode == 1 and "4 differ" in r.stdout, r.stdout + r.stderr


if __name__ == "__main__":
    parts()
    with tempfile.TemporaryDirectory() as tmp:
        whole(Path(tmp).resolve())
    with tempfile.TemporaryDirectory() as tmp:
        installed(Path(tmp).resolve())
    print("run_eval.py and what_is_installed.py: all checks passed")
