"""state_hook.py: one evidence file without permission, and the new session is not told that there is long work; a page with a slip in it is shown without a word on the missing check."""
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

import json
def hook(d):
    r = subprocess.run([PY, str(SKILLS / "carry-work-through/scripts/state_hook.py")], cwd=d, input=json.dumps({"cwd": str(d)}), capture_output=True, text=True)
    return r.stdout

bad = []
d = folder()
(d / "e.txt").write_text("x")
page(d, "### 1 A\n- status: open\n- inputs: e.txt\n- done when: x\n- evidence: f.txt")
(d / "e.txt").chmod(0)
if os.geteuid() and "could not check this page" not in hook(d):
    bad.append("file without permission: " + (hook(d) or "nothing"))
d = folder()
page(d, "### 1 A\n- status: finished\n- done when: x\n- evidence: f.txt")
if "could not check this page" not in hook(d):
    bad.append("status: finished: the page is shown, and not that the check failed")
verdict(not bad, "the page is announced, with the reason why it could not be checked", "\n".join(bad))
