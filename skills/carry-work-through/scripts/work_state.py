#!/usr/bin/env python3
"""Hold the state file of a long piece of work against what really lies in the folder.

    python3 work_state.py new    work_state.md                          a blank state file (refuses to overwrite)
    python3 work_state.py done   work_state.md 3 --checked "36 rows, sum equals the main meter"
    python3 work_state.py check  work_state.md                          which parts hold, which only say so, what is ready, what waits
    python3 work_state.py resume work_state.md                          the same with the request, the wishes, decisions and side issues: read this
                                                                        first in a new session or after a context summary

The state file is Markdown that people read and edit. A part is a heading `### <number> <title>` under `## Parts` with lines
`- status:` (open, doing, done, waiting, dropped), `- inputs:`, `- needs:`, `- done when:`, `- evidence:`. Inputs and evidence are paths or patterns such as
`out/invoices/*.txt`, separated by commas or one per line below, relative to the
folder of the state file, or to the folder above it in which they are found. A part rests on every part whose evidence
it names as an input, and on those in `needs`.

`done` refuses while the evidence is missing or empty, an input is missing, or a part it rests on does not hold. Then it writes down a
fingerprint of inputs, evidence and wishes. Afterwards `check` tells, for every part marked done, whether an input has changed since, whether the
evidence is gone or was changed, whether something below it no longer holds, and whether a wish was added that the part has not been held
against. If a part is made again and comes out the same, what rests on it holds again without being redone.

Exit status: 0 nothing marked done is in doubt, 1 something is, 2 the file cannot be read as a state file.

What it cannot tell: whether the content is right, whether "done when" was the right condition, and whether the wishes are kept. It compares files
and not meaning. Files over 50 MB are compared by size and time of change only. It writes nothing except the state file it is given,
and there only the lines of the part that is marked, so several sessions can mark parts at once. An editor in which the file was open
all the while still overwrites what was marked since.
"""
from __future__ import annotations

import argparse
import contextlib
import difflib
import fnmatch
import glob
import hashlib
import os
import re
import shutil
import sys
import time
import unicodedata
from pathlib import Path

try:
    import fcntl
except ImportError:      # Windows
    fcntl = None

TEMPLATE = Path(__file__).resolve().parent.parent / "templates" / "work_state.md"
STATUS = ("open", "doing", "done", "waiting", "dropped")
READ = ("status", "inputs", "needs", "done when", "evidence", "checked", "seen", "note")
OTHER = {"depends on": "needs", "rests on": "needs", "requires": "needs", "after": "needs", "output": "evidence", "outputs": "evidence", "result": "evidence", "results": "evidence"}      # what people write instead
BIG = 50_000_000


class Fault(Exception):
    pass


