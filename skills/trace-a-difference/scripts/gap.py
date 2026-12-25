#!/usr/bin/env python3
"""Take the gap between two result tables apart: which cases each side has, and where the rest comes from.

    gap.py old.csv new.csv --key site --key year --value cost
    gap.py old.csv new.csv --key site --value cost --value-b cost_total --by region --top 20 --tol 0.005

Each table has one row per case, the key columns name the case, and the value column holds the number.
The gap is new minus old. It is printed as three parts that add up to it exactly:

    cases only the new table has  -  cases only the old table has  +  change in the cases both have

then the cases that changed most, and with --by the share of each group in the change of shared cases.
With --fold-keys, names are matched without regard to case, accents, punctuation and spacing ("Bến Đò 2"
and "ben do-2"), and the output says how many cases matched only that way, since a join that drops
unmatched names does so silently.

Blank or unreadable values are counted and listed apart. They are never read as zero, and a case with a
blank on either side is left out of the sums and reported.

Ends with status 0 when the two tables agree within --tol, 1 when they differ, 2 when a table cannot be
used (a key that repeats, a column that is missing). Only the standard library is used.

What it cannot tell you: whether the two columns mean the same quantity, and which side is right.
"""
from __future__ import annotations

import argparse
import csv
import math
import re
import sys
import unicodedata
from collections import defaultdict


def number(text: str) -> float | None:
    t = (text or "").strip().replace("\u2212", "-")
    if not t:
        return None
    try:
        v = float(t)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def fold(text: str) -> str:
    t = unicodedata.normalize("NFKD", text.replace("\u0111", "d").replace("\u0110", "D"))
    t = "".join(c for c in t if not unicodedata.combining(c)).casefold()
    return re.sub(r"[^0-9a-z]+", " ", t).strip()


def load(path: str, keys: list[str], value: str, by: str | None, folded: bool = False) -> tuple[dict, dict, dict]:
    with open(path, newline="", encoding="utf-8-sig") as f:
        sample = f.read(4096)
        f.seek(0)
        try:
            dialect = csv.Sniffer().sniff(sample, delimiters=",;\t|")
        except csv.Error:
            dialect = csv.excel
        rows = list(csv.DictReader(f, dialect=dialect))
    if not rows:
        sys.exit(f"{path}: no rows")
    missing = [c for c in [*keys, value, *([by] if by else [])] if c not in rows[0]]
    if missing:
        print(f"{path}: no column {missing}; it has {list(rows[0])}", file=sys.stderr)
        sys.exit(2)
    values, groups, written, repeated = {}, {}, {}, []
    for r in rows:
        as_written = tuple(r[c].strip() for c in keys)
        k = tuple(map(fold, as_written)) if folded else as_written
        if k in values:
            repeated.append((written[k], as_written) if folded else as_written)
        values[k] = number(r[value])
        written[k] = as_written
        if by:
            groups[k] = r[by].strip()
    if repeated:
        why = "become the same once folded" if folded else "occur more than once"
        print(f"{path}: {len(repeated)} keys {why}, for example {repeated[:3]}. Add a key column or sum the rows first.", file=sys.stderr)
        sys.exit(2)
    return values, groups, written


