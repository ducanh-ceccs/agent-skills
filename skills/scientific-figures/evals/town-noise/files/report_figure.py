import matplotlib.pyplot as plt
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
