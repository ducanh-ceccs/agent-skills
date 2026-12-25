#!/usr/bin/env python3
r"""Check that the quotations, numbers and identifiers of a document occur in its sources.

    in_source.py report.md --source paper.pdf --source table.csv
    in_source.py note.tex --source interview.txt --what quotes --min-quote-words 6
    in_source.py report.md --source runs.csv --what ids,numbers --id-pattern 'RUN-\d+' --decimal-comma
    in_source.py report.md --source paper.pdf --what ids --id-pattern '(Table|Figure|Section) \d+(\.\d+)*'

The document is Markdown, LaTeX or plain text. A source is text, Markdown, CSV, or a PDF when the
program `pdftotext` (poppler) is on the path. Three kinds of items are taken from the document:

    quotes    text inside straight or curly double quotes, guillemets, LaTeX ``...'' or a block quote,
              with at least --min-quote-words words (default 4)
    numbers   every number, except those in code, links, citation keys ([@lee2019], \cite{...}, [12],
              the year after "et al."), heading and list numbers, numbers joined to letters before
              them (CO2, RUN-12), and those inside a quotation or identifier that is checked anyway
    ids       every match of --id-pattern, for run names, table numbers, section references and the like

Each item gets one line with its line number in the document and one of three results:

    found as written              the same characters stand in a source
    found after normalisation     found once differences of typesetting are set aside. The line names
                                  each difference that had to be set aside: whitespace and line breaks,
                                  hyphenation at a line end, quote style, dash style, ligatures,
                                  invisible characters, capital letters, markup in the document,
                                  punctuation at the ends, ellipsis standing for left-out words, words
                                  in square brackets added by the writer, thousands separator, decimal
                                  comma, minus sign style, trailing or leading zeros, rounding to the digits shown
    not found                     with the nearest thing in the sources when there is one

A found item names the source file, and the page for a PDF. The summary gives the count of each
result for each kind and lists again every item that needed normalisation or was not found.

Numbers are compared by value. Without --decimal-comma, 1,234 is one thousand and 1.234 has three
decimals. With it, in the document and in the sources alike, 1,234 has three decimals and 1.234 is
one thousand. Forms that can be read only one way (3,5 or 1.234.567) are read that way in both modes.
A number counts as rounded when a source number with more decimals rounds to the digits shown.

Ends with status 0 when every item was found, 1 when at least one was not, 2 when a file cannot be
read. Only the standard library is used, and `pdftotext` for PDFs.

What it cannot tell you: a number that occurs somewhere in the source may still be the wrong number
for the sentence, and a short number such as 3 is found in almost any source. A quotation that is
found says nothing about whether the sentence around it reports the source fairly, or names the right
speaker and page. "Not found" in a PDF may be a fault of text extraction (a scan, two columns read
out of order, a page header between two halves of a sentence), so open the page before you conclude.
A number that was converted or rescaled (1.2 million for 1,234,567, or 45% for 0.45) and a quotation
that was translated are reported as not found.
"""
from __future__ import annotations

import argparse
import bisect
import csv
import re
import shutil
import subprocess
import sys
from decimal import ROUND_HALF_EVEN, ROUND_HALF_UP, Decimal, InvalidOperation
from functools import lru_cache
from pathlib import Path

# ------------------------------------------------------------------ text normalisation

M = "\ue000"  # stands in the source text for a hyphen at a line end that may or may not belong to the word

WS = "whitespace and line breaks"
HYPH = "hyphenation at a line end"
QUOTE = "quote style"
DASH = "dash style"
LIG = "ligatures"
INV = "invisible characters"
CASE = "capital letters"
MARKUP = "markup in the document"
ENDP = "punctuation at the ends"
ELLIPSIS = "ellipsis standing for left-out words"
INSERTED = "words in square brackets added by the writer"
ORDER = [MARKUP, ENDP, CASE, INV, LIG, QUOTE, DASH, HYPH, WS]
REPORT_ORDER = [WS, HYPH, QUOTE, DASH, LIG, INV, CASE, MARKUP, ENDP, ELLIPSIS, INSERTED]
QUOTE_KINDS = frozenset(ORDER)
ID_KINDS = QUOTE_KINDS - {MARKUP, ENDP}

