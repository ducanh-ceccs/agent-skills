"""said.py: whatever a person writes between <b> and </b>, or as a piece of HTML, disappears, and a search for it finds nothing."""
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

session(".claude/projects/p/3f2a91c0-aa.jsonl", typed("28T10:00", "make the <b>budget total</b> bold"))
code, out, err = said("2026-12-01", "budget")
verdict("budget total" in out, "the message is found with its words", out or "nothing, status 1")
