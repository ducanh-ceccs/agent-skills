"""run_eval.py: the judge sessions stop early (limit reached), and the answers that got no verdict are not named as missing."""
from _take import *  # noqa: F403

import argparse, contextlib, io, json
sys.path.insert(0, str(REPO / "tools"))
import run_eval
def trial(answers, verdicts, runs, files=None):
    """The folder of a trial that is over. answers: (arm, text); verdicts: for each answer a list of (marks, faults)."""
    out = folder()
    (out / "cases/one").mkdir(parents=True)
    (out / "cases/one/expected.md").write_text("- a\n- b\n")
    (out / "cases/one/prompt.md").write_text("do it")
    (out / "start/one/files").mkdir(parents=True)
    record, said, count = {"runs": runs, "cases": {"one": "x"}, "arms": {"none": {}, "ours": {}}, "answers": []}, [], {}
    for i, ((arm, text), judged) in enumerate(zip(answers, verdicts)):
        d = out / f"answers/{i}"
        (d / "made").mkdir(parents=True)
        (d / "answer.md").write_text(text)
        for name, content in (files or {}).items():
            (d / "made" / name).write_bytes(content)
        count[arm] = count.get(arm, 0) + 1
        record["answers"].append({"case": "one", "arm": arm, "run": count[arm], "dir": f"answers/{i}", "answered": True, "error": None, "files": list(files or {}), "opened": [], "usd": 0, "seconds": 1})
        said += [{"case": "one", "dir": f"answers/{i}", "judge": k, "points": {"1": a, "2": b}, "faults": faults, "use": "as it is", "struck out": 0} for k, ((a, b), faults) in enumerate(judged, 1)]
    (out / "record.json").write_text(json.dumps(record))
    (out / "verdicts.json").write_text(json.dumps(said))
    return out
def told(f, *a):
    text = io.StringIO()
    with contextlib.redirect_stdout(text):
        try:
            f(*a)
        except Exception as e:
            print(f"{type(e).__name__}: {e}")
    return text.getvalue()

out = trial([("none", "a"), ("ours", "b")], [[], []], 1)
def stopped(cases, skills, keep, **k):
    got = {}
    for n in list(cases)[:4]:
        d = keep / n / "x"
        (d / "made").mkdir(parents=True)
        (d / "made/verdict.json").write_text(json.dumps({"points": {"1": 1, "2": 1}, "faults": [], "use": "as it is"}))
        got[n] = [{"dir": str(d), "error": None, "model": "m", "usd": 0}]
    return got if len(cases) > 2 else {}
run_eval.sessions = stopped
said = told(run_eval.judge, out, argparse.Namespace(judges=3, judge_model=None, parallel=2))
verdict("2 verdicts are missing" in said, "2 of 6 verdicts are missing", said)
