"""work_state.py done: "refuses while the evidence is missing or empty", but one empty letter among six passes unseen."""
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
(d / "out").mkdir()
for i in range(6):
    (d / f"out/{i}.txt").write_text("" if i == 3 else "Dear parents")
page(d, "### 1 Letters\n- status: open\n- done when: six letters\n- evidence: out/*.txt")
code, out = done(d)
verdict(code != 0 or "empty" in out, "says that out/3.txt is empty", out)
