#!/usr/bin/env python3
"""Look for quiet faults in the saved output of a model: tables that opened without an error and look plausible.

    model_checks.py sweep    daily.csv --unit garden --time day
    model_checks.py sweep    inflow.csv --time hour --wide                  # every other column is one series
    model_checks.py balance  daily.csv --unit garden --time day --balance "rain_in = used + overflow + leak + change(store)"
    model_checks.py arrived  base/daily.csv dry/daily.csv --unit garden --time day --from 152 --to 243
    model_checks.py winner   results.csv --per garden --option tank --by cost --job dry_days

A series is one unit followed through time (one garden, one patient, one machine). --unit can be repeated:
the columns together name the series. --time orders the steps and can be repeated (--time year --time month);
without it the order of the rows is used.
Tables are CSV. Export other formats first (one line in pandas).

sweep needs no idea of what is wrong. It compares every series with the others in the same column and shows
    blanks; a series that never changes, or is 0 throughout, while the others vary; one value held far longer
    than the others ever hold one; series that are copies of each other, exactly or up to a factor; a column
    whose values come in blocks (one daily number written 24 times); negative values in few series only;
    with --bounds "store:0:capacity" values outside the limits, and limits that are never reached.
balance checks at every step of every series that what goes in comes out, is kept or is lost. change(x) is x
    minus x of the step before. Where it fails it says how much, from when, and whether the gap equals one of
    the columns or falls on the rows with one label, which often names the cause. Gaps no larger than what the
    rounding of the numbers in the file can make are counted apart, so that they do not hide the others.
arrived compares two runs, without and with a change: which series and columns moved, which did not, and
    whether something moved before the change begins (then the runs differ in something else too, such as
    other random draws).
winner recomputes who wins each case, counts the ties that the order of the rows decided, compares the winner
    with the others on the job it has to do (--job, a column where less is better, or --job-max), and shows how
    the choice turns when a level of the job is demanded.

Status: 0 when nothing was found to look at, 1 when something was, 2 when a table or an option cannot be used.
What it finds are places to open, not errors: a store can really be empty for half a year.
What it cannot tell you: whether an input means what the model takes it for, what the model leaves out, whether
the rules are right, and faults that all series share. Passing says only that these faults are not in this file.
Only the standard library is used; tables are held in memory (about 10 s for a million cells).
"""
from __future__ import annotations

import argparse
import csv
import math
import re
import statistics
import sys
from collections import Counter, defaultdict

csv.field_size_limit(1 << 30)


class Unusable(Exception):
    pass


def number(text: str) -> float | None:
    try:
        v = float(text)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def read(path: str, wide_time: str | None = None, wide: bool = False) -> tuple[list[str], list[dict]]:
    with open(path, newline="", encoding="utf-8-sig") as f:
        start = f.readline()
        f.seek(0)
        sep = max(",;\t|", key=lambda d: len(next(csv.reader([start], delimiter=d), [])))
        reader = csv.reader(f, delimiter=sep)
        head = [h.strip() for h in next(reader, [])]
        if len(set(head)) < len(head) or not head:
            raise Unusable(f"{path}: the header is empty or names a column twice")
        rows = []
        for r in reader:
            if r:
                if len(r) != len(head):
                    raise Unusable(f"{path}: line {reader.line_num} has {len(r)} cells, the header has {len(head)}")
                rows.append(dict(zip(head, (c.strip() for c in r))))
    if not rows:
        raise Unusable(f"{path}: no rows")
    if wide:
        time = wide_time
        if time and time not in head:
            raise Unusable(f"{path}: no column {time!r}")
        rows = [{"series": h, "step": r[time] if time else str(i), "value": r[h]} for h in head if h != time for i, r in enumerate(rows)]
        head = ["series", "step", "value"]
    return head, rows


def one_time(path: str, head: list[str], rows: list[dict], time: list[str] | None) -> str | None:
    """Several time columns (year, month) become one that sorts right: the parts, and an order beside them."""
    if not time:
        return None
    need(path, head, time)
    if len(time) == 1:
        return time[0]
    for r in rows:
        r[STEP] = " / ".join(r[t] for t in time)
        r[STEP, "order"] = tuple(order(r[t]) for t in time)
    return STEP


STEP = "step "      # with a space at the end, which no column of a table can have here, so it never hides one that is called step


def need(path: str, head: list[str], cols) -> None:
    for c in cols:
        if c and c not in head:
            raise Unusable(f"{path}: no column {c!r}; it has {', '.join(head[:30])}")


