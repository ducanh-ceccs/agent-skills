#!/usr/bin/env python3
"""Checks of run_job.py, of batch_status.py --records and --watch, and of templates/launch.sh, by breaking small batches:
a failing job, a hanging one, an empty result, a killed job, a killed wrapper, a killed launcher, a cut result, a paused job,
many starts at once, a closed terminal, a clock that jumps, a list written on Windows, a stop that is taken back. Starts at most
four jobs of a few seconds at once, and ends only processes it started. Run: python3 test_run_job.py (about a minute)"""
import argparse
import fcntl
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
    until(lambda: "running        0" in status(d, "b")[1] or "running" not in status(d, "b")[1])
    assert "died" not in status(d, "b")[1], status(d, "b")[1]
    code, out = job(d, "b", 0.1)
    assert code == 0 and record(d, "b")["state"] == "done" and "after its wrapper was killed" in out, out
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


def surroundings(d: Path) -> None:
    """What the machine and other people do to a batch."""
    (d / "sim.py").write_text(SIM)
    # The terminal is closed on a job that was started with nohup: it goes on.
    base = ["--records", "records", "--", sys.executable, "sim.py", "{id}", "1.2", "{out}"]
    p = subprocess.Popen([sys.executable, str(JOB), "--id", "h", "--result", "out/{id}.csv", *base], cwd=d, stdout=subprocess.PIPE, text=True,
                         preexec_fn=lambda: signal.signal(signal.SIGHUP, signal.SIG_IGN))
    until(lambda: (d / "records/h.json").exists() and record(d, "h")["pid"])
    p.send_signal(signal.SIGHUP)
    assert "h: done" in p.communicate()[0]
    # The clock is set forward by an hour, and a drive has no locks: the limit does not strike, and nothing is started.
    def with_change(change, name, *options):
        code = f"import sys, time, fcntl, errno, runpy\n{change}\nsys.argv = sys.argv[1:]\nrunpy.run_path(sys.argv[0], run_name='__main__')"
        return subprocess.run([sys.executable, "-c", code, str(JOB), "--id", name, "--result", "out/{id}.csv", *options, *base], cwd=d, capture_output=True, text=True)
    r = with_change("real, t0 = time.time, time.time()\ntime.time = lambda: real() + (3600 if real() - t0 > 0.5 else 0)", "jump", "--limit", "60s")
    assert "jump: done" in r.stdout and record(d, "jump")["seconds"] < 60, r
    r = with_change("def no(*_): raise OSError(errno.ENOLCK, 'No locks available')\nfcntl.flock = no", "nolock")
    assert r.returncode == 2 and "put --records on a local disk" in r.stderr and not (d / "records/nolock.json").exists(), r
    # The record cannot be written: the job is not started, and does not run on without a wrapper.
    (d / "records/w.json.part").mkdir()
    assert job(d, "w", 0.5)[0] == 1
    time.sleep(0.8)
    assert not (d / "out/.part/w.csv").exists()
    # One place for the results of all jobs is refused; a folder among --uses is not called missing; a folder replaces an old file.
    r = subprocess.run([sys.executable, str(JOB), "--id", "one", "--result", "out/result.csv", *base], cwd=d, capture_output=True, text=True)
    assert r.returncode == 2 and "two jobs would write one file" in r.stderr, r
    (d / "in").mkdir()
    (d / "out/f.csv.old").write_text("older")
    (d / "out/f.csv").mkdir()
    assert "f: done" in job(d, "f", 0, "--again", "--uses", "in")[1] and record(d, "f")["uses"]["in"].startswith("a folder")
    # Twenty starts of one job at once: one run.
    starts = [job(d, "many", 0.3, background=True) for _ in range(20)]
    assert sum("many: done, " in s.communicate()[0] for s in starts) == 1 and (d / "logs/many.log").read_text().count("working on") == 1


