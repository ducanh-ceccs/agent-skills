#!/usr/bin/env python3
"""Make the tables of a DOCX readable after pandoc or any other writer:
  1. borders on every cell edge, thin grey;
  2. column widths that follow the text: short and numeric columns stay on one line, long text gets the rest;
  3. a table only as wide as its content needs, and never wider than the text area of the page;
  4. widths written out (tblW, gridCol, tcW) so that Google Docs keeps them, layout 'autofit' so that Word can adjust.
The first row is treated as the header: bold, light grey, repeated on each page. Tables wider than the page get 9.5 pt text.

    python3 docx_tables_fit.py IN.docx [OUT.docx]     (without OUT the file is changed in place)

Needs python-docx.
"""
import re
import sys
from pathlib import Path

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt

CHAR_DXA = 125          # average width of one character at 11 pt body text (twentieths of a point); measured on pandoc output
PAD_DXA = 260           # left + right cell margins and border
MIN_CHARS = 4           # no column narrower than this
LONG_CAP = 70           # a cell longer than this is "long text": its natural width counts as LONG_CAP characters
BORDER = {"val": "single", "sz": "4", "space": "0", "color": "8C8C8C"}
HEADER_FILL = "EDEDED"


def _el(tag, **attrs):
    e = OxmlElement(tag)
    for k, v in attrs.items():
        e.set(qn(f"w:{k}"), str(v))
    return e


# Order of the child elements in the file format. Word may refuse a file in which they stand in another order.
ORDER = {
    "tblPr": ["tblStyle", "tblpPr", "tblOverlap", "bidiVisual", "tblStyleRowBandSize", "tblStyleColBandSize", "tblW", "jc",
              "tblCellSpacing", "tblInd", "tblBorders", "shd", "tblLayout", "tblCellMar", "tblLook", "tblCaption",
              "tblDescription"],
    "tcPr": ["cnfStyle", "tcW", "gridSpan", "hMerge", "vMerge", "tcBorders", "shd", "noWrap", "tcMar", "textDirection",
             "tcFitText", "vAlign", "hideMark"],
}


def _name(e):
    return e.tag.rsplit("}", 1)[-1]


def _replace(parent, tag, new):
    """Put `new` in place of an existing element of that name, at the position the format asks for."""
    old = parent.find(qn(tag))
    if old is not None:
        parent.remove(old)
    order = ORDER[_name(parent)]
    rank = order.index(_name(new))
    for i, child in enumerate(parent):
        if _name(child) in order and order.index(_name(child)) > rank:
            parent.insert(i, new)
            return new
    parent.append(new)
    return new


def _sort(parent):
    """Bring elements written by another program into that order too (pandoc puts some of them last)."""
    order = ORDER[_name(parent)]
    parent[:] = sorted(parent, key=lambda e: order.index(_name(e)) if _name(e) in order else len(order))


def text_width_dxa(doc):
    """Text width of the first section. Pandoc writes no page size: then every section is set to A4 with 2 cm margins."""
    from docx.shared import Cm
    for s in doc.sections:
        if s.page_width is None or s.left_margin is None or s.right_margin is None:
            s.page_width, s.page_height = Cm(21.0), Cm(29.7)
            s.left_margin = s.right_margin = Cm(2.0)
            s.top_margin = s.bottom_margin = Cm(2.0)
    s = doc.sections[0]
    return int((s.page_width - s.left_margin - s.right_margin) / 635)      # EMU -> dxa


def cell_text(cell):
    return " ".join(p.text for p in cell.paragraphs).strip()