def one(time: list[str] | None, wide: bool) -> str | None:
    if wide and time and len(time) > 1:
        raise Unusable("--wide takes one --time column")
    return time[0] if time else None


def order(text: str):
    """Numbers by value. Text by its parts, so that Day 2 stands before Day 10 and 2026-1-5 before 2026-1-12."""
    v = number(text)
    return (0, v, ()) if v is not None else (1, 0.0, tuple((0, int(p), "") if p.isdecimal() else (1, 0, p) for p in re.split(r"(\d+)", text)))


def series(rows: list[dict], unit: list[str], time: str | None) -> dict[tuple, list[dict]]:
    out: dict[tuple, list[dict]] = defaultdict(list)
    for r in rows:
        out[tuple(r[u] for u in unit)].append(r)
    if time:
        noted = False
        for k, v in out.items():
            before = [r[time] for r in v]
            v.sort(key=lambda r: r.get((time, "order")) or order(r[time]))
            if not noted and time != STEP and number(before[0]) is None and not re.match(r"\d{4}-", before[0]) and before != [r[time] for r in v]:
                noted = True
                print(f"note: the steps in {time} are text and were put in the order {few([r[time] for r in v], 6)}, which is not that of the file. "
                      "If it is not their order in time, write them as numbers or as 2026-01-31.")
            if len({r[time] for r in v}) < len(v):
                x, y = next((x, y) for x, y in zip(v, v[1:]) if x[time] == y[time])
                differ = [c for c in x if isinstance(c, str) and c not in (*unit, time) and x[c] != y[c]]
                text = [c for c in differ if number(x[c]) is None]
                raise Unusable(f"series {name(k)} has two rows for {time} {x[time]}. Name another --unit column, so that each series has one row per step"
                               + (f"; the two rows differ in {', '.join((text or differ)[:6])}" if differ else "; the two rows are the same") + ".")
    EVERY[:] = list(out)
    return dict(out)


def name(k: tuple) -> str:
    return " / ".join(k) if k else "(the whole table)"


EVERY: list[tuple] = []      # all series of the table, set by series(); lets few() say "Rowan" for "large / Rowan, medium / Rowan, small / Rowan"


def squeeze(keys: list[tuple]) -> list[tuple]:
    """Leave out a part of the names when the list holds every value of it."""
    if not keys or not EVERY or len(keys) == len(EVERY) or len(EVERY[0]) < 2:
        return keys
    for i in range(len(EVERY[0])):
        cut = lambda k: k[:i] + k[i + 1:]
        have, all_of = Counter(map(cut, keys)), Counter(map(cut, EVERY))
        if len(keys) > len(have) and all(have[k] == all_of[k] for k in have):
            return list(dict.fromkeys(map(cut, keys)))
    return keys


def few(keys, n: int = 5) -> str:
    keys = list(keys)
    if keys and isinstance(keys[0], tuple):
        keys = squeeze(keys)
    keys = [name(k) if isinstance(k, tuple) else str(k) for k in keys]
    return ", ".join(keys[:n]) + (f" and {len(keys) - n} more" if len(keys) > n else "")


def runs(v: list) -> list[tuple[int, int]]:
    """(start, length) of each stretch of one repeated value."""
    out, i = [], 0
    while i < len(v):
        j = i
        while j + 1 < len(v) and v[j + 1] == v[i]:
            j += 1
        out.append((i, j - i + 1))
        i = j + 1
    return out


