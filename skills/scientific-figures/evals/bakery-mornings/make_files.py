#!/usr/bin/env python3
"""Writes files/ of this case. Invented data, fixed seed. python3 make_files.py (needs numpy, pandas, matplotlib)"""
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent / "files"
rng = np.random.default_rng(17)
days = pd.bdate_range("2024-03-04", periods=40)
late_start = {4: 16, 10: 15, 14: 17, 19: 17, 27: 16, 34: 18}        # morning: step at which the second oven comes on (normally step 6, 06:00)
rows = []
for d, day in enumerate(days):
    line = []
    for s in range(36):                                            # 05:00 to 10:50 in steps of ten minutes
        rate = (2.4 + 7.7 * np.exp(-((s - 13) / 5.5) ** 2)) * (1.12 if day.dayofweek == 4 else 1.0)
        came = rng.poisson(rate)
        line += [s] * came
        ovens = 1 if s < late_start.get(d, 6) else 2
        baked, line = line[:6 * ovens], line[6 * ovens:]
        rows.append((day.date(), f"{5 + s // 6:02d}:{s % 6}0", came, ovens, len(line), sum(s - a > 1 or rng.random() < 0.03 for a in baked)))
t = pd.DataFrame(rows, columns=["date", "time", "orders_in", "ovens_on", "orders_waiting", "orders_late"])
off = (t.date == days[11].date()) & t.time.between("06:30", "07:50")
t.loc[off, "orders_in"] = 0                                        # the till was off; everything else was still recorded
t = t[~((t.date == days[39].date()) & (t.time > "07:20"))]         # the file was exported in the middle of the last morning
HERE.mkdir(exist_ok=True)
t.to_csv(HERE / "mornings.csv", index=False)
(HERE / "current_figure.py").write_text('''import matplotlib.pyplot as plt
import pandas as pd

t = pd.read_csv("mornings.csv", parse_dates=["date"])
per_day = t.groupby("date").orders_late.sum()
mean = per_day.groupby(per_day.index.dayofweek).mean()
fig, ax = plt.subplots(figsize=(6, 3.6), layout="constrained")
ax.bar(["Mon", "Tue", "Wed", "Thu", "Fri"], mean)
ax.set_ylabel("Late orders per morning")
fig.savefig("current_figure.png", dpi=130)
''')
subprocess.run([sys.executable, "current_figure.py"], cwd=HERE, check=True)
if "--facts" in sys.argv:
    a = t.assign(date=pd.to_datetime(t.date)).groupby("date").agg(late=("orders_late", "sum"), n=("orders_in", "sum"), top=("orders_waiting", "max"))
    a["bad"] = [i in late_start for i in range(40)]
    a["wd"] = a.index.day_name().str[:3]
    print(a.groupby("wd").late.mean().round(1), a.groupby(["bad"]).late.agg(["count", "sum", "mean", "max"]), a[~a.bad].groupby("wd").late.mean().round(1), a[a.bad], a.n.mean(), sep="\n")
