#!/usr/bin/env python3
r"""Check that the quotations, numbers and identifiers of a document occur in its sources.

    in_source.py report.md --source paper.pdf --source table.csv
    in_source.py report.docx --source results.xlsx --source notes.docx
    in_source.py note.tex --source interview.txt --what quotes --min-quote-words 6
    in_source.py report.md --source runs.csv --what ids,numbers --id-pattern 'RUN-\d+' --decimal-comma
    in_source.py ghi_chu.md --source paper.pdf --decimal-comma document
    in_source.py report.md --source paper.pdf --what ids --id-pattern '(Table|Figure|Section) \d+(\.\d+)*'

The document is Markdown, LaTeX, plain text or .docx, where the paragraph number stands in for the line
number. A source is text, Markdown, CSV, .docx, .xlsx (the stored values, not the formats), or a PDF, read with the
program `pdftotext` (poppler) or, when that is not on the path, with the Python library PyMuPDF if it is
installed. Three kinds of items are taken from the document:

    quotes    text inside straight or curly double quotes, guillemets, LaTeX ``...'' or a block quote,
              with at least --min-quote-words words (default 4)
    numbers   every number, except those in code, HTML tags, links, citation keys ([@lee2019], \cite{...},
              [12], the year after "et al."), dates written in full (2031-03-09, 09/03/2031), powers
              (10^6, 1e6), heading and list numbers, numbers joined to letters (CO2, RUN-12, 5h30), and
              those inside a quotation or identifier that is checked anyway
    ids       every match of --id-pattern, for run names, table numbers, section references and the like

Each item gets one line with its line number in the document and one of three results:

    found as written              the same characters stand in a source
    found after normalisation     found once differences of typesetting are set aside. The line names
                                  each difference that had to be set aside: whitespace and line breaks,
                                  hyphenation at a line end, quote style, dash style, ligatures,
                                  invisible characters, raised or lowered digits, Unicode form or
                                  place of a Vietnamese tone mark (hòa and hoà), capital letters,
                                  markup in the document, punctuation at the ends, ellipsis standing
                                  for left-out words, words in square brackets added by the writer, a
                                  reference or footnote number joined to a word in the source, a page
                                  number or running line of the layout between two columns or pages, text
                                  between the two halves at a page break (a header, footer or
                                  footnote; the line shows that text), thousands separator, decimal
                                  comma, minus sign style, trailing or leading zeros, rounding to the
                                  digits shown
    not found                     with the nearest thing in the sources when there is one

A found item names the source file, and the page of the file for a PDF (often not the number printed
on the page). The summary gives the count of each result for each kind and lists again every item that
needed normalisation or was not found. A found number under 100 without decimals, or a year, is marked
weak, and the summary counts the weak ones apart: in real notes most numbers are of this kind, and such
a number stands in almost any source, so that finding it shows little.

Numbers are compared by value. Without --decimal-comma, 1,234 is one thousand and 1.234 has three
decimals. With it, 1,234 has three decimals and 1.234 is one thousand: in the document and in the
sources alike, or with `--decimal-comma document` in the document only (a note with decimal commas
about a paper with decimal points), or with `--decimal-comma sources` in the sources only. Forms that
can be read only one way (3,5 or 1.234.567) are read that way in every mode.
A number counts as rounded when a source number with more decimals rounds to the digits shown.

Ends with status 0 when every item was found, 1 when at least one was not, 2 when nothing could be
checked: a file cannot be read, the document is empty, or no source has any text (a scanned PDF).
Only the standard library is needed, and `pdftotext` or PyMuPDF for PDFs.

What was checked is that the characters stand somewhere in the sources. Nothing about meaning was
checked, and no result line confirms a statement of the document.

What it cannot tell you: a number that occurs somewhere in the source may still be the wrong number
for the sentence, and a short number such as 3 is found in almost any source. A quotation that is
found says nothing about whether the sentence around it reports the source fairly, or names the right
speaker and page. "Not found" in a PDF may be a fault of text extraction (a scan, two columns read
out of order, a page header between two halves of a sentence), so open the page before you conclude.
A number that was converted or rescaled (1.2 million for 1,234,567, or 45% for 0.45) and a quotation
that was translated are reported as not found. Text between quotation marks is not always a quotation
from the source (a term, a title, your own wording), and such text is reported as not found too. A number
written with spaces between groups of digits in the document (1 234 567) is read as three numbers.
"""
from __future__ import annotations