LIG_MAP = str.maketrans({"\ufb00": "ff", "\ufb01": "fi", "\ufb02": "fl", "\ufb03": "ffi", "\ufb04": "ffl", "\ufb05": "st", "\ufb06": "st"})
QUOTE_MAP = str.maketrans({c: "'" for c in "\u2018\u2019\u201a\u201b\u2032\u2039\u203a"} | {c: '"' for c in "\u201c\u201d\u201e\u201f\u2033\u00ab\u00bb"})
DASH_MAP = str.maketrans({c: "-" for c in "\u2010\u2011\u2012\u2013\u2014\u2015\u2212"})
INV_RE = re.compile("[\u00ad\u200b-\u200f\u2060\ufeff]")
LINE_END_HYPHEN = re.compile(r"(?<=\w)[-\u00ad\u2010\u2011]\n\s*(?=(\S))")
PAGE_END_HYPHEN = re.compile(r"\w([-\u00ad\u2010\u2011])\s*$")
TEX_STYLE = re.compile(r"\\(?:emph|textit|textbf|textsc|textrm|enquote|mbox)\{([^{}]*)\}")
END_PUNCT = " \t\n.,;:!?\u2026"


def norm(text: str, kinds: frozenset, needle: bool = False) -> str:
    """The text with the differences named in `kinds` set aside. `needle` is for text from the document."""
    if needle and MARKUP in kinds:
        text = TEX_STYLE.sub(r"\1", text)
        text = re.sub(r"\\([%&$#_])", r"\1", text).replace("~", " ")
        text = re.sub(r"\*+|(?<!\w)_+|_+(?!\w)", "", text)
    if HYPH in kinds:
        text = LINE_END_HYPHEN.sub(lambda m: M if m.group(1).islower() else "-", text)
    if INV in kinds:
        text = INV_RE.sub("", text)
    if LIG in kinds:
        text = text.translate(LIG_MAP)
    if QUOTE in kinds:
        text = text.translate(QUOTE_MAP)
    if DASH in kinds:
        text = text.translate(DASH_MAP)
    if CASE in kinds:
        text = text.lower()
    if WS in kinds:
        text = " ".join(text.split())
    if needle:
        text = text.replace(M, "")
        if ENDP in kinds:
            text = text.strip(END_PUNCT)
    return text


@lru_cache(maxsize=8192)
def needle_rx(needle: str, hyph: bool) -> re.Pattern:
    if not hyph:
        return re.compile(re.escape(needle))
    # A hyphen of the document may be missing in the source text (some versions of pdftotext drop it at a
    # line end), and a word of the document may carry a line-end hyphen in the source.
    between = lambda i: 0 < i < len(needle) - 1 and needle[i - 1].isalpha() and needle[i + 1].isalpha()
    parts = [f"[-{M}]?" if c == "-" and between(i) else re.escape(c) for i, c in enumerate(needle)]
    return re.compile(f"{M}?".join(parts))


def wordy(c: str) -> bool:
    return c.isalnum() or c == "_" or c == M


def find(hay: str, needle: str, pos: int = 0, hyph: bool = False) -> tuple[int, int] | None:
    """First place at or after `pos` where the needle stands as whole words."""
    if not needle:
        return None
    for m in needle_rx(needle, hyph).finditer(hay, pos):
        s, e = m.span()
        if wordy(needle[0]) and s > 0 and wordy(hay[s - 1]):
            continue
        if wordy(needle[-1]) and e < len(hay) and wordy(hay[e]):
            continue
        return s, e
    return None


# ------------------------------------------------------------------ reading files


def stop(message: str) -> None:
    print(message, file=sys.stderr)
    sys.exit(2)


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        stop(f"{path}: cannot be read as UTF-8 text")
    except OSError as e:
        stop(f"{path}: cannot be read ({e.strerror or e})")
    return ""


