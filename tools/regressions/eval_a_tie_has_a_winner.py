"""run_eval.py: every run of both arms gets full marks, and the table says that the arm without the skill is ahead; three runs alike give an interval without any width."""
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

full, less = [((1, 1), [])], [((1, 0.5), [])]
tie = told(run_eval.table, trial([("none", "a")] * 3 + [("ours", "a")] * 3, [full] * 6, 3), run_eval.KINDS)
same = told(run_eval.table, trial([("none", "a")] * 2 + [("ours", "a")] * 2, [less] * 2 + [full] * 2, 2), run_eval.KINDS)
line = [x for x in (tie + same).splitlines() if x.startswith("ours minus none")]
verdict(not any("ahead" in x for x in line) and len(line) == 2, "no arm is ahead in a tie, and runs that do not differ at all give no interval", "\n".join(line))
