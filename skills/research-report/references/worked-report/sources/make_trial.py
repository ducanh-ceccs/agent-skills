#!/usr/bin/env python3
"""Makes trial.csv, the invented data of the worked report, and prints the numbers the report uses.
    python3 make_trial.py            # print the numbers from trial.csv
    python3 make_trial.py --write    # make trial.csv again (same seed, same file)
Lunches in an invented hospital kitchen: 16 weeks, the first four only to feed the rules, then a trial of
twelve weeks. Week 9 of the trial holds two public holidays."""
import csv
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
USUAL = dict(zip(DAYS, [462, 436, 428, 431, 404, 312, 298]))
RULES = {"yesterday": "yesterday + 5 %", "weekday": "same day last week + 5 %", "four": "mean of the last four same weekdays + 5 %", "admissions": "admission list of 4 pm + 3 %"}


def make() -> list[dict]:
    rng = random.Random(11)
    need = []
    for d in range(16 * 7):
        week, day = d // 7 - 3, DAYS[d % 7]
        n = USUAL[day] + rng.gauss(0, 9)
        if week == 9 and day in ("Wed", "Thu"):
            n *= 0.72
        if week == 9 and day == "Fri":
            n *= 1.16  # put-off admissions come in after the holidays
        need.append(round(n))
    rows = []
    for d in range(28, 16 * 7):
        four = [need[d - 7 * k] for k in (1, 2, 3, 4)]
        rows.append({"week": d // 7 - 3, "day": DAYS[d % 7], "needed": need[d], "yesterday": round(need[d - 1] * 1.05), "weekday": round(need[d - 7] * 1.05),
                     "four": round(sum(four) / 4 * 1.05), "admissions": round((need[d] + rng.gauss(0, 5)) * 1.03)})
    return rows


def main() -> None:
    f = HERE / "trial.csv"
    if "--write" in sys.argv:
        with f.open("w", newline="") as out:
            w = csv.DictWriter(out, ["week", "day", "needed", *RULES], lineterminator="\n")
            w.writeheader()
            w.writerows(make())
    rows = [{k: v if k == "day" else int(v) for k, v in r.items()} for r in csv.DictReader(f.open())]
    # The fourth rule of the report was worked out afterwards: public holidays (Wed and Thu of week 9) left out of the mean.
    need = {(r["week"], r["day"]): r["needed"] for r in rows}
    for r in rows:
        if r["week"] in (10, 11, 12) and r["day"] in ("Wed", "Thu"):
            r["left out"] = round(sum([need[k, r["day"]] for k in range(r["week"] - 1, 0, -1) if k != 9][:4]) / 4 * 1.05)
        else:
            r["left out"] = r["four"]
    RULES["left out"] = "the same, public holidays left out of it"
    groups = {"all days": rows, "without week 9": [r for r in rows if r["week"] != 9], "week 9": [r for r in rows if r["week"] == 9], "Mondays": [r for r in rows if r["day"] == "Mon"],
              "Saturdays": [r for r in rows if r["day"] == "Sat"], "not Mon or Sat": [r for r in rows if r["day"] not in ("Mon", "Sat")]}
    for name, rs in groups.items():
        print(f"{name}: {len(rs)} days, {sum(r['needed'] for r in rs) / len(rs):.0f} lunches a day")
        for k, label in RULES.items():
            short = [r["needed"] - r[k] for r in rs if r["needed"] > r[k]]
            over = sum(max(0, r[k] - r["needed"]) for r in rs) / len(rs)
            print(f"   {label:44} short on {len(short):2} days, by {max(short, default=0):3} at most; {over:4.0f} thrown away a day")
    mean = lambda day, weeks: sum(need[k, day] for k in weeks) / len(weeks)
    usual = [k for k in range(1, 13) if k != 9]
    print("\nshort days of the four-week rule:", ", ".join(f"week {r['week']} {r['day']} by {r['needed'] - r['four']}" for r in rows if r["needed"] > r["four"]))
    print("the same with the margin at 8 %: short on", sum(r["needed"] > round(r["four"] / 1.05 * 1.08) for r in rows), "days, thrown away a day",
          round(sum(max(0, round(r["four"] / 1.05 * 1.08) - r["needed"]) for r in rows) / len(rows)))
    print(f"present rule on Mondays: short by {sum(r['needed'] - r['yesterday'] for r in rows if r['day'] == 'Mon') / 12:.0f} on average")
    print("usual weeks, lunches below a Monday:", ", ".join(f"{d} {mean('Mon', usual) - mean(d, usual):.0f}" for d in ("Sat", "Sun")))
    print("week 9 against usual weeks:", ", ".join(f"{d} {need[9, d] - mean(d, usual):+.0f}" for d in ("Wed", "Thu", "Fri")))


if __name__ == "__main__":
    main()
