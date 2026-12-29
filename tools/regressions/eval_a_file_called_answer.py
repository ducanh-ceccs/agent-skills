"""run_eval.py: the session wrote a file answer.md; the judge gets it in place of the last message, which nobody reads."""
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

out = trial([("ours", "The last message, with a warning.")], [[]], 1, {"answer.md": b"The file."})
seen = []
def look(cases, skills, keep, **k):
    seen.extend("".join(p.read_text() for p in sorted((room / "product").rglob("*")) if p.is_file()) for _, room in cases.values())
    return {}
run_eval.sessions = look
told(run_eval.judge, out, argparse.Namespace(judges=1, judge_model=None, parallel=2))
verdict(seen and "The last message" in seen[0] and "The file." in seen[0], "the judge sees both", seen)
