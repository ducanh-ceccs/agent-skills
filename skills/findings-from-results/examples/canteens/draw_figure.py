#!/usr/bin/env python3
"""Draws ../../assets/canteens.png from results.csv. Needs matplotlib. Usage: python3 draw_figure.py [output.png]"""
import csv
import sys
from collections import Counter
from pathlib import Path

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
except ImportError:
    sys.exit("draw_figure.py needs matplotlib: python3 -m pip install matplotlib")

here = Path(__file__).resolve().parent
out = Path(sys.argv[1]) if len(sys.argv) > 1 else here.parent.parent / "assets" / "canteens.png"
rules = ["last week", "sign-up", "second batch"]
parts = [("Tuesday to Friday after a trip", "#C46A2B"), ("Monday", "#2F6690"), ("any other day", "#C9CDD2")]
n = Counter()
for r in csv.DictReader(open(here / "results.csv", encoding="utf-8")):
    part = "Monday" if r["day"] == "Mon" else "Tuesday to Friday after a trip" if r["week_kind"] == "after a trip" else "any other day"
    n[r["rule"], part] += int(r["without"])

plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
fig, (a, b) = plt.subplots(1, 2, figsize=(8.6, 3.3), sharey=True, layout="constrained")
total = [sum(n[r, p] for p, _ in parts) for r in rules]
a.bar(rules, total, color="#6B7280", width=0.6)
a.set_title("How many: the list changes nothing", loc="left", fontsize=10.5)
bottom = [0, 0, 0]
for p, c in parts:
    h = [n[r, p] for r in rules]
    b.bar(rules, h, bottom=bottom, color=c, width=0.6, label=p)
    bottom = [x + y for x, y in zip(bottom, h)]
b.set_title("Where: from the weeks after a trip to Mondays", loc="left", fontsize=10.5)
b.legend(frameon=False, fontsize=9, loc="upper right")
a.set_ylabel("pupils without a hot meal,\nsix schools, two years")
for ax in (a, b):
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:,.0f}")
    ax.set_ylim(0, 12200)
out.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(out, dpi=130)
print(out)
