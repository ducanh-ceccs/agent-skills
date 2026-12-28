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
        time.sleep(9 if name == "j4" and not os.path.exists("repaired") else 0.1)
open("ended.txt", "a").write(f"{name} {os.getpid()} {time.time()}\\n")
'''

with tempfile.TemporaryDirectory() as tmp:
    d = Path(tmp)
    text = Path(__file__).with_name("batch.sh").read_text().replace("AT_ONCE=4 ", "AT_ONCE=3 ").replace("LIMIT=40m", "LIMIT=3s ")
    (d / "batch.sh").write_text(text)
    (d / "sim.py").write_text(SIM)
    (d / "jobs.txt").write_text("".join(f"j{i}\n" for i in range(1, 9)))

    def sh(*what):
        return subprocess.run(["bash", "batch.sh", *what], cwd=d, capture_output=True, text=True).stdout

    def living():
        return [l.split()[2] for l in sh("status").splitlines() if " running " in l]

    def until(done, seconds=25):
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
    until(lambda: "j7" in living())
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
print("batch.sh: all checks passed")
