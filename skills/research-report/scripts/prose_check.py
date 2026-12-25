#!/usr/bin/env python3
"""Mechanical checks of a Markdown document before it goes out, and a cut of one section by its heading.

    prose_check.py report.md                      # all checks with the built-in rules
    prose_check.py report.md --rules house.json   # your own banned characters, phrases and placeholders
    prose_check.py report.md --max-words 400      # also flag sections longer than this
    prose_check.py report.md --section "Method"   # print that section only, and stop

What is checked, with line numbers:
- characters and phrases you do not want (built in: the long dash), outside code, links and tables;
- placeholders left behind (built in: TBD, TODO, XXX, N/A, ???, lorem ipsum, "citation needed"), tables included;
- table rows whose number of cells differs from the header row;
- links and images that point to a local file that is not there;
- a heading that jumps a level, and two headings with the same text;
- words per section, so that a section that outgrew the others shows.

The rules file is JSON; every key is optional and replaces the built-in list of the same name:
    {"banned": ["\\u2014", ";"], "banned_regex": ["\\\\bvery\\\\b"], "placeholders": ["TBD", "to be confirmed"]}

Status 0 when nothing was found, 1 when something was, 2 when the file cannot be read, so it can run as a
hook or before a commit. Only the standard library is used.

It reads form, not sense: a clean result says nothing about whether the text is clear, true or complete.
Word counts split on spaces, which suits languages written with spaces.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote

RULES = {"banned": ["\u2014"], "banned_regex": [],
         "placeholders": ["TBD", "TODO", "XXX", "N/A", "???", "lorem ipsum", "citation needed"]}
FENCE = re.compile(r"^\s*(```|~~~)")
HEAD = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
LINK = re.compile(r"!?\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")


def strip_inline(line: str) -> str:
    """The line without code spans and without link targets and bare addresses."""
    line = re.sub(r"`[^`]*`", " ", line)
    line = re.sub(r"\]\([^)]*\)", "]", line)
    return re.sub(r"<?\bhttps?://\S+>?", " ", line)


def cells(line: str) -> int:
    body = re.sub(r"`[^`]*`", "", line).replace("\\|", "")
    return len(body.strip().strip("|").split("|"))


def section(lines: list[str], wanted: str) -> list[str] | None:
    """Lines from the heading that matches to the next heading of the same or a higher level."""
    inside, level, out, fenced = False, 0, [], False
    for line in lines:
        if FENCE.match(line):
            fenced = not fenced
        m = None if fenced else HEAD.match(line)
        if m and not inside and wanted.lower() in m.group(2).lower():
            inside, level = True, len(m.group(1))
        elif m and inside and len(m.group(1)) <= level:
            break
        if inside:
            out.append(line)
    return out or None


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--rules", help="JSON file with banned, banned_regex, placeholders")
    ap.add_argument("--max-words", type=int, help="flag sections with more words than this")
    ap.add_argument("--section", help="print the section whose heading contains this text, and stop")
    a = ap.parse_args()
    try:
        path = Path(a.file)
        lines = path.read_text(encoding="utf-8").split("\n")
        rules = {**RULES, **(json.loads(Path(a.rules).read_text(encoding="utf-8")) if a.rules else {})}
        patterns = [(re.compile(re.escape(b)), repr(b) if len(b) == 1 else b) for b in rules["banned"]]
        patterns += [(re.compile(r, re.I), r) for r in rules["banned_regex"]]
        holders = [(re.compile(r"(?<![\w/])" + re.escape(p) + r"(?![\w/])", re.I if p.islower() else 0), p) for p in rules["placeholders"]]
    except (OSError, ValueError, re.error) as e:
        print(f"cannot read: {e}", file=sys.stderr)
        return 2
    if a.section:
        cut = section(lines, a.section)
        if cut is None:
            print(f"no heading contains {a.section!r}", file=sys.stderr)
            return 1
        print("\n".join(cut))
        return 0

    found: list[tuple[int, str]] = []
    counts: list[list] = [["(before the first heading)", 0, 0]]
    seen: dict[str, int] = {}
    fenced, width, last_level = False, None, 0
    for n, line in enumerate(lines, 1):
        if FENCE.match(line):
            fenced, width = not fenced, None
            continue
        if fenced:
            continue
        m = HEAD.match(line)
        if m:
            level, title = len(m.group(1)), m.group(2)
            if last_level and level > last_level + 1:
                found.append((n, f"heading jumps from level {last_level} to {level}: {title}"))
            if title.lower() in seen:
                found.append((n, f"same heading as line {seen[title.lower()]}: {title}"))
            seen.setdefault(title.lower(), n)
            last_level = level
            counts.append([title, 0, n])
        is_row = line.lstrip().startswith("|")
        if is_row:
            if re.fullmatch(r"\s*\|?[\s:|-]+\|?\s*", line) and "-" in line:
                pass
            elif width is None:
                width = cells(line)
            elif cells(line) != width:
                found.append((n, f"table row has {cells(line)} cells, the header has {width}"))
        else:
            width = None
        plain = strip_inline(line)
        if not is_row and not m:
            counts[-1][1] += len(re.findall(r"\w[\w'’.-]*", plain))
        if not is_row:
            for rx, name in patterns:
                for hit in rx.finditer(plain):
                    found.append((n, f"not wanted: {name}   ...{plain[max(0, hit.start() - 30): hit.end() + 30].strip()}..."))
        for rx, name in holders:
            if rx.search(plain):
                found.append((n, f"placeholder left: {name}"))
        for target in LINK.findall(line):
            if re.match(r"[a-z][a-z0-9+.-]*:|#|//", target, re.I):
                continue
            local = unquote(target.split("#")[0].split("?")[0])
            if local and not (path.parent / local).exists() and not Path(local).exists():
                found.append((n, f"link to a file that is not there: {target}"))
    for title, words, n in counts:
        if a.max_words and words > a.max_words:
            found.append((n, f"section has {words} words, over {a.max_words}: {title}"))

    for n, what in sorted(found):
        print(f"{a.file}:{n}: {what}")
    total = sum(c[1] for c in counts)
    print(f"\nwords by section ({total} in all, tables and code left out):")
    for title, words, n in counts:
        if words or n:
            print(f"  {words:>6}  {title}")
    print(f"\n{len(found)} findings" if found else "\nnothing found by these checks")
    return int(bool(found))


if __name__ == "__main__":
    raise SystemExit(main())
