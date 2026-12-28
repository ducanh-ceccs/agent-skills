#!/usr/bin/env python3
"""Say where a batch of jobs stands, from its list of jobs, its result files and its logs.

Usage:
    python3 batch_status.py --jobs jobs.txt --results 'out/{id}.csv' --logs 'logs/{id}.log'
    python3 batch_status.py --jobs jobs.txt --results 'out/{id}/summary.json' --min-bytes 200 --stall-minutes 45
    python3 batch_status.py --jobs jobs.txt --results 'out/{id}.csv' --logs 'logs/{id}.log' --log-times --now '2026-03-12 14:20'
    python3 batch_status.py --jobs jobs.txt --results 'out/{id}.csv' --joblog parallel.log --list failed,short
    python3 batch_status.py --jobs jobs.txt --results 'out/{id}.csv' --logs 'logs/{id}.log' --records records
    python3 batch_status.py ... --watch 5 --alive watch.alive          # stays, and speaks only when something happened

--jobs is a text file with one job name per line (the first word counts, lines starting with # are skipped).
{id} in a pattern is replaced by the job name. Each job is put in one of six states:

    done         the result is there and is not too small
    short        the result is there but too small: below --min-bytes or --min-lines, or, when neither is
                 given, below half the median size of all results (--short-ratio, 0 turns this off)
    failed       no sound result, and the log shows an error (--error-pattern) or the job log a non-zero exit
    running      no result yet, and the log was written to in the last --stall-minutes (default 30)
    silent       no result, no error, and the log has been quiet for longer than that
    not started  no result and no log

With --done-pattern, a result counts only when the job's log also contains that text, which helps when
results are written bit by bit. --joblog reads the job log of GNU parallel (its job number is taken as the
line number in --jobs). --log-times takes times from the date and time at the start of log lines and not
from the files, for folders that were copied and lost their file times; give --now with it.

With --records (the folder run_job.py writes to) the states rest on the records. A job whose record says running
is alive when it still holds its lock; when nobody holds the lock, it died without an end and counts as failed. A
result that has another size than when it was finished counts as short. Usual duration, peak memory, paused
processes and jobs that read another version of the code or the inputs are shown too. For a job started by
another machine only the log can speak.

--watch MINUTES looks again and again and prints one line each time something happened: a job failed or came out
short, a job takes far longer than the others, nothing has moved for longer than --stall-minutes, nothing runs
although jobs are left, fewer than --places jobs run although others wait (or than the number in the file PLACES
among the records), the batch has ended. It says nothing else, repeats nothing, and stops at the end. --until-event
ends it at the first event, for a helper that is woken when a program ends; what had happened before it started is
printed and does not end it. --alive FILE gets the time of every look; a later call with the same --alive says whether
the watch still lives, and a second watch with the same file takes over from the first. An error while looking is
printed and the watch goes on. It reports and repairs nothing.

Then it prints the measured rate of completion, over the whole batch and over the last third of the time
since the first completion, and what that gives for the end if everything not done is run (again).
--list STATES prints only the names in those states, one per line, to feed a rerun.
Exit status: 0 when every job is done, 1 when not (or, with --until-event, when something happened), 2 when the
input cannot be read.

What it cannot tell you: whether a silent job is dead, stopped or only in a long quiet phase (look at the
process on the machine where it runs, and compare with how long such a job normally takes); whether a
running job will succeed; whether a result is right, since it looks at size only; and whether somebody
else is running the same jobs. The estimate assumes the recent rate holds and says nothing useful when
the jobs still to come are longer than those already done.
"""
from __future__ import annotations

import argparse
import fcntl
import json
import os
import re
import socket
import statistics
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

STATES = ["done", "running", "silent", "short", "failed", "not started"]
ERRORS = r"Traceback|\b[Ee]rror\b|ERROR|Exception|Killed|Segmentation fault|[Oo]ut of memory|No space left"
STAMP = re.compile(r"^\[?(\d{4}-\d{2}-\d{2})[ T](\d{2}:\d{2}(?::\d{2})?)")


def parse_time(text: str) -> datetime:
    text = text.strip().replace("T", " ")
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"):
        try:
            return datetime.strptime(text, fmt).astimezone()
        except ValueError:
            pass
    raise ValueError(f"cannot read the time {text!r}; write it as 2026-03-12 14:20")


