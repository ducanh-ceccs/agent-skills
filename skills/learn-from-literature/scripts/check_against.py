#!/usr/bin/env python3
# /// script
# dependencies = ["pymupdf==2.3"]
# ///
"""Do the numbers and quotations of a text stand in its sources, on the page the text names?

    uv run check_against.py draft.md paper.pdf results.csv      python3 does as well when PyMuPDF is installed
    uv run check_against.py studies.md paper.pdf                a table works too: each cell is looked at with its own page

Text and sources are Markdown, text, LaTeX or CSV; a source may be a PDF. Turn Word and Excel into text first (markitdown).
Only what needs a look is printed, with the line of the text:
  NOT ON p. 212, but on 211     the page the sentence or the cell names does not have it, others do
  ROUNDED from 35.8             no source has the number itself, one has a longer number that rounds to it
  CUT after "not"               the quotation is there, and a "not" or "never" that stands right before it was left out
  ONLY INSIDE a longer word     "effective" where the source has "ineffective", 5 of 20 where it has 15 of 20
  NOWHERE                       no source has it. It may be computed, converted or written as a word: say how it was got
A page counts as the page of the file and as the number printed on it. Years, numbers of one digit unless a % follows, and the numbers of pages,
tables, figures, sections and list items are left out. A number without a page is looked for in all sources, which shows little:
a short number stands in almost any long paper. So name the page. Found means that the characters stand there and nothing more.
Status 0 nothing to look at, 1 something, 2 a source without text (a scan needs OCR first).
"""
import re
import sys
import unicodedata
from pathlib import Path

NUMBER = re.compile(r"(?<![\w.,/-])\d+(?:[.,]\d+)*(?![\w/]|[.,]\d|-\d)")
PAGES = re.compile(r"\b(?:pp?\.|pages?|tr\.|trang)\s*(\d+(?:\s*[-\u2013,;]\s*(?:pp?\.\s*|tr\.\s*)?\d+)*)(?![.,]?\d|\s*%)", re.I)
PLACES = re.compile(r"\b(?:pp?\.|pages?|tr\.|trang|table|tab\.|fig(?:ure|\.)?|section|eq\.|appendix|line|bảng|hình|mục)\s*[\dA-Z][\d.]*(?:\s*[-\u2013,;]\s*\d+)*|\]\([^)]*\)|https?://\S+|\b10\.\d{4,}/\S+|`[^`]*`|\[@[^\]]*\]", re.I)
QUOTE = re.compile(r'["\u201c\u00ab]([^"\u201c\u201d\u00ab\u00bb]{12,})["\u201d\u00bb]')


DENIED = re.compile(r"(not|never|cannot|without|hardly|khong|chua)$")


def plain(s):
    """Letters and digits only, without accents, so that line ends, hyphens, ligatures and tone marks make no difference."""
    s = unicodedata.normalize("NFKD", unicodedata.normalize("NFKC", s).lower())
    return "".join(c for c in s if c.isalnum())


def values(s):
    """The ways a number can be read: 1,234 is 1234 or 1.234, and 12.5 is never 125."""
    ways = [s.replace(",", "")] if re.fullmatch(r"\d{1,3}(,\d{3})+(\.\d+)?|\d+(\.\d+)?", s) else []
    ways += [s.replace(".", "").replace(",", ".")] if re.fullmatch(r"\d{1,3}(\.\d{3})+(,\d+)?|\d+,\d+", s) else []
    return {re.sub(r"\.0+$", "", w) for w in ways or [s]}


def edges(page):
    """Where words begin and end in the letters of a page."""
    first, last, at = set(), set(), 0
    for w in page.split():
        first.add(at)
        at += len(plain(w))
        last.add(at)
    return first, last


class Source:
    def __init__(self, path):
        self.name, self.offset = Path(path).name, None
        if path.lower().endswith(".pdf"):
            import pymupdf
            pymupdf.TOOLS.mupdf_display_errors(False)        # a damaged font says nothing about the text
            with pymupdf.open(path) as doc:
                self.pages = [p.get_text() for p in doc]
            votes = {}                                       # the printed number runs along with the page of the file
            for i, page in enumerate(self.pages, 1):
                words = page.split()
                for n in {int(w) for w in words[:12] + words[-12:] if re.fullmatch(r"\d{1,5}", w)}:
                    votes[n - i] = votes.get(n - i, 0) + 1
            best = max(votes, key=votes.get, default=0)
            if best and votes[best] >= max(2, len(self.pages) / 3):
                self.offset = best
        else:
            self.pages = [Path(path).read_text(encoding="utf-8", errors="replace")]
        self.numbers = [{v for n in re.findall(r"\d+(?:[.,]\d+)*", unicodedata.normalize("NFKC", p)) for v in values(n)} for p in self.pages]
        self.letters, self.edges = [plain(p) for p in self.pages], [edges(p) for p in self.pages]

    def shown(self, i):
        return i + 1 + (self.offset or 0)

    def cited(self, n):
        """The pages of the file that p. n can mean."""
        return {i for i in (n - 1, n - 1 - (self.offset or 0)) if 0 <= i < len(self.pages)}

    def with_number(self, n):
        if n.endswith("%"):                                   # "3 %": the digit alone stands almost anywhere
            return {i for i, page in enumerate(self.pages) if re.search(rf"(?<![\d.,]){n[0]}(?:[.,]0+)?\s?(?:%|per ?cent)", unicodedata.normalize("NFKC", page))}
        return {i for i, page in enumerate(self.numbers) if values(n) & page}

    def with_quote(self, q, whole=True):
        """Pages that hold the quotation; with `whole` only where it does not begin or end inside a word ("effective" in "ineffective", 5 in 15)."""
        q, hit = plain(q), set()
        for i, (page, (first, last)) in enumerate(zip(self.letters, self.edges)):
            for m in re.finditer(f"(?={re.escape(q)})", page):
                a, b = m.start(), m.start() + len(q)
                if not whole or a in first and (b in last or page[b - 1].isalpha() and page[b].isdigit()):       # a footnote number may hang on the last word
                    hit.add(i)
        for i in range(len(self.pages) - 1):                  # over a page break, with a running head or a footnote between
            cuts = [k for k in range(12, len(q) - 5) if q[:k] in self.letters[i][-len(q) - 600:]]
            if cuts and q[max(cuts):] in self.letters[i + 1][:len(q) + 600]:
                hit |= {i, i + 1}
        return hit


