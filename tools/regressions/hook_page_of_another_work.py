"""state_hook.py: after a summary the session is shown the page of another piece of work: one it only printed with cat, or the one of the folder above although the command went into a folder first."""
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
page(top / "work_state.md", "the roof")
page(top / "choir/work_state.md", "the choir trip")
page(top / "garden/work_state.md", "the garden")
work = call("Bash", command="cd choir && python3 ~/work_state.py done work_state.md 1 --checked ok")
cd = shown(goes_on(top, [work]))
cat = shown(goes_on(top, [call("Edit", file_path=str(top / "choir/work_state.md"), old_string="a", new_string="b"), call("Bash", command="cat garden/work_state.md | head -20")]))
verdict(cd == cat == "choir/work_state.md", "the page of the choir trip, both times", f"after cd choir: {cd}; after cat garden/work_state.md: {cat}")