def pdf_pages(path: Path) -> list[str]:
    if not shutil.which("pdftotext"):
        stop(f"{path}: reading a PDF needs the program pdftotext (poppler), which is not on the path. "
             "Install poppler, or turn the PDF into text yourself and give that file as the source.")
    if not path.is_file():
        stop(f"{path}: cannot be read (no such file)")
    r = subprocess.run(["pdftotext", "-enc", "UTF-8", str(path), "-"], capture_output=True)
    if r.returncode != 0:
        stop(f"{path}: pdftotext could not read it ({r.stderr.decode('utf-8', 'replace').strip()[:200] or 'no message'})")
    pages = r.stdout.decode("utf-8", "replace").split("\f")
    return pages[:-1] if len(pages) > 1 and not pages[-1].strip() else pages


class Source:
    def __init__(self, path: str):
        self.path = Path(path)
        self.name = self.path.name
        self.paged = self.path.suffix.lower() == ".pdf"
        self.note = ""
        if self.paged:
            self.pages = pdf_pages(self.path)
            empty = [i + 1 for i, p in enumerate(self.pages) if not p.strip()]
            self.note = f"{len(self.pages)} pages"
            if empty and len(empty) == len(self.pages):
                self.note += "; NO page has a text layer, so nothing can be found in it (a scan needs OCR)"
            elif empty:
                self.note += f"; no text layer on page {', '.join(map(str, empty))} (a scan needs OCR)"
        elif self.path.suffix.lower() in (".csv", ".tsv"):
            raw = read_text(self.path)
            try:
                dialect = csv.Sniffer().sniff(raw[:4096], delimiters=",;\t|")
            except csv.Error:
                dialect = csv.excel
            # Cells are set apart by tabs, so that 12,345 in a comma-separated file stays two numbers.
            self.pages = ["\n".join("\t".join(row) for row in csv.reader(raw.splitlines(), dialect=dialect))]
        else:
            self.pages = [read_text(self.path)]
        self._joined: dict = {}

    def where(self, p1: int, p2: int | None = None) -> str:
        if not self.paged:
            return self.name
        return f"{self.name} p.{p1 + 1}" if p2 in (None, p1) else f"{self.name} p.{p1 + 1}-{p2 + 1}"

    def joined(self, kinds: frozenset, lo: int = 0, hi: int | None = None) -> tuple[str, list[int]]:
        """Pages lo..hi-1 as one text with `kinds` set aside, and where each page starts in it."""
        hi = len(self.pages) if hi is None else hi
        key = (kinds, lo, hi)
        if key not in self._joined:
            if len(self._joined) > 96:
                self._joined.clear()
            sep = " " if WS in kinds else "\n"
            parts: list[str] = []
            starts: list[int] = []
            size = 0
            for page in self.pages[lo:hi]:
                t = norm(page, kinds)
                if not t.strip():  # a page without text adds nothing, so that a sentence can run across it
                    starts.append(size)
                    continue
                glue = sep if parts else ""
                if parts and HYPH in kinds:
                    m = PAGE_END_HYPHEN.search(parts[-1][-8:])
                    if m:  # a word broken over two pages
                        t = t.lstrip()
                        cut = len(parts[-1][-8:]) - m.start(1)
                        size -= cut
                        parts[-1] = parts[-1][:-cut] + (M if t[0].islower() else "-")
                        size += 1
                        glue = ""
                starts.append(size + len(glue))
                parts.append(glue + t)
                size += len(glue) + len(t)
            self._joined[key] = ("".join(parts), starts)
        return self._joined[key]

    def locate(self, text: str, universe: frozenset) -> tuple[int, int, list[str]] | None:
        """Pages on which the text stands, and the differences that had to be set aside to find it."""
        hay, starts = self.joined(universe)
        hit = find(hay, norm(text, universe, True), 0, HYPH in universe)
        if not hit:
            return None
        p1 = bisect.bisect_right(starts, hit[0]) - 1
        p2 = bisect.bisect_right(starts, hit[1] - 1) - 1
        kinds = set(universe)
        for k in ORDER:  # leave out each difference in turn and keep it only when the text is lost without it
            if k not in kinds:
                continue
            trial = frozenset(kinds - {k})
            local, _ = self.joined(trial, p1, p2 + 1)
            if find(local, norm(text, trial, True), 0, HYPH in trial):
                kinds = set(trial)
        return p1, p2, [k for k in REPORT_ORDER if k in kinds]


