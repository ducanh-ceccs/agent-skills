#!/usr/bin/env python3
"""Lay out the raw material of one day, or of any stretch of time: what was asked, what came back, what was committed or changed.

    gather_day.py --since today --out /tmp/day.md
    gather_day.py --since yesterday --until yesterday --project atlas
    gather_day.py --since "2021-03-02 16:00" --repo ~/work/atlas --folder ~/work/figures --skip-entry sdk-cli

It prints, in this order:
  1. Sessions with Claude Code or Codex that had a message from the user in the window, grouped by project folder. Under
     each request stand the last words of the assistant before the next request, shortened, and the files that the
     assistant's edit tools wrote. For a session that began earlier, its very first request is shown too, since that is
     where the purpose of the work was stated.
  2. Commits of the window, in the repositories those sessions ran in or wrote to and in each --repo. All local branches are
     read, but not the snapshots that some tools keep under other refs. A commit that exists twice after a rebase is
     shown once, and merge commits are left out.
  3. Files changed in the window and not committed, in the same repositories, and files changed under each --folder.
  4. What to look at before writing: requests nobody answered, repositories with commits but no session, and whether the
     window is still open.

The window: --since and --until take YYYY-MM-DD, "YYYY-MM-DD HH:MM", today or yesterday, and a day given to --until
includes that whole day. (`git log --since=2021-03-02` on its own starts at the present clock time of that day, not at
midnight, and so drops the commits of the morning. This script passes exact times.)

With --out the sheet goes to that file and only the counts are printed. Without it, everything goes to standard output.
The file can be read by you alone; an earlier sheet is replaced, any other file is not. Nothing else is written. The sheet holds the user's own messages, so it is working material and not something to send.
What looks like a password or token is masked by pattern, which can miss one.

What it cannot tell: whether something the assistant said is true, which result matters, what a request was for when
nobody wrote it down, and any work done away from these sessions, repositories and folders (a meeting, a phone call,
reading on paper). A file written by a shell command shows up only through its repository or a --folder.

Session files are read whole, up to a minute for each gigabyte written to since the start of the window, so give
--project when only one is needed.

Needs sessions.py beside it. Only the standard library is used; without git, parts 2 and 3 are left out and said so.
Ends with 0 when it found something, 1 when the window is empty, 2 when it could not run.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    import sessions as S
except ImportError:
    sys.exit("gather_day.py: sessions.py is missing; it belongs in the same folder as this script")

EDIT_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}
PATCHED = re.compile(r"\*\*\* (?:Add|Update) File: ([^\n\\\"]+)")
CONTROL = re.compile(r"/(?:compact|clear|model|cost|usage|status|context|config|login|logout|help|exit|quit|resume)\s*")
SKIPPED_FOLDERS = {"node_modules", "__pycache__", "site-packages", "venv"}
CAP = 40   # lines per list of files; the rest is counted


def inside(t, since, until) -> bool:
    return (not since or t >= since) and (not until or t < until)


def written(events: list[dict]) -> list[str]:
    """Paths that edit tools were asked to write. A call that failed is not told apart."""
    found = []
    for e in events:
        if e["kind"] != "call":
            continue
        if e["name"] in EDIT_TOOLS:
            try:
                given = json.loads(e["text"])
            except ValueError:
                continue
            found.append(str(given.get("file_path") or given.get("notebook_path") or "") if isinstance(given, dict) else "")
        else:
            found += PATCHED.findall(e["text"])
    return list(dict.fromkeys(p.strip() for p in found if p.strip()))


def short_paths(paths: list[str], project: str, limit: int = 6) -> str:
    names = [os.path.relpath(p, project) if project and p.startswith(project.rstrip("/") + "/") else S.folder(p) for p in paths]
    return ", ".join(names[:limit]) + (f" and {len(names) - limit} more" if len(names) > limit else "")


def peek(path: Path) -> tuple[str, str]:
    """Project folder and entry point as the first rows give them, without reading the whole file. Empty when not there."""
    with path.open("rb") as f:
        head = f.read(200_000)
    first = lambda name: next(iter(re.findall(rb'"%s"\s*:\s*"([^"]*)"' % name, head)), b"").decode("utf-8", "replace")
    return first(b"cwd"), first(b"entrypoint")


def read_window(roots: list[Path], since, until, project: str, skipped: set[str]) -> list[dict]:
    """Every session that may matter, reduced to its first request and to what happened in the window."""
    kept = []
    for path in S.files(roots):
        if S.is_subagent_path(path):
            continue
        try:
            if path.stat().st_mtime < since.timestamp():
                continue
            folder, entry = peek(path)
        except OSError:
            continue
        if (folder and project not in folder.lower()) or entry.lower() in skipped:
            continue
        s = S.read_session(path, False)
        if s["sub"]:
            continue
        s["first"] = next((e for e in s["events"] if e["kind"] == "user" and e["copy"] != "app"), None)
        after = next((e for e in s["events"] if until and e["t"] >= until and e["kind"] in ("user", "assistant")), None)
        s["late"] = after["t"] if after and after["kind"] == "assistant" else None      # the last request was answered after the window
        s["events"] = [e for e in s["events"] if inside(e["t"], since, until) and not (e["kind"] == "user" and e["copy"] in ("retimed", "app"))]
        kept.append(s)
    return kept


def session_part(a, zone, since, until, out) -> tuple[int, list[str], list[str], list[str]]:
    """Writes part 1. Returns the number of requests, the project folders, the requests without a reply, and the folders written to."""
    roots = [Path(p).expanduser() for p in a.root] if a.root else \
        [p for p in (Path.home() / ".claude" / "projects", Path.home() / ".codex" / "sessions") if p.is_dir()]
    missing = [str(p) for p in roots if not p.is_dir()]
    if missing:
        raise ValueError("no such folder: " + ", ".join(missing))
    wanted, skipped = (a.project or "").lower(), {x.lower() for x in a.skip_entry or []}
    loaded = read_window(roots, since, until, wanted, skipped)
    groups: dict[int, tuple[dict, list]] = {}
    for s, e in S.own_messages(loaded):
        if wanted in s["project"].lower() and s["entry"].lower() not in skipped and not CONTROL.fullmatch(e["text"]):
            groups.setdefault(id(s), (s, []))[1].append(e)
    clock = lambda t: t.astimezone(zone).strftime("%m-%d %H:%M" if a.days else "%H:%M")
    out("## 1. Sessions\n")
    if not groups:
        out("none with a message from the user in this window\n")
    unanswered, projects, wrote_in, n = [], {}, [], 0
    for s, mine in groups.values():
        projects.setdefault(s["project"], []).append((mine[0]["t"], str(s["path"]), s, mine))
    for project in sorted(projects, key=lambda p: min(x[0] for x in projects[p])):
        out(f"### {S.folder(project)}\n")
        for _, _, s, mine in sorted(projects[project], key=lambda x: x[:2]):
            events = s["events"]
            out(f"**{S.label(s)} {S.short_id(s)}**, {len(mine)} request{'s' if len(mine) != 1 else ''}")
            if s["first"] and s["first"]["t"] < since:
                out(f"  began {s['first']['t'].astimezone(zone):%Y-%m-%d} with: {S.one_line(s['first']['text'], 240)}")
            for e in mine:
                n += 1
                i = next(k for k, x in enumerate(events) if x is e)
                following = next((k for k in range(i + 1, len(events)) if events[k]["kind"] == "user"), len(events))
                turn = events[i + 1:following]
                said = [x for x in turn if x["kind"] == "assistant"]
                out(f"- {clock(e['t'])} asked: {S.one_line(e['text'], 220)}")
                if said:
                    stopped = " (interrupted)" if turn[-1]["kind"] == "interrupt" else ""
                    out(f"  {clock(said[-1]['t'])} came back{stopped}: {S.one_line(said[-1]['text'], 700 if e is mine[-1] else 260)}")
                elif following == len(events) and s["late"]:
                    out(f"  came back after the window, at {s['late'].astimezone(zone):%m-%d %H:%M}")
                elif following == len(events):
                    out("  no reply in the window" + (", though tools were called" if turn else ""))
                    unanswered.append(f"{clock(e['t'])} {Path(project).name}: {S.one_line(e['text'], 120)}")
                files = written(turn)
                wrote_in += [str(Path(project, f).parent) for f in files]
                if files:
                    out(f"  wrote: {short_paths(files, project)}")
            out("")
    bad = sum(s["bad"] for s in loaded)
    out(f"{len(groups)} sessions, {n} requests; {len(loaded)} files read" + (f", {bad} unreadable lines" if bad else "") + "\n")
    return n, list(projects), unanswered, list(dict.fromkeys(wrote_in))


def git(repo: str, *args: str) -> str | None:
    try:
        r = subprocess.run(["git", "-C", repo, *args], capture_output=True, encoding="utf-8", errors="replace", timeout=60,
                           env={**os.environ, "GIT_OPTIONAL_LOCKS": "0"})      # only looks, and does not get in the way of a commit
    except (OSError, subprocess.TimeoutExpired):
        return None
    return r.stdout if r.returncode == 0 else None


def repositories(folders: list[str]) -> dict[str, list[str]]:
    """Common git folder -> work trees, so that several work trees of one repository are read once."""
    found: dict[str, list[str]] = {}
    for f in folders:
        if not Path(f).is_dir():
            continue
        lines = (git(f, "rev-parse", "--show-toplevel", "--git-common-dir") or "").splitlines()
        if len(lines) == 2:
            common = str((Path(f) / lines[1]).resolve())
            if lines[0] not in found.setdefault(common, []):
                found[common].append(lines[0])
    return found


def commits(repo: str, since, until, author: str | None) -> list[tuple] | None:
    """None when git could not read them."""
    early = f"--since={(since - timedelta(days=2)).isoformat()}" if since else "--max-count=200"
    log = git(repo, "log", "--branches", "HEAD", "--no-merges", early, "--shortstat", "--format=%x1e%h%x1f%ct%x1f%at%x1f%an%x1f%s")
    if log is None:
        return None if git(repo, "rev-parse", "--verify", "HEAD") else []      # [] for a repository without a commit
    kept, seen = [], set()
    for block in log.split("\x1e")[1:]:
        head, _, stat = block.partition("\n")
        parts = head.split("\x1f")
        if len(parts) != 5:
            continue
        sha, at, made, name, subject = parts[0], int(parts[1]), int(parts[2]), parts[3], parts[4]
        t = datetime.fromtimestamp(at, timezone.utc)
        if not inside(t, since, until) or (author and author.lower() not in name.lower()) or (made, subject) in seen:
            continue
        seen.add((made, subject))
        n = re.search(r"(\d+) files? changed", stat)
        kept.append((t, sha, name, subject, int(n.group(1)) if n else 0, datetime.fromtimestamp(made, timezone.utc)))
    return sorted(kept)


def uncommitted(tree: str) -> list[str] | None:
    raw = git(tree, "status", "--porcelain", "-z", "--untracked-files=all")
    if raw is None:
        return None
    names, fields = [], iter(raw.split("\0"))
    for x in fields:
        if len(x) > 3:
            names.append(x[3:])
            if "R" in x[:2] or "C" in x[:2]:
                next(fields, None)             # the old name of a renamed file
    return names


def save(path: Path, text: str) -> None:
    f, part = tempfile.mkstemp(dir=path.parent, prefix=".sheet-")      # readable by the owner only
    try:
        with open(f, "w", encoding="utf-8", errors="replace") as o:
            o.write(text)
        os.replace(part, path)
    except BaseException:
        os.unlink(part)
        raise


def changed(root: str, names: list[str], since, until) -> list[tuple]:
    found = []
    for name in names:
        try:
            t = datetime.fromtimestamp(os.stat(os.path.join(root, name)).st_mtime, timezone.utc)
        except OSError:
            continue
        if inside(t, since, until):
            found.append((t, name))
    return sorted(found)


def files_in(folder: str) -> list[str]:
    names = []
    for d, ds, fs in os.walk(folder):
        ds[:] = sorted(x for x in ds if not x.startswith(".") and x not in SKIPPED_FOLDERS)
        names += [os.path.relpath(os.path.join(d, f), folder) for f in sorted(fs) if not f.startswith(".")]
    return names


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--since", default="today", help="start: YYYY-MM-DD, 'YYYY-MM-DD HH:MM', today or yesterday (default: today)")
    ap.add_argument("--until", help="end, same forms; a day includes that whole day (default: now)")
    ap.add_argument("--project", help="only sessions whose project folder contains this text")
    ap.add_argument("--repo", action="append", default=[], help="a git repository to read as well, repeatable")
    ap.add_argument("--folder", action="append", default=[], help="a folder whose changed files are listed, repeatable")
    ap.add_argument("--author", help="only commits whose author name contains this text")
    ap.add_argument("--skip-entry", action="append", metavar="NAME", help="leave out sessions started this way, such as sdk-cli or exec, repeatable")
    ap.add_argument("--root", action="append", help="folder with session files, repeatable (default: ~/.claude/projects and ~/.codex/sessions)")
    ap.add_argument("--tz", help="zone for reading and showing times, such as Europe/Paris or +07:00 (default: local)")
    ap.add_argument("--out", metavar="FILE", help="write the sheet to this file and print only the counts")
    a = ap.parse_args()
    lines: list[str] = []
    out = lines.append
    try:
        zone = S.zone_of(a.tz)
        since, until = S.moment(a.since, zone), S.moment(a.until, zone, end=True) if a.until else None
        if until and until <= since:
            raise ValueError("--until is not later than --since")
        for f in a.repo + a.folder:
            if not Path(f).expanduser().is_dir():
                raise ValueError(f"no such folder: {f}")
        sheet = Path(a.out).expanduser() if a.out else None
        if sheet and sheet.exists():
            with sheet.open(encoding="utf-8", errors="replace") as f:
                if not f.readline().startswith("# Raw material"):
                    raise ValueError(f"{sheet} exists and is not a sheet of this script, so it is left as it is; choose another name")
        now = datetime.now(timezone.utc)
        a.days = (min(until, now) if until else now) - since > timedelta(hours=30)
        stamp = lambda t: t.astimezone(zone).strftime("%Y-%m-%d %H:%M")
        out(f"# Raw material, {stamp(since)} to {stamp(until) if until else 'now, ' + stamp(now)}\n")
        out(f"Times are in {S.zone_label(zone)}. Working material: it holds private messages and is not an update.\n")
        n, projects, unanswered, wrote_in = session_part(a, zone, since, until, out)

        have_git = git(".", "--version") is not None
        repos = repositories([str(Path(r).expanduser()) for r in a.repo] + projects + wrote_in) if have_git else {}
        clock = lambda t: t.astimezone(zone).strftime("%m-%d %H:%M" if a.days else "%H:%M")
        out("## 2. Commits\n")
        total, silent = 0, []
        unread = [r for r in a.repo if have_git and git(str(Path(r).expanduser()), "rev-parse", "--git-dir") is None]
        if not have_git:
            out("not read: git was not found\n")
        for trees in repos.values():
            found = commits(trees[0], since, until, a.author)
            if found is None:
                unread.append(trees[0])
                continue
            total += len(found)
            if found:
                out(f"### {S.folder(trees[0])}\n")
                for t, sha, name, subject, files, made in found:
                    older = f", written {made.astimezone(zone):%Y-%m-%d}" if t - made > timedelta(days=1) else ""
                    out(f"- {clock(t)} {sha} {S.one_line(subject, 150)} ({name}, {files} file{'s' if files != 1 else ''}{older})")
                out("")
                if not any(p == tree or p.startswith(tree + "/") for p in projects + wrote_in for tree in trees):
                    silent.append(S.folder(trees[0]))
        if have_git and not total:
            out(f"none in the window, in {len(repos)} repositor{'ies' if len(repos) != 1 else 'y'}\n")

        out("## 3. Files changed and not committed\n")
        loose = 0
        places = [(tree, uncommitted(tree)) for trees in repos.values() for tree in trees]
        unread += [tree for tree, names in places if names is None]
        places += [(str(Path(f).expanduser().resolve()), files_in(str(Path(f).expanduser()))) for f in a.folder]
        for root, names in places:
            found = changed(root, names or [], since, until)
            loose += len(found)
            if found:
                out(f"### {S.folder(root)}\n")
                for t, name in found[-CAP:]:
                    out(f"- {clock(t)} {name}")
                if len(found) > CAP:
                    out(f"- and {len(found) - CAP} changed earlier in the window")
                out("")
        if not loose:
            out("none found\n")

        out("## 4. Before writing\n")
        for u in unanswered:
            out(f"- no reply yet: {u}")
        for r in dict.fromkeys(unread):
            out(f"- git could not read this, or not within a minute, so it is missing above: {S.folder(str(r))}")
        for r in silent:
            out(f"- commits but no session here, so the reason for the work is not in part 1: {r}")
        if until is None or until > now:
            out(f"- the window is still open: work after {stamp(now)} is not in this sheet")
        out("- what each piece of work was for, which reading is the author's own, and what earlier updates told, are not marked in this sheet")
        counts = f"{len(projects)} project folders, {n} requests, {total} commits, {loose} files changed and not committed, {len(unanswered)} without a reply"
        if a.out:
            save(sheet, "\n".join(lines) + "\n")
            print(f"{counts}\nwritten to {a.out}")
        else:
            print("\n".join(lines))
        return 0 if n or total or loose else 1
    except BrokenPipeError:
        raise
    except (ValueError, OSError) as e:
        print(f"gather_day.py: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.stdout.reconfigure(errors="replace")      # half an emoji in one message must not end the sheet
    try:
        status = main()
        sys.stdout.flush()
    except BrokenPipeError:                       # the reader, such as `head`, has seen enough
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        status = 0
    raise SystemExit(status)
