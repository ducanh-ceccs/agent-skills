#!/usr/bin/env python3
r"""Make a picture of the PDF page on which a passage stands, with the passage marked.

    pdf_show.py paper.pdf "the difference disappears when both groups get the extra hour" -o shots/
    pdf_show.py paper.pdf "first passage" "second passage" -o shots/ --crop
    pdf_show.py paper.pdf "12.4" --page 7 -o table2.png
    pdf_show.py scan.pdf --page 5 -o shots/          # the page as it is, nothing marked

For putting the original in front of someone who has to judge what a source says. Give the passage as a
sentence copied or typed from the paper. Line breaks, words broken at a line end, ligatures, kinds of
quotes and dashes, and capital letters do not matter. A passage that runs into the next column or onto the
next page is followed there, and a page break gives one picture for each page. When something small stands in
the middle of it (a raised reference number, a footnote, a page header), the parts around it are marked and
the text in between is printed, so that you can see what was passed over.

What is printed, for each picture: the page of the file, the number printed on the page where that differs,
the passage with the words before and after it, and two lines of Markdown (the quotation with its page, and
the picture) to paste into a note.

A passage that occurs more than once is marked on the page of another passage of the same call when there is one,
else at the first place that is not a list of contents, and the other pages are named; choose with --page. Several passages on one page go into one picture. -o takes a folder, or a name ending in .png. An
existing file is not overwritten unless --force is given. The PDF is only read.

Needs either poppler (the programs pdftotext and pdftoppm) or the Python library PyMuPDF. Poppler is used
when both are there. Nothing else is needed: the marking and the PNG are made here.

Ends with status 0 when every passage was found and drawn, 1 when a passage was not found (the others are
still drawn), 2 when the file or the programs cannot be used.

What it cannot tell you: whether the passage supports the sentence you cite it for. It marks the words you
gave, so open the picture, read what stands around the mark, and check that the mark sits on the words. A
page without a text layer cannot be searched; with --page alone it is drawn without a mark.
"""
from __future__ import annotations

import argparse
import html
import re
import shutil
import struct
import subprocess
import sys
import unicodedata
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pdf_find  # the same treatment of ligatures, quotes, dashes and Vietnamese tone marks  # noqa: E402

YELLOW = (255, 232, 92)
SAME_PAGE_GAP, PAGE_BREAK_GAP = 80, 700  # letters that may stand between two parts of a passage


def stop(message: str) -> None:
    print(message, file=sys.stderr)
    sys.exit(2)


# ---- reading words with their places, and drawing a page ----

def engine(wanted: str) -> str:
    poppler = shutil.which("pdftotext") and shutil.which("pdftoppm")
    if wanted == "poppler" or (wanted == "auto" and poppler):
        if not poppler:
            stop("the programs pdftotext and pdftoppm (poppler) are not on the path")
        return "poppler"
    if pdf_find.pymupdf() is None:
        stop("pdf_show.py needs the programs pdftotext and pdftoppm, or the Python library PyMuPDF, and found neither. "
             "The programs are in the package poppler-utils on Debian and Ubuntu and poppler on Homebrew; the library "
             "installs with: python3 -m pip install pymupdf. Until then give the quotation with its page in words, "
             "and say that no picture was made.")
    return "pymupdf"


def words_poppler(path: str) -> list[list[tuple]]:
    r = subprocess.run(["pdftotext", "-bbox", "-enc", "UTF-8", path, "-"], capture_output=True)
    if r.returncode:
        stop(f"{path}: pdftotext could not read it ({r.stderr.decode('utf-8', 'replace').strip()[:200] or 'no message'})")
    pdf_find.faults(path, r.stderr)
    pages = []
    for part in r.stdout.decode("utf-8", "replace").split("<page ")[1:]:
        pages.append([(float(a), float(b), float(c), float(d), html.unescape(t)) for a, b, c, d, t in re.findall(
            r'<word xMin="([-\d.]+)" yMin="([-\d.]+)" xMax="([-\d.]+)" yMax="([-\d.]+)">(.*?)</word>', part, re.S)])
    return pages


def words_pymupdf(path: str) -> list[list[tuple]]:
    fitz = pdf_find.pymupdf()
    try:
        with fitz.open(path) as doc:
            out = []
            for page in doc:
                turned = page.rotation_matrix
                out.append([(*tuple(fitz.Rect(w[:4]) * turned), w[4]) for w in page.get_text("words")])
            return out
    except Exception as e:
        stop(f"{path}: PyMuPDF could not read it ({str(e)[:200]})")
    return []


