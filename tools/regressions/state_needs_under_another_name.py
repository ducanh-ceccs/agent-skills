"""work_state.py: `- depends on: 1` and `- output: b.csv` are not read, so part 2 is ready although part 1 is not made, and nothing says so."""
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

d = folder()
(d / "work_state.md").write_text("# Work state: x\n\n## Request\n- a\n\n## Holds for every part\n- short\n\n## Parts\n\n### 1 Count\n- status: open\n- done when: x\n- evidence: a.csv\n\n### 2 Table\n- status: open\n- depends on: 1\n- done when: x\n- evidence: b.csv\n")
code, out, err = run([PY, str(SKILLS / "carry-work-through/scripts/work_state.py"), "check", "work_state.md"], d)
verdict("depends on" in out + err, "says that the line is not read", out + err)
