#!/usr/bin/env python3
"""Record what a result file was made from, and check later whether that still holds.

    stamp.py write fig.png fig.csv --input runs/a.csv --script plot.py --note "years before 2015 left out by hand"
    stamp.py check fig.png          # or a folder
    stamp.py uses runs/a.csv --in . # which results were made from this file, and where else its name is written

From Python, at the end of the script that makes the result:

    from stamp import stamp
    stamp(["fig.png", "fig.csv"], inputs=["runs/a.csv"], note="years before 2015 left out by hand")

The record goes to <name>.provenance.json beside the result, under the key "stamp". Results that share
that name (run.csv and run.png) share the file: the newest stamp is under "stamp", and the stamps of the
other results stay under "earlier", each with its own inputs. Other keys in an existing file are kept.
Several sessions may stamp at once; only on a network drive without locks can one of two stamps written in
the same moment be lost.

What is compared. `check` reads every declared file again and compares its checksum with the recorded
one. Above --limit bytes (2 GB unless set) no checksum is taken, only size and modification time, and the
output says so. For the script it also shows what git said when the stamp was written: the commit, whether
the script differed from it, and which other tracked code files were changed (files git does not track
are not listed). The last line of `check` counts what was compared and how.

Status. `check` ends with 1 when something changed, is not found or a stamp file cannot be read, and with
0 otherwise. What the stamp could not vouch for from the start (no script recorded, code not committed,
git not available, a large file compared by size and date) is printed as a note and leaves the status at
0, so the status can serve as a gate. `uses` ends with 1 when no stamped result names the file.

Most folders hold no stamps. So `uses` also lists the text files (code, notes, reports, settings, tables
up to 2 MB) that contain the file's name, with the line. That is a list of places to open and no more: a
name in a text does not show that the file was read, and a number typed by hand names no file at all.

Paths. The stamp sits beside the result under the name the result was given, so a link is stamped as the
link. Inputs are recorded relative to the stamp, so a folder that is moved together with its inputs still
checks. An input far outside the folder (more than six levels up) is recorded with its full path. When
only the results are moved, the inputs are reported as not found, which is not the same as deleted.
A folder cannot be stamped as a result: stamp the files in it.

Only the standard library is used. No user or machine name is stored, though a full path may hold one.
In the recorded command, values after a name that contains key, token, secret or password (--name value,
--name=value, NAME=value) and a password inside a URL are masked. A short flag such as -p is not
recognised, so leave real secrets out of --command.

What it cannot tell you: a stamp says which files were declared and what they contained. It cannot know
about a file that was read and not declared, a module the script imports, or a setting taken from the
environment. A stamp that still holds shows that the declared files are unchanged, not that the result is
right, and a changed input does not show that the result would differ.
"""
from __future__ import annotations

import argparse
import contextlib
import hashlib
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import unicodedata
from datetime import datetime
from importlib import metadata
from pathlib import Path

try:
    import fcntl
except ImportError:      # Windows
    fcntl = None

SUFFIX = ".provenance.json"
HAND = ("note", "why", "replaces", "not_for")
WORDS = r"(?:key|token|secret|password|passwd|pwd)"
VALUE = r"(?:'[^']*'|\"(?:\\.|[^\"\\])*\"|\\.|[^\s'\"])+"                         # one word of a command, also a quoted one with spaces
SECRETS = [
    (re.compile(r"(?i)(--?[\w-]*%s[\w-]*[= ])%s" % (WORDS, VALUE)), r"\1***"),    # --api-key v, --token=v
    (re.compile(r"(?i)(?<![\w-])(\w*%s\w*=)%s" % (WORDS, VALUE)), r"\1***"),      # API_KEY=v before a command
    (re.compile(r"(\b[a-z][a-z0-9+.-]*://[^\s/:@]+:)[^\s/@]+@"), r"\1***@"),       # scheme://user:v@host
]
COUNT = {"checksum": 0, "date": 0}
SEEN: dict[tuple, str] = {}


def masked(command: str) -> str:
    for pattern, put in SECRETS:
        command = pattern.sub(put, command)
    return command


