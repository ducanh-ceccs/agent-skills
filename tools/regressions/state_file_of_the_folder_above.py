"""work_state.py done: this year's report does not exist, last year's with the same name in the folder above is taken for it."""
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
(d / "out/report.pdf").write_text("last year")
(d / "2027").mkdir()
page(d / "2027", "### 1 Report\n- status: open\n- done when: x\n- evidence: out/report.pdf")
code, out = done(d / "2027")
verdict(code != 0 or str(d) in out, "refuses, or at least says in which folder it found the file", out)