def last_stamp(lines: list[str]) -> datetime | None:
    for line in reversed(lines):
        m = STAMP.match(line)
        try:
            if m:
                return parse_time(f"{m.group(1)} {m.group(2)}")
        except ValueError:                         # looks like a date and is none
            pass
    return None


def file_time(path: Path) -> datetime:
    return datetime.fromtimestamp(path.stat().st_mtime).astimezone()       # with the zone, so that a change of the clocks is no hour


def read_log(path: Path, whole: bool) -> list[str]:
    """The lines of a log; of a long one only the end, unless all of it is needed."""
    with path.open("rb") as f:
        if not whole:
            f.seek(max(0, path.stat().st_size - 200_000))
        return f.read().decode("utf-8", "replace").splitlines()


def measure(path: Path, lines: bool) -> tuple[int | None, int | None]:
    """Size of a result, and its number of lines when asked for (files, for a folder). None when it is not there."""
    if path.is_dir():
        sizes = []
        for p in path.rglob("*"):
            try:
                if p.is_file():
                    sizes.append(p.stat().st_size)
            except OSError:                        # gone since the folder was listed
                pass
        return sum(sizes), len(sizes)
    if not path.is_file():
        return None, None
    n = None
    if lines:
        with path.open("rb") as f:
            n, last = 0, b"\n"
            for block in iter(lambda: f.read(1 << 20), b""):
                n, last = n + block.count(b"\n"), block[-1:]
            n += last != b"\n"
    return path.stat().st_size, n


def read_joblog(path: Path) -> dict[int, int]:
    """Job number -> exit value (a signal counts as a failure), from GNU parallel's --joblog."""
    out: dict[int, int] = {}
    rows = path.read_text(encoding="utf-8", errors="replace").splitlines()
    for row in rows[1:]:
        cells = row.split("\t")
        if len(cells) >= 8 and cells[0].strip().isdigit():
            out[int(cells[0])] = int(cells[6]) or int(cells[7])
    return out


def hours(x: float) -> str:
    return f"{x * 60:.0f} min" if x < 1.5 else f"{x:.1f} h"


def held(lock: Path) -> bool:
    """Does somebody hold the lock of this job? (Only asked for jobs of this machine.) Yes also when it cannot be found out."""
    try:
        f = os.open(lock, os.O_RDONLY)
    except FileNotFoundError:
        return False
    except OSError:
        return True
    try:
        fcntl.flock(f, fcntl.LOCK_SH | fcntl.LOCK_NB)
        return False
    except OSError:
        return True
    finally:
        os.close(f)


def paused(pid) -> bool:
    try:
        return Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()[0] in ("T", "t")
    except (OSError, IndexError):
        return False


def lasting(s: float) -> str:
    return f"{s:.3g} s" if s < 120 else f"{s / 60:.0f} min" if s < 7200 else f"{s / 3600:.1f} h"


def minutes(a: datetime, b: datetime) -> str:
    return f"{(a - b).total_seconds() / 60:.0f} min"