def called(argv: list[str]) -> str:
    """The call as one line. Secrets go before the words are joined, while it is still clear where each one ends."""
    out, hide = [], False
    for word in argv:
        name = re.match(r"(?i)(--?[\w-]*%s[\w-]*)(=|$)" % WORDS, word)
        out.append("***" if hide else name.group(1) + "=***" if name and name.group(2) else word)
        hide = bool(name and not name.group(2)) and not hide
    return " ".join(word if word.endswith("***") else shlex.quote(word) for word in out)


@contextlib.contextmanager
def alone(folder: Path):
    """One writer at a time in this folder, or two sessions that stamp together lose one stamp."""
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
        part.write_text(text, encoding="utf-8")
        if path.exists():
            shutil.copymode(path, part)
        os.replace(part, path)
    finally:
        part.unlink(missing_ok=True)


def named(path) -> Path:
    """The full path under the name given: the folder is resolved, a link in the last place is kept."""
    p = Path(path)
    return p.parent.resolve() / p.name if p.name else p.resolve()


def sidecar(path: Path) -> Path:
    return path.with_name(path.stem + SUFFIX)


def fingerprint(path: Path, limit: float) -> dict:
    """Checksum of a file. Above the limit, size and modification time only, and say so."""
    st = path.stat()
    if limit and st.st_size > limit:
        return {"size": st.st_size, "mtime": int(st.st_mtime), "mtime_ns": st.st_mtime_ns, "sha256": None}
    # Several stamps often name the same input, so within one run an unchanged file is read once.
    key = (str(path.resolve()), st.st_size, st.st_mtime_ns)
    if key not in SEEN:
        h = hashlib.sha256()
        with path.open("rb") as f:
            for block in iter(lambda: f.read(1 << 20), b""):
                h.update(block)
        SEEN[key] = h.hexdigest()
    return {"size": st.st_size, "sha256": SEEN[key]}


def git(where: Path, *args: str) -> str | None:
    try:
        r = subprocess.run(["git", "-C", str(where), *args], capture_output=True, encoding="utf-8", errors="replace", timeout=30,
                           env={**os.environ, "GIT_OPTIONAL_LOCKS": "0"})      # only looks, and does not get in the way of a commit
    except (OSError, subprocess.TimeoutExpired):
        return None
    return r.stdout.rstrip("\n") if r.returncode == 0 else None


def code_state(script: Path) -> dict:
    """The commit the script belongs to, and whether the script on disk is what was committed."""
    script = script.resolve()
    if git(script.parent, "--version") is None:
        return {"commit": None, "reason": "git could not be run, so the state of the code is not known"}
    top = git(script.parent, "rev-parse", "--show-toplevel")
    if not top:
        return {"commit": None, "reason": "script is not in a git repository"}
    try:
        rel = script.relative_to(Path(top).resolve())
    except ValueError:
        return {"commit": None, "reason": "git names a folder that does not hold the script"}
    commit = git(script.parent, "rev-parse", "HEAD")
    if git(Path(top), "ls-files", "--error-unmatch", str(rel)) is None:
        state = "not committed"
    elif git(Path(top), "status", "--porcelain", "--", str(rel)):
        state = "changed since the commit"
    else:
        state = "as committed"
    # Modules the script imports may be edited too, so list the other changed code files.
    # With -z names come as they are (no quotes around spaces or accents), and a rename adds its old name.
    fields = (git(Path(top), "status", "--porcelain", "-z", "--untracked-files=no") or "").split("\0")
    code = (".py", ".jl", ".r", ".R", ".m", ".sh", ".ipynb", ".do", ".sql")
    others, i = [], 0
    while i < len(fields):
        entry = fields[i]
        i += 2 if entry[:2].strip() and ("R" in entry[:2] or "C" in entry[:2]) else 1
        if len(entry) > 3 and entry.endswith(code) and entry[3:] != str(rel):
            others.append(entry[3:])
    return {"commit": commit, "script_state": state, "other_changed_code": others}


def packages() -> dict | None:
    """Versions of the installed packages that this process has actually imported. None before Python 3.10, which cannot tell."""
    if not hasattr(metadata, "packages_distributions"):
        return None
    owners = metadata.packages_distributions()
    names = {d for m in list(sys.modules) if "." not in m and m[0] != "_" for d in owners.get(m, [])}
    return {n: metadata.version(n) for n in sorted(names)}


