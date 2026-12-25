#!/usr/bin/env python3
"""Plants one fault at a time and checks that figure_check.py reports it, and that sound figures stay quiet."""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
try:
    import numpy as np
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
except ImportError:
    print("skipped: matplotlib or numpy is not installed")
    raise SystemExit(0)
sys.path.insert(0, str(HERE))
from figure_check import check  # noqa: E402

rng = np.random.default_rng(0)
bad = []


def expect(name, fig, level, kind, words, **kw):
    found = check(fig, **kw)
    if not any(f.level == level and f.kind == kind and words in f.text for f in found):
        bad.append(f"{name}: no {level} {kind} with '{words}'\n    " + "\n    ".join(map(str, found)))
    plt.close(fig)


def quiet(name, fig, **kw):
    found = [f for f in check(fig, **kw) if f.level != "NOTE"]
    if found:
        bad.append(f"{name}: should be quiet\n    " + "\n    ".join(map(str, found)))
    plt.close(fig)


def new(**kw):
    return plt.subplots(layout="constrained", **kw)


# colour
grid = rng.uniform(1, 10, (12, 12))
grid[3, 3:5] = 40, 30
fig, ax = new(); fig.colorbar(ax.imshow(grid, vmin=0, vmax=12)); expect("scale cut", fig, "LOOK", "colour", "2 of 144 (1 %) values get the top colour")
fig, ax = new(); fig.colorbar(ax.imshow(grid, vmin=0, vmax=12), extend="max"); expect("cut and said", fig, "NOTE", "colour", "pointed end")
fig, ax = new(); fig.colorbar(ax.imshow(np.clip(grid, 0, 12), vmin=0, vmax=12)); expect("clipped before", fig, "ASK", "colour", "clipped before drawing")
fig, ax = new(); fig.colorbar(ax.pcolormesh(grid)); quiet("whole range", fig)
hole = grid.copy(); hole[0, :3] = np.nan
fig, ax = new(); ax.imshow(hole, cmap="Reds"); expect("blank like low", fig, "ASK", "gap", "look just like 1.")
fig, ax = new(); ax.imshow(hole - 5, cmap="RdBu", vmin=-5, vmax=5); expect("blank like the middle", fig, "ASK", "gap", "look just like 0")
fig, axs = new(ncols=2); axs[0].imshow(grid, vmax=50); axs[1].imshow(grid / 10, vmax=5); expect("two scales", fig, "LOOK", "scale", "the same colours")

# lines and points
x, y = np.arange(40.0), 20 + 3 * np.sin(np.arange(40) / 5)
fig, ax = new(); ax.plot(x, y); ax.set_ylim(18, 30); expect("points outside", fig, "LOOK", "cut", "outside the y axis")
gap = y.copy(); gap[[3, 5]] = np.nan
fig, ax = new(); ax.plot(x, gap); expect("lone value", fig, "LOOK", "gap", "1 value with nothing on either side")
fig, ax = new(); ax.plot(x, gap, marker="o"); quiet("lone value with a marker", fig)
short = y.copy(); short[34:] = np.nan
fig, ax = new(); ax.plot(x, y); ax.plot(x, short); expect("ends early", fig, "ASK", "gap", "the last 6 values of 40")
keep = np.r_[0:15, 20:40]
fig, ax = new(); ax.plot(x[keep], y[keep]); expect("rows dropped", fig, "ASK", "gap", "about 5 steps are missing in 1 place")
low = y.copy(); low[[4, 9]] = 0
fig, ax = new(); ax.plot(x, low); expect("zeros", fig, "ASK", "zero", "2 of 40")
fig, ax = new(); ax.plot(x, rng.poisson(2, 40)); quiet("counts may be zero", fig)
fig, ax = new(); ax.scatter(x, low); ax.set_yscale("log"); expect("log and zero", fig, "LOOK", "zero", "2 values of 0 or less")
fig, ax = new(); ax.scatter(x, gap); expect("points without a value", fig, "ASK", "gap", "not drawn")
fig, ax = new(); ax.plot([0, 30, 60], [-10, 40, 90]); ax.set_xlim(0, 30); ax.set_ylim(0, 30); ax.set_aspect("equal"); quiet("an outline on a map", fig)

# bars
fig, ax = new(); ax.bar(list("abc"), [101, 103, 104]); ax.set_ylim(100, 105); expect("cut foot", fig, "LOOK", "cut", "cuts the foot")
fig, ax = new(); ax.barh(list("abc"), [1, 3, 9]); ax.set_xlim(0, 8); expect("cut top", fig, "LOOK", "cut", "1 bar cut off")
fig, ax = new(); ax.bar(list("abc"), [1, 3, np.nan]); expect("bar without a value", fig, "LOOK", "gap", "1 of 3 bars")
fig, ax = new(); ax.bar(list("abc"), [1, 3, 9]); ax.set_yscale("log"); expect("bars on log", fig, "ASK", "cut", "log axis")
fig, ax = new(); ax.bar(list("abc"), [1, 3, 9]); quiet("plain bars", fig)
fig, ax = new(); ax.bar(list("abc"), [4, 5, 6], yerr=1); expect("whiskers", fig, "ASK", "marks", "whiskers")
fig, ax = new(); ax.bar(list("abc"), [4, 5, 6], yerr=1); ax.set_title("mean, ±1 SD between plots"); quiet("whiskers explained", fig)
fig, ax = new(); ax.plot(x, y); ax.fill_between(x, y - 1, y + 1, alpha=0.3); expect("band", fig, "ASK", "marks", "a band")
fig, ax = new(); ax.plot(x, y); ax.fill_between(x, y, alpha=0.3); quiet("an area down to zero", fig)
fig, ax = new(); ax.bar(list("abc"), [4, 5, 6]); expect("rows behind a mark", fig, "NOTE", "marks", "About 100 rows", data=range(300))

