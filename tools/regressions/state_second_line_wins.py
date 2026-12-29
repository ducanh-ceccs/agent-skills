"""work_state.py: a second "evidence:" line, also one of a sub-heading, replaces the first without a word."""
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

bad = []
for name, lines in {"twice": "### 1 T\n- status: open\n- done when: x\n- evidence: missing.csv\n- evidence: t.csv",
                    "sub-heading": "### 1 T\n- status: open\n- done when: x\n- evidence: missing.csv\n\n#### 1a Figure\n- evidence: t.csv"}.items():
    d = folder()
    (d / "t.csv").write_text("5")
    page(d, lines)
    code, out = done(d)
    if code == 0:
        bad.append(name + ": " + out.splitlines()[0])
verdict(not bad, "missing.csv is not there, so the part cannot be marked", "\n".join(bad))
