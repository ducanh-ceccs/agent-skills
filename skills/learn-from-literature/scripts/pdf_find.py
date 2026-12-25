#!/usr/bin/env python3
r"""Find a phrase in a PDF with its page number, or print some pages of it as text.

    pdf_find.py paper.pdf "capacity factor"
    pdf_find.py paper.pdf "capacity factor" --ignore-case --context 200 --pages 4-9
    pdf_find.py paper.pdf "Table \d+" --regex
    pdf_find.py paper.pdf --pages 3-5

The first three forms print each hit on one line: the page of the PDF file (which is often not the
number printed on the page), then --context characters before and after it (default 80), with the
hit between >> and <<. The last form prints the pages as text, each under a header with its number.
--pages takes numbers and ranges such as 3, 3-5, 3-5,9 or 12- and also limits a search to them.

The search runs on text in which a word broken at a line end is whole again, ligatures such as the
single sign for "fi" are two letters, curly quotes are straight, all dashes are hyphens, and every
run of spaces and line breaks is one space. A phrase that is broken across lines or across two
pages is therefore still found, and a hit that runs over a page break names both pages (p.3-4).
PATTERN gets the same treatment, so write it as plain text. A hyphen between two letters of PATTERN
also matches where the PDF text has lost it, because some versions of pdftotext join "well-" and "known" at a line end
into "wellknown". With --regex this is not done for you: write well-?known.

The text comes from the program `pdftotext` (poppler) in its reading-order mode. Without that
program the script stops and says so. A page without a text layer is named as such, since a scan
needs OCR before anything can be found on it. At most --max hits are printed (default 50).

Ends with status 0 when there is a hit or pages were printed, 1 when there is no hit, 2 when the
file or the program cannot be used. Only the standard library is used.

What it cannot tell you: that something is absent. No hit may mean another wording or spelling, a
page header or footnote between two halves of a sentence, a table or formula whose text comes out
in another order, or a scan. And a hit is a place to read, not a reading: open the page and read
the passage before you write what the paper says.
"""
from __future__ import annotations

import argparse
import bisect
import re
import shutil
import subprocess
import sys

M = "\ue000"  # stands for a hyphen at a line end that may or may not belong to the word

LIG_MAP = {"\ufb00": "ff", "\ufb01": "fi", "\ufb02": "fl", "\ufb03": "ffi", "\ufb04": "ffl", "\ufb05": "st", "\ufb06": "st"}
QUOTE_MAP = {c: "'" for c in "\u2018\u2019\u201a\u201b\u2032\u2039\u203a"} | {c: '"' for c in "\u201c\u201d\u201e\u201f\u2033\u00ab\u00bb"}
DASH_MAP = {c: "-" for c in "\u2010\u2011\u2012\u2013\u2014\u2015\u2212"}
CHARS = str.maketrans({**LIG_MAP, **QUOTE_MAP, **DASH_MAP})
INVISIBLE = re.compile("[\u00ad\u200b-\u200f\u2060\ufeff]")
LINE_END_HYPHEN = re.compile(r"(?<=\w)[-\u00ad\u2010\u2011]\n\s*(?=(\S))")
PAGE_END_HYPHEN = re.compile(r"\w(-)$")


def stop(message: str) -> None:
    print(message, file=sys.stderr)
    sys.exit(2)


def plain(text: str) -> str:
    """One spelling for what only typesetting tells apart. A line-end hyphen before a small letter becomes M."""
    text = LINE_END_HYPHEN.sub(lambda m: M if m.group(1).islower() else "-", text)
    text = INVISIBLE.sub("", text).translate(CHARS)
    return " ".join(text.split())


def pdf_pages(path: str) -> list[str]:
    if not shutil.which("pdftotext"):
        stop("pdf_find.py needs the program pdftotext, which is not on the path. It is part of poppler "
             "(package poppler-utils on Debian and Ubuntu, poppler on Homebrew).")
    try:
        with open(path, "rb") as f:
            head = f.read(1024)
    except OSError as e:
        stop(f"{path}: cannot be read ({e.strerror or e})")
    if b"%PDF-" not in head:
        stop(f"{path}: not a PDF file")
    r = subprocess.run(["pdftotext", "-enc", "UTF-8", path, "-"], capture_output=True)
    if r.returncode != 0:
        stop(f"{path}: pdftotext could not read it ({r.stderr.decode('utf-8', 'replace').strip()[:200] or 'no message'})")
    pages = r.stdout.decode("utf-8", "replace").split("\f")
    return pages[:-1] if len(pages) > 1 and not pages[-1].strip() else pages


def page_list(spec: str, count: int) -> list[int]:
    """Page numbers, counted from 1, named by a text such as 3-5,9 or 12-."""
    chosen = set()
    for part in spec.split(","):
        m = re.fullmatch(r"\s*(\d+)\s*(?:(-)\s*(\d+)?)?\s*", part)
        if not m:
            stop(f"--pages takes numbers and ranges such as 3, 3-5, 3-5,9 or 12-, not {spec!r}")
        first = int(m.group(1))
        last = int(m.group(3)) if m.group(3) else count if m.group(2) else first
        if first < 1 or last < first:
            stop(f"--pages: {part.strip()!r} is not a range of pages")
        if first > count:
            stop(f"--pages: there is no page {first}, the PDF has {count} pages")
        chosen.update(range(first, min(last, count) + 1))
    return sorted(chosen)


def ranges(numbers: list[int]) -> str:
    out, i = [], 0
    while i < len(numbers):
        j = i
        while j + 1 < len(numbers) and numbers[j + 1] == numbers[j] + 1:
            j += 1
        out.append(str(numbers[i]) if i == j else f"{numbers[i]}-{numbers[j]}")
        i = j + 1
    return ", ".join(out)