def plain(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[*`]", "", text)).strip()


def items(value: str) -> list[str]:
    return [x.strip().strip("`").strip() for x in re.split(r"[,;]", value or "") if x.strip().strip("`").strip()]


def code(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()[:8]


@contextlib.contextmanager
def alone(folder: Path):
    """One writer at a time in this folder, or two sessions that mark a part together lose one mark."""
    f = None
    try:
        if fcntl:
            f = os.open(folder, os.O_RDONLY)
            fcntl.flock(f, fcntl.LOCK_EX)
    except OSError:      # a drive without locks
        pass
    try:
        yield
    finally:
        if f is not None:
            os.close(f)


def put(path: Path, text: str) -> None:
    """Write so that the file is the old one or the new one, also when this is killed half-way. A link stays a link."""
    path = path.resolve()
    part = path.with_name(f".{path.name}.{os.getpid()}")
    try:
        part.write_bytes(text.encode("utf-8"))
        shutil.copymode(path, part)
        os.replace(part, path)
    finally:
        part.unlink(missing_ok=True)


class State:
    def __init__(self, path: Path, root: Path | None = None):
        self.path = path
        try:
            self.lines = path.read_bytes().decode("utf-8").split("\n")      # line ends stay as they are, also those of Windows
        except OSError as e:
            raise Fault(f"cannot read {path}: {e.strerror}")
        except UnicodeDecodeError:
            raise Fault(f"{path} is not UTF-8 text; save it as UTF-8")
        self.title = path.name
        self.prints: dict[str, str] = {}
        self.sections: dict[str, list[str]] = {}
        self.parts: dict[str, dict] = {}
        section, part, key, comment, listed = "", None, "", False, False
        for n, line in enumerate(self.lines):
            line = line.lstrip("\ufeff").rstrip()
            if comment:
                if "-->" not in line:
                    continue
                line, comment = line.split("-->", 1)[1], False
            line = re.sub(r"<!--.*?-->", "", line).rstrip()
            if "<!--" in line:
                line, comment = line.split("<!--", 1)[0], True
            if not line.strip():
                continue                                      # a list may stand below an empty line, as Markdown allows
            elif line.startswith("# ") and not self.sections:
                self.title = re.sub(r"^work state:\s*", "", plain(line[2:]), flags=re.I) or path.name
            elif m := re.match(r"##\s+(.+)", line):
                section, part = plain(m.group(1)).lower(), None
                self.sections.setdefault(section, [])
            elif section == "parts" and re.match(r"###\s", line):
                m = re.match(r"###\s+(?:part\s+(?=\d))?(\w[\w.-]*?)[.:)]?(?:\s+(.*))?$", line, re.I)
                if not m:
                    raise Fault(f"line {n + 1}: a part is a heading '### <number> <title>', not {line!r}")
                if m.group(1) in self.parts:
                    raise Fault(f"line {n + 1}: part {m.group(1)} appears twice")
                part, key = dict(id=m.group(1), title=plain(m.group(2) or ""), line=n, last=n, at={}), ""
                self.parts[m.group(1)] = part
            elif part is not None and (m := re.match(r"\s*[-*]\s*\**([a-z ]+?)\**\s*:\**\s*(.*)", line, re.I)):
                key, listed = m.group(1).strip().lower(), False
                near = [OTHER[key]] if key in OTHER else difflib.get_close_matches(key, READ[:5], 1, 0.75)
                if near and key not in READ:
                    raise Fault(f"line {n + 1}: '{key}:' is not read; did you mean '{near[0]}:'?")
                if key in part["at"]:
                    raise Fault(f"line {n + 1}: part {part['id']} has two lines '{key}:', and only one can count")
                part[key], part["at"][key], part["last"] = m.group(2).strip(), [n], n
            elif part is not None and key and (re.match(r"\s+\S", line) or re.match(r"[-*]\s", line) and (listed or not part[key])):      # the value goes on, as text or as a list below it
                more = re.match(r"\s*([-*]\s+)?(.*)", line)
                listed = listed or not line[0].isspace()
                part[key] = (part[key] + (", " if more.group(1) and part[key] else " ") + more.group(2)).strip()
                part["at"][key].append(n)
                part["last"] = n
            elif section and section != "parts" and line.strip():
                if re.match(r"\s*[-*]\s*\**status\**\s*:", line, re.I):
                    raise Fault(f"line {n + 1}: a part stands under '{section}'; only those under '## Parts' are read")
                self.sections[section].append(line.rstrip())
        if comment:
            raise Fault("a comment '<!--' is never closed, so what stands after it is not read")
        if not self.parts:
            raise Fault("no part found; a part is a heading '### 1 Title' under '## Parts'")
        for p in self.parts.values():
            word = re.match(r"[a-z]*", (p.get("status") or "open").lower()).group()
            if word not in STATUS:
                raise Fault(f"part {p['id']}: status '{p.get('status')}' is none of {', '.join(STATUS)}")
            p["state"] = word
            p["in"], p["out"] = items(p.get("inputs", "")), items(p.get("evidence", ""))
            named = [re.sub(r"^part\s+", "", x, flags=re.I) for x in items(p.get("needs", ""))]
            for x in named:
                if x.lower() not in ("none", "nothing", "-") and x not in self.parts:
                    raise Fault(f"part {p['id']} needs '{x}', and there is no such part")
            p["rests"] = [x for x in named if x in self.parts]
        self.root = root.resolve() if root else self.find_root()
        for p in self.parts.values():
            for q in self.parts.values():
                if p is not q and q["id"] not in p["rests"] and any(self.same(i, o) for i in p["in"] for o in q["out"]):
                    p["rests"].append(q["id"])
        self.order()

    def find_root(self) -> Path:
        """The folder of the state file, or the one above it (or the present one) in which more of the named files are found."""
        named = {x for p in self.parts.values() for x in p["in"] + p["out"]}
        named = [x for x in named if not glob.has_magic(re.split(r"[/\\]", x)[0])]      # `**/*.csv` is found anywhere, and says nothing
        home = self.path.resolve().parent
        best, most = home, -1
        for d in dict.fromkeys([home, *list(home.parents)[:3], Path.cwd()]):
            self.root = d
            n = sum(next(self.matches(x), None) is not None for x in named)
            if n > most:
                best, most = d, n
            if n == len(named):
                break
        return best

    def same(self, a: str, b: str) -> bool:
        a, b = (os.path.normpath(os.path.join(self.root, os.path.expanduser(x))) for x in (a, b))
        return a == b or any(fnmatch.fnmatch(x, y) or fnmatch.fnmatch(x, y.replace("**" + os.sep, "")) for x, y in ((a, b), (b, a))) or a.startswith(b + os.sep) or b.startswith(a + os.sep)

    def order(self) -> None:
        mark: dict[str, int] = {}

        def visit(i, way):
            if mark.get(i) == 2:
                return
            if mark.get(i) == 1:
                raise Fault("parts rest on each other in a circle: " + " > ".join([*way[way.index(i):], i]))
            mark[i] = 1
            for j in self.parts[i]["rests"]:
                visit(j, [*way, i])
            mark[i] = 2

        for i in self.parts:
            visit(i, [])

    @property
    def wishes(self) -> list[str]:
        found = next((v for k, v in self.sections.items() if k.startswith("holds for every part")), [])
        return [plain(re.sub(r"^\s*[-*]\s*", "", x)) for x in found if re.sub(r"[-*\s]", "", x)]

    def matches(self, pattern: str):
        """Files under a name or a pattern. Links are not followed by `**`, since they can lead in a circle; hidden files need a dot."""
        for form in (None, "NFC", "NFD"):              # an accent can be written in two ways, and a disk may hold the other one
            p = Path(os.path.expanduser(unicodedata.normalize(form, pattern) if form else pattern))
            top, rest = (Path(p.anchor), p.relative_to(p.anchor)) if p.is_absolute() else (self.root, p)
            if (top / rest).is_file():
                found = iter([top / rest])
            elif (top / rest).is_dir():
                found = below(top / rest)
            elif glob.has_magic(str(rest)):
                hidden = any(x.startswith(".") and x != ".." for x in rest.parts)
                found = (f for f in top.glob(str(rest / "*" if rest.name == "**" else rest)) if f.is_file()
                         and (hidden or not any(x.startswith(".") and x != ".." for x in f.relative_to(top).parts)))
            else:
                continue
            first = next(found, None)
            if first is not None:
                yield first
                yield from found
                return

    def files(self, pattern: str) -> list[Path]:
        return sorted(self.matches(pattern))

    def print_of(self, pattern: str) -> str:
        """Number of files and a fingerprint of names and content; '' when there is nothing. Read once in a run."""
        if pattern not in self.prints:
            self.prints[pattern] = self.fingerprint(pattern)
        return self.prints[pattern]

    def fingerprint(self, pattern: str) -> str:
        found = self.files(pattern)
        if not found or not any(f.stat().st_size for f in found):
            return ""
        h, top = hashlib.sha256(), os.path.commonpath([f.parent for f in found])
        for f in found:
            s = f.stat()
            h.update(os.path.relpath(f, top).encode())
            h.update(f"{s.st_size}|{s.st_mtime_ns}".encode() if s.st_size > BIG else hashlib.sha256(f.read_bytes()).digest())
        return f"{len(found)}:{h.hexdigest()[:10]}"

    def seen(self, p: dict) -> tuple[dict[str, str], list[str]]:
        marks, wishes = {}, []
        for bit in (p.get("seen") or "").split(";")[1:]:
            k, _, v = bit.strip().rpartition("=")
            if k == "wishes":
                wishes = v.split(",")
            elif k:
                marks[k] = v
        return marks, wishes

    def doubts(self, i: str, memo: dict) -> list[str]:
        """Why a part marked done does not hold; an empty list when it does."""
        if i in memo:
            return memo[i]
        p, why = self.parts[i], []
        if not p.get("seen"):
            why.append("marked by hand, nothing on record of what was looked at (use `done`)")
        marks, wishes = self.seen(p)
        for pattern in p["out"] or [""]:
            now = self.print_of(pattern) if pattern else ""
            if not now:
                why.append(f"evidence missing or empty: {pattern or 'none named'}")
            elif pattern in marks and marks[pattern] != now:
                why.append(f"evidence changed since it was checked: {pattern}{count(marks[pattern], now)}; last written: {newest(self.files(pattern))}")
            elif marks and pattern not in marks:
                why.append(f"evidence added since the part was marked: {pattern}")
        for pattern in p["in"]:
            now = self.print_of(pattern)
            if marks and marks.get(pattern, "") != now:
                why.append(f"input {'gone' if not now else 'changed since' if pattern in marks else 'added since'}: {pattern}{count(marks.get(pattern, ''), now)}" + (f"; last written: {newest(self.files(pattern))}" if now else ""))
        for j in p["rests"]:
            if self.parts[j]["state"] != "done":
                why.append(f"rests on part {j}, which is {self.parts[j]['state']}")
            elif self.doubts(j, memo):
                why.append(f"rests on part {j}, which does not hold")
        if p.get("seen"):
            for w in self.wishes:
                if code(w) not in wishes:
                    why.append(f"not yet held against the wish: {w}")
        memo[i] = why
        return why

    def resting_on(self, i: str) -> int:
        found, todo = set(), [i]
        while todo:
            j = todo.pop()
            for q in self.parts.values():
                if j in q["rests"] and q["id"] not in found:
                    found.add(q["id"])
                    todo.append(q["id"])
        return len(found)


def below(folder: Path):
    """Every file under a folder, also under folders that are links; a link that leads in a circle is entered once."""
    entered = set()
    for d, inner, names in os.walk(folder, followlinks=True):
        if (real := os.path.realpath(d)) in entered:
            inner.clear()
            continue
        entered.add(real)
        yield from (f for f in (Path(d) / x for x in names) if f.is_file())


def newest(files: list[Path]) -> str:
    f = max(files, key=lambda x: x.stat().st_mtime)
    return f"{f.name}, {time.strftime('%d %b %H:%M', time.localtime(f.stat().st_mtime))}"


def count(old: str, new: str) -> str:
    a, b = old.split(":")[0], new.split(":")[0]
    return f" ({a} files then, {b} now)" if old and new and a != b else ""


def report(s: State) -> int:
    memo: dict = {}
    parts = list(s.parts.values())
    label = lambda p: f"  {p['id']} {p['title']}"
    held = [p for p in parts if p["state"] == "done" and not s.doubts(p["id"], memo)]
    doubt = [p for p in parts if p["state"] == "done" and s.doubts(p["id"], memo)]
    doing = [p for p in parts if p["state"] == "doing"]
    ready, blocked = [], []
    for p in (p for p in parts if p["state"] == "open"):
        lack = [f"part {j} ({'does not hold' if s.parts[j]['state'] == 'done' else s.parts[j]['state']})" for j in p["rests"] if s.parts[j]["state"] != "done" or s.doubts(j, memo)]
        made = {x for q in parts for x in q["out"]}
        lack += [f"input not there, or empty: {i}" for i in p["in"] if not s.print_of(i) and not any(s.same(i, o) for o in made)]
        (blocked if lack else ready).append((p, lack))
    named = lambda word: [p for p in parts if p["state"] == word]
    print(f"{s.title}: {len(parts)} parts, {len(held)} hold, {len(doubt)} marked done but in doubt, {len(doing)} in hand, "
          f"{len(ready)} ready, {len(blocked)} blocked, {len(named('waiting'))} waiting, {len(named('dropped'))} dropped")
    if s.root != s.path.resolve().parent:
        print(f"Paths start at {s.root}")
    if held:
        print("Holds: " + ", ".join(f"{p['id']} {p['title']}" for p in held))
    if doubt:
        print("\nMarked done, but look again:")
        for p in doubt:
            print(label(p))
            for w in s.doubts(p["id"], memo):
                print(f"      {w}")
    if doing:
        written = time.strftime("%d %b %H:%M", time.localtime(s.path.stat().st_mtime))
        print(f"\nIn hand when this file was last written ({written}). See whether it is still running and whether the result is whole:")
        for p in doing:
            there = [f"{pattern}: " + (f"{len(f)} file{'s' * (len(f) != 1)}, last written: {newest(f)}" if (f := s.files(pattern)) else "not there") for pattern in p["out"]]
            whose = re.sub(r"^doing[\s,:-]*", "", p["status"], flags=re.I)
            print(label(p) + (f", {whose}" if whose else "") + (f" ({'; '.join(there)})" if there else ""))
            if p.get("done when"):
                print(f"      whole when: {p['done when']}")
            for j in p["rests"]:
                if s.parts[j]["state"] != "done" or s.doubts(j, memo):
                    print(f"      rests on part {j}, which {'does not hold' if s.parts[j]['state'] == 'done' else 'is ' + s.parts[j]['state']}")
    if ready:
        print("\nReady, nothing stands in the way:")
        for p, _ in sorted(ready, key=lambda x: -s.resting_on(x[0]["id"])):
            n = s.resting_on(p["id"])
            print(label(p) + (f" ({n} other part{'s' * (n > 1)} rest{'s' * (n == 1)} on it)" if n else ""))
    if blocked:
        print("\nBlocked:")
        for p, lack in blocked:
            print(f"{label(p)}: {', '.join(lack)}")
    for word, head in (("waiting", "Waiting for someone or something:"), ("dropped", "Dropped:")):
        if named(word):
            print("\n" + head)
            for p in named(word):
                rest = s.resting_on(p["id"])
                print(label(p) + (f": {p['note']}" if p.get("note") else "") + (f" ({rest} rest on it)" if rest and word == "waiting" else ""))
    if not any(k.startswith("holds for every part") for k in s.sections):
        print("\nNo section 'Holds for every part': no wish can be held against the parts.")
    thin = [p["id"] for p in parts if p["state"] not in ("dropped", "waiting") and (not p.get("done when") or not p["out"])]
    if thin:
        print(f"\nNo `done when` or no `evidence` written for part {', '.join(thin)}: nothing can show that it is finished.")
    return int(bool(doubt))


def resume(s: State) -> int:
    shown = [k for k in s.sections if k != "parts" and any(re.sub(r"[-*\s]", "", x) for x in s.sections[k])]
    for k in shown[:2]:
        print(f"{k.capitalize()}\n" + "\n".join("  " + x for x in s.sections[k]) + "\n")
    status = report(s)
    for k in shown[2:]:
        print(f"\n{k.capitalize()}\n" + "\n".join("  " + x for x in s.sections[k]))
    print("\nThis compares files. Open what you are going to build on, and look at what has been said or changed since.")
    return status


def done(s: State, i: str, checked: str) -> int:
    if i not in s.parts:
        raise Fault(f"there is no part {i}; the parts are {', '.join(s.parts)}")
    p, memo = s.parts[i], {}
    stop = [] if p["out"] else ["no evidence is named: add `- evidence:` with the file that shows it"]
    stop += [f"evidence missing or empty (if empty is the result, write 'none found' into it): {x}" for x in p["out"] if not s.print_of(x)]
    stop += [f"input not there, or empty (if empty is right, write a line into it that says so): {x}" for x in p["in"] if not s.print_of(x)]
    stop += [f"rests on part {j}, which " + ("does not hold: " + "; ".join(s.doubts(j, memo)) if s.parts[j]["state"] == "done" else f"is {s.parts[j]['state']}")
             for j in p["rests"] if s.parts[j]["state"] != "done" or s.doubts(j, memo)]
    if stop:
        print(f"Not marked. Part {i} {p['title']}:\n" + "\n".join(f"  {x}" for x in stop))
        return 1
    marks = [f"{x}={s.print_of(x)}" for x in dict.fromkeys(p["out"] + p["in"])]
    if s.wishes:
        marks.append("wishes=" + ",".join(code(w) for w in s.wishes))
    with alone(s.path.resolve().parent):
        # Reading the files took a while, and somebody may have written to the state file since. So it is read again, and only this part changes.
        now = State(s.path, s.root)
        q = now.parts.get(i)
        if q is None or any(p.get(k) != q.get(k) for k in ("inputs", "needs", "evidence")):
            raise Fault(f"part {i} was rewritten while its files were being read; run the same command again")
        end = "\r" if now.lines[q["line"]].endswith("\r") else ""
        new = []
        for key, value in (("status", "done"), ("checked", checked), ("seen", time.strftime("%Y-%m-%d %H:%M") + "; " + "; ".join(marks))):
            line = f"- {key}: {value}{end}"
            at = q["at"].get(key)
            if at:
                now.lines[at[0]] = line
                for n in at[1:]:
                    now.lines[n] = None
            else:
                new.append(line)
        now.lines[q["last"] + 1:q["last"] + 1] = new
        put(s.path, "\n".join(x for x in now.lines if x is not None))
    print(f"Part {i} {p['title']}: done, looked at: {checked}")
    if s.root != s.path.resolve().parent:
        print(f"Paths start at {s.root}")
    late = max((f for x in p["in"] for f in s.files(x)), key=lambda f: f.stat().st_mtime, default=None)
    for x in p["out"]:
        found = s.files(x)
        if hollow := [f.name for f in found if not f.stat().st_size]:
            print(f"LOOK AGAIN: {len(hollow)} of {len(found)} files of {x} are empty: {', '.join(hollow[:5])}")
        first = min(found, key=lambda f: f.stat().st_mtime)
        if late and first.stat().st_mtime < late.stat().st_mtime:
            print(f"LOOK AGAIN: {newest([first])}, is older than the input {newest([late])}. Was it made from it?")
    if s.wishes:
        print("Recorded as held against: " + "; ".join(s.wishes))
    fresh = State(s.path, s.root)
    fresh.prints = s.prints
    free = [q["id"] + " " + q["title"] for q in fresh.parts.values() if i in q["rests"] and q["state"] == "open"
            and all(fresh.parts[j]["state"] == "done" and not fresh.doubts(j, {}) for j in q["rests"])]
    if free:
        print("Now free: " + ", ".join(free))
    return 0


def main() -> int:
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("command", choices=["new", "done", "check", "resume"])
    a.add_argument("file", type=Path)
    a.add_argument("part", nargs="?", help="number of the part, for `done`")
    a.add_argument("--checked", help="what you looked at and what it showed, for `done`")
    a.add_argument("--root", type=Path, help="folder the paths start from, if it is not found by itself")
    x = a.parse_args()
    if x.command == "new":
        text = TEMPLATE.read_text(encoding="utf-8")
        try:
            with x.file.open("x", encoding="utf-8") as f:
                f.write(text)
        except FileExistsError:
            raise Fault(f"{x.file} exists already; read it with `resume`")
        print(f"{x.file} written. Fill in the request, what holds for every part, and the parts.")
        return 0
    s = State(x.file, x.root)
    if x.command == "done":
        if not x.part or not (x.checked or "").strip():
            raise Fault('`done` needs the number of the part and --checked "what you looked at and what it showed"')
        return done(s, x.part, plain(x.checked))
    return report(s) if x.command == "check" else resume(s)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (Fault, OSError) as e:
        print(f"work_state: {e}", file=sys.stderr)
        raise SystemExit(2)
