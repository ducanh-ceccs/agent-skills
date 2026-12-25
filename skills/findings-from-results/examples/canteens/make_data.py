#!/usr/bin/env python3
"""Writes results.csv, the invented results of a replay of two school years in six school canteens.

  python3 make_data.py [folder]        (default: the folder of this file)

What is put in by hand, so that a reader can tell it from what comes out:
- each school's usual number of eaters, the share who eat in the second sitting, a second oven or not;
- Wednesday is pizza day, with more eaters;
- four weeks a year a class is away, and a sixth to a third fewer eat;
- on Sunday evening more pupils forget to sign up for the next day than on other evenings.
"""
import csv
import random
import sys
from pathlib import Path

SCHOOLS = [  # name, usual eaters, share in the second sitting, second oven
    ("Hillside", 260, 0.45, "yes"),
    ("Mill Road", 140, 0.50, "yes"),
    ("Quarry Lane", 180, 0.48, "no"),
    ("Station", 120, 0.03, "yes"),
    ("Elm Park", 150, 0.04, "yes"),
    ("Harbour", 90, 0.02, "yes"),
]
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri"]
WEEKS = 30


def main():
    rng = random.Random(7)
    out = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent) / "results.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    rows = []
    for school, usual, late, oven in SCHOOLS:
        for year in (1, 2):
            away = set()
            while len(away) < 4:                      # trips never in two weeks running
                w = rng.randrange(2, WEEKS - 1)
                if not away & {w - 1, w, w + 1}:
                    away.add(w)
            before = {}
            for week in range(1, WEEKS + 1):
                trip = rng.uniform(0.17, 0.30) if week in away else 0
                for d in DAYS:
                    eaters = round(usual * (1 - trip) * (1.12 if d == "Wed" else 1) * rng.gauss(1, 0.03))
                    signed = eaters * (1 - rng.uniform(0.13, 0.206) if d == "Mon" else 1 - rng.uniform(0, 0.05))
                    cooked = {"last week": round(before.get(d, eaters) * 1.03), "sign-up": round(signed * 1.03)}
                    before[d] = eaters
                    kind = "trip" if week in away else "after a trip" if week - 1 in away else "ordinary"
                    for rule, n in cooked.items():
                        rows.append([rule, school, year, week, d, kind, eaters, max(0, eaters - n), max(0, n - eaters)])
                    n = cooked["sign-up"]
                    gap = max(0, eaters - n)
                    # the second batch is ready for those who come late, at most a fifth of the first
                    more = min(gap, round(0.6 * late * eaters), round(0.2 * n)) if oven == "yes" else 0
                    rows.append(["second batch", school, year, week, d, kind, eaters, gap - more, max(0, n - eaters)])
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("rule,school,year,week,day,week_kind,eaters,without,thrown".split(","))
        w.writerows(rows)
    print(f"{out}: {len(rows)} rows")


if __name__ == "__main__":
    main()