def looking(d: Path) -> None:
    """The status and the watch while things change under them."""
    (d / "sim.py").write_text(SIM)
    dead = {"state": "running", "host": os.uname().nodename, "pid": 999999999, "started": "2026-01-01 10:00:00"}
    (d / "records").mkdir()
    # Somebody looks at the lock of a dead job in the moment it is started again: it runs all the same.
    (d / "records/g.json").write_text(json.dumps(dead))
    with open(d / "records/g.lock", "w") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        p = job(d, "g", 0, background=True)
        time.sleep(0.4)
    assert "g: done" in p.communicate()[0]
    # A job that ends between reading its record and looking at its lock is done, and not dead.
    sys.path.insert(0, str(HERE))
    import batch_status as b
    p = job(d, "e", 1, background=True)
    until(lambda: (d / "records/e.json").exists() and record(d, "e")["pid"])
    held, b.held = b.held, lambda lock: bool(p.wait()) or held(lock)
    a = argparse.Namespace(joblog=None, error_pattern=b.ERRORS, done_pattern=None, results=str(d / "out/{id}.csv"), logs=None, records=str(d / "records"),
                           min_lines=None, min_bytes=None, short_ratio=0.5, stall_minutes=30, log_times=False)
    seen = b.look(a, ["e"], b.datetime.now().astimezone())
    b.held = held
    assert seen["state"] == {"e": "done"}, seen["why"]
    # Whoever may only read the records sees a living job as alive; a dead one that waits for a place is not running.
    (d / "records/q.json").write_text(json.dumps(dead))
    p, q = job(d, "l", 3, "--places", "1", background=True), None
    until(lambda: (d / "records/l.json").exists() and record(d, "l")["pid"])
    (d / "records/l.lock").chmod(0o444)
    q = job(d, "q", 0, "--places", "1", background=True)
    until(lambda: "running        1   l" in status(d, "l", "q")[1])
    # `places` was set to 1 by hand, so one running job of four is no idle place; a second watch takes over from the first.
    (d / "records/PLACES").write_text("1")
    (d / "names.txt").write_text("l\nz\n")
    watch = [sys.executable, str(STATUS), "--jobs", "names.txt", "--results", "out/{id}.csv", "--records", "records", "--alive", "w.alive", "--watch", "0.003", "--places", "4"]
    watches = [subprocess.Popen(watch, cwd=d, stdout=subprocess.PIPE, text=True) for _ in range(4)]
    until(lambda: sum(w.poll() is None for w in watches) == 1)
    time.sleep(1)
    alive = [w for w in watches if w.poll() is None]
    for w in alive:
        w.kill()
    said = [w.communicate()[0] for w in watches]
    assert len(alive) == 1 and sum("this one ends" in s for s in said) == 3 and not any("ERROR" in s or "IDLE" in s for s in said), said
    p.communicate(), q.communicate()
    # A watch that looks often and is there before the first job does not take the batch for stopped.
    w = subprocess.Popen([sys.executable, str(STATUS), "--jobs", "first.txt", "--results", "out/{id}.csv", "--records", "records", "--watch", "0.003"], cwd=d, stdout=subprocess.PIPE, text=True) \
        if (d / "first.txt").write_text("late\n") else None
    time.sleep(2)
    job(d, "late", 0.5)
    assert "ENDED. 1 of 1 done" in w.communicate(timeout=30)[0]
    # --until-event does not end at once for a failure that was there before.
    job(d, "bad", 0)
    p = job(d, "m", 1.5, background=True)
    until(lambda: (d / "records/m.json").exists() and record(d, "m")["pid"])
    (d / "names.txt").write_text("bad\nm\n")
    r = subprocess.run([*watch[:-2], "--until-event"], cwd=d, capture_output=True, text=True)
    p.communicate()
    assert "FAILED bad" in r.stdout and "ENDED. 1 of 2 done" in r.stdout, r.stdout


def prepare(d: Path, names: bytes, *changes) -> None:
    d.mkdir(exist_ok=True)
    (d / "sim.py").write_text(SIM)
    (d / "jobs.txt").write_bytes(names)
    text = LAUNCH.read_text()
    for old, new in (("SKILL=/path/to/run-a-batch/scripts", f"SKILL={HERE}"), ("LOOK=5", "LOOK=0.01"), *changes):
        assert old in text, old
        text = text.replace(old, new)
    (d / "launch.sh").write_text(text)
    (d / "launch.sh").chmod(0o755)