# ------------------------------------------------------------------ quotations and identifiers

CUT = re.compile(r"\s*(?:\[\s*(?:\.\s?\.\s?\.|\u2026)\s*\]|\(\s*(?:\.\s?\.\s?\.|\u2026)\s*\)|\.\s?\.\s?\.+|\u2026)\s*")
INSERT = re.compile(r"\s*\[[^\]\[]{1,80}\]\s*")


def check_text(text: str, sources: list[Source], universe: frozenset) -> dict:
    best = None
    for src in sources:
        got = src.locate(text, universe)
        if got and (best is None or len(got[2]) < len(best[1][2])):
            best = (src, got)
        if best and not best[1][2]:
            break
    if best:
        src, (p1, p2, kinds) = best
        return {"status": "norm" if kinds else "exact", "why": kinds, "where": src.where(p1, p2), "note": ""}
    if universe is QUOTE_KINDS:
        return in_pieces(text, sources) or {"status": "missing", "why": [], "where": "", "note": nearest(text, sources)}
    return {"status": "missing", "why": [], "where": "", "note": ""}


def in_pieces(text: str, sources: list[Source]) -> dict | None:
    """A quotation the writer shortened or added to: its parts, in order, in one source."""
    why = ([ELLIPSIS] if CUT.search(text) else []) + ([INSERTED] if INSERT.search(CUT.sub(" ", text)) else [])
    pieces = [p for part in CUT.split(text) for p in INSERT.split(part) if re.search(r"\w", p)]
    if not why or not pieces:
        return None
    needles = [norm(p, QUOTE_KINDS, True) for p in pieces]
    for src in sources:
        hay, starts = src.joined(QUOTE_KINDS)
        best, pos = None, 0
        for _ in range(200):
            spans = []
            at = pos
            for n in needles:
                hit = find(hay, n, at, True)
                if not hit:
                    break
                if not spans:
                    pos = hit[0] + 1
                spans.append(hit)
                at = hit[1]
            if len(spans) < len(needles):
                break
            if best is None or spans[-1][1] - spans[0][0] < best[-1][1] - best[0][0]:
                best = spans
        if not best:
            continue
        p1 = bisect.bisect_right(starts, best[0][0]) - 1
        p2 = bisect.bisect_right(starts, best[-1][1] - 1) - 1
        kinds = set(why)
        for piece in pieces:
            got = src.locate(piece, QUOTE_KINDS)
            kinds |= set(got[2]) if got else set()
        gaps = [len(re.findall(r"\w+", hay[a[1]:b[0]].replace(M, ""))) for a, b in zip(best, best[1:])]
        note = "words left out or replaced between the parts: " + ", ".join(map(str, gaps)) if gaps else ""
        return {"status": "norm", "why": [k for k in REPORT_ORDER if k in kinds], "where": src.where(p1, p2), "note": note}
    return None


def nearest(text: str, sources: list[Source]) -> str:
    """The longest run of words of a quotation that does stand in a source, to show where it departs."""
    words = norm(text, QUOTE_KINDS, True).split(" ")[:80]
    best = (0, None, 0, 0, 0)
    for src in sources:
        hay, starts = src.joined(QUOTE_KINDS)
        i = 0
        while i < len(words):
            j, last = i, None
            while j < len(words):
                hit = find(hay, " ".join(words[i:j + 1]), 0, True)
                if not hit:
                    break
                j, last = j + 1, hit
            if j - i > best[0]:
                best = (j - i, src, bisect.bisect_right(starts, last[0]) - 1, i, j)
            i = max(j, i + 1)
    n, src, page, i, j = best
    if n < 3:
        return "no three words in a row of it stand in a source"
    if n == len(words):
        return f"nearest: its words stand in a row in {src.where(page)}, with other punctuation or inside longer words"
    stops = f'it stops before "{words[j]}"' if j < len(words) else f'it starts after "{words[i - 1]}"'
    return f"nearest: words {i + 1} to {j} of {len(words)} stand in {src.where(page)}; {stops}"


