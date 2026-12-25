#!/usr/bin/env python3
"""Tests for check_notes.py: every fault it is meant to catch is planted once, beside a case it must leave alone."""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check_notes as c  # noqa: E402

bad = 0


def ok(what, cond):
    global bad
    if not cond:
        bad += 1
    print(("ok      " if cond else "FAILED  ") + what)


def folder(files):
    d = Path(tempfile.mkdtemp())
    for name, text in files.items():
        (d / name).parent.mkdir(parents=True, exist_ok=True)
        (d / name).write_text(text, encoding="utf-8")
    return d


def found(d, check, **kw):
    return [f for f in c.run(str(d), only=[check], **kw)[0]]


# gone
d = folder({
    "index.md": "[a](notes/a.md) [b](notes/b.md) [web](https://example.org/x.md) `[c](c.md)`\n[f](lost/one.csv) [g](lost/two.csv)\n",
    "notes/a.md": "[back](index.md)\nSee `../index.md`, `index.md:99` and `index.md:1`.\n`src/run.py` and `data/<year>.csv` cannot be judged.\n",
    "archive/old.md": "[z](zzz.md)\n",
})
g = found(d, "gone")
text = " | ".join(f"{f['file']}:{f['line']} {f['text']} {f['note']}" for f in g)
ok("a link to a missing note", "index.md:1 notes/b.md" in text)
ok("a web link and a link inside code are left alone", "example.org" not in text and "c.md " not in text)
ok("one missing folder is one finding", sum("lost" in f["text"] for f in g) == 1 and "2 pointers" in text)
ok("a link written from the top folder does not work from below", "notes/a.md:1 index.md a click leads nowhere" in text)
ok("a line number beyond the end", "index.md:99" in text and "index.md:1 that" not in text)
ok("a path without a known start is counted, not judged", "src/run.py" not in text and c.run(str(d), only=["gone"])[1]["no_start"]["notes/a.md"] == 1)
ok("an archive is not checked", "archive/old.md" not in text)
b = folder({"src/deep/y.py": "1\n"})
d = folder({"n.md": "`src/deep/filter.py` is gone, `src/deep/y.py` is there, `src/deep/old.py` was removed in May\n"})
g = found(d, "gone", bases=[str(b)])
ok("--base finds a file outside the folder", all("y.py" not in f["text"] for f in g))
ok("a line that says so itself is no news", g == [])
d = folder({"n.md": "`src/deep/filter.py` holds the filter\n"})
ok("a missing file in a folder that is there", [f["text"] for f in found(d, "gone", bases=[str(b)])] == ["src/deep/filter.py"])

# heading
d = folder({"n.md": "# Top\nContents: Results (line 9), Methods (line 7)\n\n\n\n\n## Methods\n\n\n## Results\n"})
ok("a contents list with a wrong line", [f["text"] for f in found(d, "heading")] == ["Results"])

# date
body = "# N\nLast updated: 3 May 2021\n\nMeasured again on 2021-06-20.\n"
d = folder({"n.md": body, "m.md": body.replace("2021-06-20", "2021-05-01"), "k.md": "Updated 20/06/2021\nSeen 2021-06-20\n"})
ok("a stated date older than the content", [f["file"] for f in found(d, "date")] == ["n.md"])
env = dict(os.environ, GIT_AUTHOR_DATE="2021-07-01T12:00:00", GIT_COMMITTER_DATE="2021-07-01T12:00:00")
git = ["git", "-C", str(d), "-c", "user.name=t", "-c", "user.email=t@example.org"]
if subprocess.run(["git", "--version"], capture_output=True).returncode == 0:
    for cmd in (["init", "-q"], ["add", "."], ["commit", "-qm", "x"]):
        subprocess.run(git + cmd, env=env, check=True, capture_output=True)
    ok("under git the date of the commit counts", sorted(f["file"] for f in found(d, "date")) == ["k.md", "m.md", "n.md"])

# retired
d = folder({
    "plan.md": "# Plan\n\n**Superseded by status.md.**\n",
    "status.md": "---\nname: x\n---\nArchive material is kept in the cellar.\n",
    "a.md": "The numbers are in [plan](plan.md).\n",
    "b.md": "The former plan is in [plan](plan.md).\n",
    "c.md": "See [status](status.md).\n",
})
ok("a replaced note that is still pointed to", [(f["file"], f["text"]) for f in found(d, "retired")] == [("a.md", "-> plan.md")])
d = folder({"x.md": "Rendu obsolète en mai\n", "y.md": "[x](x.md)\n"})
ok("further words for a replaced note", len(found(d, "retired", words=c.RETIRED + "|rendu obsol")) == 1 and not found(d, "retired"))

# twins
p = ("The boiler is checked every second Thursday by the caretaker, who writes the pressure into the green book and rings "
     "the company when it falls below one bar, because twice in a row it had been left until the school was cold.")
d = folder({"a.md": p + "\n", "b.md": "Note. " + p.replace("green", "blue") + "\n", "c.md": "The caretaker checks the boiler. " * 6 + "\n",
            "archive/a.md": p + "\n"})
t = found(d, "twins")
ok("one passage in two notes", len(t) == 1 and t[0]["file"] == "a.md" and "b.md:1" in t[0]["note"])

# clash
table = "| Item | Value |\n|---|---|\n| Target room temperature | {} |\n| Opened first | {} |\n"
d = folder({"a.md": table.format("18.2 °C", "2019-01-01"), "b.md": table.format("21 °C", "2020-01-01")})
ok("the same row with another number, dates left out", [f["text"][:23] for f in found(d, "clash")] == ["target room temperature"])
d = folder({"a.md": table.format("18.2 °C", "x"), "b.md": table.format("18 °C", "x")})
ok("a rounded number is no clash", not found(d, "clash"))

# orphan
d = folder({"README.md": "[a](a.md), and the choice of floor in ADR 7\n", "a.md": "x\n", "0007-floor.md": "x\n", "lost.md": "# Paint\n"})
ok("a note nothing leads to", [f["file"] for f in found(d, "orphan")] == ["lost.md"])

# the bundled example, and the command line
ex = HERE.parent / "assets" / "textile-store"
if ex.is_dir():
    kinds = {f["check"] for f in c.run(str(ex / "before"))[0]}
    ok("the example before: every kind of finding", kinds == set(c.CHECKS))
    ok("the example after: nothing", c.run(str(ex / "after"))[0] == [])
me = [sys.executable, str(HERE / "check_notes.py")]
ok("status 1 when something is found", subprocess.run(me + [str(d)], capture_output=True).returncode == 1)
ok("status 2 for a folder that is not there", subprocess.run(me + ["/no/such/folder"], capture_output=True).returncode == 2)
ok("status 2 for a folder without notes", subprocess.run(me + [str(b)], capture_output=True).returncode == 2)
before = sorted((x, x.stat().st_mtime_ns) for x in d.rglob("*"))
subprocess.run(me + [str(d), "--json"], capture_output=True)
ok("nothing is written", before == sorted((x, x.stat().st_mtime_ns) for x in d.rglob("*")))

print("all checks passed" if not bad else f"{bad} checks failed")
sys.exit(bool(bad))