def odd_batches(top: Path) -> None:
    """The template with an odd list, odd paths, without flock and setsid, and stopped and started again."""
    done = lambda d: sum(json.loads(p.read_text() or "{}").get("state") == "done" for p in (d / "records").glob("*.json"))
    call = lambda d, *args, **more: subprocess.run(args, cwd=d, capture_output=True, text=True, timeout=60, **more)
    # A list from Windows with an apostrophe in a name, a folder and results with spaces, called from the folder above, on a machine
    # that has neither flock nor setsid.
    d, tools = top / "one batch", top / "tools"
    tools.mkdir()
    for c in ("bash", "cat", "date", "dirname", "basename", "grep", "mkdir", "mv", "nice", "nohup", "ps", "rm", "sed", "sleep", "tr", "wc", "xargs"):
        (tools / c).symlink_to(shutil.which(c))
    (tools / "python3").symlink_to(sys.executable)
    prepare(d, "\ufeffa\r\n# two\r\n\r\no'b\r\nb  second word\r\nc\r\n".encode(), ("RESULT='out/", "RESULT='out put/"), ("USES=(sim.py)", "USES=(sim.py in@put.csv)"),
            ('    python3 sim.py {id} --out "{out}"\n', f'    "{sys.executable}" sim.py {{id}} 0.1 "{{out}}"\n'))
    (d / "in@put.csv").write_text("x")
    try:
        r = call(top, "bash", "one batch/launch.sh", "start", env={"PATH": str(tools), "HOME": str(top)})
        until(lambda: done(d) == 3)
        assert record(d, "a")["uses"]["in@put.csv"] != "missing" and (d / "out put/c.csv").exists(), r
        until(lambda: "3 of 4 done" in (d / "watch.log").read_text())
        # A number of places that is none is refused, and an old process number is not sent a signal.
        assert call(d, "./launch.sh", "places").returncode == 2 and call(d, "./launch.sh", "places", "a[$(touch x)]").returncode == 2 and not (d / "x").exists()
        with subprocess.Popen(["sleep", "20"]) as other:
            (d / "records/launcher.pid").write_text(str(other.pid))
            call(d, "./launch.sh", "places", "9")
            time.sleep(0.2)
            assert other.poll() is None
            other.kill()
    finally:
        (d / "records/STOP").touch()
    # The block at the top not filled in: one sentence, before anything is written.
    blank = top / "blank"
    blank.mkdir()
    shutil.copy(LAUNCH, blank)
    (blank / "jobs.txt").write_text("a\n")
    for word in ("try", "start"):
        r = call(blank, "./launch.sh", word)
        assert r.returncode == 2 and "Fill in SKILL=" in r.stderr and r.stderr.count("\n") == 1 and len(list(blank.iterdir())) == 2, r
    # Stopped while a long job runs, and started again before it has ended: the others are handed out, never more than two at once.
    d = top / "two"
    prepare(d, b"long\na\nb\nc\ne\nf\n", ("AT_ONCE=4", "AT_ONCE=2"), ('    python3 sim.py {id} --out "{out}"\n', f'    w=0.3; [ {{id}} != long ] || w=6; {sys.executable} sim.py {{id}} $w {{out}}\n'))
    try:
        call(d, "./launch.sh", "start")
        call(d, "./launch.sh", "stop")
        until(lambda: done(d) >= 1)
        time.sleep(1)
        r = call(d, "./launch.sh", "start")
        until(lambda: done(d) == 6, 12)
        # A watch ends with its batch, and also when the folder of the batch is deleted.
        until(lambda: "ENDED. 6 of 6 done" in (d / "watch.log").read_text())
        gone = top / "gone"
        gone.mkdir()
        (gone / "jobs.txt").write_text("a\n")
        (gone / "a.log").write_text("x")
        p = subprocess.Popen([sys.executable, str(STATUS), "--jobs", "jobs.txt", "--results", "{id}.csv", "--logs", "{id}.log", "--alive", "w.alive", "--watch", "0.005"], cwd=gone, stdout=subprocess.PIPE, text=True)
        p.stdout.readline()
        until(lambda: shutil.rmtree(gone, ignore_errors=True) or not gone.exists())      # the watch writes in it meanwhile
        assert "was deleted, this watch ends" in p.communicate(timeout=20)[0]
    finally:
        (d / "records/STOP").touch()


def whole_batch(d: Path) -> None:
    names = [f"n{k:02d}" for k in range(1, 19)] + ["bad"]
    prepare(d, ("# eighteen and a bad one\n" + "\n".join(names) + "\n").encode(), ("AT_ONCE=4", "AT_ONCE=3"),
            ('    python3 sim.py {id} --out "{out}"\n', f"    {sys.executable} sim.py {{id}} 1.5 {{out}}\n"))

    def launch(*args):
        r = subprocess.run(["./launch.sh", *args], cwd=d, capture_output=True, text=True, timeout=60)
        return r.stdout + r.stderr
    count = lambda s: sum(1 for n in names if (d / "records" / f"{n}.json").exists() and record(d, n)["state"] == s)
    try:
        assert "n01: done" in launch("try")
        out = launch("start")
        assert "a launcher of this batch is alive already" in launch("start"), out
        # The launcher is killed. What runs finishes, nothing new starts, and the watch says so without being asked.
        xargs = [int((d / "records/launcher.pid").read_text())]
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
    for part in (single_jobs, killed, places, surroundings, looking, odd_batches, whole_batch):
        with tempfile.TemporaryDirectory() as tmp:
            part(Path(tmp).resolve())
    print("run_job.py, batch_status.py --records, launch.sh: all checks passed")
