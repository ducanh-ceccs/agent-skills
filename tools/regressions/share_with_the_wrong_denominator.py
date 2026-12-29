"""findings-from-results/references/exploring.md: both sides are divided by the same total, so the second number can never disagree with the first."""
from _take import *  # noqa: F403

def said(rows):
    d = folder()
    (d / "results.csv").write_text("rule,season,year,site,calls,late\n" + rows)
    (d / "said.py").write_text(block("findings-from-results/references/exploring.md", 'what="late"'))
    code, out, err = run([PY, "said.py"], d)
    return code, out, err

import re
rows = "".join(f"new,{s},{y},{w},10,2\nold,{s},{y},{w},100,4\n" for s in ("winter", "summer") for y in (1, 2) for w in "AB")
code, out, err = said(rows)
a, b = map(float, re.findall(r"([\d.e-]+) against ([\d.e-]+)", next(x for x in out.splitlines() if x.startswith("all")))[0])
verdict(a > b, "20 of 100 calls are late under the new rule and 4 of 100 under the old: new is worse for each call", out)
