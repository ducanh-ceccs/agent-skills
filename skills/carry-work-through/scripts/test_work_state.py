#!/usr/bin/env python3
"""Checks for work_state.py on an invented job (school fair). Run: python3 test_work_state.py"""
import contextlib
import os
import re
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "work_state.py"
FILE = """# Work state: school fair

## Request
- In their words: stalls, plan and letter for the fair

## Holds for every part
- no surnames

## Parts

### 1 Stall list
- status: open
- inputs: forms.csv
- done when: every form is a row
- evidence: out/stalls.csv

### 2 Site plan
- status: open
- inputs: out/stalls.csv, map.txt
- done when: every stall has a place
- evidence: out/plan/*.txt

### 3 Letter
- status: waiting
- needs: 2
- note: the head must say which date

### 4 Thank-you cards
- status: open
- needs: 3
- done when: one for each stall
- evidence: out/cards.txt

## Set aside
- the old price list has a wrong total
"""
failed = 0


def ok(what, cond, detail=""):
    global failed
    if not cond:
        failed += 1
        print(f"FAILED: {what}\n{detail}")


with tempfile.TemporaryDirectory() as tmp:
    d = Path(tmp)
    f = d / "work_state.md"

    def run(*a):
        r = subprocess.run([sys.executable, str(SCRIPT), *map(str, a)], capture_output=True, text=True, cwd="/")
        return r.returncode, r.stdout + r.stderr

    c, o = run("new", f)
    ok("new writes the template", c == 0 and "## Parts" in f.read_text(), o)
    c, o = run("new", f)
    ok("new refuses to overwrite", c == 2 and "exists" in o, o)

    f.write_text(FILE)
    (d / "forms.csv").write_text("a\nb\n")
    (d / "map.txt").write_text("map")
    c, o = run("check", f)
    ok("an open part with its input is ready", c == 0 and re.search(r"Ready.*\n  1 Stall list \(3 other parts rest on it\)", o), o)
    ok("an input made by another part is a dependency", "2 Site plan: part 1 (open)" in o, o)
    ok("what waits is shown with its note", "3 Letter: the head must say which date" in o, o)
    ok("blocked behind a waiting part", "4 Thank-you cards: part 3 (waiting)" in o, o)

    c, o = run("done", f, 1, "--checked", "2 rows")
    ok("done refuses without evidence", c == 1 and "evidence missing" in o and "status: done" not in f.read_text(), o)
    (d / "out/plan").mkdir(parents=True)
    (d / "out/stalls.csv").write_text("")
    c, o = run("done", f, 1, "--checked", "2 rows")
    ok("an empty file is not evidence", c == 1, o)
    (d / "out/stalls.csv").write_text("a,1\nb,2\n")
    c, o = run("done", f, 1)
    ok("done wants to know what was looked at", c == 2 and "--checked" in o, o)
    c, o = run("done", f, 2, "--checked", "x")
    ok("done refuses on top of an open part", c == 1 and "rests on part 1" in o, o)
    c, o = run("done", f, 1, "--checked", "2 rows, as many as forms in check_forms.py")
    ok("done marks and names what is free now", c == 0 and "Now free: 2 Site plan" in o and "no surnames" in o and "check_forms.py" in f.read_text(), o)
    (d / "out/plan/a.txt").write_text("a")
    c, o = run("done", f, 2, "--checked", "both stalls placed")
    ok("second part done", c == 0, o)
    c, o = run("check", f)
    ok("all is well", c == 0 and "2 hold, 0 marked done but in doubt" in o, o)

    (d / "forms.csv").write_text("a\nb\nc\n")
    c, o = run("check", f)
    ok("a changed input is seen", c == 1 and "input changed since: forms.csv; last written: forms.csv" in o, o)
    ok("and what rests on it", re.search(r"2 Site plan\n\s+rests on part 1, which does not hold", o), o)
    c, o = run("done", f, 1, "--checked", "third form was a double, list is the same")
    c, o = run("check", f)
    ok("same result again: what rests on it holds", c == 0 and "2 hold" in o, o)

    (d / "out/plan/b.txt").write_text("b")
    c, o = run("check", f)
    ok("a file added to the evidence is seen", c == 1 and "(1 files then, 2 now)" in o, o)
    (d / "out/plan/b.txt").unlink()
    f.write_text(f.read_text().replace("- no surnames\n", "- no surnames\n- prices in whole euros\n"))
    c, o = run("check", f)
    ok("a wish added later reaches finished parts", c == 1 and o.count("not yet held against the wish: prices in whole euros") == 2, o)
    (d / "out/stalls.csv").unlink()
    c, o = run("check", f)
    ok("lost evidence is seen", c == 1 and "evidence missing or empty: out/stalls.csv" in o, o)

    c, o = run("resume", f)
    ok("resume shows request, wishes and side issue", all(x in o for x in ("stalls, plan and letter", "prices in whole euros", "wrong total")) and c == 1, o)

    f.write_text(FILE.replace("### 2 Site plan\n- status: open", "### 2 Site plan\n- status: done"))
    c, o = run("check", f)
    ok("done written by hand is not believed", c == 1 and "marked by hand" in o, o)
    f.write_text(FILE.replace("### 1 Stall list\n- status: open", "### 1 Stall list\n- status: doing, the evening session"))
    c, o = run("check", f)
    ok("a part in hand is shown with its file and who has it", c == 0 and "In hand" in o and "1 Stall list, the evening session (" in o and "whole when: every form is a row" in o, o)

    for name, text, word in (("unknown need", FILE.replace("needs: 2", "needs: 9"), "no such part"), ("circle", FILE.replace("### 1 Stall list\n", "### 1 Stall list\n- needs: 4\n"), "circle"),
                             ("bad status", FILE.replace("status: waiting", "status: nearly"), "none of"), ("no parts", "# x\n", "no part found")):
        f.write_text(text)
        c, o = run("check", f)
        ok(name, c == 2 and word in o, o)

    (d / "notes").mkdir()
    g = d / "notes/work_state.md"
    g.write_text(FILE)
    (d / "out/stalls.csv").write_text("a,1\n")
    c, o = run("done", g, 1, "--checked", "1 row")
    ok("a state file in a subfolder finds its files above", c == 0, o)
    c, o = run("check", g)
    ok("and says where the paths start", c == 0 and f"Paths start at {d.resolve()}" in o, o)

    f.write_text(FILE)
    before = sorted(p for p in d.rglob("*"))
    run("check", f), run("resume", f)
    ok("check and resume write nothing", before == sorted(p for p in d.rglob("*")) and f.read_text() == FILE)