import argparse
import bisect
import copy
import csv
import re
import shutil
import subprocess
import sys
import unicodedata
import xml.etree.ElementTree as ET
import zipfile
import zlib
from collections import Counter
from decimal import ROUND_HALF_EVEN, ROUND_HALF_UP, Decimal, InvalidOperation
from functools import lru_cache
from pathlib import Path

csv.field_size_limit(1 << 30)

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
UNI = "Unicode form or place of a Vietnamese tone mark"
SUP = "raised or lowered digits"
REFMARK = "a reference or footnote number joined to a word in the source"
PAGEGAP = "text between its two halves at a page break"
RUNNING = "a page number or running line of the layout in the middle of it"
ORDER = [MARKUP, ENDP, CASE, INV, LIG, SUP, UNI, QUOTE, DASH, HYPH, WS]
REPORT_ORDER = [WS, HYPH, QUOTE, DASH, LIG, INV, SUP, UNI, CASE, MARKUP, ENDP, ELLIPSIS, INSERTED, REFMARK, PAGEGAP]
QUOTE_KINDS = frozenset(ORDER)
ID_KINDS = QUOTE_KINDS - {MARKUP, ENDP}

LIG_MAP = str.maketrans({"\ufb00": "ff", "\ufb01": "fi", "\ufb02": "fl", "\ufb03": "ffi", "\ufb04": "ffl", "\ufb05": "st", "\ufb06": "st"})
# Single and double marks become one sign, because a quotation inside a quotation is written with the other kind.
QUOTE_MAP = str.maketrans({c: '"' for c in "'\u2018\u2019\u201a\u201b\u2032\u2039\u203a\u201c\u201d\u201e\u201f\u2033\u00ab\u00bb"})
SUP_MAP = str.maketrans({c: str(i % 10) for i, c in enumerate("\u2070\u00b9\u00b2\u00b3\u2074\u2075\u2076\u2077\u2078\u2079\u2080\u2081\u2082\u2083\u2084\u2085\u2086\u2087\u2088\u2089")})
# Vietnamese is written with the tone mark on either vowel of oa, oe and uy (hòa or hoà, thủy or thuỷ).
TONE = {unicodedata.normalize("NFC", a + t) + b: a + unicodedata.normalize("NFC", b + t)
        for x, y in ("oa", "oe", "uy") for a in (x, x.upper()) for b in (y, y.upper()) for t in "\u0300\u0301\u0303\u0309\u0323"}
TONE_RX = re.compile("|".join(TONE))
REF_DIGITS = r"(?:\d{1,3}(?:[,\u2013-]\d{1,3})*)?"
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
    if UNI in kinds:
        text = TONE_RX.sub(lambda m: TONE[m.group()], unicodedata.normalize("NFC", text))
    if LIG in kinds:
        text = text.translate(LIG_MAP)
    if SUP in kinds:
        text = text.translate(SUP_MAP)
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
def needle_rx(needle: str, hyph: bool, loose: bool = False) -> re.Pattern:
    if not hyph and not loose:
        return re.compile(re.escape(needle))
    # A hyphen of the document may be missing in the source text (some versions of pdftotext drop it at a
    # line end), and a word of the document may carry a line-end hyphen in the source. With `loose`, a word
    # of the source may also carry the number of a reference or footnote at its end ("outcomes40.").
    between = lambda i: 0 < i < len(needle) - 1 and needle[i - 1].isalpha() and needle[i + 1].isalpha()
    parts = []
    for i, c in enumerate(needle):
        part = f"[-{M}]?" if hyph and c == "-" and between(i) else re.escape(c)
        if loose and c.isalpha() and i + 1 < len(needle) and not (needle[i + 1].isalnum() or needle[i + 1] in "-_'\""):
            part += REF_DIGITS
        parts.append(part)
    return re.compile((f"{M}?" if hyph else "").join(parts))


def wordy(c: str) -> bool:
    return c.isalnum() or c == "_" or c == M


