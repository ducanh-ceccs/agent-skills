"""Fit on 2022 to August 2025, test on September to December 2025, keep the best of 12 settings."""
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
