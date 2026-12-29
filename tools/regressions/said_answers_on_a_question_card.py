"""said.py: what the person answered to a question of the assistant is a decision, and is not listed."""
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

session(".claude/projects/p/3f2a91c0-aa.jsonl", typed("28T10:00", "Plan the garden"),
        dict(type="user", timestamp="2026-12-28T10:05:00Z", toolUseResult=dict(answers={"Which fence?": "the low one"}),
             message=dict(role="user", content=[dict(type="tool_result", tool_use_id="x", content='User has answered your questions: "Which fence?"="the low one"')])))
code, out, err = said("2026-12-01")
verdict("the low one" in out, "the answer 'the low one' is listed", out)
