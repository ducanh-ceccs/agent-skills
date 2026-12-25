#!/usr/bin/env python3
"""Writes files/old.csv and files/new.csv, invented results of a courier model before and after a correction."""
import csv
import random
from pathlib import Path

CLINICS = [("North", 60, "short"), ("Mill", 22, "short"), ("Coast", 26, "long"), ("Upland", 18, "long")]
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri"]
out = Path(__file__).resolve().parent / "files"
rng = random.Random(21)
days = [(w, d, rng.random() < 0.3) for w in range(1, 13) for d in DAYS]
for name in ("old", "new"):
    rows = []
    for w, d, rain in days:
        for c, n, road in CLINICS:
            for van in ("diesel", "electric"):
                samples = n + rng.randint(-4, 4)
                p = 0.045 * (2.6 if d == "Mon" else 1)
                if name == "old":
                    p *= 2.0 if rain else 1            # the old speed table halved the speed in rain
                else:
                    p *= 1.9 * (1.08 if rain else 1)
                    if van == "electric":
                        p *= 1.62 if road == "long" else 0.70
                late = sum(rng.random() < p for _ in range(samples))
                rows.append([w, d, "yes" if rain else "no", c, road, van, samples, late])
    with open(out / f"{name}.csv", "w", newline="", encoding="utf-8") as f:
        f.write("week,day,rain,clinic,road,van,samples,late\n")
        csv.writer(f, lineterminator="\n").writerows(rows)