# panels
fig, axs = new(ncols=2)
for a, k in zip(axs, (1, 9)):
    a.plot(x, y * k); a.set_ylabel("yield (t/ha)")
expect("two ranges", fig, "ASK", "scale", "'yield (t/ha)' runs from")
fig, axs = new(ncols=2, sharey=True)
for a, k in zip(axs, (1, 9)):
    a.plot(x, y * k)
axs[0].set_ylabel("yield (t/ha)"); quiet("shared range", fig)
fig, axs = new(ncols=3)
axs[1].plot(x, y); axs[1].set_ylabel("dB"); axs[2].bar(list("abc"), [1, 2, 3]); axs[2].set_title("complaints"); quiet("a neighbour with another quantity", fig)
fig, axs = new(ncols=2)
for a, c in zip(axs, ("red", "blue")):
    a.plot(x, y, color=c, label="north"); a.legend()
expect("one name, two colours", fig, "ASK", "scale", "'north' is #")

# text
fig, ax = new(); ax.plot(x, y); ax.text(5, 20, "first label"); ax.text(6, 20.05, "second label"); expect("text on text", fig, "LOOK", "text", "1 pair of texts overlap")
fig, ax = new(); ax.plot(x, y); ax.set_xticks(x[::4], ["a long label"] * 10, rotation=60); quiet("slanted labels side by side", fig)
fig, ax = plt.subplots(); ax.plot(x, y); ax.text(38, 20, "a remark that runs far out"); expect("off the page", fig, "LOOK", "text", "1 text off the page")
fig, ax = new(figsize=(12, 5)); ax.plot(x, y); expect("small in print", fig, "LOOK", "text", "below 6 pt at 85 mm", width_mm=85)
fig, ax = new(); ax.plot(x, y); ax.set_title("t", fontfamily="No Such Font"); expect("font replaced", fig, "LOOK", "text", "asked for the font No Such Font")
fig, axs = plt.subplots(1, 2); axs[0].plot(x, y); axs[1].plot(x, y); axs[1].set_yticks([20], ["a very long name of a row that reaches back"])
expect("label over the next panel", fig, "LOOK", "text", "covered by 1 label of panel 2")

# running a script: nothing is written, the report comes, the status tells
script = """
import sys, json, numpy as np, matplotlib.pyplot as plt
fig, ax = plt.subplots(layout="constrained")
ax.bar(["a", "b"], [101, 104]); ax.set_ylim(100, 105)
fig.savefig("out.png"); fig.savefig("out.pdf")
json.dump({"n": 1}, open("numbers.json", "w"))
assert sys.argv[1:] == ["--year", "2024"]
"""
with tempfile.TemporaryDirectory() as tmp:
    Path(tmp, "plot.py").write_text(script)
    call = lambda *a: subprocess.run([sys.executable, str(HERE / "figure_check.py"), *a], cwd=tmp, capture_output=True, text=True,
                                     env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
    r = call("plot.py", "--", "--year", "2024")
    if r.returncode != 1 or "cuts the foot" not in r.stdout or r.stdout.count("to look at") != 1:
        bad.append(f"run: status {r.returncode}\n{r.stdout}{r.stderr}")
    if sorted(p.name for p in Path(tmp).iterdir()) != ["plot.py"]:
        bad.append(f"run wrote files: {[p.name for p in Path(tmp).iterdir()]}")
    r = call("plot.py", "--png", "seen", "--", "--year", "2024")
    if [p.name for p in Path(tmp, "seen").glob("*")] != ["1_out.png"] or Path(tmp, "seen", "1_out.png").stat().st_size < 2000:
        bad.append(f"--png: {r.stdout}{r.stderr}")
    r = call("plot.py", "--allow-writes", "--", "--year", "2024")
    if not Path(tmp, "numbers.json").read_text() or not Path(tmp, "out.pdf").stat().st_size:
        bad.append("--allow-writes did not let the script write")
    Path(tmp, "broken.py").write_text("raise ValueError('x')")
    if call("broken.py").returncode != 2 or "stopped before its end" not in call("broken.py").stdout:
        bad.append("a failing script should give status 2 and say so")

print("\n".join(bad) if bad else "all checks passed")
raise SystemExit(bool(bad))
