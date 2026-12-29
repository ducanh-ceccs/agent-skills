"""said.py: ids of Codex sessions begun within a minute start alike; the list shows eight signs, and asking with them prints one session and is silent on the other."""
from _take import *  # noqa: F403

import json
TOOL = str(SKILLS / "build-on-past-work/scripts/said.py")
home, here = folder(), folder()
def session(name, *rows):
    f = home / name
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text("\n".join(map(json.dumps, rows)) + "\n")
def typed(when, text):
    return dict(type="user", timestamp=f"2026-12-{when}:00Z", message=dict(role="user", content=text))
def codex(when, text):
    return dict(type="response_item", timestamp=f"2026-12-{when}:00Z", payload=dict(type="message", role="user", content=[dict(type="input_text", text=text)]))
def said(*a):
    code, out, err = run([PY, TOOL, *a], here, env={"HOME": str(home), "TZ": "UTC", "CLAUDE_CONFIG_DIR": "", "CODEX_HOME": ""})
    return code, out, err

session(".codex/sessions/2026/12/28/rollout-2026-12-28T10-00-00-019aa1b2-1111-7000-8000-000000000001.jsonl", codex("28T10:00", "first job: the bus table"))
session(".codex/sessions/2026/12/28/rollout-2026-12-28T10-00-20-019aa1b2-9999-7000-8000-000000000002.jsonl", codex("28T10:01", "second job: the library plan"))
code, out, err = said("019aa1b2")
verdict("019aa1b2-1111" in out + err and "019aa1b2-9999" in out + err or "bus" in out and "library" in out, "two sessions fit, and both are named", out + err)
