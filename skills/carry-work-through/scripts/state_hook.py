#!/usr/bin/env python3
"""Hook for the start of a session (Claude Code and Codex): say which long pieces of work have a page in this folder, and no more than that.

A page is a file `work_state*.md` in the folder of the session or up to six levels below it (not behind links), changed within the last 45 days.
- New session: one line for each page. The hook cannot know what the session will be about, so it puts no page before it whole.
- Session that goes on (resumed, or after a context summary): the page this session worked on last, whole and held against the files,
  and the others it used by name. If it used none, nothing.
- No page: nothing. A search that ran out of time says so.
It costs nothing per message, sends nothing and never stops a session. The only thing it writes is the list of pages it has seen, in
~/.cache/carry-work-through/, so that a slow disk does not hide one.

Off for a session: WORK_STATE_HOOK=0. Off for a folder: an empty file `.no_work_state_hook` in it.
"""
import contextlib
import io
import json
import os
import re
import signal
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import work_state as ws  # noqa: E402

WISH = ("When the person says something that holds for more than the thing in hand (\"whatever goes to the parents ...\"), write it onto the page of that work before you answer, also when "
        "today's job is small, and look which finished parts it touches.")
MOST = 7000                # characters; Claude Code cuts at 10,000, Codex at about 2,500 tokens
LISTED = 8
OLD = 45 * 86400
DEEP, SECONDS = 6, float(os.environ.get("WORK_STATE_SECONDS", 3))      # a large project is searched as far as this goes
TAIL = 40_000_000          # the record of a session is read from its end in pieces of so many bytes, until a page is found in one
SKIP = {"node_modules", "__pycache__", "venv", "site-packages", "outputs"}
END = time.monotonic() + 4 * SECONDS
SEEN = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache") / "carry-work-through" / "pages.json"


def fresh(f: Path) -> bool:
    """A page that was changed lately, and not the blank one that comes with this skill."""
    try:
        return f.is_file() and not (f.parent.name == "templates" and (f.parent.parent / "scripts" / "work_state.py").exists()) and time.time() - f.stat().st_mtime < OLD
    except OSError:
        return False


def pages(top: Path) -> tuple[list[Path], bool]:
    """The pages in a folder, the last changed first, and whether the search came to its end."""
    try:
        seen = json.loads(SEEN.read_text(encoding="utf-8"))
        known = [Path(p) for p in seen.get(str(top), [])]
    except (OSError, ValueError, AttributeError):
        seen, known = {}, []
    todo, found, end = [(str(top), 0)], {f for f in known if fresh(f)}, time.monotonic() + SECONDS
    while todo and time.monotonic() < end:
        d, depth = todo.pop(0)                             # breadth first: what lies near is found in any case
        try:
            entries = list(os.scandir(d))
        except OSError:
            continue
        for e in entries:
            try:
                if e.name.startswith("work_state") and e.name.endswith(".md"):
                    found |= {Path(e.path)} if fresh(Path(e.path)) else set()
                elif depth < DEEP and not e.name.startswith(".") and e.name not in SKIP and e.is_dir(follow_symlinks=False):
                    todo.append((e.path, depth + 1))
            except OSError:
                continue
    if found != set(known):
        try:
            SEEN.parent.mkdir(parents=True, exist_ok=True)
            new = SEEN.with_name(f"pages.{os.getpid()}")
            new.write_text(json.dumps({**seen, str(top): sorted(map(str, found))}), encoding="utf-8")
            new.replace(SEEN)
        except OSError:
            pass                                           # without the list the next search starts from nothing, no more
    return sorted(found, key=lambda f: -f.stat().st_mtime), not todo


def pieces(record: str):
    """The lines of a record that name a page in a call of a tool, the last piece of the record first; each piece from its end."""
    until = time.monotonic() + 4 * SECONDS
    with open(record, "rb") as f:
        at, head = f.seek(0, 2), b""
        while at and time.monotonic() < until:
            size = min(TAIL, at)
            at -= size
            f.seek(at)
            lines = (f.read(size) + head).split(b"\n")
            head = lines.pop(0) if at else b""                        # it begins in the piece before
            yield [x for x in reversed(lines) if b"work_state" in x and (b"tool_use" in x or b"_call" in x)]


