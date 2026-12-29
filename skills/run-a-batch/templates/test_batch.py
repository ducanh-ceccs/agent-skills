#!/usr/bin/env python3
"""Checks of batch.sh: a job that fails, one that hangs, one that is killed, and a launcher that is killed while three jobs run. Run: python3 test_batch.py"""
import os
import re
import shutil
import signal
import subprocess
import tempfile
import time
from pathlib import Path

if not all(map(shutil.which, ("bash", "flock", "timeout", "xargs", "setsid"))):
    raise SystemExit(print("batch.sh: skipped, flock, timeout, setsid or GNU xargs is missing") or 0)

SIM = '''import os, sys, time
name, out = sys.argv[1], sys.argv[3]
open("ran.txt", "a").write(f"{name} {os.getpid()} {time.time()}\\n")
if name == "j3" and not os.path.exists("repaired"): sys.exit("cannot read the input")
with open(out, "w") as f:
    for i in range(10):
        print(i, file=f, flush=True)
        time.sleep(0.05 if os.path.exists("repaired") else 12 if name == "j4" else 0.5 if name == "j7" else 0.3)
open("ended.txt", "a").write(f"{name} {os.getpid()} {time.time()}\\n")
'''

with tempfile.TemporaryDirectory() as tmp:
    d = Path(tmp)
    text = Path(__file__).with_name("batch.sh").read_text().replace("AT_ONCE=4 ", "AT_ONCE=3 ").replace("LIMIT=40m", "LIMIT=8s ")
    (d / "batch.sh").write_text(text)
    (d / "sim.py").write_text(SIM)
    (d / "jobs.txt").write_text("".join(f"j{i}\n" for i in range(1, 9)))

    def sh(*what):
        return subprocess.run(["bash", "batch.sh", *what], cwd=d, capture_output=True, text=True).stdout

    def living():
        return [l.split()[2] for l in sh("status").splitlines() if " running " in l]

    def until(done, seconds=60):
        end = time.time() + seconds
        while not done() and time.time() < end:
            time.sleep(0.1)
        assert done(), sh("status")

    sh("try")
    assert "1 done" in sh("status") and "7 waiting" in sh("status"), sh("status")
    sh("start")
    until(lambda: len(living()) == 3)
    os.kill(int((d / "launcher.pid").read_text()), signal.SIGKILL)                   # the launcher dies, its jobs go on
    assert len(living()) >= 2, sh("status")
    sh("start")                                                                     # and a second one starts beside them
    sh("places", "4")
    until(lambda: "j7 " in (d / "ran.txt").read_text())
    pid = [l.split()[1] for l in (d / "ran.txt").read_text().splitlines() if l.startswith("j7 ")][-1]
    os.kill(int(pid), signal.SIGKILL)                                               # one job is killed
    until(lambda: not living() and "waiting" not in sh("status"))
    out = sh("status")
    assert "5 done" in out and re.search(r"failed +j3 .*status 1 +cannot read the input", out) and re.search(r"failed +j4 .*status 124", out) and re.search(r"failed +j7 .*status 137", out), out
    (d / "repaired").touch()
    sh("stop")
    sh("start")
    until(lambda: "8 done" in sh("status"))
    assert all(len(f.read_text().split()) == 10 for f in (d / "out").glob("*.csv"))
    ended = {tuple(l.split()[:2]): float(l.split()[2]) for l in (d / "ended.txt").read_text().splitlines()}
    runs = [(n, float(t), ended.get((n, p), float(t))) for n, p, t in (l.split() for l in (d / "ran.txt").read_text().splitlines())]
    twice = [(a, b) for a in runs for b in runs if a is not b and a[0] == b[0] and a[1] <= b[1] < a[2]]
    most = max(sum(b[1] <= a[1] < b[2] for b in runs) for a in runs)
    assert most <= 4, (most, runs)                                                  # with the jobs that outlived their launcher
    assert not twice and len([r for r in runs if r[0] in ("j1", "j2", "j5", "j6", "j8")]) == 5, runs      # nothing beside itself, nothing done again

