#!/usr/bin/env python3
"""Go through every series in a table and list the places that things of this kind seldom show.

  odd_places.py sales.csv --value sold --by shop --order date
  odd_places.py levels.csv --wide --order hour --block 24      (one column per series, hourly rows)

A series is one shop, one patient, one station in one year: whatever --by names. For each it looks for
  SAME      two series alike to the last digit, over the whole length or a long stretch, or one a fixed
            multiple of the other; or a stretch that comes again later in the same series
  ZERO      nothing but zeros, or a long stretch of zeros where most other series have values
  FLAT      one value, or the same value many times in a row; says when that is its highest or lowest
  STEP      the level changes between two neighbouring rows, at the same place in several series
  NO RETURN falls to its lowest (or climbs to its highest) and stays there to the end
  EDGE      the largest move of the whole series sits at its very start or end
  BLANK     missing values in a block, a series without any, or a jump in the order
  TWICE     two rows for the same series and the same place in the order

Averages hide all of these, which is why the look is worth having before a mean is read.

Each line is a question and no verdict. A shop that is closed has zeros, a tank that is full is flat, a
new tariff makes a step. It does not know what the numbers mean, so it finds nothing in a table that is
wrong in a smooth way: a wrong unit, a missing factor, a wrong denominator, the wrong column. An empty
list says that these eight signs are absent, and nothing more.

Status: 0 nothing listed, 1 something listed, 2 the script could not run.
Python 3.8 or newer, standard library only. Nothing is written.
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
from statistics import median

BLANK = {"", "na", "n/a", "nan", "none", "null", "-"}
ASK = {
    "SAME": "Would these ever come out alike to the last digit?",
    "ZERO": "Is it really nothing, or was it never measured?",
    "FLAT": "What holds it there: a limit, a filled gap, or nothing going on?",
    "STEP": "What changed there in the inputs or in the counting?",
    "NO RETURN": "What should bring it back, and is that in the data or the model?",
    "EDGE": "Is that the thing itself, or how the series begins and ends?",
    "BLANK": "What do the totals take a blank for?",
    "TWICE": "Which of the two went into the totals?",
}


class Stop(Exception):
    pass


def number(t):
    s = str(t).strip()
    if s.lower() in BLANK:
        return None
    try:
        x = float(s)
    except ValueError:
        if not re.fullmatch(r"[-+]?\d+,\d+", s):
            return None
        x = float(s.replace(",", "."))
    return None if x != x or x in (float("inf"), float("-inf")) else x


def key(v):
    n = number(v)
    return (0, n, "") if n is not None else (1, 0.0, str(v))


def fmt(x):
    return "0" if x == 0 else f"{x:.4g}" if abs(x) < 1e5 else f"{x:,.0f}"


def load(o):
    raw = Path(o.table).read_text(encoding="utf-8-sig", errors="replace")
    delim = max(",;\t|", key=raw.split("\n", 1)[0].count)
    rows = list(csv.DictReader(raw.splitlines(), delimiter=delim))
    if not rows:
        raise Stop(f"{o.table}: no rows")
    cols = list(rows[0])
    for c in o.by + o.order + o.value + o.skip:
        if c not in cols:
            raise Stop(f'no column "{c}". The columns are: {", ".join(cols)}')
    place = lambda r, i: " ".join(r[c] for c in o.order) if o.order else f"row {i + 1}"
    if o.order:
        rows = sorted(rows, key=lambda r: [key(r[c]) for c in o.order])
    series, twice = defaultdict(dict), Counter()
    if o.wide:
        names = [c for c in cols if c not in o.by + o.order + o.skip and sum(number(r[c]) is not None for r in rows) > len(rows) / 2]
        # a column that only counts the rows is no series
        def counts_rows(c):
            v = [number(r[c]) for r in rows[:200]]
            return None not in v and len(v) > 2 and len({round(b - a, 9) for a, b in zip(v, v[1:])}) == 1 and v[1] != v[0]
        names = [c for c in names if not counts_rows(c)]
        if not names:
            raise Stop("--wide found no column that is mostly numbers")
    else:
        names = o.value
        if not names:
            raise Stop("name the measure with --value, or use --wide when every column is a series")
    counts = Counter()
    for i, r in enumerate(rows):
        who = " ".join(r[c] for c in o.by)
        for c in names:
            s = " ".join(x for x in (who, c if (o.wide or len(names) > 1) else "") if x) or c
            p = place(r, i) if o.order else f"row {counts[s] + 1}"
            counts[s] += 1
            if p in series[s]:
                twice[s] += 1
                continue
            series[s][p] = number(r[c])
    order = {}
    for s in series.values():
        for p in s:
            order.setdefault(p, len(order))
    if o.order and not o.wide:
        order = {p: i for i, p in enumerate(dict.fromkeys(place(r, i) for i, r in enumerate(rows)))}
    return {s: [v.get(p) for p in order] for s, v in series.items()}, list(order), twice


def holes(places):
    """Indices where the order jumps by far more than usual. Reads single numbers and ISO dates."""
    pos = []
    for p in places:
        m = re.match(r"(\d{4})-(\d\d)-(\d\d)(?:[T ](\d\d))?", p)
        try:
            pos.append(date(*map(int, m.groups()[:3])).toordinal() + int(m.group(4) or 0) / 24 if m else number(p))
        except ValueError:
            pos.append(None)
    if None in pos or len(pos) < 6:
        return []
    d = [b - a for a, b in zip(pos, pos[1:])]
    usual = median(d)
    return [i + 1 for i, x in enumerate(d) if usual > 0 and x > 3 * usual and x > sorted(d)[int(0.9 * len(d))]]


def runs(xs):
    """(start, length, value) of every stretch of equal neighbours."""
    out, i = [], 0
    while i < len(xs):
        j = i
        while j + 1 < len(xs) and xs[j + 1] == xs[i]:
            j += 1
        out.append((i, j - i + 1, xs[i]))
        i = j + 1
    return out


def blocks(xs, n):
    out = []
    for i in range(0, len(xs) - n + 1, n):
        v = [x for x in xs[i:i + n] if x is not None]
        out.append(sum(v) / len(v) if v else None)
    return out


def multiple(a, b):
    """The factor if b is a times one number in every row (to about one part in ten thousand), else None."""
    f = None
    for x, y in zip(a, b):
        if not x or not y:
            if (x or None) != (y or None) and (x is None) != (y is None) or bool(x) != bool(y):
                return None
            continue
        if f is None:
            f = y / x
        elif abs(y / x - f) > 1e-4 * abs(f):
            return None
    return f


def name_list(names, n=5):
    return ", ".join(names[:n]) + (f" and {len(names) - n} more" if len(names) > n else "")


def look(series, places, o):
    found = []                                  # (kind, weight, text)
    L = len(places)
    span = lambda i, n: f"{places[i]} to {places[i + n - 1]}"
    full = {}
    constant, zero, empty = [], [], []
    for s, xs in series.items():
        v = [x for x in xs if x is not None]
        if not v:
            empty.append(s)
        elif len(v) >= 3 and len(set(v)) == 1:
            (zero if v[0] == 0 else constant).append(s)
        else:
            full[s] = xs
    jumps = holes(places)
    for i in jumps:
        found.append(("BLANK", 8, f"the order jumps from {places[i - 1]} to {places[i]}"))
    if empty:
        found.append(("BLANK", 9, f"no value at all in {name_list(empty)}"))
    if zero:
        found.append(("ZERO", 9, f"nothing but zeros in {name_list(zero)}" + (f", while {len(full)} other series have values" if full else "")))
    if constant:
        byv = defaultdict(list)
        for s in constant:
            byv[next(x for x in series[s] if x is not None)].append(s)
        for x, ss in list(byv.items())[:o.max]:
            found.append(("FLAT", 8, f"one value throughout ({fmt(x)}) in {name_list(ss)}"))

    # alike: whole series, a fixed multiple, a long stretch
    if L >= 4:
        groups = defaultdict(list)
        for s, xs in full.items():
            groups[tuple(xs)].append(s)
        done = set()
        for g in groups.values():
            if len(g) > 1:
                found.append(("SAME", 10, f"{name_list(g)}: the same {L} values from first to last"))
                done.update(g[1:])
        rest = [s for s in full if s not in done]
        shaped = [s for s in rest if len({x for x in full[s] if x}) >= 4]
        for n, a in enumerate(shaped):
            if a in done:
                continue
            g = [a] + [b for b in shaped[n + 1:] if b not in done and multiple(full[a], full[b])]
            if len(g) > 1:
                found.append(("SAME", 7, f"{name_list(g)}: the same shape from first to last, {g[1]} being "
                              f"{fmt(multiple(full[a], full[g[1]]))} times {a}"))
                done.update(g[1:])
        w = max(6, min(24, L // 20))
        if L >= 2 * w:
            seen, pairs = {}, defaultdict(list)
            for s in (s for s in rest if s not in done):
                xs = full[s]
                for i in range(L - w + 1):
                    t = tuple(xs[i:i + w])
                    if None in t or len(set(t)) < 4:
                        continue
                    other = seen.setdefault((i, t), s)
                    if other != s:
                        pairs[other, s].append(i)
            again = []
            for s in rest:                      # a stretch that comes again later in the same series
                xs, first, shift = full[s], {}, defaultdict(list)
                for i in range(L - w + 1):
                    t = tuple(xs[i:i + w])
                    if None in t or len(set(t)) < 4:
                        continue
                    j = first.setdefault(t, i)
                    if i - j >= w:
                        shift[i - j].append(j)
                if shift:
                    d, (i, n) = max(((d, max(runs_of(js), key=lambda r: r[1])) for d, js in shift.items()), key=lambda r: r[1][1])
                    again.append((n + w - 1, i, d, s))
            for n, i, d in sorted({x[:3] for x in again}, reverse=True):
                who = [x[3] for x in again if x[:3] == (n, i, d)]
                found.append(("SAME", 7 + 2 * n / L, f"{name_list(who)}: the {n} values {span(i, n)} come again from {places[i + d]}"))
            for (a, b), at in pairs.items():
                best = max(runs_of(at), key=lambda r: r[1])
                n = best[1] + w - 1
                found.append(("SAME", 6 + 3 * n / L, f"{a} and {b}: the same {n} values in a row, {span(best[0], n)}"))

    halves = Counter(i for xs in full.values() for i, x in enumerate(xs) if x == 0)
    for s, xs in full.items():
        v = [x for x in xs if x is not None]
        rr = runs(xs)
        gap = max((r for r in rr if r[2] is None), key=lambda r: r[1], default=None)
        if gap and gap[1] >= max(3, 0.03 * L):
            found.append(("BLANK", 4 + gap[1] / L, f"{s}: {gap[1]} missing in a row, {span(gap[0], gap[1])}"))
        elif len(v) < 0.8 * L:
            found.append(("BLANK", 3, f"{s}: {L - len(v)} of {L} missing"))
        z = [r for r in rr if r[2] == 0]
        if z:
            i, n, _ = max(z, key=lambda r: r[1])
            alone = len(full) > 2 and sum(halves[j] for j in range(i, i + n)) / n < 0.5 * len(full)
            if n >= max(4, 0.08 * L) and n > 4 * median(r[1] for r in z) or (n >= max(4, 0.08 * L) and alone):
                if alone or len(full) <= 2:
                    found.append(("ZERO", 4 + 3 * n / L, f"{s}: {n} zeros in a row, {span(i, n)}" + (", where most other series have values" if alone else "")))
        f = [r for r in rr if r[2] not in (0, None)]
        if f and len(set(v)) >= 8:
            i, n, x = max(f, key=lambda r: r[1])
            if n >= max(6, 0.03 * L) and n > 5 * median(r[1] for r in f):
                at = ", its highest value" if x == max(v) else ", its lowest value" if x == min(v) else ""
                share = sum(1 for y in v if y == x) / len(v)
                found.append(("FLAT", 4 + 3 * n / L, f"{s}: {fmt(x)} for {n} rows in a row, {span(i, n)}{at}" + (f" ({100 * share:.0f} % of all rows are at it)" if share > 0.15 else "")))
        lo, hi = min(v), max(v)
        for word, x, sign in (("lowest", lo, 1), ("highest", hi, -1)):
            i = next(i for i, y in enumerate(xs) if y == x)
            tail = [y for y in xs[i:] if y is not None]
            if len(set(v)) >= 8 and 0.15 * L < i < 0.8 * L and max(sign * (y - x) for y in tail) < 0.05 * (hi - lo):
                before = [y for y in xs[:i] if y is not None]
                ups = sum(1 for a, b in zip(before, before[1:]) if sign * (b - a) > 0)
                if ups >= 0.15 * len(before) and before and max(sign * (y - x) for y in before[-max(2, len(before) // 4):]) > 0.05 * (hi - lo):
                    found.append(("NO RETURN", 6, f"{s}: reaches its {word} ({fmt(x)}) at {places[i]} and stays there for the remaining {len(tail)} rows"))
        w = max(2, round(0.02 * L))
        if L >= 30:
            mv = [abs(xs[i + w] - xs[i]) if None not in (xs[i], xs[i + w]) else 0 for i in range(L - w)]
            mid = sorted(mv[w:-w])
            for end, m in (("start", mv[0]), ("end", mv[-1])):
                if mid and m > 1.5 * mid[-1] and m > 4 * mid[int(0.9 * len(mid))]:
                    found.append(("EDGE", 5, f"{s}: moves by {fmt(m)} in the {'first' if end == 'start' else 'last'} {w + 1} rows, more than anywhere else"))

    # a step at the same place in several series: the level before and after differ far more than such
    # levels usually do, and a good part of the move happens between two neighbours
    B = {s: blocks(xs, o.block) for s, xs in full.items()}
    k, at, lift = 7 if L // o.block >= 60 else 4, defaultdict(dict), defaultdict(dict)
    tested = 0
    for s, b in B.items():
        if len(b) < 4 * k:
            continue
        d = {}
        for i in range(k, len(b) - k + 1):
            if any((i - k) * o.block < j < (i + k) * o.block for j in jumps):
                continue                        # a hole in the order is no step
            p, q = [x for x in b[i - k:i] if x is not None], [x for x in b[i:i + k] if x is not None]
            if len(p) >= k - 1 and len(q) >= k - 1:
                d[i] = (median(q) - median(p), median(p))
                lift[s][i] = (sum(q) / len(q) - sum(p) / len(p)) / (abs(sum(p) / len(p)) or 1)
        noise = median(abs(x) for x, _ in d.values()) if d else 0
        inner = [abs(b[i] - b[i - 1]) for i in range(1, len(b)) if None not in (b[i], b[i - 1])]
        if not noise or not inner:
            continue
        tested += 1
        for i, (x, base) in d.items():
            here = b[i] - b[i - 1] if None not in (b[i], b[i - 1]) else 0
            if abs(x) > o.step * noise and here * x > 0 and abs(here) > 0.4 * abs(x) and abs(here) > 2 * median(inner):
                at[i][s] = 100 * x / abs(base) if base else 0
    kept = []
    for i in sorted(at, key=lambda i: (-len(at[i]), -sum(abs(x) for x in at[i].values()))):
        if any(abs(i - j) < 2 * k for j in kept):
            continue
        kept.append(i)
        near = {}
        for j in range(i - k + 1, i + k):       # the same step seen from neighbouring rows, for other series
            for s, x in at.get(j, {}).items():
                near.setdefault(s, x)
        n = len(near)
        if n >= max(2, 0.25 * tested) or tested <= 2:
            j = max(range(i - k + 1, i + k), key=lambda j: sum(abs(lift[s].get(j, 0)) for s in near)) * o.block
            size = median(100 * lift[s].get(j // o.block, 0) for s in near)
            found.append(("STEP", 5 + 4 * n / max(1, tested), f"{places[j - 1]} | {places[j]}: the level changes by about "
                          f"{size:+.0f} % in {n} of {tested} series ({name_list(list(near), 3)})"))
    return found


def runs_of(idx):
    out, start, prev = [], idx[0], idx[0]
    for i in idx[1:]:
        if i != prev + 1:
            out.append((start, prev - start + 1))
            start = i
        prev = i
    return out + [(start, prev - start + 1)]


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("table", help="a .csv file")
    p.add_argument("--value", default="", help="column with the numbers (several with commas)")
    p.add_argument("--by", default="", help="columns that name a series, such as shop or site,year")
    p.add_argument("--order", default="", help="columns that put the rows in order, such as date or year,month")
    p.add_argument("--wide", action="store_true", help="every mostly numeric column is a series of its own")
    p.add_argument("--skip", default="", help="columns to leave out with --wide")
    p.add_argument("--block", type=int, default=1, help="average this many rows before looking for steps: 24 for hourly data with a daily rhythm")
    p.add_argument("--step", type=float, default=5, help="how many times the usual change of level counts as a step (5)")
    p.add_argument("--max", type=int, default=6, help="lines per sign (6)")
    o = p.parse_args(argv)
    for f in ("value", "by", "order", "skip"):
        setattr(o, f, [x.strip() for x in getattr(o, f).split(",") if x.strip()])
    worst = 0
    todo = [o.value] if o.wide or len(o.value) < 2 else [[v] for v in o.value]     # one measure at a time
    for v in todo:
        o.value = v
        try:
            series, places, twice = load(o)
            found = look(series, places, o)
        except (Stop, OSError) as e:
            print(f"odd_places.py: {e}", file=sys.stderr)
            return 2
        if len(todo) > 1:
            print(f"==== {v[0]}")
        worst = max(worst, tell(series, places, twice, found, o))
    return worst


def tell(series, places, twice, found, o):
    if twice:
        found.append(("TWICE", 9, f"{sum(twice.values())} rows repeat a place already taken, in {name_list(list(twice))}; the first was used here"))
    print(f"{len(series)} series, {len(places)} places each ({places[0]} to {places[-1]})\n")
    if len(places) < 12:
        print("Short series: with fewer than about a dozen places most of these signs cannot show.\n")
    for kind in ASK:
        lines = sorted((f for f in found if f[0] == kind), key=lambda f: -f[1])
        if lines:
            print(f"{kind}   {ASK[kind]}")
            for _, _, t in lines[:o.max]:
                print("  " + t)
            if len(lines) > o.max:
                print(f"  ... and {len(lines) - o.max} more (--max)")
            print()
    if not found:
        print("None of the eight signs. That does not make the numbers right: see --help for what this cannot see.\n")
        return 0
    print("Questions, not faults. Look first at the ones your conclusion rests on.\n")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
