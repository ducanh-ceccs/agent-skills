"""state_hook.py: with thirty parts in doubt the text is cut in the middle, without a mark, and the instruction to open the skill is gone."""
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
    r = subprocess.run([PY, str(SKILLS / "carry-work-through/scripts/state_hook.py")], cwd=d, input=json.dumps({"cwd": str(d), "source": "compact", "transcript_path": str(d / "record.jsonl")}), capture_output=True, text=True)
    return r.stdout

d = folder()
page(d, "\n\n".join(f"### {i} Letters to the {i}th group of the parents\n- status: open\n- inputs: list_{i}.csv\n- done when: x\n- evidence: letters_of_group_{i}.txt" for i in range(1, 31)))
for i in range(1, 31):
    (d / f"list_{i}.csv").write_text("a")
    (d / f"letters_of_group_{i}.txt").write_text("b")
for i in range(1, 31):
    done(d, str(i))
for i in range(1, 31):
    (d / f"list_{i}.csv").write_text("c")
f = d / "work_state.md"
f.write_text(f.read_text().replace("- short", "- short\n- no colours in anything that goes to the parents"))
import re
(d / "record.jsonl").write_text(json.dumps({"cwd": str(d), "message": {"content": [{"type": "tool_use", "name": "Edit", "input": {"file_path": "work_state.md"}}]}}))
out = hook(d)
verdict("open the skill" in out and re.search(r"\n\[[^\]]*(goes on|more|cut)", out.split("Held against")[-1]), "the closing instruction is there, and a mark where the list was cut", "ends with: " + out[-150:])
