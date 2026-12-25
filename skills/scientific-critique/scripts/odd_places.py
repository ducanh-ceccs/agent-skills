#!/usr/bin/env python3
"""Go through every series in a table and list the places that things of this kind seldom show.

  odd_places.py sales.csv --value sold --by shop --order date
  odd_places.py levels.csv --wide --order hour --block 24      (one column per series, hourly rows)

A series is one shop, one patient, one station in one year: whatever --by names. For each it looks for
  SAME      two series alike to the last digit, over the whole length or a long stretch, or one a fixed
            multiple of the other; or a stretch that comes again later in the same series
  ZERO      nothing but zeros; a stretch of three or more in a series that is hardly ever zero otherwise; or a long
            stretch where most other series have values
  FLAT      one value, or the same value many times in a row; says when that is its highest or lowest
  STEP      the level changes between two neighbouring rows and stays there to the end, in one series or in several at
            the same place. It takes 20 rows, eight of them on each side. A level that comes back is not looked for
  NO RETURN falls to its lowest (or climbs to its highest) and stays there to the end
  EDGE      the largest move of the whole series sits at its very start or end
  BLANK     missing values in a block, a series without any, or a jump in the order
  TWICE     two rows for the same series and the same place in the order

Averages hide all of these, which is why the look is worth having before a mean is read.

Each line is a question and no verdict. A shop that is closed has zeros, a tank that is full is flat, a
new tariff makes a step. It does not know what the numbers mean, so it finds nothing in a table that is
wrong in a smooth way: a wrong unit, a missing factor, a wrong denominator, the wrong column. An empty
list says that these eight signs are absent, and nothing more. The rules were set so that tables of chance numbers
are seldom listed; a series that wanders slowly (a price, a stock) is the likeliest to show a step that means nothing.

Status: 0 nothing listed, 1 something listed, 2 the script could not run.
Python 3.8 or newer, standard library only. Nothing is written.
"""
from __future__ import annotations

import argparse
import csv
import io
import math
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
from statistics import median

csv.field_size_limit(1 << 30)
BLANK = {"", "na", "n/a", "nan", "none", "null", "-"}
TWO_WAYS = re.compile(r"[-+]?[1-9]\d{0,2}([.,])\d{3}")          # 1,234 is one thousand or 1.234
COMMA_DECIMAL = re.compile(r"[-+]?(?:\d+|\d{1,3}(?:\.\d{3})+),\d+|[-+]?\d{1,3}(?:\.\d{3}){2,}")
POINT_DECIMAL = re.compile(r"[-+]?(?:\d+|\d{1,3}(?:,\d{3})+)\.\d+|[-+]?\d{1,3}(?:,\d{3}){2,}")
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


nfc = lambda t: unicodedata.normalize("NFC", t)


def number(text):
    """A float, or None for a blank and for what is no number."""
    try:
        x = float(text)
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) else None


def plain_numbers(rows, cols, delim, path):
    """Write numbers such as 1.200,5 or 1 200 or \u22125 the way Python reads them, and say how a form with two
    readings was taken. Which sign is the decimal one is seen from the column, else from the rest of the table."""
    seen, cells = {}, {}
    for c in cols:
        cells[c] = [re.sub(r"(?<=\d)[ \u00a0\u2009\u202f](?=\d{3}(?!\d))", "", r[c]).replace("\u2212", "-") for r in rows]
        sure = [x for x in cells[c] if not TWO_WAYS.fullmatch(x)]
        seen[c] = {m for m, rx in ((",", COMMA_DECIMAL), (".", POINT_DECIMAL)) if any(rx.fullmatch(x) for x in sure)}
    everywhere = set().union(*seen.values())
    said = []
    for c in cols:
        mark = next((m.pop() for m in (set(seen[c]), set(everywhere)) if len(m) == 1), None)
        for r, x in zip(rows, cells[c]):
            two = TWO_WAYS.fullmatch(x)
            if two and not mark and two.group(1) == ",":
                if delim != ",":
                    raise Stop(f'{path}, column {c}: {x} can be a number of thousands or one with three decimals, and nothing in the table tells which. '
                               "Write the numbers with a decimal point and nothing between the thousands")
                mark = "."                      # a comma inside a cell of a comma-separated table sets thousands apart
            decimal = (mark or ".") if two else "," if COMMA_DECIMAL.fullmatch(x) else "."
            y = x.replace("." if decimal == "," else ",", "").replace(",", ".")
            if number(y) is not None and (y != r[c]):
                if two and c not in said:
                    said.append(c)
                    print(f"note: column {c}: {r[c]} is read as {number(y):.12g}")
                r[c] = y


