#!/usr/bin/env python3
"""Record what a result file was made from, and check later whether that still holds.

    stamp.py write fig.png fig.csv --input runs/a.csv --script plot.py --note "years before 2015 left out by hand"
    stamp.py check fig.png          # or a folder
    stamp.py uses runs/a.csv --in . # which stamped results were made from this file

From Python, at the end of the script that makes the result:

    from stamp import stamp
    stamp(["fig.png", "fig.csv"], inputs=["runs/a.csv"], note="years before 2015 left out by hand")

The record goes to <name>.provenance.json beside the result, under the key "stamp". Results that share
that name (run.csv and run.png) share the file: the newest stamp is under "stamp", and the stamps of the
other results stay under "earlier", each with its own inputs. Other keys in an existing file are kept.

`check` ends with status 1 only when something changed or is gone since the stamp was written. What the
stamp could not vouch for from the start (no script recorded, code not committed, a large file compared by
size and date) is printed as a note and leaves the status at 0, so the status can serve as a gate. Only the standard library is used. No user or machine name is stored, and values
of arguments called key, token, secret or password are masked in the recorded command.

A stamp says which files were declared and what they contained. It cannot know about a file that was
read and not declared, and it does not show that the result is right.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from datetime import datetime
from importlib import metadata
from pathlib import Path

SUFFIX = ".provenance.json"
HAND = ("note", "why", "replaces", "not_for")
SECRET = re.compile(r"(?i)(--?[\w-]*(?:key|token|secret|password|passwd)[\w-]*[= ])(\S+)")


def sidecar(path: Path) -> Path:
    return path.with_name(path.stem + SUFFIX)


def fingerprint(path: Path, limit: float) -> dict:
    """Checksum of a file. Above the limit, size and modification time only, and say so."""
    st = path.stat()
    if limit and st.st_size > limit:
        return {"size": st.st_size, "mtime": int(st.st_mtime), "sha256": None}
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return {"size": st.st_size, "sha256": h.hexdigest()}


def git(where: Path, *args: str) -> str | None:
    try:
        r = subprocess.run(["git", "-C", str(where), *args], capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return r.stdout.rstrip("\n") if r.returncode == 0 else None


def code_state(script: Path) -> dict:
    """The commit the script belongs to, and whether the script on disk is what was committed."""
    top = git(script.parent, "rev-parse", "--show-toplevel")
    if not top:
        return {"commit": None, "reason": "script is not in a git repository"}
    rel = script.relative_to(top)
    commit = git(script.parent, "rev-parse", "HEAD")
    if git(Path(top), "ls-files", "--error-unmatch", str(rel)) is None:
        state = "not committed"
    elif git(Path(top), "status", "--porcelain", "--", str(rel)):
        state = "changed since the commit"
    else:
        state = "as committed"
    # Modules the script imports may be edited too, so list the other changed code files.
    changed = git(Path(top), "status", "--porcelain", "--untracked-files=no") or ""
    code = (".py", ".jl", ".r", ".R", ".m", ".sh", ".ipynb", ".do", ".sql")
    others = [line[3:] for line in changed.splitlines() if line.endswith(code) and line[3:] != str(rel)]
    return {"commit": commit, "script_state": state, "other_changed_code": others}


def packages() -> dict:
    """Versions of the installed packages that this process has actually imported."""
    owners = metadata.packages_distributions() if hasattr(metadata, "packages_distributions") else {}
    names = {d for m in list(sys.modules) if "." not in m and m[0] != "_" for d in owners.get(m, [])}
    return {n: metadata.version(n) for n in sorted(names)}


def locate(path: str, base: Path) -> str:
    """Relative to the sidecar where possible, so that a folder can be moved as a whole."""
    p = Path(path).resolve()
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
        command = command or " ".join([Path(sys.executable).name, *sys.argv])
    missing = [str(p) for p in [*outputs, *inputs, *([script] if script else [])] if not Path(p).is_file()]
    if missing:
        raise FileNotFoundError("nothing written, these are not files: " + ", ".join(missing))

    groups: dict[Path, list[Path]] = {}
    for o in outputs:
        groups.setdefault(sidecar(Path(o).resolve()), []).append(Path(o).resolve())
    shared = {p: fingerprint(Path(p), limit) for p in map(str, inputs)}
    written = []
    for side, outs in groups.items():
        block = {"made_at": datetime.now().astimezone().isoformat(timespec="seconds"), "command": SECRET.sub(r"\1***", command) if command else None}
        if script:
            s = Path(script).resolve()
            block["script"] = {"path": locate(str(s), side.parent), **fingerprint(s, limit), **code_state(s)}
        block["inputs"] = [{"path": locate(p, side.parent), **fp} for p, fp in shared.items()]
        block["outputs"] = [{"path": o.name, **fingerprint(o, limit)} for o in outs]
        if not from_cli:  # the versions seen here belong to this process, so not to a script named by hand
            block["python"], block["packages"] = sys.version.split()[0], packages()
        block.update({k: v for k, v in hand.items() if v})
        record = json.loads(side.read_text()) if side.exists() else {}
        if not isinstance(record, dict):
            raise ValueError(f"{side} holds something else, left as it is")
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
        side.write_text(json.dumps(record, indent=1, ensure_ascii=False) + "\n")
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
    p = base / rec["path"]
    if not p.exists():
        return [f"{what} is gone: {rec['path']}"]
    if rec.get("sha256"):
        same = fingerprint(p, 0)["sha256"] == rec["sha256"]
        return [] if same else [f"{what} has changed: {rec['path']}"]
    st = p.stat()
    if (st.st_size, int(st.st_mtime)) != (rec["size"], rec.get("mtime")):
        return [f"{what} has another size or date: {rec['path']}"]
    return [f"{NOTE}{what} compared by size and date only: {rec['path']}"]


def check(side: Path) -> list[str]:
    """What no longer holds, and notes (marked as such) on what the stamp could not vouch for."""
    found = blocks(json.loads(side.read_text()))
    if not found:
        return ["no stamp in this file"]
    out = []
    for block in found:
        for o in block["outputs"]:
            out += compare(o, side.parent, "result")
        for i in block["inputs"]:
            out += compare(i, side.parent, "input")
        names = ", ".join(o["path"] for o in block["outputs"])
        if block.get("lost_inputs"):
            out.append(f"{NOTE}inputs of {names} were not kept by an older version of this script; stamp again")
            continue
        s = block.get("script")
        if not s:
            out.append(f"{NOTE}no script recorded for {names}")
        else:
            out += compare(s, side.parent, "script")
            if s.get("script_state") and s["script_state"] != "as committed":
                out.append(f"{NOTE}script was {s['script_state']} when {names} was made")
            if s.get("other_changed_code"):
                out.append(NOTE + "other code was changed and not committed: " + ", ".join(s["other_changed_code"][:5]))
    return list(dict.fromkeys(out))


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
    u = sub.add_parser("uses", help="which stamped results were made from this file?")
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
                said = check(side) if side.exists() else ["no stamp"]
                bad |= any(not s.startswith(NOTE) for s in said)
                print(f"{side}: " + ("; ".join(said) if said else "as recorded"))
        return int(bad)
    target = Path(a.file).resolve()
    for side in sidecars(Path(a.folder)):
        try:
            found = blocks(json.loads(side.read_text()))
        except json.JSONDecodeError:
            continue
        for block in found:
            used = [*block.get("inputs", []), *([block["script"]] if block.get("script") else [])]
            if any((side.parent / i["path"]).resolve() == target for i in used):
                print(side.parent / ", ".join(o["path"] for o in block["outputs"]))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (FileNotFoundError, ValueError) as e:
        raise SystemExit(str(e))
