#!/usr/bin/env python3
"""Is what is installed here what we checked? Holds the skills and programs of others on this machine against companions.json.

    python3 tools/what_is_installed.py            reads files on this machine only
    python3 tools/what_is_installed.py --online   also asks GitHub whether the publisher has moved on (needs `gh`)

companions.json holds the version we read or ran. `npx skills@... update`, `pip install -U` and a plugin update bring the newest one, which
nobody here has checked. For a skill the two are compared by the git tree of its folder, which the installer `skills` writes down
(~/.agents/.skill-lock.json); for a program by its version number. It changes nothing. Status 1 when something differs from what was checked.
"""
from __future__ import annotations

import importlib.metadata
import json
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
                "as checked" if mine.get("skillFolderHash") == checked else "ANOTHER VERSION than checked"
            other += state.startswith("ANOTHER")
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
