"""Forecast of tomorrow's patients for each site. Runs every evening at 18:00."""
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
