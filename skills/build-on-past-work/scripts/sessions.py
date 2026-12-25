#!/usr/bin/env python3
"""Pull the user's own messages out of assistant session transcripts, for a date window or for one session.

    sessions.py list --since yesterday
    sessions.py messages --since 2021-03-02 --until "2021-03-03 12:00" --project atlas --grep "deadline|budget"
    sessions.py messages --since today --full
    sessions.py list --since today --skip-entry sdk-cli
    sessions.py resume 3f2a91c0        # a session id, the start of one, or the path of the file

`list` prints one line per session that has a user message in the window: first and last activity in the
window, number of user messages, tool and entry point (claude/cli, claude/sdk-cli, codex/exec), session
id, project folder, and the first request on one line.
`messages` prints the user's messages in time order, one shortened line each, or whole with --full.
`resume` reads one session that broke off: the first request, every later user message (these carry the
corrections), the last thing the assistant said, the last tool call and whether it got a result, and the
user messages that came after the assistant's last turn, marked as not answered.

--since and --until take YYYY-MM-DD, "YYYY-MM-DD HH:MM", today or yesterday. A day given to --until
includes that whole day. Times are read and shown in the local zone of this machine, or in --tz (a name
such as Europe/Paris, or an offset such as +07:00). The first line of the output says which zone.
--root may be repeated. Without it, ~/.claude/projects and ~/.codex/sessions are read when they exist.
--skip-entry NAME leaves out sessions started through that entry point, and may be repeated.

How the files are read:

Claude Code transcripts have one JSON object per line. Rows of type "user" hold the message, rows of
  type "assistant" hold text and tool calls, and a message typed while the assistant was busy sits in an
  "attachment" row of type queued_command. The project is the "cwd" of the rows.
Codex session files have a "session_meta" row with the id and the folder, then "response_item" rows
  whose payload is a message, a tool call or a tool output, and a "turn_aborted" event at an interruption.
Sub-agent transcripts (a "subagents" folder, an "agent-" file name, rows marked as side chain, or Codex
  meta that names a parent) are skipped. --subagents includes them, marked [subagent]. Their "user"
  messages are briefs written by the main assistant.
Copied history. A resumed or forked Claude Code file repeats old rows with their old time. A message with
  the same time and the same text is printed once, under the file that holds the original. A forked Codex
  file starts with the history of its parent, stamped with the time of the fork. Its rows up to the first
  pause longer than one second are taken as copied and are left out. `resume` shows copied messages,
  marked [copied], because the first request of a fork is among them.
Not the person's words. Tool results, rows marked as meta, summaries of a compacted session, task
  notifications and rows whose origin is not a person are left out. Wrapper blocks such as
  <system-reminder>, hook output and command output are cut out of a message, and a slash command is
  shown as "/name arguments". Pasted text stays, without its wrapper.
Secrets. A value after a name like token, secret, password, api key or Authorization, a Bearer value, a
  password inside a URL, a private key block and strings shaped like well known tokens are printed as ***.
Unreadable lines are counted and the count is printed on the last line. To stay fast on large files, a
  line that cannot hold a message is checked only for starting and ending like a JSON object.
A file last written before --since is not opened.

Ends with status 0 when something was found, 1 when nothing matched (no message in the window, no such
session), 2 when it could not run (a time, pattern, zone or folder that cannot be used, or an id that
fits several sessions). Only the standard library is used. Nothing is written except to standard output.

What it cannot tell you: whether a request was carried out, or carried out well. Whether a person typed
a message: a session started by a script or by another agent has the same rows as one typed by hand. The
entry point in `list` is the only hint, and --skip-entry or a --grep pattern can leave such sessions
out. A tool call without a
result means the session was interrupted there or is still running, and the file alone does not say
which. A message typed while the assistant was busy and then withdrawn is not shown. The masking of
secrets works on patterns, so it can miss a secret and can mask a harmless value. When the parent of a
forked Codex session has been deleted, its early messages are in no file with their real time and are
not listed.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

WANTED = re.compile(r'"type"\s*:\s*"(?:user|assistant|attachment|session_meta|response_item|turn_aborted)"')
HEAD_TIME = re.compile(r'\{\s*"timestamp"\s*:\s*"([^"]+)"')
COPY_PAUSE = 1.0  # seconds; the copied start of a forked Codex file is written in one go
KEPT_INSIDE = re.compile(r"<(pasted_content|send_user_message_question_reply)(?:\s[^>]*)?>(.*?)</\1>", re.S)
WRAPPER = re.compile(r"<([a-z]+(?:[-_][a-z0-9]+)+|skill|image)(?:\s[^>]*)?>.*?</\1>", re.S)
COMMAND = re.compile(r"<command-name>\s*(.*?)\s*</command-name>(?:\s*<command-args>\s*(.*?)\s*</command-args>)?", re.S)
NAMES = r"api[_-]?key|apikey|secret|token|password|passwd|pwd|credential|private[_-]?key|access[_-]?key"
SECRETS = [
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?(?:-----END [A-Z ]*PRIVATE KEY-----|\Z)", re.S), "-----BEGIN PRIVATE KEY----- ***"),
    (re.compile(r"(?i)\b(authorization[\"']?\s*[:=]\s*[\"']?)(?:(?:bearer|basic|token)\s+)?[^\s\"',;]+"), r"\1***"),
    (re.compile(r"(?i)\b(bearer\s+)[A-Za-z0-9._~+/=-]{8,}"), r"\1***"),
    (re.compile(r"(?i)(?<![\w.-])([\w.-]*(?:%s)[\w.-]*[\"']?\s*[:=]\s*)(\"[^\"\n]*\"|'[^'\n]*'|[^\s\"',;]+)" % NAMES), r"\1***"),
    (re.compile(r"(?i)(--[\w-]*(?:api[_-]?key|token|secret|password|passwd)[\w-]*\s+)(\S+)"), r"\1***"),
    (re.compile(r"\b(?:sk-[A-Za-z0-9_-]{16,}|gh[pousr]_[A-Za-z0-9]{20,}|github_pat_\w{20,}|xox[abprs]-[A-Za-z0-9-]{10,}"
                r"|AKIA[0-9A-Z]{16}|AIza[\w-]{30,}|eyJ[\w-]{8,}\.[\w-]{8,}\.[\w-]{8,})"), "***"),
    (re.compile(r"(\b[a-z][a-z0-9+.-]*://[^\s/:@]+:)[^\s/@]+@"), r"\1***@"),
]


def mask(text: str) -> str:
    for pattern, put in SECRETS:
        text = pattern.sub(put, text)
    return text


def own_words(text: str) -> str:
    """The part of a message that the person wrote: wrapper blocks out, a slash command as typed."""
    command = COMMAND.search(text)
    typed = " ".join(part for part in (command.group(1), command.group(2)) if part) if command else ""
    text = WRAPPER.sub("", KEPT_INSIDE.sub(lambda m: m.group(2), text)).strip()
    return (typed + "\n" + text).strip() if typed else text


def when(text) -> datetime | None:
    try:
        t = datetime.fromisoformat(str(text).replace("Z", "+00:00"))
    except ValueError:
        return None
    return t if t.tzinfo else t.replace(tzinfo=timezone.utc)


def blocks(content) -> str:
    """The text of a message whose content is a string or a list of typed blocks."""
    if isinstance(content, str):
        return content
    parts = []
    for b in content if isinstance(content, list) else []:
        if isinstance(b, dict) and isinstance(b.get("text"), str):
            parts.append(b["text"])
        elif isinstance(b, dict) and "image" in str(b.get("type")):
            parts.append("[image]")
    return "\n".join(parts)


def add(s: dict, t, kind: str, text: str = "", copy: str = "", name: str = "", call=None) -> None:
    if t is None:
        s["untimed"] += 1
        return
    s["events"].append({"t": t, "kind": kind, "text": text, "copy": copy, "name": name, "call": call})


def person(s: dict, t, text: str, copy: str) -> None:
    if text.lstrip().startswith("[Request interrupted"):
        add(s, t, "interrupt", copy=copy)
        return
    text = own_words(text)
    if text:
        add(s, t, "user", text, copy)


def from_person(row: dict) -> bool:
    origin = row.get("origin")
    if isinstance(origin, dict) and origin.get("kind") not in (None, "human"):
        return False
    return row.get("promptSource") != "system" and row.get("turnOrigin") != "task_notification"


def claude_row(s: dict, row: dict) -> None:
    kind = row.get("type")
    if kind not in ("user", "assistant", "attachment"):
        return
    s["tool"] = s["tool"] or "claude"
    if not s["project"] and isinstance(row.get("cwd"), str):
        s["project"] = row["cwd"]
    if not s["entry"] and isinstance(row.get("entrypoint"), str):
        s["entry"] = row["entrypoint"]
    if row.get("isSidechain") is True:
        s["sub"] = True
    t = when(row.get("timestamp"))
    copy = "marked" if "forkedFrom" in row else ""
    if kind == "attachment":
        a = row.get("attachment")
        if isinstance(a, dict) and a.get("type") == "queued_command" and a.get("commandMode", "prompt") == "prompt" \
                and not a.get("isMeta") and from_person(a):
            person(s, t, blocks(a.get("prompt")), copy)
        return
    message = row.get("message")
    content = message.get("content") if isinstance(message, dict) else None
    parts = [b for b in content if isinstance(b, dict)] if isinstance(content, list) else []
    if kind == "assistant":
        if blocks(content).strip():
            add(s, t, "assistant", blocks(content).strip(), copy)
        for b in parts:
            if b.get("type") == "tool_use":
                add(s, t, "call", json.dumps(b.get("input"), ensure_ascii=False), copy, str(b.get("name")), b.get("id"))
        return
    for b in parts:
        if b.get("type") == "tool_result":
            add(s, t, "result", copy=copy, call=b.get("tool_use_id"))
    if row.get("isMeta") or row.get("isCompactSummary") or row.get("isVisibleInTranscriptOnly") or not from_person(row):
        return
    person(s, t, blocks(content), copy)


def codex_row(s: dict, row: dict) -> None:
    kind, p = row.get("type"), row["payload"]
    if kind == "session_meta":
        if not s["tool"]:  # a fork also carries the meta row of its parent; the first one is its own
            s.update(tool="codex", id=str(p.get("id") or s["id"]), project=str(p.get("cwd") or ""))
            s["sub"] = bool(p.get("parent_thread_id")) or p.get("thread_source") == "subagent" or isinstance(p.get("source"), dict)
            s["copying"] = bool(p.get("forked_from_id"))
            s["entry"] = p["source"] if isinstance(p.get("source"), str) else ""
        return
    s["tool"] = s["tool"] or "codex"
    t, what = when(row.get("timestamp")), p.get("type")
    copy = "retimed" if s["copying"] else ""
    if what == "turn_aborted":
        add(s, t, "interrupt", copy=copy)
    elif kind != "response_item":
        return
    elif what == "message" and p.get("role") == "user":
        person(s, t, blocks(p.get("content")), copy)
    elif what == "message" and p.get("role") == "assistant":
        if blocks(p.get("content")).strip():
            add(s, t, "assistant", blocks(p.get("content")).strip(), copy)
    elif what in ("function_call", "custom_tool_call", "local_shell_call"):
        given = p.get("arguments") or p.get("input") or p.get("action") or ""
        add(s, t, "call", given if isinstance(given, str) else json.dumps(given, ensure_ascii=False), copy, str(p.get("name") or what), p.get("call_id"))
    elif what in ("function_call_output", "custom_tool_call_output", "local_shell_call_output"):
        add(s, t, "result", copy=copy, call=p.get("call_id"))


def is_subagent_path(path: Path) -> bool:
    return "subagents" in path.parts or path.name.startswith("agent-")


def read_session(path: Path, subagents: bool = True) -> dict:
    s = {"path": path, "tool": "", "id": path.stem, "project": "", "entry": "", "sub": is_subagent_path(path), "events": [],
         "bad": 0, "untimed": 0, "copying": False, "error": ""}
    if path.parent.name == "subagents":
        s["id"] = f"{path.parent.parent.name}/{path.stem}"
    previous = None
    try:
        f = path.open(encoding="utf-8", errors="replace")
    except OSError as e:
        s["error"] = str(e)
        return s
    with f:
        for line in f:
            row = None
            if WANTED.search(line):
                try:
                    row = json.loads(line)
                except ValueError:
                    row = None
                if not isinstance(row, dict):
                    s["bad"] += 1
                    continue
            else:
                body = line.strip()
                if body and not (body[0] == "{" and body[-1] == "}"):
                    s["bad"] += 1
            if s["copying"]:  # the copied start of a fork ends at the first pause
                head = HEAD_TIME.match(line)
                now = when(head.group(1) if head else (row or {}).get("timestamp"))
                if now and previous and (now - previous).total_seconds() > COPY_PAUSE:
                    s["copying"] = False
                previous = now or previous
            if row is None:
                continue
            if isinstance(row.get("payload"), dict):
                codex_row(s, row)
                if row.get("type") == "session_meta" and previous is None:
                    previous = when(row.get("timestamp"))
                if s["sub"] and not subagents:
                    break
            else:
                claude_row(s, row)
    s["project"] = s["project"] or path.parent.name
    return s


def files(roots: list[Path]):
    for root in roots:
        for folder, _, names in sorted(os.walk(root)):
            for name in sorted(names):
                if name.endswith(".jsonl"):
                    yield Path(folder) / name


def load(roots: list[Path], since: datetime | None, subagents: bool) -> list[dict]:
    sessions = []
    for path in files(roots):
        if is_subagent_path(path) and not subagents:
            continue
        try:
            if since and path.stat().st_mtime < since.timestamp():
                continue
        except OSError:
            pass
        s = read_session(path, subagents)
        if s["sub"] and not subagents:
            s["events"] = []
        sessions.append(s)
    return sessions


def own_messages(sessions: list[dict]) -> list[tuple[dict, dict]]:
    """Every user message once: the same time and text in several files goes to the file with the original."""
    best = {}
    for s in sessions:
        for e in s["events"]:
            if e["kind"] != "user" or e["copy"] == "retimed":
                continue
            key = (e["t"], e["text"])
            rank = (e["copy"] != "", s["sub"], str(s["path"]))
            if key not in best or rank < best[key][0]:
                best[key] = (rank, s, e)
    return sorted(((s, e) for _, s, e in best.values()), key=lambda pair: (pair[1]["t"], str(pair[0]["path"])))


def zone_of(text: str | None):
    if not text:
        return None
    offset = re.fullmatch(r"([+-])(\d{1,2})(?::?(\d{2}))?", text.strip())
    if offset:
        minutes = int(offset.group(2)) * 60 + int(offset.group(3) or 0)
        return timezone(timedelta(minutes=minutes if offset.group(1) == "+" else -minutes))
    if text.strip().upper() in ("UTC", "Z"):
        return timezone.utc
    try:
        from zoneinfo import ZoneInfo
        return ZoneInfo(text.strip())
    except Exception:
        raise ValueError(f"cannot use the time zone {text!r}: give a name such as Europe/Paris or an offset such as +07:00")


def zone_label(zone) -> str:
    now = datetime.now(timezone.utc).astimezone(zone)
    z = now.strftime("%z")
    offset = f"UTC{z[:3]}:{z[3:5]}"
    name = getattr(zone, "key", None) or now.tzname() or ""
    return offset if name in ("", "UTC", offset) and zone is not None else f"{offset} ({name})"


def moment(text: str, zone, end: bool = False) -> datetime:
    word, whole_day = text.strip().lower(), True
    today = datetime.now(timezone.utc).astimezone(zone).replace(hour=0, minute=0, second=0, microsecond=0, tzinfo=None)
    if word == "today":
        d = today
    elif word == "yesterday":
        d = today - timedelta(days=1)
    else:
        for form, whole_day in (("%Y-%m-%d", True), ("%Y-%m-%d %H:%M", False), ("%Y-%m-%dT%H:%M", False)):
            try:
                d = datetime.strptime(text.strip(), form)
                break
            except ValueError:
                continue
        else:
            raise ValueError(f"cannot read the time {text!r}: use YYYY-MM-DD, 'YYYY-MM-DD HH:MM', today or yesterday")
    if end and whole_day:
        d += timedelta(days=1)
    return d.replace(tzinfo=zone) if zone else d.astimezone()


def one_line(text: str, limit: int = 160) -> str:
    text = " ".join(mask(text).split())
    return text if len(text) <= limit else text[:limit].rstrip() + " ..."


def whole(text: str, limit: int, full: bool) -> str:
    text = mask(text).strip()
    if not full and len(text) > limit:
        text = text[:limit].rstrip() + f" ... ({len(text) - limit} more characters, --full shows all)"
    return "\n".join("    " + line for line in text.splitlines())


def folder(project: str) -> str:
    home = str(Path.home())
    return "~" + project[len(home):] if project == home or project.startswith(home + os.sep) else project


def label(s: dict) -> str:
    return s["tool"] + ("/" + s["entry"] if s["tool"] and s["entry"] else "")


def short_id(s: dict) -> str:
    return "/".join(part[:8] if i == 0 else part for i, part in enumerate(s["id"].split("/")))


def closing(sessions: list[dict]) -> None:
    bad = [(s["path"], s["bad"]) for s in sessions if s["bad"]]
    line = f"# files read: {len(sessions)}; unreadable lines: {sum(n for _, n in bad)}"
    if bad:
        line += " (" + ", ".join(f"{p}: {n}" for p, n in bad[:5]) + (", and more" if len(bad) > 5 else "") + ")"
    untimed = sum(s["untimed"] for s in sessions)
    if untimed:
        line += f"; rows without a readable time, left out: {untimed}"
    closed = [s for s in sessions if s["error"]]
    if closed:
        line += f"; files that could not be opened: {len(closed)} ({closed[0]['error']})"
    print(line)


def show_window(a, zone, sessions: list[dict], since, until) -> int:
    try:
        pattern = re.compile(a.grep, re.I) if a.grep else None
    except re.error as e:
        raise ValueError(f"cannot use the pattern {a.grep!r}: {e}")
    wanted, skipped = (a.project or "").lower(), [x.lower() for x in a.skip_entry or []]
    pairs = [(s, e) for s, e in own_messages(sessions)
             if (not since or e["t"] >= since) and (not until or e["t"] < until)
             and wanted in s["project"].lower() and s["entry"].lower() not in skipped and (not pattern or pattern.search(mask(e["text"])))]
    stamp = lambda t: t.astimezone(zone).strftime("%Y-%m-%d %H:%M")
    edge = lambda t, word: stamp(t) if t else word
    print(f"# times are in {zone_label(zone)}; window: from {edge(since, 'the first message')} up to {edge(until, 'now')}"
          + ("; sub-agents included" if a.subagents else ""))
    mark = lambda s: " [subagent]" if s["sub"] else ""
    if a.do == "messages":
        for s, e in pairs:
            head = f"{stamp(e['t'])}  {Path(s['project']).name}  {short_id(s)}{mark(s)}"
            print(f"--- {head}\n{mask(e['text'])}\n" if a.full else f"{head}  {one_line(e['text'])}")
        print(f"# user messages: {len(pairs)}")
    else:
        groups = {}
        for s, e in pairs:
            groups.setdefault(id(s), (s, []))[1].append(e)
        print("# start  end  user messages  tool/entry  session  project  first request")
        for s, mine in groups.values():
            times = [e["t"] for e in mine] + [e["t"] for e in s["events"] if not e["copy"] and e["kind"] != "user"
                                              and (not since or e["t"] >= since) and (not until or e["t"] < until)]
            earlier = since and any(e["kind"] == "user" and not e["copy"] and e["t"] < since for e in s["events"])
            print(f"{stamp(min(times))}  {stamp(max(times))}  {len(mine):>3}  {label(s)}  {s['id']}{mark(s)}  {folder(s['project'])}  "
                  + ("(began before the window) " if earlier else "") + one_line(mine[0]["text"]))
        print(f"# sessions: {len(groups)}; user messages: {len(pairs)}")
    closing(sessions)
    return 0 if pairs else 1


def find_session(text: str, roots: list[Path]) -> list[Path]:
    given = Path(text).expanduser()
    if given.is_file():
        return [given]
    want = text.rstrip("/").rsplit("/", 1)[-1].lower()
    want = want[:-6] if want.endswith(".jsonl") else want
    return [p for p in files(roots) if want and (p.stem.lower().startswith(want) or p.stem[-36:].lower().startswith(want))]


def show_resume(s: dict, zone, full: bool) -> int:
    stamp = lambda t: t.astimezone(zone).strftime("%Y-%m-%d %H:%M")
    events = s["events"]
    print(f"session {s['id']} ({label(s) or 'kind not recognised'}{', sub-agent' if s['sub'] else ''}), project {folder(s['project'])}")
    print(f"file {s['path']}")
    try:
        print(f"times are in {zone_label(zone)}; file last written {stamp(datetime.fromtimestamp(s['path'].stat().st_mtime, timezone.utc))}")
    except OSError:
        print(f"times are in {zone_label(zone)}")
    users = [i for i, e in enumerate(events) if e["kind"] == "user"]
    if not users:
        print("\nno message from the user was found in this file")
        closing([s])
        return 1
    turns = [i for i, e in enumerate(events) if e["kind"] in ("assistant", "call")]
    last_turn = turns[-1] if turns else -1
    copied = lambda e: " [copied from an earlier session]" if e["copy"] else ""
    first = events[users[0]]
    print(f"\nfirst request, {stamp(first['t'])}{copied(first)}:\n{whole(first['text'], 4000, full)}")
    later = [i for i, e in enumerate(events) if i > users[0] and e["kind"] in ("user", "interrupt")]
    print(f"\nlater messages from the user ({sum(events[i]['kind'] == 'user' for i in later)}):")
    for i in later:
        e = events[i]
        if e["kind"] == "interrupt":
            print(f"  {stamp(e['t'])}  (the user interrupted the assistant here)")
        else:
            print(f"  {stamp(e['t'])}{copied(e)}{' [not answered]' if i > last_turn else ''}\n{whole(e['text'], 1500, full)}")
    said = [e for e in events if e["kind"] == "assistant"]
    if said:
        print(f"\nlast words of the assistant, {stamp(said[-1]['t'])}:\n{whole(said[-1]['text'], 1500, full)}")
    else:
        print("\nthe assistant said nothing in this file")
    calls = [i for i, e in enumerate(events) if e["kind"] == "call"]
    open_call = False
    if calls:
        call = events[calls[-1]]
        open_call = not any(e["kind"] == "result" and e["call"] == call["call"] for e in events[calls[-1]:])
        print(f"\nlast tool call, {stamp(call['t'])}: {call['name']} {one_line(call['text'], 300)}")
        print("  it has no result: the session was interrupted there, or is still running" if open_call else "  it has a result")
    else:
        print("\nno tool call in this file")
    waiting = [events[i] for i in users if i > last_turn]
    if waiting:
        print(f"\nnot answered, sent after the last turn of the assistant ({len(waiting)}):")
        for e in waiting:
            print(f"  {stamp(e['t'])}\n{whole(e['text'], 1500, full)}")
    last = events[-1]
    end = {"assistant": "the assistant had the last word", "call": "in the middle of a tool call",
           "result": "after a tool result, before the assistant replied", "interrupt": "the user interrupted the assistant",
           "user": "with a message from the user that was not answered"}[last["kind"]]
    if open_call and last["kind"] != "call":
        end += "; the last tool call never got a result"
    print(f"\nwhere it stopped, {stamp(last['t'])}: {end}")
    closing([s])
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--root", action="append", help="folder with transcripts, repeatable (default: ~/.claude/projects and ~/.codex/sessions)")
    common.add_argument("--tz", help="zone for reading and showing times: a name such as Europe/Paris or an offset such as +07:00 (default: local)")
    common.add_argument("--subagents", action="store_true", help="include sub-agent transcripts, marked [subagent]")
    window = argparse.ArgumentParser(add_help=False)
    window.add_argument("--since", help="start: YYYY-MM-DD, 'YYYY-MM-DD HH:MM', today or yesterday")
    window.add_argument("--until", help="end, same forms; a day includes that whole day")
    window.add_argument("--project", help="only sessions whose project folder contains this text")
    window.add_argument("--grep", help="only messages that match this regular expression, case ignored")
    window.add_argument("--skip-entry", action="append", metavar="NAME", help="leave out sessions started through this entry point, such as sdk-cli or exec, repeatable")
    sub = ap.add_subparsers(dest="do", required=True)
    sub.add_parser("list", parents=[common, window], help="one line per session in the window")
    m = sub.add_parser("messages", parents=[common, window], help="the user's messages in time order")
    m.add_argument("--full", action="store_true", help="print each message whole")
    r = sub.add_parser("resume", parents=[common], help="where one session started, was corrected and stopped")
    r.add_argument("session", help="a session id, the start of one, or the path of the file")
    r.add_argument("--full", action="store_true", help="print long messages whole")
    a = ap.parse_args()

    try:
        zone = zone_of(a.tz)
        roots = [Path(p).expanduser() for p in a.root] if a.root else \
            [p for p in (Path.home() / ".claude" / "projects", Path.home() / ".codex" / "sessions") if p.is_dir()]
        missing = [str(p) for p in roots if not p.is_dir()]
        if missing or not roots:
            raise ValueError("no such folder: " + ", ".join(missing) if missing else "no transcript folder found, give one with --root")
        if a.do == "resume":
            found = find_session(a.session, roots)
            if len(found) > 1:
                raise ValueError(f"{a.session!r} fits {len(found)} sessions, give more of the id:\n" + "\n".join(str(p) for p in found[:20]))
            if not found:
                print(f"no session whose id starts with {a.session!r} under {', '.join(map(str, roots))}", file=sys.stderr)
                return 1
            return show_resume(read_session(found[0]), zone, a.full)
        since = moment(a.since, zone) if a.since else None
        until = moment(a.until, zone, end=True) if a.until else None
        return show_window(a, zone, load(roots, since, a.subagents), since, until)
    except ValueError as e:
        print(f"sessions.py: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except BrokenPipeError:
        raise SystemExit(0)