def look(a: argparse.Namespace, ids: list[str], now: datetime) -> dict:
    """The state of every job, and why."""
    exits = read_joblog(Path(a.joblog)) if a.joblog else {}
    err_re = re.compile(a.error_pattern)
    done_re = re.compile(a.done_pattern) if a.done_pattern else None
    host = socket.gethostname()

    def on_disk(n: int, i: str) -> dict:
        res, log = Path(a.results.replace("{id}", i)), Path(a.logs.replace("{id}", i)) if a.logs else None
        rec = {"size": None, "lines": None, "rtime": None, "log": None, "ltime": None, "exit": exits.get(n), "rec": {}}
        if a.records:
            try:
                rec["rec"] = json.loads((Path(a.records) / f"{i}.json").read_text())
            except (OSError, ValueError):
                pass
        try:
            rec["size"], rec["lines"] = measure(res, a.min_lines is not None)
            rec["rtime"] = file_time(res) if rec["size"] is not None else None
        except FileNotFoundError:                      # moved away between two looks
            rec["size"] = None
        if log is not None and log.is_file():
            rec["log"] = read_log(log, whole=bool(done_re or a.log_times))
            rec["ltime"] = last_stamp(rec["log"]) if a.log_times else file_time(log)
        return rec

    # First pass: what is on disk for each job.
    seen = {i: on_disk(n, i) for n, i in enumerate(ids, 1)}
    number = {i: n for n, i in enumerate(ids, 1)}

    sizes = [r["size"] for r in seen.values() if r["size"] is not None]
    floor = None
    if a.min_bytes is None and a.min_lines is None and a.short_ratio > 0 and len(sizes) >= 5:
        floor = a.short_ratio * statistics.median(sizes)
    stall = timedelta(minutes=a.stall_minutes)

    state, why, finished = {}, {}, []
    for i in ids:
        r, w = seen[i], seen[i]["rec"]
        # A record that says running while nobody holds the lock is a dead job, or one that ended since the first pass: look again.
        while w.get("state") == "running" and w.get("host") == host and not (alive := held(Path(a.records) / f"{i}.lock")):
            r = seen[i] = on_disk(number[i], i)
            if r["rec"] == w:
                break
            w = r["rec"]
        text = "\n".join(r["log"][-50:]) if r["log"] else ""
        has = r["size"] is not None
        if w.get("state") == "running":
            begun = parse_time(w["started"])
            left = Path(a.records) / f"{i}.exit"        # the job leaves its exit status itself, for when its wrapper is killed
            if w.get("host") == host and not alive and left.exists() and left.read_text(errors="replace").strip() == "0":
                state[i], why[i] = "done", "ended well after its wrapper was killed; the next start puts its result in place"
            elif w.get("host") == host and not alive:
                state[i], why[i] = "failed", f"died without an end, started {w['started'][5:16]}"
            elif w.get("host") == host and paused(w.get("pid")):
                state[i], why[i] = "silent", f"paused, process {w.get('pid')} was stopped by a signal"
            else:
                quiet = r["ltime"] is not None and now - max(r["ltime"], begun) > stall
                away = "" if w.get("host") == host else f" on {w.get('host')}"
                state[i] = "silent" if quiet else "running"
                why[i] = (f"{'alive but ' if not away else ''}quiet {minutes(now, max(r['ltime'], begun))}" if quiet else f"{minutes(now, begun)}") + away
            continue
        if w.get("state") in ("failed", "timeout", "stopped") and not (has and w["state"] == "failed" and r["rtime"] and r["rtime"] > parse_time(w["ended"])):
            how = {"timeout": f"over its limit of {w.get('limit_s') or 0:.0f} s", "stopped": "stopped from outside"}.get(w["state"])
            state[i] = "failed"
            why[i] = how or w.get("note") or (f"ended by {w['signal']}" if w.get("signal") else f"exit {w.get('exit')}")
            continue
        if has and done_re and not (r["log"] and done_re.search("\n".join(r["log"]))):
            has, why[i] = False, "partial result"
        if has:
            if a.min_bytes is not None and r["size"] < a.min_bytes:
                state[i], why[i] = "short", f"{r['size']} bytes, limit {a.min_bytes}"
            elif a.min_lines is not None and r["lines"] < a.min_lines:
                state[i], why[i] = "short", f"{r['lines']} lines, limit {a.min_lines}"
            elif w.get("bytes") is not None and w["bytes"] != r["size"]:
                state[i], why[i] = "short", f"{r['size']} bytes, had {w['bytes']} when it was finished"
            elif floor is not None and r["size"] < floor:
                state[i], why[i] = "short", f"{r['size']} bytes, median {statistics.median(sizes):.0f}"
            elif r["exit"]:
                state[i], why[i] = "failed", f"result present but exit {r['exit']}"
            else:
                state[i] = "done"
                when = parse_time(w["ended"]) if w.get("ended") else r["ltime"] if a.log_times else r["rtime"]
                if when:
                    finished.append(when)
            continue
        if w.get("state") == "done":
            state[i], why[i] = "failed", "was done, and the result is gone"
        elif r["exit"] is not None:
            state[i], why[i] = "failed", f"exit {r['exit']}, no result"
        elif r["log"] is None:
            state[i] = "not started"
        elif err_re.search(text):
            state[i], why[i] = "failed", err_re.search(text).group(0)
        elif r["ltime"] is not None and (now - r["ltime"]) <= stall:
            state[i] = "running"
        else:
            quiet = f"quiet {minutes(now, r['ltime'])}" if r["ltime"] else "no time in the log"
            state[i], why[i] = "silent", (why.get(i, "") + ", " if i in why else "") + quiet
    finished.sort()
    return {"state": state, "why": why, "finished": finished, "seen": seen, "by": {s: [i for i in ids if state[i] == s] for s in STATES}}


