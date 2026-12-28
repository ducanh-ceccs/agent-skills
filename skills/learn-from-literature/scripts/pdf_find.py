#!/usr/bin/env python3
r"""Find a phrase in a PDF with its page number, or in text files with the line number, or print some pages.

    pdf_find.py paper.pdf "capacity factor"
    pdf_find.py paper.pdf "capacity factor" --ignore-case --context 200 --pages 4-9
    pdf_find.py paper.pdf "Table \d+" --regex
    pdf_find.py paper.pdf --pages 3-5
    pdf_find.py notes.md minutes.txt paper.pdf "waiting time"

A file whose name ends in .pdf is read as a PDF. Any other file is read as UTF-8 text (Markdown, plain
text, LaTeX), and what is said below about pages holds for its lines: a hit names the line, a phrase
that runs over a line break names both lines (line 12-13), and --pages picks lines. The first argument
is always a file. Of the others, those that are files that exist are searched too, and the one that is
not is the text to find. Use -e TEXT when the text is also the name of a file. With several files each
line starts with the file name, and a last line counts the hits in all of them. Markup is not taken
out of a text file, so a phrase with **bold** inside it is found only when written with the stars.

The first three forms print each hit on one line: the page of the PDF file (which is often not the
number printed on the page), then --context characters before and after it (default 80), with the
hit between >> and <<. The last form prints the pages as text, each under a header with its number.
--pages takes numbers and ranges such as 3, 3-5, 3-5,9 or 12- and also limits a search to them.

The search runs on text in which a word broken at a line end is whole again, ligatures such as the
single sign for "fi" are two letters, curly quotes are straight, all dashes are hyphens, and every
run of spaces and line breaks is one space. Letters with accents are
compared in one Unicode form, the two Vietnamese ways of placing a tone mark (hòa and hoà, thủy and thuỷ)
count as the same, and raised or lowered digits (km²) count as plain digits. A phrase that is broken
across lines or across two pages is therefore still found, and a hit that runs over a page break names
both pages (p.3-4).
PATTERN gets the same treatment, so write it as plain text. A hyphen between two letters of PATTERN
also matches where the PDF text has lost it, because some versions of pdftotext join "well-" and "known" at a line end
into "wellknown". With --regex this last one is not done for you: write well-?known.

The text comes from the program `pdftotext` (poppler) in its reading-order mode. Without that
program the Python library PyMuPDF is used when it is installed, and otherwise the script stops and
says so. When the number printed on a page differs from its place in the file, a hit shows both, as in
p.20 (printed 5), because notes and reference lists cite the printed one. The printed number is taken from the
PDF when it stores one (this needs PyMuPDF), and otherwise from the head or foot of the page, where it is
believed only when it runs on over the neighbouring pages.
A page without a text layer is named as such, since a scan needs OCR before anything can be found
on it. At most --max hits are printed (default 50).

What has no hit is looked for again in the text without page numbers and running lines, which stand between two
columns or two pages, and then, for five words or more, in two halves, one at the foot of a page and one at the
head of the next, because a footnote can stand between them as well. Such a hit shows what stands between in
square brackets and says that it must be checked.

When a plain phrase has no hit at all, two more things are tried and reported: the same search with capital
letters set aside, and the longest run of words of the phrase that does stand in the text, with its
page, so that you can see where the phrase breaks off.

Ends with status 0 when there is a hit or pages were printed, 1 when the search ran and found
nothing, 2 when the file or the program cannot be used or when none of the pages searched has a text
layer (then nothing was searched). Only the standard library is needed.

What was checked is that these characters stand in the text that could be taken out of the PDF. What
it cannot tell you: that something is absent. No hit may mean another wording or spelling, a page
header or footnote between two halves of a sentence, a reference number in the middle of it, a table
or formula whose text comes out in another order, or a scan. And a hit is a place to read, not a
reading: it does not show that the paper says what you think, in the sense you need, about the case
you have. Open the page and read the passage before you write what the paper says.
"""
from __future__ import annotations

import argparse
import bisect
import os
import re
import shutil
import subprocess
import sys
import unicodedata
from collections import Counter