def fmt(x: float) -> str:
    return f"{x:+,.6g}"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("old")
    ap.add_argument("new")
    ap.add_argument("--key", action="append", required=True, help="column that names a case, repeatable")
    ap.add_argument("--value", required=True, help="column with the number")
    ap.add_argument("--value-b", help="its name in the new table, when it differs")
    ap.add_argument("--by", help="column to split the change of shared cases by")
    ap.add_argument("--tol", type=float, default=0.0, help="differences up to this size count as equal (default 0)")
    ap.add_argument("--fold-keys", action="store_true", help="match names without regard to case, accents, punctuation and spacing")
    ap.add_argument("--top", type=int, default=10, help="how many of the largest changes to list")
    a = ap.parse_args()

    A, groups_a, names_a = load(a.old, a.key, a.value, a.by, a.fold_keys)
    B, groups_b, names_b = load(a.new, a.key, a.value_b or a.value, a.by, a.fold_keys)
    name = lambda k: " / ".join(names_b.get(k) or names_a[k])
    blank_a = sorted(k for k, v in A.items() if v is None)
    blank_b = sorted(k for k, v in B.items() if v is None)
    blank = set(blank_a) | set(blank_b)
    only_a = sorted(k for k in A if k not in B and k not in blank)
    only_b = sorted(k for k in B if k not in A and k not in blank)
    both = sorted(k for k in A if k in B and k not in blank)

    print(f"cases: old {len(A)}, new {len(B)}; in both {len(both)}, only old {len(only_a)}, only new {len(only_b)}")
    if a.fold_keys:
        loose = [k for k in A if k in B and names_a[k] != names_b[k]]
        if loose:
            print(f"matched only after folding the keys: {len(loose)}, for example " + "; ".join(f"{' / '.join(names_a[k])} = {' / '.join(names_b[k])}" for k in loose[:3]))
    for label, ks in (("blank or unreadable in old", blank_a), ("blank or unreadable in new", blank_b)):
        if ks:
            print(f"{label}: {len(ks)} (left out of every sum): {', '.join(map(name, ks[:8]))}{' ...' if len(ks) > 8 else ''}")

    tot_a = sum(A[k] for k in A if k not in blank)
    tot_b = sum(B[k] for k in B if k not in blank)
    part_a = sum(A[k] for k in only_a)
    part_b = sum(B[k] for k in only_b)
    diffs = {k: B[k] - A[k] for k in both}
    shared = sum(diffs.values())
    gap = tot_b - tot_a
    print(f"\ntotal: old {tot_a:,.6g}, new {tot_b:,.6g}, gap (new - old) {fmt(gap)}")
    print(f"  cases only in new   {fmt(part_b)}   ({len(only_b)} cases)")
    print(f"  cases only in old   {fmt(-part_a)}   ({len(only_a)} cases)")
    print(f"  cases in both       {fmt(shared)}   ({len(both)} cases)")
    rest = gap - (part_b - part_a + shared)
    print(f"  not accounted for   {fmt(rest)}   (rounding of the sums)")

    changed = sorted((k for k in both if abs(diffs[k]) > a.tol), key=lambda k: -abs(diffs[k]))
    up = sum(1 for k in changed if diffs[k] > 0)
    print(f"\nin both: {len(both) - len(changed)} equal within {a.tol:g}, {len(changed)} changed ({up} up, {len(changed) - up} down)")
    if changed:
        gross = sum(abs(diffs[k]) for k in changed)
        print(f"  the changes add to {fmt(shared)} net and {gross:,.6g} gross; a small net with a large gross means changes cancel")
        for k in changed[: a.top]:
            print(f"  {name(k):40} old {A[k]:,.6g}  new {B[k]:,.6g}  {fmt(diffs[k])}")
        if len(changed) > a.top:
            print(f"  ... {len(changed) - a.top} more, adding to {fmt(sum(diffs[k] for k in changed[a.top:]))}")
    for label, ks, T in (("only in old", only_a, A), ("only in new", only_b, B)):
        if ks:
            ks = sorted(ks, key=lambda k: -abs(T[k]))
            print(f"\n{label}: " + ", ".join(f"{name(k)} ({T[k]:,.6g})" for k in ks[: a.top]) + (" ..." if len(ks) > a.top else ""))

    if a.by and both:
        split: dict[str, list[float]] = defaultdict(lambda: [0.0, 0])
        moved = []
        for k in both:
            g = groups_b.get(k, "")
            if groups_a.get(k, "") != g:
                moved.append(k)
            split[g][0] += diffs[k]
            split[g][1] += 1
        print(f"\nchange of the cases in both, by {a.by} (as the new table groups them):")
        for g, (d, n) in sorted(split.items(), key=lambda x: -abs(x[1][0])):
            print(f"  {g or '(blank)':30} {fmt(d)}   ({n} cases)")
        if moved:
            print(f"  {len(moved)} cases sit in another group in the old table, for example {', '.join(map(name, moved[:3]))}")

    differ = bool(only_a or only_b or changed or blank)
    print("\n" + ("the two tables differ" if differ else "the two tables agree"))
    return int(differ)


if __name__ == "__main__":
    raise SystemExit(main())