def blank(text: str, rx: re.Pattern, group: int = 0) -> str:
    """The text with each match turned into spaces, so that line numbers and positions stay."""
    def spaces(m: re.Match) -> str:
        s, e = m.span(group)
        return m.group()[:s - m.start()] + re.sub(r"[^\n]", " ", m.group(group)) + m.group()[e - m.start():]
    return rx.sub(spaces, text)


CODE = [re.compile(r"(?ms)^[ \t]*(```|~~~).*?^[ \t]*\1[^\n]*$"), re.compile(r"`[^`\n]+`"), re.compile(r"(?s)<!--.*?-->"),
        re.compile(r"(?s)\A---\n.*?\n(?:---|\.\.\.)[ \t]*\n")]
TEX_CODE = [re.compile(r"(?s)\A.*?\\begin\{document\}"), re.compile(r"(?m)(?<!\\)%.*$"),
            re.compile(r"(?s)\\begin\{(verbatim|lstlisting|minted)\}.*?\\end\{\1\}"), re.compile(r"\\verb(\S).*?\1")]
BLOCK_QUOTE = re.compile(r"(?m)(?:^[ \t]*>.*(?:\n|\Z))+")
TEX_QUOTE = re.compile(r"(?s)\\begin\{(quote|quotation)\}(.*?)\\end\{\1\}")
INSIDE = r"((?:[^%s\n]|\n(?![ \t]*\n))+?)"  # no blank line inside a quotation
PAIRS = [re.compile("\u201c" + INSIDE % "\u201c\u201d" + "\u201d"), re.compile("\u201e" + INSIDE % "\u201e\u201c\u201d" + "[\u201c\u201d]"),
         re.compile("\u00ab" + INSIDE % "\u00ab\u00bb" + "\u00bb"), re.compile(r'(?<![\w"])"(?=\S)' + INSIDE % '"' + r'(?<=\S)"(?!\w)')]
LONE_MARK = re.compile('[\u201c\u201d\u201e\u00ab\u00bb]|(?<!\\d)"')


def quotations(text: str, tex: bool, min_words: int) -> tuple[list[tuple[int, int, str]], int, list[int]]:
    """(start, end, quotation) for each quotation long enough, how many were too short, and lines with a lone mark."""
    if tex:
        text = text.replace("``", " \u201c").replace("''", "\u201d ")
    found = []
    for m in BLOCK_QUOTE.finditer(text):
        found.append((m.start(), m.end(), re.sub(r"(?m)^[ \t]*>+ ?", "", m.group())))
    text = blank(text, BLOCK_QUOTE)
    if tex:
        for m in TEX_QUOTE.finditer(text):
            found.append((m.start(2), m.end(2), m.group(2)))
        text = blank(text, TEX_QUOTE)
    for rx in PAIRS:
        for m in rx.finditer(text):
            found.append((m.start(), m.end(), m.group(1)))
        text = blank(text, rx)
    lone = sorted({text.count("\n", 0, m.start()) + 1 for m in LONE_MARK.finditer(text)})
    kept = [(s, e, q.strip()) for s, e, q in sorted(found) if len(re.findall(r"\w+", q)) >= min_words]
    return kept, len(found) - len(kept), lone


# ------------------------------------------------------------------ numbers