def draw(path: str, page: int, dpi: int, how: str) -> tuple[int, int, bytearray]:
    """The page as red, green and blue bytes."""
    if how == "pymupdf":
        with pdf_find.pymupdf().open(path) as doc:
            pix = doc[page - 1].get_pixmap(dpi=dpi, alpha=False)
            return pix.width, pix.height, bytearray(pix.samples)
    r = subprocess.run(["pdftoppm", "-r", str(dpi), "-f", str(page), "-l", str(page), path], capture_output=True)
    m = re.match(rb"P6\s+(\d+)\s+(\d+)\s+255\s", r.stdout)
    if r.returncode or not m:
        stop(f"{path}: pdftoppm could not draw page {page} ({r.stderr.decode('utf-8', 'replace').strip()[:200] or 'no message'})")
    return int(m.group(1)), int(m.group(2)), bytearray(r.stdout[m.end():])


def png(width: int, height: int, rgb: bytes) -> bytes:
    chunk = lambda kind, data: struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    rows = b"".join(b"\0" + rgb[y * width * 3:(y + 1) * width * 3] for y in range(height))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(rows, 9)) + chunk(b"IEND", b""))


# ---- finding the passage among the words ----

def letters(word: str) -> str:
    """The letters and digits of a word in one spelling. What only typesetting changes is left out; a point, comma
    or dash between two digits stays, so that 3.5 is not 35 and 3-5 is not 35, and so does a minus before a digit."""
    return "".join(c for c, _ in letters_and_cuts(word))


def letters_and_cuts(word: str) -> list[tuple[str, bool]]:
    """Each letter that is kept, and whether a sign that was left out (as in wind-only) stands before it."""
    t = unicodedata.normalize("NFC", pdf_find.INVISIBLE.sub("", word)).translate(pdf_find.CHARS)
    t = pdf_find.TONE_RX.sub(lambda m: pdf_find.TONE[m.group()], t).lower()
    keep, cut = [], False
    for i, c in enumerate(t):
        before, after = t[i - 1] if i else "", t[i + 1] if i + 1 < len(t) else ""
        if c.isalnum() or c == "%" or (c in ".,-:/" and before.isdigit() and after.isdigit()) or \
                (c == "-" and after.isdigit() and not before.isalnum()):
            keep.append((c, cut))
            cut = False
        else:
            cut = True
    return keep


