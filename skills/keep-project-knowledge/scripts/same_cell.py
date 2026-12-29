#!/usr/bin/env python3
"""One quantity with two values: table cells of Markdown notes that share row and column names and hold different numbers.

    python3 same_cell.py notes/ [more folders or files]

Prints each such cell with all its values and places, newest file first. They are places to open and no verdict: two notes may
speak of two years, two versions or two definitions, and then the notes should say so. Folders named archive, old or history below
the one given are left out, and so are rows named by a number and names that stand twice in one file; the last lines count these. Prose is not read ("nine buses" here and "7 buses" there): search for the name of the quantity.
Status 0 nothing found, 1 something found, 2 nothing there to compare.
"""
import re
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path

NUMBER = re.compile(r"[~≈<>±]?\s*([-+\u2212\u2013]?)(\d+(?:[.,]\d+)*)\s*([^\d\s|]{0,8})(?:\s*\([^)]*\))?")
OLD = {"archive", "old", "history"}


def name(cell):
    return re.sub(r"\s+", " ", re.sub(r"\[([^\]]*)\]\([^)]*\)|[*_`]", r"\1", unicodedata.normalize("NFC", cell))).strip().casefold()


def cells(line):
    return [c.strip() for c in re.split(r"(?<!\\)\|", line.strip().removeprefix("|").removesuffix("|"))]


def tables(path):
    """(line, row name, column name, number as written) for every cell that is one number."""
    lines, head, fenced = path.read_text(encoding="utf-8", errors="replace").splitlines(), None, False
    for i, line in enumerate(lines):
        fenced ^= line.lstrip().startswith("```")
        if fenced or "|" not in line:
            head = None
        elif i + 1 < len(lines) and re.fullmatch(r"[\s|:-]*-[\s|:-]*", lines[i + 1]) and "|" in lines[i + 1]:
            head = [name(c) for c in cells(line)]
        elif head and not re.fullmatch(r"[\s|:-]+", line):
            row = cells(line)
            for column, cell in zip(head[1:], row[1:]):
                m = NUMBER.fullmatch(re.sub(r"[*_`]", "", cell).strip())
                if m and name(row[0]) and column:
                    yield i + 1, name(row[0]), column, ("-" if m[1] in "-\u2212\u2013" and m[1] else "") + m[2] + m[3]


def unit(text):
    return re.sub(r"^-?[\d.,]*\d", "", text).casefold()


def differ(texts):
    """Two numbers, or one number with two units. A cell without a unit may have it in the head of its column."""
    return len(values(texts)) > 1 or len({unit(t) for t in texts} - {"", "%"}) > 1


def value(text):
    """1,240 and 1240 are one number, and so are 0,5 and 0.50."""
    sign, text = (-1 if text.startswith("-") else 1), text.lstrip("-")
    digits = re.match(r"[\d.,]*\d", text)[0]
    digits = re.sub(r"[.,](?=\d{3}(?:\D|$))", "", digits) if not digits.startswith("0") else digits
    try:
        return sign * float(digits.replace(",", "."))
    except ValueError:
        return digits


def values(texts):
    """The different numbers among them. 46 % is 0.46, and 46 where the sign stands in the heading."""
    share = any("%" in t for t in texts)
    return {round(v / 100, 9) if share and isinstance(v, float) and ("%" in t or abs(v) > 1) else v for t in texts for v in [value(t)]}


def main(args):
    if not args:
        raise SystemExit(__doc__)
    if gone := [a for a in args if not Path(a).exists()]:
        print("not there:", *gone, file=sys.stderr)
        return 2
    files = {f for a in map(Path, args) for f in ([f for f in a.rglob("*.md") if not OLD & {p.casefold() for p in f.relative_to(a).parts[:-1]}] if a.is_dir() else [a])}
    if not files:
        print("no Markdown file there, so nothing was compared", file=sys.stderr)
        return 2
    found, twice, years = defaultdict(list), [], 0
    for f in sorted(files, key=lambda f: -f.stat().st_mtime):
        seen = defaultdict(list)
        for line, row, column, text in tables(f):
            if re.fullmatch(r"[\d.,\s]+", row):
                years += 1
            else:
                seen[row, column].append((f, line, text))
        for key, places in seen.items():
            if differ([t for _, _, t in places]):                      # twice in one file with two values: two tables of two things, or one of them is wrong
                twice.append((key, places))
            else:
                found[key].append(places[0])
    clashes = {k: p for k, p in found.items() if differ([t for _, _, t in p])}
    pairs = defaultdict(list)                                  # two tables that differ in thirty cells are one thing to look at
    for key, places in clashes.items():
        pairs[tuple(f for f, _, _ in places)].append((key, places))
    for group in pairs.values():
        for (row, column), places in group[:3]:
            print(f"{row} / {column}: " + ", ".join(f"{t} ({f}:{line})" for f, line, t in places))
        if len(group) > 3:
            print(f"    and {len(group) - 3} more cells in the same files")
    shared = sum(len(p) > 1 for p in found.values())
    print(f"{len(files)} files, {len(found)} named cells with a number, {shared} of them in more than one file, {len(clashes)} of those with different numbers in {len(pairs)} sets of files" + ("" if shared else ". So nothing was compared"))
    if twice:
        (row, column), places = twice[0]
        print(f"not compared: {len(twice)} cells whose names stand twice in one file with two values, such as {row} / {column} ({places[0][0]}:{places[0][1]} and {places[1][1]}). Two tables of two things, or a slip?")
    if years:
        print(f"not compared: {years} cells in rows that are named by a number, such as a year")
    return int(bool(clashes)) if shared else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
