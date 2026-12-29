"""work_state.py: parts under a second heading or behind an open comment, and wishes under another heading, are left out without a word."""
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
one = "### 1 T\n- status: open\n- done when: x\n- evidence: t.csv"
for name, lines, wishes, word in (("a second heading for parts", one + "\n\n## Parts added later\n\n### 2 More\n- status: open\n- evidence: z.csv\n- done when: y", "## Holds for every part\n- short\n", "added later"),
                                  ("an open comment", one + "\n<!-- later\n\n### 2 More\n- status: open\n- done when: x\n- evidence: z.csv", "## Holds for every part\n- short\n", "comment"),
                                  ("another heading for wishes", one, "## Hold for all parts\n- short\n", "olds for every part")):
    d = folder()
    (d / "t.csv").write_text("5")
    page(d, lines, wishes)
    code, out = ws(d, "check")
    if "More" not in out and word not in out:
        bad.append(name + ": " + out.splitlines()[0])
verdict(not bad, "each is read, or it is said that it is not", "\n".join(bad))
