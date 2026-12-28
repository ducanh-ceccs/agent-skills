#!/usr/bin/env python3
"""Run one job of a batch so that its state can be known later. Any launcher can call it: xargs, GNU parallel, Slurm, a loop.

    run_job.py --id scan07 --result 'out/{id}.csv' --log 'logs/{id}.log' --records records --limit 40m \\
               --uses sim.py -- python3 sim.py {id} --out {out}

    # a whole batch, four at a time, that outlives the session:
    setsid nohup xargs -a jobs.txt -P 4 -I@ python3 run_job.py --id @ ... -- python3 sim.py {id} --out {out} \\
        > batch.log 2>&1 < /dev/null &

What it adds to the launcher, for each job:
  - The command writes to {out}, a temporary place (out/.part/scan07.csv). The result gets its real name only
    when the command ended with status 0 and wrote at least --min-bytes. So a file under its real name is complete.
  - A record from the first second on (records/scan07.json): host, process, start, command, and at the end the
    state, exit status or signal, duration, processor time, peak memory, size of the result. Job logs of most
    launchers are written at the end only, so a job that was killed together with its launcher leaves no line.
  - A lock that is held as long as the job lives, also when this wrapper is killed and the job goes on alone.
    batch_status.py --records reads it, which tells dead from alive without a process listing.
  - Starting it again is safe. A job that is done is skipped, one that is alive is left alone, one that died or
    whose result was cut or deleted is run again, with the partial output moved to *.old. So a restart is the
    same command with the same list.
  - --places N: never more than N jobs at once, whoever starts them. A job waits until one of N places is free, and
    holds it as long as it lives. Launchers do not know about jobs that outlived an earlier launcher, or about a second
    batch; places do (--places-in the same folder for batches that share them). A file PLACES in that folder with
    another number takes effect at once.
  - --limit ends a job that hangs, with everything it started. The place is free again and the record says timeout.
  - A file STOP in the records folder keeps every launcher from starting another job. Jobs that run go on.
  - --uses notes the checksum of code and inputs, so that batch_status.py can say when half the jobs read another version.

States in the record: running, done, failed, timeout, stopped (this wrapper was told to end). The exit status is
that of the command (0 also for a job that was skipped), 124 after a timeout, 143 when stopped, 2 for a wrong call.
It never returns 255, which would make xargs give up the rest of the list.

What it does not do: hand out jobs, choose how many run at once, copy files to other machines, retry, or judge a
result beyond its size. Peak memory is that of the largest single process the job started. The lock works between
processes of one machine; a record "running" from another machine is left alone (--take-over runs the job anyway),
and it was not tried on network drives. Where a drive has no locks, nothing is started. Linux and macOS; only the
standard library.
"""
from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import os
import re
import shutil
import signal
import socket
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path


def now() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def seconds(text: str) -> float:
    m = re.fullmatch(r"(\d+(?:\.\d+)?)\s*([smhd]?)", text.strip())
    if not m:
        raise argparse.ArgumentTypeError(f"{text!r}: write 90, 90s, 40m, 2h or 1d")
    return float(m.group(1)) * {"": 1, "s": 1, "m": 60, "h": 3600, "d": 86400}[m.group(2)]


def size(path: Path) -> int:
    if path.is_dir():
        return sum(p.stat().st_size for p in path.rglob("*") if p.is_file())
    return path.stat().st_size


def checksum(name: str) -> str:
    path, h = Path(name), hashlib.sha256()
    if not path.is_file():
        return "a folder, not looked into" if path.is_dir() else "missing"
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()[:12]


def read(path: Path) -> dict:
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return {}


def take_lock(path: Path) -> int | None:
    """None when a living job holds it. Tried for a second, since batch_status.py touches a lock for an instant to look at it."""
    f = os.open(path, os.O_CREAT | os.O_RDWR, 0o644)
    for wait in (0.1, 0.3, 0.6, 0):
        try:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return f
        except BlockingIOError:
            time.sleep(wait)
    os.close(f)
    return None


def take_place(folder: Path, n: int, stop: Path, told: list) -> int | None:
    """Wait for one of n places and hold its lock. None when the batch is asked to stop meanwhile."""
    folder.mkdir(parents=True, exist_ok=True)
    while not (stop.exists() or told):
        try:
            n = int((folder / "PLACES").read_text())
        except (OSError, ValueError):
            pass
        for k in range(1, n + 1):
            f = os.open(folder / f"place.{k}", os.O_CREAT | os.O_RDWR, 0o644)
            try:
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                return f
            except BlockingIOError:
                os.close(f)
        time.sleep(0.5)
    return None


def write(path: Path, rec: dict) -> None:
    part = path.with_suffix(".json.part")
    part.write_text(json.dumps(rec, indent=1))
    os.replace(part, path)


