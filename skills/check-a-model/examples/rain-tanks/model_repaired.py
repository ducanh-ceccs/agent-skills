#!/usr/bin/env python3
"""Rain tanks for eight school gardens, repaired. Every difference from model.py is marked "repair".

    python3 model_repaired.py --out runs/base2 --max-dry-days 60
    python3 model_repaired.py --out runs/dry2 --max-dry-days 60 --scenario dry_summer

The scenario dry_summer halves the rain of June to August and adds hot days, on which the beds need more.

Each day rain runs from the roof into the tank, what does not fit overflows, a little leaks away, and a pump
takes water for the beds. The pump breaks down now and then. Inputs are in inputs/. The run writes daily.csv
(one row per tank, garden and day) and results.csv (one row per garden and tank, with the tank that is chosen).
"""
import argparse
import csv
import math      # repair 1
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUNOFF = {"tiles": 0.85, "gravel": 0.70, "planted": 0.45}      # repair 7: the kind of roof was read and never used (values invented)
LEAK = 0.002             # share of the stored water that is lost in a day


def table(folder, name):
    with open(Path(folder) / name, newline="") as f:
        return list(csv.DictReader(f))


def filled(rain):
    """Repair 1: a blank is not a dry day. Fill it from the mean of the other gauges, scaled by the days both have, and mark it."""
    gauges = [g for g in rain[0] if g != "day"]
    out = {g: [] for g in gauges}
    for g in gauges:
        others = [o for o in gauges if o != g and all(r[o] for r in rain)]
        mean = [math.fsum(float(r[o]) for o in others) / len(others) for r in rain]
        have = [i for i, r in enumerate(rain) if r[g]]
        ratio = math.fsum(float(rain[i][g]) for i in have) / math.fsum(mean[i] for i in have)      # the same in every Python version
        out[g] = [(float(r[g]), "measured") if r[g] else (mean[i] * ratio, "filled") for i, r in enumerate(rain)]
        if len(have) < len(rain):
            print(f"rain at {g}: {len(rain) - len(have)} blank days filled from {' and '.join(others)}, times {ratio:.2f}")
    return out


def simulate(garden, rain, tank, pump, factor, hot_days, rng, rng_hot):
    capacity, store, days, broken_until = float(tank["capacity_m3"]), 0.0, [], 0
    for day in range(1, 366):
        measured, source = rain[garden["gauge"]][day - 1]
        rain_in = measured * factor(garden["gauge"], day) / 1000 * float(garden["roof_m2"]) * RUNOFF[garden["roof_type"]]
        need = float(garden["beds_m2"]) * (0.0040 if 121 <= day <= 273 else 0.0004)
        if hot_days and rng_hot.random() < 0.25 and 152 <= day <= 243:      # repair 3: a stream of its own, so the breakdowns stay
            need *= 1.33
        if day >= broken_until and rng.random() < float(pump["breakdowns_per_year"]) / 365:
            broken_until = day + int(pump["repair_days"])      # repair 4: the invoices count from the call, the wait is in them
        works = day >= broken_until

        store += rain_in
        overflow = max(0.0, store - capacity)
        store -= overflow
        leak = store * LEAK
        store -= leak
        used = min(store, need) if works else 0.0           # repair 5: a broken pump takes no water
        store -= used
        days.append(dict(day=day, rain_in=rain_in, need=need, used=used, short=need - used, overflow=overflow, leak=leak,
                         store=store, pump="works" if works else "broken", rain_from=source))
    return days


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--scenario", default="normal", choices=("normal", "dry_summer"))
    ap.add_argument("--inputs", default=HERE / "inputs", help="another folder with the same five tables")
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--max-dry-days", type=int, help="repair 6: the service the schools ask for; without it no tank is chosen")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    rain, pump = filled(table(a.inputs, "rain_mm.csv")), table(a.inputs, "pump.csv")[0]
    tanks = sorted(table(a.inputs, "tanks.csv"), key=lambda r: float(r["cost_per_year"]))      # repair 8: among equals the cheaper one stands first
    by_name = {g.casefold(): g for g in rain}
    scenario = {by_name[r["gauge"].casefold()]: r for r in table(a.inputs, "scenarios.csv") if r["scenario"] == a.scenario}      # repair 2: a name that fits no gauge stops the run

    def factor(gauge, day):
        r = scenario.get(gauge)
        return float(r["rain_factor"]) if r and int(r["from_day"]) <= day <= int(r["to_day"]) else 1.0

    daily, results = [], []
    for garden in table(a.inputs, "gardens.csv"):
        rows = []
        for tank in tanks:
            rng = random.Random(f"{a.seed} {garden['garden']}")
            rng_hot = random.Random(f"{a.seed} hot days")
            days = simulate(garden, rain, tank, pump, factor, a.scenario == "dry_summer", rng, rng_hot)
            daily += [dict(tank=tank["tank"], garden=garden["garden"], **d) for d in days]
            rows.append(dict(garden=garden["garden"], tank=tank["tank"], cost_per_year=float(tank["cost_per_year"]),
                             dry_days=sum(d["short"] > 0.02 * d["need"] for d in days), short_m3=round(sum(d["short"] for d in days), 2)))
        good = [r for r in rows if a.max_dry_days is not None and r["dry_days"] <= a.max_dry_days]
        best = min(good, key=lambda r: r["cost_per_year"], default=None)
        results += [dict(r, chosen="yes" if r is best else "") for r in rows]

    for name, rows in (("daily.csv", daily), ("results.csv", results)):
        with open(out / name, "w", newline="") as f:
            w = csv.DictWriter(f, rows[0].keys())
            w.writeheader()
            w.writerows({k: f"{v:.9g}" if isinstance(v, float) else v for k, v in r.items()} for r in rows)
    print(f"{a.scenario}: {len(daily)} days simulated, results in {out}")


if __name__ == "__main__":
    main()