def read(path):
    try:
        raw = nfc(Path(path).read_bytes().decode("utf-8-sig"))
    except UnicodeDecodeError:
        raise Stop(f"{path}: not UTF-8 text. Save it as CSV UTF-8 first, so that no letter is guessed")
    head = raw.split("\n", 1)[0]
    delim = max(",;\t|", key=head.count)
    reader = csv.reader(io.StringIO(raw, newline=""), delimiter=delim, strict=True)
    try:
        cols, *found = [(reader.line_num, [x.strip() for x in r]) for r in reader] or [(0, [])]
    except csv.Error as e:
        raise Stop(f"{path}: a quotation mark is not closed or stands in the middle of a cell, so the rows cannot be told apart (line {reader.line_num}: {e})")
    cols, rows = cols[1], []
    twice = [c for c in cols if c and cols.count(c) > 1]
    if twice:
        raise Stop(f"{path}: two columns are called {twice[0]}")
    for line, r in found:
        if any(r[len(cols):]):
            raise Stop(f"{path}: line {line} has more cells than there are headings. A number written as 1,200 needs quotation marks in a table with commas")
        if any(r):
            rows.append(dict(zip(cols, r + [""] * (len(cols) - len(r)))))
    if not rows:
        raise Stop(f"{path}: no rows")
    plain_numbers(rows, dict.fromkeys(cols), delim, path)
    return rows


def key(v):
    n = number(v)
    return (0, n, "") if n is not None else (1, 0.0, str(v))


def fmt(x):
    return "0" if x == 0 else f"{x:.4g}" if abs(x) < 1e5 else f"{x:,.0f}"


DATE = re.compile(r"(\d{1,2})[/.-](\d{1,2})[/.-](\d{4})\b(.*)")


def sorts(rows, c):
    """True when a column puts the rows in order: numbers, times such as 05:30, dates such as 2025-01-31. Dates such as
    31/01/2025 are rewritten that way when the column shows which part is the day."""
    cells = [r[c] for r in rows if r[c]]
    if all(number(x) is not None or re.match(r"\d{4}-|\d\d:\d\d", x) for x in cells):
        return True
    parts = [DATE.fullmatch(x) for x in cells]
    top = [max(int(m[k]) for m in parts) for k in (1, 2)] if None not in parts else [0, 0]
    if (top[0] > 12) == (top[1] > 12) or max(top) > 31:
        return False
    day, month = (1, 2) if top[0] > 12 else (2, 1)
    print(f"note: the dates in {c} are read as {'day/month' if day == 1 else 'month/day'}/year and written as year-month-day")
    for r in rows:
        m = DATE.fullmatch(r[c])
        if m:
            r[c] = f"{m[3]}-{int(m[month]):02d}-{int(m[day]):02d}{m[4]}"
    return True


def load(o):
    rows = read(o.table)
    cols = list(rows[0])
    for c in o.by + o.order + o.value + o.skip:
        if c not in cols:
            raise Stop(f'no column "{c}". The columns are: {", ".join(cols)}')
    place = lambda r, i: " ".join(r[c] for c in o.order) if o.order else f"row {i + 1}"
    if o.order:
        able = [c for c in o.order if sorts(rows, c)]
        for c in o.order:
            if c not in able:
                print(f"note: {c} holds neither numbers nor dates such as 2025-01-31, so by {c} the rows are taken in the order of the file")
        rows = sorted(rows, key=lambda r: [key(r[c]) for c in able])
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
        out = [c for c in cols if c and c not in o.by + o.order + o.skip and sum(number(r[c]) is not None for r in rows) <= len(rows) / 2]
        if out:
            print(f"note: left out, because less than half of their cells are numbers: {name_list(out, 12)}")
    else:
        names = o.value
        if not names:
            raise Stop("name the measure with --value, or use --wide when every column is a series")
    for c in names:
        odd = [r[c] for r in rows if number(r[c]) is None and r[c].lower() not in BLANK]
        if odd:
            print(f"note: {len(odd)} cell{'s' * (len(odd) > 1)} of {c} {'are no numbers and count' if len(odd) > 1 else 'is no number and counts'} as missing, such as "
                  f"{', '.join(dict.fromkeys(odd[:9]))}")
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
    """Indices where the order jumps by far more than usual. Reads single numbers, days and months."""
    days = [re.match(r"((?:19|20)\d\d)-?(0[1-9]|1[0-2])(?:-?([0-3]\d))?(?:[T ](\d\d)|$)", p) for p in places]
    try:
        pos = [number(p) for p in places] if None in days else \
            [date(*map(int, m.groups()[:3])).toordinal() + int(m[4] or 0) / 24 if m[3] else 12 * int(m[1]) + int(m[2]) for m in days]
    except ValueError:                          # such as 2025-02-30
        return []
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