def pieces(line):
    """(text, pages named for it): table cells by themselves, otherwise up to and with each page that is named."""
    for cell in line.strip().strip("|").split("|") if line.lstrip().startswith("|") else [line]:
        at, last, ahead = 0, [], []
        for m in PAGES.finditer(cell):
            last = [n for a, b in re.findall(r"(\d+)(?:\s*[-\u2013]\s*(\d+))?", m[1]) for n in range(int(a), min(int(b or a), int(a) + 40) + 1)]
            yield cell[at:m.end()], ahead or last
            at, ahead = m.end(), last if re.match(r"[)*\s]*:", cell[m.end():]) else []      # "p. 5: the text" names it in front
        if cell[at:].strip():
            yield cell[at:], ahead or (last if not re.search(r"[.!?]\W*\s+\w", cell[at:]) else [])


def blocks(text):
    """(line, text): a paragraph whose lines were wrapped is one text, so that a quotation or a page over a line end is seen; each table row, heading and list item is its own."""
    out, going = [], False
    for i, line in enumerate(text.splitlines(), 1):
        alone = re.match(r"\s*(\||#|```|~~~)", line)
        if not line.strip() or alone:
            going = False
        if line.strip():
            if going and not re.match(r"\s*([-*+]|\d+[.)])\s", line):
                out[-1][1] += " " + line.strip()
            else:
                out.append([i, line])
            going = not alone
    return out


def denied(q, sources):
    """The "not" that stands right before the quotation in every place where it occurs."""
    before = [DENIED.search(page[:page.index(plain(q))]) for s in sources for page in s.letters if plain(q) in page]
    return before[0][1] if before and all(before) else ""


def verdict(item, find, sources, pages, rounded=()):
    hits = {s: find(s) for s in sources}
    if not any(hits.values()):
        if any(find(s, False) for s in sources):
            return "ONLY INSIDE a longer word or number"
        return "ROUNDED from " + ", ".join(sorted(rounded)[:3]) if rounded else "NOWHERE"
    paged = [s for s in sources if len(s.pages) > 1]
    if pages and paged and not any(hits[s] & s.cited(n) for s in paged for n in pages) and not any(hits[s] for s in sources if s not in paged):
        on = sorted({s.shown(i) for s in paged for i in hits[s]})
        return f"NOT ON p. {pages[0]}, but on {', '.join(map(str, on[:6]))}{' ...' if len(on) > 6 else ''}"
    return ""


def main(args):
    if len(args) < 2:
        raise SystemExit(__doc__)
    sources = [Source(a) for a in args[1:]]
    empty = [s.name for s in sources if not any(s.letters)]
    if empty:
        print("no text, so nothing can be found in it (a scan needs OCR first):", *empty)
        return 2
    longer = {v for s in sources for page in s.numbers for v in page if re.fullmatch(r"\d+\.\d+", v)}
    looked = look = without = 0
    draft = unicodedata.normalize("NFC", Path(args[0]).read_text(encoding="utf-8"))
    if not draft.strip():
        print(f"{args[0]} holds no text, so nothing was looked up")
        return 2
    for i, line in blocks(draft):
        for text, pages in pieces(line):
            quotes = QUOTE.findall(text)
            rest = PLACES.sub(lambda m: " " * len(m[0]), QUOTE.sub(" ", re.sub(r"^\s*(?:[-*]\s+)?(?:#+\s*[\d.]*|\d+[.)])\s", " ", text)))
            numbers = [n for n in NUMBER.findall(rest) if len(n) > 1 and not re.fullmatch(r"(?:19|20)\d\d|0\d+", n)]
            numbers += [f"{n} %" for n in re.findall(r"(?<![\w.,/-])(\d)\s?%", rest)]
            for item in [*quotes, *numbers]:
                quote = item in quotes
                near = {x for x in longer for v in values(item) if len(x) > len(v) and f"{float(x):.{len(v.partition('.')[2])}f}" == v} if not quote else ()
                said = verdict(item, (lambda s, whole=True: s.with_quote(item, whole)) if quote else (lambda s, whole=True: whole and s.with_number(item)), sources, pages, near)
                if quote and not said and denied(item, sources):
                    said = f'CUT after "{denied(item, sources)}"'
                looked += 1
                without += not pages
                if said:
                    look += 1
                    print(f"line {i}: {repr(item[:70]) if quote else item}  {said}   | {' '.join(rest.split())[:70]}")
    print(f"{looked} numbers and quotations looked up, {look} to look at; {without} had no page named, so finding those shows little")
    return int(look > 0)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
