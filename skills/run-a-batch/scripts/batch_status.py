#!/usr/bin/env python3
"""Say where a batch of jobs stands, from its list of jobs, its result files and its logs.

Usage:
    python3 batch_status.py --jobs jobs.txt --results 'out/{id}.csv' --logs 'logs/{id}.log'
    python3 batch_status.py --jobs jobs.txt --results 'out/{id}/summary.json' --min-bytes 200 --stall-minutes 45
    python3 batch_status.py --jobs jobs.txt --results 'out/{id}.csv' --logs 'logs/{id}.log' --log-times --now '2026-03-12 14:20'
    python3 batch_status.py --jobs jobs.txt --results 'out/{id}.csv' --joblog parallel.log --list failed,short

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

Then it prints the measured rate of completion, over the whole batch and over the last third of the time
since the first completion, and what that gives for the end if everything not done is run (again).
--list STATES prints only the names in those states, one per line, to feed a rerun.
Exit status: 0 when every job is done, 1 when not, 2 when the input cannot be read.

What it cannot tell you: whether a silent job is dead, stopped or only in a long quiet phase (look at the
process on the machine where it runs, and compare with how long such a job normally takes); whether a
running job will succeed; whether a result is right, since it looks at size only; and whether somebody
else is running the same jobs. The estimate assumes the recent rate holds and says nothing useful when
the jobs still to come are longer than those already done.
"""
from __future__ import annotations

import argparse
import re
import statistics
import sys
from datetime import datetime, timedelta
from pathlib import Path

STATES = ["done", "running", "silent", "short", "failed", "not started"]
ERRORS = r"Traceback|\b[Ee]rror\b|ERROR|Exception|Killed|Segmentation fault|[Oo]ut of memory|No space left"
STAMP = re.compile(r"^\[?(\d{4}-\d{2}-\d{2})[ T](\d{2}:\d{2}(?::\d{2})?)")


def parse_time(text: str) -> datetime:
    text = text.strip().replace("T", " ")
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"):
        try:
            return datetime.strptime(text, fmt)
        except ValueError:
            pass
    raise ValueError(f"cannot read the time {text!r}; write it as 2026-03-12 14:20")


def last_stamp(lines: list[str]) -> datetime | None:
    for line in reversed(lines):
        m = STAMP.match(line)
        if m:
            return parse_time(f"{m.group(1)} {m.group(2)}")
    return None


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


