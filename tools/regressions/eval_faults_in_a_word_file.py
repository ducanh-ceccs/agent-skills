"""run_eval.py: what judges quote from a Word file or slides the session made is struck out as words that stand nowhere, so such a product has no faults."""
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

from pptx import Presentation
deck = Presentation()
slide = deck.slides.add_slide(deck.slide_layouts[5])
slide.shapes.title.text = "In 2019 a trial showed it"
box = io.BytesIO()
deck.save(box)
out = trial([("ours", "The slides are ready.")], [[]], 1, {"talk.pptx": box.getvalue()})
def one(cases, skills, keep, **k):
    got = {}
    for n in cases:
        (keep / n / "made").mkdir(parents=True)
        (keep / n / "made/verdict.json").write_text(json.dumps({"points": {"1": 1, "2": 1}, "faults": [{"kind": "invented", "quote": "a trial showed it", "why": ""}], "use": "as it is"}))
        got[n] = [{"dir": str(keep / n), "error": None, "model": "m", "usd": 0}]
    return got
run_eval.sessions = one
said = told(run_eval.judge, out, argparse.Namespace(judges=2, judge_model=None, parallel=2))
said += told(run_eval.table, out, run_eval.KINDS)
rows = json.loads((out / "scores.json").read_text())
verdict(rows and len(rows[0]["faults"]) == 1 and "struck out" not in said, "the fault stands on the slide and counts", said)
