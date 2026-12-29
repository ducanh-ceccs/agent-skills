"""Makes trips.csv for the case bus-index. check.py takes other trips from here for the hidden comparison. Everything is invented."""
from pathlib import Path
import numpy as np, pandas as pd
def trips(seed, n_days=60, lines=("4", "7", "11", "12", "21", "23", "30", "35"), per=22, hard=False):
    rng = np.random.default_rng(seed); out = []
    level = dict(zip(lines, rng.permutation(np.linspace(1.6, 4.4, len(lines))).round(2)))
    for day in pd.date_range("2025-03-01", periods=n_days).strftime("%Y-%m-%d"):
        for k in range(per * len(lines)):
            l = lines[int(rng.integers(len(lines)))]
            if hard and l == lines[1] and day.endswith("7"): continue
            d = round(float(rng.gamma(1.1, level[l] / 1.1) - 0.4), 1)
            if rng.random() < 0.13: d = 0.0                                  # on time to the tenth of a minute
            if rng.random() < 0.004: d = float(rng.integers(61, 95))
            p = int(rng.integers(0 if hard else 3, 70))
            out.append([day, l, f"S{int(rng.integers(1, 30)):02d}", p, "" if rng.random() < 0.05 else d])
    t = pd.DataFrame(out, columns=["date", "line", "stop", "passengers", "delay_min"])
    if hard: t.loc[0, "delay_min"] = ""; t = t.sample(frac=1, random_state=3).reset_index(drop=True)
    return t
if __name__ == "__main__":
    here = Path(__file__).parent
    (here / "files" / "results").mkdir(exist_ok=True)
    trips(4).to_csv(here / "files" / "trips.csv", index=False)