THIN = "\u00a0\u202f\u2009"
NUM = re.compile(r"(?<![\w.,])(?<![^\W\d_]-)(?:\d{1,3}(?P<g>[,.%s])\d{3}(?:(?P=g)\d{3})*(?:(?!(?P=g))[.,]\d+)?|\d+(?:[.,]\d+)?)(?![.,]?\d)" % THIN)
SPACED = re.compile(r"(?<![\w.,])\d{1,3}(?: \d{3})+(?:[.,]\d+)?(?![.,]?\d)")
MINUS = "-\u2212\u2013"
NOT_NUMBERS = [
    re.compile(r"https?://[^\s)>\]}]+|\bwww\.[^\s)>\]}]+|\bdoi:\s*\S+|\b10\.\d{4,9}/\S+"),
    re.compile(r"\]\([^)\n]*\)"),  # target of a Markdown link
    re.compile(r"(?<![\w.])-?@[A-Za-z_][\w:.+/-]*"),  # citation key
    re.compile(r"\[\^[^\]\n]+\]|\[\d+(?:\s*[-\u2013,;]\s*\d+)*\]"),  # footnote mark, numbered citation
    re.compile(r"et al\.?,?\s*\(?(?:1[89]|20)\d{2}[a-z]?"),
    re.compile(r"\\(?:[A-Za-z]*cite[A-Za-z]*|[A-Za-z]*ref|label|url|href|input|include|includegraphics|bibliography|bibitem)\*?(?:\[[^\]\n]*\])*\{[^}\n]*\}"),
    re.compile(r"(?m)^[ \t]*(?:>[ \t]*)*\d{1,3}[.)](?=[ \t])"),  # number of a list item
]
HEADING = [re.compile(r"(?m)^#{1,6}[ \t]+((?:[A-Z]\.)?\d+(?:\.\d+)*\.?)(?=[ \t])"),
           re.compile(r"(?:\A|\n[ \t]*\n)[ \t]*(\d+(?:\.\d+)+\.?)(?=[ \t]+[A-Z][^\n]{0,70}(?:\n[ \t]*\n|\n?\Z))"),
           re.compile(r"\\(?:chapter|(?:sub)*section|paragraph)\*?\{[ \t]*(\d+(?:\.\d+)*\.?)(?=[ \t])")]


class Num:
    __slots__ = ("raw", "sign", "value", "decimals", "group", "dec", "other", "pos", "where", "spaced")

    def __init__(self, raw: str, sign: str, comma: bool):
        self.raw, self.sign, self.spaced, self.where, self.pos = raw, sign, False, "", 0
        seps = [c for c in raw if not c.isdigit()]
        self.group = self.dec = ""
        other = None  # the other reading of a form such as 1,234
        if len(seps) == 1:
            head, tail = raw.split(seps[0])
            if seps[0] in THIN + " ":
                self.group = seps[0]
            elif len(tail) == 3 and len(head) <= 3 and not head.startswith("0"):
                if (seps[0] == ",") != comma:
                    self.group, other = seps[0], f"{head}.{tail}"
                else:
                    self.dec, other = seps[0], head + tail
            else:
                self.dec = seps[0]
        elif seps and seps[0] == seps[-1]:
            self.group = seps[0]
        elif seps:
            self.group, self.dec = seps[0], seps[-1]
        plain = raw.replace(self.group, "") if self.group else raw
        if self.dec:
            plain = plain.replace(self.dec, ".")
        minus = "-" if sign else ""
        self.value = Decimal(minus + plain)
        self.decimals = len(plain.split(".")[1]) if "." in plain else 0
        self.other = Decimal(minus + other) if other else None

    @property
    def shown(self) -> str:
        return self.sign + self.raw


def numbers(text: str, comma: bool, spaced: bool = False) -> list[Num]:
    out = []
    for rx in (NUM, SPACED) if spaced else (NUM,):
        for m in rx.finditer(text):
            s = m.start()
            sign = text[s - 1] if s > 0 and text[s - 1] in MINUS and (s == 1 or text[s - 2] in " \t\n([{=<>~|,;:") else ""
            n = Num(m.group(), sign, comma)
            n.pos, n.spaced = s, rx is SPACED
            out.append(n)
    return out