def last_words(log: list[str] | None) -> str:
    """The last line the job itself printed, not the lines run_job.py puts around it."""
    return next((x.strip()[-160:] for x in reversed(log or []) if x.strip() and not re.match(r"[\d-]{10} [\d:]{8} (start|end) ", x)), "")


def from_records(b: dict, now: datetime) -> list[str]:
    """What the records add: how long a job takes, how much memory, and whether all read the same files."""
    done = [r["rec"] for i, r in b["seen"].items() if b["state"][i] == "done" and r["rec"].get("seconds") is not None]
    out = []
    if done:
        took = sorted(r["seconds"] for r in done)
        peak = [r["peak_mb"] for r in done if r.get("peak_mb")]
        out.append(f"a finished job took {lasting(statistics.median(took))} (middle), {lasting(took[-1])} at most" + (f"; peak memory up to {max(peak):,.0f} MB" if peak else ""))
    versions: dict[str, dict[str, list[str]]] = {}
    for i, r in b["seen"].items():
        for f, sha in (r["rec"].get("uses") or {}).items():
            if b["state"][i] in ("done", "running"):
                versions.setdefault(f, {}).setdefault(sha, []).append(i)
    for f, by in versions.items():
        if len(by) > 1:
            out.append(f"look: the jobs did not all read the same {f}: " + ", ".join(f"{len(v)} read {sha} ({v[0]}{' ...' if len(v) > 1 else ''})" for sha, v in by.items()))
    return out


def watch_alive(path: str, now: datetime) -> str:
    """Does the watch that writes this file still look?"""
    try:
        text = Path(path).read_text().strip()
        last, every = parse_time(text[:19]), float(re.search(r"every ([\d.]+) min", text).group(1))
    except (OSError, ValueError, AttributeError):
        return f"watch: no sign of one in {path}"
    if text.endswith("ended"):
        return f"watch: ended at {last:%H:%M}, when the batch did"
    age = (now - last).total_seconds() / 60
    return f"watch: last looked {age:.0f} min ago" + (f", and it should look every {every:g} min: it is dead, start it again" if age > 2 * every + 1 else "")


def report(a: argparse.Namespace, ids: list[str], now: datetime) -> int:
    b = look(a, ids, now)
    by, why, finished = b["by"], b["why"], b["finished"]
    if a.only:
        wanted = [s.strip().replace("_", " ") for s in a.only.split(",")]
        if any(s not in STATES for s in wanted):
            print(f"batch_status: states are {', '.join(STATES)}", file=sys.stderr)
            return 2
        for i in ids:
            if b["state"][i] in wanted:
                print(i)
        return 0 if len(by["done"]) == len(ids) else 1

    print(f"batch: {len(ids)} jobs, read at {now:%Y-%m-%d %H:%M}")
    for s in STATES:
        names = by[s]
        shown = ""
        if s not in ("done", "not started") and names:
            shown = "   " + "  ".join(f"{i} ({why[i]})" if i in why else i for i in names[:8])
            shown += f"  +{len(names) - 8} more" if len(names) > 8 else ""
        print(f"  {s:<12}{len(names):>4}{shown}")
    if by["failed"] and a.logs:
        print("last words of the failed ones:")
        for i in by["failed"][:8]:
            print(f"  {i}: {last_words(b['seen'][i]['log']) or '(the log is empty)'}")
    if a.records:
        for line in from_records(b, now):
            print(line)
        if (Path(a.records) / "STOP").exists():
            print(f"{Path(a.records) / 'STOP'} is there: no launcher starts another job until it is removed")
    if a.alive:
        print(watch_alive(a.alive, now))

    left = len(ids) - len(by["done"])
    if left == 0:
        print("every job has a result of sound size")
        return 0
    redo = len(by["silent"]) + len(by["short"]) + len(by["failed"])
    print(f"left: {left} (not started {len(by['not started'])}, running {len(by['running'])}, "
          f"{redo} to run again if the silent, short and failed ones are redone)")
    if len(finished) < 3:
        print("rate: fewer than three finished jobs with a time, so no rate and no estimate")
        return 1
    span = (finished[-1] - finished[0]).total_seconds() / 3600
    overall = (len(finished) - 1) / span if span > 0 else 0.0
    window = (now - finished[0]).total_seconds() / 3600 / 3
    recent_n = sum(1 for t in finished if now - t <= timedelta(hours=window))
    since_last = (now - finished[-1]).total_seconds() / 3600
    if span * 3600 < 60 or window <= 0:
        print("rate: all jobs that are done ended within a minute, too short a time for an estimate" if a.records else
              "rate: the finished jobs all carry nearly the same time (were the files copied? try --log-times), so no estimate")
        return 1
    use, label = overall, "the rate since the first completion"
    if recent_n >= 3:
        use, label = recent_n / window, f"the rate of the last {hours(window)}"
    print(f"rate: {recent_n / window:.1f} per hour over the last {hours(window)} ({recent_n} finished), "
          f"{overall:.1f} per hour since the first completion")
    if not by["running"]:
        print("estimate: none, because nothing looks active; the batch is stopped or its logs are elsewhere")
    else:
        more = left / use
        print(f"estimate: about {hours(more)} more at {label}, near {(now + timedelta(hours=more)).astimezone():%Y-%m-%d %H:%M}, "
              f"if the jobs to come are like those done")
        gaps = [(b - c).total_seconds() / 3600 for c, b in zip(finished, finished[1:])]
        if since_last > 3 * max(statistics.median(gaps), 1 / 60):
            print(f"  but nothing has finished for {hours(since_last)}, far longer than the usual gap: check that work goes on")
    return 1