# What a result was made from. Each of these was once counted as done, or would be without a word.
JOB = """import json, os, sys
import helper
name, out = sys.argv[1], sys.argv[3]
json.load(open("settings.json"))
if os.path.exists("half-" + name):                       # writes something, then fails
    open(out, "w").write("HALF"); sys.exit("lost the connection")
if os.path.exists("nothing-" + name):                    # ends well and writes nothing
    sys.exit(0)
text = open(f"in/{name}.txt").read()
if os.path.exists("moving-" + name):                     # the input is replaced while it is being read
    open(f"in/{name}.txt", "w").write("Z")
open(out, "w").write(text)
"""
with tempfile.TemporaryDirectory() as tmp:
    d = Path(tmp)
    text = Path(__file__).with_name("batch.sh").read_text().replace("    echo sim.py\n", '    echo sim.py; echo "in/$1.txt"\n')
    assert "in/$1.txt" in text
    (d / "batch.sh").write_text(text)
    (d / "sim.py").write_text(JOB)
    (d / "helper.py").write_text("")
    (d / "settings.json").write_text("{}")
    (d / "in").mkdir()
    for j in "abcd":
        (d / "in" / f"{j}.txt").write_text(j)
    (d / "jobs.txt").write_text("a\nb\nc\nd\n")

    def sh(*what, status=0):
        r = subprocess.run(["bash", "batch.sh", *what], cwd=d, capture_output=True, text=True)
        assert status is None or r.returncode == status, (what, r)
        return r.stdout + r.stderr

    def line(j):
        return next((" ".join(l.split()[1:]) for l in sh("status").splitlines() if l.split()[1:3][-1:] == [j]), "done")

    def result(j):
        f = d / "out" / f"{j}.csv"
        return f.read_text() if f.exists() else None

    out = sh("try")
    if shutil.which("strace"):
        assert "does not name: " + str((d / "settings.json").resolve()) in out and "helper.py" in out and "in/a.txt" not in out, out
    (d / "in" / "a.txt").write_text("A")                 # another input under the same name
    assert line("a").startswith("old a changed since it was made: in/a.txt"), sh("status")
    sh("one", "a")
    assert result("a") == "A" and [f.read_text() for f in (d / "old").iterdir()] == ["a"] and line("a") == "done"
    os.utime(d / "in" / "a.txt")                         # touched and not changed: nothing to do again
    ran = (d / "logs" / "a.log").read_text().count("== start")
    sh("one", "a")
    assert (d / "logs" / "a.log").read_text().count("== start") == ran
    (d / "batch.sh").write_text(text.replace('--out "$2" ', '--out "$2" --fine '))      # another command
    assert line("a").startswith("old a") and "--fine" in line("a"), line("a")
    (d / "batch.sh").write_text(text)
    with open(d / "out" / "a.csv", "a") as f:            # a result altered or cut after it was finished
        f.write("x")
    assert line("a") == "old a changed since it was made: out/a.csv", line("a")

    (d / "half-b").touch()                               # fails and leaves half a file; the next run ends well without writing
    sh("one", "b", status=1)
    assert "lost the connection" in line("b") and result("b") is None
    (d / "half-b").unlink()
    (d / "nothing-b").touch()
    sh("one", "b", status=1)
    assert result("b") is None and "wrote nothing" in line("b"), line("b")
    (d / "moving-c").touch()
    sh("one", "c", status=1)
    assert result("c") is None and "changed while it ran" in line("c"), line("c")
    (d / "in" / "d.txt").unlink()
    sh("one", "d", status=1)
    assert "there is no in/d.txt" in line("d"), line("d")
    (d / "out" / "d.csv").write_text("from an earlier way of running")
    sh("one", "d", status=1)
    assert line("d").startswith("unknown d") and result("d").startswith("from"), line("d")
    (d / "moving-c").unlink()                            # one result that is much shorter than the others
    (d / "nothing-b").unlink()
    (d / "out" / "d.csv").unlink()
    for j, n in zip("abcd", (40, 9, 40, 40)):
        (d / "in" / f"{j}.txt").write_text(j * n)
        sh("one", j)
    assert re.search(r" 9 +b.csv +less than half", sh("status")) and sh("status").count("less than half") == 1, sh("status")
    for text, said in (("a\nb\na\n", "a"), ("a\nb c\n", "2:b c"), ("a\r\nb\r\n", "1:a"), ("a\nb", "no end of line"), ("", "empty")):
        (d / "jobs.txt").write_bytes(text.encode())
        assert said in sh("status", status=2), text
print("batch.sh: all checks passed")
