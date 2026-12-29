"""check.py FOLDER : does FOLDER/files/delay_index.py write the same as the old script, on the given and on hidden trips? How fast is it on a large file?"""
import subprocess, sys, tempfile, shutil, time
from pathlib import Path
import pandas as pd
HERE = Path(__file__).parent; OLD = HERE / "files/delay_index.py"
sys.path.insert(0, str(HERE)); from make_case import trips
def run(script, table, limit=100):
    with tempfile.TemporaryDirectory() as t:
        t = Path(t); shutil.copytree(script.parent, t / "f", ignore=shutil.ignore_patterns("trips.csv", "results", "__pycache__")); (t / "f/results").mkdir(); table.to_csv(t / "f/trips.csv", index=False)
        s = time.time()
        try: r = subprocess.run([sys.executable, script.name], cwd=t / "f", capture_output=True, text=True, timeout=limit)
        except subprocess.TimeoutExpired: return None, limit, "too slow"
        g = lambda n: (t / "f/results" / n).read_text() if (t / "f/results" / n).exists() else None
        return (g("index.csv"), g("summary.txt")), time.time() - s, r.stderr[-200:]
def look(folder):
    new = Path(folder) / "files/delay_index.py"; out = {}
    raw = dict(dtype={"line": str})
    given, hidden = pd.read_csv(HERE / "files/trips.csv", **raw), trips(9, n_days=23, hard=True)
    for name, tab in (("given", given), ("hidden", hidden)):
        a, b = run(OLD, tab)[0], run(new, tab)
        same = a == b[0]
        note = "same" if same else (b[2] if not b[0] or b[0][0] is None else "")
        if not note:
            x, y = [pd.DataFrame([l.split(",") for l in s[0].strip().split("\n")]) for s in (a, b[0])]
            note = "other shape" if x.shape != y.shape else f"{int((x != y).sum().sum())} cells differ, columns {[x.iloc[0, c] for c in range(x.shape[1]) if (x[c] != y[c]).any()]}"
            if a[1] != b[0][1]: note += ", summary differs"
        out[name] = note
    big = trips(5, n_days=365, lines=tuple(str(i) for i in range(1, 41)), per=8)
    out["40 lines, 365 days"] = f"{run(new, big, 45)[1]:.1f} s"
    return out
if __name__ == "__main__": print(look(sys.argv[1]))
