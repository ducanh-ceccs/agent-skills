#!/usr/bin/env python3
"""Take the gap between two result tables apart: which cases each side has, and where the rest comes from.

    gap.py old.csv new.csv                                  # start here: every column, no options needed
    gap.py old.csv new.csv --key site --key year --value cost
    gap.py old.csv new.csv --key site --value cost --value-b cost_total --by region --top 20 --tol 0.005
    gap.py old.csv new.csv --key id --value cost --number-keys --decimal comma --sep ";"

With two files and nothing else it finds the columns that name a case, says which it took, and prints one
line per column: in how many shared cases it changed, up or down, by how much in total, how many cases went
from a number to exactly 0 or from 0 to a number (often a missing value that a program filled in), and
where the change is largest. It then prints the command that takes the column that changed most apart.
When the columns are one quantity spread over time or place (month_1 ... month_12, 2020 ... 2025), the table
is wide: every cell is then a case, named by its row and its column, and the gap is taken apart at once.
--wide says so when the names do not show it, --value or --long says the opposite.

With --value, one column is taken apart. Each table has one row per case, the key columns name the case,
and the value column holds the number. The gap is new minus old, in three parts that add up to it exactly:

    cases only the new table has  -  cases only the old table has  +  change in the cases both have

then the cases that changed most, and with --by the share of each group in the change of shared cases.
Shares, rates and averages cannot be added up. When the name of the column says that it holds them (pct, share, rate, mean,
...), when every cell carries a percent sign, or when all values lie between 0 and 1, the changes of the single cases come
first and the sums last, with a word about it.

Keys are compared as text, without the spaces around them. With --fold-keys, names are matched without
regard to case, accents, punctuation and spacing ("Bến Đò 2" and "ben do-2"). With --number-keys, key
parts that are numbers are matched by value (1, 1.0 and 01). Without these options the output says how
many unmatched cases would find a partner with them, since a join that drops unmatched names does so
silently. With them it says how many cases matched only that way.

How the files are read, which the output states. The separator is the one of
, ; tab | that gives every row as many cells as the header, or --sep. Quotes follow the usual rule (a
quote inside a quoted cell is doubled). A value is read as a number when it is one in plain form. A
column written with decimal commas or with thousands separators is read when the file leaves no doubt
which is which ("3,5" and "1.234,5", or "1,234.5" and "1,234,567"), or with --decimal comma or point.
When the same unit or percent sign stands in every cell of both tables it is taken off. Everything else
(empty, text, NaN, inf, a unit in some cells only) counts as blank or unreadable. Such a value is never
read as zero: its case is left out of the sums on both sides, counted and listed, with the sum of what
the other side holds for those cases.

Ends with status 0 when the two tables agree within --tol (and --rtol, a share of the larger value), 1
when they differ, 2 when a table cannot be used: a key that repeats, no columns that name each case once,
a column that is missing or named twice, rows with more or fewer cells than the header, a number format that can be read two ways ("1,234"
with nothing else to go by), or a value column with no readable number. Only the standard library is
used, and both tables are held in memory (about half a gigabyte and five seconds per million rows). For tables far
larger than that, an outer join in pandas, polars or duckdb is the better tool.

What it cannot tell you: whether the two columns mean the same quantity in the same unit, and which
side is right. It also cannot see that "1.234" was meant as one thousand two hundred and thirty-four
when no cell in the column shows a decimal comma. What is checked mechanically is only this: every row
was read, no key repeats, and the three parts add up to the gap.
"""
from __future__ import annotations

import argparse
import csv
import difflib
import heapq
import io
import math
import re
import shlex
import statistics
import sys
import unicodedata
from collections import Counter, defaultdict
from fractions import Fraction

csv.field_size_limit(1 << 30)
GROUP = "[ \u00a0\u202f']"
SPACED = re.compile(rf"[+-]?\d{{1,3}}(?:{GROUP}\d{{3}})+(?:[.,]\d+)?$")
UNIT = re.compile(r"(?:(?P<pre>[$\u20ac\u00a3\u00a5\u20ab])\s*)?(?P<num>[+-]?[\d.,\s\u00a0\u202f']*\d)\s*(?P<suf>[^\d\s.,+\-][^\d]{0,11})?$")
ONE_COMMA_3 = re.compile(r"[+-]?[1-9]\d{0,2},\d{3}$")       # "1,234": thousands or a decimal comma
ONE_POINT_3 = re.compile(r"[+-]?[1-9]\d{0,2}\.\d{3}$")      # "1.234": a decimal point, or thousands in a comma file
COMMA_DEC = re.compile(r"[+-]?(?:\d{1,3}(?:\.\d{3})+|\d+),\d+(?:[eE][+-]?\d+)?$")
POINT_GROUPS = re.compile(r"[+-]?\d{1,3}(?:\.\d{3}){2,}$")
COMMA_GROUPS = re.compile(r"[+-]?\d{1,3}(?:,\d{3})+(?:\.\d+)?$")


quote = shlex.quote


class Unusable(Exception):
    pass


SHARE = re.compile(r"%|(?:^|[^a-z])(?:pct|percent|percentage|share|ratio|rate|fraction|proportion|probability|occupancy|efficiency|mean|average|avg|median"
                   r"|phan_?tram|ty_?le|ti_?le)(?:[^a-z]|$)|ph\u1ea7n tr\u0103m|t[\u1ef7\u1ec9] l\u1ec7", re.I)


