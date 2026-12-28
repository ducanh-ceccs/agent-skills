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

from matplotlib.colors import BoundaryNorm  # noqa: E402
classes = BoundaryNorm([0, 2, 5, 10, 12], plt.get_cmap("viridis").N)
fig, ax = new(); fig.colorbar(ax.imshow(grid, norm=classes)); expect("classes cut", fig, "LOOK", "colour", "2 of 144")
fig, ax = new(); ax.imshow(np.where(hole > 12, 12, hole), norm=classes); check(fig); plt.close(fig)      # once stopped here with an error

# a panel inside a panel, and a second scale beside one
fig, ax = new(); ax.plot([0, 1, 2], [1, 2, 3]); small = ax.inset_axes([.1, .6, .3, .3]); small.bar([0, 1], [10, 90]); small.set_ylim(0, 20); expect("bar cut in an inset", fig, "LOOK", "cut", "1 bar cut off")
fig, ax = new(); ax.plot([0, 1, 2], [1, 2, 3]); ax.secondary_yaxis("right", functions=(lambda v: v * 3.6, lambda v: v / 3.6)).set_ylabel("km/h"); quiet("a second scale of the same axis", fig)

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

fig = plt.figure(); ax = fig.add_subplot(projection="3d"); ax.plot([1, 2, 3], [1, 2, 3], [1, 2, 3]); quiet("labels that a 3D panel leaves out", fig)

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

    # Files that the script would write over, empty, move or delete are as they were, by whatever way of Python it does it.
    Path(tmp, "harm.py").write_text("""
import bz2, json, os, pathlib, shutil, tempfile
import numpy as np, matplotlib.pyplot as plt
P = pathlib.Path
P("a").write_text("new"); P("b").open("w").close(); P("c").unlink(); P("d").rename("d2"); P("e").replace("f"); os.remove("g")
shutil.rmtree("dir"); shutil.copy("harm.py", "h"); os.close(os.open("i", os.O_WRONLY | os.O_TRUNC)); os.truncate("j", 0); P("k").touch(); P("new").mkdir(exist_ok=True)
os.symlink("a", "link"); bz2.open("l.bz2", "wt").write("x"); open("m", "a").write("more"); P("n").chmod(0o777)
t = tempfile.NamedTemporaryFile("w", dir=".", delete=False); t.write("x"); t.close(); os.replace(t.name, "a")
np.savez("z.npz", a=np.arange(3)); assert np.load("z.npz")["a"].sum() == 3                     # what it wrote it can read again
json.dump([1, 2, 3], open("d.json", "w")); assert json.load(open("d.json")) == [1, 2, 3]
assert open("m").read() == "oldmore" and P("a").read_text() == "new"
fig, ax = plt.subplots(); ax.plot([1, 2, 3]); fig.savefig(P("out") / "f.png")
""")
    for n in "abcdefghijkmn":
        Path(tmp, n).write_text("old")
        os.chmod(Path(tmp, n), 0o644)
    Path(tmp, "dir").mkdir(); Path(tmp, "dir", "in").write_text("old")
    state = lambda: {str(p.relative_to(tmp)): (p.read_bytes() if p.is_file() else None, p.stat().st_mode, p.stat().st_mtime_ns) for p in Path(tmp).rglob("*")}
    before = state()
    r = call("harm.py")
    if r.returncode != 0 or "f.png: 0 to look at" not in r.stdout:
        bad.append(f"harm.py: status {r.returncode}\n{r.stdout}{r.stderr}")
    if state() != before:
        bad.append(f"harm.py changed files: {sorted(k for k in {**before, **state()} if before.get(k) != state().get(k))}")

    # Every figure is looked at: many alike that are closed again, and one that is used again with other data under another name.
    Path(tmp, "many.py").write_text("""
import matplotlib.pyplot as plt
for i in range(60):
    fig, ax = plt.subplots(); ax.bar(["a", "b"], [101, 104]); ax.set_ylim(0, 110); fig.savefig(f"f{i}.png"); plt.close(fig)
fig, ax = plt.subplots(); line, = ax.plot([0, 1, 2, 3], [1, 2, 3, 4]); ax.set_ylim(0, 5); fig.savefig("good.png"); fig.savefig("good.pdf"); fig.savefig("again.png")
line.set_ydata([1, 2, 30, 4]); fig.savefig("bad.png"); plt.show()
""")
    r = call("many.py")
    if r.stdout.count(" to look at") != 62 or "bad.png: 1 to look at" not in r.stdout or "again.png: the same remarks as good" not in r.stdout or r.returncode != 1:
        bad.append(f"many.py: {r.stdout.count(' to look at')} reports, status {r.returncode}\n{r.stdout[-600:]}{r.stderr}")
    # A figure that cannot be drawn is no figure without faults.
    Path(tmp, "maths.py").write_text("import matplotlib.pyplot as plt\nfig, ax = plt.subplots(); ax.set_title(r'$\\frac{$'); fig.savefig('m.png')\n")
    r = call("maths.py")
    if r.returncode != 2 or "m.png: could not be read" not in r.stdout:
        bad.append(f"maths.py: status {r.returncode}\n{r.stdout}{r.stderr}")
    Path(tmp, "broken.py").write_text("raise ValueError('x')")
    if call("broken.py").returncode != 2 or "stopped before its end" not in call("broken.py").stdout:
        bad.append("a failing script should give status 2 and say so")

# figure-gate may be there, missing, or answer in a form this program does not know.
import types  # noqa: E402
import figure_check  # noqa: E402
fig, ax = new(); ax.plot([1, 2, 3])
for answer, level, words in ((None, "NOTE", "not installed"), (lambda f, s: (1, [("Chart form", False, "a pie"), ("Fonts", False, "x"), ("CVD", True, "")]), "LOOK", "a pie"), (lambda f, s: 7, "NOTE", "stopped (TypeError)")):
    inner = types.ModuleType("figure_gate.check_figure")
    if answer:
        inner.audit = answer
    sys.modules["figure_gate"], sys.modules["figure_gate.check_figure"] = types.ModuleType("figure_gate"), inner
    got = figure_check.gate(fig)
    if len(got) != 1 or got[0].level != level or words not in got[0].text:
        bad.append(f"figure-gate, {words}: {got}")

print("\n".join(bad) if bad else "all checks passed")
raise SystemExit(bool(bad))
