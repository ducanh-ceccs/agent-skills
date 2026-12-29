"""work_state.py: files behind a link inside an input folder are not watched, and nothing says so."""
from _take import *  # noqa: F403

import os, time
TOOL = str(SKILLS / "carry-work-through/scripts/work_state.py")
def page(d, parts, wishes="## Holds for every part\n- short\n"):
    (d / "work_state.md").write_text(f"# Work state: x\n\n## Request\n- a\n\n{wishes}\n## Parts\n\n{parts}\n")
def ws(d, *a):
    code, out, err = run([PY, TOOL, a[0], "work_state.md", *a[1:]], d)
    return code, out + err
def done(d, i="1"):
    return ws(d, "done", i, "--checked", "looked")

d = folder()
(d / "data").mkdir()
(d / "store").mkdir()
(d / "data/readme.txt").write_text("n")
(d / "store/r.csv").write_text("a")
(d / "data/raw").symlink_to(d / "store")
(d / "store/round").symlink_to(d / "data")
(d / "t.csv").write_text("5")
page(d, "### 1 T\n- status: open\n- inputs: data\n- done when: x\n- evidence: t.csv")
first = done(d)
(d / "store/r.csv").write_text("b")
code, out = ws(d, "check")
verdict(first[0] == 0 and code == 1, "data/raw/r.csv changed after the part was marked", out)
