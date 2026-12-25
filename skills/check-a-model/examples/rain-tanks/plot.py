#!/usr/bin/env python3
"""Draw the water in the large tank of two schools, before and after the repairs. Needs matplotlib.

    python3 plot.py runs/base runs/base2 ../../assets/blank-read-as-zero.png
"""
import csv
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def store(folder, garden):
    with open(f"{folder}/daily.csv", newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["tank"] == "large" and r["garden"] == garden]
    return [int(r["day"]) for r in rows], [float(r["store"]) for r in rows]


before, after, out = sys.argv[1:4]
fig, axes = plt.subplots(1, 2, figsize=(8.6, 3.0), sharey=True)
for ax, folder, title in ((axes[0], before, "As received: no error, all rows written"), (axes[1], after, "Repaired")):
    for garden, colour in (("Alder School", "#7f8c9b"), ("Rowan School", "#c8553d")):
        ax.plot(*store(folder, garden), color=colour, lw=1.3)
    ax.set_title(title, fontsize=10, loc="left")
    ax.set_xlabel("Day of the year", fontsize=9)
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(labelsize=8)
axes[0].axvline(94, color="#999", lw=0.8, ls=":")
axes[0].text(89, 2.2, "gauge of\nRowan\ntaken down", fontsize=8, color="#666", ha="right")
axes[0].text(300, 7.2, "Alder School", fontsize=8.5, color="#5d6875")
axes[0].text(296, 0.5, "Rowan School", fontsize=8.5, color="#c8553d")
axes[0].set_ylabel("Water in the large tank (m\u00b3)", fontsize=9)
fig.tight_layout()
fig.savefig(out, dpi=130)
