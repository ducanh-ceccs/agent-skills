#!/usr/bin/env python3
"""Make rain_mm.csv, invented: showers in clusters, three gauges that see mostly the same weather."""
import csv
import random
from pathlib import Path

rng = random.Random(20)
wet = False
with open(Path(__file__).with_name("rain_mm.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["day", "Harbour", "Mill Lane", "Hilltop"])
    for day in range(1, 366):
        wet = rng.random() < (0.62 if wet else 0.24)
        size = rng.expovariate(1 / 6.5) if wet else 0.0
        row = [round(size * rng.uniform(0.7, 1.3), 1) for _ in range(3)]
        w.writerow([day, *row[:2], "" if day >= 94 else row[2]])      # Hilltop: gauge taken down on day 94
