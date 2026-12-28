#!/usr/bin/env python3
"""Hook for the start of a session (Claude Code and Codex): put the pages of long work in this folder before the assistant.

A page is a file `work_state*.md` in the folder of the session or up to six levels below it, changed within the last 45 days. It prints
- nothing when there is none,
- for one page: the page as it stands, and after it what `work_state.py check` says when the page has parts the script can read,
- for several: a line for each, since it cannot know which of them this session is about.
Runs at startup, resume, clear and after a context summary. It costs nothing per message. It writes nothing, sends nothing and never stops a session.

Off for a session: WORK_STATE_HOOK=0. Off for a folder: an empty file `.no_work_state_hook` in it.
"""
import contextlib
import io
import json
import os
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import work_state as ws  # noqa: E402

WISH = ("When the person says something that holds for more than the thing in hand (\"whatever goes to the parents ...\"), write it onto the page of that work before you answer, also when "
        "today's job is small, and look which finished parts it touches.")
MOST = 7000                # characters; Claude Code cuts at 10,000, Codex at about 2,500 tokens
OLD = 45 * 86400
DEEP, SECONDS = 6, 1.5     # a large project is searched as far as this goes
SKIP = {"node_modules", "__pycache__", "venv", "site-packages", "outputs"}


def pages(top: Path) -> list[Path]:
    todo, found, end = [(str(top), 0)], [], time.monotonic() + SECONDS
    while todo and time.monotonic() < end:
        d, depth = todo.pop(0)                             # breadth first: what lies near is found in any case
        try:
            entries = list(os.scandir(d))
        except OSError:
            continue
        for e in entries:
            try:
                if e.name.startswith("work_state") and e.name.endswith(".md") and e.is_file():
                    if time.time() - e.stat().st_mtime < OLD:
                        found.append(Path(e.path))
                elif depth < DEEP and not e.name.startswith(".") and e.name not in SKIP and e.is_dir(follow_symlinks=False):
                    todo.append((e.path, depth + 1))
            except OSError:
                continue
    return sorted(found, key=lambda f: -f.stat().st_mtime)


def look(page: Path) -> tuple[str, str, str]:
    """Title, a few words on where it stands, and what the check says ('' for a page without parts the script can read)."""
    try:
        s = ws.State(page)
    except (ws.Fault, OSError):
        head = re.search(r"^#\s+(.+)", page.read_text(encoding="utf-8", errors="replace"), re.M)
        return (re.sub(r"^work state:\s*", "", ws.plain(head.group(1)), flags=re.I) if head else page.stem), "", ""
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        doubt = ws.report(s)
    left = sum(p["state"] not in ("done", "dropped") for p in s.parts.values())
    return s.title, (f"{left} of {len(s.parts)} parts not finished" if left else "all parts finished") + (", some marked done need another look" if doubt else ""), out.getvalue()


def text(top: Path) -> str:
    found = pages(top)
    if not found:
        return ""
    day = lambda f: time.strftime("%d %b %H:%M", time.localtime(f.stat().st_mtime))
    if len(found) == 1:
        page, (_, _, check) = found[0], look(found[0])
        body = page.read_text(encoding="utf-8", errors="replace").strip()
        tail = f"\n\nHeld against the files just now:\n{check.strip()}" if check else ""
        room = MOST - len(tail) - 900
        if len(body) > room:
            body = body[:max(room, 1500)] + "\n[the page goes on; read it]"
        return (f"There is long work in this folder. Its page, {page.relative_to(top)}, last changed {day(page)}:\n\n{body}{tail}\n\nIf this session goes on with it or touches what it made, open the skill "
                f"carry-work-through first. If it is about something else, leave the work alone. {WISH}")[:MOST]
    lines = []
    for page in found[:12]:
        title, stands, _ = look(page)
        lines.append(f"- {page.relative_to(top)} (last changed {day(page)}): {title}" + (f"; {stands}" if stands else ""))
    more = f"\n- and {len(found) - 12} older ones" if len(found) > 12 else ""
    return ("There are several long pieces of work in this folder, each with its own page:\n" + "\n".join(lines) + more + "\n\nIf this session goes on with one of them, or touches what it "
            "made, read that page and open the skill carry-work-through before the first step. The person's wishes for it stand there and nowhere else. "
            f"Leave the others alone. {WISH}")[:MOST]


def main() -> int:
    if os.environ.get("WORK_STATE_HOOK") == "0":
        return 0
    try:
        top = Path(json.load(sys.stdin).get("cwd") or os.getcwd())
    except (ValueError, AttributeError):
        top = Path.cwd()
    try:
        if not (top / ".no_work_state_hook").exists() and (say := text(top)):
            print(say)
    except Exception as e:                                 # a hook must not stand in the way of a session
        print(f"state_hook: {type(e).__name__}: {e}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
