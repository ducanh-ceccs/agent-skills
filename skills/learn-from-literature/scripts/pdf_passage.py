#!/usr/bin/env python3
# /// script
# dependencies = ["pymupdf==2.3"]
# ///
"""Find a passage in a PDF, say on which page it stands, and draw that page with the passage marked.

    uv run pdf_passage.py paper.pdf "the difference disappears when both groups"      the page, and the words around it
    uv run pdf_passage.py paper.pdf "first passage" "second passage" --png shots/     and a picture of each page, marked
    python3 pdf_passage.py ...                                                        when PyMuPDF is installed

Line ends, hyphens, columns, ligatures, quotes, capitals, accents and what stands between two pages make no difference.
It compares letters, digits, minus and < >. No hit is no proof of absence: a scan has no text, and a formula or table can come out in another order.
Status 0 when every passage stands there in one piece, 1 when one was not found or has something in its middle, begins or ends inside a word, or has other signs, 2 when nothing was looked at.
"""
import re
import sys
import unicodedata
from pathlib import Path

try:
    import pymupdf
except ImportError:
    print("NOTHING WAS LOOKED AT: PyMuPDF is not here. `uv run` instead of python3 fetches it, or: pip install pymupdf", file=sys.stderr)
    raise SystemExit(2)


def plain(s):
    """Letters and digits only; a point or comma stays between two digits, so that 1.5 and 1,5 are not 15, but 1,500 is 1500."""
    s = unicodedata.normalize("NFKD", unicodedata.normalize("NFKC", s).lower())
    s = re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", s)
    return re.sub(r"(?<!\d)[.,]|[.,](?!\d)|[^\w.,]|_", "", "".join(c for c in s if not unicodedata.combining(c)))


def signs(s):
    """What `plain` drops and what can turn a statement round: minus, smaller, larger."""
    return re.findall(r"[<>\u2264\u2265\u00b1]|(?<![\w.,)])-(?=\d)", re.sub("[\u2212\u2013]", "-", s))


def load(pdf):
    """The document, its letters in one string, and for each letter its page and the word it belongs to."""
    doc, text, at = pymupdf.open(pdf), [], []
    for page in doc:
        for w in page.get_text("words"):
            p = plain(w[4])
            text.append(p)
            at += [(page.number, w)] * len(p)
    return doc, "".join(text), at


def find(text, at, phrase):
    """Where the passage stands in the letters, as (from, to), in one or two parts: a page number, footnote or running head can stand in the middle."""
    q = plain(phrase)
    hits = [m.start() for m in re.finditer(f"(?={re.escape(q)})", text)] if q else []
    if hits:
        i = next((i for i in hits if not torn(text, at, i, i + len(q))), hits[0])      # rather "effective" than the end of "ineffective"
        return [(i, i + len(q))]
    for cut in range(len(q) - 8, 7, -1):
        a = text.find(q[:cut])
        while a >= 0:
            b = text.find(q[cut:], a + cut, a + cut + 1500)
            if b >= 0:
                return [(a, a + cut), (b, b + len(q) - cut)]
            a = text.find(q[:cut], a + 1)
    return []


def torn(text, at, i, j):
    """Words of which the passage holds only a part. A footnote number that hangs on the last word does not count."""
    out = [at[i][1][4]] if i and at[i - 1] == at[i] else []
    return out + ([at[j][1][4]] if j < len(at) and at[j - 1] == at[j] and not (text[j].isdigit() and text[j - 1].isalpha()) else [])


def main(args):
    folder = args.pop(args.index("--png") + 1) if "--png" in args else None
    args = [a for a in args if a != "--png"]
    if len(args) < 2:
        raise SystemExit(__doc__)
    doc, text, at = load(args[0])
    empty = [p.number + 1 for p in doc if not p.get_text().strip()]
    if empty:
        print("no text, needs OCR first: pages", *empty)
    missing = 0
    for phrase in args[1:]:
        spans = find(text, at, phrase)
        parts = [at[i:j] for i, j in spans]
        pages = sorted({p for part in parts for p, _ in part})
        printed = [doc[p].get_label() for p in pages]
        between = ""
        if len(parts) == 2:                                  # what the phrase leaves out: a footnote, or a "not", also inside a word ("cannot")
            between = " ".join(w[4] for _, w in dict.fromkeys(at[spans[0][1]:spans[1][0]]))
        part_of = torn(text, at, spans[0][0], spans[-1][1]) if spans else []
        there = []
        if parts:
            all_words = [(p, w) for p in range(pages[0], pages[-1] + 1) for w in doc[p].get_text("words")]
            there = signs(" ".join(w[4] for _, w in all_words[all_words.index(parts[0][0]):all_words.index(parts[-1][-1]) + 1]))
        other = bool(parts) and not between and there != signs(phrase)
        missing += not pages or bool(between or part_of or other)
        print(f'"{phrase[:70]}"', "-> page", ", ".join(str(p + 1) for p in pages) + (f" (printed {', '.join(printed)})" if any(printed) else "") if pages else "NOT FOUND",
              f'NOT IN ONE PIECE, between its parts stands: "{between[:200]}"' if between else "",
              f"BEGINS OR ENDS INSIDE A WORD: {', '.join(part_of)}" if part_of else "", f"OTHER SIGNS in the paper: {' '.join(there) or 'none'}" if other else "")
        if parts:
            words = [w for w in doc[pages[0]].get_text("words")]
            k = words.index(parts[0][0][1])
            print("    ..." + " ".join(w[4] for w in words[max(0, k - 12):k + len(phrase.split()) + 12]) + "...")
        for p in pages if folder else ():
            for box in {w[:4] for part in parts for n, w in part if n == p}:
                doc[p].add_highlight_annot(pymupdf.Rect(box))
    for p in doc if folder else ():
        if p.first_annot and any(a.type[1] == "Highlight" for a in p.annots()):
            Path(folder).mkdir(parents=True, exist_ok=True)
            out = Path(folder) / f"{Path(args[0]).stem}_p{p.number + 1}.png"
            p.get_pixmap(dpi=130).save(out)
            print("picture:", out)
    return int(missing > 0)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
