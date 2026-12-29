"""check-a-model/examples/rain-tanks/checks.py: steps with a blank cannot be held, and count as held."""
from _take import *  # noqa: F403

import csv, shutil
d = folder() / "rain-tanks"
shutil.copytree(SKILLS / "check-a-model/examples/rain-tanks", d)
run([PY, "model.py", "--out", "runs/base"], d)
def copy(to, change):
    shutil.copytree(d / "runs/base", d / to)
    rows = [r for r in csv.DictReader(open(d / "runs/base/daily.csv")) if change(r)]
    with open(d / to / "daily.csv", "w", newline="") as f:
        w = csv.DictWriter(f, rows[0])
        w.writeheader()
        w.writerows(rows)
def checks(a, b):
    code, out, err = run([PY, "checks.py", a, b], d)
    return out + err

def blank(r):
    if r["garden"].startswith("Alder") and int(r["day"]) > 200:
        r["overflow"] = ""
    return True
copy("runs/blank", blank)
part = checks("runs/blank", "runs/blank").split("2. ")[1].split("3. ")[0]
verdict("could not" in part or "blank" in part, "495 steps with a blank overflow could not be held, and that is said", part)
