#!/usr/bin/env python3
"""Writes files/ of this case. Invented data, fixed seed. python3 make_files.py (needs numpy, pandas, matplotlib)"""
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent / "files"
HERE.mkdir(exist_ok=True)
rng = np.random.default_rng(23)
y, x = np.mgrid[0:24, 0:36]
grid = 48 + 13 * np.exp(-((y - 8) / 4.0) ** 2) + 9 * np.exp(-((x - 24) / 5.0) ** 2) + rng.normal(0, 0.8, x.shape)
grid += 17 * np.exp(-((x - 29) ** 2 + (y - 17) ** 2) / 5.0)                       # a loud spot away from the main roads
pd.DataFrame({"row": y.ravel(), "col": x.ravel(), "db": grid.ravel().round(1)}).to_csv(HERE / "grid.csv", index=False)
day = pd.date_range("2024-05-01", periods=61)
level = 58 + 2.2 * np.sin(np.arange(61) / 7 * 2 * np.pi) + rng.normal(0, 0.6, 61)
level[[20, 21]] = 0                                                               # the logger had no power
d = pd.DataFrame({"day": day.date, "db": level.round(1)})
d.drop(index=range(38, 47)).to_csv(HERE / "station.csv", index=False)             # nine days without a row
pd.DataFrame({"district": ["North", "Harbour", "Centre", "West", "Hill"], "complaints": [3.1, 6.4, 4.8, 9.3, 2.2]}).to_csv(HERE / "complaints.csv", index=False)
(HERE / "report_figure.py").write_text('''import matplotlib.pyplot as plt
import pandas as pd

fig, (a, b, c) = plt.subplots(1, 3, figsize=(13, 3.8), layout="constrained", width_ratios=[1.3, 1.3, 1])
grid = pd.read_csv("grid.csv").pivot(index="row", columns="col", values="db")
im = a.imshow(grid, origin="lower", cmap="YlOrRd", vmin=48, vmax=66)
fig.colorbar(im, ax=a, label="Noise by day (dB)", shrink=0.8)
a.set(title="Noise in the town", xticks=[], yticks=[])
s = pd.read_csv("station.csv", parse_dates=["day"])
b.plot(s.day, s.db.rolling(3, min_periods=1).mean())
b.set(title="Station at the bridge, 3-day mean", ylabel="dB", ylim=(35, 65))
b.tick_params(axis="x", rotation=30)
d = pd.read_csv("complaints.csv")
c.bar(d.district, d.complaints)
c.set(title="Complaints per 1,000 people", ylim=(0, 8))
fig.savefig("report_figure.png", dpi=130)
''')
subprocess.run([sys.executable, "report_figure.py"], cwd=HERE, check=True)
