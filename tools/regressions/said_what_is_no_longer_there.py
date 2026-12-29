"""said.py: sessions from before the oldest one kept, archived ones, and a date in another form give an empty or shorter list without a word."""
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

import os, time
session(".claude/projects/p/3f2a91c0-aa.jsonl", typed("28T10:00", "Plan the garden"))
session(".codex/archived_sessions/rollout-2026-12-28T10-00-00-77aa88bb-1.jsonl", codex("28T11:00", "Count the tulips"))
bad = []
code, out, err = said("2020-01-01")
if "older" not in out + err:
    bad.append("asked since 2020, and not told that nothing before the oldest file is left")
if "tulips" not in out:
    bad.append("an archived Codex session is passed over")
code, out, err = said("28/12/2026")
if not out + err:
    bad.append("28/12/2026 gives nothing at all, as if nothing had been said")
verdict(not bad, "says what it cannot see", "\n".join(bad))