def _measure(table):
    """Per column: natural length (chars, long cells capped), hard minimum (longest word), soft minimum (whole short cell)."""
    ncol = len(table.columns)
    natural, hard, soft = [MIN_CHARS] * ncol, [MIN_CHARS] * ncol, [MIN_CHARS] * ncol
    for row in table.rows:
        seen = set()
        for j, cell in enumerate(row.cells[:ncol]):
            if id(cell._tc) in seen:                                    # merged cells repeat
                continue
            seen.add(id(cell._tc))
            t = cell_text(cell)
            longest = max(len(w) for w in (re.split(r"\s+", t) if t else [""]))
            natural[j] = max(natural[j], min(len(t), LONG_CAP))
            hard[j] = max(hard[j], min(longest, 25))                    # never split a word
            short = len(t) if len(t) <= 14 else 0                       # short labels ("Room 3", "12.5 → 2.7") stay on one line
            soft[j] = max(soft[j], min(max(longest, short), 25))
    return natural, hard, soft


def _fill(mins, nat, total):
    """Widths proportional to each column's text (nat x s), never below mins; s by bisection; sum = total."""
    lo, hi = 0.0, 1.0
    for _ in range(60):
        s = (lo + hi) / 2
        if sum(max(m, n * s) for m, n in zip(mins, nat)) > total:
            hi = s
        else:
            lo = s
    w = [max(m, n * lo) for m, n in zip(mins, nat)]
    k = total / sum(w)
    return [int(x * k) for x in w]


def column_widths(table, total, char=CHAR_DXA):
    natural, hard, soft = _measure(table)
    dx = lambda v: [n * char + PAD_DXA for n in v]
    nat = dx(natural)
    if sum(nat) <= total:                                               # everything fits on one line: content width only
        return [round(x) for x in nat]                                  # the format allows whole numbers only
    for mins in (dx(soft), dx(hard)):                                   # keep short cells whole if possible, else only words
        if sum(mins) < total:
            return _fill(mins, nat, total)
    m = dx(hard)
    return [int(total * x / sum(m)) for x in m]                         # even single words do not fit: share by word length


def fit_table(table, total):
    natural, _, _ = _measure(table)
    wide = sum(n * CHAR_DXA + PAD_DXA for n in natural) > total
    if wide:                                                            # wider than the page: table text 9.5 pt
        for row in table.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    for r in p.runs:
                        r.font.size = Pt(9.5)
    widths = column_widths(table, total, CHAR_DXA * 9.5 / 11 if wide else CHAR_DXA)
    tbl = table._tbl
    pr = tbl.tblPr
    _sort(pr)
    _replace(pr, "w:tblW", _el("w:tblW", w=sum(widths), type="dxa"))
    _replace(pr, "w:tblLayout", _el("w:tblLayout", type="autofit"))
    borders = _el("w:tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        borders.append(_el(f"w:{side}", **BORDER))
    _replace(pr, "w:tblBorders", borders)
    mar = _el("w:tblCellMar")
    for side, v in (("top", 40), ("left", 90), ("bottom", 40), ("right", 90)):
        mar.append(_el(f"w:{side}", w=v, type="dxa"))
    _replace(pr, "w:tblCellMar", mar)
    grid = tbl.tblGrid
    for gc, w in zip(grid.findall(qn("w:gridCol")), widths):
        gc.set(qn("w:w"), str(w))
    for i, row in enumerate(table.rows):
        for j, tc in enumerate(row._tr.findall(qn("w:tc"))):
            tcpr = tc.get_or_add_tcPr()
            span = tcpr.find(qn("w:gridSpan"))
            n = int(span.get(qn("w:val"))) if span is not None else 1
            _replace(tcpr, "w:tcW", _el("w:tcW", w=sum(widths[j:j + n]), type="dxa"))
            if i == 0:
                _replace(tcpr, "w:shd", _el("w:shd", val="clear", color="auto", fill=HEADER_FILL))
        if i == 0:
            trpr = row._tr.get_or_add_trPr()
            if trpr.find(qn("w:tblHeader")) is None:
                trpr.append(_el("w:tblHeader", val="true"))
            for cell in row.cells:
                for p in cell.paragraphs:
                    for r in p.runs:
                        r.bold = True
    return widths


def main(src, dst=None):
    doc = Document(src)
    total = text_width_dxa(doc)
    for t in doc.tables:
        fit_table(t, total)
    doc.save(dst or src)
    print(f"{len(doc.tables)} tables fitted (text width {total} dxa) -> {dst or src}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
