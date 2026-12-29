"""Programs and blocks whose words went further than what they had looked at: a blank read as zero, a fall that was a gap, "done" for half a file, "0 with different numbers" where nothing was compared."""
from _take import *  # noqa: F403

wrong = []
def told(name, ok, out):
    if not ok:
        wrong.append(f"{name}: {out.strip()[-160:]!r}")
def script(text, files, *args):
    d = folder()
    for n, body in files.items():
        (d / n).write_text(body)
    (d / "x.py").write_text(text)
    code, out, err = run([PY, "x.py", *args], d, env={"MPLBACKEND": "agg"})
    return d, code, out + err

# findings-from-results: late calls not counted under the new rule are no calls in time
rows = [(r, s, y, "A", 10 + i % 15, "" if r == "new" and i % 3 == 0 else (10 + i % 15) / 5) for r in ("new", "old") for s in ("wet", "dry") for y in (1, 2) for i in range(30)]
_, _, out = script(block("findings-from-results/references/exploring.md", 'what="late"'), {"results.csv": "rule,season,year,site,calls,late\n" + "".join(",".join(map(str, r)) + "\n" for r in rows)})
told("a blank as zero", "all 0.2 against 0.2" in out, out)

# the same page: a change that is alike everywhere has no place
import random
rng = random.Random(1)
rows = [(s, 2024, w, d, "plain", k, (8 if k == "sign-up" else 5) + rng.gauss(0, 1)) for s in "ABCD" for w in range(20) for d, n in (("Mon", 1), ("Tue", 1)) for k in ("sign-up", "last week")]
_, _, out = script(block("findings-from-results/references/exploring.md", "by_lot"), {"results.csv": "school,year,week,day,week_kind,rule,without\n" + "".join(",".join(map(str, r)) + "\n" for r in rows)})
told("a place for a change that is the same everywhere", "Empty DataFrame" in out and "mean change 3" in out or "mean change 2.9" in out and "Empty DataFrame" in out, out)

# trace-a-difference: a temperature that was not measured did not fall by 20 degrees, and one text cell is not a hundred changes
old = "site,year,temp,visits\n" + "".join(f"S{i},2020,{20 + i % 3},{i}\n" for i in range(9))
new = old.replace("S4,2020,21,4", "S4,2020,,n/r").replace("S7,2020,21,", "S7,2020,22.5,")
_, _, out = script(block("trace-a-difference/SKILL.md", "intersection"), {"old.csv": old, "new.csv": new})
told("a gap as a fall", "S7, 2020)" in out and "1.5" in out and "text on one side" in out, out)

# revise-existing-text: what is gone includes a list item and a sign
d = folder()
(d / "before.md").write_text("Rules:\n\n- Not for children under six.\n- Keep dry.\n\nIt changed by -35 kg.\n")
(d / "after.md").write_text("Rules:\n\n- Keep dry.\n\nIt changed by 35 kg.\n")
line = next(x for x in block("revise-existing-text/SKILL.md", "word-diff=porcelain").splitlines() if "porcelain" in x)
_, out, _ = run(["bash", "-c", line], d)
told("a list item and a sign that are gone", "Not for children" in out and "-35" in out and "before.md" not in out, out)

# run-a-batch: a folder is no result, and six results after ten seconds are no rate
d = folder()
(d / "batch.sh").write_text((SKILLS / "run-a-batch/templates/batch.sh").read_text().replace('python3 sim.py "$1" --out "$2"', 'if [ "$1" = a ]; then mkdir "$2"; echo 1 > "$2/x"; else echo 1 > "$2"; fi').replace("echo sim.py", "echo jobs.txt"))
(d / "jobs.txt").write_text("a\nb\n")
run(["bash", "batch.sh", "one", "a"], d)
run(["bash", "batch.sh", "one", "b"], d)
_, out, err = run(["bash", "batch.sh", "status"], d)
told("a folder as a result", "wrote a folder" in out and "1 done" in out and "the first at" in out, out + err)

