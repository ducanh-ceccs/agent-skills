"""state_hook.py: the blank template that comes with the skill is listed as long work in hand, and after a summary shown as the page of the session."""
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
shutil.copytree(SKILLS / "carry-work-through", top / "skills/carry-work-through", ignore=shutil.ignore_patterns("evals", "__pycache__"))
template = top / "skills/carry-work-through/templates/work_state.md"
os.utime(template)
new = goes_on(top, [], source="startup")
after = goes_on(top, [call("Read", file_path=str(template))])
verdict(new.strip() == after.strip() == "", "nothing, since there is no work here", new[:300] + " | " + after[:200])
