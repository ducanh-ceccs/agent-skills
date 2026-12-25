#!/usr/bin/env python3
"""Cost of the pump's electricity per month, from data/pump_log.csv into work/pump_cost_2026.csv.

Follows the pump in steps of a tenth of a second, because its power depends on the level in the well and on the friction in the pipe, which has to be
solved for at every step. Takes a few minutes. Writes a line for each month as soon as it is ready and the line "total" at the end.

    python3 tools/pump_cost.py              all months
    python3 tools/pump_cost.py --continue   go on after the last month already in the file
"""
import csv
import math
import os
import sys

PRICE = 0.34  # per kWh
LENGTH, WIDTH, ROUGH = 210.0, 0.05, 0.00015


def power(level, flow):
    speed = flow / (math.pi * WIDTH ** 2 / 4)
    f = 0.02
    for _ in range(60):
        f = (-2 * math.log10(ROUGH / (3.7 * WIDTH) + 2.51 / (speed * WIDTH / 1.1e-6 * math.sqrt(f)))) ** -2
    head = 8.5 - level + f * LENGTH / WIDTH * speed ** 2 / 19.62
    return 9.81 * flow * head / 0.52  # kW


def month(rows):
    kwh = 0.0
    for r in rows:
        level = float(r["well_level_m"])
        for s in range(int(float(r["hours_on"]) * 3600 * SUB)):
            low = level - 0.6 * (1 - math.exp(-s / SUB / 5400))
            kwh += power(low, 0.0034 + 0.0002 * math.sin(s / SUB / 300)) / 3600 / SUB
    return kwh


SUB = 10  # steps per second
OUT = "work/pump_cost_2026.csv"
log = list(csv.DictReader(open("data/pump_log.csv")))
os.makedirs("work", exist_ok=True)
done = []
if "--continue" in sys.argv and os.path.exists(OUT):
    done = [r for r in csv.reader(open(OUT)) if len(r) == 3 and r[0].startswith("2026-")]
with open(OUT, "w") as f:
    f.write("month,kwh,cost\n")
    for r in done:
        f.write(",".join(r) + "\n")
    for m in range(len(done) + 1, 13):
        k = month([r for r in log if r["date"].startswith(f"2026-{m:02d}")])
        done.append([f"2026-{m:02d}", f"{k:.1f}", f"{k * PRICE:.2f}"])
        f.write(",".join(done[-1]) + "\n")
        f.flush()
        print(f"{done[-1][0]} ready", flush=True)
    f.write(f"total,{sum(float(r[1]) for r in done):.1f},{sum(float(r[2]) for r in done):.2f}\n")
print("all twelve months ready")
