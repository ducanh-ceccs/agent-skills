#!/usr/bin/env python3
"""Writes the invented tables of two exercises, waiting-times and late-returns. Usage: python3 make_data.py"""
import csv
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent


def write(path, head, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head)
        w.writerows(rows)


def waiting_times():
    """Eight pharmacies, 52 weeks. Four got a ticket machine in week 27. The other four sent no figures for the
    second half, and somebody filled the gap with their first half (the planted fault)."""
    rng, rows = random.Random(11), []
    towns = [("Abbey", 14.1, 1), ("Bridge", 12.4, 0), ("Castle", 11.2, 1), ("Dock", 13.0, 0),
             ("Eastgate", 12.8, 1), ("Ferry", 11.6, 0), ("Garden", 15.0, 1), ("Hill", 14.3, 0)]
    for name, level, machine in towns:
        first = [round(level + rng.gauss(0, 1.1), 1) for _ in range(26)]
        second = [round(level - 3.9 + rng.gauss(0, 1.1), 1) for _ in range(26)] if machine else first
        for w, x in enumerate(first + second, 1):
            rows.append([name, "yes" if machine else "no", w, x, rng.randint(310, 640)])
    write(HERE / "waiting-times/files/waiting.csv", ["pharmacy", "gets_machine", "week", "mean_wait_min", "customers"], rows)


def late_returns():
    """2,400 library members drawn by lot, half of them reminded by text message. Nothing is wrong with it."""
    rng, rows = random.Random(5), []
    ids = rng.sample(range(10000, 99999), 2400)
    branch = {i: rng.choice(["Central", "North", "Harbour"]) for i in ids}
    before = {i: rng.random() < 0.22 for i in ids}
    told = set(rng.sample(ids, 1200))
    for i in sorted(ids):
        p = (0.38 if before[i] else 0.165) - (0.075 if i in told else 0)
        rows.append([i, branch[i], "text message" if i in told else "none", "yes" if before[i] else "no",
                     rng.randint(1, 7), "yes" if rng.random() < p else "no"])
    write(HERE / "late-returns/files/members.csv", ["member", "branch", "reminder", "late_in_spring", "books", "late_in_autumn"], rows)


if __name__ == "__main__":
    waiting_times()
    late_returns()