def aside(path: Path) -> None:
    """Keep the last partial or replaced output under *.old."""
    old = path.with_name(path.name + ".old")
    if old.is_dir() and not old.is_symlink():
        shutil.rmtree(old)
    elif path.is_dir():
        old.unlink(missing_ok=True)
    os.replace(path, old)


def end_group(p: subprocess.Popen, grace: float) -> None:
    for sig, wait in ((signal.SIGTERM, grace), (signal.SIGKILL, 5)):
        try:
            os.killpg(p.pid, sig)
        except ProcessLookupError:
            return
        t = time.monotonic()
        while time.monotonic() - t < wait:
            try:
                os.killpg(p.pid, 0)
            except (ProcessLookupError, PermissionError):
                return
            if p.returncode is None:
                reap(p, block=False)
            time.sleep(0.05)


def reap(p: subprocess.Popen, block: bool) -> bool:
    """Like Popen.poll(), but keeps what the system knows about the use of processor and memory."""
    if p.returncode is not None:
        return True
    pid, status, usage = os.wait4(p.pid, 0 if block else os.WNOHANG)
    if not pid:
        return False
    p.returncode = os.waitstatus_to_exitcode(status)
    p.usage = usage
    return True


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--id", required=True, help="name of the job, as in the list")
    ap.add_argument("--result", required=True, help="where the finished result belongs; {id} is replaced")
    ap.add_argument("--records", required=True, help="folder for the records of the batch")
    ap.add_argument("--log", help="file for what the command prints; {id} is replaced (added to, not overwritten)")
    ap.add_argument("--places", type=int, metavar="N", help="wait until fewer than N jobs run, whoever started them")
    ap.add_argument("--places-in", metavar="FOLDER", help="where the places are kept (default: the records); one folder for several batches")
    ap.add_argument("--limit", type=seconds, help="longest time a job may take: 90s, 40m, 2h")
    ap.add_argument("--grace", type=seconds, default=10, help="time between asking a job to end and ending it (10s)")
    ap.add_argument("--min-bytes", type=int, default=1, help="a smaller result counts as a failure (1)")
    ap.add_argument("--uses", action="append", default=[], help="code or input file whose checksum to note, repeatable")
    ap.add_argument("--again", action="store_true", help="run even if the job is done")
    ap.add_argument("--take-over", action="store_true", help="run even if a record from another machine says running")
    ap.add_argument("command", nargs=argparse.REMAINDER, help="-- and the command; it must write to {out}")
    a = ap.parse_args()
    cmd = a.command[1:] if a.command[:1] == ["--"] else a.command
    if not cmd or not any("{out}" in c for c in cmd):
        ap.error("the command has to write its result to {out}. For a program with a fixed output name: sh -c 'prog && mv fixed.csv {out}'")
    if not re.fullmatch(r"[\w.+=@,-]+", a.id) or a.id.startswith("."):
        ap.error(f"--id {a.id!r}: letters, digits and . _ + = @ , - only, since it becomes a file name")

    if a.id not in a.result.replace("{id}", a.id):
        ap.error(f"--result {a.result!r} does not hold the name of the job, so two jobs would write one file; put {{id}} in it")

    fill = lambda s: s.replace("{id}", a.id)
    records, result = Path(a.records), Path(fill(a.result))
    part = result.parent / ".part" / result.name
    records.mkdir(parents=True, exist_ok=True)
    rec_path, host = records / f"{a.id}.json", socket.gethostname()
    if (records / "STOP").exists():
        print(f"{a.id}: not started, {records / 'STOP'} asks to stop")
        return 0

    # Alive already? The lock is held by the job itself, so it outlives a wrapper that was killed.
    try:
        lock = take_lock(records / f"{a.id}.lock")
    except OSError as e:
        ap.error(f"cannot lock a file in {records} ({e.strerror}), so a second start could not be noticed; put --records on a local disk")
    if lock is None:
        print(f"{a.id}: left alone, it is running (started {read(rec_path).get('started', 'just now')})")
        return 0
    old = read(rec_path)
    if old.get("state") == "running" and old.get("host") != host and not a.take_over:
        print(f"{a.id}: left alone, {old.get('host')} started it at {old.get('started')} and this machine cannot see whether it lives (--take-over runs it here)")
        return 0
    # A job whose wrapper was killed goes on, and leaves its exit status here. When it ended well, its result is taken over.
    left = records / f"{a.id}.exit"
    if old.get("state") == "running" and left.exists() and part.exists() and left.read_text().strip() == "0" and size(part) >= a.min_bytes and not a.again:
        if result.exists():
            aside(result)
        os.replace(part, result)
        ended = datetime.fromtimestamp(left.stat().st_mtime).strftime("%Y-%m-%d %H:%M:%S")
        write(rec_path, {**old, "state": "done", "exit": 0, "ended": ended, "bytes": size(result), "note": "ended well after its wrapper was killed"})
        print(f"{a.id}: done already, it ended well after its wrapper was killed")
        return 0
    left.unlink(missing_ok=True)
    why = "first run"
    if result.exists() and not a.again:
        if not old:
            print(f"{a.id}: left alone, {result} exists and no record says who made it (--again runs the job)")
            return 0
        if old.get("state") == "done" and size(result) == old.get("bytes"):
            print(f"{a.id}: done already")
            return 0
        why = f"the result has {size(result)} bytes, the record says {old.get('state')} with {old.get('bytes')}"
    elif old.get("state") == "done":
        why = "asked to run again" if a.again else "the result is gone"
    elif old.get("state") == "running":
        why = "the earlier try died without an end"
        write(rec_path, {**old, "state": "failed", "note": "died without an end", "ended": now()})      # it may have to wait for a place now
    elif old:
        why = f"the earlier try ended as {old.get('state')}"

    told = []
    for s in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
        if signal.getsignal(s) != signal.SIG_IGN:                # nohup ignores the hang-up, and so must this
            signal.signal(s, lambda n, _: told.append(n))
    keep = [lock]
    if a.places:
        place = take_place(Path(a.places_in or a.records), a.places, records / "STOP", told)
        if place is None:
            print(f"{a.id}: not started, asked to stop while it waited for a place")
            return 143 if told else 0
        keep.append(place)
    part.parent.mkdir(parents=True, exist_ok=True)
    if part.exists():
        aside(part)
    cmd = [fill(c).replace("{out}", str(part)) for c in cmd]
    earlier = old.pop("earlier", []) if old else []
    if old:
        earlier.append({k: old.get(k) for k in ("state", "started", "ended", "exit", "host") if k in old})
    rec = {"id": a.id, "state": "running", "host": host, "pid": None, "wrapper": os.getpid(), "started": now(), "ended": None, "why": why,
           "command": cmd, "folder": os.getcwd(), "result": str(result), "limit_s": a.limit,
           "uses": {f: checksum(f) for f in a.uses}, "earlier": earlier[-20:]}
    write(rec_path, rec)                                         # before the start, so that a full disk stops it here and not half-way

    log = subprocess.DEVNULL
    if a.log:
        log_path = Path(fill(a.log))
        log_path.parent.mkdir(parents=True, exist_ok=True)
        log = open(log_path, "ab", buffering=0)
        log.write(f"{now()} start {a.id} on {host} ({why})\n".encode())
    t0 = time.monotonic()
    state, code, note = "failed", 127, ""
    try:
        if not shutil.which(cmd[0]):
            raise FileNotFoundError(2, "No such file or directory", cmd[0])
        keeper = ["/bin/sh", "-c", '"$@"; s=$?; echo $s > "$0.part" && mv "$0.part" "$0"; exit $s', str(left.resolve())]
        p = subprocess.Popen([*keeper, *cmd], stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, start_new_session=True, pass_fds=keep)
    except OSError as e:
        note = f"cannot start: {e}"
        rec.update(state=state, ended=now(), exit=code, note=note)
        write(rec_path, rec)
    else:
        rec["pid"] = p.pid
        write(rec_path, rec)
        wait = 0.02
        while not reap(p, block=False):
            if told:
                state = "stopped"
                end_group(p, a.grace)
                reap(p, block=True)
                break
            if a.limit and time.monotonic() - t0 > a.limit:
                state = "timeout"
                end_group(p, a.grace)
                reap(p, block=True)
                break
            time.sleep(wait)
            wait = min(0.5, wait * 1.5)
        code = p.returncode if p.returncode <= 128 or p.returncode - 128 not in set(signal.Signals) else 128 - p.returncode      # sh says 137 for a job ended by signal 9
        used = getattr(p, "usage", None)
        if state == "failed" and code == 0:
            if not part.exists():
                note = "the command ended well and wrote nothing to {out}"
            elif size(part) < a.min_bytes:
                note = f"the result has {size(part)} bytes, at least {a.min_bytes} are expected"
            else:
                rec["bytes"] = size(part)
                if result.exists():
                    aside(result)
                os.replace(part, result)
                state = "done"
        rec.update(state=state, ended=now(), seconds=round(time.monotonic() - t0, 1), exit=code if code >= 0 else None, signal=signal.Signals(-code).name if code < 0 else None)
        if used:
            rec.update(cpu_s=round(used.ru_utime + used.ru_stime, 1), peak_mb=round(used.ru_maxrss / (1024 if sys.platform != "darwin" else 1024 ** 2), 1))
        if note:
            rec["note"] = note
        write(rec_path, rec)
    line = f"{a.id}: {state}" + (f", {note}" if note else f", ended by {rec['signal']}" if rec.get("signal") else f", exit {code}" if state != "done" else "") + (f", {rec['seconds']} s" if "seconds" in rec else "")
    print(line, flush=True)
    if a.log:
        log.write(f"{now()} end {line}\n".encode())
    return {"done": 0, "timeout": 124, "stopped": 143}.get(state, 1 if code <= 0 or code >= 255 else code)


if __name__ == "__main__":
    raise SystemExit(main())
