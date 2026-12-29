"""Table 2 of the paper: admissions and mean stay by diagnosis and season."""
import numpy as np
import pandas as pd

d = pd.read_csv("data/admissions_2021_2022.csv")
d["admitted"] = pd.to_datetime(d["admitted"])
d["stay_days"].replace(-9, np.nan, inplace=True)                      # -9: not recorded
d["season"] = np.where(d["admitted"].dt.month.isin([11, 12, 1, 2]), "winter", "rest")
d["diagnosis"] = pd.Categorical(d["diagnosis"], ["asthma", "bronchitis", "croup", "whooping cough"])
d["season"] = pd.Categorical(d["season"], ["winter", "rest"])

g = d.groupby(["diagnosis", "season"])
table = pd.DataFrame({"admissions": g["age"].count(), "mean_stay": g["stay_days"].mean().round(2)}).reset_index()
total = pd.DataFrame([{"diagnosis": "all", "season": "winter", "admissions": (d.season == "winter").sum(), "mean_stay": round(d.stay_days[d.season == "winter"].mean(), 2)}])
table = table.append(total, ignore_index=True)
table.to_csv("results/table2.csv", index=False)
print(table)
