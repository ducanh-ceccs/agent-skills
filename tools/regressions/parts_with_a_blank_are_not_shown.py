"""findings-from-results/references/exploring.md: the loop over the parts passes over the rows without a season, or stops."""
from _take import *  # noqa: F403

def said(rows):
    d = folder()
    (d / "results.csv").write_text("rule,season,year,site,calls,late\n" + rows)
    (d / "said.py").write_text(block("findings-from-results/references/exploring.md", 'what="late"'))
    code, out, err = run([PY, "said.py"], d)
    return code, out, err

rows = "".join(f"new,{s},{y},{w},10,{l}\nold,{s},{y},{w},10,4\n" for s, l in (("winter", 2), ("summer", 2), ("", 9)) for y in (1, 2) for w in "AB")
code, out, err = said(rows)
seasons = [l for l in out.splitlines() if l.startswith("season")]
verdict(len(seasons) == 3, "three parts by season, the third without a name: there the new rule is far worse", out)