M = "\ue000"  # stands for a hyphen at a line end that may or may not belong to the word

LIG_MAP = {"\ufb00": "ff", "\ufb01": "fi", "\ufb02": "fl", "\ufb03": "ffi", "\ufb04": "ffl", "\ufb05": "st", "\ufb06": "st"}
QUOTE_MAP = {c: "'" for c in "\u2018\u2019\u201a\u201b\u2032\u2039\u203a"} | {c: '"' for c in "\u201c\u201d\u201e\u201f\u2033\u00ab\u00bb"}
DASH_MAP = {c: "-" for c in "\u2010\u2011\u2012\u2013\u2014\u2015\u2212"}
SMALL_DIGITS = {c: str(i % 10) for i, c in enumerate("\u2070\u00b9\u00b2\u00b3\u2074\u2075\u2076\u2077\u2078\u2079\u2080\u2081\u2082\u2083\u2084\u2085\u2086\u2087\u2088\u2089")}
CHARS = str.maketrans({**LIG_MAP, **QUOTE_MAP, **DASH_MAP, **SMALL_DIGITS})
# Vietnamese is written with the tone mark on either vowel of oa, oe and uy (hòa or hoà, thủy or thuỷ).
# Both spellings are one word, so the mark is moved to the second vowel everywhere.
TONE = {unicodedata.normalize("NFC", a + t) + b: a + unicodedata.normalize("NFC", b + t)
        for x, y in ("oa", "oe", "uy") for a in (x, x.upper()) for b in (y, y.upper()) for t in "\u0300\u0301\u0303\u0309\u0323"}
TONE_RX = re.compile("|".join(TONE))
INVISIBLE = re.compile("[\u00ad\u200b-\u200f\u2060\ufeff]")
LINE_END_DASH = re.compile(r"(?<=\w)([\u2013\u2014])\n\s*(?=\w)")      # a long dash at a line end stands between two words
LINE_END_HYPHEN = re.compile(r"(?<=\w)[-\u00ad\u2010\u2011]\n\s*(?=(\S))")
PAGE_END_HYPHEN = re.compile(r"\w(-)$")


def stop(message: str) -> None:
    print(message, file=sys.stderr)
    sys.exit(2)


def plain(text: str) -> str:
    """One spelling for what only typesetting tells apart. A line-end hyphen before a small letter becomes M."""
    text = LINE_END_DASH.sub(r"\1", text)
    text = LINE_END_HYPHEN.sub(lambda m: M if m.group(1).islower() else "-", text)
    text = unicodedata.normalize("NFC", INVISIBLE.sub("", text)).translate(CHARS)
    text = TONE_RX.sub(lambda m: TONE[m.group()], text)
    return " ".join(text.split())


def plain_regex(pattern: str) -> str:
    """The same spelling for a regular expression, in which a hyphen has to be escaped."""
    text = unicodedata.normalize("NFC", pattern).translate({**CHARS, **{ord(c): r"\-" for c in DASH_MAP}})
    return TONE_RX.sub(lambda m: TONE[m.group()], text)


def pymupdf():
    """The PyMuPDF library when it is installed, else None. It is never needed, only used when it helps."""
    try:
        import fitz
        return fitz
    except Exception:
        return None


def faults(path: str, stderr: bytes) -> None:
    """Say it when pdftotext went on in spite of a damaged file: its pages can come out empty or cut short."""
    lines = [l for l in stderr.decode("utf-8", "replace").splitlines() if l.startswith("Syntax Error")]
    if lines:
        print(f"note: {path} has faults ({lines[0][:100]}{f', and {len(lines) - 1} more' if len(lines) > 1 else ''}), so text of it may be missing. "
              "A page that seems to have no text may be a damaged one", file=sys.stderr)