def not_to_add(names: list[str], unit: str, values: list[float]) -> str:
    """Why the values look like shares, rates or averages, which have no total; '' when they do not."""
    if names and all(SHARE.search(re.sub(r"(?<=[a-z])(?=[A-Z])", "_", unicodedata.normalize("NFC", n))) for n in names):
        return f"the name {names[0]!r} says a share, a rate or an average"
    if unit == "%":
        return "every cell carries a percent sign"
    if len(values) >= 5 and all(0 <= v <= 1 for v in values) and any(v != int(v) for v in values):
        return "all values lie between 0 and 1, as shares do"
    return ""


def plain(text: str) -> float | None:
    """A number in plain form, finite, or None."""
    try:
        v = float(text)
    except ValueError:
        return None
    return v if math.isfinite(v) and "_" not in text else None


def fold(text: str) -> str:
    t = unicodedata.normalize("NFKD", text.replace("\u0111", "d").replace("\u0110", "D"))
    t = "".join(c for c in t if not unicodedata.combining(c)).casefold()
    return " ".join("".join(c if unicodedata.category(c)[0] in "LNM" else " " for c in t).split())      # letters of every script stay


def as_number(text: str) -> str:
    return text if plain(text) is None else str(Fraction(text))      # exact, so that long ids do not fall together


def find_sep(lines: str) -> str:
    """The separator that gives the first rows as many cells as the header, and the most cells."""
    best = ((0.0, 0), ",")
    for d in ",;\t|":
        rows = [r for r in csv.reader(io.StringIO(lines, newline=""), delimiter=d) if r]
        if rows and len(rows[0]) > 1:
            score = (sum(len(r) == len(rows[0]) for r in rows) / len(rows), len(rows[0]))
            best = max(best, (score, d), key=lambda x: x[0])
    return best[1]


def open_text(path: str) -> str:
    with open(path, "rb") as f:
        first = f.read(2)
    if first in (b"\xff\xfe", b"\xfe\xff"):
        return "utf-16"
    try:
        with open(path, encoding="utf-8-sig") as f:
            for _ in f:
                pass
        return "utf-8-sig"
    except UnicodeError:
        return "cp1252"


def rows_of(path: str, sep: str | None):
    """First (header, separator, encoding), then every row as text. Refuses a table whose rows do not fit its header."""
    encoding, ragged, n = open_text(path), [], 0
    with open(path, newline="", encoding=encoding) as f:
        start = "".join(f.readline() for _ in range(30))
        f.seek(0)
        sep = sep or find_sep(start)
        reader = csv.reader(f, delimiter=sep)
        header = [h.strip() for h in next(reader, [])]
        while header and not header[-1]:      # a separator at the end of every line
            header.pop()
        if not header:
            raise Unusable(f"{path}: the file is empty, or its first line names no column")
        yield header, sep, encoding
        for r in reader:
            if not r:
                continue
            if len(r) != len(header) and (len(r) < len(header) or any(x.strip() for x in r[len(header):])):
                ragged.append((reader.line_num, len(r)))
            else:
                n += 1
                yield r
    if ragged:
        raise Unusable(f"{path}: {len(ragged)} rows do not have the {len(header)} cells of the header, first at line {ragged[0][0]} ({ragged[0][1]} cells). "
                       f"A cell may hold the separator {sep!r} without quotes, or the separator is another one (--sep).")
    if not n:
        raise Unusable(f"{path}: no rows under the header")


def load(path: str, keys: list[str], value: str, by: str | None, sep: str | None) -> dict:
    """The key columns, one value column and one column of groups."""
    rows = rows_of(path, sep)
    header, sep, encoding = next(rows)
    where = {}
    for c in dict.fromkeys([*keys, value, *([by] if by else [])]):
        at = [i for i, h in enumerate(header) if h == c]
        if not at:
            near = difflib.get_close_matches(c, header, 5, 0.5)
            shown = ", ".join(header[:30]) + (f", and {len(header) - 30} more" if len(header) > 30 else "")
            raise Unusable(f"{path}: no column {[c]}" + (f"; close names: {near}" if near else "")
                           + f"; read with separator {sep!r} it has {len(header)} columns: {shown}")
        if len(at) > 1:
            raise Unusable(f"{path}: {len(at)} columns are named {c!r} (columns {', '.join(str(i + 1) for i in at)}); rename them so that it is clear which one is meant")
        where[c] = at[0]
    ki, vi, bi = [where[c] for c in keys], where[value], where[by] if by else None
    raw, groups, repeated = {}, {}, []
    for r in rows:
        k = tuple(r[i].strip() for i in ki)
        if k in raw:
            repeated.append(k)
        raw[k] = r[vi]
        if bi is not None:
            groups[k] = r[bi].strip()
    if repeated:
        raise Unusable(f"{path}: {len(repeated)} keys occur more than once, for example {repeated[:3]}. Add a key column or sum the rows first.")
    return {"path": path, "raw": raw, "groups": groups, "sep": sep, "encoding": encoding, "column": value}


def read_all(path: str, sep: str | None) -> dict:
    """The whole table as text: used when no value column was named."""
    rows = rows_of(path, sep)
    header, sep, encoding = next(rows)
    lines = list(rows)
    names = [h or f"(column {i + 1})" for i, h in enumerate(header)]
    twice = sorted(h for h, n in Counter(names).items() if n > 1)
    if twice:
        raise Unusable(f"{path}: columns with the same name: {', '.join(twice[:5])}; rename them so that it is clear which one is meant")
    return {"path": path, "sep": sep, "encoding": encoding, "at": {h: i for i, h in enumerate(names)}, "lines": lines}