def main() -> int:
    ap = argparse.ArgumentParser(description="Where a batch stands, from job list, results and logs.")
    ap.add_argument("--jobs", required=True)
    ap.add_argument("--results", required=True, help="pattern with {id}")
    ap.add_argument("--logs", help="pattern with {id}")
    ap.add_argument("--joblog")
    ap.add_argument("--min-bytes", type=int)
    ap.add_argument("--min-lines", type=int)
    ap.add_argument("--short-ratio", type=float, default=0.5)
    ap.add_argument("--done-pattern")
    ap.add_argument("--error-pattern", default=ERRORS)
    ap.add_argument("--stall-minutes", type=float, default=30)
    ap.add_argument("--log-times", action="store_true")
    ap.add_argument("--now")
    ap.add_argument("--list", dest="only")
    a = ap.parse_args()

    try:
        ids = [ln.split()[0] for ln in Path(a.jobs).read_text(encoding="utf-8").splitlines()
               if ln.strip() and not ln.lstrip().startswith("#")]
        now = parse_time(a.now) if a.now else datetime.now()
        exits = read_joblog(Path(a.joblog)) if a.joblog else {}
        err_re = re.compile(a.error_pattern)
        done_re = re.compile(a.done_pattern) if a.done_pattern else None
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

    # First pass: what is on disk for each job.
    seen = {}
    for n, i in enumerate(ids, 1):
        res, log = Path(a.results.replace("{id}", i)), Path(a.logs.replace("{id}", i)) if a.logs else None
        rec = {"size": None, "lines": None, "rtime": None, "log": None, "ltime": None, "exit": exits.get(n)}
        if res.is_file():
            data = res.read_bytes()
            rec["size"], rec["lines"] = len(data), data.count(b"\n") + (1 if data and not data.endswith(b"\n") else 0)
            rec["rtime"] = datetime.fromtimestamp(res.stat().st_mtime)
        if log is not None and log.is_file():
            lines = log.read_text(encoding="utf-8", errors="replace").splitlines()
            rec["log"] = lines
            rec["ltime"] = last_stamp(lines) if a.log_times else datetime.fromtimestamp(log.stat().st_mtime)
        seen[i] = rec

    sizes = [r["size"] for r in seen.values() if r["size"] is not None]
    floor = None
    if a.min_bytes is None and a.min_lines is None and a.short_ratio > 0 and len(sizes) >= 5:
        floor = a.short_ratio * statistics.median(sizes)

    state, why, finished = {}, {}, []
    for i in ids:
        r = seen[i]
        text = "\n".join(r["log"][-50:]) if r["log"] else ""
        has = r["size"] is not None
        if has and done_re and not (r["log"] and done_re.search("\n".join(r["log"]))):
            has, why[i] = False, "partial result"
        if has:
            if a.min_bytes is not None and r["size"] < a.min_bytes:
                state[i], why[i] = "short", f"{r['size']} bytes, limit {a.min_bytes}"
            elif a.min_lines is not None and r["lines"] < a.min_lines:
                state[i], why[i] = "short", f"{r['lines']} lines, limit {a.min_lines}"
            elif floor is not None and r["size"] < floor:
                state[i], why[i] = "short", f"{r['size']} bytes, median {statistics.median(sizes):.0f}"
            elif r["exit"]:
                state[i], why[i] = "failed", f"result present but exit {r['exit']}"
            else:
                state[i] = "done"
                t = r["ltime"] if a.log_times else r["rtime"]
                if t:
                    finished.append(t)
            continue
        if r["exit"] is not None:
            state[i], why[i] = "failed", f"exit {r['exit']}, no result"
        elif r["log"] is None:
            state[i] = "not started"
        elif err_re.search(text):
            state[i], why[i] = "failed", err_re.search(text).group(0)
        elif r["ltime"] is not None and (now - r["ltime"]) <= timedelta(minutes=a.stall_minutes):
            state[i] = "running"
        else:
            quiet = f"quiet {(now - r['ltime']).total_seconds() / 60:.0f} min" if r["ltime"] else "no time in the log"
            state[i], why[i] = "silent", (why.get(i, "") + ", " if i in why else "") + quiet

    by = {s: [i for i in ids if state[i] == s] for s in STATES}
    if a.only:
        wanted = [s.strip().replace("_", " ") for s in a.only.split(",")]
        if any(s not in STATES for s in wanted):
            print(f"batch_status: states are {', '.join(STATES)}", file=sys.stderr)
            return 2
        for i in ids:
            if state[i] in wanted:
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

    left = len(ids) - len(by["done"])
    if left == 0:
        print("every job has a result of sound size")
        return 0
    redo = len(by["silent"]) + len(by["short"]) + len(by["failed"])
    print(f"left: {left} (not started {len(by['not started'])}, running {len(by['running'])}, "
          f"{redo} to run again if the silent, short and failed ones are redone)")
    finished.sort()
    if len(finished) < 3:
        print("rate: fewer than three finished jobs with a time, so no rate and no estimate")
        return 1
    span = (finished[-1] - finished[0]).total_seconds() / 3600
    overall = (len(finished) - 1) / span if span > 0 else 0.0
    window = (now - finished[0]).total_seconds() / 3600 / 3
    recent_n = sum(1 for t in finished if now - t <= timedelta(hours=window))
    since_last = (now - finished[-1]).total_seconds() / 3600
    if span * 3600 < 60 or window <= 0:
        print("rate: the finished jobs all carry nearly the same time (were the files copied? try --log-times), so no estimate")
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
        print(f"estimate: about {hours(more)} more at {label}, near {now + timedelta(hours=more):%Y-%m-%d %H:%M}, "
              f"if the jobs to come are like those done")
        gaps = [(b - c).total_seconds() / 3600 for c, b in zip(finished, finished[1:])]
        if since_last > 3 * max(statistics.median(gaps), 1 / 60):
            print(f"  but nothing has finished for {hours(since_last)}, far longer than the usual gap: check that work goes on")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