def pdf_pages(path: str) -> list[str]:
    try:
        with open(path, "rb") as f:
            head = f.read(1024)
    except OSError as e:
        stop(f"{path}: cannot be read ({e.strerror or e})")
    if b"%PDF-" not in head:
        stop(f"{path}: not a PDF file")
    if not shutil.which("pdftotext"):
        fitz = pymupdf()
        if fitz is None:
            stop("pdf_find.py needs the program pdftotext, which is not on the path. It is part of poppler "
                 "(package poppler-utils on Debian and Ubuntu, poppler on Homebrew). The Python library PyMuPDF "
                 "is used in its place when it is installed.")
        try:
            with fitz.open(path) as doc:
                pages = [page.get_text() for page in doc]
        except Exception as e:
            stop(f"{path}: PyMuPDF could not read it ({str(e)[:200]})")
        print("note: pdftotext is not on the path, so the text was read with PyMuPDF", file=sys.stderr)
        return pages
    r = subprocess.run(["pdftotext", "-enc", "UTF-8", path, "-"], capture_output=True)
    if r.returncode != 0:
        stop(f"{path}: pdftotext could not read it ({r.stderr.decode('utf-8', 'replace').strip()[:200] or 'no message'})")
    faults(path, r.stderr)
    pages = r.stdout.decode("utf-8", "replace").split("\f")
    return pages[:-1] if len(pages) > 1 and not pages[-1].strip() else pages


def without_running_lines(pages: list[str]) -> list[str]:
    """The pages without what the layout repeats: numbers alone on a line, and lines that three pages or more have in
    common but for their numbers. They stand between two columns or two pages, in the middle of a sentence."""
    shape = lambda line: re.sub(r"\d+", "0", " ".join(line.split()))
    often = Counter(s for page in pages for s in {shape(line) for line in page.split("\n")})
    return ["\n".join(line for line in page.split("\n") if often[shape(line)] < 3 and re.search(r"[^\W0]", shape(line))) for page in pages]


def printed_numbers(path: str, pages: list[str]) -> list[str] | None:
    """The number printed on each page: as the PDF stores it when PyMuPDF is there to read it, else as the head or
    foot of the page shows it."""
    fitz, labels = pymupdf(), []
    if fitz is not None:
        try:
            with fitz.open(path) as doc:
                labels = [doc[i].get_label() for i in range(len(doc))]
        except Exception:
            labels = []
    if len(labels) == len(pages) and any(labels) and labels != [str(i + 1) for i in range(len(pages))]:
        return labels
    seen = seen_numbers(pages)
    return seen if any(seen) else None


def seen_numbers(pages: list[str]) -> list[str]:
    """Page numbers read from the first and last words of each page. A number counts only when it runs on from page to
    page: at least three of the eight neighbours must show the number that this one leads one to expect."""
    edge = []
    for page in pages:
        words = page.split()
        edge.append({int(w) for w in words[:15] + words[-15:] if re.fullmatch(r"[0-9]{1,5}", w)})
    out = []
    for i, numbers in enumerate(edge):
        near = [k for k in range(max(0, i - 4), min(len(edge), i + 5)) if k != i]
        support = {n: sum(n + k - i in edge[k] for k in near) for n in numbers}
        best = max(support, key=lambda n: support[n], default=None)
        out.append(str(best) if best is not None and support[best] >= 3 else "")
    return out


def page_list(spec: str, count: int, unit: str = "page") -> list[int]:
    """Page numbers, counted from 1, named by a text such as 3-5,9 or 12-."""
    chosen = set()
    for part in spec.split(","):
        m = re.fullmatch(r"\s*(\d+)\s*(?:(-)\s*(\d+)?)?\s*", part)
        if not m:
            stop(f"--pages takes numbers and ranges such as 3, 3-5, 3-5,9 or 12-, not {spec!r}")
        first = int(m.group(1))
        last = int(m.group(3)) if m.group(3) else count if m.group(2) else first
        if first < 1 or last < first:
            stop(f"--pages: {part.strip()!r} is not a range of {unit}s")
        if first > count:
            stop(f"--pages: there is no {unit} {first}, the {'PDF' if unit == 'page' else 'file'} has {count} {unit}s")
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


