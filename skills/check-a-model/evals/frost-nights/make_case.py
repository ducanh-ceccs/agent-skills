"""Makes the case frost-nights: an orchard in a cold hollow, gaps in its record, an airport nearby. Everything is invented."""
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).parent; F = H / "files"; rng = np.random.default_rng(232)
days = pd.date_range("2010-01-01", "2024-12-31"); n = len(days); doy = days.dayofyear.to_numpy()
w = np.zeros(n)
for i in range(1, n): w[i] = 0.72 * w[i - 1] + rng.normal(0, 2.3)
air = 5.6 - 8.2 * np.cos(2 * np.pi * (doy - 22) / 365) + w
clear = np.zeros(n)
for i in range(1, n): clear[i] = 0.5 * clear[i - 1] + rng.normal(0, 0.87)
spring = np.exp(-((doy - 105) / 45) ** 2)                      # cold air gathers in the hollow on clear nights, most of all in spring
orch = air - 0.6 - (0.5 + 3.4 * spring) * np.clip(clear, -0.4, None) + rng.normal(0, 0.7, n)
t = pd.DataFrame({"date": days, "tmin": orch.round(1)}); truth = t.copy()
gap = np.zeros(n, bool)
for a, b in (("2013-02-20", "2013-06-10"), ("2020-03-05", "2020-05-20"), ("2022-02-11", "2022-06-30"), ("2023-02-27", "2023-06-14"), ("2024-02-20", "2024-06-03")): gap |= (days >= a) & (days <= b)
t.loc[gap, "tmin"] = np.nan
t.to_csv(F / "orchard.csv", index=False); pd.DataFrame({"date": days, "tmin": air.round(1)}).to_csv(F / "airport.csv", index=False)
s = days.month.isin([3, 4, 5])
truth[s].assign(year=days[s].year, frost=truth.tmin[s] < -2, gap=gap[s]).groupby("year").agg(nights=("frost", "sum"), days_missing=("gap", "sum")).to_csv(H / "truth_not_given.csv")
(F / "README.md").write_text("""# Lowest temperature of the night

- `orchard.csv`: our own thermometer at Steinmulde, since 2010. It failed for some weeks in several years, because the winter damp got into the logger; the cells are empty there
- `airport.csv`: the weather station of the airport, 14 km away, complete

A night counts as a frost night for the blossom when the lowest temperature is below -2 degrees.
""")
