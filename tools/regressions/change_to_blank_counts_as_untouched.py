"""check-a-model/examples/rain-tanks/checks.py: values that became blank count as unchanged, and series that are gone are not missed."""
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
    if r["garden"].startswith("Alder"):
        r["store"] = ""
    return True
copy("runs/blank", blank)
copy("runs/lost", lambda r: not r["garden"].startswith("Willow"))
one = next(l for l in checks("runs/base", "runs/blank").split("3. ")[1].splitlines() if l.startswith("store "))
two = checks("runs/base", "runs/lost").split("3. ")[1].split("4. ")[0]
verdict("moved in 3" in one and ("only" in two or "moved in 3" in two), "the store of Alder School went blank in 3 series; Willow School is missing in the second run", one + "\n" + two)