def phrase_rx(needle: str, flags: int) -> re.Pattern:
    """A plain phrase as a pattern that also fits where a line-end hyphen stands, or is lost, inside a word."""
    between = lambda i: 0 < i < len(needle) - 1 and needle[i - 1].isalpha() and needle[i + 1].isalpha()
    return re.compile(f"{M}?".join(f"[-{M}]?" if c == "-" and between(i) else re.escape(c) for i, c in enumerate(needle)), flags)


def over_page_break(text: str, starts: list[int], pattern: str, ignore_case: bool) -> list[tuple[int, int, int, int]]:
    """Places where the phrase stands in two halves, one at the foot of a page and one at the head of the next,
    with other text between (a running header, a page number, a footnote): start, end, and the gap."""
    words = plain(pattern).replace(M, "").split(" ")
    flags = re.IGNORECASE if ignore_case else 0
    out = []
    if len(words) < 5 or len(starts) < 2:
        return out
    for k in range(2, len(words) - 1):  # at least two words on each side of the break
        first, second = phrase_rx(" ".join(words[:k]), flags), phrase_rx(" ".join(words[k:]), flags)
        for m in first.finditer(text):
            i = bisect.bisect_left(starts, m.end(), 1)
            if i < len(starts) and starts[i] - m.end() <= 800:
                n = second.search(text, starts[i], starts[i] + 400 + 2 * len(pattern))
                if n and n.start() - starts[i] <= 400:
                    out.append((m.start(), n.end(), m.end(), n.start()))
    return sorted(set(out))


def hits(text: str, pattern: str, regex: bool, ignore_case: bool, first_only: bool = False) -> list[tuple[int, int]]:
    """Start and end of each hit in the text that still holds the M marks."""
    flags = re.IGNORECASE if ignore_case else 0
    if not regex:
        needle = plain(pattern).replace(M, "")
        if not needle:
            stop("PATTERN is empty")
        rx = phrase_rx(needle, flags)
        if first_only:
            m = rx.search(text)
            return [m.span()] if m else []
        return [m.span() for m in rx.finditer(text) if m.end() > m.start()]
    try:
        rx = re.compile(plain_regex(pattern), flags)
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