def texts(x) -> list[str]:
    """All words in the input of a call, as they were before JSON put its signs into them."""
    if isinstance(x, str) and x[:1] == "{":
        with contextlib.suppress(ValueError):
            return texts(json.loads(x))
    return [x] if isinstance(x, str) else [s for v in (x.values() if isinstance(x, dict) else x if isinstance(x, list) else []) for s in texts(v)]


WORKS = re.compile(r"work_state\.py\S*\s|>\s*\S*work_state|\bsed -i|\btee\b|<<|write_text|\*\*\* (?:Add|Update) File")        # in a shell: more than reading
NAME = re.compile(r"\"([^\"\n]*work_state[\w.-]*\.md)\"|'([^'\n]*work_state[\w.-]*\.md)'|([^\s\"'\\;|&()<>=`]*work_state[\w.-]*\.md)")


def used(record: str, top: Path, found: list[Path]) -> list[Path]:
    """Pages that this session used, those it did more with than reading first, then the last one first. From its own calls of tools: that a page was listed to it does not count."""
    out: dict[Path, bool] = {}                             # page: only read
    try:
        for lines in pieces(record):
            for line in lines:
                try:
                    j = json.loads(line)
                except ValueError:
                    continue
                inside = (j.get("payload") or j.get("message")) if isinstance(j, dict) else None      # Codex; Claude Code
                if isinstance(inside, dict):
                    for c in reversed(inside.get("content") if isinstance(inside.get("content"), list) else [inside]):
                        if isinstance(c, dict) and (c.get("type") == "tool_use" or str(c.get("type")).endswith("_call")):
                            named(c, Path(j.get("cwd") or top), found, out)
            if out:
                break
    except (OSError, TypeError):
        pass
    return sorted(out, key=lambda f: out[f])


def named(c: dict, base: Path, found: list[Path], out: dict[Path, bool]) -> None:
    """Put the pages that one call names into `out`."""
    words = texts(c.get("input") or c.get("arguments") or c.get("action") or "")
    call = "\n".join(words)
    went = re.findall(r"\bcd\s+(?:\"([^\"]+)\"|'([^']+)'|([^\s;&|]+))", call)
    folders = [base / Path("".join(w)).expanduser() for w in reversed(went)] + [base]          # where the command stood, the last place first
    read = c.get("name") in ("Read", "Grep", "Glob") or c.get("name") not in ("Edit", "Write", "MultiEdit") and not WORKS.search(call)
    given = c.get("input") if isinstance(c.get("input"), dict) else {}
    names = [str(given[k]) for k in ("file_path", "path") if re.search(r"work_state[\w.-]*\.md$", str(given.get(k, "")))] or ["".join(m) for m in NAME.findall(call)]
    for name in reversed(names):
        name = re.sub(r"^.*\$\{?\w+\}?/", "", name)                                             # what a variable stood for is not known here
        here = next((f for f in (d / Path(name).expanduser() for d in folders) if fresh(f)), None)
        fits = [here] if here else [f for f in found if str(f).endswith("/" + name.lstrip("./"))]
        if len(fits) == 1:                                 # a bare name that fits several pages: none is taken
            page = Path(os.path.normpath(fits[0]))
            out[page] = out.get(page, True) and read


@contextlib.contextmanager
def soon():
    """Holding pages against their files ends with this hook's time, or many large inputs would keep the session waiting."""
    def late(*_):
        raise ws.Fault("its files are too many or too large to be read now; run work_state.py check")
    if not hasattr(signal, "setitimer"):                   # Windows
        yield
        return
    signal.signal(signal.SIGALRM, late)
    signal.setitimer(signal.ITIMER_REAL, max(0.01, END - time.monotonic()))
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)