def number_columns(head: list[str], rows: list[dict], skip) -> list[str]:
    out = []
    for c in head:
        if c in skip:
            continue
        filled = [r[c] for r in rows if r[c]]
        filled = filled[:: max(1, len(filled) // 5000)]
        if filled and sum(number(x) is not None for x in filled) >= 0.5 * len(filled):
            out.append(c)
    return out


# ------------------------------------------------------------------ sweep
def sweep(a) -> int:
    head, rows = read(a.table, one(a.time, a.wide), a.wide)
    unit, time = (["series"], "step") if a.wide else (a.unit or [], one_time(a.table, head, rows, a.time))
    need(a.table, head, unit)
    S = series(rows, unit, time)
    cols = [c for c in number_columns(head, rows, {*unit, *(a.time or []), time}) if not a.column or c in a.column]
    if a.column:
        need(a.table, head, a.column)
    if not cols:
        raise Unusable(f"{a.table}: no column to look at holds numbers in plain form (3.5, not 3,5 or 1,200)")
    print(f"sweep: {a.table}, {len(rows)} rows, {len(S)} series, {min(map(len, S.values()))} to {max(map(len, S.values()))} steps, {len(cols)} columns with numbers")
    if len(S) == 1:
        print("only one series: there are no others to compare it with, so only blanks and bounds are checked (name the units with --unit, or --wide)")
    left_out = [c for c in head if c not in {*cols, *unit, *(a.time or []), time}]
    if left_out and not a.column:
        print(f"not looked at, since most cells are no plain numbers: {few(left_out, 12)}")
    label = lambda r, i: r[i][time] if time else f"row {i + 1}"
    quiet, look, blanks = [], 0, defaultdict(list)
    for c in cols:
        said = []
        V = {k: [number(r[c]) for r in v] for k, v in S.items()}
        blank = {k: sum(x is None for x in v) for k, v in V.items()}
        if any(blank.values()):
            blanks[tuple(k for k, n in blank.items() if n), sum(blank.values())].append(c)
        full = {k: v for k, v in V.items() if blank[k] <= len(v) / 2}      # the rest is judged by its blanks only
        there = {k: [x for x in v if x is not None] for k, v in full.items()}
        R = {k: [(i, n) for i, n in runs(v) if v[i] is not None] for k, v in full.items()}
        flat = [k for k, v in there.items() if len(v) > 1 and len(set(v)) == 1]
        still = set(flat)
        vary = [k for k in full if k not in still]
        if len(flat) > len(full) / 2:
            if vary:
                said.append(f"(for information) changes only in {len(vary)} of {len(full)} series: {few(vary)}")
        elif flat and vary:
            zero = [k for k in flat if there[k][0] == 0]
            if zero:
                said.append(f"0 at every step in {len(zero)} of {len(full)} series, the others vary: {few(zero)}. A real zero, or data that were missing?")
            rest = [k for k in flat if there[k][0] != 0]
            if rest:
                said.append(f"never changes in {len(rest)} of {len(full)} series, the others vary: " + few([f"{name(k)} = {there[k][0]:g}" for k in rest]))
        # One value held far longer than the other series ever hold one.
        if len(vary) >= 3:
            longest = {k: max(R[k], key=lambda r: r[1]) for k in vary}
            usual = statistics.median(n for _, n in longest.values())
            odd = [k for k in vary if longest[k][1] >= max(5, 4 * usual) and longest[k][1] >= 0.05 * len(full[k])]
            if odd and len(odd) <= len(vary) / 2:
                alike = defaultdict(list)
                for k in odd:
                    i, n = longest[k]
                    alike[(-n, i, full[k][i], label(S[k], i), label(S[k], i + n - 1))].append(k)
                shown = [f"{few(ks)} at {v:g} for {-n} steps, {x} to {y}" for (n, _, v, x, y), ks in sorted(alike.items(), key=lambda x: x[0][:2])]
                said.append(f"one value held far longer in {len(odd)} of {len(vary)} series than in the others (whose longest stretch is usually {usual:g} steps): "
                            + "; ".join(shown[:4]) + (f"; and {len(shown) - 4} more" if len(shown) > 4 else "") + ". Real, or data that were missing?")
            # Blocks: nearly all stretches have one length above 1.
            lengths = Counter(n for k in vary for _, n in R[k][1:-1])
            if lengths:
                size, hits = max(lengths.items(), key=lambda x: x[0] * x[1])
                if size > 1 and hits >= 4 * len(vary) and hits * size >= 0.9 * sum(n * m for n, m in lengths.items()):
                    said.append(f"the values come in blocks of {size} equal steps: the column is finer than its source. What split it?")
        # Copies, exact or up to a factor.
        rich = [k for k in vary if len(set(there[k])) >= 8]      # counts of days and the like coincide by themselves
        if len(rich) >= 2:
            same, scaled = defaultdict(list), defaultdict(list)
            for k in rich:
                v = full[k]
                same[tuple(v)].append(k)
                big = max(there[k], key=abs)
                scaled[tuple("" if x is None else f"{x / big:.7g}" for x in v)].append(k)
            groups = [g for g in same.values() if len(g) > 1]
            if groups:
                free = [u for i, u in enumerate(unit) if len(unit) > 1 and len(groups) == len(same)
                        and all(len({k[:i] + k[i + 1:] for k in g}) == 1 for g in groups)]
                if free:
                    said.append(f"(for information) the same for every {free[0]}")
                elif sum(map(len, groups)) == len(rich):
                    said.append(f"(for information) {len(rich)} series, but only {len(groups)} different ones: each is shared, for example by {few(max(groups, key=len))}")
                else:
                    said.append(f"{sum(map(len, groups))} of {len(rich)} series are exact copies of another one, in {len(groups)} groups, for example {few(max(groups, key=len))}. Should they differ?")
            only = [g for g in scaled.values() if len({tuple(full[k]) for k in g}) > 1]
            if only:
                n, big = sum(map(len, only)), max(only, key=len)
                if n == len(rich):
                    said.append(f"(for information) all series are a few shapes times a factor: {len(only)} shapes for {n} series")
                else:
                    said.append(f"{n} of {len(rich)} series are another series times a factor, in {len(only)} groups, for example {few(big)}. Measured one by one, or borrowed from one of them?")
        neg = [k for k, v in there.items() if v and min(v) < -1e-9 * max(map(abs, v))]      # not the dust of rounding
        if neg and len(neg) < len(full) / 2:
            worst = min(neg, key=lambda k: min(there[k]))
            said.append(f"negative in {len(neg)} of {len(full)} series, lowest {min(there[worst]):g} in {name(worst)}: {few(neg)}")
        real = [s for s in said if not s.startswith("(for")]
        look += len(real)
        if said:
            print(f"\n{c}")
            for s in said:
                print("  " + ("look: " if not s.startswith("(for") else "") + s)
        else:
            quiet.append(c) if not any(c in w for w in blanks.values()) else None
    if blanks:
        print("\nblank or unreadable cells")
        for (some, n), where in blanks.items():
            look += 1
            print(f"  look: {n} in {len(some)} of {len(S)} series, in {', '.join(where)}: {few(some)}. What does the next step make of them?")
    for b in a.bounds or []:
        look += bounds(b, S, a.table, head, label)
    if quiet:
        print(f"\nnothing odd found in: {', '.join(quiet[:20])}{f' and {len(quiet) - 20} more' if len(quiet) > 20 else ''}")
    print(f"\n{look} things to look at. Compared were the series with each other, so a fault that all of them share does not show here.")
    return int(look > 0)


def bounds(spec: str, S: dict, path: str, head: list[str], label) -> int:
    parts = spec.split(":")
    if len(parts) != 3:
        raise Unusable(f"--bounds {spec!r}: write column:low:high, where low and high are numbers or columns, or empty")
    c, low, high = parts
    need(path, head, [c, *(x for x in (low, high) if x and number(x) is None)])
    out = {"below": Counter(), "above": Counter()}
    reached, worst, seen = {"low": 0, "high": 0}, (0.0, ""), 0
    for k, v in S.items():
        for i, r in enumerate(v):
            x = number(r[c])
            if x is None:
                continue
            seen += 1
            for side, lim, sign, word in (("low", low, -1, "below"), ("high", high, 1, "above")):
                y = None if not lim else number(lim) if number(lim) is not None else number(r[lim])
                if y is None:
                    continue
                over = sign * (x - y)
                eps = 1e-9 * max(1.0, abs(y))
                reached[side] += abs(over) <= max(eps, 1e-6 * abs(y))
                if over > max(eps, 1e-6 * abs(y)):
                    out[word][k] += 1
                    worst = max(worst, (over, f"{name(k)} at {label(v, i)}: {c} {x:g}, limit {y:g}"))
    if not seen:
        raise Unusable(f"--bounds {spec!r}: no cell of {c!r} is a number")
    n = sum(sum(x.values()) for x in out.values())
    print(f"\n{c} between {low or '(open)'} and {high or '(open)'}")
    if n:
        print(f"  look: outside in {n} of {seen} rows ({', '.join(f'{w}: {few(list(x))}' for w, x in out.items() if x)}); furthest {worst[1]}")
    for side, lim in (("low", low), ("high", high)):
        if lim:
            print(f"  at the {side} limit in {reached[side]} rows" + ("" if reached[side] else ". It never binds here: does it do anything?"))
    return int(n > 0)


# ------------------------------------------------------------------ balance
TERM = re.compile(r"\s*([+-]?)\s*(?:(\d+(?:\.\d+)?)\s*\*\s*)?(?:change\(([^()]+)\)|([^+\-*=()]+))")


def terms(side: str) -> list[tuple[float, str, bool]]:
    out, at = [], 0
    while side[at:].strip():
        m = TERM.match(side, at)
        if not m:
            raise Unusable(f"--balance: cannot read {side[at:]!r}. Write it as  in = out + 0.1*other + change(store)")
        what = (m.group(3) or m.group(4)).strip()
        out.append(((-1.0 if m.group(1) == "-" else 1.0) * float(m.group(2) or 1), what, bool(m.group(3))))
        at = m.end()
    return out


def last_digit(rows: list[dict], c: str):
    """How far a number of this column can be from what was rounded, judged from the digits the column is written with. Whole numbers are exact."""
    decimals = digits = 0
    for r in rows:
        m = re.fullmatch(r"[+-]?(\d*)(?:\.(\d*))?(?:[eE]([+-]?\d+))?", r[c])
        if m and (m.group(2) or m.group(3)):
            decimals = max(decimals, len(m.group(2) or "") - int(m.group(3) or 0))
            digits = max(digits, len((m.group(1) + (m.group(2) or "")).lstrip("0")))
    if not digits:
        return lambda x: 0.0
    return lambda x: 0.5 * max(10.0 ** -decimals, 10.0 ** (math.floor(math.log10(abs(x))) - digits + 1) if x else 0.0)


def balance(a) -> int:
    head, rows = read(a.table)
    need(a.table, head, a.unit or [])
    time = one_time(a.table, head, rows, a.time)
    if a.balance.count("=") != 1:
        raise Unusable("--balance needs one '=' between what comes in and where it goes")
    left, right = map(terms, a.balance.split("="))
    parts = left + [(-f, c, d) for f, c, d in right]
    need(a.table, head, [c for _, c, _ in parts])
    S = series(rows, a.unit or [], time)
    has_change = any(d for *_, d in parts)
    label = lambda r, i: r[i][time] if time else f"row {i + 1}"
    off, checked, skipped, flow, share = [], 0, 0, 0.0, 0.0
    for k, v in S.items():
        for i, r in enumerate(v):
            if has_change and i == 0:
                continue
            total, size = 0.0, 0.0
            for f, c, d in parts:
                x = number(r[c])
                before = number(v[i - 1][c]) if d else 0.0
                if x is None or before is None:
                    total = None
                    break
                total += f * (x - before)
                size = max(size, abs(f * x), abs(f * before))
            if total is None:
                skipped += 1
                continue
            checked += 1
            flow += sum(abs(f * number(r[c])) for f, c, d in left if not d)
            if abs(total) > max(a.tol, a.rtol * size):
                off.append((k, i, total, r))
                share = max(share, abs(total) / size)
    if not checked:
        raise Unusable("no step could be checked: " + (f"all {skipped} have a blank or a cell that is no number" if skipped else
                       "every series has one row only, and change() needs the row before (is a --unit column too many?)"))
    print(f"balance: {a.balance.strip()}\n{checked} steps checked in {len(S)} series" + (f", {skipped} left out for blanks" if skipped else "")
          + (", the first step of each series cannot be checked" if has_change else ""))
    if not off:
        print(f"holds at every step that was checked (within {a.tol:g} or {a.rtol:g} of the largest term). Nothing appears or disappears between these columns.")
        return 0
    # What rounding can make of each step, and the gaps that are larger than that.
    half = {c: last_digit(rows, c) for _, c, _ in parts}
    slack = {(k, i): sum(abs(f) * (half[c](number(r[c])) + (half[c](number(S[k][i - 1][c])) if d else 0.0)) for f, c, d in parts) for k, i, _, r in off}
    real = [(k, i, t, r) for k, i, t, r in off if abs(t) > slack[k, i] * (1 + 1e-9)]
    if not real:
        print(f"look: {len(off)} steps do not add up, but no gap is larger than what the rounding of the numbers in the file can make (the largest is {max(abs(t) for _, _, t, _ in off):.3g}). "
              f"Write the file with more digits to be sure, or count gaps of this size as nothing with --rtol {float(f'{share:.0e}') * 2:g}")
        return 1
    if len(real) < len(off):
        print(f"{len(off) - len(real)} further steps are off by no more than the rounding of the numbers in the file can make, and are left out below")
    off = real
    net, gross = math.fsum(t for _, _, t, _ in off), math.fsum(abs(t) for _, _, t, _ in off)
    by = defaultdict(list)
    for k, i, t, _ in off:
        by[k].append((i, t))
    print(f"look: fails at {len(off)} steps in {len(by)} series. Left minus right adds to {net:+,.6g} (net), {gross:,.6g} (gross)"
          + (f", {100 * gross / flow:.3g} % of the left side" if flow else ""))
    print("  " + ("more comes in than is accounted for: a loss or a use is not recorded" if net == gross else
                  "more goes out than came in: something is counted twice, or a source is not recorded" if net == -gross else
                  "the gaps have both signs: look at the timing of the steps (start or end of step, one row late)"))
    for k in sorted(by, key=lambda k: -sum(abs(t) for _, t in by[k]))[:a.top]:
        i, t = max(by[k], key=lambda x: abs(x[1]))
        print(f"  {name(k):34} {len(by[k])} steps, first {label(S[k], by[k][0][0])}, largest {t:+,.6g} at {label(S[k], i)}")
    # Does the gap have a name? One of the columns, or the rows with one label.
    used = {c for _, c, _ in parts}
    for c in head:
        if c in {*(a.unit or []), *(a.time or [])}:
            continue
        pairs = [(t, number(r[c])) for _, _, t, r in off]
        if all(x is not None for _, x in pairs) and any(x for _, x in pairs):
            own = half.get(c) or last_digit(rows, c)
            room = [min(slack[k, i] + own(number(r[c])), 0.05 * abs(t)) for k, i, t, r in off]      # equal within the rounding, and never by more than a twentieth
            for sign in (1, -1):
                hit = sum(abs(t - sign * x) <= max(1e-6 * max(abs(t), abs(x)), more) for (t, x), more in zip(pairs, room))
                if hit >= 0.9 * len(pairs):
                    print(f"  the gap equals {'' if sign > 0 else 'minus '}{c!r} at {hit} of these {len(pairs)} steps" + (" (which the balance already counts: is it already taken off in another column, counted twice, or on the wrong side?)" if c in used else ""))
        elif not any(x is not None for _, x in pairs):
            value, n = Counter(r[c] for *_, r in off).most_common(1)[0]
            there = sum(r[c] == value for r in rows)
            if n >= 0.95 * len(off) and there < 0.9 * len(rows):
                print(f"  {n} of the {len(off)} steps have {c} = {value!r}, which stands in {there} of all {len(rows)} rows: look at what the model does there")
    return 1


# ------------------------------------------------------------------ arrived
def arrived(a) -> int:
    head, rows = read(a.table, one(a.time, a.wide), a.wide)
    head2, rows2 = read(a.changed, one(a.time, a.wide), a.wide)
    unit, time = (["series"], "step") if a.wide else (a.unit or [], one_time(a.table, head, rows, a.time))
    if not a.wide:
        one_time(a.changed, head2, rows2, a.time)
    need(a.table, head, unit)
    need(a.changed, head2, unit)
    A, B = series(rows, unit, time), series(rows2, unit, time)
    both = [k for k in A if k in B]
    cols = [c for c in head if c in head2 and c not in {*unit, *(a.time or []), time}]
    if not both:
        raise Unusable(f"no series is in both tables: {few(A, 3)} in the first, {few(B, 3)} in the second")
    if a.start is not None and (not time or time == STEP or order(a.start)[0] != order(A[both[0]][0][time])[0]):
        raise Unusable(f"--from {a.start!r} needs one --time column, and a value like those in it")
    look = 0
    print(f"arrived: {a.table} against {a.changed}; {len(both)} series in both")
    for what, names in (("series", [k for k in [*A, *B] if (k in A) != (k in B)]), ("columns", [c for c in [*head, *head2] if (c in head) != (c in head2)])):
        if names:
            look += 1
            print(f"look: {len(names)} {what} in one of the two only: {few(names)}")
    moved: dict[tuple, dict[str, list[int]]] = {}
    short = []
    for k in both:
        va, vb = A[k], B[k]
        if len(va) != len(vb) or (time and any(x[time] != y[time] for x, y in zip(va, vb))):
            short.append(k)
            continue
        hits: dict[str, list[int]] = defaultdict(list)
        for i, (x, y) in enumerate(zip(va, vb)):
            for c in cols:
                if x[c] != y[c]:
                    p, q = number(x[c]), number(y[c])
                    if p is None or q is None or abs(p - q) > a.rtol * max(abs(p), abs(q), 1e-300):
                        hits[c].append(i)
        moved[k] = hits
    if short:
        look += 1
        print(f"look: {len(short)} series have other steps in the two runs and were not compared: {few(short)}")
    still = [k for k, h in moved.items() if not h]
    if len(still) == len(moved) and moved:
        print("look: nothing moved in any series. The two files hold the same run: did the change reach the input the model read, and is this the output of the changed run?")
        return 1
    if still:
        look += 1
        print(f"look: {len(still)} of {len(moved)} series are the same to the last digit in every column: {few(still, 8)}. Did the change reach them?")
    never = [c for c in cols if not any(c in h for h in moved.values())]
    print(f"moved: {len(moved) - len(still)} series. Columns, by the number of series that moved:")
    for c in sorted((c for c in cols if c not in never), key=lambda c: -sum(c in h for h in moved.values())):
        ks = [k for k, h in moved.items() if c in h]
        first = min(ks, key=lambda k: moved[k][c][0])
        line = f"  {c:24} {len(ks)} of {len(moved)} series, first at {A[first][moved[first][c][0]][time] if time else moved[first][c][0] + 1}"
        p = [math.fsum(number(r[c]) or 0 for r in T[k]) for T in (A, B) for k in ks]
        if number_columns([c], rows, set()):
            was, now = math.fsum(p[:len(ks)]), math.fsum(p[len(ks):])
            line += f", their sum {was:,.6g} -> {now:,.6g}"
        rest = [k for k, h in moved.items() if c not in h]
        if rest:
            line += f"; not in {few(rest, 4)}"
        print(line)
    if never:
        print(f"  never moved: {', '.join(never)}")
    if a.start is not None:
        lo, hi = order(a.start), order(a.end) if a.end else None
        early, inside = [], set()
        for k, h in moved.items():
            at = {order(A[k][i][time]) for v in h.values() for i in v}
            if at and min(at) < lo:
                early.append(k)
            if any(x >= lo and (hi is None or x <= hi) for x in at):
                inside.add(k)
        if early:
            look += 1
            print(f"look: {len(early)} series already move before {time} {a.start}, where the change begins: {few(early)}. "
                  "So the runs differ in something else too: other random draws, another version, or a model that sees ahead. What moves later cannot be put down to the change yet.")
        else:
            print(f"nothing moves before {time} {a.start}, as it should be")
        late = [k for k in moved if moved[k] and k not in inside]
        if late:
            look += 1
            print(f"look: {len(late)} series move only outside the time of the change: {few(late)}")
    print("moved does not mean right: open one series near the change and see whether size and direction are what you put in.")
    return int(look > 0)


# ------------------------------------------------------------------ winner
def winner(a) -> int:
    head, rows = read(a.table)
    need(a.table, head, [*a.per, a.option, a.by, a.job, a.job_max, a.chosen])
    job, sign = (a.job, 1) if a.job else (a.job_max, -1)
    cases: dict[tuple, list[tuple]] = defaultdict(list)
    dropped = 0
    for r in rows:
        v, j = number(r[a.by]), number(r[job]) if job else 0.0
        if v is None or j is None:
            dropped += 1
            continue
        cases[tuple(r[p] for p in a.per)].append((-v if a.max else v, sign * j, r[a.option], r))
    if not cases:
        raise Unusable(f"{a.table}: no row has a number in {' and '.join(c for c in (a.by, job) if c)}")
    for k, options in cases.items():
        again = [o for o, n in Counter(o[2] for o in options).items() if n > 1]
        if again:
            raise Unusable(f"{a.table}: in case {name(k)}, {again[0]} stands twice. Name another --per column, so that each option has one row per case")
    names = {r[a.option] for r in rows}
    by_name = bool(a.chosen) and all(r[a.chosen] in names for r in rows if r[a.chosen])      # the column names the option, or else marks it
    print(f"winner: the {'highest' if a.max else 'lowest'} {a.by} among {len({r[a.option] for r in rows})} options in each of {len(cases)} cases")
    look = 0
    if dropped:
        look += 1
        print(f"look: {dropped} rows left out because {a.by} or {job} is blank. An option that failed to run cannot win, or did it?")

    def best(options):
        low = min(v for v, *_ in options)
        return [o for o in options if abs(o[0] - low) <= a.rtol * max(abs(low), 1e-300)]
    wins, ties, wrong = Counter(), [], []
    for k, options in cases.items():
        top = best(options)
        wins[top[0][2]] += 1
        if len(top) > 1:
            ties.append((k, [o[2] for o in top]))
        if a.chosen:
            took = [next((o[3][a.chosen] for o in options if o[3][a.chosen]), "(none)")] if by_name else [o[2] for o in options if o[3][a.chosen].lower() in ("1", "true", "yes", "x")] or ["(none)"]
            if took[0] not in [o[2] for o in top]:
                wrong.append(f"{name(k)}: file says {took[0]}, recomputed {top[0][2]}")
    print("  wins: " + ", ".join(f"{o} {n}" for o, n in wins.most_common()))
    if len(wins) == 1 and len(cases) > 2:
        look += 1
        print(f"look: {next(iter(wins))} wins every case. Does the measure see what differs between the cases?")
    if ties:
        look += 1
        print(f"look: {len(ties)} of {len(cases)} cases are ties, decided by the order of the rows: {few([f'{name(k)} ({chr(61).join(o)})' for k, o in ties], 4)}. A map or a count of winners would show a preference that is not there.")
    if wrong:
        look += 1
        print(f"look: {len(wrong)} cases where the choice in the file is not the one recomputed: {few(wrong, 4)}")
    if job:
        worst = [k for k, o in cases.items() if len({x[1] for x in o}) > 1 and best(o)[0][1] == max(x[1] for x in o)]
        gap = max(cases, key=lambda k: best(cases[k])[0][1] - min(x[1] for x in cases[k]))
        w, g = best(cases[gap])[0], min(cases[gap], key=lambda x: x[1])
        if worst:
            look += 1
            print(f"look: in {len(worst)} of {len(cases)} cases the winner is the worst of all at {job}: {few(worst)}. Does {a.by} charge for failing?")
        print(f"  widest: {name(gap)}, winner {w[2]} has {job} {w[3][job]}, {g[2]} has {g[3][job]}")
        levels = sorted({x[1] for o in cases.values() for x in o})
        pick = levels if len(levels) <= 7 else [levels[round(i * (len(levels) - 1) / 6)] for i in range(7)]
        print(f"  who wins when {job} must be at {'least' if sign < 0 else 'most'} a level:")
        seen = set()
        for lim in reversed(pick):
            c = Counter()
            for o in cases.values():
                ok = [x for x in o if x[1] <= lim]
                c[best(ok)[0][2] if ok else "(none)"] += 1
            seen.add(tuple(sorted(c.items())))
            print(f"    {sign * lim + 0.0:>10g}   " + ", ".join(f"{o} {n}" for o, n in c.most_common()))
        if len(seen) > 1:
            print("  the choice turns with the level, so the level needs somebody who answers for it")
    return int(look > 0)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="do", required=True)

    def common(p, unit=True):
        if unit:
            p.add_argument("--unit", action="append", help="column that names a series, repeatable")
            p.add_argument("--time", action="append", help="column that orders the steps; repeat it for year and month")
    s = sub.add_parser("sweep", help="odd series, found by comparing each with the others")
    s.add_argument("table")
    common(s)
    s.add_argument("--wide", action="store_true", help="every column except --time is one series")
    s.add_argument("--column", action="append", help="look at this column only, repeatable")
    s.add_argument("--bounds", action="append", help="column:low:high, each a number, a column or empty")
    b = sub.add_parser("balance", help="what goes in must come out, be kept or be lost")
    b.add_argument("table")
    common(b)
    b.add_argument("--balance", required=True, help='for example "in = out + lost + change(store)"')
    b.add_argument("--tol", type=float, default=1e-9, help="gaps up to this size are ignored")
    b.add_argument("--rtol", type=float, default=1e-6, help="and up to this share of the largest term; raise it for rounded files")
    b.add_argument("--top", type=int, default=8)
    r = sub.add_parser("arrived", help="where did a change arrive, and where not?")
    r.add_argument("table", help="the run without the change")
    r.add_argument("changed", help="the run with it")
    common(r)
    r.add_argument("--wide", action="store_true")
    r.add_argument("--from", dest="start", help="step at which the change begins")
    r.add_argument("--to", dest="end", help="step at which it ends")
    r.add_argument("--rtol", type=float, default=0.0, help="ignore relative differences up to this size")
    w = sub.add_parser("winner", help="who wins, by how little, and does the winner do the job?")
    w.add_argument("table")
    w.add_argument("--per", action="append", required=True, help="column that names a case, repeatable")
    w.add_argument("--option", required=True, help="column that names the options")
    w.add_argument("--by", required=True, help="column that decides, lowest wins")
    w.add_argument("--max", action="store_true", help="highest wins")
    w.add_argument("--job", help="column that says how badly the job is done (less is better)")
    w.add_argument("--job-max", help="column that says how well it is done (more is better)")
    w.add_argument("--chosen", help="column of the file that marks or names the choice, to compare with")
    w.add_argument("--rtol", type=float, default=1e-9, help="values this close count as a tie")
    a = ap.parse_args()
    try:
        return {"sweep": sweep, "balance": balance, "arrived": arrived, "winner": winner}[a.do](a)
    except (Unusable, OSError, UnicodeError, csv.Error, OverflowError) as e:
        print(f"model_checks: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
