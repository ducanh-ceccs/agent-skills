#!/usr/bin/env python3
"""Checks of sessions.py on invented transcripts. Run: python3 test_sessions.py"""
import json
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

SESSIONS = Path(__file__).with_name("sessions.py")
A = "aaaa1111-0000-4000-8000-000000000001"   # a session that broke off
B = "aaaa2222-0000-4000-8000-000000000002"   # a fork of A
C = "cccc3333-0000-4000-8000-000000000003"   # a Codex session
D = "dddd4444-0000-4000-8000-000000000004"   # a Codex fork of C
E = "eeee5555-0000-4000-8000-000000000005"   # a Codex sub-agent
DAY = "2021-03-02"


def run(*args):
    r = subprocess.run([sys.executable, str(SESSIONS), *args], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def at(clock):
    return f"{DAY}T{clock}.000Z" if clock.count(":") == 2 and "." not in clock else f"{DAY}T{clock}Z"


def user(clock, content, **more):
    return {"type": "user", "timestamp": at(clock), "cwd": "/work/tides", "isSidechain": False,
            "message": {"role": "user", "content": content}, **more}


def assistant(clock, text=None, tool=None, **more):
    content = ([{"type": "text", "text": text}] if text else []) + \
              ([{"type": "tool_use", "id": tool[0], "name": tool[1], "input": tool[2]}] if tool else [])
    return {"type": "assistant", "timestamp": at(clock), "cwd": "/work/tides", "isSidechain": False,
            "message": {"role": "assistant", "content": content}, **more}


def result(clock, call):
    return user(clock, [{"type": "tool_result", "tool_use_id": call, "content": "tool output, not the person"}])


def codex(clock, kind, **payload):
    return {"timestamp": at(clock), "type": kind, "payload": payload}


def said(clock, role, text):
    kind = "input_text" if role == "user" else "output_text"
    return codex(clock, "response_item", type="message", role=role, content=[{"type": kind, "text": text}])


def write(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join((r if isinstance(r, str) else json.dumps(r)) + "\n" for r in rows))


def build(d):
    claude, cdx = d / "claude", d / "codex"
    fork = {"forkedFrom": {"sessionId": A, "messageUuid": "u1"}}
    write(claude / "-work-tides" / f"{A}.jsonl", [
        {"type": "mode", "mode": "normal"},
        user("09:00:00", "Build the tide table for harbour Nine"),
        assistant("09:01:00", "I will start with the tide data.", ("t1", "Read", {"file": "tides.csv"})),
        result("09:01:30", "t1"),
        user("09:02:00", "<system-reminder>a reminder, not typed by anyone</system-reminder>", isMeta=True),
        user("09:03:00", "<task-notification>job finished</task-notification>", origin={"kind": "task-notification"}),
        user("09:05:00", [{"type": "text", "text": "Use metres, not feet.\nKeep two decimals. <system-reminder>hidden note</system-reminder>"}]),
        user("09:10:00", "Deploy with API_KEY=abc123secret and the header Authorization: Bearer zzz999token"),
        user("09:12:00", "<command-message>review</command-message>\n<command-name>/review</command-name>\n<command-args>the tide module</command-args>"),
        user("09:12:01", "<local-command-stdout>output of the command</local-command-stdout>"),
        {"type": "attachment", "timestamp": at("09:15:00"), "cwd": "/work/tides",
         "attachment": {"type": "queued_command", "commandMode": "prompt", "prompt": "Also add the moon phase"}},
        {"type": "attachment", "timestamp": at("09:15:30"), "cwd": "/work/tides",
         "attachment": {"type": "queued_command", "commandMode": "task-notification", "prompt": "<task-notification>queued job</task-notification>"}},
        assistant("09:16:00", "Adding the moon phase now.", ("t2", "Bash", {"command": "make moon --token tok12345"})),
        '{"type":"user","timestamp":"2021-03-02T09:20:00.000Z","message":{"role":"user","content":"cut off he',
        user("09:40:00", "Are you still there?"),
    ])
    write(claude / "-work-tides" / f"{B}.jsonl", [
        user("09:00:00", "Build the tide table for harbour Nine", **fork),
        assistant("09:01:00", "I will start with the tide data.", **fork),
        user("09:05:00", [{"type": "text", "text": "Use metres, not feet.\nKeep two decimals."}]),   # a copy without the mark
        user("11:00:00", "Now plot the spring tides"),
        assistant("11:01:00", None, ("t9", "Plot", {"what": "spring"})),
        result("11:02:00", "t9"),
        assistant("11:03:00", "Done, the plot is in tides.png."),
    ])
    write(claude / "-work-tides" / A / "subagents" / "agent-s1.jsonl", [
        dict(user("09:01:10", "Count the rows in the tide file"), isSidechain=True),
        dict(assistant("09:01:20", "There are 12 rows."), isSidechain=True),
    ])
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    write(claude / "-work-kites" / "ffff6666-0000-4000-8000-000000000006.jsonl", [
        {"type": "user", "timestamp": now, "cwd": "/work/kites", "entrypoint": "sdk-cli", "message": {"role": "user", "content": "Mend the red kite"}},
    ])
    write(cdx / "2021" / "03" / "02" / f"rollout-{DAY}T10-00-00-{C}.jsonl", [
        codex("10:00:00", "session_meta", id=C, cwd="/work/lighthouse", source="exec"),
        said("10:00:01", "user", "<environment_context>\n  <cwd>/work/lighthouse</cwd>\n</environment_context>"),
        said("10:00:02", "user", "Summarise the lighthouse log"),
        codex("10:00:03", "event_msg", type="token_count"),
        said("10:01:00", "assistant", "Summary written."),
    ])
    write(cdx / "2021" / "03" / "02" / f"rollout-{DAY}T12-00-00-{D}.jsonl", [
        codex("12:00:00.000", "session_meta", id=D, cwd="/work/lighthouse", forked_from_id=C),
        codex("12:00:00.010", "session_meta", id=C, cwd="/work/lighthouse"),
        said("12:00:00.050", "user", "Summarise the lighthouse log"),
        said("12:00:00.100", "assistant", "Summary written."),
        said("12:00:30.000", "user", "Translate the summary to French"),
        codex("12:00:40.000", "response_item", type="function_call", name="shell", arguments='{"cmd": "translate"}', call_id="c1"),
        codex("12:00:50.000", "event_msg", type="turn_aborted", reason="interrupted"),
    ])
    write(cdx / "2021" / "03" / "02" / f"rollout-{DAY}T12-10-00-{E}.jsonl", [
        codex("12:10:00", "session_meta", id=E, cwd="/work/lighthouse", thread_source="subagent", parent_thread_id=D),
        said("12:10:01", "user", "Check the spelling of the summary"),
    ])
    return claude, cdx


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        claude, cdx = build(Path(tmp))
        roots = ["--root", str(claude), "--root", str(cdx)]
        day = [*roots, "--tz", "UTC", "--since", DAY, "--until", DAY]

        # list: one line per session, copies counted once, sub-agents and today's session left out.
        code, out = run("list", *day)
        rows = [line for line in out.splitlines() if not line.startswith("#")]
        assert code == 0 and len(rows) == 4, (code, out)
        assert "times are in UTC+00:00" in out and "sessions: 4; user messages: 9" in out, out
        line_a = next(r for r in rows if A in r)
        assert line_a.startswith("2021-03-02 09:00  2021-03-02 09:40    6  claude") and "/work/tides" in line_a, line_a
        assert line_a.endswith("Build the tide table for harbour Nine"), line_a
        line_b = next(r for r in rows if B in r)
        assert "  1  claude" in line_b and line_b.endswith("Now plot the spring tides"), line_b
        assert line_b.startswith("2021-03-02 11:00  2021-03-02 11:03"), line_b
        line_d = next(r for r in rows if D in r)
        assert "  1  codex" in line_d and line_d.endswith("Translate the summary to French"), line_d
        assert "Mend the red kite" not in out and "Count the rows" not in out and E not in out, out
        # The broken line is counted, with the file it is in.
        assert "unreadable lines: 1" in out and f"{A}.jsonl: 1" in out, out

        # messages: the person's words only, in time order, each once, secrets masked.
        code, out = run("messages", *day)
        rows = [line for line in out.splitlines() if not line.startswith("#")]
        assert code == 0 and len(rows) == 9 and rows == sorted(rows), out
        for once in ("Build the tide table", "Use metres, not feet. Keep two decimals.", "Summarise the lighthouse log",
                     "/review the tide module", "Also add the moon phase", "Are you still there?"):
            assert out.count(once) == 1, (once, out)
        for absent in ("hidden note", "not typed by anyone", "job finished", "queued job", "not the person", "output of the command",
                       "environment_context", "abc123secret", "zzz999token", "cut off", "Count the rows", "Check the spelling"):
            assert absent not in out, (absent, out)
        assert "API_KEY=*** and the header Authorization: ***" in out, out
        assert "2021-03-02 09:05  tides  aaaa1111  Use metres" in out and "2021-03-02 10:00  lighthouse  cccc3333  Summarise" in out, out

        # Filters: pattern, project, a time of day, a whole message, another zone.
        code, out = run("messages", *day, "--grep", "MOON|french")
        assert code == 0 and "user messages: 2" in out, out
        code, out = run("messages", *day, "--project", "LIGHT")
        assert "user messages: 2" in out and "  tides  " not in out, out
        code, out = run("messages", *roots, "--tz", "UTC", "--since", f"{DAY} 09:40", "--until", f"{DAY} 12:00")
        assert "user messages: 3" in out and "Translate" not in out, out
        code, out = run("messages", *day, "--full", "--grep", "metres")
        assert "Use metres, not feet.\nKeep two decimals.\n" in out, out
        code, out = run("messages", *roots, "--tz", "+09:00", "--since", DAY, "--until", DAY)
        assert "times are in UTC+09:00" in out and "2021-03-02 18:00  tides  aaaa1111  Build" in out, out
        code, out = run("messages", *roots, "--tz", "+09:00", "--since", f"{DAY} 20:30", "--until", DAY)
        assert "user messages: 1" in out and "2021-03-02 21:00  lighthouse  dddd4444  Translate" in out, out   # 12:00 UTC
        code, out = run("messages", *roots, "--tz", "UTC", "--since", "today")
        assert code == 0 and "Mend the red kite" in out and "user messages: 1" in out, (code, out)
        # The entry point is shown, and sessions started through one can be left out.
        code, out = run("list", *roots, "--tz", "UTC", "--since", "today")
        assert code == 0 and "  1  claude/sdk-cli  ffff6666" in out, (code, out)
        code, out = run("list", *roots, "--tz", "UTC", "--since", "today", "--skip-entry", "sdk-cli")
        assert code == 1 and "sessions: 0" in out, (code, out)
        code, out = run("list", *day, "--skip-entry", "exec", "--grep", "lighthouse log")
        assert code == 1 and "codex/exec" not in out, (code, out)
        code, out = run("list", *day, "--grep", "lighthouse log")
        assert code == 0 and "  1  codex/exec  cccc3333" in out and "sessions: 1; user messages: 1" in out, (code, out)
        code, out = run("messages", *roots, "--tz", "UTC", "--since", "yesterday", "--until", "yesterday")
        assert code == 1 and "user messages: 0" in out, (code, out)

        # Sub-agents on request, marked.
        code, out = run("messages", *day, "--subagents")
        assert "aaaa1111/agent-s1 [subagent]  Count the rows" in out and "[subagent]  Check the spelling" in out, out
        assert "user messages: 11" in out, out

        # resume: a session that stopped in a tool call, with a message nobody answered.
        code, out = run("resume", "aaaa1", *roots, "--tz", "UTC")
        assert code == 0, (code, out)
        first, rest = out.split("later messages from the user (5):")
        assert "first request, 2021-03-02 09:00:\n    Build the tide table for harbour Nine" in first, out
        assert "Use metres, not feet.\n    Keep two decimals." in rest and "/review" in rest and "moon phase" in rest, out
        assert "last words of the assistant, 2021-03-02 09:16:\n    Adding the moon phase now." in out, out
        assert "last tool call, 2021-03-02 09:16: Bash" in out and "it has no result: the session was interrupted there" in out, out
        assert "tok12345" not in out and "abc123secret" not in out, out
        assert "[not answered]\n    Are you still there?" in out and "not answered, sent after the last turn of the assistant (1):" in out, out
        assert "with a message from the user that was not answered; the last tool call never got a result" in out, out
        assert "unreadable lines: 1" in out, out

        # resume of a fork: the first request is a copy and says so, and the session ended in order.
        code, out = run("resume", str(claude / "-work-tides" / f"{B}.jsonl"), "--tz", "UTC")
        assert code == 0 and "first request, 2021-03-02 09:00 [copied from an earlier session]:" in out, out
        assert "last tool call, 2021-03-02 11:01: Plot" in out and "it has a result" in out, out
        assert "the assistant had the last word" in out and "not answered" not in out, out

        # resume of a Codex fork that was interrupted in a tool call.
        code, out = run("resume", "dddd4444", *roots, "--tz", "UTC")
        assert code == 0 and "(codex)" in out and "project /work/lighthouse" in out, out
        assert "[copied from an earlier session]:\n    Summarise the lighthouse log" in out, out
        assert "Translate the summary to French" in out and "(the user interrupted the assistant here)" in out, out
        assert "last tool call, 2021-03-02 12:00: shell" in out and "it has no result" in out, out

        # Status: 1 for nothing found, 2 for what cannot be used.
        assert run("resume", "9999", *roots)[0] == 1
        code, out = run("resume", "aaaa", *roots)
        assert code == 2 and "fits 2 sessions" in out, (code, out)
        code, out = run("list", *roots, "--since", "last week")
        assert code == 2 and "cannot read the time" in out, (code, out)
        assert run("messages", *roots, "--grep", "(")[0] == 2
        assert run("list", "--root", str(Path(tmp) / "nowhere"))[0] == 2
        assert run("list", *roots, "--tz", "Nowhere/Land")[0] == 2
        assert run("list", *roots, "--tz", "UTC", "--since", "1999-01-01", "--until", "1999-01-02")[0] == 1
    print("sessions.py: all checks passed")


if __name__ == "__main__":
    main()
