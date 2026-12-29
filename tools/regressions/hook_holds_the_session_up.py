"""state_hook.py: a page whose inputs are many large files keeps a new session waiting while all of them are read; past the time limit for hooks nothing is shown at all."""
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
(top / "in").mkdir()
for i in range(120):
    with open(top / f"in/{i}.bin", "wb") as f:
        f.truncate(49_000_000)                    # 6 GB in all, and no room on the disk
(top / "out.csv").write_text("1")
page(top / "work_state.md", "the choir trip", "- inputs: in\n").write_text((top / "work_state.md").read_text().replace("status: open", "status: done").replace("- inputs: in\n", "- inputs: in\n- seen: 2026-01-01 10:00; out.csv=1:x; in=120:x\n"))
begun = time.time()
out = goes_on(top, [], source="startup", WORK_STATE_SECONDS="0.3")
took = time.time() - begun
verdict(took < 2 and "the choir trip" in out, "within two seconds, and the page is still named", f"{took:.1f} s: {out[:200]}")