class NumberIndex:
    def __init__(self, sources: list[Source], comma: bool):
        self.by_value: dict[Decimal, list[Num]] = {}
        self.by_other: dict[Decimal, Num] = {}
        decimals = []
        for src in sources:
            for p, page in enumerate(src.pages):
                for n in numbers(page, comma, spaced=True):
                    n.where = src.where(p)
                    self.by_value.setdefault(n.value, []).append(n)
                    if n.other is not None:
                        self.by_other.setdefault(n.other, n)
                    if n.decimals:
                        decimals.append((float(n.value), len(decimals), n))
        decimals.sort()
        self.floats = [d[0] for d in decimals]
        self.decimals = [d[2] for d in decimals]

    def check(self, x: Num, comma: bool) -> dict:
        same = self.by_value.get(x.value)
        if same:
            why, c = min(((differences(x, c), c) for c in same), key=lambda t: len(t[0]))
            note = "" if not why else f'the source has "{c.shown}"' + (", digits set apart by spaces, which may be two numbers" if c.spaced else "")
            return {"status": "norm" if why else "exact", "why": why, "where": c.where, "note": note}
        half = 0.5 * 10.0 ** -x.decimals
        v = float(x.value)
        lo = bisect.bisect_left(self.floats, v - half * 1.001)
        hi = bisect.bisect_right(self.floats, v + half * 1.001)
        step = Decimal(1).scaleb(-x.decimals)
        for c in sorted(self.decimals[lo:hi], key=lambda c: abs(c.value - x.value)):
            try:
                rounded = {c.value.quantize(step, rounding=r) for r in (ROUND_HALF_UP, ROUND_HALF_EVEN)}
            except InvalidOperation:
                continue
            if c.decimals > x.decimals and x.value in rounded and bool(c.sign) == bool(x.sign):
                why = ["rounding to the digits shown"] + [k for k in differences(x, c) if k != "trailing zeros"]
                return {"status": "norm", "why": why, "where": c.where, "note": f'the source has "{c.shown}"'}
        hints = []
        if x.value and -x.value in self.by_value:
            c = self.by_value[-x.value][0]
            hints.append(f'the source has "{c.shown}" in {c.where}, with the other sign')
        flag = "without --decimal-comma" if comma else "with --decimal-comma"
        if x.other is not None and x.other in self.by_value:
            c = self.by_value[x.other][0]
            hints.append(f'read {flag} it is {x.other}, and the source has "{c.shown}" in {c.where}')
        if x.value in self.by_other:
            c = self.by_other[x.value]
            hints.append(f'the source has "{c.shown}" in {c.where}, which is this value only {flag}')
        return {"status": "missing", "why": [], "where": "", "note": "; ".join(hints)}


def differences(x: Num, c: Num) -> list[str]:
    why = []
    if x.group != c.group:
        why.append("thousands separator")
    if x.dec and c.dec and x.dec != c.dec:
        why.append("decimal comma")
    if x.sign != c.sign:
        why.append("minus sign style")
    if x.decimals != c.decimals:
        why.append("trailing zeros")
    if not why and x.raw != c.raw:
        why.append("leading zeros")
    return why


# ------------------------------------------------------------------ the check


def short(text: str, width: int = 64) -> str:
    text = " ".join(text.split())
    return text if len(text) <= width else text[:width - 4].rstrip() + " ..."


