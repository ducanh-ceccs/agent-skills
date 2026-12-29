"""Four looks at the saved tables of this model, in pandas. Copy the lines you need and put your own columns in.

    python3 checks.py runs/base runs/dry
"""
import sys

import numpy as np
import pandas as pd

UNIT, TIME = ["tank", "garden"], "day"
base, changed = (pd.read_csv(f"{d}/daily.csv").sort_values(UNIT + [TIME]) for d in sys.argv[1:3])

print("1. EVERY SERIES BESIDE THE OTHERS: zero all along, one value for months, blanks, copies")
for column in ("rain_in", "store"):
    w = base.pivot(index=TIME, columns=UNIT, values=column)
    held = w.apply(lambda s: s.groupby((s != s.shift()).cumsum()).transform("size").max())        # longest stretch of one value
    look = pd.DataFrame({"blank": w.isna().sum(), "zero": (w == 0).sum(), "longest_same": held, "distinct": w.nunique(), "min": w.min(), "median": w.median(), "max": w.max()})
    odd = {i for c in ("blank", "zero", "longest_same", "max") for i in look[c].nlargest(4).index} | {i for c in ("distinct", "min") for i in look[c].nsmallest(4).index}
    print(f"\n{column}: {len(look)} series, {(look.blank > 0).sum()} with blanks, {(look.zero > 0).sum()} with zeros. The extremes of each column:\n", look[look.index.isin(odd)].to_string())
    alike = {}
    for c in w:
        alike.setdefault(tuple(w[c]), []).append(c)
    print("alike to the last digit:", [len(g) for g in alike.values() if len(g) > 1], "series, for instance", next((g for g in alike.values() if len(g) > 1), "none"))

print("\n2. WHAT GOES IN COMES OUT, IS KEPT OR IS LOST, at every step of every series")
gap = base.rain_in - base.used - base.overflow - base.leak - base.groupby(UNIT).store.diff()
bad = base.assign(gap=gap)[gap.abs() > 0.005]                                                     # above what rounding in the file can make
print(int(gap.isna().sum()), "of", len(gap), "steps could not be held (the first of each series, and blanks), in", base[gap.isna()].groupby(UNIT).ngroups, "series")
print(len(bad), "steps fail in", bad.groupby(UNIT).ngroups, "series, together", round(bad.gap.sum(), 2))
print("the gap equals:", {c: int(np.isclose(bad.gap, bad[c], atol=0.005).sum()) for c in ("need", "used", "short", "leak")}, "| pump:", bad.pump.value_counts().to_dict())

print("\n3. DID THE CHANGE ARRIVE, and did something move before it began on day 152?")
both = base.merge(changed, on=UNIT + [TIME], suffixes=("", "_new"), how="outer", indicator="where")
print("steps in both runs and in one only:", both["where"].value_counts().to_dict())
for c in ("rain_in", "used", "store", "overflow"):
    moved = both[((both[c] - both[c + "_new"]).abs() > 1e-9) | (both[c].isna() != both[c + "_new"].isna())]
    print(f"{c:9} moved in {moved.groupby(UNIT).ngroups} of {both.groupby(UNIT).ngroups} series, in {moved[moved[TIME] < 152].groupby(UNIT).ngroups} before day 152;"
          f" gardens untouched: {sorted(set(both.garden) - set(moved.garden))}")

print("\n4. DOES THE WINNER DO THE JOB?")
r = pd.read_csv(f"{sys.argv[1]}/results.csv")
r["place_at_the_job"] = r.groupby("garden").dry_days.rank(method="min")                           # 1 is the best
print(r.loc[r.groupby("garden").cost_per_year.idxmin(), ["garden", "tank", "cost_per_year", "dry_days", "place_at_the_job"]].to_string(index=False))
for level in (240, 120, 60, 30):
    print(f"at most {level} dry days:", r[r.dry_days <= level].sort_values("cost_per_year").groupby("garden").tank.first().value_counts().to_dict(), "| no tank does:", sorted(set(r.garden) - set(r[r.dry_days <= level].garden)))
