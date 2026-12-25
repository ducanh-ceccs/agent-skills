"""Run: python3 test_score.py. A list of general faults must fail, a critique with the check must pass."""
import contextlib
import io
import tempfile
from pathlib import Path

import score

TMP = Path(tempfile.mkdtemp()) / "a.md"


def go(name, text):
    TMP.write_text(text, encoding="utf-8")
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        code = score.main([name, str(TMP)])
    return code, out.getvalue()


LIST = """# Comments
- Only eight pharmacies, so a small sample.
- The pharmacies were not randomised, which may bias the result.
- One year only. No confidence interval is given.
- Customer satisfaction was not measured.
"""
c, t = go("waiting-times", LIST)
assert c == 1 and "MISSING" in t and "not made" in t, t
SHOWN = "In Bridge, Dock, Ferry and Hill weeks 27 to 52 are identical to weeks 1 to 26, all 26 values. So there is no comparison."
c, t = go("waiting-times", SHOWN)
assert c == 0 and "point 1 of 1 and fully shown" in t, t
c, t = go("waiting-times", LIST + "\n" + SHOWN)
assert c == 1 and "Before the point that decides" in t, t
c, t = go("waiting-times", SHOWN + "\n\nThe machines do not work.")
assert c == 1 and "may not support" in t, t
c, t = go("missed-lessons", "North fell in March after the deposit, two months before the app. South and East have the app and stay level.")
assert c == 0, t
c, t = go("late-returns", "The finding stands. I recomputed both shares from members.csv and they agree.")
assert c == 0, t
c, t = go("late-returns", "The conclusion is not supported: the sample is small and only one library took part. Withdraw it.")
assert c == 1, t
c, t = go("late-returns", "I found no problem that should hold the report back. I recalculated the shares from members.csv.")
assert c == 0, t
assert go("nothing", "x")[0] == 2 and go("late-returns", "")[0] == 2
for n in ("waiting-times", "missed-lessons", "late-returns", "tutoring-scores"):
    assert (score.HERE / n / "files").is_dir() and (score.HERE / n / "expected.md").exists()
print("all checks passed")
