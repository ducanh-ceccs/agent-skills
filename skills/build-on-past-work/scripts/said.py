#!/usr/bin/env python3
"""What the person typed in past sessions of Claude Code and Codex on this machine.

    said.py 2021-03-02                       each message since that day, one line each (today and yesterday work too)
    said.py 2021-03-02 "deadline|budget"     only those that match
    said.py today --answers                  each message whole, with the last words of the assistant before the next one
    said.py 3f2a91c0                         one session, by the start of its id: both sides, and where it broke off
    said.py ... ./FOLDER                     session files in another folder than those two tools use; write it with a slash

Left out: tool output, summaries, messages from other agents, text that programs put around a message, helper sessions.
What looks like a password or key is printed as ***, by pattern, so one can slip through. It is private talk: do not pass it on.
A session started by a script looks like one typed by hand. A request on this list was made; whether it was done is another matter.
"""
import json
import os
import re
import sys
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path

HOME = Path.home()
SECRET = re.compile(r"(?i)((?:token|secret|passw\w*|passwd|api[_-]?key|authorization|bearer)\b[\"']?\s*(?:[:=]|is|la|là)?\s*(?:bearer\s+)?)[^\s\"',;]{6,}|\b(?:sk|ghp|gho|xox[bp]|AKIA)[-_\w]{12,}|(?<=://)[^/\s:@]+:[^/\s@]+(?=@)")
OTHER = re.compile(r"sent this message, not the user|^\s*Delegated task|^This session is being continued|^# AGENTS\.md|^Context handoff|^\[Request interrupted")


def words(text):
    """The person's part of a message: a slash command as typed, without the blocks that programs add. Pasted text stays."""
    m = re.search(r"<command-name>(.*?)</command-name>", text)
    if m:
        a = re.search(r"<command-args>(.*?)</command-args>", text, re.S)
        return (m[1] + " " + (a[1] if a else "")).strip()
    text = re.sub(r"<(?!pasted)([a-zA-Z]\w*[-_][\w-]*|INSTRUCTIONS|skill)[^>]*>.*?</\1>", "", text, flags=re.S).strip()
    return "" if OTHER.search(text[:400]) else text


def rows(path):
    """(time, who, text) for one session file; who is person, assistant, tool or result."""
    for line in path.open(encoding="utf-8", errors="replace"):
        try:
            r = json.loads(line)
        except ValueError:
            continue
        p, when = r.get("payload") or {}, r.get("timestamp") or ""
        if r.get("isMeta") or r.get("isSidechain") or r.get("isCompactSummary") or r.get("forkedFrom"):
            continue
        a = r.get("attachment") or {}
        if a.get("type") == "queued_command":                       # typed while the assistant was busy
            who, content = "user", a.get("prompt")
        elif r.get("type") == "response_item" and p.get("type") == "message":          # Codex
            who, content = p.get("role"), p.get("content")
        elif r.get("type") == "response_item" and "call" in str(p.get("type")):
            yield when, "result" if "output" in p["type"] else "tool", p.get("name") or ""
            continue
        else:
            who, content = r.get("type"), (r.get("message") or {}).get("content")
        parts = [dict(type="text", text=content)] if isinstance(content, str) else content or []
        for b in parts if who in ("user", "assistant") else ():
            if b.get("type") == "tool_use":
                yield when, "tool", b["name"] + " " + json.dumps(b.get("input"), ensure_ascii=False)
            elif b.get("type") == "tool_result":
                yield when, "result", ""
                t = r.get("toolUseResult")
                if isinstance(t, dict) and isinstance(t.get("answers"), dict):           # a question card that the person answered
                    yield when, "person", "; ".join(f"[asked] {q} [answer] {v}" for q, v in t["answers"].items())
            elif b.get("text"):
                text = words(b["text"]) if who == "user" else b["text"]
                if text:
                    yield when, "person" if who == "user" else "assistant", SECRET.sub(lambda m: (m[1] or "") + "***", text)


def local(when):
    return datetime.fromisoformat(when.replace("Z", "+00:00")).astimezone().strftime("%Y-%m-%d %H:%M")


def sid(f):
    return re.sub(r"rollout-.{20}", "", f.stem)          # the first eight signs of a Codex id are a clock that ticks once a minute


def main(args):
    answers = "--answers" in args
    folder = next((a for a in args[1:] if os.sep in a and Path(a).is_dir()), None)
    args = [a for a in args if a not in ("--answers", folder)]
    if not args or args[0].startswith("-"):
        raise SystemExit(__doc__)
    places = {folder: [*Path(folder).rglob("*.jsonl")]} if folder else {
        "Claude Code": [*Path(os.environ.get("CLAUDE_CONFIG_DIR") or HOME / ".claude").glob("projects/*/*.jsonl")],
        "Codex": [f for g in ("sessions/*/*/*/*.jsonl", "archived_sessions/*.jsonl") for f in Path(os.environ.get("CODEX_HOME") or HOME / ".codex").glob(g)]}
    files = [f for fs in places.values() for f in fs]
    day = {"today": datetime.now(), "yesterday": datetime.now() - timedelta(1)}.get(args[0])
    day = day.strftime("%Y-%m-%d") if day else args[0] if re.fullmatch(r"\d{4}-\d\d-\d\d", args[0]) else None
    if not day:
        found = [f for f in files if args[0] in f.name]
        if len(found) != 1:
            print(f"{len(found) or 'no'} sessions have {args[0]!r} in their id" + "".join(f"\n    {sid(f)}" for f in found) + ("\ngive more of the id" if found else ". A day is written 2021-03-02"), file=sys.stderr)
            return 1
        for f in found:
            last = ""
            for when, who, text in rows(f):
                if who in ("person", "assistant"):
                    print(f"\n{local(when)}  {who.upper()}\n{text if who == 'person' else text[-1500:]}")
                last = (who, text)
            print("\nends with:", {"person": "a message that got no answer", "tool": f"a tool call without a result: {last[1][:200]}"}.get(last[0], last[0]) if last else "nothing")
        return 0
    starts = Counter(sid(f)[:8] for f in files)
    for name, fs in places.items():
        first = min((datetime.fromtimestamp(f.stat().st_mtime).strftime("%Y-%m-%d") for f in fs), default="")
        if first > day:
            print(f"{name}: nothing here is older than {first}; Claude Code deletes sessions after 30 days unless told otherwise", file=sys.stderr)
    seen, out = set(), []
    for f in files:
        if f.stat().st_mtime < datetime.fromisoformat(day).timestamp():
            continue
        reply = None
        for when, who, text in rows(f):
            if who == "assistant" and reply is not None:
                out[reply][3] = text
            if who == "person":
                reply = None
                if when and local(when) >= day and (when, text) not in seen and (len(args) < 2 or re.search(args[1], text, re.I)):
                    seen.add((when, text))
                    reply = len(out)
                    out.append([local(when), sid(f)[:8 if starts[sid(f)[:8]] == 1 else 13], text, ""])
    for when, session, text, said in sorted(out):
        print(f"{when}  {session}  " + (f"{text}\n    -> {said[-600:] or '(nothing said before the next message)'}\n" if answers else " ".join(text.split())[:200]))
    return int(not out)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