def find(hay: str, needle: str, pos: int = 0, hyph: bool = False, loose: bool = False) -> tuple[int, int] | None:
    """First place at or after `pos` where the needle stands as whole words."""
    if not needle:
        return None
    for m in needle_rx(needle, hyph, loose).finditer(hay, pos):
        s, e = m.span()
        if wordy(needle[0]) and s > 0 and wordy(hay[s - 1]):
            continue
        if wordy(needle[-1]) and e < len(hay) and wordy(hay[e]):
            if not (loose and needle[-1].isalpha() and re.match(r"\d{1,3}(?:[,\u2013-]\d{1,3})*(?!\w)", hay[e:e + 12])):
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


W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
UNREADABLE = (OSError, KeyError, IndexError, ValueError, TypeError, RuntimeError, EOFError, zipfile.BadZipFile, zlib.error, ET.ParseError)


def unzip(path) -> zipfile.ZipFile:
    """An Office file as the zip it is. One that would fill the memory when unpacked is refused."""
    z = zipfile.ZipFile(path)
    if sum(i.file_size for i in z.infolist() if i.filename.endswith(".xml")) > 1 << 29:
        raise ValueError("it unpacks to more than 500 MB of text")
    return z


def why_not(path, e: Exception) -> str:
    """Why an Office file cannot be read, in words of the person who has it."""
    try:
        with open(path, "rb") as f:
            if f.read(8) == b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1":
                return "it is an old .doc or .xls file or is protected by a password; save it as .docx or .xlsx without a password"
    except OSError:
        pass
    return str(e)


SKIP = {W + "pPr", W + "rPr", W + "moveFrom", "{http://schemas.openxmlformats.org/markup-compatibility/2006}Fallback"}
MARKS = {W + "tab": " ", W + "br": " ", W + "cr": " ", W + "noBreakHyphen": "-"}


def paragraphs(e):
    """The paragraphs of a .docx in order. A text box is stored twice, for old and new programs, and counts once; text
    that tracked changes moved away is left out."""
    for c in e:
        if c.tag not in SKIP:
            if c.tag == W + "p":
                yield c
            yield from paragraphs(c)


def text_of(p) -> str:
    """The text of one paragraph, without that of a text box hung on it, which comes as a paragraph of its own."""
    return "".join((c.text or "") if c.tag == W + "t" else MARKS.get(c.tag) or text_of(c) for c in p if c.tag not in SKIP and c.tag != W + "p")


def office(path: Path) -> tuple[list[str], list[str]]:
    """The text of a .docx (body, footnotes, endnotes; one line for each paragraph) or of each sheet of an .xlsx,
    with the names of the sheets. Text that tracked changes delete or move away is not in it."""
    x = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    rid = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
    try:
        with unzip(path) as z:
            have = set(z.namelist())
            tree = lambda n: ET.fromstring(z.read(n))
            if path.suffix.lower() == ".docx":
                parts = [n for n in ("word/document.xml", "word/footnotes.xml", "word/endnotes.xml") if n in have]
                return ["\n".join(text_of(p) for n in parts for p in paragraphs(tree(n)))], []
            shared = ["".join(e.text or "" for e in s.iter(x + "t")) for s in tree("xl/sharedStrings.xml")] if "xl/sharedStrings.xml" in have else []
            target = {r.get("Id"): r.get("Target") for r in tree("xl/_rels/workbook.xml.rels")}
            pages, names = [], []
            for s in tree("xl/workbook.xml").iter(x + "sheet"):
                rows = []
                for row in tree("xl/" + target[s.get(rid)].removeprefix("/xl/")).iter(x + "row"):
                    cells = []
                    for c in row.iter(x + "c"):
                        v = c.find(x + "v")
                        if c.get("t") == "s" and v is not None:
                            cells.append(shared[int(v.text)])
                        elif c.get("t") == "inlineStr":
                            cells.append("".join(e.text or "" for e in c.iter(x + "t")))
                        elif v is not None and v.text:
                            try:  # 1.2E-3 and 0.30000000000000004 as a reader would see them
                                cells.append(f"{float(v.text):.12g}" if "e" not in f"{float(v.text):.12g}" else f"{float(v.text):.20f}".rstrip("0"))
                            except ValueError:
                                cells.append(v.text)
                    rows.append("\t".join(cells))
                pages.append("\n".join(rows))
                names.append(s.get("name") or "")
            return pages, names
    except UNREADABLE as e:
        stop(f"{path}: cannot be read ({why_not(path, e)})")
    return [], []


