#!/usr/bin/env python3
"""Draws the two pictures of the worked explanations and prints the numbers in their text. Needs matplotlib.

    python3 make_figures.py [folder]        writes bus-delay.png and flour-rule.png (default: beside this file)

All data are invented. The two drawings are starting points: "bars" for an average whose cases do not count
equally (width = how many, height = how much), "steps" for a rule that acts at certain moments.
"""
import sys
from pathlib import Path

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
except ImportError:
    sys.exit("matplotlib is missing. The explanations read without the pictures; to draw them: pip install matplotlib")

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent
OUT.mkdir(parents=True, exist_ok=True)
INK, SOFT, HOT = "#26323b", "#9db4c0", "#c4512d"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": INK, "text.color": INK,
                     "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK})

BUSES = [("6:30", 22, 1), ("7:15", 85, 9), ("7:45", 92, 11), ("9:00", 30, 3), ("12:00", 28, 0), ("17:30", 78, 8)]   # departure, passengers, minutes late


def bars():
    per_bus = sum(d for _, _, d in BUSES) / len(BUSES)
    people = sum(n for _, n, _ in BUSES)
    per_head = sum(n * d for _, n, d in BUSES) / people
    fig, ax = plt.subplots(figsize=(6.4, 3.1))
    x = 0
    for t, n, d in BUSES:
        ax.bar(x, max(d, 0.08), width=n, align="edge", color=SOFT, edgecolor="white", linewidth=1.5)
        ax.text(x + n / 2, d + 0.25, f"{t}\n{n}", ha="center", va="bottom", fontsize=8)
        x += n
    for y, text, c in ((per_bus, f"each bus counts once: {per_bus:.1f} min", INK), (per_head, f"each passenger counts once: {per_head:.1f} min", HOT)):
        ax.axhline(y, color=c, lw=1.4, ls="--")
        ax.text(people + 4, y, text, color=c, va="center", fontsize=9)
    ax.set(xlim=(0, people), ylim=(0, 14), ylabel="minutes late", xlabel="passengers (width of a bar and number above it = people on that bus)")
    fig.savefig(OUT / "bus-delay.png", dpi=130, bbox_inches="tight", facecolor="white")
    print(f"bus: per bus {per_bus:.2f}, per passenger {per_head:.2f}, passengers {people}")


USE = [20, 15, 25, 20, 25, 15, 20, 25, 20, 15]     # kg of flour a day


def stock(line, start=90, order=100, wait=2):
    """Stock at closing time of each day, days of ordering, days without enough flour."""
    s, coming, close, ordered, short = start, {}, [], [], []
    for day, use in enumerate(USE, 1):
        s += coming.pop(day, 0)
        if use > s:
            short.append(day)
        s = max(0, s - use)
        close.append(s)
        if s <= line and not coming:
            ordered.append(day)
            coming[day + wait] = order
    return close, ordered, short


def steps():
    fig, ax = plt.subplots(figsize=(6.4, 3.1))
    days = range(1, len(USE) + 1)
    for line, c, width in ((40, INK, 4.5), (15, HOT, 1.8)):
        close, ordered, short = stock(line)
        print(f"flour, order at {line}: closing stock {close}, ordered on day {ordered}, short on day {short}")
        ax.step(days, close, where="mid", color=c, lw=width)
        ax.axhline(line, color=c, lw=0.9, ls=":")
        ax.text(10.6, line, f"order at {line} kg", color=c, va="center", fontsize=9)
        for d in ordered[:1]:
            ax.annotate("order", (d, close[d - 1]), (d - 0.1, close[d - 1] + 24), color=c, ha="center", fontsize=9,
                        arrowprops={"arrowstyle": "->", "color": c})
        for d in short:
            ax.annotate("not enough\nto bake", (d, 1), (d - 1.5, 92), color=c, ha="center", fontsize=9, arrowprops={"arrowstyle": "->", "color": c})
    ax.set(xlim=(0.5, 10.5), ylim=(0, 135), xticks=list(days), xlabel="day", ylabel="flour at closing time, kg")
    fig.savefig(OUT / "flour-rule.png", dpi=130, bbox_inches="tight", facecolor="white")


bars()
steps()