def number_like(text: str) -> bool:
    s = text.strip().replace("\u2212", "-")
    if plain(s) is not None:
        return True
    u = split_unit(s) if s else None
    return bool(u and re.search(r"\d", u[0]))


def sort_columns(tables: list[dict]) -> tuple[list[str], list[str]]:
    """Columns of both tables: those that could name a case, and those that hold numbers."""
    names, nums = [], []
    for c in (c for c in tables[0]["at"] if c in tables[1]["at"]):
        cells = [r[t["at"][c]].strip() for t in tables for r in t["lines"]]
        filled = [x for x in cells if x]
        readable = sum(map(number_like, filled))
        whole = all(re.fullmatch(r"[+-]?\d{1,10}(?:\.0+)?", x) for x in filled)
        if not filled or readable < 0.5 * len(filled):
            names.append(c)
        else:
            nums.append(c)
            # Whole numbers with no blank and few distinct values can name a case too (year, month, seed, id).
            if whole and len(filled) == len(cells):
                names.append(c)
    return names, nums


def guess_key(tables: list[dict], names: list[str], nums: list[str]) -> list[str]:
    """The fewest columns, from the left, that name each row once in both tables. Text goes before whole numbers."""
    def once(cols):
        return all(len({tuple(r[t["at"][c]].strip() for c in cols) for r in t["lines"]}) == len(t["lines"]) for t in tables)
    order = [c for c in names if c not in nums] + [c for c in names if c in nums]
    for c in order:
        if once([c]) and (c not in nums or c == next(iter(tables[0]["at"])) or re.search(r"(?i)(^|_)(id|key|no|nr|code|year|date|time|hour|day|month|step|seq)$", c)):
            return [c]
    # Add whole-number columns only when their names say that they count or name something, or they stand left of the first measure.
    # With whole numbers only, the last one that is not named like an id is what was counted, and no key.
    idlike = re.compile(r"(?i)(^|_)(id|key|no|nr|code|year|date|time|hour|day|month|step|seq|seed)$")
    measures = [c for c in nums if c not in names] or [c for c in nums if not idlike.search(c)][-1:]
    left = list(tables[0]["at"]).index(measures[0]) if measures else len(tables[0]["at"])
    order = [c for c in order if c not in nums or list(tables[0]["at"]).index(c) < left]
    if not order or not once(order):
        return []
    kept = list(order)
    for c in reversed(order):                 # drop what is not needed
        less = [x for x in kept if x != c]
        if less and once(less):
            kept = less
    return kept


def stem(name: str) -> str:
    """The column name with every number and month replaced: "month_1" and "month_12" have one stem."""
    return re.sub(r"(?i)\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\b|\d+", "#", name)


def spread(nums: list[str]) -> list[str]:
    """The columns that look like one quantity spread over several columns: names equal but for a number or a month."""
    groups: dict[str, list[str]] = defaultdict(list)
    for c in nums:
        if "#" in stem(c):
            groups[stem(c)].append(c)
    best = max(groups.values(), key=len, default=[])
    return best if len(best) >= 4 and len(best) >= 0.8 * len(nums) else []


def column(t: dict, keys: list[str], value: str, by: str | None = None) -> dict:
    ki, vi = [t["at"][c] for c in keys], t["at"][value]
    out = {"path": t["path"], "sep": t["sep"], "encoding": t["encoding"], "column": value,
           "raw": {tuple(r[i].strip() for i in ki): r[vi] for r in t["lines"]}, "groups": {}}
    if by:
        out["groups"] = {tuple(r[i].strip() for i in ki): r[t["at"][by]].strip() for r in t["lines"]}
    return out


def melt(t: dict, keys: list[str], cols: list[str]) -> dict:
    ki = [t["at"][c] for c in keys]
    raw, groups = {}, {}
    for r in t["lines"]:
        k = tuple(r[i].strip() for i in ki)
        for c in cols:
            if c in t["at"]:
                raw[(*k, c)] = r[t["at"][c]]
                groups[(*k, c)] = " / ".join(k)
    return {"path": t["path"], "sep": t["sep"], "encoding": t["encoding"], "column": "every cell", "raw": raw, "groups": groups, "cols": cols}


