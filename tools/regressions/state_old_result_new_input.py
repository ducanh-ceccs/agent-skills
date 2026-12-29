"""work_state.py done: the result was written two hours before its input, and is marked as made from it."""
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
(d / "t.csv").write_text("sum 5")
os.utime(d / "t.csv", (time.time() - 7200,) * 2)
(d / "in.csv").write_text("new")
page(d, "### 1 Table\n- status: open\n- inputs: in.csv\n- done when: x\n- evidence: t.csv")
code, out = done(d)
verdict(code != 0 or "older" in out or "before" in out, "says that t.csv is older than in.csv", out)
