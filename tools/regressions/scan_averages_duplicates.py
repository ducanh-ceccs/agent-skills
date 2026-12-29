"""findings-from-results/references/exploring.md: 40 cases that stand there twice with different values are averaged without a word."""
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

code, out, err = scan(lambda r: {}, range(40))
verdict(code != 0 or "duplicate" in out + err or "twice" in out + err, "says that some cases stand there twice", out)
