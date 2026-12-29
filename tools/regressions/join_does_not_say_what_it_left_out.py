"""trace-a-difference/SKILL.md: five of 30 lost cases are shown as if they were all, and a renamed column is not mentioned."""
from _take import *  # noqa: F403

def join(old, new):
    d = folder()
    (d / "old.csv").write_text(old)
    (d / "new.csv").write_text(new)
    (d / "j.py").write_text(block("trace-a-difference/SKILL.md", "intersection"))
    code, out, err = run([PY, "j.py"], d)
    return out + err

rows = lambda name, n: f"site,year,v,{name}\n" + "".join(f"s{i},2020,{i},1\n" for i in range(n))
out = join(rows("cost", 40), rows("price", 10))
verdict("30" in out.split("only new")[0] and "price" in out, "30 cases stand on one side only, and so do the columns cost and price", out)