def locate(path: str, base: Path) -> str:
    """Relative to the sidecar where possible, so that a folder can be moved as a whole."""
    p = named(path)
    try:
        return str(p.relative_to(base))
    except ValueError:
        up = os.path.relpath(p, base)
        return up if up.count("..") <= 6 else str(p)


def stamp(outputs, inputs=(), script=None, command=None, limit=2e9, **hand) -> list[Path]:
    unknown = set(hand) - set(HAND)
    if unknown:
        raise TypeError(f"unknown fields: {sorted(unknown)}")
    outputs = [outputs] if isinstance(outputs, (str, Path)) else list(outputs)
    inputs = [inputs] if isinstance(inputs, (str, Path)) else list(inputs)
    from_cli = Path(sys.argv[0] or ".").resolve() == Path(__file__).resolve()
    if script is None and not from_cli and sys.argv[0]:
        script = sys.argv[0]
        command = command or called([Path(sys.executable).name, *sys.argv])
    missing = [str(p) for p in [*outputs, *inputs, *([script] if script else [])] if not Path(p).is_file()]
    if missing:
        folders = " (a folder cannot be stamped or declared, name the files in it)" if any(Path(p).is_dir() for p in missing) else ""
        raise FileNotFoundError("nothing written, these are not files: " + ", ".join(missing) + folders)
    circular = sorted({str(o) for o in outputs for i in inputs if Path(o).resolve() == Path(i).resolve()})
    if circular:
        raise ValueError("nothing written, a result is named as its own input: " + ", ".join(circular)
                         + ". Its content before the run is no longer there to record. Keep the earlier file under another name and declare that.")

    groups: dict[Path, list[Path]] = {}
    for o in outputs:
        groups.setdefault(sidecar(named(o)), []).append(named(o))
    shared = {p: fingerprint(Path(p), limit) for p in map(str, inputs)}
    written = []
    for side, outs in groups.items():
        block = {"made_at": datetime.now().astimezone().isoformat(timespec="seconds"), "command": masked(command) if command else None}
        if script:
            s = named(script)
            block["script"] = {"path": locate(str(s), side.parent), **fingerprint(s, limit), **code_state(s)}
        block["inputs"] = [{"path": locate(p, side.parent), **fp} for p, fp in shared.items()]
        block["outputs"] = [{"path": o.name, **fingerprint(o, limit)} for o in outs]
        if not from_cli:  # the versions seen here belong to this process, so not to a script named by hand
            block["python"], block["packages"] = sys.version.split()[0], packages()
        block.update({k: v for k, v in hand.items() if v})
        with alone(side.parent):
            try:
                record = json.loads(side.read_text(encoding="utf-8")) if side.exists() else {}
            except ValueError:
                record = None
            if not isinstance(record, dict) or not isinstance(record.get("stamp", {}), dict):
                raise ValueError(f"{side} exists and holds something else, left as it is. Move it away to stamp this result.")
            # Results that share the sidecar and are not stamped again now keep their own stamp, inputs included.
            names = {o["path"] for o in block["outputs"]}
            earlier = []
            for old in blocks(record):
                left = [o for o in old.get("outputs", []) if o["path"] not in names]
                if left:
                    earlier.append({**old, "outputs": left})
            record["stamp"] = block
            record.pop("earlier", None)
            if earlier:
                record["earlier"] = earlier
            put(side, json.dumps(record, indent=1, ensure_ascii=False) + "\n")
        written.append(side)
    return written


def blocks(record) -> list[dict]:
    """Every stamp in a sidecar, newest first. Files written before "earlier" existed are read as well."""
    if not isinstance(record, dict) or not record.get("stamp"):
        return []
    first = dict(record["stamp"])
    old_style = first.pop("stamped_earlier", None)
    found = [first, *record.get("earlier", [])]
    if old_style:  # outputs kept without their inputs by an older version of this script
        found.append({"outputs": old_style, "inputs": [], "lost_inputs": True})
    return found


NOTE = "note: "


def compare(rec: dict, base: Path, what: str) -> list[str]:
    try:
        return compare_file(rec, base, what)
    except OSError as e:
        return [f"{what} cannot be read: {rec['path']} ({e.strerror})"]