def join(pages: list[str]) -> tuple[str, list[int]]:
    """The pages as one searchable text, and the place where each page starts in it."""
    parts: list[str] = []
    starts: list[int] = []
    size = 0
    for page in pages:
        t = plain(page)
        if not t:  # a page without text adds nothing, so that a sentence can run across it
            starts.append(size)
            continue
        glue = " " if parts else ""
        if parts and PAGE_END_HYPHEN.search(parts[-1][-2:]):  # a word broken over two pages
            parts[-1] = parts[-1][:-1] + (M if t[0].islower() else "-")
            glue = ""
        starts.append(size + len(glue))
        parts.append(glue + t)
        size += len(glue) + len(t)
    return "".join(parts), starts


def hits(text: str, pattern: str, regex: bool, ignore_case: bool) -> list[tuple[int, int]]:
    """Start and end of each hit in the text that still holds the M marks."""
    flags = re.IGNORECASE if ignore_case else 0
    if not regex:
        needle = plain(pattern).replace(M, "")
        if not needle:
            stop("PATTERN is empty")
        between = lambda i: 0 < i < len(needle) - 1 and needle[i - 1].isalpha() and needle[i + 1].isalpha()
        rx = re.compile(f"{M}?".join(f"[-{M}]?" if c == "-" and between(i) else re.escape(c) for i, c in enumerate(needle)), flags)
        return [m.span() for m in rx.finditer(text) if m.end() > m.start()]
    try:
        rx = re.compile(pattern, flags)
    except re.error as e:
        stop(f"PATTERN is not a regular expression ({e}). Leave out --regex to search for it as plain text.")
    # Each broken word is tried both ways: with the hyphen dropped (exam-ple) and with it kept (well-known).
    marks = [i for i, c in enumerate(text) if c == M]
    dropped = [p - k for k, p in enumerate(marks)]  # where each mark would stand once the marks before it are gone
    back = lambda i: i + bisect.bisect_right(dropped, i)
    found = [(back(m.start()), back(m.end() - 1) + 1) for m in rx.finditer(text.replace(M, "")) if m.end() > m.start()]
    for m in rx.finditer(text.replace(M, "-")):
        if m.end() > m.start() and not any(s < m.end() and m.start() < e for s, e in found):
            found.append(m.span())
    return sorted(found)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pdf", metavar="FILE.pdf")
    ap.add_argument("pattern", nargs="?", metavar="PATTERN", help="text to find; leave out to print the pages named by --pages")
    ap.add_argument("--pages", metavar="RANGE", help="pages to print or to search, such as 3-5 or 3-5,9 or 12-")
    ap.add_argument("--context", type=int, default=80, metavar="N", help="characters shown before and after a hit (default 80)")
    ap.add_argument("--ignore-case", action="store_true", help="capital and small letters count as the same")
    ap.add_argument("--regex", action="store_true", help="PATTERN is a Python regular expression")
    ap.add_argument("--max", type=int, default=50, metavar="N", help="most hits to print (default 50)")
    a = ap.parse_args()
    if a.pattern is None and not a.pages:
        stop("give a PATTERN to find, or --pages to print")

    pages = pdf_pages(a.pdf)
    count = len(pages)
    chosen = page_list(a.pages, count) if a.pages else list(range(1, count + 1))
    blank = [n for n in chosen if not pages[n - 1].strip()]

    if a.pattern is None:
        for n in chosen:
            print(f"===== page {n} of {count} =====")
            print(pages[n - 1].strip("\n") if n not in blank else "(no text layer on this page: a scan needs OCR before it can be read as text)")
            print()
        return 0

    # Pages that do not follow each other are searched apart, so that no hit runs across a gap.
    found = []
    blocks, block = [], []
    for n in chosen:
        if block and n != block[-1] + 1:
            blocks.append(block)
            block = []
        block.append(n)
    blocks.append(block)
    for block in blocks:
        text, starts = join([pages[n - 1] for n in block])
        for s, e in hits(text, a.pattern, a.regex, a.ignore_case):
            p1 = block[bisect.bisect_right(starts, s) - 1]
            p2 = block[bisect.bisect_right(starts, e - 1) - 1]
            show = lambda t: t.replace(M, "")
            before, after = show(text[max(0, s - a.context):s]), show(text[e:e + a.context])
            line = ("..." if s > a.context else "") + before + ">>" + show(text[s:e]) + "<<" + after + ("..." if e + a.context < len(text) else "")
            found.append((p1, p2, line))

    for p1, p2, line in found[:max(a.max, 0)]:
        print(f"p.{p1}: {line}" if p1 == p2 else f"p.{p1}-{p2}: {line}")
    where = f"pages {ranges(chosen)} of {a.pdf}" if a.pages else f"the {count} pages of {a.pdf}"
    no_text = f"No text layer on page {ranges(blank)}: a scan needs OCR, so nothing can be found there." if blank else ""
    if found:
        on = sorted({p for p1, p2, _ in found for p in range(p1, p2 + 1)})
        more = f", the first {a.max} shown (see --max)" if len(found) > a.max else ""
        print(f"\n{len(found)} hit{'s' if len(found) != 1 else ''} for {a.pattern!r} in {where}, on page {ranges(on)}{more}.")
        if no_text:
            print(no_text)
        return 0
    print(f"No hit for {a.pattern!r} in {where}.")
    if no_text:
        print(no_text)
    print("No hit is not proof of absence. Try a shorter phrase, another spelling or --ignore-case, "
          "or read the pages around the expected section with --pages A-B.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