class Stream:
    """All words of the file as one run of letters, and for each letter the page and word it belongs to."""

    def __init__(self, pages: list[list[tuple]]):
        self.pages, self.owner = pages, []
        self.starts, self.cuts = set(), set()  # where a word begins, and where a sign inside a word was left out
        text = []
        for p, words in enumerate(pages):
            for w, word in enumerate(words):
                kept = letters_and_cuts(word[4])
                if kept:
                    self.starts.add(len(text))
                self.cuts.update(len(text) + k for k, (_, cut) in enumerate(kept) if cut)
                text += [c for c, _ in kept]
                self.owner += [(p, w)] * len(kept)
        self.text = "".join(text)

    def edge(self, i: int, j: int) -> bool:
        """True when the run from i to j is made of whole words, or begins or ends at a sign inside one. A raised number
        glued to the last word (risk23) is no obstacle when the run is long enough to be a phrase."""
        ends = j == len(self.text) or j in self.starts or j in self.cuts or \
            (j - i >= 10 and self.text[j].isdigit() and self.text[j - 1].isalpha())
        return (i in self.starts or i in self.cuts) and ends

    def find(self, passage: str) -> list[list[tuple[int, int]]]:
        """Places of the passage, each a list of pieces (start, end). One piece when nothing stands in between."""
        words = [t for t in map(letters, passage.split()) if t]
        whole = "".join(words)
        if not whole:
            return []
        out, at = [], self.text.find(whole)
        while at >= 0:
            if self.edge(at, at + len(whole)):
                out.append([(at, at + len(whole))])
            at = self.text.find(whole, at + 1)
        if out or len(words) < 5:
            return out
        head, dead = "".join(words[:2]), set()
        at = self.text.find(head)
        while at >= 0:
            if at in self.starts or at in self.cuts:
                pieces = self.follow(words, 0, at, 5, dead)
                if pieces:
                    out.append(pieces)
            at = self.text.find(head, at + 1)
        return out

    def follow(self, words: list[str], i: int, at: int, left: int, dead: set) -> list[tuple[int, int]] | None:
        """Go on from word i at this place as far as the text agrees, step over a short gap, and go on again. `dead` holds
        the starts that led nowhere, since text that repeats itself leads back to them again and again."""
        if (i, at, left) in dead:
            return None
        dead.add((i, at, left))
        j, end = i, at
        while j < len(words) and self.text.startswith(words[j], end):
            end += len(words[j])
            j += 1
        if j == i:
            return None
        if j == len(words):
            return [(at, end)]
        if left == 0:
            return None
        page = self.owner[end - 1][0]
        nxt = "".join(words[j:j + 2])
        k = self.text.find(nxt, end)
        while 0 <= k and k - end <= (PAGE_BREAK_GAP if self.owner[k][0] == page + 1 else SAME_PAGE_GAP):
            if self.owner[k][0] > page + 1:
                break
            rest = self.follow(words, j, k, left - 1, dead)
            if rest:
                return [(at, end)] + rest
            k = self.text.find(nxt, k + 1)
        return None

    def longest(self, passage: str) -> str:
        """For a passage that was not found: the longest run of its words that is there, with its page."""
        words = [t for t in passage.split() if letters(t)][:60]
        best = (0, 0, 0)
        for i in range(len(words)):
            j, at = i, -1
            while j < len(words):
                k = self.text.find("".join(map(letters, words[i:j + 1])))
                if k < 0:
                    break
                j, at = j + 1, k
            if j - i > best[1] - best[0]:
                best = (i, j, at)
        i, j, at = best
        if j - i < max(3, len(words) // 4):
            return ""
        return f'the longest part that is there is "{" ".join(words[i:j])}", on page {self.owner[at][0] + 1}'

    def in_contents(self, last: int) -> bool:
        page, w = self.owner[last]
        return any("...." in x[4] or x[4] in ("..", "...") for x in self.pages[page][w:w + 4])

    def words_of(self, i: int, j: int) -> list[tuple[int, int]]:
        return list(dict.fromkeys(self.owner[i:j]))

    def around(self, page: int, first: int, last: int, n: int = 14) -> tuple[str, str]:
        words = self.pages[page]
        return " ".join(w[4] for w in words[max(0, first - n):first]), " ".join(w[4] for w in words[last + 1:last + 1 + n])


def line_boxes(words: list[tuple]) -> list[list[float]]:
    """One box for each line: neighbours of the same height are joined."""
    out: list[list[float]] = []
    for x0, y0, x1, y1, _ in words:
        if out:
            b = out[-1]
            if min(b[3], y1) - max(b[1], y0) > 0.5 * min(b[3] - b[1], y1 - y0) and -2 <= x0 - b[2] < 3 * (y1 - y0):
                b[:] = [min(b[0], x0), min(b[1], y0), max(b[2], x1), max(b[3], y1)]
                continue
        out.append([x0, y0, x1, y1])
    return out


def mark(width: int, height: int, rgb: bytearray, box: list[float], scale: float) -> None:
    x0, x1 = max(0, int(box[0] * scale) - 2), min(width, int(box[2] * scale) + 3)
    y0, y1 = max(0, int(box[1] * scale) - 1), min(height, int(box[3] * scale) + 2)
    tables = [bytes(min(v, v * c // 255) for v in range(256)) for c in YELLOW]
    for y in range(y0, y1):
        a, b = (y * width + x0) * 3, (y * width + x1) * 3
        for c in range(3):
            rgb[a + c:b:3] = rgb[a + c:b:3].translate(tables[c])


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pdf", metavar="PAPER.pdf")
    ap.add_argument("passage", nargs="*", help="the words to mark, as they stand in the paper; several are allowed")
    ap.add_argument("-o", "--out", required=True, metavar="PLACE", help="a folder, or a file name ending in .png")
    ap.add_argument("--page", type=int, metavar="N", help="look only on this page of the file (counted from 1); without a passage, draw it as it is")
    ap.add_argument("--crop", action="store_true", help="keep only the part of the page around the marks, in full width")
    ap.add_argument("--dpi", type=int, default=130, metavar="N", help="points of the picture for each inch of the page (default 130)")
    ap.add_argument("--force", action="store_true", help="overwrite pictures that exist")
    ap.add_argument("--engine", choices=("auto", "poppler", "pymupdf"), default="auto", help="what reads and draws the PDF")
    a = ap.parse_args()

    try:
        with open(a.pdf, "rb") as f:
            if b"%PDF-" not in f.read(1024):
                stop(f"{a.pdf}: not a PDF file")
    except OSError as e:
        stop(f"{a.pdf}: cannot be read ({e.strerror or e})")
    if not a.passage and not a.page:
        stop("give a passage to mark, or --page N for a page as it is")
    if not 40 <= a.dpi <= 600:
        stop("--dpi takes 40 to 600")
    how = engine(a.engine)
    pages = words_poppler(a.pdf) if how == "poppler" else words_pymupdf(a.pdf)
    if a.page and not 1 <= a.page <= len(pages):
        stop(f"there is no page {a.page}, the file has {len(pages)} pages")
    printed = pdf_find.printed_numbers(a.pdf, [" ".join(w[4] for w in words) for words in pages])
    label = lambda p: f" (printed {printed[p]})" if printed and printed[p] and printed[p] != str(p + 1) else ""
    cite = lambda p: printed[p] if printed and printed[p] else str(p + 1)

    searched = pages if not a.page else [w if i == a.page - 1 else [] for i, w in enumerate(pages)]
    if a.passage and not any(searched):
        stop(f"{a.pdf}: no text layer on {'page ' + str(a.page) if a.page else 'any page'}, so nothing can be looked for. "
             "This is a scan: run OCR first, or draw the page without a mark with --page N and no passage.")
    stream = Stream(searched)

    marks: dict[int, set[int]] = {}   # page -> words to mark
    says: dict[int, list[str]] = {}   # page -> what is printed about it
    quotes: dict[int, list[str]] = {}
    lost = 0
    found_at = {passage: stream.find(passage) for passage in a.passage}
    sure = {stream.owner[q[0][0][0]][0] for q in found_at.values() if len(q) == 1}  # pages of passages that stand once
    for passage in a.passage:
        places = found_at[passage]
        short = passage if len(passage) <= 90 else passage[:60] + " ... " + passage[-25:]
        if not places:
            lost += 1
            near = stream.longest(passage)
            print(f'Not found: "{short}"' + (f"; {near}." if near else ".") + " The wording may differ, or the words are part of a "
                  "picture or a table whose text runs in another order. Try pdf_find.py with a few words of it.", file=sys.stderr)
            continue
        # Of several places take one beside another passage that was asked for. A caption also stands in the list of
        # figures; a place followed by a row of dots is that list, and comes last.
        places.sort(key=lambda q: (stream.owner[q[0][0]][0] not in sure, stream.in_contents(q[-1][1] - 1)))
        pieces = places[0]
        found = [w for i, j in pieces for w in stream.words_of(i, j)]
        on = sorted({p for p, _ in found})
        others = sorted({stream.owner[q[0][0]][0] for q in places[1:]})
        for p in on:
            here = sorted(w for q, w in found if q == p)
            marks.setdefault(p, set()).update(here)
            before, after = stream.around(p, here[0], here[-1])
            text = " ".join(pages[p][w][4] for w in here)
            says.setdefault(p, []).append(f"  ...{before} >>{text}<< {after}...")
        quotes.setdefault(on[0], []).append(" ".join(passage.split()))
        for (_, end), (start, _) in zip(pieces, pieces[1:]):
            gap = stream.words_of(end, start)
            between = stream.text[end:start] if len(gap) == 1 else " ".join(pages[p][w][4] for p, w in gap)
            says[on[0]].append(f"  passed over in the middle, so read it on the page: [{between if len(between) < 160 else between[:80] + ' ... ' + between[-60:]}]")
        if others or len(places) > 1:
            says[on[0]].append(f"  {len(places)} places have these words; one is marked"
                               + (f", others are on page {', '.join(str(p + 1) for p in others[:12])}. Choose with --page." if others
                                  else ", the others are on the same page. Give a longer passage to choose."))
    if not a.passage:
        marks[a.page - 1] = set()

    out = Path(a.out)
    single = out.suffix.lower() == ".png"
    names = {p: (out if len(marks) == 1 else out.with_name(f"{out.stem}_p{p + 1}.png")) if single
             else out / f"{Path(a.pdf).stem}_p{p + 1}.png" for p in sorted(marks)}
    taken = [str(n) for n in names.values() if n.exists() and not a.force]
    if taken:
        stop(f"{', '.join(taken)} exists; give another name or --force")
    for p, name in names.items():
        width, height, rgb = draw(a.pdf, p + 1, a.dpi, how)
        boxes = line_boxes([pages[p][w] for w in sorted(marks[p])])
        for box in boxes:
            mark(width, height, rgb, box, a.dpi / 72)
        if a.crop and boxes:
            room = 0.9 * a.dpi
            y0 = max(0, int(min(b[1] for b in boxes) * a.dpi / 72 - room))
            y1 = min(height, int(max(b[3] for b in boxes) * a.dpi / 72 + room))
            rgb, height = rgb[y0 * width * 3:y1 * width * 3], y1 - y0
        name.parent.mkdir(parents=True, exist_ok=True)
        name.write_bytes(png(width, height, bytes(rgb)))
        print(f"{a.pdf}, page {p + 1} of {len(pages)}{label(p)}: {name} ({width} x {height})")
        print("\n".join(says.get(p, ["  the page as it is, nothing marked"])))
        for q in quotes.get(p, []):
            print(f'> "{q}" ({Path(a.pdf).stem}, p. {cite(p)})')
        print(f"![{Path(a.pdf).stem}, page {cite(p)}]({f'<{name}>' if re.search(r'[ ()]', str(name)) else name})\n")
    if marks and a.passage:
        print("Open the picture before you use it: the mark shows where the words stand, not that they say what they are cited for.")
    return 1 if lost else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")     # a pipe on Windows is not, and would stop at the first letter it lacks
    sys.exit(main())