def watch(a: argparse.Namespace, ids: list[str]) -> int:
    told: set[str] = set()
    last_move, moved, idle, empty = datetime.now().astimezone(), None, 0, 0
    mine, quiet_since = f"{socket.gethostname()}:{os.getpid()}", time.monotonic()

    def say(key: str, text: str) -> int:
        if key in told:
            return 0
        told.add(key)
        print(f"{datetime.now():%m-%d %H:%M} {text}", flush=True)
        return 1

    n = 0
    while True:
        n, now, events, over = n + 1, datetime.now().astimezone(), 0, False
        try:
            os.getcwd()
        except FileNotFoundError:
            print(f"{now:%m-%d %H:%M} the folder of the batch was deleted, this watch ends", flush=True)
            return 1
        try:
            if a.alive and n > 1 and Path(a.alive).exists() and mine not in Path(a.alive).read_text():
                print(f"{now:%m-%d %H:%M} another watch writes {a.alive} now, this one ends", flush=True)
                return 1
            b = look(a, ids, now)
            by, why = b["by"], b["why"]
            if n == 1:
                print(f"{now:%m-%d %H:%M} watching {len(ids)} jobs every {a.watch:g} min: " + ", ".join(f"{len(by[s])} {s}" for s in STATES if by[s]), flush=True)
            for s, word in (("failed", "FAILED"), ("short", "SHORT RESULT")):
                for i in by[s]:
                    tail = last_words(b["seen"][i]["log"]) if s == "failed" else ""
                    events += say(f"{s} {i} {b['seen'][i]['rec'].get('started')}", f"{word} {i} ({why[i]})" + (f": {tail}" if tail else ""))
            took = [r["rec"]["seconds"] for i, r in b["seen"].items() if b["state"][i] == "done" and r["rec"].get("seconds")]
            for i in by["silent"]:
                if "paused" in why[i]:
                    events += say(f"paused {i}", f"PAUSED {i}: {why[i]}")
            for i in by["running"] if len(took) >= 3 else ():
                begun = b["seen"][i]["rec"].get("started")
                if begun and (now - parse_time(begun)).total_seconds() > max(60, a.slow * statistics.median(took)):
                    events += say(f"slow {i} {begun}", f"SLOW {i}: {minutes(now, parse_time(begun))} so far, the finished ones usually took {lasting(statistics.median(took))}")
            # Has anything moved since the last look: a state, a log, a result?
            sign = (tuple(b["state"][i] for i in ids), max((r["ltime"] for r in b["seen"].values() if r["ltime"]), default=None))
            if sign != moved:
                moved, last_move = sign, now
                told.discard("stalled")
            busy, waiting = len(by["running"]) + len(by["silent"]), len(by["not started"])
            stop = bool(a.records) and (Path(a.records) / "STOP").exists()
            if busy and now - last_move > timedelta(minutes=a.stall_minutes):
                events += say("stalled", f"STALLED: no log, result or state has changed for {minutes(now, last_move)}; {busy} jobs look alive: {', '.join((by['running'] + by['silent'])[:6])}")
            try:
                places = int((Path(a.records) / "PLACES").read_text())          # changed while the batch runs, see run_job.py
            except (OSError, ValueError, TypeError):
                places = a.places
            idle = idle + 1 if a.places and waiting and not stop and len(by["running"]) < places else 0
            if idle == 3:
                events += say(f"idle {len(by['running'])}", f"IDLE: {len(by['running'])} of {places} places in use while {waiting} jobs wait")
            empty = empty + 1 if not by["running"] and not (a.records and by["silent"]) else 0
            quiet_since = time.monotonic() if empty <= 1 else quiet_since
            if empty and not waiting and not by["silent"]:
                over = True
            elif empty >= 2 and time.monotonic() - quiet_since > 6:      # a launcher started together with the watch needs a moment
                over = True
            if over:
                bad = [i for s in ("failed", "short", "silent") for i in by[s]]
                word = "ENDED" if not waiting else "STOPPED as asked" if stop else "STOPPED: nothing runs although jobs are left (is the launcher gone?)"
                events += say("over", f"{word}. {len(by['done'])} of {len(ids)} done" + (f", {len(bad)} not sound: {', '.join(bad[:8])}{' ...' if len(bad) > 8 else ''}" if bad else "")
                              + (f", {waiting} never started" if waiting else ""))
            if a.alive:
                tmp = Path(f"{a.alive}.{os.getpid()}")
                tmp.write_text(f"{now:%Y-%m-%d %H:%M:%S} look {n}, every {a.watch:g} min, by {mine}: " + ", ".join(f"{len(by[s])} {s}" for s in STATES) + (", ended" if over else "") + "\n")
                os.replace(tmp, a.alive)
            if over:
                return 0 if len(by["done"]) == len(ids) else 1
        except Exception as e:                     # a watch that dies of a surprise leaves a silence that looks like health
            events += say(f"error {type(e).__name__} {e}", f"WATCH ERROR, still watching: {type(e).__name__}: {e}")
        if over or events and a.until_event and n > 1:          # over: also when only the sign of life could not be written
            return 1
        time.sleep(a.watch * 60)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--jobs", required=True)
    ap.add_argument("--results", required=True, help="pattern with {id}")
    ap.add_argument("--logs", help="pattern with {id}")
    ap.add_argument("--records", help="folder of the records written by run_job.py")
    ap.add_argument("--joblog", help="job log of GNU parallel")
    ap.add_argument("--min-bytes", type=int)
    ap.add_argument("--min-lines", type=int)
    ap.add_argument("--short-ratio", type=float, default=0.5)
    ap.add_argument("--done-pattern")
    ap.add_argument("--error-pattern", default=ERRORS)
    ap.add_argument("--stall-minutes", type=float, default=30)
    ap.add_argument("--log-times", action="store_true")
    ap.add_argument("--now")
    ap.add_argument("--list", dest="only", help="print only the names in these states, for example failed,short")
    ap.add_argument("--watch", type=float, metavar="MINUTES", help="stay, look this often, speak only when something happened")
    ap.add_argument("--until-event", action="store_true", help="with --watch: end at the first event")
    ap.add_argument("--alive", metavar="FILE", help="sign of life of the watch: written by --watch, read without it")
    ap.add_argument("--places", type=int, help="with --watch: how many jobs should run at once")
    ap.add_argument("--slow", type=float, default=3, help="with --watch: a job this many times longer than usual is named (3)")
    a = ap.parse_args()

    try:
        ids = [ln.split()[0] for ln in Path(a.jobs).read_text(encoding="utf-8-sig").splitlines()
               if ln.strip() and not ln.lstrip().startswith("#")]
        now = parse_time(a.now) if a.now else datetime.now().astimezone()
        for pattern in (a.error_pattern, a.done_pattern):
            re.compile(pattern or "")
        if a.joblog:
            read_joblog(Path(a.joblog))
    except (OSError, ValueError, re.error) as e:
        print(f"batch_status: {e}", file=sys.stderr)
        return 2
    if not ids or "{id}" not in a.results or (a.logs and "{id}" not in a.logs):
        print("batch_status: no jobs in the list, or a pattern without {id}", file=sys.stderr)
        return 2
    if len(set(ids)) != len(ids):
        print("batch_status: the job list names a job twice", file=sys.stderr)
        return 2
    if a.log_times and not a.logs:
        print("batch_status: --log-times needs --logs", file=sys.stderr)
        return 2
    return watch(a, ids) if a.watch else report(a, ids, now)


if __name__ == "__main__":
    raise SystemExit(main())