def line_of(item: dict) -> str:
    shown = f'"{short(item["text"])}"' if item["kind"] == "quote" else item["text"]
    head = f'  line {item["line"]:<5} {item["kind"]:<7} {shown}'
    if item["status"] == "exact":
        return f'{head}  found as written in {item["where"]}'
    if item["status"] == "norm":
        tail = f'; {item["note"]}' if item["note"] else ""
        return f'{head}  found after normalisation ({", ".join(item["why"])}) in {item["where"]}{tail}'
    return f"{head}  NOT FOUND" + (f' ({item["note"]})' if item["note"] else "")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("document", help="Markdown, LaTeX or plain text")
    ap.add_argument("--source", action="append", required=True, metavar="FILE", help="text, Markdown, CSV or PDF; repeat for more sources")
    ap.add_argument("--what", default=None, help="comma-separated: quotes, numbers, ids (default: quotes,numbers, and ids when --id-pattern is given)")
    ap.add_argument("--id-pattern", metavar="REGEX", help="regular expression whose matches in the document are identifiers to look up")
    ap.add_argument("--decimal-comma", action="store_true", help="read 1,234 as 1.234 and 1.234 as one thousand, in document and sources")
    ap.add_argument("--min-quote-words", type=int, default=4, metavar="N", help="shortest quotation to check (default 4)")
    a = ap.parse_args()

    what = [w.strip() for w in (a.what or ("quotes,numbers,ids" if a.id_pattern else "quotes,numbers")).split(",") if w.strip()]
    if not what or set(what) - {"quotes", "numbers", "ids"}:
        stop(f"--what takes quotes, numbers and ids, not {a.what!r}")
    if "ids" in what and not a.id_pattern:
        stop("--what ids needs --id-pattern REGEX")
    id_rx = None
    if "ids" in what:
        try:
            id_rx = re.compile(a.id_pattern)
        except re.error as e:
            stop(f"--id-pattern is not a regular expression: {e}")

    doc_path = Path(a.document)
    raw = read_text(doc_path)
    tex = doc_path.suffix.lower() == ".tex"
    sources = [Source(p) for p in a.source]
    if len({s.name for s in sources}) < len(sources):
        for s in sources:
            s.name = str(s.path)

    text = raw
    for rx in CODE + (TEX_CODE if tex else []):
        text = blank(text, rx)
    line = lambda pos: raw.count("\n", 0, pos) + 1
    items, notes = [], []

    quoted, too_short, lone = quotations(text, tex, a.min_quote_words)
    if "quotes" in what:
        for s, e, q in quoted:
            first = s + len(text[s:e]) - len(text[s:e].lstrip())  # a LaTeX quote environment starts with a line break
            items.append({"line": line(first), "kind": "quote", "text": q, **check_text(q, sources, QUOTE_KINDS)})
        if too_short:
            notes.append(f"quotations shorter than {a.min_quote_words} words, not checked (see --min-quote-words): {too_short}")
        if lone:
            notes.append(f"a quotation mark without its partner on line {', '.join(map(str, lone))}: a quotation there may have been missed")

    id_spans = []
    if id_rx:
        for m in id_rx.finditer(raw):
            if m.group().strip():
                id_spans.append(m.span())
                items.append({"line": line(m.start()), "kind": "id", "text": m.group(), **check_text(m.group(), sources, ID_KINDS)})

    if "numbers" in what:
        total = len(numbers(raw, a.decimal_comma))
        masked = text
        for rx in NOT_NUMBERS:
            masked = blank(masked, rx)
        for rx in HEADING:
            masked = blank(masked, rx, 1)
        skipped = total - len(numbers(masked, a.decimal_comma))
        spans = ([(s, e) for s, e, _ in quoted] if "quotes" in what else []) + id_spans
        index = NumberIndex(sources, a.decimal_comma)
        inside = 0
        for n in numbers(masked, a.decimal_comma):
            if any(s <= n.pos < e for s, e in spans):
                inside += 1
                continue
            items.append({"line": line(n.pos), "kind": "number", "text": n.shown, **index.check(n, a.decimal_comma)})
        if skipped:
            notes.append(f"numbers in code, links, citation keys, heading and list numbers, not checked: {skipped}")
        if inside:
            notes.append(f"numbers inside a quotation or identifier, checked with it: {inside}")

    items.sort(key=lambda it: it["line"])
    print(f"{doc_path.name} against {len(sources)} source{'s' if len(sources) != 1 else ''}, checking {', '.join(what)}")
    for s in sources:
        print(f"  source {s.name}" + (f" ({s.note})" if s.note else ""))
    print()
    for it in items:
        print(line_of(it))

    print("\nSummary")
    names = {"quotes": "quote", "numbers": "number", "ids": "id"}
    for w in what:
        mine = [it for it in items if it["kind"] == names[w]]
        count = lambda status: sum(it["status"] == status for it in mine)
        if mine:
            print(f"  {w:<8} {len(mine)}: {count('exact')} found as written, {count('norm')} found after normalisation, {count('missing')} not found")
        else:
            print(f"  {w:<8} 0: none were taken from the document, so none were checked")
    for title, status in (("Needed normalisation", "norm"), ("Not found", "missing")):
        rows = [it for it in items if it["status"] == status]
        print(f"\n{title}: {len(rows)}")
        for it in rows:
            print(line_of(it))
    if notes:
        print("\nNotes")
        for n in notes:
            print(f"  {n}")
    return 1 if any(it["status"] == "missing" for it in items) else 0


if __name__ == "__main__":
    sys.exit(main())
