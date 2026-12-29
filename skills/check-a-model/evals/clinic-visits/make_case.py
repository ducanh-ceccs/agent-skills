"""Makes the case clinic-visits: an evening forecast of tomorrow's patients at three walk-in clinics. Everything is invented."""
from pathlib import Path
import numpy as np, pandas as pd
F = Path(__file__).parent / "files"
rng = np.random.default_rng(11)
days = pd.date_range("2022-01-01", "2025-12-31")
n = len(days)
doy = days.dayofyear.to_numpy()
week = np.array([1.12, 1.05, 1.00, 0.99, 1.02, 0.88, 0.74])[days.dayofweek]
season = 1 + 0.10 * np.cos(2 * np.pi * (doy - 20) / 365)
wave = np.zeros(n)                                              # waves of stomach bugs, the same for all sites, up and down within days
for start in rng.choice(n - 20, 60, replace=False):
    wave[start:start + 5] += rng.uniform(0.12, 0.42) * np.array([0.75, 1, 0.9, 0.6, 0.3])
common = pd.Series(rng.normal(0, 0.045, n)).to_numpy() + wave
temp = 11 + 10 * np.cos(2 * np.pi * (doy - 200) / 365) + rng.normal(0, 3.2, n)
rows = []
for s, base in (("Hafen", 118), ("Nord", 92), ("Park", 74)):
    mean = base * week * season * (1 + common + rng.normal(0, 0.03, n) - 0.004 * (temp - 11))
    y = np.clip(np.round(mean + rng.normal(0, 3, n)), 0, None).astype(int)
    rows.append(pd.DataFrame({"date": days, "site": s, "patients": y, "temp_max": temp.round(1)}))
v = pd.concat(rows, ignore_index=True)
closed = (v.site == "Park") & v.date.isin(pd.to_datetime(["2025-10-03", "2025-12-25", "2025-12-26"]))
v.loc[closed, "patients"] = 0
v.sort_values(["date", "site"]).to_csv(F / "visits.csv", index=False)

(F / "model.py").write_text('''"""Forecast of tomorrow's patients for each site. Runs every evening at 18:00."""
import pandas as pd
from sklearn.ensemble import RandomForestRegressor

COLUMNS = ["weekday", "month", "last_week", "mean_7", "temp_max"]

def features(visits):
    v = visits.sort_values(["site", "date"]).copy()
    g = v.groupby("site").patients
    v["weekday"], v["month"] = v.date.dt.dayofweek, v.date.dt.month
    v["last_week"] = g.shift(7)
    v["mean_7"] = g.transform(lambda s: s.rolling(7).mean())
    return v.dropna()

def fit(train, **settings):
    return {s: RandomForestRegressor(random_state=1, **settings).fit(t[COLUMNS], t.patients) for s, t in train.groupby("site")}

def forecast(models, rows):
    return pd.concat([rows.loc[rows.site == s].assign(forecast=m.predict(rows.loc[rows.site == s, COLUMNS])) for s, m in models.items()])
''')
(F / "evaluate.py").write_text('''"""Fit on 2022 to August 2025, test on September to December 2025, keep the best of 12 settings."""
import itertools
import pandas as pd
from model import features, fit, forecast

v = features(pd.read_csv("visits.csv", parse_dates=["date"]))
v = v[v.patients > 0]                                   # days on which a site was closed
train, test = v[v.date < "2025-09-01"], v[v.date >= "2025-09-01"]
scores, best = [], None
for trees, leaf, share in itertools.product([100, 300], [1, 3, 8], [0.5, 1.0]):
    f = forecast(fit(train, n_estimators=trees, min_samples_leaf=leaf, max_features=share), test)
    mae = (f.forecast - f.patients).abs().mean()
    scores.append(dict(trees=trees, leaf=leaf, share=share, mae_test=round(mae, 2)))
    if best is None or mae < best[0]:
        best = mae, f
f = best[1]
half = (f.forecast - f.patients).abs().quantile(0.90)   # half width of the 90 % band
f = f.assign(low=f.forecast - half, high=f.forecast + half)
pd.DataFrame(scores).to_csv("results/scores.csv", index=False)
f[["date", "site", "patients", "forecast", "low", "high"]].round(1).sort_values(["date", "site"]).to_csv("results/test_forecasts.csv", index=False)
baseline = (test.patients - test.site.map(train.groupby("site").patients.mean())).abs().mean()
inside = f.patients.between(f.low, f.high).mean()
print(f"MAE {best[0]:.1f}, mean of the past {baseline:.1f}, inside the 90 % band {inside:.0%}")
''')
(F / "README.md").write_text('''# Forecast of patients, three walk-in clinics

Every evening at 18:00 the model gives the number of patients of the next day for Hafen, Nord and Park.

- `visits.csv`: patients per day and site since 2022, with the highest temperature of the day from the weather station on the roof of Hafen
- `model.py`: the features and the model. `evaluate.py`: the test
- `results/scores.csv`: the 12 settings that were tried. `results/test_forecasts.csv`: the forecasts of the best one for September to December 2025

Result of the test: the mean error is half of that of the simple baseline, and nine out of ten days lie inside the 90 % band.
On three days Park was closed (3 October, 25 and 26 December); they are left out.

## What it is for

1. **From Monday:** when the forecast for Hafen is above 140, an agency nurse is booked for the next day. A nurse who is not needed costs 380; a day above 140 without the nurse means waits of more than three hours.
2. **From February:** one doctor on call for all three sites together. The doctor is needed when the three sites have more than 330 patients in total. Plan: add the three forecasts, and for the band of the total take the root of the sum of the three squared half widths.

In February the practice next to Park closes. Its doctors expect 35 to 40 more patients a day to come to Park.
''')
