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
  ONLY WITHOUT the minus        -35 in the text, 35 in every source
  CUT after "not"               the quotation is there, and a "no", "not" or "never" that stands right before it was left out
  ONLY INSIDE a longer word     "effective" where the source has "ineffective", 5 of 20 where it has 15 of 20
  NOWHERE; 35.8 would round to it    no source has it. It may be rounded, computed, converted or written as a word: say how it was got.
                                With many numbers in the sources something nearly always "would round to it"
A page counts as the page of the file and as the number printed on it. Years, numbers of one digit unless a % follows, and the numbers of pages,
tables, figures, sections and list items, dates, parts of names (A4) and what stands in backticks are left out. A number without a page is looked for in all sources, which shows little:
a short number stands in almost any long paper. So name the page. Found means that the characters stand there and nothing more.
Status 0 nothing to look at, 1 something, 2 a source without text (a scan needs OCR first) or that could not be read.
"""
import csv
import re
import sys
import unicodedata
from pathlib import Path

SPAN = r"\d+\s*[-\u2013]\s*\d+"
ITEM = rf"(?:{SPAN}(?:\s*[,;]\s*{SPAN})*|\d+)"                  # "p. 5, 7)" and "p. 5-7, 9-11" are pages, the 61 of "p. 2, 61 plots" is none
PAGES = re.compile(rf"\b(?:pp?\.|pages?|tr\.|trang)\s*({ITEM}(?:\s*[,;]\s*(?:(?:pp?\.|tr\.)\s*{ITEM}|{ITEM}(?=\s*[,;)\].]|\s+and\s|\s*$)))*)(?![.,]?\d|\s*%)", re.I)
PLACES = re.compile(r"\b(?:pp?\.|pages?|tr\.|trang|table|tab\.|fig(?:ure|\.)?|section|eq\.|appendix|line|bảng|hình|mục)\s*[\dA-Z][\d.]*(?:\s*[-\u2013,;]\s*\d+(?![.,]?\d|\s*%|\s+(?!and\b|or\b|und\b|và\b)[^\W\d]))*|\]\([^)]*\)|https?://\S+|\b10\.\d{4,}/\S+|`[^`]*`|\[@[^\]]*\]", re.I)
QUOTE = re.compile(r'["\u201c\u201e\u00ab]([^"\u201c\u201d\u201e\u00ab\u00bb]+)["\u201c\u201d\u00bb]')
DENIED = re.compile(r"no|not|nor|neither|never|cannot|without|hardly|khong|chua|(is|was|are|were|do|does|did|has|have|had|ca|wo|would|could|should)nt")


def quoted(text):
    """The quotations of two words or more; a single word in quotation marks is mostly no quotation."""
    return [m for m in QUOTE.finditer(text) if len(m[1]) >= 12 or len(m[1].split()) > 1]


def numbers_in(text):
    """(numbers, how many were left out): 35, 12.5kg, both ends of 71-79 and of 5/20, and -35 with its sign. Not A4, COVID-19, 3rd, 1.2.3 or a date."""
    out, left = [], 0
    for m in re.finditer(r"\d+(?:[.,]\d+)*", text):
        before, after = text[max(0, m.start() - 12):m.start()], text[m.end():m.end() + 12]
        name = re.search(r"[^\W\d]$|[^\W\d]-$|[\d.,]$|[\w.]/$|\d[-/]\d+[-/]$", before) and not re.search(r"(?<![\d/-])\d+/$", before)
        name = name or re.search(r"\d[-/]$", before) and re.match(r"[-/]\d", after)              # the month in a date
        name = name or re.match(r"(st|nd|rd|th|D)\b|[^\W\d]*\d|[^\W\d]{6}|_|[-/]\d+[-/]\d|[.,]\d", after)
        if name or len(m[0]) == 1 or re.fullmatch(r"(?:19|20)\d\d|0\d+", m[0]):
            left += 1
        else:
            out.append(("-" if re.search(r"(^|[^\w)%\s])[-\u2212\u2013]$|\s[-\u2212\u2013]$|^[-\u2212\u2013]$|\u2212$", before) else "") + m[0])
    return out, left


def plain(s):
    """Letters and digits only, without accents, so that line ends, hyphens, ligatures and tone marks make no difference."""
    s = unicodedata.normalize("NFKD", unicodedata.normalize("NFKC", s).lower())
    return "".join(c for c in s if c.isalnum())


def marks(text):
    """The decimal marks a text shows by numbers that can be read in one way only, such as 12.5 or 0,85; both when it shows none or both."""
    text = PLACES.sub(" ", re.sub(r"\[[\d,;\s\u2013-]+\]", " ", text))              # [12,13] and "section 3.2" are no decimals
    seen = {m[1] for m in re.finditer(r"(?<![\d.,])(?:0|\d+)([.,])(?:\d{1,2}|\d{4,})(?![\d.,]*\d)", text)} | {"." for _ in re.finditer(r"\d,\d{3}\.\d", text)} | {"," for _ in re.finditer(r"\d\.\d{3},\d", text)}
    return seen or {".", ","}


def values(s, decimal=(".", ",")):
    """The ways a number can be read: 1,234 is 1234 or 1.234, unless the text shows which mark it uses, and 12.5 is never 125."""
    s = s.lstrip("-")
    if re.fullmatch(r"\d{1,3}([.,])\d{3}(\1\d{3})*", s):
        point = "," if "," in s else "."
        whole, broken = s.replace(point, ""), s.replace(",", ".")
        return {whole, broken} if len(decimal) == 2 else {broken.rstrip("0").rstrip(".") if point in decimal else whole}      # both: 12,500 is 12500 or 12.500, not 12.5
    ways = [s.replace(",", "")] if re.fullmatch(r"\d{1,3}(,\d{3})+(\.\d+)?|\d+(\.\d+)?", s) else []
    ways += [s.replace(".", "").replace(",", ".")] if re.fullmatch(r"\d{1,3}(\.\d{3})+(,\d+)?|\d+,\d+", s) else []
    return {w.rstrip("0").rstrip(".") if re.fullmatch(r"\d+\.\d+", w) else w for w in ways or [s]}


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
            try:
                import pymupdf
            except ImportError:
                print(f"NOTHING WAS LOOKED AT: PyMuPDF is not here, so {self.name} cannot be read. `uv run` instead of python3 fetches it, or: pip install pymupdf", file=sys.stderr)
                raise SystemExit(2)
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
            if path.lower().endswith((".csv", ".tsv")):      # 88,35 are two cells and no 88.35
                first = self.pages[0].partition("\n")[0]
                rows = csv.reader(self.pages[0].splitlines(), delimiter=max("\t;,", key=first.count))
                self.pages = ["\n".join(" | ".join(row) for row in rows)]
        decimal = marks(unicodedata.normalize("NFKC", "\n".join(self.pages)))
        self.numbers = [{v for n in re.findall(r"\d+(?:[.,]\d+)*", unicodedata.normalize("NFKC", p)) for v in values(n, decimal)} for p in self.pages]
        self.letters, self.edges = [plain(p) for p in self.pages], [edges(p) for p in self.pages]

    def shown(self, i):
        return i + 1 + (self.offset or 0)

    def cited(self, n):
        """The pages of the file that p. n can mean."""
        return {i for i in (n - 1, n - 1 - (self.offset or 0)) if 0 <= i < len(self.pages)}

    def with_number(self, n, decimal=(".", ",")):
        if n.endswith("%"):                                   # "3 %": the digit alone stands almost anywhere
            return {i for i, page in enumerate(self.pages) if re.search(rf"(?<![\d.,]){n[0]}(?:[.,]0+)?\s?(?:%|per ?cent)", unicodedata.normalize("NFKC", page))}
        return {i for i, page in enumerate(self.numbers) if values(n, decimal) & page}

    def with_minus(self, n):
        n = re.escape(n.lstrip("-"))
        return any(re.search(rf"(?:\u2212|(?<!\d)(?<!\d\s)[-\u2013])\s?{n}(?![.,]?\d)", page) for page in self.pages)      # 20-35 holds no -35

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
    """The "no" or "not" that stands right before the quotation in every place where it occurs."""
    before = []
    for s in sources:
        for page, (first, _) in zip(s.letters, s.edges):
            if (at := page.find(plain(q))) >= 0:
                word = page[max((a for a in first if a < at), default=0):at]
                before.append(word if DENIED.fullmatch(word) else "")
    return before[0] if before and all(before) else ""


def verdict(item, find, sources, pages, rounded=()):
    hits = {s: find(s) for s in sources}
    if not any(hits.values()):
        if any(find(s, False) for s in sources):
            return "ONLY INSIDE a longer word or number"
        return "NOWHERE" + ("; " + ", ".join(sorted(rounded)[:3]) + " would round to it" if rounded else "")
    paged = [s for s in sources if len(s.pages) > 1]
    if pages and paged and not any(hits[s] & s.cited(n) for s in paged for n in pages):
        on = [str(n) for n in sorted({s.shown(i) for s in paged for i in hits[s]})]
        also = [s.name for s in sources if s not in paged and hits[s]]
        return f"NOT ON p. {pages[0]}, but " + " and ".join(["on " + ", ".join(on[:6]) + " ..." * (len(on) > 6)] * bool(on) + ["in " + ", ".join(also)] * bool(also))
    if item.startswith("-") and not any(s.with_minus(item) for s in sources):
        return "ONLY WITHOUT the minus. Does the source say that it fell?"
    return ""


def main(args):
    if len(args) < 2:
        raise SystemExit(__doc__)
    sources = [Source(a) for a in args[1:]]
    empty = [s.name for s in sources if not any(s.letters)]
    if empty:
        print("no text, so nothing can be found in it (a scan needs OCR first):", *empty)
        return 2
    for s in sources:
        if bare := [i for i, page in enumerate(s.letters) if not page]:
            print(f"{s.name}: no text on {len(bare)} of {len(s.pages)} pages ({', '.join(str(s.shown(i)) for i in bare[:6])}{' ...' * (len(bare) > 6)}); what stands there cannot be found")
    longer = {v for s in sources for page in s.numbers for v in page if re.fullmatch(r"\d+\.\d+", v)}
    looked = look = without = left = unpaged = 0
    draft = unicodedata.normalize("NFC", Path(args[0]).read_text(encoding="utf-8"))
    decimal = marks(draft)
    if not draft.strip():
        print(f"{args[0]} holds no text, so nothing was looked up")
        return 2
    for i, line in blocks(draft):
        for text, pages in pieces(line):
            quotes = [m[1] for m in quoted(text)]
            bare = text
            for m in reversed(quoted(text)):
                bare = bare[:m.start()] + " " + bare[m.end():]
            rest = PLACES.sub(lambda m: " " * len(m[0]), re.sub(r"^\s*(?:[-*]\s+)?(?:#+\s*[\d.]*|\d+[.)])\s", " ", bare))
            numbers, out = numbers_in(rest)
            left += out - len(re.findall(r"(?<![\w.,/-])(\d)\s?%", rest))
            numbers += [f"{n} %" for n in re.findall(r"(?<![\w.,/-])(\d)\s?%", rest)]
            for item in [*quotes, *numbers]:
                quote = item in quotes
                near = {x for x in longer for v in values(item, decimal) if len(x) > len(v) and v.replace(".", "").isdigit() and abs(float(x) - float(v)) <= 0.5 * 10 ** -len(v.partition(".")[2]) + 1e-9} if not quote else ()
                said = verdict(item, (lambda s, whole=True: s.with_quote(item, whole)) if quote else (lambda s, whole=True: s.with_number(item, decimal) if whole else set()), sources, pages, near)
                if quote and not said and denied(item, sources):
                    said = f'CUT after "{denied(item, sources)}"'
                looked += 1
                without += not pages
                unpaged += bool(pages) and not said and all(len(s.pages) == 1 for s in sources if (s.with_quote(item) if quote else s.with_number(item, decimal)))
                if said:
                    look += 1
                    print(f"line {i}: {repr(item[:70]) if quote else item}  {said}   | {' '.join(rest.split())[:70]}")
    print(f"{looked} numbers and quotations looked up, {look} to look at; {without} had no page named, so finding those shows little" + (f"; {left} left out (years, single digits, dates, parts of names)" if left else ""))
    if unpaged:
        print(f"{unpaged} stand in a source without pages, so the page that the text names was not looked at")
    print("What is not listed stands there as characters. Whether it means the same quantity, unit, group or year there, only reading shows.")
    return int(look > 0)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
