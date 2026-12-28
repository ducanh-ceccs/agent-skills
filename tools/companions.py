#!/usr/bin/env python3
"""The skills and programs of others that ours call: which are here, and which have moved since they were looked at.

    python3 tools/companions.py              what is installed on this machine, and how to get the rest
    python3 tools/companions.py --moved      has the publisher changed a part since the commit named in companions.json? (asks GitHub)
    python3 tools/companions.py get NAME     fetch a program that has no installer, at the pinned commit, into ~/.local/share/research-companions

companions.json is the list. Nothing in this repository needs a companion: where one is missing, the skill says what then
remains undone. "get" is the only command that writes, and only into the folder named above.

What it cannot tell: whether a companion is good, or still does what we call it for. After --moved names one, read the change
and run the call again before the pin is moved. Status 0, or 1 when --moved found something, 2 when it could not run.
"""
import argparse
import importlib.metadata
import json
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
HOME = Path.home()
SHELF = HOME / ".local/share/research-companions"
PLACES = [HOME / ".claude/skills", HOME / ".agents/skills", HOME / ".codex/skills", HOME / ".claude/plugins/cache", HOME / ".codex/plugins/cache"]


def load() -> dict:
    return json.loads((REPO / "companions.json").read_text(encoding="utf-8"))


def skill_places(name: str) -> list[str]:
    found = []
    for p in PLACES:
        if "cache" in p.name:
            hits = {str(h.parent) for h in p.glob(f"*/*/*/**/{name}/SKILL.md")} if p.is_dir() else set()
            found += [f"{p.parent.parent.name} plugin"] if hits else []
        elif (p / name / "SKILL.md").exists():
            found.append(str(p).replace(str(HOME), "~"))
    return found


def program_place(c: dict) -> str:
    if c.get("module"):
        try:
            return "version " + importlib.metadata.version(c["name"])
        except importlib.metadata.PackageNotFoundError:
            return ""
    if c.get("command"):
        return shutil.which(c["command"]) or ""
    f = SHELF / c["name"] / c["folder"] / c["file"]
    return str(f) if f.exists() else ""


def status(d: dict) -> int:
    for s in d["skills"]:
        print(f"\n{s['from']} ({s['licence']})" + (f", as a plugin: {s['plugin']}" if s["plugin"] else ""))
        for name, users in s["take"].items():
            at = skill_places(name)
            print(f"  {'here   ' if at else 'missing'} {name:26} for {', '.join(users)}" + (f"   [{'; '.join(at)}]" if at else ""))
        print(f"          mind: {s['mind']}")
    print(f"\nprograms (Python packages are looked for in {sys.executable})")
    for c in d["programs"]:
        at = program_place(c)
        print(f"  {'here   ' if at else 'missing'} {c['name']:26} for {', '.join(c['for'])}: {c['why']}" + (f"   [{at}]" if at else f"\n          {c.get('get') or 'python3 tools/companions.py get ' + c['name']}"))
    return 0


def ask(url: str):
    req = urllib.request.Request("https://api.github.com/" + url, headers={"User-Agent": "companions-check", "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def moved(d: dict) -> int:
    news = failed = 0
    parts = [(s["from"], s["commit"], f"{s['path']}/{n}".strip("/") if s["path"] else "", n) for s in d["skills"] for n in s["take"]]
    parts += [(c["clone"].split("github.com/")[1], c["commit"], c["folder"], c["name"]) for c in d["programs"] if c.get("clone")]
    for repo, commit, path, name in parts:
        try:
            pinned = ask(f"repos/{repo}/commits/{commit}")["commit"]["committer"]["date"]
            later = [x for x in ask(f"repos/{repo}/commits?since={pinned}&per_page=50" + (f"&path={path}" if path else "")) if x["sha"] != commit]
        except (OSError, ValueError, KeyError) as e:          # HTTPError is an OSError: no such commit, or the hourly limit
            print(f"  ?       {name:26} {repo}: {e}")
            failed += 1
            continue
        if later:
            news += 1
            print(f"  moved   {name:26} {len(later)} commits since {pinned[:10]}, the last: {later[0]['commit']['message'].splitlines()[0][:80]}\n"
                  f"          https://github.com/{repo}/compare/{commit[:12]}...HEAD")
        else:
            print(f"  as was  {name}")
    return 2 if failed == len(parts) else int(bool(news))


def get(d: dict, name: str) -> int:
    c = next((c for c in d["programs"] if c["name"] == name), None)
    if not c or not c.get("clone"):
        print(f"{name}: " + (f"install it with: {c['get']}" if c else "not in companions.json"), file=sys.stderr)
        return 2
    to = SHELF / name
    if to.exists():
        print(f"{to} exists; remove it first to fetch it again", file=sys.stderr)
        return 2
    git = lambda *a: subprocess.run(["git", *a], check=True, stdout=subprocess.DEVNULL)
    try:
        git("clone", "--quiet", "--filter=blob:none", "--no-checkout", c["clone"], str(to))
        git("-C", str(to), "sparse-checkout", "set", c["folder"])
        git("-C", str(to), "checkout", "--quiet", c["commit"])
    except (OSError, subprocess.CalledProcessError) as e:
        shutil.rmtree(to, ignore_errors=True)
        print(f"not fetched: {e}", file=sys.stderr)
        return 2
    print(to / c["folder"] / c["file"])
    return 0


def problems(d: dict) -> list[str]:
    """What check_repo.py asks: do companions.json, the skills and the marketplace file say the same?"""
    out = []
    ours = {p.parent.name for p in (REPO / "skills").glob("*/SKILL.md")}
    text = {n: "\n".join(f.read_text(encoding="utf-8") for f in [REPO / "skills" / n / "SKILL.md", *(REPO / "skills" / n / "references").glob("*.md")]) for n in ours}
    calls = {**{n: u for s in d["skills"] for n, u in s["take"].items()}, **{c["name"]: c["for"] for c in d["programs"]}}
    for name, users in calls.items():
        for u in users:
            if u not in ours:
                out.append(f"companions.json: {name} is for {u}, which is no skill here")
            elif not re.search(rf"(?<![\w-]){re.escape(name)}(?![\w-])", text[u]):
                out.append(f"companions.json says that {u} calls {name}, and neither its SKILL.md nor its references name it")
    for n in ours:
        for said in re.findall(r"\bskills? `([a-z0-9-]+)`", text[n]):
            if said not in ours and said not in calls:
                out.append(f"{n} names the skill {said}, which is not in companions.json")
    shop = {p["name"]: p for p in json.loads((REPO / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))["plugins"]}
    for s in d["skills"]:
        if s["plugin"].startswith("companions-"):
            p = shop.get(s["plugin"])
            if not p or p["source"].get("sha") != s["commit"] or sorted(p["skills"]) != sorted(f"./{n}" for n in s["take"]):
                out.append(f"marketplace.json and companions.json differ on {s['plugin']}")
    return out


def main() -> int:
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--moved", action="store_true", help="ask GitHub what has changed since the pinned commits")
    a.add_argument("do", nargs="*", metavar="get NAME")
    a = a.parse_args()
    d = load()
    if a.do and (a.do[0] != "get" or len(a.do) != 2):
        print("the only command is: get NAME", file=sys.stderr)
        return 2
    return get(d, a.do[1]) if a.do else moved(d) if a.moved else status(d)


if __name__ == "__main__":
    sys.exit(main())