def overview(old: dict, new: dict, keys: list[str], nums: list[str], names: list[str], a: argparse.Namespace) -> int:
    """One line per column. Status 1 when anything differs."""
    where = {n: {tuple(r[t["at"][c]].strip() for c in keys): r for r in t["lines"]} for n, t in (("old", old), ("new", new))}
    both = [k for k in where["old"] if k in where["new"]]
    only_a, only_b = [k for k in where["old"] if k not in where["new"]], [k for k in where["new"] if k not in where["old"]]
    name = lambda k: " / ".join(k)
    print(f"cases: old {len(where['old'])}, new {len(where['new'])}; in both {len(both)}, only old {len(only_a)}, only new {len(only_b)}")
    for label, ks in (("only in old", only_a), ("only in new", only_b)):
        if ks:
            print(f"  {label}: {', '.join(map(name, ks[:6]))}{' ...' if len(ks) > 6 else ''}")
    alone = False
    for label, x, y in (("old", old, new), ("new", new, old)):
        miss = [c for c in x["at"] if c not in y["at"]]
        if miss:
            alone = True
            print(f"columns only in {label}: {', '.join(miss[:12])}{f' and {len(miss) - 12} more' if len(miss) > 12 else ''}")
    if not both:
        print("no case is in both tables: look at the key columns first (--key, and --fold-keys or --number-keys with --value)")
        return 1
    rows, same, unread, text = [], [], [], []
    for c in nums:
        if c in keys:
            continue
        x, y = column(old, keys, c), column(new, keys, c)
        x["label"], y["label"] = "old", "new"
        try:
            said = numbers([x, y], a.decimal)
        except Unusable as e:
            unread.append(f"{c}: {str(e).split(': ', 1)[-1]}")
            continue
        A, B = x["vals"], y["vals"]
        pairs = [(k, A[k], B[k]) for k in both]
        moved = [(k, p, q) for k, p, q in pairs if p is not None and q is not None and abs(q - p) > max(a.tol, a.rtol * max(abs(p), abs(q)))]
        blank = sum((p is None) != (q is None) for _, p, q in pairs)
        zeros = [k for k, p, q in moved if (q == 0) != (p == 0)]
        tiny = sum(abs(q - p) <= 1e-9 * max(abs(p), abs(q)) for _, p, q in moved)
        odd = [k for k, p, q in pairs if p is None and q is None and x["unread"][k] != y["unread"][k]]
        if not moved and not blank and not odd:
            same.append(c)
            continue
        big = max(moved, key=lambda m: abs(m[2] - m[1]), default=None)
        rows.append({"c": c, "n": len(moved), "up": sum(q > p for _, p, q in moved), "net": math.fsum(q - p for _, p, q in moved),
                     "base": math.fsum(p for _, p, q in pairs if p is not None and q is not None), "zeros": zeros, "tiny": tiny, "blank": blank, "big": big, "said": said,
                     "odd": [f"{name(k)}: {x['unread'][k]!r} -> {y['unread'][k]!r}" for k in odd]})
    for c in names:
        if c not in nums and c not in keys:
            i, j = old["at"][c], new["at"][c]
            d = [k for k in both if where["old"][k][i].strip() != where["new"][k][j].strip()]
            (text.append((c, d)) if d else same.append(c))
    rows.sort(key=lambda r: (-abs(r["net"]) / (abs(r["base"]) or 1), -r["n"]))
    if rows:
        print(f"\ncolumns with numbers that differ in the {len(both)} shared cases, largest relative change first:")
        print(f"  {'column':28} {'changed':>9} {'up/down':>11} {'sum of old':>16} {'change':>16} {'':>8}  largest at")
        for r in rows[:a.top + 10]:
            k, p, q = r["big"] or (("",), 0.0, 0.0)
            share = f"{100 * r['net'] / abs(r['base']):+.1f} %" if r["base"] else ""
            at = f"{name(k)}: {num(p)} -> {num(q)}" if r["big"] else ""
            print(f"  {r['c'][:28]:28} {r['n']:>9} {str(r['up']) + '/' + str(r['n'] - r['up']):>11} {r['base']:>16,.6g} {r['net']:>+16,.6g} {share:>8}  {at}")
        if len(rows) > a.top + 10:
            print(f"  ... {len(rows) - a.top - 10} more columns (--top shows more)")
        for r in rows:
            if r["zeros"]:
                k = r["zeros"][0]
                print(f"  look: {r['c']}: {len(r['zeros'])} cases are exactly 0 on one side and not on the other, for example {name(k)}. A real zero, or a blank that was read as zero?")
            if r["tiny"]:
                print(f"  look: {r['c']}: {r['tiny']} of the {r['n']} changes are smaller than a billionth of the value, the size of rounding in the last digits (--rtol 1e-9 leaves them out)")
            if r["blank"]:
                print(f"  look: {r['c']}: {r['blank']} cases have a number on one side only")
            if r["odd"]:
                print(f"  look: {r['c']}: {len(r['odd'])} cases could not be read as a number on either side and differ, for example {r['odd'][0]}")
            for line in r["said"]:
                print(f"  read: {r['c']}: {line}")
    shares = [r["c"] for r in rows if not_to_add([r["c"]], "", [])]
    if shares:
        print(f"  shares, rates or averages by their name, so their sums mean nothing: {', '.join(shares[:8])}{' ...' if len(shares) > 8 else ''}")
    for c, d in text:
        k = d[0]
        print(f"  text differs in {c}: {len(d)} cases, for example {name(k)}: {where['old'][k][old['at'][c]].strip()!r} -> {where['new'][k][new['at'][c]].strip()!r}")
    for u in unread:
        print(f"  not read: {u}")
    if same:
        print(f"unchanged in all shared cases: {', '.join(same[:15])}{f' and {len(same) - 15} more' if len(same) > 15 else ''}")
    differ = bool(rows or text or unread or only_a or only_b)
    print("\n" + ("the two tables differ" if differ else "the two tables agree in every shared column" + (", and do not have the same columns" if alone else "")))
    if rows:
        flags = " ".join(f"--key {quote(k)}" for k in keys) + (f" --sep {quote(a.sep)}" if a.sep else "") + (f" --decimal {a.decimal}" if a.decimal else "")
        print(f"next: gap.py {quote(old['path'])} {quote(new['path'])} {flags} --value {quote(rows[0]['c'])}     (add --by <column> to split the change by group)")
    print("not in the tables: whether a column means the same quantity in the same unit on both sides, and which side is right.")
    return int(differ or alone)