def compare_file(rec: dict, base: Path, what: str) -> list[str]:
    p = base / rec["path"]
    if not p.exists():  # the same name may be written with composed or decomposed accents on another disk
        p = next((q for q in (base / unicodedata.normalize(f, rec["path"]) for f in ("NFC", "NFD")) if q.exists()), p)
    if not p.exists():
        outside = os.path.isabs(rec["path"]) or rec["path"].startswith("..")
        where = " (it lies outside the stamped folder: deleted, or the folder was moved without it)" if outside and what != "result" else ""
        return [f"{what} is not found: {rec['path']}{where}"]
    if not p.is_file():
        return [f"{what} is no longer a file: {rec['path']}"]
    if rec.get("sha256"):
        COUNT["checksum"] += 1
        same = fingerprint(p, 0)["sha256"] == rec["sha256"]
        return [] if same else [f"{what} has changed: {rec['path']}"]
    COUNT["date"] += 1
    st = p.stat()
    then = (rec["size"], rec["mtime_ns"]) if rec.get("mtime_ns") else (rec["size"], rec.get("mtime"))
    if (st.st_size, st.st_mtime_ns if rec.get("mtime_ns") else int(st.st_mtime)) != then:
        return [f"{what} has another size or date (content not compared): {rec['path']}"]
    return [f"{NOTE}{what} compared by size and date only: {rec['path']}"]


def check(side: Path) -> list[str]:
    """What no longer holds, and notes (marked as such) on what the stamp could not vouch for."""
    try:
        found = blocks(json.loads(side.read_text(encoding="utf-8")))
    except (OSError, ValueError, TypeError):
        return ["cannot be read as a stamp (not valid JSON), so nothing was compared"]
    if not found:
        return ["no stamp in this file"]
    try:
        return compare_blocks(found, side)
    except (KeyError, TypeError, AttributeError):
        return ["cannot be read as a stamp (fields are missing or of another kind), so not everything was compared"]


def upstream(path: Path, seen: set) -> list[str]:
    """An input that is itself a stamped result: is it still up to date?"""
    side = sidecar(path)
    if side in seen or not side.exists():
        return []
    try:
        found = [b for b in blocks(json.loads(side.read_text(encoding="utf-8"))) if path.name in [o["path"] for o in b.get("outputs", [])]]
        said = compare_blocks(found, side, seen | {side})
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return []
    return [f"input {path.name} is itself out of date: {s}" for s in said if not s.startswith(NOTE)]


def compare_blocks(found: list[dict], side: Path, seen: set = frozenset()) -> list[str]:
    out = []
    seen = seen | {side}
    for block in found:
        for o in block["outputs"]:
            out += compare(o, side.parent, "result")
        for i in block["inputs"]:
            out += compare(i, side.parent, "input")
            out += upstream(side.parent / i["path"], seen)
        names = ", ".join(o["path"] for o in block["outputs"])
        if block.get("lost_inputs"):
            out.append(f"{NOTE}inputs of {names} were not kept by an older version of this script; stamp again")
            continue
        s = block.get("script")
        if not s:
            out.append(f"{NOTE}no script recorded for {names}")
        else:
            out += compare(s, side.parent, "script")
            if not s.get("commit"):
                out.append(f"{NOTE}{s.get('reason') or 'no commit recorded for the script'}")
            if s.get("script_state") and s["script_state"] != "as committed":
                out.append(f"{NOTE}script was {s['script_state']} when {names} was made")
            if s.get("other_changed_code"):
                out.append(NOTE + "other code was changed and not committed: " + ", ".join(s["other_changed_code"][:5]))
    return list(dict.fromkeys(out))


TEXT = {".md", ".txt", ".rst", ".tex", ".py", ".r", ".jl", ".m", ".sh", ".sql", ".ipynb", ".qmd", ".rmd", ".json", ".yaml", ".yml", ".toml", ".cfg", ".ini", ".html", ".csv", ".tsv"}


def mentions(name: str, folder: Path, limit: int = 2_000_000) -> list[tuple[Path, int, str]]:
    """(file, line number, line) for each text file under the folder that contains the name; the first line of each file only."""
    found = []
    for here, folders, files in os.walk(folder):
        folders[:] = sorted(d for d in folders if not d.startswith(".") and d not in ("node_modules", "__pycache__"))
        for f in sorted(files):
            p = Path(here) / f
            if p.suffix.lower() not in TEXT or f == name or f.startswith(".env"):
                continue
            try:
                if p.stat().st_size > limit:
                    continue
                for n, line in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                    if name in line:
                        at = line.index(name)
                        found.append((p, n, line[max(0, at - 60):at + len(name) + 40].strip()))
                        break
            except OSError:
                continue
    return found


