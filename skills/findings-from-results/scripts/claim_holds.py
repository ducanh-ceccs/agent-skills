#!/usr/bin/env python3
"""Does the sentence stay true when the choices behind it change?

Give a table of results (.csv, one row per case and unit) and the sentence as a comparison. The script
makes the comparison again under every other choice you name and lists the ones under which it breaks:
other measures, other ways of summing, other cut-offs, each place or period by itself, each unit left
out in turn, an older or newer version of the table.

  claim_holds.py results.csv --case rule --value short --claim "signup < last_week" \\
      --unit school,year --within weekday --how mean,total,share>0 --cut "eaters>=100,150,200"

Claims
  "A > B", "A < B < C"        the order of the cases
  "A highest", "A lowest"     against all other cases in the table
  "A = B"                     no difference that matters: needs --margin 5% or --margin 0.3
  "peak month same"           every case has its largest value in the same month (any column)
  "peak month = 10"           every case has it there
Put a case name that holds " > " or " = " in double quotes. A file with one "name :: claim" per line
goes in with --claims. A measure can be a ratio of sums, such as short/eaters. For a table with one column
per month or year, --wide "month=m1:m12" turns the columns m1 to m12 into rows; the measure is then "value".
Numbers may stand as 1,200.5 or 1.200,5 or 1 200. Where 1,200 could mean two things, the output says how it was read.

What it reports beyond the count
  - whether the rows picked by --cut or --top contain the thing you study (--event "short>0")
  - whether two equal totals hide parts that moved in opposite directions
  - whether the cases cover the same units, and the answer on the units they share

What it cannot tell: whether a choice is defensible, whether one that you did not name would break the
sentence, what causes the difference, and whether the numbers in the table are right. A high share of
"holds" is no degree of proof: many choices use the same rows. Read which choice breaks it.

Status: 0 the claim held under every choice tried, 1 it broke or was too close under at least one,
2 the script could not run or a claim could not be assessed on the full table.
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
from collections import defaultdict
from pathlib import Path

csv.field_size_limit(1 << 30)
BLANK = {"", "na", "n/a", "nan", "none", "null", "-"}
TWO_WAYS = re.compile(r"[-+]?[1-9]\d{0,2}([.,])\d{3}")          # 1,234 is one thousand or 1.234
COMMA_DECIMAL = re.compile(r"[-+]?(?:\d+|\d{1,3}(?:\.\d{3})+),\d+|[-+]?\d{1,3}(?:\.\d{3}){2,}")
POINT_DECIMAL = re.compile(r"[-+]?(?:\d+|\d{1,3}(?:,\d{3})+)\.\d+|[-+]?\d{1,3}(?:,\d{3}){2,}")


class Stop(Exception):
    pass


class Ratio(str):
    """Two columns, the sum of one over the sum of the other. `of` holds their names."""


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


def unfold(rows, spec):
    """Columns first:last become rows, with the column name under `name` and the number under "value"."""
    name, _, span = spec.partition("=")
    first, _, last = span.partition(":")
    cols = list(rows[0])
    if not last or first not in cols or last not in cols or cols.index(first) > cols.index(last):
        raise Stop(f'cannot read --wide "{spec}". Write it like "month=m1:m12", with two columns of the table in order')
    span = cols[cols.index(first):cols.index(last) + 1]
    keep = [c for c in cols if c not in span]
    return [{**{c: r[c] for c in keep}, name: c, "value": r[c]} for r in rows for c in span]


def level_key(v):
    n = number(v)
    return (0, n, "") if n is not None else (1, 0.0, str(v))


# ---------------------------------------------------------------- the claim

def parse_claim(text, cases):
    t = text.strip()
    m = re.fullmatch(r"peak\s+(.+?)\s+same", t)
    if m:
        return ("peak", m.group(1).strip('"'), None)
    m = re.fullmatch(r"peak\s+(.+?)\s+=\s+(.+)", t)
    if m:
        return ("peak", m.group(1).strip('"'), m.group(2).strip('"'))
    m = re.fullmatch(r"(.+?)\s+(highest|lowest)", t)
    if m:
        return (m.group(2), check_case(m.group(1), cases), None)
    parts = re.split(r'\s+([<>=])\s+(?=(?:[^"]*"[^"]*")*[^"]*$)', t)
    if len(parts) < 3:
        raise Stop(f'cannot read the claim "{text}". Write it like "A > B", "A highest", "A = B" or "peak month same"')
    signs = set(parts[1::2])
    if len(signs) > 1:
        raise Stop(f'"{text}": use one sign throughout, or split it into two claims')
    names = [check_case(p, cases) for p in parts[0::2]]
    return ("same" if signs == {"="} else "order", names, signs.pop())


def check_case(name, cases):
    n = name.strip().strip('"')
    if n not in cases:
        raise Stop(f'no case called "{n}" in the table. The cases are: {", ".join(cases[:20])}')
    return n


# ---------------------------------------------------------------- numbers for one choice

def measure(rows, value, how):
    if isinstance(value, Ratio):
        a, b = value.of
        pairs = [(number(r.get(a)), number(r.get(b))) for r in rows]
        pairs = [(x, y) for x, y in pairs if x is not None and y is not None]
        den = sum(y for _, y in pairs)
        return sum(x for x, _ in pairs) / den if pairs and den else None
    xs = [x for x in (number(r.get(value)) for r in rows) if x is not None]
    if not xs:
        return None
    if how == "mean":
        return sum(xs) / len(xs)
    if how == "total":
        return sum(xs)
    if how == "max":
        return max(xs)
    if how == "min":
        return min(xs)
    m = re.fullmatch(r"share([<>]=?)(-?[\d.]+)", how)
    if m:
        return sum(1 for x in xs if compare(x, m.group(1), float(m.group(2)))) / len(xs)
    p = 50.0 if how == "median" else float(re.fullmatch(r"p(\d+(?:\.\d+)?)", how).group(1))
    xs.sort()
    k = (len(xs) - 1) * p / 100
    lo = int(k)
    hi = min(lo + 1, len(xs) - 1)
    return xs[lo] + (xs[hi] - xs[lo]) * (k - lo)


def compare(x, sign, y):
    return {">": x > y, "<": x < y, ">=": x >= y, "<=": x <= y, "=": x == y}[sign]


def fmt(x):
    if x is None:
        return "no value"
    if x == 0:
        return "0"
    return f"{x:.4g}" if abs(x) < 1e5 else f"{x:,.0f}"


def apart(a, b):
    big = max(abs(a), abs(b))
    return 100 * abs(a - b) / big if big else 0.0


def judge(claim, rows, case, value, how, margin):
    """(state, words) for one choice. States: holds, breaks, close, none."""
    kind, what, extra = claim
    by = defaultdict(list)
    for r in rows:
        by[r[case]].append(r)
    if kind == "peak":
        tops, flat = {}, []
        for c, rs in sorted(by.items()):
            lv = defaultdict(list)
            for r in rs:
                lv[r.get(what)].append(r)
            vals = {k: measure(v, value, how) for k, v in lv.items()}
            vals = {k: v for k, v in vals.items() if v is not None}
            if len(vals) < 2 or max(vals.values()) == min(vals.values()):
                flat.append(c)
                continue
            top = max(vals.values())
            tops[c] = sorted((k for k, v in vals.items() if v == top), key=level_key)
        if len(tops) < (1 if extra is not None else 2):
            return "none", "no peak to compare"
        words = "; ".join(f"{c}: {'/'.join(map(str, t))}" for c, t in sorted(tops.items()))
        words += f" (no peak to read in {', '.join(flat)})" if flat else ""
        if any(len(t) > 1 for t in tops.values()):
            return "close", words + " (a tie)"
        found = {t[0] for t in tops.values()}
        ok = found == {extra} if extra is not None else len(found) == 1
        return ("holds" if ok else "breaks"), words
    names = what if isinstance(what, list) else [what] + sorted(c for c in by if c != what)
    vals = {c: measure(by.get(c, []), value, how) for c in names}
    gone = [c for c in names if vals[c] is None]
    if gone or len(names) < 2:
        return "none", "no value for " + ", ".join(gone) if gone else "nothing to compare with"
    words = ", ".join(f"{c} {fmt(vals[c])}" for c in names[:6]) + (" ..." if len(names) > 6 else "")

    def lim(a, b):
        big = max(abs(a), abs(b))               # sums that differ in the fifteenth digit are equal
        return max(margin[0] * big if margin[1] else margin[0], 1e-12 * big)

    if kind == "same":
        v = list(vals.values())
        bad = [1 for i in range(len(v)) for j in range(i) if abs(v[i] - v[j]) > lim(v[i], v[j])]
        return ("breaks" if bad else "holds"), words + f" ({apart(max(v), min(v)):.0f} % apart)"
    if kind == "order":
        pairs = list(zip(names, names[1:]))
        sign = 1 if extra == ">" else -1
    else:
        pairs = [(what, c) for c in names[1:]]
        sign = 1 if kind == "highest" else -1
    gaps = [(sign * (vals[a] - vals[b]), lim(vals[a], vals[b]), a, b) for a, b in pairs]
    near = min(gaps, key=lambda g: g[0])
    far = f"{apart(vals[near[2]], vals[near[3]]):.0f} %"
    words += (f" ({near[2]} against {near[3]} goes the other way, by {far})" if near[0] < 0 and len(gaps) > 1
              else f" ({far} apart)" if len(gaps) == 1 else f" (closest pair {far} apart)")
    if any(g < -l for g, l, *_ in gaps):
        return "breaks", words
    if any(g <= l for g, l, *_ in gaps):
        return "close", words + (" (equal)" if abs(near[0]) <= 1e-12 * max(abs(vals[near[2]]), abs(vals[near[3]])) else " (inside the margin)")
    return "holds", words


# ---------------------------------------------------------------- the choices

def cut_rows(rows, spec):
    col, sign, v = spec
    return [r for r in rows if (n := number(r.get(col))) is not None and compare(n, sign, v)]


def top_rows(rows, case, col, n):
    by = defaultdict(list)
    for r in rows:
        if number(r.get(col)) is not None:
            by[r[case]].append(r)
    return [r for rs in by.values() for r in sorted(rs, key=lambda r: -number(r[col]))[:n]]


def parse_cut(text):
    m = re.fullmatch(r"\s*(.+?)\s*(>=|<=|>|<|=)\s*(-?[\d.]+(?:\s*,\s*-?[\d.]+)*)\s*", text)
    if not m:
        raise Stop(f'cannot read "{text}". Write it like "eaters>=100,150,200"')
    return [(m.group(1), m.group(2), float(v)) for v in m.group(3).split(",")]


def hidden_moves(rows, case, value, pair, cols):
    """Equal totals whose parts moved against each other."""
    if isinstance(value, Ratio):
        return []
    a, b = pair
    out = []
    for col in cols:
        d = defaultdict(float)
        size = 0.0
        for r in rows:
            x = number(r.get(value))
            if x is None or r[case] not in pair:
                continue
            d[r.get(col)] += x if r[case] == a else -x
            size += abs(x) if r[case] == b else 0
        net, gross = abs(sum(d.values())), sum(abs(v) for v in d.values())
        if size and gross > 3 * net and (gross - net) / 2 > 0.05 * size:
            up = max(d, key=d.get)
            down = min(d, key=d.get)
            out.append(f"{a} against {b}: the totals differ by {fmt(net)}, but between the levels of {col} "
                       f"{fmt((gross - net) / 2)} moved. Most in {col} {up} ({fmt(d[up])} more) and "
                       f"{col} {down} ({fmt(-d[down])} less)")
    return out


def run(name, text, tables, o):
    base_file, base = tables[0]
    cases = sorted({r[o.case] for r in base}, key=level_key)
    claim = parse_claim(text, cases)
    if claim[0] == "peak" and claim[1] not in base[0]:
        raise Stop(f'no column "{claim[1]}"')
    if claim[0] == "same" and not o.margin[0]:
        raise Stop(f'"{text}" says there is no difference that matters, so it needs --margin (such as 5% or 0.3): '
                   "how large a difference would matter?")
    used = [claim[1]] if claim[0] == "peak" else []
    v0, h0 = o.value[0], o.how[0]
    unit_word = "" if isinstance(v0, Ratio) else f", {h0} over rows"
    print(f"CLAIM   {name + ': ' if name else ''}{text}")
    state0, words0 = judge(claim, base, o.case, v0, h0, o.margin)
    print(f"base    {state0}: {words0}   [{v0}{unit_word}, {len(base)} rows]")

    groups = defaultdict(list)          # heading -> [(label, state, words)]

    def add(group, label, rows, value=v0, how=h0):
        s, w = judge(claim, rows, o.case, value, how, o.margin)
        groups[group].append((label, s, w))

    H = "How it was measured"
    for v in o.value:
        for h in ([h0] if isinstance(v, Ratio) else o.how):
            if (v, h) != (v0, h0):
                add(H, v if isinstance(v, Ratio) else f"{h} of {v}", base, v, h)
    subsets = [(f"{c}{s}{v:g}", cut_rows(base, (c, s, v))) for c, s, v in o.cut]
    subsets += [(f"the {n} rows of each case with most {c}", top_rows(base, o.case, c, n)) for c, n in o.top]
    for label, rs in subsets:
        inside = ""
        if o.event:
            all_e = len(cut_rows(base, o.event))
            e = len(cut_rows(rs, o.event))
            inside = f" [contains {e} of {all_e} rows with {o.event[0]}{o.event[1]}{o.event[2]:g}]"
        s, w = judge(claim, rs, o.case, v0, h0, o.margin)
        groups[H].append((label, s, w + inside))
    if o.cross:
        for v in o.value:
            for h in ([h0] if isinstance(v, Ratio) else o.how):
                for label, rs in subsets:
                    if (v, h) != (v0, h0):
                        add("Two choices at once", f"{h} of {v}, {label}", rs, v, h)
    for col in o.within:
        if col in used:
            continue
        for lv in sorted({r.get(col) for r in base}, key=level_key):
            add("Where and when", f"{col} {lv}", [r for r in base if r.get(col) == lv])
    for col in o.unit:
        if col in used:
            continue
        have = defaultdict(set)
        for r in base:
            if number(r.get(v0.of[0] if isinstance(v0, Ratio) else v0)) is not None:
                have[r.get(col)].add(r[o.case])
        shared = {lv for lv, cs in have.items() if len(cs) == len(cases)}
        if len(shared) < len(have):
            miss = [str(lv) for lv in sorted(set(have) - shared, key=level_key)]
            add("Same units for every case", f"only the {col}s that every case has ({len(shared)} of {len(have)}; "
                f"not {', '.join(miss[:6])}{' ...' if len(miss) > 6 else ''})",
                [r for r in base if r.get(col) in shared])
        for lv in sorted(have, key=level_key):
            add("Without one unit", f"without {col} {lv}", [r for r in base if r.get(col) != lv])
        alone = [(lv, judge(claim, [r for r in base if r.get(col) == lv], o.case, v0, h0, o.margin)[0])
                 for lv in sorted(have, key=level_key)]
        ok = [lv for lv, s in alone if s == "holds"]
        no = [str(lv) for lv, s in alone if s in ("breaks", "close")]
        groups["_alone"].append((col, len(ok), len(ok) + len(no), no))
    for path, rows in tables[1:]:
        s, w = ("none", f"no column {o.case} or {v0}")
        if o.case in rows[0]:
            try:
                parse_claim(text, sorted({r[o.case] for r in rows}, key=level_key))
                s, w = judge(claim, rows, o.case, v0, h0, o.margin)
            except Stop as e:
                w = str(e)
        groups["Other versions of the table"].append((Path(path).name, s, w))

    broke = state0 != "holds"
    for g, items in groups.items():
        if g == "_alone":
            continue
        ran = [i for i in items if i[1] != "none"]
        held = sum(i[1] == "holds" for i in ran)
        broke |= held < len(ran)
        print(f"\n{g}: holds in {held} of {len(ran)}" + (f", {len(items) - len(ran)} not assessed" if len(ran) < len(items) else ""))
        show = items if o.rows or g == "Other versions of the table" else [i for i in items if i[1] != state0 or "[contains" in i[2]]
        for label, s, w in show if o.rows else show[:o.max]:
            print(f"  {dict(holds='holds ', breaks='BREAKS', close='CLOSE ', none='not assessed')[s]}  {label}: {w}")
        if not o.rows and len(show) > o.max:
            print(f"  ... and {len(show) - o.max} more (--rows shows all)")
    for col, ok, n, no in groups["_alone"]:
        print(f"\nEach {col} by itself: {ok} of {n} say the same" + (f"; not {', '.join(no[:10])}{' ...' if len(no) > 10 else ''}" if no else ""))
    if claim[0] in ("same", "order"):
        for pair in zip(claim[1], claim[1][1:]):
            for line in hidden_moves(base, o.case, v0, pair, o.within + o.unit):
                print("\nHidden in the total. " + line)
    print()
    return (2 if state0 == "none" else 1 if broke else 0), state0, groups


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("table", nargs="+", help="results as .csv; more files with the same columns count as other versions")
    p.add_argument("--case", required=True, help="column that names the cases being compared")
    p.add_argument("--value", required=True, help="measure, or several separated by commas; the first is the base")
    p.add_argument("--claim", action="append", default=[])
    p.add_argument("--claims", help='file with one claim per line, "name :: claim" or just the claim; # starts a comment')
    p.add_argument("--how", default="mean", help="mean (default), total, median, max, min, p90, share>0; several with commas")
    p.add_argument("--unit", default="", help="columns whose levels are left out one by one (years, sites, people)")
    p.add_argument("--within", default="", help="columns whose levels are looked at one by one (place, season, type)")
    p.add_argument("--cut", action="append", default=[], help='keep only some rows: "eaters>=100,150,200"')
    p.add_argument("--top", action="append", default=[], help='keep the rows with most of something: "eaters:5,20,100"')
    p.add_argument("--event", help='what you are studying, such as "short>0": counts how much of it each cut contains')
    p.add_argument("--only", action="append", default=[], help='use only these rows throughout: "plan=B"')
    p.add_argument("--wide", help='one column per period: "month=m1:m12" turns them into rows, measure "value"')
    p.add_argument("--margin", default="0", help="difference that does not matter, 5%% or 0.3; needed for =")
    p.add_argument("--cross", action="store_true", help="also combine measures with cuts, two choices at a time")
    p.add_argument("--rows", action="store_true", help="show every choice, not only those that change the answer")
    p.add_argument("--max", type=int, default=8, help="how many lines to list per group (8)")
    o = p.parse_args(argv)
    try:
        for k in ("value", "how", "unit", "within"):
            setattr(o, k, [nfc(x.strip()) for x in getattr(o, k).split(",") if x.strip()])
        for h in o.how:
            if not re.fullmatch(r"mean|total|median|max|min|p\d+(\.\d+)?|share[<>]=?-?[\d.]+", h):
                raise Stop(f'unknown way of summing "{h}"')
        o.case = nfc(o.case)
        m = o.margin.replace(" ", "")
        if not re.fullmatch(r"\d*\.?\d+%?", m):
            raise Stop(f'cannot read --margin "{o.margin}". Write it like 5% or 0.3')
        o.margin = (float(m.rstrip("%")) / 100, True) if m.endswith("%") else (float(m), False)
        o.cut = [c for t in o.cut for c in parse_cut(nfc(t))]
        tops = [re.fullmatch(r"(.+):([\d, ]+)", nfc(t)) or t for t in o.top]
        for t in tops:
            if isinstance(t, str):
                raise Stop(f'cannot read --top "{t}". Write it like "eaters:5,20"')
        o.top = [(t.group(1).strip(), int(n)) for t in tops for n in t.group(2).split(",") if n.strip()]
        o.event = parse_cut(nfc(o.event))[0] if o.event else None
        tables = []
        for f in o.table:
            rows = read(f)
            if o.wide:
                rows = unfold(rows, o.wide)
            for t in o.only:
                c, _, v = (x.strip() for x in nfc(t).partition("="))
                if c not in rows[0]:
                    raise Stop(f'{f}: no column "{c}"')
                rows = [r for r in rows if r[c] == v]
            if not rows:
                raise Stop(f"{f}: no rows left after --only")
            tables.append((f, rows))
        cols = set(tables[0][1][0])
        for i, v in enumerate(o.value):
            if "/" in v and v not in cols:                  # a heading such as km/h is one column
                o.value[i] = v = Ratio(v)
                halves = [(v[:k], v[k + 1:]) for k, x in enumerate(v) if x == "/"]
                v.of = next((h for h in halves if set(h) <= cols), halves[0])
        used = list(dict.fromkeys(c for v in o.value for c in (v.of if isinstance(v, Ratio) else [v])))
        need = [o.case] + o.unit + o.within + used + [c[0] for c in o.cut] + [c for c, _ in o.top]
        for c in need + ([o.event[0]] if o.event else []):
            if c not in cols:
                raise Stop(f'no column "{c}". The columns are: {", ".join(sorted(cols))}')
        for c in used:
            if all(number(r[c]) is None for r in tables[0][1]):
                raise Stop(f'column "{c}" holds no numbers')
        for path, rows in tables:
            for c in dict.fromkeys(used + [c[0] for c in o.cut]):
                odd = [r[c] for r in rows if number(r.get(c, "")) is None and r.get(c, "").lower() not in BLANK]
                if odd:
                    print(f"note: {Path(path).name}: {len(odd)} cell{'s' * (len(odd) > 1)} of {c} {'are no numbers and are' if len(odd) > 1 else 'is no number and is'} "
                          f"left out, such as {', '.join(dict.fromkeys(odd[:9]))}")
        todo = [("", nfc(c)) for c in o.claim]
        if o.claims:
            for line in nfc(Path(o.claims).read_text(encoding="utf-8-sig")).splitlines():
                line = line.split("#", 1)[0].strip()
                if line:
                    a, sep, b = line.partition("::")
                    todo.append((a.strip(), b.strip()) if sep else ("", line))
        if not todo:
            raise Stop("no claim given: use --claim or --claims")
        worst, table = 0, []
        for name, text in todo:
            code, state, groups = run(name, text, tables, o)
            worst = max(worst, code)
            bad = [g.lower() for g, it in groups.items() if g != "_alone" and any(i[1] in ("breaks", "close") for i in it)]
            alone = [f"{col} {', '.join(no[:4])}{' ...' if len(no) > 4 else ''}" for col, _, _, no in groups["_alone"] if no]
            table.append((name or text, state, bad, alone, any(it for g, it in groups.items() if g != "_alone")))
        if len(todo) > 1:
            print("IN SHORT")
            for name, state, bad, alone, tried in table:
                print(f"  {name}: {state} on the full table" + (f"; breaks under: {', '.join(bad)}" if bad else "" if state != "holds" else "; no other choice broke it" if tried else "; no other choice was tried")
                      + (f"; not so by itself: {'; '.join(alone)}" if alone else ""))
            print()
        print('A break under "where and when" is a condition and belongs in the sentence. A break under "how it was measured"')
        print("is a limit of the claim: say which measure it holds for and why that one answers the question. Choices you did")
        print("not name were not tried.")
        return worst
    except (Stop, OSError, ValueError) as e:
        print(f"claim_holds.py: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")     # a pipe on Windows is not, and would stop at the first letter it lacks
    raise SystemExit(main())
