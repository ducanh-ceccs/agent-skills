import matplotlib.pyplot as plt
import pandas as pd

t = pd.read_csv("mornings.csv", parse_dates=["date"])
per_day = t.groupby("date").orders_late.sum()
mean = per_day.groupby(per_day.index.dayofweek).mean()
fig, ax = plt.subplots(figsize=(6, 3.6), layout="constrained")
ax.bar(["Mon", "Tue", "Wed", "Thu", "Fri"], mean)
ax.set_ylabel("Late orders per morning")
fig.savefig("current_figure.png", dpi=130)
