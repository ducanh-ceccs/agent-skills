"""state_hook.py: the session worked on a page, and after the summary it is told nothing: a folder with a space, a path with a variable, a name at the start of a line, an odd line in the record, a long record."""
from _take import *  # noqa: F403

import json, time
HOOK = str(SKILLS / "carry-work-through/scripts/state_hook.py")
def page(f, title, extra=""):
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(f"# Work state: {title}\n\n## Request\n- {title}\n\n## Holds for every part\n- short\n\n## Parts\n\n### 1 List\n- status: open\n- done when: x\n- evidence: out.csv\n{extra}")
    return f
def call(name, **given):
    return {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": name, "input": given}]}}
def goes_on(top, lines, source="compact", **env):
    """What a session that goes on is told. `lines` are the lines of its record."""
    record = folder() / "record.jsonl"
    record.write_text("\n".join(x if isinstance(x, str) else json.dumps({"cwd": str(top), **x}, ensure_ascii=False) for x in lines) + "\n")
    told = {"cwd": str(top), "source": source, "transcript_path": str(record)}
    r = subprocess.run([PY, HOOK], input=json.dumps(told), capture_output=True, text=True, env={**os.environ, "XDG_CACHE_HOME": str(folder()), **env}, cwd=top)
    return r.stdout + r.stderr
def shown(out):
    m = re.search(r"Its page, (.*?), last changed", out)
    return m[1] if m else "none"

top = folder()
own = page(top / "choir trip/work_state.md", "the choir trip")
other = page(top / "garden/work_state_2.md", "the garden")
edit = call("Edit", file_path=str(own), old_string="a", new_string="b")
CASES = {"a folder with a space, Edit": [edit],
         "a folder with a space, in the shell": [call("Bash", command=f'python3 ~/work_state.py done "{own}" 1 --checked ok')],
         "a variable": [call("Bash", command=f'D="{own.parent}"; python3 ~/work_state.py done "$D/work_state.md" 1 --checked ok')],
         "an odd line": [call("Bash", command=f"python3 ~/work_state.py done '{own}' 1"), {"type": "note", "message": "tool_use work_state.md"}]}
missed = [k for k, lines in CASES.items() if shown(goes_on(top, lines)) != "choir trip/work_state.md"]
if shown(goes_on(top, [call("Bash", command=f"python3 ~/work_state.py done \\\n{other} 1")])) != "garden/work_state_2.md":
    missed.append("the start of a line")
long = [call("Edit", file_path=str(other), old_string="a", new_string="b"), *[json.dumps({"type": "user", "message": {"content": "x" * 1_000_000}})] * 45]
if shown(goes_on(top, long)) != "garden/work_state_2.md":
    missed.append("45 MB of record since it was used")
verdict(not missed, "the page this session worked on, each time", "; ".join(missed))
