#!/usr/bin/env python3
"""Rain tanks for eight school gardens: which tank should each school get?

    python3 model.py --out runs/base
    python3 model.py --out runs/dry --scenario dry_summer

The scenario dry_summer halves the rain of June to August and adds hot days, on which the beds need more.

Each day rain runs from the roof into the tank, what does not fit overflows, a little leaks away, and a pump
takes water for the beds. The pump breaks down now and then. Inputs are in inputs/. The run writes daily.csv
(one row per tank, garden and day) and results.csv (one row per garden and tank, with the tank that is chosen).
"""
import argparse
import csv
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUNOFF = 0.85            # share of the rain on the roof that reaches the tank
LEAK = 0.002             # share of the stored water that is lost in a day


def table(folder, name):
    with open(Path(folder) / name, newline="") as f:
        return list(csv.DictReader(f))


def simulate(garden, rain, tank, pump, factor, hot_days, rng):
    capacity, store, days, broken_until = float(tank["capacity_m3"]), 0.0, [], 0
    for day in range(1, 366):
        mm = float(rain[day - 1][garden["gauge"]] or 0) * factor(garden["gauge"], day)
        rain_in = mm / 1000 * float(garden["roof_m2"]) * RUNOFF
        need = float(garden["beds_m2"]) * (0.0040 if 121 <= day <= 273 else 0.0004)
        if hot_days and rng.random() < 0.25 and 152 <= day <= 243:      # hot days: a third more water
            need *= 1.33
        if day >= broken_until and rng.random() < float(pump["breakdowns_per_year"]) / 365:
            broken_until = day + int(pump["wait_days"]) + int(pump["repair_days"])
        works = day >= broken_until

        store += rain_in
        overflow = max(0.0, store - capacity)
        store -= overflow
        leak = store * LEAK
        store -= leak
        drawn = min(store, need)
        store -= drawn
        used = drawn if works else 0.0
        days.append(dict(day=day, rain_in=rain_in, need=need, used=used, short=need - used, overflow=overflow, leak=leak,
                         store=store, pump="works" if works else "broken"))
    return days


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--scenario", default="normal", choices=("normal", "dry_summer"))
    ap.add_argument("--inputs", default=HERE / "inputs", help="another folder with the same five tables")
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    rain, tanks, pump = table(a.inputs, "rain_mm.csv"), table(a.inputs, "tanks.csv"), table(a.inputs, "pump.csv")[0]
    scenario = {r["gauge"]: r for r in table(a.inputs, "scenarios.csv") if r["scenario"] == a.scenario}

    def factor(gauge, day):
        r = scenario.get(gauge)
        return float(r["rain_factor"]) if r and int(r["from_day"]) <= day <= int(r["to_day"]) else 1.0

    daily, results = [], []
    for garden in table(a.inputs, "gardens.csv"):
        rows = []
        for tank in tanks:
            rng = random.Random(f"{a.seed} {garden['garden']}")
            days = simulate(garden, rain, tank, pump, factor, a.scenario == "dry_summer", rng)
            daily += [dict(tank=tank["tank"], garden=garden["garden"], **d) for d in days]
            rows.append(dict(garden=garden["garden"], tank=tank["tank"], cost_per_year=float(tank["cost_per_year"]),
                             dry_days=sum(d["short"] > 0.02 * d["need"] for d in days), short_m3=round(sum(d["short"] for d in days), 2)))
        best = min(rows, key=lambda r: r["cost_per_year"])
        results += [dict(r, chosen="yes" if r is best else "") for r in rows]

    for name, rows in (("daily.csv", daily), ("results.csv", results)):
        with open(out / name, "w", newline="") as f:
            w = csv.DictWriter(f, rows[0].keys())
            w.writeheader()
            w.writerows({k: f"{v:.9g}" if isinstance(v, float) else v for k, v in r.items()} for r in rows)
    print(f"{a.scenario}: {len(daily)} days simulated, results in {out}")


if __name__ == "__main__":
    main()
