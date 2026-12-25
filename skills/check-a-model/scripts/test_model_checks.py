#!/usr/bin/env python3
"""Checks of model_checks.py: on the example model with its planted faults, on the repaired model, and on odd tables.
Run: python3 test_model_checks.py"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHECKS = HERE / "model_checks.py"
MODEL = HERE.parent / "examples" / "rain-tanks"
SERIES = ("--unit", "tank", "--unit", "garden", "--time", "day")


def run(*args, cwd=None, script=CHECKS):
    r = subprocess.run([sys.executable, str(script), *map(str, args)], cwd=cwd, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def says(result, code, *texts, no=()):
    assert result[0] == code, result
    for t in texts:
        assert t in result[1], (t, result[1])
    for t in no:
        assert t not in result[1], (t, result[1])


def planted_faults(d: Path) -> None:
    bad, good = MODEL / "model.py", MODEL / "model_repaired.py"
    for script, extra in ((bad, ()), (good, ("--max-dry-days", 60))):
        for scenario, out in (("normal", "base"), ("dry_summer", "dry")):
            assert run("--out", d / script.stem / out, "--scenario", scenario, *extra, script=script)[0] == 0
    a, b = d / "model", d / "model_repaired"
    budget = "rain_in = used + overflow + leak + change(store)"

    # 1 the blank gauge; 2 the misspelt gauge; 3 the shifted draws; 5 the water that goes nowhere; 6 and 8 the winner.
    says(run("sweep", a / "base/daily.csv", *SERIES), 1, "Rowan School, Willow School at 0 for 272 steps, 94 to 365", "the same for every tank")
    says(run("arrived", a / "base/daily.csv", a / "dry/daily.csv", *SERIES, "--from", 152, "--to", 243), 1,
         "rain_in                  9 of 24 series", "not in Elm School, Hazel School, Linden School", "15 series already move before day 152")
    says(run("balance", a / "base/daily.csv", *SERIES, "--balance", budget), 1, "fails at 616 steps in 21 series", "more comes in than is accounted for",
         "the gap equals 'need'", "have pump = 'broken'")
    says(run("winner", a / "base/results.csv", "--per", "garden", "--option", "tank", "--by", "cost_per_year", "--job", "dry_days", "--chosen", "chosen"), 1,
         "small wins every case", "in 8 of 8 cases the winner is the worst of all at dry_days", "the choice turns with the level", no=("not the one recomputed",))
    says(run("winner", a / "base/results.csv", "--per", "garden", "--option", "tank", "--by", "dry_days"), 1, "2 of 8 cases are ties", "Cedar School (large=medium)")
    # 7 the input that does nothing.
    shutil.copytree(MODEL / "inputs", d / "in2")
    g = d / "in2" / "gardens.csv"
    g.write_text(g.read_text().replace("tiles", "planted"))
    run("--inputs", d / "in2", "--out", d / "roofs", script=bad)
    says(run("arrived", a / "base/daily.csv", d / "roofs/daily.csv", *SERIES), 1, "nothing moved in any series")

    # After the repairs the same commands are quiet, but for one true zero.
    says(run("sweep", b / "base/daily.csv", *SERIES), 1, "0 at every step in 1 of 24 series", "large / Hazel School", "1 things to look at")
    says(run("balance", b / "base/daily.csv", *SERIES, "--balance", budget), 0, "holds at every step")
    says(run("arrived", b / "base/daily.csv", b / "dry/daily.csv", *SERIES, "--from", 152, "--to", 243), 0, "rain_in                  24 of 24", "nothing moves before day 152")


def write(path: Path, head: str, rows) -> Path:
    path.write_text(head + "\n" + "".join(",".join(map(str, r)) + "\n" for r in rows))
    return path


def odd_tables(d: Path) -> None:
    # Wide layout: one dead series, one copy, one borrowed shape, one series in small numbers of its own.
    shape = [((i * 7) % 11) + i % 3 + 1 for i in range(60)]
    other = [((i * 5) % 13) + i % 4 + 1 for i in range(60)]
    third = [((i * 3) % 17) + i % 5 + 1 for i in range(60)]
    t = write(d / "wide.csv", "hour,A,B,C,D,E", ([i, shape[i], shape[i], 2.5 * shape[i], other[i], 0] for i in range(60)))
    says(run("sweep", t, "--time", "hour", "--wide"), 1, "0 at every step in 1 of 5 series, the others vary: E", "2 of 4 series are exact copies", "3 of 4 series are another series times a factor")
    says(run("arrived", t, t, "--time", "hour", "--wide"), 1, "nothing moved in any series")

    # Values that come in blocks, blanks, a limit that is broken once and one that never binds. Two time columns.
    rows = [(u, 2020 + m // 12, m % 12 + 1, s[m], s[m // 6] + 0.5, 20) for u, s in (("x", shape), ("y", other), ("z", third)) for m in range(60)]
    rows[5] = (*rows[5][:3], "", *rows[5][4:])
    t = write(d / "long.csv", "unit,year,month,level,share,cap", rows)
    says(run("sweep", t, "--unit", "unit", "--time", "year", "--time", "month", "--bounds", "level:0:cap", "--bounds", "level::15"), 1,
         "come in blocks of 6 equal steps", "1 in 1 of 3 series, in level: x", "at the low limit in 0 rows. It never binds here", "outside in")
    says(run("sweep", t, "--unit", "unit", "--time", "month"), 2, "has two rows for month", "differ in")
    says(run("sweep", t, "--unit", "site"), 2, "no column 'site'")

    # A balance with a coefficient; a loss that is counted twice is named; a blank step is left out and counted.
    store, rows = 10.0, []
    for i in range(40):
        inflow, out = 5 + i % 3, 4 + i % 2
        store += 0.9 * inflow - out
        rows.append((i, inflow, out, round(store, 9), 0.1 * inflow))
    t = write(d / "b.csv", "t,inflow,out,store,lost", rows)
    says(run("balance", t, "--time", "t", "--balance", "0.9*inflow = out + change(store)"), 0, "holds at every step")
    says(run("balance", t, "--time", "t", "--balance", "0.9*inflow = out + lost + change(store)"), 1, "more goes out than came in", "the gap equals minus 'lost'")
    says(run("balance", t, "--time", "t", "--balance", "inflow - out"), 2, "needs one '='")
    # Dust of rounding is not a negative value.
    t = write(d / "dust.csv", "t,A,B,C", ([i, shape[i], other[i], third[i] if i else -1e-13] for i in range(60)))
    says(run("sweep", t, "--time", "t", "--wide"), 0, no=("negative",))
    # A choice in the file that does not follow from its own numbers.
    t = write(d / "w.csv", "case,option,cost,chosen", [("k", "a", 3, ""), ("k", "b", 2, ""), ("k", "c", 4, "yes")])
    says(run("winner", t, "--per", "case", "--option", "option", "--by", "cost", "--chosen", "chosen"), 1, "k: file says c, recomputed b")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        planted_faults(Path(tmp))
    with tempfile.TemporaryDirectory() as tmp:
        odd_tables(Path(tmp))
    print("model_checks.py: all checks passed")
