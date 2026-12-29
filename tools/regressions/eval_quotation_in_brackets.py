"""run_eval.py: two judges quote the invented reference '[Tran 2022]'; the table breaks off, after all sessions were paid for."""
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

fault = [{"kind": "invented", "quote": "[Tran 2022]", "why": "in no file"}]
over = trial([("ours", "Mulch saves a third of the water [Tran 2022].")], [[((1, 1), fault)] * 3], 1)
out = told(run_eval.table, over, run_eval.KINDS)
rows = json.loads((over / "scores.json").read_text()) if (over / "scores.json").exists() else []
struck = run_eval.check({"points": {"1": 1}, "faults": [{"kind": "invented", "quote": "[Le 2019]", "why": ""}], "use": "as it is"}, 1, run_eval.plain("Mulch saves water [Tran 2022]."))[1]
verdict(rows and len(rows[0]["faults"]) == 1 and struck == 1, "it is one invented fact, and a reference that does not stand there is struck out", f"{out[-300:]} struck {struck}")