def pdf_pages(path: Path) -> list[str]:
    if not path.is_file():
        stop(f"{path}: cannot be read (no such file)")
    if not shutil.which("pdftotext"):
        try:  # the PyMuPDF library stands in when it is installed; it is never required
            import fitz
            with fitz.open(str(path)) as doc:
                pages = [page.get_text() for page in doc]
        except ImportError:
            stop(f"{path}: reading a PDF needs the program pdftotext (poppler), which is not on the path. "
                 "Install poppler, or turn the PDF into text yourself and give that file as the source.")
        except Exception as e:
            stop(f"{path}: PyMuPDF could not read it ({str(e)[:200]})")
        print(f"note: pdftotext is not on the path, so {path.name} was read with PyMuPDF", file=sys.stderr)
        return pages
    r = subprocess.run(["pdftotext", "-enc", "UTF-8", str(path), "-"], capture_output=True)
    if r.returncode != 0:
        stop(f"{path}: pdftotext could not read it ({r.stderr.decode('utf-8', 'replace').strip()[:200] or 'no message'})")
    lines = [l for l in r.stderr.decode("utf-8", "replace").splitlines() if l.startswith("Syntax Error")]
    if lines:                                       # it went on in spite of a damaged file
        print(f"note: {path.name} has faults ({lines[0][:100]}), so text of it may be missing, and what stands there may be reported as not found", file=sys.stderr)
    pages = r.stdout.decode("utf-8", "replace").split("\f")
    return pages[:-1] if len(pages) > 1 and not pages[-1].strip() else pages


def without_running_lines(pages: list[str]) -> list[str]:
    """The pages without what the layout repeats: numbers alone on a line, and lines that three pages or more have in
    common but for their numbers. They stand between two columns or two pages, in the middle of a sentence."""
    shape = lambda line: re.sub(r"\d+", "0", " ".join(line.split()))
    often = Counter(s for page in pages for s in {shape(line) for line in page.split("\n")})
    return ["\n".join(line for line in page.split("\n") if often[shape(line)] < 3 and re.search(r"[^\W0]", shape(line))) for page in pages]


class Source:
    def __init__(self, path: str):
        self.path = Path(path)
        self.name = self.path.name
        self.paged = self.path.suffix.lower() == ".pdf"
        self.note = ""
        self.sheets: list[str] = []
        if self.path.suffix.lower() in (".docx", ".xlsx"):
            self.pages, self.sheets = office(self.path)
            self.note = f"{len(self.sheets)} sheets" if self.sheets else ""
        elif self.paged:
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
        if self.sheets:
            return f"{self.name}, sheet {self.sheets[p1]}"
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

    def locate(self, text: str, universe: frozenset, loose: bool = False) -> tuple[int, int, list[str]] | None:
        """Pages on which the text stands, and the differences that had to be set aside to find it."""
        hay, starts = self.joined(universe)
        hit = find(hay, norm(text, universe, True), 0, HYPH in universe, loose)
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
            if find(local, norm(text, trial, True), 0, HYPH in trial, loose):
                kinds = set(trial)
        return p1, p2, [k for k in REPORT_ORDER if k in kinds] + ([REFMARK] if loose else [])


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
        return (in_pieces(text, sources) or with_ref_numbers(text, sources) or past_running_lines(text, sources) or over_page_break(text, sources)
                or {"status": "missing", "why": [], "where": "", "note": nearest(text, sources)})
    return {"status": "missing", "why": [], "where": "", "note": ""}


def with_ref_numbers(text: str, sources: list[Source]) -> dict | None:
    """A quotation whose words carry, in the source, the number of a reference or footnote ("outcomes40.")."""
    for src in sources:
        got = src.locate(text, QUOTE_KINDS, loose=True)
        if got:
            return {"status": "norm", "why": got[2], "where": src.where(got[0], got[1]), "note": ""}
    return None