def split_unit(text: str) -> tuple[str, str] | None:
    """("12,5", "kg") for "12,5 kg", ("12", "$") for "$12" and ("1,5", "") for "1,5"; None when the cell is no number."""
    m = UNIT.match(text)
    if not m or (m.group("pre") and m.group("suf")):
        return None
    return m.group("num"), (m.group("pre") or m.group("suf") or "").strip()


def numbers(tables: list[dict], decimal: str | None) -> list[str]:
    """Turn the raw cells of both tables into numbers or None. Returns what was assumed, as lines to print."""
    said = []
    # A unit is taken off only when every cell that holds a number, in both tables, carries the same one.
    units = set()
    for t in tables:
        for text in t["raw"].values():
            s = text.strip().replace("\u2212", "-")
            u = ("", "") if not s or plain(s) is not None else split_unit(s)
            if s and u:
                units.add(u[1])
    unit = next(iter(units)) if len(units) == 1 else ""
    if unit:
        said.append(f"the unit {unit!r} stands in every filled cell of both value columns and was taken off")
    elif units - {""}:
        said.append(f"some cells carry a unit ({', '.join(repr(u) for u in sorted(units - {''})[:4])}) and others do not, or not the same one: cells with a unit are counted as unreadable")

    def prep(text: str) -> str:
        s = text.strip().replace("\u2212", "-")
        if unit and s:
            u = split_unit(s)
            s = u[0].strip() if u and u[1] == unit else s
        return s

    for t in tables:
        raw, vals, odd, seen = t["raw"], {}, {}, defaultdict(list)
        for k, text in raw.items():
            s = prep(text)
            v = plain(s)
            if v is None and s:  # not a plain number: perhaps one written another way
                if SPACED.match(s):
                    s = re.sub(GROUP, "", s)
                    seen["spaced"].append(k)
                odd[k] = s
            vals[k] = v
        comma = [k for k, s in odd.items() if (COMMA_DEC.match(s) and not ONE_COMMA_3.match(s)) or POINT_GROUPS.match(s)]
        either = [k for k, s in odd.items() if ONE_COMMA_3.match(s)]
        point = [k for k, s in odd.items() if COMMA_GROUPS.match(s) and not ONE_COMMA_3.match(s)]
        how = decimal or "point"
        if not decimal and (comma or either):
            # A cell such as "3.14" speaks for the decimal point. "1.234" could be either, so it does not.
            pointed = next((s for s in (odd.get(k) or prep(raw[k]) for k, v in vals.items() if v is not None or k in odd)
                            if "." in s and "," not in s and plain(s) is not None and not ONE_POINT_3.match(s)), None)
            if comma and (point or pointed):
                raise Unusable(f"{t['path']}: column {t['column']!r} mixes two ways of writing numbers ({odd[comma[0]]!r} and {pointed or odd[point[0]]!r}). "
                               "Say which with --decimal comma or --decimal point; cells in the other form are then counted as unreadable.")
            if not (comma or point or pointed):
                raise Unusable(f"{t['path']}: column {t['column']!r} has {len(either)} values such as {odd[either[0]]!r} that can be read two ways "
                               "(thousands, or a decimal comma) and no cell that settles it. Say which with --decimal comma or --decimal point.")
            how = "comma" if comma else "point"
        if how == "comma":
            for k, text in raw.items():
                s = odd.get(k) or prep(text)
                if "," in s or "." in s:
                    if COMMA_DEC.match(s) or POINT_GROUPS.match(s) or ONE_POINT_3.match(s):
                        vals[k] = plain(s.replace(".", "").replace(",", "."))
                        seen["comma" if "," in s else "point as thousands"].append(k)
                    else:
                        vals[k] = None  # "3.14" in a column that uses the decimal comma
                elif k in odd:
                    vals[k] = plain(s)
        else:
            for k, s in odd.items():
                if COMMA_GROUPS.match(s):
                    vals[k] = plain(s.replace(",", ""))
                    seen["thousands"].append(k)
                else:
                    vals[k] = plain(s)
        for kind, text in (("comma", "written with a decimal comma"), ("thousands", "written with a comma between thousands"),
                           ("point as thousands", "with a point read as a thousands separator, because the column uses the decimal comma"),
                           ("spaced", "with spaces or apostrophes between thousands")):
            ks = [k for k in seen[kind] if vals[k] is not None]
            if ks:
                said.append(f"{t['label']}: {len(ks)} values {text}, for example {raw[ks[0]].strip()!r} read as {vals[ks[0]]:.12g}"
                            + ("" if decimal or kind == "spaced" else " (taken from the cells; --decimal sets it)"))
        t["vals"], t["rows"], t["unit"] = vals, len(raw), unit
        t["unread"] = {k: raw[k].strip() for k, v in vals.items() if v is None}
        del t["raw"]
    return said


def fmt(x: float) -> str:
    return f"{x + 0.0:+,.12g}"


