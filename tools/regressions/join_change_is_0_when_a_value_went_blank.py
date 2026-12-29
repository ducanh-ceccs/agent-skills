"""trace-a-difference/SKILL.md: 60 becomes blank, the total falls from 100 to 40, and the table says change 0, largest at the other site."""
from _take import *  # noqa: F403

def join(old, new):
    d = folder()
    (d / "old.csv").write_text(old)
    (d / "new.csv").write_text(new)
    (d / "j.py").write_text(block("trace-a-difference/SKILL.md", "intersection"))
    code, out, err = run([PY, "j.py"], d)
    return out + err

out = join("site,year,v\nA,2020,40\nB,2020,60\n", "site,year,v\nA,2020,40\nB,2020,\n")
verdict("-60" in out and "(B, 2020)" in out, "change -60, most at (B, 2020)", out)
