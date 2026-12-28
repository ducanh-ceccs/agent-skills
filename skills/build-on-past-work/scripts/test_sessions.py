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
F = "ffff7777-0000-4000-8000-000000000007"   # a session through a front end that adds text of its own
G = "8888aaaa-0000-4000-8000-000000000008"   # a fork of F
H = "bbbb9999-0000-4000-8000-000000000009"   # a Codex session in an editor
DAY = "2021-03-02"
LATER = "2021-03-05"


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


def build_later(claude, cdx):
    """Rows as front ends and newer versions write them, on another day so that the counts above stay as they are."""
    def row(clock, content, **more):
        return {"type": "user", "timestamp": f"{LATER}T{clock}Z", "cwd": "/work/ferry", "isSidechain": False,
                "message": {"role": "user", "content": content}, **more}

    def reply(clock, text):
        return {"type": "assistant", "timestamp": f"{LATER}T{clock}Z", "cwd": "/work/ferry",
                "message": {"role": "assistant", "content": [{"type": "text", "text": text}]}}

    asked = [{"question": "Which unit for the depth?", "options": [{"label": "metres"}, {"label": "fathoms"}]},
             {"question": "Which pier?", "options": [{"label": "north"}, {"label": "south"}]}]
    agent_note = row("08:20:00.000", '[Harbour Desk: the agent in thread "night watch" sent this message, not the user.]\n\nThe night run is done.')
    write(claude / "-work-ferry" / f"{F}.jsonl", [
        row("08:00:00.000", 'Check this list <pasted_content id="7">ferry-a\n<old-name>kept as pasted</old-name></pasted_content id="7"> please'),
        row("08:05:00.000", "Rename <spare-part>the winch</spare-part> in the log"),
        row("08:06:00.000", "<harbour-notice>written by a front end</harbour-notice>"),
        row("08:10:00.000", 'Summarise the chart\n<t3_context version="1">\n<context kind="file" id="f1">\nname: tide_chart.pdf\nmimeType: application/pdf\n</context>\n</t3_context>'),
        row("08:15:00.000", "<command-name>/depth</command-name>\n<command-message>depth</command-message>\n<command-args>at the north pier</command-args>"),
        row("08:16:00.000", "<command-name>/chart</command-name>\n<command-message>chart</command-message>"),
        row("08:16:00.001", [{"type": "text", "text": "Draw the neap tides in blue"}, {"type": "text", "text": "Base directory for this skill: /x"}],
            isMeta=True, commandTextBlocks={"own": 1, "all": 2}),
        agent_note,
        row("08:21:00.000", "Delegated task node:n1 (count gulls) in child thread t1 [completed]:\nThere are 40 gulls."),
        row("08:21:30.000", 'Delegated task "count gulls again" [completed] in child thread t2:\nThere are 41 gulls.'),
        row("08:22:00.000", "Context handoff (full_thread_summary):\nEarlier the ferry log was read."),
        row("08:23:00.000", "[Historical user; user_message; thread=t0; status=completed]\nAn old question about buoys"),
        row("08:24:00.000", "Wake up and check the buoys", turnOrigin="scheduled"),
        row("08:30:00.000", [{"type": "tool_result", "tool_use_id": "q1", "content": "answered"}],
            toolUseResult={"questions": asked, "answers": {"Which unit for the depth?": "metres", "Which pier?": "the old stone one"}}),
        row("08:40:00.000", "Call it with max_tokens=4096 and token_count: 12, the Cookie: sid=abc123def456; theme=dark\n"
                            "and the password is tr0ub4dor3 and hf_abcdefghijklmnopqrstuvwx"),
        reply("08:41:00.000", "Done."),
    ])
    write(claude / "-work-ferry" / f"{G}.jsonl", [
        dict(agent_note, forkedFrom={"sessionId": F, "messageUuid": "u8"}),
        row("09:00:00.000", "Now the south pier"),
    ])
    rules = "# AGENTS.md instructions for /work/ferry\n\n<INSTRUCTIONS>\nKeep the deck dry.\n</INSTRUCTIONS>"
    editor = "# Context from my IDE setup:\n\n## Active file: ferry.py\n\n## Open tabs:\n- ferry.py\n\n## My request for Codex:\nShorten the crossing table"
    named = '# Files mentioned by the user:\n\n## timetable.csv: /work/ferry/timetable.csv\n\n## My request for Codex:\nSort it by departure'
    ask = json.dumps({"questions": [{"id": "hull", "question": "Which hull colour?", "options": [{"label": "red"}, {"label": "grey"}]}]})

    def cx(clock, kind, **payload):
        return {"timestamp": f"{LATER}T{clock}Z", "type": kind, "payload": payload}

    def typed(clock, text):
        return cx(clock, "response_item", type="message", role="user", content=[{"type": "input_text", "text": text}])

    write(cdx / "2021" / "03" / "05" / f"rollout-{LATER}T10-00-00-{H}.jsonl", [
        cx("10:00:00.000", "session_meta", id=H, cwd="/work/ferry", source="vscode"),
        typed("10:00:01.000", rules),
        typed("10:00:02.000", editor),
        typed("10:05:00.000", named),
        cx("10:06:00.000", "response_item", type="function_call", name="request_user_input", arguments=ask, call_id="r1"),
        cx("10:07:00.000", "response_item", type="function_call_output", call_id="r1", output=json.dumps({"answers": {"hull": {"answers": ["grey"]}}})),
    ])