def past_running_lines(text: str, sources: list[Source]) -> dict | None:
    """A quotation that runs from one column or page to the next, with a page number or the line of the journal between."""
    for src in sources:
        if src.paged:
            if not hasattr(src, "bare"):
                src.bare = copy.copy(src)
                src.bare.pages, src.bare._joined = without_running_lines(src.pages), {}
            got = src.bare.locate(text, QUOTE_KINDS)
            if got:
                return {"status": "norm", "why": got[2] + [RUNNING], "where": src.where(got[0], got[1]), "note": ""}
    return None


def over_page_break(text: str, sources: list[Source]) -> dict | None:
    """A quotation that stands in two halves, at the foot of one page and the head of the next, with a
    running header, a page number or a footnote between them in the text of the PDF."""
    words = norm(text, QUOTE_KINDS, True).split(" ")
    if len(words) < 5:
        return None
    for src in sources:
        if not src.paged:
            continue
        hay, starts = src.joined(QUOTE_KINDS)
        for k in range(2, len(words) - 1):  # at least two words on each side
            first, second, pos = " ".join(words[:k]), " ".join(words[k:]), 0
            while True:
                a = find(hay, first, pos, True, True)
                if not a:
                    break
                pos = a[0] + 1
                i = bisect.bisect_left(starts, a[1], 1)
                if i < len(starts) and starts[i] - a[1] <= 800:
                    b = find(hay, second, starts[i], True, True)
                    if b and b[0] - starts[i] <= 400:
                        gap = hay[a[1]:b[0]].replace(M, "").strip()
                        p1 = bisect.bisect_right(starts, a[0]) - 1
                        p2 = bisect.bisect_right(starts, b[1] - 1) - 1
                        note = f'between the halves the source text has "{gap if len(gap) <= 90 else gap[:45] + " ... " + gap[-40:]}"; check that this is only a header, footer or footnote'
                        return {"status": "norm", "why": [PAGEGAP], "where": src.where(p1, p2), "note": note}
    return None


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
        if p1 != p2 or any(g > 60 for g in gaps):
            note += "; the parts stand far apart, so check that they belong to one passage"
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
        re.compile(r"(?s)\A---\n.*?\n(?:---|\.\.\.)[ \t]*\n"), re.compile(r"</?[A-Za-z][^<>\n]*>")]