def chance(xs, x, n, tries):
    """How many stretches of n times the value x one would expect by chance, going by how often x stands elsewhere."""
    rows = [y for y in xs if y is not None]
    share = (sum(y == x for y in rows) - n + 1) / (len(rows) - n + 1)
    return tries * len(rows) * min(1.0, share) ** n


def smooth(v):
    """What a smooth curve (a polynomial of degree 3) leaves unexplained: the sum of the squares."""
    n, base, rest = len(v), [], list(v)
    for power in range(4):
        w = [(2 * i / (n - 1) - 1) ** power for i in range(n)]
        for u in base:
            c = sum(x * y for x, y in zip(w, u))
            w = [x - c * y for x, y in zip(w, u)]
        size = sum(x * x for x in w) ** 0.5
        base.append([x / size for x in w])
        c = sum(x * y for x, y in zip(rest, base[-1]))
        rest = [x - c * y for x, y in zip(rest, base[-1])]
    return sum(x * x for x in rest)


def split(c, first, last):
    """The row, from first to last, at which two levels explain the series best (least squares)."""
    before, whole, n = [0.0], sum(c), len(c)
    for x in c:
        before.append(before[-1] + x)
    return max(range(first, last + 1), key=lambda i: (before[i] - whole * i / n) ** 2 / (i * (n - i)))


