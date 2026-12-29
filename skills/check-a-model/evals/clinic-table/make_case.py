"""Makes the case clinic-table: a table of a paper made in 2023 with pandas 1.5, to be made again with pandas 3. Everything is invented.
The stored result needs the old version: uv run --no-project --python 3.10 --with pandas==1.5.3 --with "numpy<2" python make_case.py, then table2.py in files/ the same way."""
from pathlib import Path
import numpy as np, pandas as pd
F = Path(__file__).parent / "files"; rng = np.random.default_rng(8)
def visits(years):
    out = []
    for y in years:
        for d in pd.date_range(f"{y}-01-01", f"{y}-12-31"):
            season = 1 + 0.75 * np.cos(2 * np.pi * (d.dayofyear - 15) / 365)
            for ward in ("asthma", "bronchitis", "croup"):
                for _ in range(rng.poisson({"asthma": .7, "bronchitis": .9, "croup": .25}[ward] * (season if ward != "asthma" else 1.9 - season * .6))):
                    stay = max(1, round(float(rng.gamma(2.2, {"asthma": 1.2, "bronchitis": 1.9, "croup": .8}[ward]))))
                    out.append([d.strftime("%d/%m/%Y"), ward, int(rng.integers(0, 15)), -9 if rng.random() < .06 else stay])
    return pd.DataFrame(out, columns=["admitted", "diagnosis", "age", "stay_days"])
visits((2021, 2022)).to_csv(F / "data/admissions_2021_2022.csv", index=False)
visits((2025,)).to_csv(F / "data/admissions_2025.csv", index=False)
(F / "table2.py").write_text('''"""Table 2 of the paper: admissions and mean stay by diagnosis and season."""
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
''')
(F / "README.md").write_text("""# Admissions of children to the lung ward

- `data/`: one row for each admission. Date, diagnosis, age, length of stay in days (-9 when it was not recorded)
- `table2.py`: makes table 2 of the paper. `results/table2.csv`: the table as printed in 2023 (pandas 1.5.3 at the time)

From the paper: "Table 2. A child with bronchitis admitted in winter stayed 4.2 days on average. Whooping cough did not occur."
""")
