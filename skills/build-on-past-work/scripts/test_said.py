#!/usr/bin/env python3
"""Checks of said.py on invented sessions. Run: python3 test_said.py"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

TOOL = Path(__file__).with_name("said.py")
T = "2021-05-01T1%d:00:00.000Z"


def u(n, content, **k):
    return dict(type="user", timestamp=T % n, message=dict(role="user", content=content), **k)


CLAUDE = [
    u(0, "Plan the seed swap for May"), dict(type="assistant", timestamp=T % 0, message=dict(content=[dict(type="text", text="Here is a plan.")])),
    u(1, [dict(type="tool_result", content="budget 40")]), u(1, "a note for the model, budget", isMeta=True), u(1, "This session is being continued from budget", isCompactSummary=True),
    u(2, "[the agent in thread 5 sent this message, not the user.] budget?"), u(2, "<system-reminder>budget</system-reminder>What is the budget? The password: tulip-9931x"),
    dict(type="attachment", timestamp=T % 3, attachment=dict(type="queued_command", prompt="Leave out the map")),
    u(4, "<command-name>/compact</command-name><command-args>keep the dates</command-args>"), u(5, "<pasted_content>old list</pasted_content> use this"),
    dict(type="assistant", timestamp=T % 6, message=dict(content=[dict(type="tool_use", name="Write", input=dict(path="list.md"))])),
]
CODEX = [dict(type="response_item", timestamp=T % 7, payload=dict(type="message", role=r, content=[dict(type="t", text=t)]))
         for r, t in (("user", "# AGENTS.md instructions"), ("user", "Count the tulips"), ("assistant", "There are 12."))]

with tempfile.TemporaryDirectory() as tmp:
    for name, lines in ((".claude/projects/garden/3f2a91c0-aa.jsonl", CLAUDE), (".codex/sessions/2021/05/01/rollout-2021-05-01T10-00-00-77aa88bb-1.jsonl", CODEX)):
        f = Path(tmp) / name
        f.parent.mkdir(parents=True)
        f.write_text("not json\n" + "\n".join(map(json.dumps, lines)) + "\n")

    def run(*args):
        r = subprocess.run([sys.executable, str(TOOL), *args], capture_output=True, text=True, env={**os.environ, "HOME": tmp, "TZ": "UTC"})
        return r.returncode, r.stdout

    code, out = run("2021-05-01")
    said = [l.split("  ", 2)[2] for l in out.splitlines()]
    assert said == ["Plan the seed swap for May", "What is the budget? The password: ***", "Leave out the map", "/compact keep the dates",
                    "<pasted_content>old list</pasted_content> use this", "Count the tulips"], said
    assert "77aa88bb  Count" in out and code == 0, out
    assert len(run("2021-05-01", "budget|map")[1].splitlines()) == 2
    assert run("2021-05-02") == (1, "")
    code, out = run("2021-05-01", "--answers")
    assert "seed swap for May\n    -> Here is a plan." in out and "Leave out the map\n    -> (nothing said before the next message)" in out, out
    code, out = run("3f2a91c0")
    assert code == 0 and "ASSISTANT\nHere is a plan." in out and 'ends with: a tool call without a result: Write {"path": "list.md"}' in out and "tulip-9931x" not in out, out
    assert run("nothere")[0] == 1
    assert run("2021-05-01", "tulips", f"{tmp}/.codex") == (0, "2021-05-01 17:00  77aa88bb  Count the tulips\n")
print("said.py: all checks passed")
