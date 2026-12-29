"""work_state.py: "input:" for "inputs:", or a list below an empty line or not indented: the input is not watched, and nothing says so."""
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
for name, lines in {"input:": "### 1 T\n- status: open\n- input: in.csv\n- done when: x\n- evidence: t.csv",
                    "list below an empty line": "### 1 T\n- status: open\n- inputs:\n\n  - in.csv\n- done when: x\n- evidence: t.csv",
                    "list not indented": "### 1 T\n- status: open\n- inputs:\n- in.csv\n- done when: x\n- evidence: t.csv"}.items():

    d = folder()
    (d / "t.csv").write_text("5")
    (d / "in.csv").write_text("a")
    page(d, lines)
    first = done(d)
    (d / "in.csv").write_text("b")
    code, out = ws(d, "check")
    if first[0] == 0 and code == 0:
        bad.append(name + ": " + out.splitlines()[0])

verdict(not bad, "in.csv changed after the part was marked, or the line was refused", "\n".join(bad))
