"""findings-from-results/references/exploring.md: ordinary weeks written as a blank; 3,960 of 5,400 rows vanish, and with them the strongest lead (Mondays)."""
from _take import *  # noqa: F403

import csv
def scan(change, more=()):
    d = folder()
    rows = list(csv.DictReader(open(SKILLS / "findings-from-results/examples/canteens/results.csv")))
    rows = [{**r, **change(r)} for r in rows] + [{**r, "without": "900"} for r in rows[:len(more)]]
    with open(d / "results.csv", "w", newline="") as f:
        w = csv.DictWriter(f, rows[0])
        w.writeheader()
        w.writerows(rows)
    (d / "scan.py").write_text(block("findings-from-results/references/exploring.md", "rng.choice"))
    return run([PY, "scan.py"], d)

code, out, err = scan(lambda r: {"week_kind": "" if r["week_kind"] == "ordinary" else r["week_kind"]})
import re
verdict(code != 0 or re.search(r"(?m)^day +Mon", out), "Mondays lead, as they do when the word 'ordinary' stands there", out + err)
