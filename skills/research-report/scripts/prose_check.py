#!/usr/bin/env python3
"""Mechanical checks of a Markdown document before it goes out, and a cut of one section by its heading.

    prose_check.py report.md                      # all checks with the built-in rules
    prose_check.py report.md --rules house.json   # your own banned characters, phrases and placeholders
    prose_check.py report.md --max-words 400      # also flag sections longer than this
    prose_check.py report.md --section "Method"   # print that section only, and stop

What is checked, with line numbers:
- characters and phrases you do not want (built in: the long dash), outside code, links, tables, HTML
  comments and the front matter;
- placeholders left behind (built in: TBD, TODO, XXX, N/A, ???, lorem ipsum, "citation needed"), tables,
  HTML comments and front matter included, since a note to yourself in a comment still goes out;
- table rows whose number of cells differs from the header row;
- links, images, reference definitions and src or href in HTML that point to a local file that is not there;
- a heading that jumps a level, a heading without text, and two headings with the same text (it says
  whether they share a parent, since "Method" under two chapters is usual and "Method" twice in one is not);
- words per section, so that a section that outgrew the others shows;
- a file without any text.

Headings are lines that start with # and lines underlined with === or ---. Code is what stands between
fences of ``` or ~~~; a block marked only by four spaces of indent is read as text.

--section prints the section whose heading is exactly the text given (capitals aside), or, when none is,
the one heading that contains it. When several different headings contain it, it prints nothing and
lists them. When several headings have the very same text, it prints the first and names the lines of the
others on the error stream.

The rules file is JSON; every key is optional and replaces the built-in list of the same name:
    {"banned": ["\\u2014", ";"], "banned_regex": ["\\\\bvery\\\\b"], "placeholders": ["TBD", "to be confirmed"]}
A key it does not know, or a value that is no list of texts, is refused with status 2.

Status 0 when nothing was found, 1 when something was, 2 when the file cannot be read, so it can run as a
hook or before a commit. Only the standard library is used. The file must be UTF-8.

What was checked is form: signs, leftovers, cell counts, link targets, heading levels. What was not checked
is sense: whether the text is clear, true or complete, whether a table holds the right values, whether a
link that exists leads to the right file, and whether "TODO" in a sentence is a leftover or a word you
meant. Word counts split on spaces, which suits languages written with spaces.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path
from urllib.parse import unquote

RULES = {"banned": ["\u2014"], "banned_regex": [],
         "placeholders": ["TBD", "TODO", "XXX", "N/A", "???", "lorem ipsum", "citation needed"]}
FENCE = re.compile(r"^\s*(`{3,}(?!.*`)|~{3,})")          # ```x = 1``` on one line is code in the line and opens nothing
HEAD = re.compile(r"^ {0,3}(#{1,6})(?:[ \t]+(.*?))?(?:[ \t]+#+)?[ \t]*$")
UNDERLINE = re.compile(r"^ {0,3}(={2,}|-{2,})[ \t]*$")
COMMENT = re.compile(r"(?s)<!--.*?-->")
LINK = re.compile(r"!?\[[^\]]*\]\(\s*(?:<([^>\n]+)>|((?:[^()\s]|\([^()\s]*\))+))(?:\s+[\"'(][^\n]*?[\"')])?\s*\)")
REF_DEF = re.compile(r"^ {0,3}\[(?!\^)[^\]]+\]:\s*(?:<([^>\n]+)>|(\S+))")
HTML_TARGET = re.compile(r"<(?:img|a|source|video|audio|iframe|embed|link|script)\b[^>]*?\b(?:src|href)\s*=\s*[\"']([^\"']+)[\"']", re.I)


def strip_inline(line: str) -> str:
    """The line without code spans, link targets, bare addresses and HTML tags."""
    line = re.sub(r"`[^`]*`", " ", line)
    line = re.sub(r"\]\([^)]*\)", "]", line)
    line = re.sub(r"<?\bhttps?://\S+>?", " ", line)
    return re.sub(r"</?[A-Za-z][^>]*>", " ", line)


def cells(line: str) -> int:
    body = re.sub(r"`[^`]*`", "", line).replace("\\|", "").replace("\\$", "")
    # A bar inside a formula is not a cell border. A formula opens with $ before a non-space and closes
    # with $ after a non-space and not before a digit, so that two prices in one row are not taken for one.
    body = re.sub(r"\$(?!\s)[^$]*?(?<!\s)\$(?!\d)", "", body)
    return len(body.strip().strip("|").split("|"))


def layout(lines: list[str]) -> tuple[list[str], list[str], list[str], list[tuple[int, int, str]], int]:
    """Text lines (code, comments and front matter blanked), comment lines, front-matter lines, the headings, and the
    line of a code block that is never closed (0 when there is none)."""
    n = len(lines)
    text, front = list(lines), [""] * n
    if lines and lines[0].strip() == "---":
        end = next((i for i in range(1, n) if lines[i].strip() in ("---", "...")), None)
        if end is not None:
            for i in range(end + 1):
                front[i], text[i] = lines[i], ""
    fence, opened = None, 0
    for i in range(n):
        m = FENCE.match(text[i])
        if fence is None and m:
            fence, opened = m.group(1), i + 1
            text[i] = ""
        elif fence is not None:
            closing = m and m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence) and not text[i].strip().strip(fence[0])
            text[i] = ""
            if closing:
                fence = None
    joined = "\n".join(text)
    keep = lambda m: re.sub(r"[^\n]", " ", m.group())
    comments = [""] * n
    for m in COMMENT.finditer(joined):
        first = joined.count("\n", 0, m.start())
        for k, part in enumerate(m.group().split("\n")):
            comments[first + k] += part + " "
    text = COMMENT.sub(keep, joined).split("\n")
    heads = []
    for i, line in enumerate(text):
        m = HEAD.match(line)
        if m:
            heads.append((i + 1, len(m.group(1)), (m.group(2) or "").strip()))
        elif (UNDERLINE.match(line) and i > 0 and text[i - 1].strip() and (i == 1 or not text[i - 2].strip())
              and not re.match(r"\s*([|>#]|[-*+]\s|\d+[.)]\s)", text[i - 1]) and not UNDERLINE.match(text[i - 1])):
            heads.append((i, 1 if "=" in line else 2, text[i - 1].strip()))
    return text, comments, front, sorted(heads), opened if fence else 0


def section(lines: list[str], heads: list[tuple[int, int, str]], wanted: str) -> tuple[list[str] | None, list[tuple[int, int, str]]]:
    """Lines from the heading that fits to the next heading of the same or a higher level, and all headings that fit."""
    fits = [h for h in heads if h[2].lower() == wanted.lower()] or [h for h in heads if wanted.lower() in h[2].lower()]
    if not fits or len({h[2].lower() for h in fits}) > 1:
        return None, fits
    start, level, _ = fits[0]
    end = next((n for n, lv, _ in heads if n > start and lv <= level), len(lines) + 1)
    return lines[start - 1:end - 1], fits


def own_rules(path: str) -> dict:
    """The rules file of the user, refused when a key or a value would do nothing."""
    keys = f"The keys are {', '.join(RULES)}, each with a list of texts."
    own = json.loads(unicodedata.normalize("NFC", Path(path).read_text(encoding="utf-8-sig")))
    if not isinstance(own, dict):
        raise ValueError(f"{path} takes an object with the keys and lists of texts. {keys}")
    unknown = [k for k in own if k not in RULES]
    if unknown:
        raise ValueError(f"{path}: there is no key called {', '.join(unknown)}. {keys}")
    for k, v in own.items():
        if not isinstance(v, list) or not all(isinstance(x, str) and x for x in v):
            raise ValueError(f"{path}: {k} takes a list of texts, none of them empty. {keys}")
    return own


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--rules", help="JSON file with banned, banned_regex, placeholders")
    ap.add_argument("--max-words", type=int, help="flag sections with more words than this")
    ap.add_argument("--section", help="print the section with this heading, and stop")
    a = ap.parse_args()
    try:
        path = Path(a.file)
        lines = unicodedata.normalize("NFC", path.read_text(encoding="utf-8-sig")).split("\n")
        rules = {**RULES, **(own_rules(a.rules) if a.rules else {})}
        patterns = [(re.compile(re.escape(b)), repr(b) if len(b) == 1 else b) for b in rules["banned"]]
        patterns += [(re.compile(r, re.I), r) for r in rules["banned_regex"]]
        holders = [(re.compile(r"(?<![\w/])" + re.escape(p) + r"(?![\w/])", re.I if p.islower() else 0), p) for p in rules["placeholders"]]
    except UnicodeDecodeError as e:
        print(f"cannot read: {a.file} is not UTF-8 text ({e})", file=sys.stderr)
        return 2
    except (OSError, ValueError, re.error, TypeError, AttributeError) as e:
        print(f"cannot read: {e}", file=sys.stderr)
        return 2
    text, comments, front, heads, open_fence = layout(lines)
    if a.section:
        cut, fits = section(lines, heads, unicodedata.normalize("NFC", a.section))
        if cut is None:
            if not fits:
                print(f"no heading contains {a.section!r}", file=sys.stderr)
            else:
                print(f"{len(fits)} headings fit {a.section!r}, so none was printed. Give the full text of one:", file=sys.stderr)
                for n, level, title in fits:
                    print(f"  line {n}: {'#' * level} {title}", file=sys.stderr)
            return 1
        print("\n".join(cut))
        if len(fits) > 1:  # twins cannot be told apart by their text, so the first is printed and the rest are named
            print(f"note: {len(fits)} headings have this text; the first was printed (line {fits[0][0]}), the others are on line "
                  f"{', '.join(str(n) for n, _, _ in fits[1:])}", file=sys.stderr)
        return 0

    found: list[tuple[int, str]] = []
    if not any(line.strip() for line in lines):
        found.append((1, "the file has no text"))
    if open_fence:
        found.append((open_fence, "this code block is never closed, so nothing after it was checked"))
    counts: list[list] = [["(before the first heading)", 0, 0]]
    seen: dict[str, list[tuple[int, str]]] = {}
    parents: dict[int, str] = {}
    head_at = {n: (level, title) for n, level, title in heads}
    underlines = {n + 1 for n, _, _ in heads if not HEAD.match(text[n - 1])}
    width, last_level = None, 0
    for n, line in enumerate(text, 1):
        for where, extra in (("in an HTML comment", comments[n - 1]), ("in the front matter", front[n - 1])):
            for rx, name in holders:
                if extra and rx.search(extra):
                    found.append((n, f"placeholder left {where}: {name}"))
        if n in head_at:
            level, title = head_at[n]
            parent = " > ".join(parents[k] for k in sorted(parents) if k < level)
            for k in [k for k in parents if k >= level]:
                del parents[k]
            parents[level] = title
            if last_level and level > last_level + 1:
                found.append((n, f"heading jumps from level {last_level} to {level}: {title}"))
            if not title:
                found.append((n, "heading without text"))
            elif title.lower() in seen:
                earlier = seen[title.lower()]
                twin = next((line for line, its_parent in earlier if its_parent == parent), None)
                same = "under the same parent heading" if twin else "under another parent heading"
                found.append((n, f"same heading as line {twin or earlier[0][0]}, {same}: {title}"))
            if title:
                seen.setdefault(title.lower(), []).append((n, parent))
            last_level = level
            counts.append([title or "(heading without text)", 0, n])
        m = n in head_at or n in underlines
        is_row = line.lstrip().startswith("|")
        if is_row:
            if re.fullmatch(r"\s*\|?[\s:|-]+\|?\s*", line) and "-" in line:
                if width is not None and cells(line) != width:
                    found.append((n, f"the line of dashes under the table header has {cells(line)} cells, the header has {width}"))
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
        targets = [x or y for x, y in LINK.findall(re.sub(r"`[^`]*`", " ", line))] + [x or y for x, y in REF_DEF.findall(line)] + HTML_TARGET.findall(line)
        for target in targets:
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
    print(f"\nwords by section ({total} in all; tables, code, comments and front matter left out):")
    for title, words, n in counts:
        if words or n:
            print(f"  {words:>6}  {title}")
    if found:
        print(f"\n{len(found)} finding{'s' if len(found) != 1 else ''}")
    else:
        print("\nnothing found by these checks. They read form only (signs, leftovers, tables, links, headings), not sense.")
    return int(bool(found))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")     # a pipe on Windows is not, and would stop at the first letter it lacks
    raise SystemExit(main())