with tempfile.TemporaryDirectory() as tmp:
    d = Path(tmp).resolve()
    f = d / "work_state.md"
    part = lambda i, evidence, more="": f"### {i} Part\n- status: open\n{more}- done when: ok\n- evidence: {evidence}\n\n"
    whole = lambda *parts: "# Work state: x\n\n## Request\n- y\n\n## Holds for every part\n\n## Parts\n\n" + "".join(parts) + "## Set aside\n- z\n"

    def run(*a):
        r = subprocess.run([sys.executable, str(SCRIPT), *map(str, a)], capture_output=True, text=True, cwd=d, timeout=30)
        return r.returncode, r.stdout + r.stderr

    for k in range(16):
        (d / f"e{k}").write_text(str(k))
    f.write_text(whole(*(part(k, f"e{k}") for k in range(16))))
    together = [subprocess.Popen([sys.executable, str(SCRIPT), "done", str(f), str(k), "--checked", f"look {k}"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT) for k in range(16)]
    for p in together:
        p.communicate()
    ok("sixteen sessions at once lose no mark", f.read_text().count("- status: done") == 16 and "- checked: look 7\n" in f.read_text(), f.read_text())
    ok("nothing is left beside the file", not [p for p in d.iterdir() if p.name.startswith(".")])

    sys.path.insert(0, str(SCRIPT.parent))
    sys.dont_write_bytecode = True
    import work_state as w
    for what, old, new, good in (("a line added while the evidence was read stays", "- z\n", "- z\n- a thought\n", True), ("a part rewritten meanwhile is not marked", "evidence: e1", "evidence: e2", False)):
        f.write_text(whole(part(1, "e1")))
        s = w.State(f)
        f.write_text(f.read_text().replace(old, new))
        try:
            with contextlib.redirect_stdout(None):
                w.done(s, "1", "x")
        except w.Fault:
            pass
        ok(what, new in f.read_text() and ("status: done" in f.read_text()) == good, f.read_text())

    f.write_text(whole(part(1, "e1 <!-- the first -->", "- inputs: e2,\n  e3\n  - e4\n"), "### 2\n- status: open\n"))
    c, o = run("done", f, 1, "--checked", "x")
    ok("a comment behind a value, a value over several lines, a part without a title", c == 0 and "2 parts" in run("check", f)[1], o)
    (d / "e4").write_text("other")
    ok("every line of a long value counts", "input changed since: e4" in run("check", f)[1], run("check", f)[1])
    f.write_text(f.read_text().replace("evidence: e1", "evidence: e1, e5"))
    ok("evidence named afterwards has not been looked at", "evidence added since the part was marked: e5" in run("check", f)[1])
    f.write_text(whole("### (a) no number\n- status: done\n"))
    ok("a heading that is no part is named", run("check", f)[0] == 2 and "line 10" in run("check", f)[1], run("check", f)[1])

    odd = d / "job [old]"
    (odd / "out").mkdir(parents=True)
    (odd / "out/a [2].csv").write_text("1")
    (odd / "out" / unicodedata.normalize("NFD", "caf\u00e9.csv")).write_text("1")
    (odd / "out/.hidden.csv").write_text("1")
    os.symlink("..", odd / "out/up")
    os.symlink("..", odd / "out/up2")
    g = odd / "work_state.md"
    names = ("out/a [2].csv", "out/caf\u00e9.csv", "out/**/*.csv", "**/a*.csv", str(d / "e*"), "../e1*", "out/**")
    g.write_bytes(("\ufeff" + whole(*(part(k, x) for k, x in enumerate(names)))).replace("\n", "\r\n").encode())
    for k, x in enumerate(names):
        c, o = run("done", g, k, "--checked", "x")
        ok(f"brackets, accents, links in a circle: {x}", c == 0, o)
    ok("each pattern finds what it should", re.findall(r"=(\d+):", g.read_text()) == ["1", "1", "2", "1", "16", "7", "2"], g.read_text())
    raw = g.read_bytes()
    ok("Windows line ends and the mark at the start stay", raw.startswith(b"\xef\xbb\xbf") and raw.count(b"\n") == raw.count(b"\r\n") and "x: 7 parts, 7 hold" in run("check", g)[1], run("check", g)[1])
    os.symlink("job [old]/work_state.md", d / "link.md")
    run("done", d / "link.md", 0, "--checked", "again")
    ok("a link to the state file stays a link", (d / "link.md").is_symlink() and "again" in g.read_text())
    f.write_bytes(b"## Parts\n### 1 caf\xe9\n")
    ok("a file in another encoding is named as such", run("check", f)[0] == 2 and "not UTF-8" in run("check", f)[1])
    ok("a folder that is not there", run("new", d / "no" / "x.md")[0] == 2 and "Traceback" not in run("new", d / "no" / "x.md")[1])

print("all checks passed" if not failed else f"{failed} failed")
raise SystemExit(bool(failed))