def check_later(roots, claude):
    day = [*roots, "--tz", "UTC", "--since", LATER, "--until", LATER]
    code, out = run("messages", *day, "--full")
    assert code == 0, (code, out)
    # Pasted text loses its wrapper also when the closing tag carries the id, and nothing inside it is cut.
    assert "Check this list ferry-a\n<old-name>kept as pasted</old-name> please" in out and "pasted_content" not in out, out
    # A block with an unknown name leaves a mark, and a message that is only such a block was not typed.
    assert "Rename [spare-part block left out] in the log" in out and "harbour-notice" not in out and "front end" not in out, out
    assert "Summarise the chart\n[attached: tide_chart.pdf]" in out and "mimeType" not in out, out
    # Arguments after a command message, and words kept in a row of their own, belong to the command.
    assert "/depth at the north pier" in out and "/chart Draw the neap tides in blue" in out and "Base directory" not in out, out
    # Written by a program, copied history and scheduled prompts are not the person's messages, also in a fork.
    for absent in ("night run", "40 gulls", "ferry log was read", "old question about buoys", "Wake up", "Keep the deck dry",
                   "Active file", "timetable.csv:"):
        assert absent not in out, (absent, out)
    assert "messages written by a program or another agent, left out: 5" in out, out
    # What an editor puts in front of a request is cut, and a reply to a question is shown with the question.
    assert "\nShorten the crossing table\n" in out and "Sort it by departure\n[sent with: files mentioned by the user, not shown]" in out, out
    assert "[chose, to the question: Which unit for the depth?]\nmetres\n[answered, to the question: Which pier?]\nthe old stone one" in out, out
    assert "[chose, to the question: Which hull colour?]\ngrey" in out, out
    # Counts stay readable, a cookie, a password in a sentence and a vendor token do not.
    assert "max_tokens=4096 and token_count: 12, the Cookie: ***\nand the password is *** and ***" in out, out
    assert "user messages: 11" in out and "Not known: whether a person typed them" in out, out
    code, out = run("resume", str(claude / "-work-ferry" / f"{F}.jsonl"), "--tz", "UTC")
    assert code == 0 and "[written by a program or another agent, not the user]\n    [Harbour Desk" in out, out
    assert "[copied from an earlier session]\n    An old question about buoys" in out and "last words of the assistant, 2021-03-05 08:41:\n    Done." in out, out
    assert "messages written by a program or another agent, marked: 4" in out, out


def odd_rows(d: Path) -> None:
    """What once ended the listing, took minutes, or let a secret through."""
    def row(clock, text):
        return {"type": "user", "timestamp": f"2021-04-01T{clock}Z", "cwd": "/work/kiln", "message": {"role": "user", "content": text}}
    hidden = ("plover", "plugh", "xyzzy", "horse", "sesame", "zork,frotz")
    write(d / "odd.jsonl", [
        row("08:00:00.12", "half an emoji \ud83d here"),
        row("08:00:01.1234567", 'the body was "{\\"api_key\\": \\"plugh plover\\", \\"n\\": 3}"'),
        row("08:00:02", "fetch --password \"correct horse\" --token 'open sesame' secret=zork,frotz now"),
        row("08:00:03", "a ruler: " + "-" * 60_000 + " a long word: " + "token_" * 20_000 + " and tags: " + "<my-item> word " * 4_000),
        {"type": "assistant", "timestamp": "2021-04-01T08:01:00.000Z", "message": {"role": "assistant", "content": [
            {"type": "tool_use", "id": "t1", "name": "Bash", "input": {"command": "curl -d '{\"password\": \"xyzzy plover\"}' x"}}]}},
    ])
    began = datetime.now()
    code, out = run("messages", "--root", str(d), "--tz", "UTC", "--full")
    assert code == 0 and "user messages: 4" in out and "half an emoji ? here" in out and (datetime.now() - began).total_seconds() < 10, out[:600]
    assert not any(h in out for h in hidden) and "secret=*** now" in out, out[:900]
    out = run("resume", "odd", "--root", str(d), "--tz", "UTC")[1]
    assert "last tool call" in out and not any(h in out for h in hidden), out[-600:]
    # A reader such as `head` that stops early causes no noise.
    write(d / "long.jsonl", [row(f"09:{m:02d}:{s:02d}", "word " * 30) for m in range(60) for s in range(30)])
    p = subprocess.Popen([sys.executable, str(SESSIONS), "messages", "--root", str(d)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    p.stdout.readline()
    p.stdout.close()
    assert p.stderr.read() == "" and p.wait() == 0


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        claude, cdx = build(Path(tmp))
        build_later(claude, cdx)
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
        check_later(roots, claude)
    with tempfile.TemporaryDirectory() as tmp:
        odd_rows(Path(tmp))
    print("sessions.py: all checks passed")


if __name__ == "__main__":
    main()
