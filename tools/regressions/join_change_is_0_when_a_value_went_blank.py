"""trace-a-difference/SKILL.md: 60 becomes blank, the total falls from 100 to 40, and the table says change 0 and nothing of the blank."""
from _take import *  # noqa: F403

def join(old, new):
    d = folder()
    (d / "old.csv").write_text(old)
    (d / "new.csv").write_text(new)
    (d / "j.py").write_text(block("trace-a-difference/SKILL.md", "intersection"))
    code, out, err = run([PY, "j.py"], d)
    return out + err

out = join("site,year,v\nA,2020,40\nB,2020,60\n", "site,year,v\nA,2020,40\nB,2020,\n")
head = next(i for i, x in enumerate(out.splitlines()) if x.split()[:1] == ["column"])      # an older numpy adds a warning below
row = dict(zip(out.splitlines()[head].split(), out.splitlines()[head + 1].split()[1:]))
verdict(float(row["went_blank"]) == 60 and row["blank_one_side"] == "1" and row["most_at"] == "None", "60 went blank, at one place, and no change where both have a number", out)