def look(page: Path) -> tuple[str, str, str]:
    """Title, a few words on where it stands, and what the check says ('' for a page without parts the script can read)."""
    try:
        with soon():
            s, out = ws.State(page), io.StringIO()
            with contextlib.redirect_stdout(out):
                doubt = ws.report(s)
    except (ws.Fault, OSError) as e:
        why = "" if "no part found" in str(e) else f"The script could not check this page: {e}"
        head = re.search(r"^#\s+(.+)", page.read_text(encoding="utf-8", errors="replace"), re.M)
        return (re.sub(r"^work state:\s*", "", ws.plain(head.group(1)), flags=re.I) if head else page.stem), why, why
    left = sum(p["state"] not in ("done", "dropped") for p in s.parts.values())
    return s.title, (f"{left} of {len(s.parts)} parts not finished" if left else "all parts finished") + (", some marked done need another look" if doubt else ""), out.getvalue()


def day(f: Path) -> str:
    return time.strftime("%d %b %H:%M", time.localtime(f.stat().st_mtime))


def name_of(f: Path, top: Path) -> str:
    return str(f.relative_to(top)) if f.is_relative_to(top) else str(f)


def whole(page: Path, others: list[Path], top: Path) -> str:
    check = look(page)[2]
    body = page.read_text(encoding="utf-8", errors="replace").strip()
    tail = f"\n\nHeld against the files just now:\n{check.strip()}" if check else ""
    also = "\n\nThis session also used: " + ", ".join(name_of(f, top) for f in others[:4]) if others else ""
    if len(tail) > MOST - 2500:
        tail = tail[:MOST - 2600] + "\n[the list goes on; run work_state.py check]"
    room = MOST - len(tail) - len(also) - 900
    if len(body) > room:
        body = body[:max(room, 1500)] + "\n[the page goes on; read it]"
    return (f"This session has worked on a long piece of work. Its page, {name_of(page, top)}, last changed {day(page)}:\n\n{body}{tail}{also}\n\nBefore the next step on it, open the skill "
            f"carry-work-through. If the session is about something else by now, leave the work alone. {WISH}")[:MOST]


def listed(found: list[Path], top: Path, searched: bool) -> str:
    lines, finished = [], 0
    for page in found:
        if len(lines) == LISTED:
            break
        title, stands, _ = look(page)
        if stands == "all parts finished":
            finished += 1
            continue
        lines.append(f"- {name_of(page, top)} (last changed {day(page)}): {title[:120]}" + (f"; {stands}" if stands else ""))
    rest = len(found) - len(lines) - finished
    more = ([f"{rest} older"] if rest else []) + ([f"{finished} with all parts finished"] if finished else [])
    stopped = "" if searched else f"The search for pages of long work (work_state*.md) stopped after {SECONDS:g} s in this large folder; there may be more."
    if not lines:
        return stopped
    return ("Long work in this folder, each with its own page:\n" + "\n".join(lines) + (f"\nNot listed: {', '.join(more)}." if more else "") + (f"\n{stopped}" if stopped else "")
            + "\n\nThis session may be about none of them. If it goes on with one, or touches what it made, read that page whole and open the skill carry-work-through before the first step: the person's "
            f"wishes for it stand there and nowhere else. Leave the others alone. {WISH}")[:MOST]


def main() -> int:
    if os.environ.get("WORK_STATE_HOOK") == "0":
        return 0
    try:
        told = json.load(sys.stdin)
        top = Path(told.get("cwd") or os.getcwd())
    except (ValueError, AttributeError):
        told, top = {}, Path.cwd()
    try:
        if (top / ".no_work_state_hook").exists():
            return 0
        found, searched = pages(top)
        if told.get("source") in ("resume", "compact", "fork") and told.get("transcript_path"):
            mine = used(told["transcript_path"], top, found)
            say = whole(mine[0], mine[1:], top) if mine else ""
        else:
            say = listed(found, top, searched)
        if say:
            print(say)
    except Exception as e:                                 # a hook must not stand in the way of a session
        print(f"state_hook: {type(e).__name__}: {e}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
