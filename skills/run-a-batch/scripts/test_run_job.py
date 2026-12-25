#!/usr/bin/env python3
"""Checks of run_job.py, of batch_status.py --records and --watch, and of templates/launch.sh, by breaking small batches:
a failing job, a hanging one, an empty result, a killed job, a killed wrapper, a killed launcher, a cut result, a paused job,
two starts at once. Starts at most four processes of a few seconds each, and ends only processes it started.
Run: python3 test_run_job.py (about 40 seconds)"""
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
JOB, STATUS, LAUNCH = HERE / "run_job.py", HERE / "batch_status.py", HERE.parent / "templates" / "launch.sh"
SIM = """import sys, time
name, wait, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]
print("working on", name, flush=True)
if name == "bad": raise SystemExit("no such input: bad.csv")
time.sleep(wait)
open(out, "w").write("" if name == "empty" else "t,v\\n" + "1,2\\n" * 50)
"""


def job(d, name, wait, *options, background=False):
    cmd = [sys.executable, str(JOB), "--id", name, "--result", "out/{id}.csv", "--log", "logs/{id}.log", "--records", "records", "--grace", "1",
           "--uses", "sim.py", *options, "--", sys.executable, "sim.py", "{id}", str(wait), "{out}"]
    if background:
        return subprocess.Popen(cmd, cwd=d, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    r = subprocess.run(cmd, cwd=d, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def status(d, *names, options=()):
    (d / "names.txt").write_text("\n".join(names) + "\n")
    r = subprocess.run([sys.executable, str(STATUS), "--jobs", "names.txt", "--results", "out/{id}.csv", "--logs", "logs/{id}.log", "--records", "records", *options],
                       cwd=d, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def record(d, name):
    return json.loads((d / "records" / f"{name}.json").read_text())


def until(what, seconds=15):
    t = time.time()
    while time.time() - t < seconds:
        if what():
            return
        time.sleep(0.05)
    raise AssertionError("waited too long")


def single_jobs(d: Path) -> None:
    (d / "sim.py").write_text(SIM)
    # A good job: result in place, nothing left in the temporary folder, and a second start does nothing.
    code, out = job(d, "good", 0.1)
    r = record(d, "good")
    assert code == 0 and r["state"] == "done" and r["exit"] == 0 and r["bytes"] == 204 and r["peak_mb"] > 1 and (d / "out/good.csv").exists(), (out, r)
    assert not (d / "out/.part/good.csv").exists() and len(r["uses"]["sim.py"]) == 12
    assert "done already" in job(d, "good", 0.1)[1]
    # A failure, an empty result, a job that hangs, a program that cannot start: each says what it was, and no result appears.
    assert job(d, "bad", 0)[0] == 1 and record(d, "bad")["state"] == "failed"
    code, out = job(d, "empty", 0)
    assert code == 1 and "0 bytes" in out and not (d / "out/empty.csv").exists(), out
    t = time.time()
    code, out = job(d, "hang", 60, "--limit", "1s")
    assert code == 124 and record(d, "hang")["state"] == "timeout" and time.time() - t < 5, out
    r = subprocess.run([sys.executable, str(JOB), "--id", "x", "--result", "out/x", "--records", "records", "--", "no-such-program", "{out}"], cwd=d, capture_output=True, text=True)
    assert r.returncode == 127 and "cannot start" in r.stdout, r
    r = subprocess.run([sys.executable, str(JOB), "--id", "x", "--result", "out/x", "--records", "records", "--", "true"], cwd=d, capture_output=True, text=True)
    assert r.returncode == 2 and "{out}" in r.stderr, r
    code, out = status(d, "good", "bad", "empty", "hang", "later")
    assert code == 1 and "bad (exit 1)" in out and "hang (over its limit of 1 s)" in out and "empty (the result has 0 bytes" in out and "not started    1" in out, out

    # A cut result is seen, and running again repairs it and keeps the old file.
    (d / "out/good.csv").write_text("t,v\n")
    assert "good (4 bytes, had 204 when it was finished)" in status(d, "good")[1]
    assert "done, " in job(d, "good", 0.1)[1] and (d / "out/good.csv").stat().st_size == 204
    assert (d / "out/good.csv.old").exists() and "says done with 204" in record(d, "good")["why"]
    # Another version of the code: said by name.
    (d / "sim.py").write_text(SIM + "# changed\n")
    job(d, "good2", 0.1)
    assert "did not all read the same sim.py" in status(d, "good", "good2")[1]
    # A result nobody recorded is not touched; an old record of another machine is not overruled.
    (d / "out/found.csv").write_text("by hand")
    assert "no record says who made it" in job(d, "found", 0)[1] and (d / "out/found.csv").read_text() == "by hand"
    (d / "records/far.json").write_text(json.dumps({"state": "running", "host": "another-machine", "started": "2026-01-01 10:00:00"}))
    assert "another-machine started it" in job(d, "far", 0)[1] and "on another-machine" in status(d, "far")[1]
    assert "done" in job(d, "far", 0, "--take-over")[1]


def killed(d: Path) -> None:
    (d / "sim.py").write_text(SIM)
    # The job itself is killed.
    p = job(d, "a", 30, background=True)
    until(lambda: (d / "records/a.json").exists() and record(d, "a")["pid"])
    assert "left alone, it is running" in job(d, "a", 0)[1]                      # a second start while it lives
    os.kill(record(d, "a")["pid"], signal.SIGSTOP)
    until(lambda: "a (paused, process" in status(d, "a")[1])
    os.kill(record(d, "a")["pid"], signal.SIGKILL)
    assert "ended by SIGKILL" in p.communicate()[0] and p.returncode == 1 and record(d, "a")["signal"] == "SIGKILL"
    assert "a (ended by SIGKILL)" in status(d, "a")[1]
    # The wrapper is killed and the job goes on alone: it counts as alive and is not started twice, and afterwards as died.
    p = job(d, "b", 3, background=True)
    until(lambda: (d / "records/b.json").exists() and record(d, "b")["pid"])
    p.kill()
    p.wait()
    assert "running        1   b" in status(d, "b")[1] and "left alone, it is running" in job(d, "b", 0)[1]
    until(lambda: "b (died without an end" in status(d, "b")[1])
    code, out = job(d, "b", 0.1)
    assert code == 0 and "died without an end" in record(d, "b")["why"] and (d / "out/.part/b.csv.old").exists(), out
    # The wrapper is asked to end: it ends the job too, and says so.
    p = job(d, "c", 30, background=True)
    until(lambda: (d / "records/c.json").exists() and record(d, "c")["pid"])
    p.terminate()
    assert "stopped" in p.communicate()[0] and p.returncode == 143 and "c (stopped from outside)" in status(d, "c")[1]


def places(d: Path) -> None:
    """Never more than two at once, although three starters know nothing of each other and one job has lost its wrapper."""
    (d / "sim.py").write_text(SIM)
    a = job(d, "a", 60, "--places", "2", background=True)
    until(lambda: (d / "records/a.json").exists() and record(d, "a")["pid"])
    a.kill()
    a.wait()                                                                       # the job goes on and keeps its place
    b = job(d, "b", 1.5, "--places", "2", background=True)
    until(lambda: (d / "records/b.json").exists() and record(d, "b")["pid"])
    c = job(d, "c", 0.1, "--places", "2", background=True)
    time.sleep(0.8)
    assert not (d / "records/c.json").exists()                                     # waits: a and b hold the two places
    b.communicate()
    assert "done" in c.communicate()[0] and record(d, "c")["started"] >= record(d, "b")["ended"]
    # Another number in PLACES counts at once, and a stop ends the waiting.
    (d / "records/PLACES").write_text("1")
    x = job(d, "x", 0.1, "--places", "2", background=True)
    time.sleep(0.8)
    assert not (d / "records/x.json").exists()
    (d / "records/STOP").touch()
    assert "asked to stop while it waited" in x.communicate()[0] and x.returncode == 0
    os.kill(record(d, "a")["pid"], signal.SIGKILL)


def whole_batch(d: Path) -> None:
    (d / "sim.py").write_text(SIM)
    names = [f"n{k:02d}" for k in range(1, 19)] + ["bad"]
    (d / "jobs.txt").write_text("# eighteen and a bad one\n" + "\n".join(names) + "\n")
    text = LAUNCH.read_text()
    for old, new in (("SKILL=/path/to/run-a-batch/scripts", f"SKILL={HERE}"), ("AT_ONCE=4", "AT_ONCE=3"), ("LOOK=5", "LOOK=0.01"),
                     ("    python3 sim.py {id} --out {out}\n", f"    {sys.executable} sim.py {{id}} 1.5 {{out}}\n")):
        assert old in text, old
        text = text.replace(old, new)
    (d / "launch.sh").write_text(text)
    (d / "launch.sh").chmod(0o755)

    def launch(*args):
        r = subprocess.run(["./launch.sh", *args], cwd=d, capture_output=True, text=True, timeout=60)
        return r.stdout + r.stderr
    count = lambda s: sum(1 for n in names if (d / "records" / f"{n}.json").exists() and record(d, n)["state"] == s)
    try:
        assert "n01: done" in launch("try")
        out = launch("start")
        assert "a launcher of this batch is alive already" in launch("start"), out
        # The launcher is killed. What runs finishes, nothing new starts, and the watch says so without being asked.
        xargs = [int(p) for p in subprocess.run(["pgrep", "-f", "xargs -P 3 -I@ bash"], capture_output=True, text=True).stdout.split()
                 if os.path.realpath(f"/proc/{p}/cwd") == str(d)]
        assert xargs, out
        for x in xargs:
            os.kill(x, signal.SIGKILL)
        until(lambda: "STOPPED: nothing runs although jobs are left" in (d / "watch.log").read_text())
        done = count("done")
        assert 0 < done < 18 and count("running") == 0 and "never started" in (d / "watch.log").read_text()
        # Started again: the finished ones are left alone, the bad one is tried again, all others run.
        (d / "out/n02.csv").write_text("cut")
        began = {n: record(d, n)["started"] for n in ("n01", "n02")}
        launch("start")
        assert "4 at once from now on, before it was 3" in launch("places", "4")
        until(lambda: count("running") == 4)
        until(lambda: "ENDED. 18 of 19 done, 1 not sound: bad" in (d / "watch.log").read_text(), 30)
        assert record(d, "n01")["started"] == began["n01"] and record(d, "n02")["started"] != began["n02"]
        log = (d / "watch.log").read_text()
        assert "FAILED bad (exit 1): no such input: bad.csv" in log and log.count("FAILED bad") <= 2, log
        out = launch("status")
        assert "watch: ended at" in out and "bad: no such input: bad.csv" in out, out
        # A stop keeps a new start of the list from handing out anything.
        shutil.rmtree(d / "out")
        launch("stop")
        assert "asks to stop" in job(d, "n03", 0)[1] and "STOP is there" in launch("status")
    finally:
        (d / "records").mkdir(exist_ok=True)
        (d / "records/STOP").touch()
    # A watch that died is noticed.
    (d / "watch.alive").write_text("2026-01-01 10:00:00 look 3, every 5 min: 1 done")
    assert "it is dead, start it again" in launch("status")


if __name__ == "__main__":
    for part in (single_jobs, killed, places, whole_batch):
        with tempfile.TemporaryDirectory() as tmp:
            part(Path(tmp).resolve())
    print("run_job.py, batch_status.py --records, launch.sh: all checks passed")
