#!/usr/bin/env python3
"""Checks of batch_status.py on an invented batch. Run: python3 test_batch_status.py"""
import os
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta
from pathlib import Path

TOOL = Path(__file__).with_name("batch_status.py")
NOW = datetime(2026, 4, 2, 15, 0)


def run(*args, cwd, **env):
    r = subprocess.run([sys.executable, str(TOOL), *args], cwd=cwd, capture_output=True, text=True, env={**os.environ, **env})
    return r.returncode, r.stdout + r.stderr


def at(path: Path, minutes_ago: float) -> None:
    t = (NOW - timedelta(minutes=minutes_ago)).timestamp()
    os.utime(path, (t, t))


def stamp(minutes_ago: float) -> str:
    return (NOW - timedelta(minutes=minutes_ago)).strftime("%Y-%m-%d %H:%M:%S")


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        (d / "out").mkdir()
        (d / "logs").mkdir()
        ids = [f"scan{n:02d}" for n in range(1, 13)]
        (d / "jobs.txt").write_text("# twelve pages to convert\n" + "\n".join(ids) + "\n")
        full = "page,words\n" + "".join(f"{k},{300 + k}\n" for k in range(40))

        def job(i, log=None, log_ago=None, result=None, result_ago=None):
            if log is not None:
                (d / "logs" / f"{i}.log").write_text(log)
                at(d / "logs" / f"{i}.log", log_ago)
            if result is not None:
                (d / "out" / f"{i}.csv").write_text(result)
                at(d / "out" / f"{i}.csv", result_ago)

        # Six finished well, one every 30 minutes, the last one 20 minutes ago.
        for k, i in enumerate(ids[:6]):
            ago = 170 - 30 * k
            job(i, f"{stamp(ago + 25)} start\n{stamp(ago)} done\n", ago, full, ago)
        job("scan07", f"{stamp(60)} start\n{stamp(55)} done\n", 55, "page,words\n1,2\n", 55)        # finished, far too small
        job("scan08", f"{stamp(90)} start\n{stamp(80)} Traceback (most recent call last):\n", 80)   # an error line
        job("scan09", f"{stamp(120)} start\n{stamp(100)} page 3 of 40\n", 100)                       # stopped talking
        job("scan10", f"{stamp(15)} start\n{stamp(4)} page 9 of 40\n", 4)                            # alive
        # scan11 and scan12 have nothing.

        base = ("--jobs", "jobs.txt", "--results", "out/{id}.csv", "--logs", "logs/{id}.log", "--now", "2026-04-02 15:00")
        code, out = run(*base, cwd=d)
        assert code == 1, out
        for want in ("batch: 12 jobs", "done           6", "running        1   scan10", "silent         1   scan09 (quiet 100 min)",
                     "short          1   scan07", "failed         1   scan08 (Traceback)", "not started    2"):
            assert want in out, (want, out)
        assert "left: 6 (not started 2, running 1, 3 to run again" in out, out
        # Five gaps of 30 minutes: 2 per hour overall; the last third of 150 minutes holds 2 finished, too few to use.
        assert "2.0 per hour since the first completion" in out, out
        assert "about 3.0 h more at the rate since the first completion, near 2026-04-02 18:00" in out, out

        # An explicit limit, and a list that can feed a rerun.
        code, out = run(*base, "--min-lines", "41", "--list", "short,failed,silent", cwd=d)
        assert code == 1 and out.split() == ["scan07", "scan08", "scan09"], out

        # A longer patience turns the silent job into a running one.
        code, out = run(*base, "--stall-minutes", "120", cwd=d)
        assert "running        2   scan09  scan10" in out and "silent         0" in out, out

        # Times taken from the log lines give the same picture when the file times are useless.
        for f in list((d / "logs").iterdir()) + list((d / "out").iterdir()):
            at(f, 0)
        code, out = run(*base, cwd=d)
        assert "nearly the same time" in out and "running        2   scan09  scan10" in out, out
        code, out = run(*base, "--log-times", cwd=d)
        assert "silent         1   scan09 (quiet 100 min)" in out and "2.0 per hour since the first completion" in out, out

        # A result that is still being written does not count until the log says so.
        (d / "out" / "scan10.csv").write_text(full)
        code, out = run(*base, "--log-times", cwd=d)
        assert "done           7" in out, out
        code, out = run(*base, "--log-times", "--done-pattern", "done$", cwd=d)
        assert "done           6" in out and "scan10 (partial result)" in out, out
        (d / "out" / "scan10.csv").unlink()

        # GNU parallel's job log: a non-zero exit is a failure even without an error line, and exit 0 without a result too.
        head = "Seq\tHost\tStarttime\tJobRuntime\tSend\tReceive\tExitval\tSignal\tCommand\n"
        (d / "joblog").write_text(head + "9\t:\t1.0\t5.0\t0\t0\t137\t0\tconvert scan09\n11\t:\t1.0\t5.0\t0\t0\t0\t0\tconvert scan11\n")
        code, out = run(*base, "--log-times", "--joblog", "joblog", cwd=d)
        assert "scan09 (exit 137, no result)" in out and "scan11 (exit 0, no result)" in out and "silent         0" in out, out

        # Nothing active: no estimate is given.
        (d / "logs" / "scan10.log").unlink()
        code, out = run(*base, "--log-times", cwd=d)
        assert "estimate: none, because nothing looks active" in out, out

        # A finished batch ends with status 0.
        for i in ids:
            job(i, f"{stamp(30)} done\n", 30, full, 30)
        code, out = run(*base, cwd=d)
        assert code == 0 and "every job has a result of sound size" in out, out

        # A list written on Windows, a result of five gigabytes (looked at in an instant), a folder as a result.
        (d / "win.txt").write_bytes("\ufeffscan01\r\nhuge\r\nfolder\r\n".encode())
        with (d / "out" / "huge.csv").open("wb") as f:
            f.truncate(5 * 10 ** 9)
        (d / "out" / "folder.csv").mkdir()
        (d / "out" / "folder.csv" / "part").write_text("x")
        began = datetime.now()
        code, out = run("--jobs", "win.txt", "--results", "out/{id}.csv", cwd=d)
        assert code == 0 and "done           3" in out and (datetime.now() - began).total_seconds() < 2, out
        (d / "out" / "huge.csv").write_text("one line")
        code, out = run("--jobs", "win.txt", "--results", "out/{id}.csv", "--min-lines", "2", "--list", "short", cwd=d)
        assert out.split() == ["huge", "folder"], out

        # A quarter of an hour across the change of the clocks is a quarter of an hour (01:55 to 03:10 on that night).
        (d / "night.txt").write_text("late\n")
        (d / "logs" / "late.log").write_text("working\n2026-99-99 looks like a date\n")
        os.utime(d / "logs" / "late.log", (1772952900, 1772952900))
        code, out = run("--jobs", "night.txt", "--results", "out/{id}.csv", "--logs", "logs/{id}.log", "--now", "2026-03-08 03:10", cwd=d, TZ="America/New_York")
        assert "running        1" in out, out
        code, out = run("--jobs", "night.txt", "--results", "out/{id}.csv", "--logs", "logs/{id}.log", "--log-times", cwd=d)
        assert "no time in the log" in out, out

        # Bad input is status 2.
        code, out = run("--jobs", "nothing.txt", "--results", "out/{id}.csv", cwd=d)
        assert code == 2, out
        code, out = run("--jobs", "jobs.txt", "--results", "out/all.csv", cwd=d)
        assert code == 2 and "{id}" in out, out
    print("batch_status.py: all checks passed")


if __name__ == "__main__":
    main()