def longest_part(text: str, pattern: str, ignore_case: bool) -> tuple[int, int, int, tuple[int, int]] | None:
    """For a phrase that was not found: the longest run of its words that is (first word, end, of how many, place)."""
    words = plain(pattern).replace(M, "").split(" ")[:40]
    best, i = None, 0
    while i < len(words):
        j, last = i, None
        while j < len(words):
            found = hits(text, " ".join(words[i:j + 1]), False, ignore_case, first_only=True)
            if not found:
                break
            j, last = j + 1, found[0]
        if last and (best is None or j - i > best[1] - best[0]):
            best = (i, j, len(words), last)
        i = max(j, i + 1)
    return best if best and max(3, len(words) // 3) <= best[1] - best[0] < len(words) else None


def text_lines(path: str) -> list[str]:
    try:
        with open(path, "rb") as f:
            return f.read().decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n").split("\n")
    except UnicodeDecodeError:
        stop(f"{path}: not UTF-8 text, so it was not searched (convert it first)")
    except OSError as e:
        stop(f"{path}: cannot be read ({e.strerror or e})")
    return []


def one_file(path: str, a, many: bool) -> int:
    """Search or print one file. Gives the number of hits, or -1 when pages or lines were printed."""
    is_pdf = path.lower().endswith(".pdf")
    pages = pdf_pages(path) if is_pdf else text_lines(path)
    unit, mark = ("page", "p.") if is_pdf else ("line", "line ")
    count = len(pages)
    chosen = page_list(a.pages, count, unit) if a.pages else list(range(1, count + 1))
    blank = [n for n in chosen if not pages[n - 1].strip()] if is_pdf else []
    printed = printed_numbers(path, pages) if is_pdf else None
    # The number printed on a page is shown beside the page of the file when the two differ.
    label = lambda n: f" (printed {printed[n - 1]})" if printed and printed[n - 1] and printed[n - 1] != str(n) else ""
    name = f"{path}: " if many else ""

    if a.pattern is None:
        if not is_pdf:
            for n in chosen:
                print(f"{name}{n}: {pages[n - 1]}")
            return -1
        for n in chosen:
            print(f"===== {name}page {n} of {count}{label(n)} =====")
            print(pages[n - 1].strip("\n") if n not in blank else "(no text layer on this page: a scan needs OCR before it can be read as text)")
            print()
        return -1

    if is_pdf and len(blank) == len(chosen):
        stop(f"{path}: no text layer on {'any of its ' + str(count) + ' pages' if not a.pages else 'page ' + ranges(chosen)}, "
             "so the search could not be run at all. This is not a search without hits: a scan needs OCR first.")
    if not is_pdf and not any(pages[n - 1].strip() for n in chosen):
        stop(f"{path}: no text in {'the file' if not a.pages else 'line ' + ranges(chosen)}, so the search could not be run")
    # Pages or lines that do not follow each other are searched apart, so that no hit runs across a gap.
    found, split = [], 0
    blocks, block = [], []
    for n in chosen:
        if block and n != block[-1] + 1:
            blocks.append(block)
            block = []
        block.append(n)
    blocks.append(block)
    joined = [(block, *join([pages[n - 1] for n in block])) for block in blocks]
    show = lambda t: t.replace(M, "")

    def search(joined: list) -> None:
        for block, text, starts in joined:
            for s, e in hits(text, a.pattern, a.regex, a.ignore_case):
                p1 = block[bisect.bisect_right(starts, s) - 1]
                p2 = block[bisect.bisect_right(starts, e - 1) - 1]
                before, after = show(text[max(0, s - a.context):s]), show(text[e:e + a.context])
                line = ("..." if s > a.context else "") + before + ">>" + show(text[s:e]) + "<<" + after + ("..." if e + a.context < len(text) else "")
                found.append((p1, p2, line))

    search(joined)
    past = False
    if not found and is_pdf:
        bare = without_running_lines(pages)
        search([(block, *join([bare[n - 1] for n in block])) for block in blocks])
        past = bool(found)
    if not found and not a.regex and is_pdf:
        # A phrase cut in two by what stands at the foot and head of a page is looked for in its two halves.
        for block, text, starts in joined:
            for s, e, gap1, gap2 in over_page_break(text, starts, a.pattern, a.ignore_case):
                p1 = block[bisect.bisect_right(starts, s) - 1]
                p2 = block[bisect.bisect_right(starts, e - 1) - 1]
                between = show(text[gap1:gap2]).strip()
                line = ("..." if s > a.context else "") + show(text[max(0, s - a.context):s]) + ">>" + show(text[s:gap1]) + "<< [" + \
                    (between if len(between) <= 120 else between[:60] + " ... " + between[-50:]) + "] >>" + show(text[gap2:e]) + "<<" + \
                    show(text[e:e + a.context]) + ("..." if e + a.context < len(text) else "")
                found.append((p1, p2, line))
                split += 1

    for p1, p2, line in found[:a.max]:
        print(f"{name}{mark}{p1}{label(p1)}: {line}" if p1 == p2 else f"{name}{mark}{p1}-{p2}{label(p1)}: {line}")
    where = f"{unit}s {ranges(chosen)} of {path}" if a.pages else f"the {count} {unit}s of {path}"
    no_text = f"No text layer on page {ranges(blank)}: a scan needs OCR, so nothing can be found there." if blank else ""
    if found:
        on = sorted({p for p1, p2, _ in found for p in range(p1, p2 + 1)})
        more = f", the first {a.max} shown (see --max)" if len(found) > a.max else ""
        print(f"\n{len(found)} hit{'s' if len(found) != 1 else ''} for {a.pattern!r} in {where}, on {unit} {ranges(on)}{more}.")
        if past:
            print("A page number or a running line of the layout stands in the middle of it there, and was passed over.")
        if split:
            print("The phrase does not stand there in one piece: it is in two halves around a page break, with the text in "
                  "square brackets between them. Check on the page that the brackets hold only a header, footer or footnote.")
        if no_text:
            print(no_text)
        return len(found)
    print(f"No hit for {a.pattern!r} in {where}.")
    if no_text:
        print(no_text)
    if not a.regex:
        for block, text, starts in joined:
            page = lambda pos: block[bisect.bisect_right(starts, pos) - 1]
            if not a.ignore_case:
                other = hits(text, a.pattern, False, True)
                if other:
                    print(f"With capital letters set aside there {'is 1 hit' if len(other) == 1 else f'are {len(other)} hits'}, "
                          f"the first on {mark}{page(other[0][0])}{label(page(other[0][0]))}: add --ignore-case.")
                    break
            part = longest_part(text, a.pattern, a.ignore_case)
            if part:
                i, j, n, (s, e) = part
                words = plain(a.pattern).replace(M, "").split(" ")
                edge = f'it breaks off before "{words[j]}"' if j < n else f'it starts only after "{words[i - 1]}"'
                print(f"The longest part that is there: words {i + 1} to {j} of {n}, on {mark}{page(s)}{label(page(s))}; {edge}:")
                print("  ..." + show(text[max(0, s - 60):s]) + ">>" + show(text[s:e]) + "<<" + show(text[e:e + 60]) + "...")
                print("  Something stands between the two parts in the text (a page header, a footnote, a reference number, "
                      "markup, a line of a table), or the wording differs there. Read that place.")
                break
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("args", nargs="+", metavar="FILE [FILE ...] [PATTERN]",
                    help="one or more PDF or text files, then the text to find; leave the text out to print what --pages names")
    ap.add_argument("-e", "--pattern", metavar="PATTERN", help="the text to find, for a text that is also the name of a file")
    ap.add_argument("--pages", metavar="RANGE", help="pages (of a PDF) or lines (of a text file) to print or to search, such as 3-5 or 3-5,9 or 12-")
    ap.add_argument("--context", type=int, default=80, metavar="N", help="characters shown before and after a hit (default 80)")
    ap.add_argument("--ignore-case", action="store_true", help="capital and small letters count as the same")
    ap.add_argument("--regex", action="store_true", help="PATTERN is a Python regular expression")
    ap.add_argument("--max", type=int, default=50, metavar="N", help="most hits to print for each file (default 50)")
    a = ap.parse_args()
    files = [x for x in a.args if os.path.isfile(x)]
    rest = [x for x in a.args if not os.path.isfile(x)]
    if a.pattern is not None:  # with -e every other argument is a file
        files, rest = a.args, []
    elif not os.path.isfile(a.args[0]) or len(rest) > 1:
        # The first argument is always a file, and only one argument may be the text to find.
        missing = a.args[0] if not os.path.isfile(a.args[0]) else rest[0]
        try:
            open(missing, "rb").close()
            reason = "not a file"
        except OSError as e:
            reason = e.strerror or str(e)
        stop(f"{missing}: cannot be read ({reason})" + ("" if len(rest) < 2 else
             f". Of {', '.join(map(repr, rest))} only one can be the text to find; the others must be files that exist."))
    else:
        a.pattern = rest[0] if rest else None
    if a.pattern is None and not a.pages:
        stop("give a PATTERN to find, or --pages to print")
    if a.context < 0 or a.max < 0:
        stop("--context and --max take 0 or more")

    total, failed, shown = 0, [], False
    for k, path in enumerate(files):
        if k:
            print()
        try:
            n = one_file(path, a, len(files) > 1)
        except SystemExit:  # this file could not be used; the message is already on the error stream
            failed.append(path)
            continue
        shown = shown or n == -1
        total += max(n, 0)
    if len(files) > 1 and a.pattern is not None:
        print(f"\n{total} hit{'s' if total != 1 else ''} in {len(files) - len(failed)} of {len(files)} files.")
    if failed:
        if len(files) > 1:
            print(f"Not searched: {', '.join(failed)} (see the messages above).", file=sys.stderr)
        return 2
    if a.pattern is None:
        return 0
    if not total:
        print("No hit is not proof of absence. Try a shorter phrase, another spelling or --ignore-case, "
              "or read the pages around the expected section with --pages A-B.")
        return 1
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")     # a pipe on Windows is not, and would stop at the first letter it lacks
    sys.exit(main())