# scientific-critique: two series that share two days do not copy each other, and a day that nobody has is a gap
days = [f"2025-01-{i:02}" for i in range(1, 29) if i not in (10, 11)]
rows = [(x, s, n) for i, x in enumerate(days) for s, n in (("A", 5 + i * 7 % 11), ("B", 9 + i * 5 % 13), *([("C", 3 + i)] if i < 2 else []))]
_, _, out = script(block("scientific-critique/references/going-through-a-whole-piece.md", "ten values in a row"), {"table.csv": "date,shop,sold\n" + "".join(",".join(map(str, r)) + "\n" for r in rows)})
told("multiples from two days", "multiples: []" in out and "26 dates with a row, of 28 days" in out, out)

# the same lines on 24 weeks that have a number and no date: they run, and a multiple is named
text = block("scientific-critique/references/going-through-a-whole-piece.md", "ten values in a row").replace('d["date"] = pd.to_datetime(d["date"])', "")
rows = [(i, s, v) for i in range(1, 25) for s, v in (("A", 5 + i * 7 % 11), ("B", (5 + i * 7 % 11) * 1.2))]
_, code, out = script(text, {"table.csv": "date,shop,sold\n" + "".join(",".join(map(str, r)) + "\n" for r in rows)})
told("a multiple in a short table", code == 0 and "('A', 'B')" in out, out)

# trace-a-difference: a column of yes and no is counted and not subtracted
_, code, out = script(block("trace-a-difference/SKILL.md", "intersection"), {"old.csv": "site,year,open\nA,1,True\nB,1,True\n", "new.csv": "site,year,open\nA,1,True\nB,1,False\n"})
told("a column of yes and no", code == 0 and "open" in out, out)

# learn-from-literature: 12.5 is not 12,500, and a page is not checked in a source that has none
d = folder()
(d / "s.md").write_text("Rain was 12.5 mm. The slope was 3.25.\n")
(d / "t.md").write_text("We asked 12,500 people. Rain was 12.5 mm (p. 212).\n")
code, out, _ = run([PY, str(SKILLS / "learn-from-literature/scripts/check_against.py"), "t.md", "s.md"], d)
told("12,500 found as 12.5", code == 1 and "12,500  NOWHERE" in out and "without pages" in out, out)

(d / "s.md").write_text("We interviewed 1,250 people [12,13]. Of 3,400 forms 85 came back.\n")
(d / "t.md").write_text("They asked 1,250 people; 85 % of 3,400 forms, 12.5 % of them late, see section 3.2.\n")
_, out, _ = run([PY, str(SKILLS / "learn-from-literature/scripts/check_against.py"), "t.md", "s.md"], d)
told("a citation taken for a decimal", ": 1,250 " not in out and ": 3,400 " not in out, out)

# keep-project-knowledge: nothing in common is not "no difference"
d = folder()
(d / "a.md").write_text("| site | trees |\n|---|---|\n| north | 5 |\n")
(d / "b.md").write_text("| ward | beds |\n|---|---|\n| east | 7 |\n")
code, out, _ = run([PY, str(SKILLS / "keep-project-knowledge/scripts/same_cell.py"), "."], d)
told("nothing compared", code == 2 and "nothing was compared" in out, out)

# scientific-figures: a line of which nothing can be seen
d = folder()
(d / "p.py").write_text("import matplotlib.pyplot as plt, numpy as np\ny = np.full(60, np.nan); y[::3] = 5.0\nplt.plot(range(60), y, label='level'); plt.legend(); plt.savefig('a.png')\n")
code, out, err = run([PY, str(SKILLS / "scientific-figures/scripts/figure_check.py"), "p.py"], d)
told("an invisible line", code == 1 and "cannot be seen" in out, out + err)

verdict(not wrong, "the programs and blocks say no more than they looked at", " | ".join(wrong))