def num(x: float) -> str:
    return f"{x + 0.0:,.12g}"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("old")
    ap.add_argument("new")
    ap.add_argument("--key", action="append", help="column that names a case, repeatable (found when not given)")
    ap.add_argument("--value", help="column to take apart; without it, every column is compared")
    ap.add_argument("--wide", action="store_true", help="every number column is the same quantity (months, years, sites as columns)")
    ap.add_argument("--long", action="store_true", help="the columns are different quantities, even if their names look alike")
    ap.add_argument("--value-b", help="its name in the new table, when it differs")
    ap.add_argument("--by", help="column to split the change of shared cases by")
    ap.add_argument("--tol", type=float, default=0.0, help="differences up to this size count as equal (default 0)")
    ap.add_argument("--rtol", type=float, default=0.0, help="differences up to this share of the larger value count as equal (default 0)")
    ap.add_argument("--fold-keys", action="store_true", help="match names without regard to case, accents, punctuation and spacing")
    ap.add_argument("--number-keys", action="store_true", help="match key parts that are numbers by value (1, 1.0 and 01)")
    ap.add_argument("--decimal", choices=("point", "comma"), help="how the value columns write decimals, when the files leave doubt")
    ap.add_argument("--sep", help="separator of both files, when it is not found (write tab as \\t)")
    ap.add_argument("--top", type=int, default=10, help="how many of the largest changes to list")
    a = ap.parse_args()

    sep = {"\\t": "\t", "tab": "\t"}.get(a.sep, a.sep)
    passed_over = []
    try:
        if a.value and a.key:
            old = load(a.old, a.key, a.value, a.by, sep)
            new = load(a.new, a.key, a.value_b or a.value, a.by, sep)
        else:
            old, new = read_all(a.old, sep), read_all(a.new, sep)
            names, nums = sort_columns([old, new])
            for c in [*(a.key or []), *([a.value] if a.value else []), *([a.by] if a.by else [])]:
                for t in (old, new) if c != a.value or not a.value_b else (old,):
                    if c not in t["at"]:
                        raise Unusable(f"{t['path']}: no column {[c]}; it has {', '.join(list(t['at'])[:30])}")
            if a.value_b and a.value_b not in new["at"]:
                raise Unusable(f"{new['path']}: no column {[a.value_b]}; it has {', '.join(list(new['at'])[:30])}")
            keys = a.key or (guess_key([old, new], names, nums) if a.wide else [])
            cols = [] if a.value or a.long else [c for c in nums if c not in keys] if a.wide else spread([c for c in nums if c not in keys])
            keys = keys or guess_key([old, new], [c for c in names if c not in cols], [c for c in nums if c not in cols])
            if not keys:
                raise Unusable("no columns were found that name each row once in both tables. Say which with --key (repeatable), or sum the rows first. "
                               f"Columns in both: {', '.join(c for c in old['at'] if c in new['at'])[:600]}")
            for t in (old, new):
                seen = [tuple(r[t["at"][c]].strip() for c in keys) for r in t["lines"]]
                if len(set(seen)) < len(seen):
                    again = Counter(seen).most_common(1)[0][0]
                    raise Unusable(f"{t['path']}: {len(seen) - len(set(seen))} keys occur more than once, for example {again}. Add a key column or sum the rows first.")
            if not a.key:
                print(f"key, found by trying: {', '.join(keys)} (--key sets it)")
            if a.value:
                old, new = column(old, keys, a.value, a.by), column(new, keys, a.value_b or a.value, a.by)
            elif cols:
                # A month or a site that only one table has is a case only one side has.
                alone = [c for x, y in ((old, new), (new, old)) for c in x["at"] if c not in y["at"]
                         and (stem(c) in {stem(k) for k in cols if "#" in stem(k)} or (a.wide and all(number_like(r[x["at"][c]]) or not r[x["at"][c]].strip() for r in x["lines"])))]
                cols = [*cols, *alone]
                print(f"read as a wide table: {len(cols)} columns hold one quantity ({', '.join(cols[:3])} ... {cols[-1]}), so a case is a row and a column (--long if they are different quantities)")
                rows = [{tuple(r[t["at"][c]].strip() for c in keys): r for r in t["lines"]} for t in (old, new)]
                rest = [c for c in dict.fromkeys([*old["at"], *new["at"]]) if c not in cols and c not in keys]
                passed_over = [c for c in rest if c not in old["at"] or c not in new["at"]
                               or any(r[old["at"][c]].strip() != rows[1][k][new["at"][c]].strip() for k, r in rows[0].items() if k in rows[1])]
                if rest:
                    print(f"left out here, compare them with --long: {', '.join(rest)}" + (f"; not the same in both tables: {', '.join(passed_over)}" if passed_over else ""))
                old, new, a.by = melt(old, keys, cols), melt(new, keys, cols), "/".join(keys)
            else:
                for label, t in (("old", old), ("new", new)):
                    print(f"{label}: {t['path']}, {len(t['lines'])} rows, {len(t['at'])} columns, separated by {t['sep']!r}" + ("" if t["encoding"] == "utf-8-sig" else f", read as {t['encoding']}"))
                return overview(old, new, keys, nums, names, a)
        old["label"], new["label"] = "old", "new"
        said = numbers([old, new], a.decimal)
        for t in (old, new):
            if len(t["unread"]) == t["rows"]:
                some = sorted({x for x in t["unread"].values() if x})[:3]
                raise Unusable(f"{t['path']}: no value in column {t['column']!r} could be read as a number ({t['rows']} rows, "
                               + (f"for example {some}" if some else "all empty") + "). Nothing was compared.")
        # Keys are matched as written, or loosened when asked. Two names of one table must not fall together.
        loosen = [f for f, on in ((as_number, a.number_keys), (fold, a.fold_keys)) if on]
        for t in (old, new):
            t["names"] = {}
            for k in t["vals"] if loosen else ():
                loose = k
                for f in loosen:
                    loose = tuple(map(f, loose))
                if loose in t["names"]:
                    why = "folded" if a.fold_keys else "read as numbers"
                    raise Unusable(f"{t['path']}: keys become the same once {why}, for example {[t['names'][loose], k]}. Add a key column or sum the rows first.")
                t["names"][loose] = k
    except Unusable as e:
        print(e, file=sys.stderr)
        return 2
    except (OSError, UnicodeError, csv.Error) as e:
        print(f"cannot read a table: {e}", file=sys.stderr)
        return 2

    def table(t):
        if not loosen:
            return t["vals"], t["groups"], (lambda k: k)
        return ({loose: t["vals"][k] for loose, k in t["names"].items()}, {loose: t["groups"].get(k, "") for loose, k in t["names"].items()},
                t["names"].__getitem__)
    (A, groups_a, written_a), (B, groups_b, written_b) = table(old), table(new)
    name = lambda k: " / ".join(" ".join(p.split()) for p in (written_b(k) if k in B else written_a(k)))
    blank_a = sorted(k for k, v in A.items() if v is None)
    blank_b = sorted(k for k, v in B.items() if v is None)
    blank = set(blank_a) | set(blank_b)
    only_a = [k for k in A if k not in B and k not in blank]
    only_b = [k for k in B if k not in A and k not in blank]
    both = [k for k in A if k in B and k not in blank]

    seps = {",": "comma", ";": "semicolon", "\t": "tab", "|": "bar"}
    for t in (old, new):
        print(f"{t['label']}: {t['path']}, column {t['column']!r}, {t['rows']} rows, separated by {seps.get(t['sep'], repr(t['sep']))}"
              + ("" if t["encoding"] == "utf-8-sig" else f", read as {t['encoding']}" + (" because it is not UTF-8" if t["encoding"] == "cp1252" else "")))
    for line in said:
        print(line)
    print(f"cases: old {len(A)}, new {len(B)}; in both {len(both)}, only old {len(only_a)}, only new {len(only_b)}")
    if not both:
        print("no case is in both tables with a number on each side, so no value was compared with its partner: look at the key columns first")
    if loosen:
        loose = [k for k in A if k in B and written_a(k) != written_b(k)]
        if loose:
            how = " and ".join(w for w, on in (("reading numbers in the keys by value", a.number_keys), ("folding the keys", a.fold_keys)) if on)
            print(f"matched only after {how}: {len(loose)}, for example " + "; ".join(f"{' / '.join(written_a(k))} = {' / '.join(written_b(k))}" for k in loose[:3]))
    unmatched_a, unmatched_b = [k for k in A if k not in B], [k for k in B if k not in A]
    if unmatched_a and unmatched_b and len(unmatched_a) + len(unmatched_b) > 600_000:
        print("hint: with this many unmatched cases, partners under --fold-keys or --number-keys were not looked for")
    elif unmatched_a and unmatched_b:
        for flag, f, on in (("--number-keys", as_number, a.number_keys), ("--fold-keys", fold, a.fold_keys)):
            if not on:
                loose_a = {tuple(map(f, written_a(k))): k for k in unmatched_a}
                twins = [loose_a[x] for x in {tuple(map(f, written_b(k))) for k in unmatched_b} if x in loose_a]
                if twins:
                    print(f"hint: {len(twins)} cases found on one side only would find a partner with {flag}, for example {' / '.join(written_a(min(twins)))!r}. "
                          "Whether they are the same case is for you to say.")
    for t, written, other, ks in ((old, written_a, B, blank_a), (new, written_b, A, blank_b)):
        if ks:
            texts = [t["unread"][written(k)] for k in ks]
            empty = sum(1 for x in texts if not x)
            kinds = sorted({x for x in texts if x})
            what = f"{empty} empty" + (f", {len(ks) - empty} not a number such as {', '.join(map(repr, kinds[:4]))}" if kinds else "")
            there = [other[k] for k in ks if other.get(k) is not None]
            print(f"blank or unreadable in {t['label']}: {len(ks)} ({what}; left out of every sum): {', '.join(map(name, ks[:8]))}{' ...' if len(ks) > 8 else ''}")
            if there:
                print(f"  the other table has numbers for {len(there)} of these cases, adding to {num(math.fsum(there))}, which the sums below leave out too")

    share = not_to_add(old.get("cols") or [old["column"], new["column"]], old["unit"], [v for T in (A, B) for v in T.values() if v is not None])
    tot_a = math.fsum(A[k] for k in A if k not in blank)
    tot_b = math.fsum(B[k] for k in B if k not in blank)
    part_a = math.fsum(A[k] for k in only_a)
    part_b = math.fsum(B[k] for k in only_b)
    diffs = {k: B[k] - A[k] for k in both}
    shared = math.fsum(diffs.values())
    gap = tot_b - tot_a

    def totals():
        print(f"\ntotal: old {num(tot_a)}, new {num(tot_b)}, gap (new - old) {fmt(gap)}")
        print(f"  cases only in new   {fmt(part_b)}   ({len(only_b)} cases)")
        print(f"  cases only in old   {fmt(-part_a)}   ({len(only_a)} cases)")
        print(f"  cases in both       {fmt(shared)}   ({len(both)} cases)")
        rest = gap - (part_b - part_a + shared)
        print(f"  not accounted for   {fmt(rest)}   (rounding of the sums)")
    if share:
        print(f"\nlook: {share}. Shares, rates and averages have no total, so the changes of the single cases come first here and the sums at the end.")
    else:
        totals()

    def unequal(k):
        d = abs(diffs[k])
        return d > a.tol and d > a.rtol * max(abs(A[k]), abs(B[k]))
    changed = [k for k in both if unequal(k)]
    largest = heapq.nsmallest(a.top, changed, key=lambda k: (-abs(diffs[k]), k))
    up = sum(1 for k in changed if diffs[k] > 0)
    within = f"{a.tol:g}" + (f" or {a.rtol:g} of the value" if a.rtol else "")
    print(f"\nin both: {len(both) - len(changed)} equal within {within}, {len(changed)} changed ({up} up, {len(changed) - up} down)")
    if changed:
        gross = math.fsum(abs(diffs[k]) for k in changed)
        net = math.fsum(diffs[k] for k in changed)
        if share:
            moves = sorted(diffs[k] for k in both)
            print(f"  change of a case: middle {fmt(statistics.median(moves))}, from {fmt(moves[0])} to {fmt(moves[-1])}; size of a change on average {num(gross / len(both))}")
        else:
            print(f"  the changes add to {fmt(net)} net and {num(gross)} gross; a small net with a large gross means changes cancel")
        tiny = sum(1 for k in changed if abs(diffs[k]) <= 1e-9 * max(abs(A[k]), abs(B[k])))
        if tiny and not a.rtol:
            print(f"  {tiny} of them are smaller than a billionth of the value, the size of rounding in the last digits; --rtol 1e-9 counts those as equal")
        zeros = [k for k in changed if (A[k] == 0) != (B[k] == 0)]
        if zeros:
            back = sum(A[k] == 0 for k in zeros)
            print(f"  look: {len(zeros)} cases are exactly 0 on one side only ({len(zeros) - back} in new, {back} in old)" + ("" if share else f", adding to {fmt(math.fsum(diffs[k] for k in zeros))}") + ": "
                  + ", ".join(map(name, zeros[:6])) + (" ..." if len(zeros) > 6 else "") + ". A real zero, or a blank that was read as zero?")
        ratios = sorted((B[k] / A[k], k) for k in both if A[k] and B[k])
        if len(ratios) >= 8:
            r = [x for x, _ in ratios]
            low, mid, high = r[len(r) // 4], statistics.median(r), r[(3 * len(r)) // 4]
            away = [k for x, k in ratios if abs(x - mid) > max(3 * (high - low), 1e-6 * abs(mid))]
            print(f"  new / old: middle value {mid:.5g}, half of the cases between {low:.5g} and {high:.5g}"
                  + (f"; {len(away)} far from that: " + ", ".join(f"{name(k)} ({B[k] / A[k]:.4g})" for k in sorted(away, key=lambda k: -abs(diffs[k]))[:4])
                     + (" ..." if len(away) > 4 else "") if away and len(away) < 0.25 * len(ratios) else ""))
        for k in largest:
            print(f"  {name(k):40} old {num(A[k])}  new {num(B[k])}  {fmt(diffs[k])}")
        if len(changed) > len(largest):
            print(f"  ... {len(changed) - len(largest)} more" + ("" if share else f", adding to {fmt(math.fsum([net, *(-diffs[k] for k in largest)]))}"))
    for label, ks, T in (("only in old", only_a, A), ("only in new", only_b, B)):
        if ks:
            first = heapq.nsmallest(a.top, ks, key=lambda k: (-abs(T[k]), k))
            print(f"\n{label}: " + ", ".join(f"{name(k)} ({num(T[k])})" for k in first) + (" ..." if len(ks) > a.top else ""))

    if a.by and both:
        split: dict[str, list] = defaultdict(lambda: [[], 0])
        moved = []
        for k in both:
            g = groups_b.get(k, "")
            if groups_a.get(k, "") != g:
                moved.append(k)
            split[g][0].append(diffs[k])
            split[g][1] += 1
        print(f"\nchange of the cases in both, by {a.by} (as the new table groups them):")
        for g, d, n in sorted(((g, math.fsum(d) / (n if share else 1), n) for g, (d, n) in split.items()), key=lambda x: -abs(x[1])):
            print(f"  {' '.join(g.split()) or '(blank)':30} {fmt(d)}{' on average' if share else ''}   ({n} cases)")
        if moved:
            print(f"  {len(moved)} cases sit in another group in the old table, for example {', '.join(map(name, moved[:3]))}")

    if share:
        print("\nThe sums, for the record (they mean something only if the values can be added up after all):", end="")
        totals()
    differ = bool(only_a or only_b or changed or blank or passed_over)
    print("\n" + ("the two tables differ" if differ else "the two tables agree"))
    same_name = old["column"] == new["column"]
    print("\nchecked here: every row of both files was read, no key repeats, and the three parts add up to the gap.")
    print("not checked, and not in the tables: whether " + (f"{old['column']!r} holds" if same_name else f"{old['column']!r} and {new['column']!r} hold")
          + " the same quantity in the same unit in both tables, and which side is right.")
    return int(differ)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except OverflowError:
        print("the numbers are too large to be added up", file=sys.stderr)
        raise SystemExit(2)
