#!/usr/bin/env python3
"""Is what is installed here what we checked? Holds the skills and programs of others on this machine against companions.json.

    python3 tools/what_is_installed.py            reads files on this machine only
    python3 tools/what_is_installed.py --online   also asks GitHub whether the publisher has moved on (needs `gh`)

companions.json holds the version we read or ran. `npx skills@... update`, `pip install -U` and a plugin update bring the newest one, which
nobody here has checked. For a skill the two are compared by the git tree of its folder, which the installer `skills` writes down
(~/.agents/.skill-lock.json); the folder itself is then held against that, since it may have been changed or taken away since. For a program by its version number. It changes nothing. Status 1 when something differs from what was checked.
"""
from __future__ import annotations

import hashlib
import importlib.metadata
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def said(*cmd: str) -> str:
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=30, stdin=subprocess.DEVNULL)
        return r.stdout + r.stderr
    except (OSError, subprocess.TimeoutExpired):
        return ""


def trees(repo: str, ref: str, path: str) -> dict[str, str]:
    """The git tree of each folder below `path` at a commit; '' is the folder itself."""
    try:
        t = json.loads(said("gh", "api", f"repos/{repo}/git/trees/{ref}" + (f":{path}" if path else "")))
        return {"": t["sha"], **{e["path"]: e["sha"] for e in t["tree"] if e["type"] == "tree"}}
    except (ValueError, KeyError):
        return {}


def tree_of(d: Path) -> str:
    """The git tree of a folder as it lies there, reckoned without git."""
    def sha(kind: str, body: bytes) -> bytes:
        return hashlib.sha1(f"{kind} {len(body)}\0".encode() + body).digest()
    rows = []
    for f in d.iterdir():
        if f.is_symlink():
            rows.append((f.name, "120000", sha("blob", os.readlink(f).encode())))
        elif f.is_dir():
            if f.name not in (".git", "__pycache__") and (inner := tree_of(f)):
                rows.append((f.name + "/", "40000", bytes.fromhex(inner)))
        else:
            rows.append((f.name, "100755" if os.access(f, os.X_OK) else "100644", sha("blob", f.read_bytes())))
    return sha("tree", b"".join(f"{mode} {name.rstrip('/')}\0".encode() + h for name, mode, h in sorted(rows, key=lambda r: r[0].encode()))).hex() if rows else ""


def as_installed(name: str, mine: dict) -> str:
    """Nothing when the folder is what the installer wrote down."""
    folder = Path.home() / ".agents" / "skills" / name
    if not folder.is_dir():
        return "GONE, only on the list"
    # a skill that is a whole repository is installed without its .git, tests and the like, so its tree says nothing
    return "CHANGED here since" if "/" in mine.get("skillPath", "/") and tree_of(folder) != mine.get("skillFolderHash") else ""


def version_here(p: dict) -> str:
    """The version of a program on this machine, '' when it is not there, '?' when it does not say."""
    if p.get("module"):
        try:
            return importlib.metadata.version(p.get("package", p["name"]))
        except importlib.metadata.PackageNotFoundError:
            pass
    if p.get("command") and shutil.which(p["command"]):
        m = re.search(r"\d+(?:\.\d+)+|\d{6,}", said(p["command"], "--version"))
        return m[0] if m else "?"
    return ""


def main() -> int:
    d = json.loads((REPO / "companions.json").read_text(encoding="utf-8"))
    lock = Path.home() / ".agents" / ".skill-lock.json"
    here = json.loads(lock.read_text(encoding="utf-8")).get("skills", {}) if lock.exists() else {}
    other, online = 0, "--online" in sys.argv[1:]
    print(f"{'skill':28}{'here':34}{'at the publisher' if online else ''}")
    for s in d["skills"]:
        now = trees(s["from"], "HEAD", s["path"]) if online else {}
        for name in s["take"]:
            checked, mine = s["trees"].get(name, ""), here.get(name, {})
            state = "not installed by `skills`" if not mine else "from another source" if mine.get("source", "").lower() != s["from"].lower() else \
                "ANOTHER VERSION than checked" if mine.get("skillFolderHash") != checked else as_installed(name, mine) or "as checked"
            other += state not in ("as checked", "not installed by `skills`")
            new = now.get(name if s["path"] else "")
            print(f"{name:28}{state:34}" + ("" if not online else "not reachable" if not new else "as checked" if new == checked else "has moved on"))
    print(f"\n{'program':28}{'checked':12}here")
    for p in d["programs"]:
        v = version_here(p)
        differs = v not in ("", "?") and p.get("version") and v != p["version"]
        other += bool(differs)
        print(f"{p['name']:28}{p.get('version', ''):12}{v or 'not installed' + (', fetched when it is called' if re.search('uvx |npx |uv run', p.get('get', '')) else '')}{'   ANOTHER VERSION' if differs else ''}")
    print(f"\n{other} differ from what was checked." + (" That is no fault. Read what changed before you rely on them, then put the new version into companions.json." if other else ""))
    return int(other > 0)


if __name__ == "__main__":
    raise SystemExit(main())