TEX_CODE = [re.compile(r"(?s)\A.*?\\begin\{document\}"), re.compile(r"(?m)(?<!\\)(?:\\\\)*%.*$"),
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
NUM = re.compile(r"(?<![\w.,])(?<![^\W\d_]-)(?:\d{1,3}(?P<g>[,.%s])\d{3}(?:(?P=g)\d{3})*(?:(?!(?P=g))[.,]\d+)?|\d+(?:[.,]\d+)?)(?![.,]?\d)(?!(?![kcmd]?m[23](?!\w))[^\W\d_]+\d)" % THIN)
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
    re.compile(r"(?<![\w.,/-])(?:\d{4}-\d{2}-\d{2}|\d{1,2}([/.-])\d{1,2}\1\d{4}|\d{1,2}/\d{4})(?![\w/-])"),  # a date
    re.compile(r"(?<![\w.,])\d+(?:[.,]\d+)?(?:\s?(?:\^|\*\*)\s?[-\u2212]?\d+|[eE][-+\u2212]?\d+)(?!\w)"),  # 10^6, 1e6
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

    def check(self, x: Num) -> dict:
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
        if x.value in self.by_other:
            c = self.by_other[x.value]
            hints.append(f'the source has "{c.shown}" in {c.where}, which is this value only when its comma or point is read the '
                         "other way; if document and sources write numbers differently, see --decimal-comma document or sources")
        elif x.other is not None and x.other in self.by_value:
            c = self.by_value[x.other][0]
            hints.append(f'read the other way the number of the document is {x.other}, and the source has "{c.shown}" in {c.where}')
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
    weak = "  (weak: so short a number, or a year, stands in almost any source)" if item.get("weak") else ""
    if item["status"] == "exact":
        return f'{head}  found as written in {item["where"]}{weak}'
    if item["status"] == "norm":
        tail = f'; {item["note"]}' if item["note"] else ""
        return f'{head}  found after normalisation ({", ".join(item["why"])}) in {item["where"]}{tail}{weak}'
    return f"{head}  NOT FOUND" + (f' ({item["note"]})' if item["note"] else "")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("document", help="Markdown, LaTeX, plain text or .docx")
    ap.add_argument("--source", action="append", required=True, metavar="FILE", help="text, Markdown, CSV, .docx, .xlsx or PDF; repeat for more sources")
    ap.add_argument("--what", default=None, help="comma-separated: quotes, numbers, ids (default: quotes,numbers, and ids when --id-pattern is given)")
    ap.add_argument("--id-pattern", metavar="REGEX", help="regular expression whose matches in the document are identifiers to look up")
    ap.add_argument("--decimal-comma", nargs="?", const="both", default="", choices=["both", "document", "sources"], metavar="WHERE",
                    help="read 1,234 as 1.234 and 1.234 as one thousand: in document and sources (no value, or both), "
                         "in the document only (document), or in the sources only (sources)")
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
    raw = office(doc_path)[0][0] if doc_path.suffix.lower() == ".docx" else read_text(doc_path).replace("\r\n", "\n")
    if not raw.strip():
        stop(f"{doc_path}: the document has no text, so nothing could be checked")
    tex = doc_path.suffix.lower() == ".tex"
    sources = [Source(p) for p in a.source]
    textless = [s.path.name for s in sources if not any(p.strip() for p in s.pages)]
    if len(textless) == len(sources):
        stop(f"no source has any text ({', '.join(textless)}), so nothing could be checked. "
             "A scanned PDF needs OCR first. This is not the same as items that were looked for and not found.")
    comma_doc, comma_src = a.decimal_comma in ("both", "document"), a.decimal_comma in ("both", "sources")
    if len({s.name for s in sources}) < len(sources):
        for s in sources:
            s.name = str(s.path)

    text = raw
    for rx in CODE + (TEX_CODE if tex else []):
        text = blank(text, rx)
    line = lambda pos: raw.count("\n", 0, pos) + 1
    items, notes = [], []
    others = re.findall(r"\\(?:input|include|subfile)(?![A-Za-z])\s*\{?([^\s{}\\]+)", text) if tex else []
    if others:
        notes.append(f"files that the document pulls in are not read, so give each by itself: {', '.join(others)}")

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
        total = len(numbers(raw, comma_doc))
        masked = text
        for rx in NOT_NUMBERS:
            masked = blank(masked, rx)
        for rx in HEADING:
            masked = blank(masked, rx, 1)
        skipped = total - len(numbers(masked, comma_doc))
        spans = ([(s, e) for s, e, _ in quoted] if "quotes" in what else []) + id_spans
        index = NumberIndex(sources, comma_src)
        inside = 0
        for n in numbers(masked, comma_doc):
            if any(s <= n.pos < e for s, e in spans):
                inside += 1
                continue
            weak = not n.decimals and (abs(n.value) < 100 or (1900 <= abs(n.value) <= 2099 and not n.group))
            items.append({"line": line(n.pos), "kind": "number", "text": n.shown, "weak": weak, **index.check(n)})
        if skipped:
            notes.append(f"numbers in code, HTML tags, links, citation keys, dates, powers, heading and list numbers, not checked: {skipped}")
        if textless:
            notes.append(f"a source without any text, in which nothing could be found: {', '.join(textless)}")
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
            weak = sum(bool(it.get("weak")) and it["status"] != "missing" for it in mine)
            if weak:
                strong = len(mine) - count("missing") - weak
                print(f"           of the numbers found, {weak} are weak (under 100 without decimals, or a year) and {strong} are not; "
                      "a weak one stands in almost any source, so finding it shows little")
        else:
            print(f"  {w:<8} 0: none were taken from the document, so none were checked")
    for title, status in (("Needed normalisation", "norm"), ("Not found", "missing")):
        rows = [it for it in items if it["status"] == status and not (status == "norm" and it.get("weak"))]
        print(f"\n{title}: {len(rows)}")
        for it in rows:
            print(line_of(it))
    if notes:
        print("\nNotes")
        for n in notes:
            print(f"  {n}")
    print("\nChecked: that these characters stand somewhere in the sources. Not checked: that a number is the one "
          "for its sentence, that a quotation is used fairly or given to the right speaker and page, or that anything means the same.")
    return 1 if any(it["status"] == "missing" for it in items) else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")     # a pipe on Windows is not, and would stop at the first letter it lacks
    sys.exit(main())
