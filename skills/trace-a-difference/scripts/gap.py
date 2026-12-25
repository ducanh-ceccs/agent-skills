#!/usr/bin/env python3
"""Take the gap between two result tables apart: which cases each side has, and where the rest comes from.

    gap.py old.csv new.csv --key site --key year --value cost
    gap.py old.csv new.csv --key site --value cost --value-b cost_total --by region --top 20 --tol 0.005
    gap.py old.csv new.csv --key id --value cost --number-keys --decimal comma --sep ";"

Each table has one row per case, the key columns name the case, and the value column holds the number.
The gap is new minus old. It is printed as three parts that add up to it exactly:

    cases only the new table has  -  cases only the old table has  +  change in the cases both have

then the cases that changed most, and with --by the share of each group in the change of shared cases.

Keys are compared as text, without the spaces around them. With --fold-keys, names are matched without
regard to case, accents, punctuation and spacing ("Bến Đò 2" and "ben do-2"). With --number-keys, key
parts that are numbers are matched by value (1, 1.0 and 01). Without these options the output says how
many unmatched cases would find a partner with them, since a join that drops unmatched names does so
silently. With them it says how many cases matched only that way.

How the files are read, all of it stated in the first lines of the output. The separator is the one of
, ; tab | that gives every row as many cells as the header, or --sep. Quotes follow the usual rule (a
quote inside a quoted cell is doubled). A value is read as a number when it is one in plain form. A
column written with decimal commas or with thousands separators is read when the file leaves no doubt
which is which ("3,5" and "1.234,5", or "1,234.5" and "1,234,567"), or with --decimal comma or point.
When the same unit or percent sign stands in every cell of both tables it is taken off. Everything else
(empty, text, NaN, inf, a unit in some cells only) counts as blank or unreadable. Such a value is never
read as zero: its case is left out of the sums on both sides, counted and listed, with the sum of what
the other side holds for those cases.

Ends with status 0 when the two tables agree within --tol (and --rtol, a share of the larger value), 1
when they differ, 2 when a table cannot be used: a key that repeats, a column that is missing or named
twice, rows with more or fewer cells than the header, a number format that can be read two ways ("1,234"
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
import sys
import unicodedata
from collections import defaultdict

csv.field_size_limit(1 << 30)
GROUP = "[ \u00a0\u202f']"
SPACED = re.compile(rf"[+-]?\d{{1,3}}(?:{GROUP}\d{{3}})+(?:[.,]\d+)?$")
UNIT = re.compile(r"(?:(?P<pre>[$\u20ac\u00a3\u00a5\u20ab])\s*)?(?P<num>[+-]?[\d.,\s\u00a0\u202f']*\d)\s*(?P<suf>[^\d\s.,+\-][^\d]{0,11})?$")
ONE_COMMA_3 = re.compile(r"[+-]?[1-9]\d{0,2},\d{3}$")       # "1,234": thousands or a decimal comma
ONE_POINT_3 = re.compile(r"[+-]?[1-9]\d{0,2}\.\d{3}$")      # "1.234": a decimal point, or thousands in a comma file
COMMA_DEC = re.compile(r"[+-]?(?:\d{1,3}(?:\.\d{3})+|\d+),\d+(?:[eE][+-]?\d+)?$")
POINT_GROUPS = re.compile(r"[+-]?\d{1,3}(?:\.\d{3}){2,}$")
COMMA_GROUPS = re.compile(r"[+-]?\d{1,3}(?:,\d{3})+(?:\.\d+)?$")


class Unusable(Exception):
    pass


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
    return re.sub(r"[^0-9a-z]+", " ", t).strip()


def as_number(text: str) -> str:
    v = plain(text)
    if v is None:
        return text
    return str(int(v)) if v == int(v) and abs(v) < 1e15 else repr(v)


def find_sep(lines: str) -> str:
    """The separator that gives the first rows as many cells as the header, and the most cells."""
    best = ((0.0, 0), ",")
    for d in ",;\t|":
        rows = [r for r in csv.reader(io.StringIO(lines), delimiter=d) if r]
        if rows and len(rows[0]) > 1:
            score = (sum(len(r) == len(rows[0]) for r in rows) / len(rows), len(rows[0]))
            best = max(best, (score, d), key=lambda x: x[0])
    return best[1]


def read(path: str, keys: list[str], value: str, by: str | None, sep: str | None, encoding: str) -> dict:
    with open(path, newline="", encoding=encoding) as f:
        start = "".join(f.readline() for _ in range(30))
        f.seek(0)
        sep = sep or find_sep(start)
        rows = csv.reader(f, delimiter=sep)
        header = [h.strip() for h in next(rows, [])]
        if not header:
            raise Unusable(f"{path}: the file is empty")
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
        ki, vi, bi, n = [where[c] for c in keys], where[value], where[by] if by else None, len(header)
        raw, groups, written, repeated, ragged = {}, {}, {}, [], []
        for r in rows:
            if not r:
                continue
            if len(r) != n and (len(r) < n or any(x.strip() for x in r[n:])):
                ragged.append((rows.line_num, len(r)))
                continue
            k = tuple(r[i].strip() for i in ki)
            if k in raw:
                repeated.append(k)
            raw[k] = r[vi]
            if bi is not None:
                groups[k] = r[bi].strip()
    if ragged:
        raise Unusable(f"{path}: {len(ragged)} rows do not have the {n} cells of the header, first at line {ragged[0][0]} ({ragged[0][1]} cells). "
                       f"A cell may hold the separator {sep!r} without quotes, or the separator is another one (--sep).")
    if repeated:
        raise Unusable(f"{path}: {len(repeated)} keys occur more than once, for example {repeated[:3]}. Add a key column or sum the rows first.")
    if not raw:
        raise Unusable(f"{path}: no rows under the header")
    return {"path": path, "raw": raw, "groups": groups, "sep": sep, "encoding": encoding, "column": value}


def load(path: str, keys: list[str], value: str, by: str | None, sep: str | None) -> dict:
    with open(path, "rb") as f:
        first = f.read(2)
    encoding = "utf-16" if first in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig"
    try:
        return read(path, keys, value, by, sep, encoding)
    except UnicodeError:
        return read(path, keys, value, by, sep, "cp1252")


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
        t["vals"], t["rows"] = vals, len(raw)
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
    ap.add_argument("--key", action="append", required=True, help="column that names a case, repeatable")
    ap.add_argument("--value", required=True, help="column with the number")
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
    try:
        old = load(a.old, a.key, a.value, a.by, sep)
        new = load(a.new, a.key, a.value_b or a.value, a.by, sep)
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
    except OSError as e:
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

    tot_a = math.fsum(A[k] for k in A if k not in blank)
    tot_b = math.fsum(B[k] for k in B if k not in blank)
    part_a = math.fsum(A[k] for k in only_a)
    part_b = math.fsum(B[k] for k in only_b)
    diffs = {k: B[k] - A[k] for k in both}
    shared = math.fsum(diffs.values())
    gap = tot_b - tot_a
    print(f"\ntotal: old {num(tot_a)}, new {num(tot_b)}, gap (new - old) {fmt(gap)}")
    print(f"  cases only in new   {fmt(part_b)}   ({len(only_b)} cases)")
    print(f"  cases only in old   {fmt(-part_a)}   ({len(only_a)} cases)")
    print(f"  cases in both       {fmt(shared)}   ({len(both)} cases)")
    rest = gap - (part_b - part_a + shared)
    print(f"  not accounted for   {fmt(rest)}   (rounding of the sums)")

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
        print(f"  the changes add to {fmt(net)} net and {num(gross)} gross; a small net with a large gross means changes cancel")
        tiny = sum(1 for k in changed if abs(diffs[k]) <= 1e-9 * max(abs(A[k]), abs(B[k])))
        if tiny and not a.rtol:
            print(f"  {tiny} of them are smaller than a billionth of the value, the size of rounding in the last digits; --rtol 1e-9 counts those as equal")
        for k in largest:
            print(f"  {name(k):40} old {num(A[k])}  new {num(B[k])}  {fmt(diffs[k])}")
        if len(changed) > len(largest):
            print(f"  ... {len(changed) - len(largest)} more, adding to {fmt(math.fsum([net, *(-diffs[k] for k in largest)]))}")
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
        for g, d, n in sorted(((g, math.fsum(d), n) for g, (d, n) in split.items()), key=lambda x: -abs(x[1])):
            print(f"  {' '.join(g.split()) or '(blank)':30} {fmt(d)}   ({n} cases)")
        if moved:
            print(f"  {len(moved)} cases sit in another group in the old table, for example {', '.join(map(name, moved[:3]))}")

    differ = bool(only_a or only_b or changed or blank)
    print("\n" + ("the two tables differ" if differ else "the two tables agree"))
    same_name = old["column"] == new["column"]
    print("\nchecked here: every row of both files was read, no key repeats, and the three parts add up to the gap.")
    print("not checked, and not in the tables: whether " + (f"{old['column']!r} holds" if same_name else f"{old['column']!r} and {new['column']!r} hold")
          + " the same quantity in the same unit in both tables, and which side is right.")
    return int(differ)


if __name__ == "__main__":
    raise SystemExit(main())
