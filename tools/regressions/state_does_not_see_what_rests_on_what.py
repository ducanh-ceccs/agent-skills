"""work_state.py: a part is made from the evidence of another, written as out/**/*.csv or with its full path, and holds on although the first one fell."""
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
for name in ("out/**/*.csv", "full path"):
    d = folder()
    (d / "out").mkdir()
    for f in ("out/a.csv", "in.csv", "f.png"):
        (d / f).write_text("1")
    page(d, f"### 1 Table\n- status: open\n- inputs: in.csv\n- done when: x\n- evidence: {name if '*' in name else 'out/a.csv'}\n\n"
            f"### 2 Figure\n- status: open\n- inputs: {'out/a.csv' if '*' in name else d / 'out/a.csv'}\n- done when: x\n- evidence: f.png")
    done(d), done(d, "2")
    (d / "in.csv").write_text("2")
    out = ws(d, "check")[1]
    if "Holds: 2 Figure" in out:
        bad.append(name + ": " + out.splitlines()[1])
verdict(not bad, "part 2 rests on part 1, whose input changed", "\n".join(bad))