def sidecars(target: Path) -> list[Path]:
    if target.is_dir():
        return sorted(target.rglob("*" + SUFFIX))
    return [target if target.name.endswith(SUFFIX) else sidecar(target)]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="do", required=True)
    w = sub.add_parser("write", help="stamp one or more results")
    w.add_argument("outputs", nargs="+")
    w.add_argument("--input", action="append", default=[], help="a file the result was made from, repeatable")
    w.add_argument("--script", help="the program that made it")
    w.add_argument("--command", help="how it was called")
    w.add_argument("--note", help="what was set or changed by hand")
    w.add_argument("--why", help="why this version or this choice")
    w.add_argument("--replaces", help="which earlier result this one replaces")
    w.add_argument("--not-for", dest="not_for", help="what it must not be used for")
    w.add_argument("--limit", type=float, default=2e9, help="no checksum above this many bytes (0: always)")
    c = sub.add_parser("check", help="has anything changed since?")
    c.add_argument("targets", nargs="+")
    u = sub.add_parser("uses", help="what was made from this file, and where is it named?")
    u.add_argument("file")
    u.add_argument("--in", dest="folder", default=".")
    a = ap.parse_args()

    if a.do == "write":
        hand = {k: getattr(a, k) for k in HAND}
        for side in stamp(a.outputs, a.input, a.script, a.command, a.limit, **hand):
            print("written", side)
        return 0
    if a.do == "check":
        bad = 0
        for t in a.targets:
            found = sidecars(Path(t))
            if not found:
                print(f"{t}: no stamps here")
                bad = 1
            for side in found:
                said = check(side) if side.exists() else ["no stamp was written for this"]
                bad |= any(not s.startswith(NOTE) for s in said)
                print(f"{side}: " + ("; ".join(said) if said else "as recorded"))
        print(f"compared with the record: {COUNT['checksum']} files by checksum, {COUNT['date']} by size and date only. "
              "Not compared: anything read without being declared. An unchanged file says nothing about whether the result is right.")
        return int(bad)
    same = lambda p: unicodedata.normalize("NFC", str(p))
    hits, unread, read_as_stamps, made = 0, [], set(), []
    for side in sidecars(Path(a.folder)):
        try:
            found = blocks(json.loads(side.read_text(encoding="utf-8")))
            if found:
                read_as_stamps.add(side)
            for block in found:
                used = [*block.get("inputs", []), *([block["script"]] if block.get("script") else [])]
                made.append(({same((side.parent / i["path"]).resolve()) for i in used}, [side.parent / o["path"] for o in block["outputs"]]))
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            unread.append(str(side))
    # What was made from the file, then what was made from that, to the end of the chain.
    todo, seen = [(same(Path(a.file).resolve()), "")], {same(Path(a.file).resolve())}
    for target, through in todo:
        for used, outputs in made:
            for o in outputs if target in used else []:
                me = same(o.resolve())
                if me not in seen:
                    seen.add(me)
                    todo.append((me, o.name))
                    print(f"{o}" + (f"  (through {through})" if through else ""))
                    hits += 1
    if unread:
        print(f"stamp files that could not be read and were left out: {len(unread)} ({', '.join(unread[:5])})", file=sys.stderr)
    if not hits:
        print(f"no stamped result under {a.folder} names {a.file} as input or script. A result that read it without declaring it would not be found.", file=sys.stderr)
    named_in = [m for m in mentions(Path(a.file).name, Path(a.folder)) if m[0] not in read_as_stamps]
    if named_in:
        print(f"\nits name also stands in {len(named_in)} text files (first place in each; open them, a name does not show that the file was read):")
        for p, n, line in named_in[:40]:
            print(f"  {p}:{n}  {masked(line)}")
        if len(named_in) > 40:
            print(f"  ... {len(named_in) - 40} more")
    return 0 if hits else 1


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError) as e:
        raise SystemExit(str(e))