def lasting(b, strict, place=None):
    """(row, level before, level after) where a series changes its level once and stays there, else None.

    So that a walk, a wave or a slow rise does not count, two levels must explain the series clearly better than a smooth
    curve, the change must happen between neighbours, and it must stand out from the scatter around the levels, more so
    when neighbouring rows resemble each other. With `place`, a row where other series have a step already, half of that
    is enough."""
    at = [i for i, x in enumerate(b) if x is not None]
    v, n = [b[i] for i in at], len(at)
    m = max(8, n // 12)                                         # rows needed on each side
    if n < 2 * m + 4:
        return None
    order = sorted(v)
    lo, hi = order[n // 40], order[-1 - n // 40]                # so that a few wild values do not decide
    c = [min(hi, max(lo, x)) for x in v]
    if place is None:
        best = split(c, m, n - m)
        level = [sum(c[:best]) / best] * best + [sum(c[best:]) / (n - best)] * (n - best)
        week = [sum(w) / len(w) for w in ([x - y for x, y in zip(c[k::7], level[k::7])] for k in range(7))]
        best = split([x - week[i % 7] for i, x in enumerate(c)], max(m, best - 6), min(n - m, best + 6))    # a weekend at the edge shifts it
    else:
        best = min(n - m, max(m, sum(i < place for i in at)))
    p, q = c[:best], c[best:]
    a, z = sum(p) / len(p), sum(q) / len(q)
    d = z - a
    rest = [x - a for x in p] + [x - z for x in q]
    square = sum(x * x for x in rest)
    like = min(0.95, max(0.0, sum(x * y for x, y in zip(rest, rest[1:])) / square)) if square else 0.0
    error = (square / n * (1 / len(p) + 1 / len(q)) * (1 + like) / (1 - like)) ** 0.5
    if place is not None:
        return (place, sum(v[:best]) / best, sum(v[best:]) / (n - best)) if abs(d) > strict / 2 * error else None
    if not d or abs(d) <= strict * error or any((sum(q[:w]) - sum(p[-w:])) / w / d < least for w, least in ((3, 0.6), (7, 0.7))):
        return None
    if square and n * math.log(smooth(c) / square) < 2 * strict:
        return None
    return at[best], sum(v[:best]) / best, sum(v[best:]) / (n - best)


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
        # Long enough that small counts, which meet by chance, do not count: chance of two equal values, over all places tried.
        meet = sum(sum(c * c for c in Counter(xs).values()) / L ** 2 for xs in full.values()) / len(full) if full else 0
        tries = L * len(full) * (len(full) + L) / 2
        w = max(6, min(24, L // 20), math.ceil(math.log(0.001 / max(1, tries)) / math.log(meet)) if 0 < meet < 1 else 6)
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

    zeros = defaultdict(list)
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
            long = n >= max(4, 0.08 * L) and (alone or len(full) <= 2 and n > 4 * median(r[1] for r in z))
            others = [abs(y) for y in v if y]
            beside = [abs(y) for y in xs[max(0, i - 3):i] + xs[i + n:i + n + 3] if y]
            never = n >= 3 and len(v) - len(others) - n <= 0.02 * L
            sudden = beside and median(beside) > 0.4 * median(others)       # and not a slow fade to nothing
            if (long or never) and sudden and chance(xs, 0, n, len(full)) < 0.01:
                zeros[i, n, never, alone].append(s)
        f = [r for r in rr if r[2] not in (0, None)]
        if f and len(set(v)) >= 8:
            i, n, x = max(f, key=lambda r: r[1])
            if n >= max(6, 0.03 * L) and n > 5 * median(r[1] for r in f) and chance(xs, x, n, len(full)) < 0.01:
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

    for (i, n, never, alone), who in zeros.items():
        found.append(("ZERO", 4 + 3 * n / L, f"{name_list(who)}: {n} zeros in a row, {span(i, n)}" +
                      (", and hardly ever zero otherwise" if never else ", where most other series have values" if alone else "")))

    # a change of level that lasts, in one series, or too small for one and seen in what all have in common
    B = {s: blocks(xs, o.block) for s, xs in full.items()}
    steps = {s: x for s, x in ((s, lasting(b, o.step)) for s, b in B.items()) if x}
    if len(B) > 2:
        alike = []
        for b in B.values():
            v = [x for x in b if x is not None]
            mid = median(v) if v else 0
            wide = median(abs(x - mid) for x in v) if v else 0
            alike.append([(x - mid) / wide if x is not None and wide else None for x in b])
        both = [[x for x in row if x is not None] for row in zip(*alike)]
        common = lasting([sum(x) / len(x) if x else None for x in both], o.step)
        if common:
            steps.setdefault("", common)
    while steps:                                    # the same place, a row more or less, is one line
        i = Counter(x[0] for x in steps.values()).most_common(1)[0][0]
        near = {s: x for s, x in steps.items() if abs(x[0] - i) <= 2}
        way = sum((z > a) - (z < a) for _, a, z in near.values())
        if len(near) > 1 or "" in near:                 # several, or all together: who else goes the same way there?
            for s, b in B.items():
                x = lasting(b, o.step, i) if s not in near else None
                if x and (x[2] - x[1]) * way > 0:
                    near[s] = x
        steps = {s: x for s, x in steps.items() if s not in near}
        alone = ""
        if near.pop("", None) and not near:
            near = {s: x for s, x in ((s, lasting(b, 0, i)) for s, b in B.items()) if x and (x[2] - x[1]) * way > 0}
            alone = ". No one series shows it by itself, all together do"
        j = i * o.block
        near = {s: x for s, x in near.items() if any(x[1:]) and not any(abs(j - h) <= 2 * o.block for h in jumps)}
        if near:
            size = median(100 * (z - a) / (abs(a) or abs(z)) for _, a, z in near.values())
            found.append(("STEP", 5 + 4 * len(near) / len(B), f"{places[j - 1]} | {places[j]}: the level changes by about "
                          f"{size:+.0f} % in {len(near)} of {len(B)} series ({name_list(list(near), 3)}){alone}"))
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
    p.add_argument("--step", type=float, default=6, help="how far a change of level must stand out from the scatter, in standard errors (6)")
    p.add_argument("--max", type=int, default=6, help="lines per sign (6)")
    o = p.parse_args(argv)
    for f in ("value", "by", "order", "skip"):
        setattr(o, f, [nfc(x.strip()) for x in getattr(o, f).split(",") if x.strip()])
    if o.block < 1:
        print("odd_places.py: --block takes 1 or more", file=sys.stderr)
        return 2
    worst = 0
    todo = [o.value] if o.wide or len(o.value) < 2 else [[v] for v in o.value]     # one measure at a time
    for v in todo:
        o.value = v
        if len(todo) > 1:
            print(f"==== {v[0]}")
        try:
            series, places, twice = load(o)
            found = look(series, places, o)
        except (Stop, OSError) as e:
            print(f"odd_places.py: {e}", file=sys.stderr)
            return 2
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
    sys.stdout.reconfigure(encoding="utf-8")     # a pipe on Windows is not, and would stop at the first letter it lacks
    raise SystemExit(main())
