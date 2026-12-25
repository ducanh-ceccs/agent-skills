#!/usr/bin/env python3
"""Does a paper agree with itself? List the places to look at, with line numbers.

    consistency.py paper.docx
    consistency.py main.tex si.tex table2.csv
    consistency.py paper.md --names "study area|study region|sampled area" --only counts,names
    consistency.py bao_cao.md --decimal-comma

Reads Markdown, LaTeX (with \\input files), plain text, .docx (tracked deletions left out) and tables in
.csv or .tsv. The first file is the paper. Further files (a supplement, the tables) are read with it: a
number may stand there, and a figure or table numbered with S is looked for there.

  counts         the same thing counted twice with different results: "15 models" here, "17 models" there,
                 also in words or with a hyphen ("seven layers", "seven-layer"). Counts more than half as
                 large again as the other are put in one line, since they are mostly of different things
  headline       a number in the abstract or the conclusion that the rest of the paper does not have, with the
                 nearest one that carries the same unit; "may be the same thing" when the words around the two
                 are alike. A number that is a rounding of another counts as found
  digits         one value with different numbers of digits in text and captions: 139 kg here, 139.1 kg there
  abbreviations  used and never written out, used before it is written out, written out more than once or
                 in different words, or written out and never used (equations are not read). The abstract is
                 looked at by itself, since it is read alone
  names          one word in two spellings: Vietnam and Viet Nam, modelling and modeling, data set and
                 dataset. With --names, how often and where each of the names you give is used. Give the
                 names you suspect of meaning one thing: no script can find those by itself
  figures        a figure or table without a mention, a mention without a figure or table, mentions in the
                 wrong order, a number left out in the row of figures, tables or headings
  leftovers      "??", "Fig. XX", "___", [CITE], TODO
  repeats        the same twelve words or more in two places

Status 0 when there is nothing to look at, 1 when there is, 2 when a file cannot be read or has no text.
Only the standard library is needed. A place is given as file:line, where the line is the first one of the
paragraph, caption or table row; in a .docx it is the number of the paragraph.

What it cannot tell you. It compares characters and shapes, not meaning. Two counts may be counts of two
things, and both may be right. Two numbers that agree may both be wrong. A term that is no abbreviation and
is used before it is explained is not found, nor are two unlike names for one thing, unless you give them.
Counts and spellings are looked for in English; in a text that is mostly Vietnamese the two words after the
number are taken as the thing counted. In LaTeX, macros of your own are not expanded, and a paper that
manages its abbreviations with a package gets no check of them. An empty list is no proof that the paper
agrees with itself. Read abstract, tables, captions and conclusion side by side once in any case.
"""
from __future__ import annotations

import argparse
import csv
import io
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
import zipfile
import zlib
from collections import defaultdict
from decimal import ROUND_HALF_EVEN, ROUND_HALF_UP, Decimal
from pathlib import Path
from typing import NamedTuple

csv.field_size_limit(1 << 30)
CHECKS = ["counts", "headline", "digits", "abbreviations", "names", "figures", "leftovers", "repeats"]
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


class Piece(NamedTuple):
    file: str
    line: int
    kind: str     # heading, text, caption, cells
    part: str     # abstract, conclusion, references, body
    text: str


# ------------------------------------------------------------------------------------------- reading

HEADS = [("abstract", re.compile(r"abstract|summary|highlights|tóm tắt", re.I)),
         ("conclusion", re.compile(r"conclu\w*|kết luận", re.I)),
         ("references", re.compile(r"references|bibliography|literature cited|tài liệu tham khảo", re.I))]
NUMBERING = re.compile(r"^\s*(?:\d+(?:\.\d+)*[.)]?|[IVXL]+\.|[A-Z]\.)\s+")
CAPTION = re.compile(r"^\W{0,4}(Fig(?:ure)?\.?|Tab(?:le)?\.?|Hình|Bảng)\s*((?:S|A|B)?\d+|[IVXL]+)?\s*(?:[.:|)\u2013\u2014-]|\*\*|$)", re.I)


def part_of(title: str, level: int, state: list) -> str:
    """Which part of the paper a heading opens. `state` holds the part and the level it was opened at."""
    name = NUMBERING.sub("", title).strip(" *#:.")
    for part, rx in HEADS:
        if rx.match(name) and len(name.split()) <= 5:
            state[:] = [part, level]
            return part
    if level <= state[1]:
        state[:] = ["body", level]
    return state[0]


def read_markdown(path: Path, text: str) -> list[Piece]:
    out, state, fence = [], ["body", 99], ""
    lines = re.sub(r"(?s)<!--.*?-->", lambda m: re.sub(r"[^\n]", " ", m.group()), text).split("\n")
    n = 0
    if lines and lines[0].strip() == "---" and "---" in [x.strip() for x in lines[1:60]]:
        n = 1 + [x.strip() for x in lines[1:60]].index("---") + 1
    para, start = [], 0

    def close():
        if para:
            t = " ".join(para)
            out.append(Piece(path.name, start, "caption" if CAPTION.match(t) else "text", state[0], t))
            para.clear()

    for i in range(n, len(lines)):
        line = lines[i]
        mark = re.match(r"\s*(`{3,}(?!.*`)|~{3,})", line)
        if fence:                                   # closed by the same sign, at least as often, and nothing else on the line
            if mark and mark[1].startswith(fence) and not line.strip().strip(fence[0]):
                fence = ""
            continue
        if mark:
            fence = mark[1]
            close()
            continue
        head = re.match(r"\s{0,3}(#{1,6})\s+(.*?)\s*#*$", line)
        clean = re.sub(r"!?\[([^\]]*)\]\((?!#)[^)]*\)", r"\1", re.sub(r"`[^`]*`", " ", line))
        clean = re.sub(r"\*\*|(?<!\w)[*_](?=[^\W_])|(?<=[^\W_])[*_](?!\w)|</?[a-z][^>]*>", "", clean)
        if head:
            close()
            t = re.sub(r"\*\*|`", "", head.group(2))
            out.append(Piece(path.name, i + 1, "heading", part_of(t, len(head.group(1)), state), t))
        elif line.lstrip().startswith("|"):
            close()
            if not re.fullmatch(r"[\s|:-]+", line):
                out.append(Piece(path.name, i + 1, "cells", state[0], clean.strip().strip("|")))
        elif not line.strip():
            close()
        else:
            bold = re.fullmatch(r"\s*\*\*([^*]{3,60})\*\*[.:]?\s*", line)  # a bold line on its own is a heading
            if bold and part_of(bold.group(1), 6, state) != "body":
                close()
                out.append(Piece(path.name, i + 1, "heading", state[0], bold.group(1)))
                continue
            if re.match(r"\s*([-*+]|\d+[.)])\s", line):
                close()
            if not para:
                start = i + 1
            para.append(clean.strip())
    close()
    return out


def plain_tex(s: str) -> str:
    """LaTeX prose without its commands, so that the words and numbers remain."""
    s = re.sub(r"\\(?:SI|qty)\s*(?:\[[^\]]*\])?\{([^{}]*)\}\{([^{}]*)\}", lambda m: m[1] + " " + m[2].replace("\\", ""), s)
    s = re.sub(r"\\(?:cite\w*|label|ref|eqref|autoref|[cC]ref|pageref|url|href|includegraphics|vspace|hspace|bibliography\w*)\*?(?:\[[^\]]*\])*\{[^{}]*\}", " ", s)
    s = re.sub(r"\\[,;:! ]|~", " ", s).replace("\\%", "%").replace("\\&", "&").replace("\\_", "_").replace("\\$", "$")
    s = re.sub(r"\^\{?\\circ\}?", "\u00b0", s)
    s = re.sub(r"\\(?:times|cdot)\b", "\u00d7", s)
    for _ in range(4):
        s = re.sub(r"\\[A-Za-z]+\*?(?:\[[^\]]*\])?\{([^{}]*)\}", r"\1", s)
    s = re.sub(r"\\[A-Za-z]+\*?|[{}$]", " ", s)
    return re.sub(r"\s+([.,;:)])", r"\1", re.sub(r"[ \t]+", " ", s.replace("---", "\u2014").replace("--", "\u2013")))


def braces(s: str, i: int) -> int:
    """The position after the group that opens at s[i]."""
    depth = 0
    for k in range(i, len(s)):
        depth += (s[k] == "{" and s[k - 1] != "\\") - (s[k] == "}" and s[k - 1] != "\\")
        if depth == 0:
            return k + 1
    return len(s)


def read_tex(path: Path, text: str, tex: dict, top: bool = True) -> list[Piece]:
    text = re.sub(r"(?m)((?<!\\)(?:\\\\)*)%.*$", r"\1", text)
    text = re.sub(r"\\(input|include|subfile)[ \t]+([^\s{}\\]+)", r"\\\1{\2}", text)
    tex["open"].append(path.resolve())
    if top and "\\begin{document}" in text:
        head, text = text.split("\\begin{document}", 1)
        tex["managed"] |= bool(re.search(r"\\usepackage(\[[^\]]*\])?\{[^}]*(acro|glossaries|acronym)", head))
        text = "\n" * head.count("\n") + text
    out, state = [], tex["state"]
    spans = []  # (start, end, kind, content)
    for m in re.finditer(r"\\(section|subsection|subsubsection|chapter|paragraph|title|caption|abstract|input|include|subfile)\*?\s*(?:\[[^\]]*\])?(?=\{)", text):
        e = braces(text, m.end())
        spans.append((m.start(), e, m.group(1), text[m.end() + 1:e - 1]))
    for m in re.finditer(r"(?s)\\begin\{(tabular[xy*]?|longtable|equation\*?|align\*?|displaymath|verbatim|lstlisting|thebibliography|IEEEbiography(?:nophoto)?)\}(.*?)\\end\{\1\}", text):
        spans.append((m.start(), m.end(), "cells" if m.group(1).startswith(("tab", "long")) else "skip", m.group(2)))
    for m in re.finditer(r"\\(begin|end)\{(abstract|IEEEkeywords|keywords|document)\}", text):
        spans.append((m.start(), m.end(), f"{m.group(1)}:{m.group(2)}", ""))
    line = lambda p: text.count("\n", 0, p) + 1
    for m in re.finditer(r"\\label\{([^}]*)\}", text):
        tex["labels"].setdefault(m.group(1), (path.name, line(m.start())))
    for m in re.finditer(r"\\(?:eq|auto|c|C|name|page|sub)?ref\*?\{([^}]*)\}", text):
        for key in m.group(1).split(","):
            tex["refs"].setdefault(key.strip(), (path.name, line(m.start())))
    for m in re.finditer(r"(?s)\\begin\{(figure|table)\*?\}(.*?)\\end\{\1\*?\}", text):
        tex["floats"].append((m.group(1), path.name, line(m.start()), re.findall(r"\\label\{([^}]*)\}", m.group(2))))
    levels = {"chapter": 0, "section": 1, "subsection": 2, "subsubsection": 3, "paragraph": 4}

    def prose(a: int, b: int) -> None:
        pos = a
        for block in re.split(r"(\n\s*\n)", text[a:b]):
            t = plain_tex(block)
            if re.search(r"\w", t):
                lead = len(block) - len(block.lstrip())
                out.append(Piece(path.name, line(pos + lead), "text", state[0], " ".join(t.split())))
            pos += len(block)

    at = 0
    for a, b, kind, content in sorted(spans, key=lambda s: (s[0], -s[1])):
        if a < at:
            continue
        prose(at, a)
        at = b
        if kind in ("input", "include", "subfile"):       # LaTeX looks from the folder of the main file
            there = [folder / (content.strip() + end) for folder in (tex["open"][0].parent, path.parent) for end in (".tex", "")]
            sub = next((f for f in there if f.is_file() and f.resolve() not in tex["open"]), None)
            if sub:
                out += read_tex(sub, sub.read_text(encoding="utf-8", errors="replace"), tex, False)
            else:
                print(f"note: {path.name}:{line(a)} asks for {content}, which was not found or is being read already, and is left out")
        elif kind in levels:
            t = plain_tex(content).strip()
            out.append(Piece(path.name, line(a), "heading", part_of(t, levels[kind], state), t))
        elif kind == "begin:abstract" or kind == "abstract":
            state[:] = ["abstract", 0]
            if kind == "abstract":
                out.append(Piece(path.name, line(a), "text", "abstract", " ".join(plain_tex(content).split())))
                state[:] = ["body", 99]
        elif kind == "end:abstract":
            state[:] = ["body", 99]
        elif kind == "caption":
            out.append(Piece(path.name, line(a), "caption", "body", " ".join(plain_tex(content).split())))
        elif kind == "cells":
            pos = a
            for row in re.split(r"(\\\\)", content):
                t = " | ".join(" ".join(plain_tex(c).split()) for c in re.split(r"(?<!\\)&", re.sub(r"\\[hc]line(\{[^}]*\})?|\\\w+rule", "", row)))
                if re.search(r"\w", t):
                    out.append(Piece(path.name, line(min(pos + 20, len(text))), "cells", "body", t))
                pos += len(row)
    prose(at, len(text))
    tex["open"].pop()
    return out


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
                return "it is an old .doc file or is protected by a password; save it as .docx without a password"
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


def read_docx(path: Path) -> list[Piece]:
    with unzip(path) as z:
        root = ET.fromstring(z.read("word/document.xml"))
        names = {}
        if "word/styles.xml" in z.namelist():
            for s in ET.fromstring(z.read("word/styles.xml")).iter(W + "style"):
                name = s.find(W + "name")
                names[s.get(W + "styleId")] = (name.get(W + "val") if name is not None else "").lower()
    in_table = {p for t in root.iter(W + "tbl") for p in t.iter(W + "p")}
    out, state = [], ["body", 99]
    for n, p in enumerate(paragraphs(root), 1):
        t = " ".join(text_of(p).split())
        if not t:
            continue
        st = p.find(f"{W}pPr/{W}pStyle")
        style = names.get(st.get(W + "val"), st.get(W + "val").lower()) if st is not None else ""
        level = re.search(r"heading\s*(\d)", style)
        if p in in_table:
            out.append(Piece(path.name, n, "cells", state[0], t))
        elif level:
            out.append(Piece(path.name, n, "heading", part_of(t, int(level.group(1)), state), t))
        elif len(t.split()) <= 5 and part_of(t, 1, probe := list(state)) != state[0] and probe[0] != "body":
            state[:] = probe  # "Abstract" typed as an ordinary line
            out.append(Piece(path.name, n, "heading", state[0], t))
        else:
            out.append(Piece(path.name, n, "caption" if CAPTION.match(t) or "caption" in style else "text", state[0], t))
    return out


def read(path: Path, tex: dict) -> list[Piece]:
    end = path.suffix.lower()
    if end == ".docx":
        out = read_docx(path)
    else:
        text = path.read_text(encoding="utf-8-sig")
        if end in (".csv", ".tsv"):
            rows, out, n = csv.reader(io.StringIO(text, newline=""), delimiter="\t" if end == ".tsv" else max(",;", key=text.split("\n", 1)[0].count)), [], 1
            for r in rows:
                if any(r):
                    out.append(Piece(path.name, n, "cells", "body", " | ".join(r)))
                n = rows.line_num + 1
        elif end == ".tex":
            out = read_tex(path, text, tex)
        else:
            out = read_markdown(path, text)
    return [p._replace(text=unicodedata.normalize("NFC", p.text)) for p in out]


# ------------------------------------------------------------------------------------------- numbers

WORD_NUMBERS = {w: n for n, w in enumerate("two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen "
                                           "sixteen seventeen eighteen nineteen twenty".split(), 2)}
NUM = re.compile(r"(?<![\w.,/])[-\u2212]?\d+(?:[.,\u00a0\u202f\u2009]\d+)*(?![\w/]|[.,]\d)|(?<![\w.,/])\d+(?:[.,]\d+)*(?=(?:%|[A-Za-z\u00b0\u00b5\u03bc]))")
UNIT = re.compile(r"[\s-]?(%|\u00b0\s?[CFNSEW]?|(?:US\$|USD|EUR|[A-Za-z\u00b5\u03bc]{1,4})(?:[\u00b2\u00b3]|\^?[23](?!\d))?(?:\s?/\s?[A-Za-z]{1,5}[\u00b2\u00b3]?)*)(?![A-Za-z])")
NOT_UNITS = set("of to in on at and or for the a an is are was by per as with than that from were had has have not no but so if we it its be can may more less this both each only"
                " s t th st nd rd vs i ii iii iv v vi x c e d b và là của các có cho khi thì ở".split())


class Number(NamedTuple):
    value: Decimal
    digits: int      # decimals shown
    unit: str
    start: int
    end: int
    raw: str


def numbers(text: str, comma: bool) -> list[Number]:
    out = []
    for m in NUM.finditer(text):
        raw = m.group()
        body = re.sub(r"[\u00a0\u202f\u2009]", "", raw.replace("\u2212", "-"))
        if body.startswith("-") and m.start() and (text[m.start() - 1].isalnum() or text[m.start() - 1] in "%)"):
            body, raw = body[1:], raw[1:]  # the second half of a range
        a, b = (",", ".") if comma else (".", ",")  # decimal mark, group mark
        if re.fullmatch(r"-?\d{1,3}(?:%s\d{3})+(?:%s\d+)?" % (re.escape(b), re.escape(a)), body):
            body = body.replace(b, "").replace(a, ".")
        elif body.count(a) == 1 and b not in body:
            body = body.replace(a, ".")
        elif body.count(b) == 1 and a not in body:  # 3,5 has one reading only
            body = body.replace(b, ".")
        elif a in body or b in body:
            continue  # a version, a date or a list
        u = UNIT.match(text, m.end())
        unit = re.sub(r"\s", "", u.group(1)) if u and u.group(1).lower() not in NOT_UNITS else ""
        out.append(Number(Decimal(body), len(body.partition(".")[2]), unit, m.end() - len(raw), m.end(), raw + (" " + unit if unit else "")))
    return out


def rounds_to(long: Number, short: Number) -> bool:
    q = Decimal(1).scaleb(-short.digits)
    if long.digits >= short.digits and short.value in (long.value.quantize(q, ROUND_HALF_UP), long.value.quantize(q, ROUND_HALF_EVEN)):
        return True
    zeros = len(str(abs(int(short.value)))) - len(str(abs(int(short.value))).rstrip("0")) if short.digits == 0 and short.value else 0
    return bool(zeros) and long.value.quantize(Decimal(1).scaleb(zeros), ROUND_HALF_UP) == short.value  # 1,240 written as 1,200


def company(text: str, a: int, b: int) -> set:
    """The words that stand near a place and say something, to tell whether two numbers are about one thing."""
    return {w.lower()[:7] for w in re.findall(r"[^\W\d_]{4,}|[A-Z]{2,}", text[max(0, a - 70):a] + " " + text[b:b + 60])} - EMPTY


EMPTY = {w[:7] for w in """with from that this than then them they were been have has had into over under about above below between across which while
    when where only also more most less least each both same other such these those their there respectively compared versus than against after before
    được không trong những theo cùng khoảng""".split()}


def around(text: str, a: int, b: int, width: int = 45) -> str:
    left, right = max(0, a - width), min(len(text), b + width)
    return ("..." if left else "") + text[left:a] + ">>" + text[a:b] + "<<" + text[b:right] + ("..." if right < len(text) else "")


# ------------------------------------------------------------------------------------------- checks

TIME_AND_UNITS = set("""years year months weeks days hours minutes seconds times percent points metres meters kilometres kilometers miles
    degrees decimals digits steps orders decades centuries tonnes tons litres liters dollars euros pages figures tables sections
    equations references columns rows others cases-per as is was has this its plus versus less thus across minus various previous
    year month week day hour minute second metre meter kilometre kilometer mile degree litre liter dollar euro point tonne fold dimensional
    năm tháng ngày giờ phút giây tuần lần trang dòng triệu tỷ tỉ nghìn phần trăm điểm độ mét""".split())
NOUN = re.compile(r"\s+([A-Za-z][\w'\u2019-]*)(?:\s+([A-Za-z][\w'\u2019-]*))?(?:\s+([A-Za-z][\w'\u2019-]*))?")
VI_NOUN = re.compile(r"\s+([^\W\d_]+)\s+([^\W\d_]+)")
STOP = set("the of in on at and or for to by with from were are was that which had have than who whose we it both all each per".split())
VI_STOP = set("""và là của có không chỉ được đã sẽ thì nên với hay hoặc theo trên dưới cho tới đến so khi mà cũng còn đều bị do từ trong ngoài này đó nâng
    gần ở như vì nếu tại cả thêm giảm tăng để rồi lại vẫn khác hơn bằng qua giữa mới nay cần phải""".split())
ONLY_SOME = re.compile(r"(?:fig(?:ure|s|ures)?\.?|tables?|sections?|eqs?\.?|no\.|hình|bảng|mục|[-\u2013/\u00d7]|at least|up to|over|than|about|first|last|top|other|remaining|"
                       r"another|only|these|those|further|additional|more|next|any|every|which)\s*$")


def singular(w: str) -> str:
    w = w.lower()
    return w[:-3] + "y" if w.endswith("ies") else w[:-2] if w.endswith(("sses", "xes", "ches", "shes")) else w[:-1] if w.endswith("s") and not w.endswith("ss") else w


def counts(pieces: list[Piece], a, vietnamese: bool):
    seen: dict = defaultdict(lambda: defaultdict(list))

    def note(words: list[str], value, p, start, end):
        seen[" ".join([w.lower() for w in words[:-1]] + [singular(words[-1])])][value].append((p, start, end))

    for p in pieces:
        if p.part in ("references", "front") or p.kind == "cells" and p.text.count("|") > 1:
            continue
        hits = [(n.value, n.start, n.end) for n in numbers(p.text, a.decimal_comma) if not n.digits and 1 < n.value < 100000 and not 1900 <= n.value <= 2100]
        hits += [(Decimal(WORD_NUMBERS[m.group().lower()]), m.start(), m.end()) for m in re.finditer(r"\b[A-Za-z]+\b", p.text) if m.group().lower() in WORD_NUMBERS]
        for m in re.finditer(r"\b(\d{1,5}|[A-Za-z]+)-([a-z]{4,})\b", p.text):  # seven-layer, 28-case
            v = WORD_NUMBERS.get(m.group(1).lower()) or (int(m.group(1)) if m.group(1).isdigit() else 0)
            if 1 < v < 1900 and singular(m.group(2)) not in TIME_AND_UNITS:
                note([m.group(2)], Decimal(v), p, m.start(), m.end())
        for value, start, end in hits:
            if ONLY_SOME.search(p.text[max(0, start - 14):start].lower()):
                continue  # "the top three models" does not count all of them
            if vietnamese:
                m = VI_NOUN.match(p.text, end)
                words = [m.group(1).lower(), m.group(2).lower()] if m else []
                if words and not set(words) & (TIME_AND_UNITS | VI_STOP) and not UNIT.fullmatch(" " + words[0]):
                    seen[" ".join(words)][value].append((p, start, m.end()))
                continue
            m = NOUN.match(p.text, end)
            words = []
            for w in (m.groups() if m else ()):
                if not w or w.lower() in STOP or w.lower() in TIME_AND_UNITS:
                    break
                words.append(w)
                if w.endswith("s") and not w.endswith("ss") and len(w) > 3:
                    note(words, value, p, start, end + len(" ".join(words)) + 1)
                    break
    # "14 pools" may count the same as "15 public pools": a bare noun is held against its longer forms too.
    for head in [k for k in seen if " " not in k and not vietnamese]:
        longer = [k for k in seen if k.endswith(" " + head)]
        if len(longer) == 1 and set(seen[head]) != set(seen[longer[0]]):
            for value, places in seen.pop(longer[0]).items():
                seen[head][value] += places
    far = []
    # A count that drifted is usually close to the old one. Counts far apart are mostly counts of different things.
    for phrase, by_value in sorted(seen.items(), key=lambda g: (-g[0].count(" "), g[0])):
        vals = sorted(by_value)
        close = [v for v in vals if any(v != o and max(v, o) <= Decimal("1.5") * min(v, o) for o in vals)]
        if len(vals) < 2:
            continue
        if not close:
            far.append(f"{phrase} {'/'.join(str(v) for v in vals[:6])}")
            continue
        order = sorted(close, key=lambda v: -len(by_value[v]))
        lines = [f"{phrase}: " + ", ".join(f"{v} ({len(by_value[v])} time{'s' if len(by_value[v]) > 1 else ''})" for v in order)]
        for v in order[:5]:
            p, s, e = by_value[v][0]
            lines.append(f"    {p.file}:{p.line}: {around(p.text, s, e)}")
        yield lines
    if far:
        yield ["counts farther apart, more likely of different things: " + "; ".join(far[:25]) + ("; ..." if len(far) > 25 else "")]


def headline(pieces, a, _):
    paper, other = [], []  # numbers in the paper and its tables, and those in a supplement
    for p in pieces:
        if p.part in ("abstract", "conclusion", "references", "front") or p.kind == "heading":
            continue
        own = a.owner[p.file] == a.first or p.file.endswith((".csv", ".tsv"))
        (paper if own else other).extend((n, p) for n in numbers(p.text, a.decimal_comma))
        for m in re.finditer(r"\b[A-Za-z]+\b", p.text):
            if m.group().lower() in WORD_NUMBERS:
                paper.append((Number(Decimal(WORD_NUMBERS[m.group().lower()]), 0, "", m.start(), m.end(), m.group()), p))

    def stands(n: Number, among: list) -> bool:
        share = n._replace(value=n.value / 100, digits=n.digits + 2) if n.unit == "%" else None
        return any(abs(x.value) == abs(n.value) or rounds_to(x._replace(value=abs(x.value)), n._replace(value=abs(n.value))) or
                   (share and x.digits and rounds_to(x, share)) for x, _ in among)

    done = set()
    for p in pieces:
        if p.part not in ("abstract", "conclusion") or p.kind == "heading" or not paper:
            continue
        for n in numbers(p.text, a.decimal_comma):
            if (n.value < 10 and not n.digits and not n.unit) or (p.part, n.raw) in done or stands(n, paper):
                continue
            done.add((p.part, n.raw))
            where = f"only in {', '.join(sorted({q.file for x, q in other if stands(n, [(x, q)])}))} beside it" if stands(n, other) else "nowhere else"
            lines = [f"{n.raw} stands in the {p.part} and {where}", f"    {p.file}:{p.line}: {around(p.text, n.start, n.end)}"]
            mine = company(p.text, n.start, n.end)
            near = [(-len(mine & company(q.text, x.start, x.end)), abs(x.value - n.value), x, q) for x, q in paper if x.unit == n.unit and not x.raw.isalpha() and n.value and abs(x.value - n.value) <= abs(n.value) / 4]
            shared, _, x, q = min(near, key=lambda t: t[:2]) if near else (0, 0, None, None)
            if x and (n.unit or shared <= -2):
                lines.append(f"    {'may be the same thing' if shared <= -2 else 'nearest with that unit'}: {x.raw}, {q.file}:{q.line}: {around(q.text, x.start, x.end, 35)}")
            yield lines


def digits(pieces, a, _):
    prose = [(n, p) for p in pieces if p.kind in ("text", "caption") and p.part not in ("references", "front") for n in numbers(p.text, a.decimal_comma) if n.unit and n.value]
    groups = defaultdict(list)
    for n, p in prose:
        groups[(n.unit, n.value, n.digits)].append((n, p))
    keys = sorted(groups, key=lambda k: (k[0], abs(k[1]), k[2]))
    taken = set()
    for i, k in enumerate(keys):
        short = groups[k][0][0]
        if i in taken or len(re.sub(r"\D", "", str(k[1])).strip("0")) < 2:
            continue
        near = lambda o: any(company(p.text, n.start, n.end) & company(q.text, m.start, m.end) for n, p in groups[k][:8] for m, q in groups[o][:8])
        family = [j for j, o in enumerate(keys) if j != i and o[0] == k[0] and o[2] > k[2] and abs(o[1] - k[1]) <= Decimal("0.5").scaleb(-k[2]) and rounds_to(groups[o][0][0], short) and near(o)]
        if len(family) in (1, 2):  # with more than two, the short number is a coarse one and no twin
            taken.update(family)
            lines = [", ".join(f"{groups[x][0][0].raw} ({len(groups[x])} time{'s' if len(groups[x]) > 1 else ''})" for x in [k] + [keys[j] for j in family])]
            for x in [k] + [keys[j] for j in family]:
                n, p = groups[x][0]
                lines.append(f"    {p.file}:{p.line}: {around(p.text, n.start, n.end)}")
            yield lines


KNOWN = set("""USA UK EU UN US DNA RNA PDF DOI URL ISO IEEE ISBN GPS HIV AIDS NASA NATO UNESCO WHO USD EUR VND GBP CO CH PM AM BC AD GMT UTC ID OK TV
    PC CD CPU GPU RAM HTML XML JSON CSV API SQL SI MW GW TW KW KWH MWH GWH TWH HZ KHZ MHZ GHZ KM CM MM HA INDEX TERMS KEYWORDS TBD TODO XX XXX CITE FIG TABLE FIGURE NOTE AND NOT
    II III IV VI VII VIII IX XI XII XIII XIV XV XVI XVII XVIII XIX XX TP QĐ NĐ TT""".split())
ABBR = re.compile(r"(?<![\w@/.\\-])([A-Z\u0110][A-Z0-9\u0110&]{1,7})s?(?![\w/\\]|-\d)")


def expansion(words: list[str], abbr: str) -> str | None:
    """The words at the end of `words` that the abbreviation is made of, or None."""
    letters = [c.lower() for c in abbr if c.isalpha()]
    split = lambda w: [x for x in re.split(r"[-\u2010\u2011]", w) if x]
    for loose in (False, True):  # first letters in order; then letters in order, as in ANOVA for analysis of variance
        for size in range(1, min(len(words), len(letters) + 4) + 1):
            tail = words[-size:]
            parts = [x.lower() for w in tail for x in split(w)]
            if len(parts) < 2 or parts[0][0] != letters[0]:
                continue
            it = iter("".join(parts) if loose else [x[0] for x in parts])
            if all(c in it for c in letters) and (not loose or sum(x not in STOP for x in parts) <= len(letters)):
                return " ".join(tail)
    return None


def abbreviations(pieces, a, vietnamese):
    if a.tex["managed"]:
        yield ["not checked: the paper manages its abbreviations with a LaTeX package"]
        return
    known = KNOWN | set(a.known.split(",") if a.known else [])
    word = r"[^\W\d_][\w'\u2019-]*"
    where = lambda t: f"    {t[0].file}:{t[0].line}: {around(t[0].text, t[1], t[2])}"
    files = list(dict.fromkeys(a.owner[p.file] for p in pieces if not p.file.endswith((".csv", ".tsv"))))
    order = {id(p): i for i, p in enumerate(pieces)}
    common = defaultdict(int)  # TO and ADD in "ADD A NUMBER TO" are words in capitals and no abbreviations
    for p in pieces:
        for w in re.findall(r"\b[a-z]{2,}\b", p.text):
            common[w] += 1
    for f in files:
        for scope in ("abstract", "body"):
            uses, defs = defaultdict(list), defaultdict(list)
            for p in pieces:
                if a.owner[p.file] != f or p.part in ("references", "front") or (p.part == "abstract") != (scope == "abstract") or p.kind == "heading" or p.text.upper() == p.text and p.kind != "cells":
                    continue
                for m in ABBR.finditer(p.text):
                    x = m.group(1)
                    if x in known or common[x.lower()] > 2 or not re.search(r"[A-Z\u0110].*[A-Z\u0110]", x) or re.fullmatch(r"[IVXLC]+", x):
                        continue
                    opening = p.text.rfind("(", 0, m.start())
                    inside = opening >= 0 and ")" not in p.text[opening:m.start()] and len(p.text[opening + 1:m.start()].split()) <= 3
                    before = re.findall(word, re.split(r"[.;:]\s", p.text[max(0, opening - 120):opening])[-1]) if inside else []
                    long = expansion(before, x) if before else None
                    if not long and before and vietnamese and opening + 1 == m.start():
                        long = " ".join(before[-4:])  # Vietnamese words do not spell an English abbreviation
                    if not long and p.text[m.end():m.end() + 2] == " (":
                        close = p.text.find(")", m.end())
                        after = re.findall(word, p.text[m.end() + 2:close]) if close > 0 else []
                        long = expansion(after, x) if 1 < len(after) <= 9 else None
                    (defs if long else uses)[x].append((p, m.start(), m.end(), long))
            name = f"{f}, abstract" if scope == "abstract" else f
            never = [(sum(u[0].kind != "cells" for u in us), len(us), x, us[0]) for x, us in uses.items() if x not in defs]
            for x, ds in defs.items():
                d = ds[0]
                early = [u for u in uses[x] if u[0].kind == "text" and (order[id(u[0])], u[1]) < (order[id(d[0])], d[1])]
                if early:
                    yield [f"{x} is used before it is written out ({name})", where(early[0]), where(d)]
                prose = [y for y in ds if y[0].kind == "text"]
                if not vietnamese and len({re.sub(r"\W", "", y[3].lower())[:9] for y in ds}) > 1:
                    yield [f"{x} is written out in different words ({name}): " + " / ".join(sorted({y[3] for y in ds}))] + [where(y) for y in ds[:3]]
                elif len(prose) > 1:
                    yield [f"{x} is written out {len(prose)} times ({name})"] + [where(y) for y in prose[:3]]
                if not uses[x] and scope == "body" and len(ds) == 1:
                    yield [f"{x} is written out and then never used ({name})", where(d)]
            if never:
                never.sort(key=lambda t: (-t[0], -t[1]))
                shown = [t for t in never if t[0]][:15]
                rest = [t[2] for t in never if t not in shown]
                yield [f"never written out ({name}). Names and codes are among them: pick out what a reader would not know"] + \
                      [f"    {x} ({n} time{'s' if n > 1 else ''}), first at {u[0].file}:{u[0].line}: {around(u[0].text, u[1], u[2], 30)}" for _, n, x, u in shown] + \
                      ([f"    also, {'fewer times or ' if len(shown) == 15 else ''}only in tables: {', '.join(rest)}"] if rest else [])


FAMILIES = [(re.compile(r"(\w{3,})is(e|es|ed|ing|ation|ations|er|ers)$"), r"\1iz\2"), (re.compile(r"(\w{3,})ys(e|es|ed|ing)$"), r"\1yz\2"),
            (re.compile(r"(\w{2,})our(s|ed|ing|al|able|ful|less|hood|ite)?$"), r"\1or\2"), (re.compile(r"(\w{3,})tre(s|d)?$"), r"\1ter\2"),
            (re.compile(r"(\w{3,}[aeiou])ll(ing|ed|er|ers)$"), r"\1l\2"), (re.compile(r"(\w{3,})ogue(s)?$"), r"\1og\2"),
            (re.compile(r"^gr(e)y(s|ed)?$"), r"gray\2"), (re.compile(r"(\w{3,})ence$"), r"\1ense"), (re.compile(r"^programme(s)?$"), r"program\1"),
            (re.compile(r"^(judg|acknowledg)ement(s)?$"), r"\1ment\2"), (re.compile(r"^towards$"), "toward"), (re.compile(r"^(met|lit|kilomet|centimet)res?$"), r"\1er")]


def names(pieces, a, vietnamese):
    prose = [p for p in pieces if p.part not in ("references", "front") and p.kind != "heading"]
    if a.names:
        for group in a.names:
            lines = [f"names given: {group}"]
            for name in [x.strip() for x in group.split("|") if x.strip()]:
                rx = re.compile(r"(?<!\w)" + re.sub(r"(?:\\ |\s)+", r"[\\s-]+", re.escape(name)) + r"(?:s|es)?(?!\w)", re.I)
                hits = [(p, m) for p in pieces if p.part != "references" for m in rx.finditer(p.text)]
                lines.append(f"    {name}: {len(hits)}" + (", at " + ", ".join(dict.fromkeys(f"{p.file}:{p.line}" for p, _ in hits[:200]))[:160] if hits else ""))
            yield lines
    words, first = defaultdict(int), {}
    pairs, pfirst = defaultdict(int), {}
    for p in prose:
        toks = re.findall(r"[^\W\d_]+(?:-[^\W\d_]+)*|[^\w\s]", p.text)
        for i, t in enumerate(toks):
            if not t[0].isalpha():
                continue
            words[t] += 1
            first.setdefault(t, p)
            if i + 1 < len(toks) and toks[i + 1][0].isalpha() and "-" not in t and "-" not in toks[i + 1]:
                pairs[(t, toks[i + 1])] += 1
                pfirst.setdefault((t, toks[i + 1]), p)
    low = defaultdict(int)
    lfirst = {}
    for w, n in words.items():
        low[w.lower()] += n
        lfirst.setdefault(w.lower(), first[w])
    for w in sorted(low):
        for rx, to in FAMILIES:
            other = rx.sub(to, w)
            if other != w and other in low:
                yield [f"{w} ({low[w]}) and {other} ({low[other]})", f"    {lfirst[w].file}:{lfirst[w].line} and {lfirst[other].file}:{lfirst[other].line}"]
    if vietnamese:
        return
    plow, plfirst = defaultdict(int), {}
    for (x, y), n in pairs.items():
        plow[(x.lower(), y.lower())] += n
        plfirst.setdefault((x.lower(), y.lower()), pfirst[(x, y)])
    for (x, y), n in sorted(plow.items()):
        if len(x) < 2 or len(y) < 3 or x in STOP or y in STOP or x in ("can", "an", "any", "some", "every", "may", "what", "there", "with", "through", "under", "over", "up", "out", "so"):
            continue
        one = x + y
        if low.get(one):
            q, r = plfirst[(x, y)], lfirst[one]
            yield [f"{one} ({low[one]}) and {x} {y} ({n})", f"    {r.file}:{r.line} and {q.file}:{q.line}"]
    for w in sorted(low):
        if w.count("-") == 1 and len(w) > 5 and low.get(w.replace("-", "")):
            j = w.replace("-", "")
            yield [f"{w} ({low[w]}) and {j} ({low[j]})", f"    {lfirst[w].file}:{lfirst[w].line} and {lfirst[j].file}:{lfirst[j].line}"]


def roman(s: str) -> int:
    v = {"I": 1, "V": 5, "X": 10, "L": 50}
    return sum(-v[c] if i + 1 < len(s) and v[s[i + 1]] > v[c] else v[c] for i, c in enumerate(s))


MENTION = re.compile(r"\b(Fig(?:ure)?s?\.?|Tab(?:le)?s?\.?|Hình|Bảng)\s*((?:[SAB]?\d+|[IVXL]+)[a-z]?(?:\([a-z](?:[,\u2013-][a-z])*\))?(?:\s*(?:,|and|&|to|\u2013|-|và|đến)\s*(?:[SAB]?\d+|[IVXL]+\b)[a-z]?)*)", re.I)


def figures(pieces, a, _):
    tex = a.tex
    for kind, f, n, labels in tex["floats"]:
        if not labels:
            yield [f"{f}:{n}: this {kind} has no \\label, so no sentence can point to it"]
        elif not any(l in tex["refs"] for l in labels):
            yield [f"{f}:{n}: no sentence points to this {kind} ({', '.join(labels)})"]
    for key, (f, n) in tex["refs"].items():
        if key and key not in tex["labels"]:
            yield [f"{f}:{n}: \\ref to {key}, which has no \\label in the files read"]
    order = [(tex["refs"].get(l), kind, l, i) for i, (kind, _, _, labels) in enumerate(tex["floats"]) for l in labels[:1] if l in tex["refs"]]
    for kind in ("figure", "table"):
        seq = [(ref, i, l) for ref, k, l, i in order if k == kind and ref[0] == a.first]
        for (r1, i1, l1), (r2, i2, l2) in zip(seq, seq[1:]):
            if r2[1] < r1[1]:
                yield [f"{r2[0]}:{r2[1]}: {l2} is mentioned before {l1}, which comes first in the paper ({r1[0]}:{r1[1]})"]
    if tex["floats"]:
        return
    said, shown = {}, {}
    for p in pieces:
        if p.part == "references" or p.kind == "cells" and p.text.count("|") > 1 and not CAPTION.match(p.text):
            continue
        c = CAPTION.match(p.text) if p.kind in ("caption", "text") else None
        if c:
            kind = "table" if c.group(1).lower()[0] in "tb" else "figure"
            if not c.group(2):
                yield [f"{p.file}:{p.line}: a caption without a number: {p.text[:80]}"]
            else:
                key = (kind, c.group(2).upper() if not re.fullmatch(r"[IVXL]+", c.group(2)) else str(roman(c.group(2))))
                if key in shown:
                    yield [f"{p.file}:{p.line}: a second caption numbered {kind} {key[1]}, the first is at {shown[key].file}:{shown[key].line}"]
                shown.setdefault(key, p)
        for m in MENTION.finditer(p.text, c.end() if c else 0):
            kind = "table" if m.group(1).lower()[0] in "tb" else "figure"
            vals = [x if not re.fullmatch(r"[IVXL]+", x) else str(roman(x)) for x in re.findall(r"[SAB]?\d+|\b(?!X+\b)[IVXL]+\b", m.group(2))]
            if re.search(r"\d\s*(?:\u2013|-|to|đến)\s*[SAB]?\d", m.group(2)) and len(vals) == 2 and vals[0].isdigit() and vals[1].isdigit():
                vals = [str(v) for v in range(int(vals[0]), int(vals[1]) + 1)][:40]
            for v in vals:
                said.setdefault((kind, v.upper()), (p, m.start(), m.end()))
    if not shown:
        return
    has_s = any(k[1].startswith(("S", "A", "B")) for k in shown)
    for key, (p, s, e) in said.items():
        if key not in shown and (key[1].isdigit() or has_s):
            yield [f"{p.file}:{p.line}: {key[0]} {key[1]} is mentioned, and no caption with that number was found: {around(p.text, s, e, 30)}"]
    for key, p in shown.items():
        if key not in said:
            yield [f"{p.file}:{p.line}: no sentence mentions {key[0]} {key[1]}: {p.text[:70]}"]
    for kind in ("figure", "table"):
        have = sorted(int(v) for k, v in shown if k == kind and v.isdigit())
        missing = [str(v) for v in range(1, have[-1]) if v not in have] if have else []
        if missing:
            yield [f"the {kind}s run to {have[-1]}, and there is none numbered {', '.join(missing)}"]
        seq = [int(v) for k, v in said if k == kind and v.isdigit() and (k, v) in shown]
        for x, y in zip(seq, seq[1:]):
            if y < x and y not in seq[:seq.index(x)]:
                p = said[(kind, str(y))][0]
                yield [f"{p.file}:{p.line}: {kind} {y} is mentioned for the first time after {kind} {x}"]
    heads = [(p, m) for p in pieces if p.kind == "heading" and p.file == a.first for m in [re.match(r"\s*(?:([IVXL]+)\.|([A-Z])\.|(\d+(?:\.\d+)*)\.?)\s+\S", p.text)] if m]
    last_roman = last_letter = 0
    last_num: dict = {}
    for p, m in heads:
        letter = m.group(2) or (m.group(1) if m.group(1) and len(m.group(1)) == 1 and last_letter and ord(m.group(1)) - 64 == last_letter + 1 else None)
        if letter:
            v = ord(letter) - 64
            if last_letter and v not in (1, last_letter + 1) or not last_letter and v != 1:
                yield [f"{p.file}:{p.line}: heading {letter} follows {chr(64 + last_letter) if last_letter else 'no other'}: {p.text[:60]}"]
            last_letter = v
        elif m.group(1):
            v = roman(m.group(1))
            if v != last_roman + 1:
                yield [f"{p.file}:{p.line}: heading {m.group(1)} is number {v} and follows number {last_roman}: {p.text[:60]}"]
            last_roman, last_letter = v, 0
        else:
            *up, v = [int(x) for x in m.group(3).split(".")]
            before = last_num.get(tuple(up), 0)
            if v != before + 1 and not (before == 0 and v == 0):
                yield [f"{p.file}:{p.line}: heading {m.group(3)} follows {'.'.join(map(str, up + [before])) if before else 'no heading of that row'}: {p.text[:60]}"]
            last_num[tuple(up)] = v


LEFT = re.compile(r"\?\?+|\[\?\]|(?:Fig(?:ure)?|Table|Section|Sec|Eq|Ref)s?\.?\s*(?:X+\b|_+|\?|\[?\s*\])|_{3,}|\[(?:CITE|REF|citation needed|cần (?:citation|dẫn)|TODO|TBD)[^\]]*\]|\{?CITE\}|\b(?:TODO|TBD|XXX?)\b")


def leftovers(pieces, a, _):
    for p in pieces:
        for m in LEFT.finditer(p.text):
            yield [f"{p.file}:{p.line}: {around(p.text, m.start(), m.end())}"]


def repeats(pieces, a, _):
    size = 12
    seen, toks_of = {}, []
    found = []
    for i, p in enumerate(q for q in pieces if q.part not in ("references", "front") and q.kind in ("text", "caption")):
        toks = [(m.group().lower(), m.start(), m.end()) for m in re.finditer(r"[^\W_]+(?:[.,'\u2019-][^\W_]+)*", p.text)]
        toks_of.append((p, toks))
        k = 0
        while k + size <= len(toks):
            key = " ".join(t[0] for t in toks[k:k + size])
            hit = seen.get(key)
            if hit and (hit[0] != i or k - hit[1] >= size):
                q, other = toks_of[hit[0]]
                n = size
                while k + n < len(toks) and hit[1] + n < len(other) and toks[k + n][0] == other[hit[1] + n][0]:
                    n += 1
                found.append((n, p, q, p.text[toks[k][1]:toks[k + n - 1][2]]))
                k += n
                continue
            seen.setdefault(key, (i, k))
            k += 1
    for n, p, q, t in sorted(found, key=lambda x: -x[0]):
        yield [f"{n} words in {q.file}:{q.line} and {p.file}:{p.line}: {t[:160]}{'...' if len(t) > 160 else ''}"]


TITLES = {"counts": "counts of the same thing that differ", "headline": "numbers in the abstract or conclusion only", "digits": "one value with different numbers of digits",
          "abbreviations": "abbreviations", "names": "names and spellings", "figures": "figures, tables and headings", "leftovers": "marks left behind", "repeats": "the same words twice"}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="*", help="the paper first, then supplement and tables")
    ap.add_argument("--only", help="comma-separated: " + ",".join(CHECKS))
    ap.add_argument("--names", action="extend", nargs="+", default=[], metavar="NAME|NAME", help="names you suspect of meaning one thing; several groups may follow one another")
    ap.add_argument("--known", help="abbreviations every reader knows, comma-separated")
    ap.add_argument("--decimal-comma", action="store_true", help="read 1,5 as one and a half and 1.500 as fifteen hundred")
    ap.add_argument("--limit", type=int, default=12, help="findings shown per check (default 12, 0 for all)")
    a = ap.parse_args()
    a.files += [x for x in a.names if "|" not in x]  # a file name after the last group is a file and no name
    a.names = [x for x in a.names if "|" in x]
    if not a.files:
        ap.error("give the paper to read")
    only = [x.strip() for x in a.only.split(",")] if a.only else CHECKS
    wrong = [x for x in only if x not in CHECKS]
    if wrong:
        ap.error(f"no such check: {', '.join(wrong)}. There are {', '.join(CHECKS)}")
    a.tex = {"labels": {}, "refs": {}, "floats": [], "managed": False, "state": ["body", 99], "open": []}
    pieces: list[Piece] = []
    a.owner, a.first = {}, Path(a.files[0]).name
    for f in a.files:
        a.tex["state"] = ["body", 99]
        try:
            got = read(Path(f), a.tex)
        except UnicodeDecodeError:
            print(f"cannot read {f}: it is not UTF-8 text", file=sys.stderr)
            return 2
        except UNREADABLE as e:
            print(f"cannot read {f}: {why_not(f, e)}", file=sys.stderr)
            return 2
        for p in got:
            a.owner.setdefault(p.file, Path(f).name)
        if not got:
            print(f"{f} has no text that could be read", file=sys.stderr)
            return 2
        pieces += got
    start = next((i for i, p in enumerate(pieces) if p.part == "abstract" and p.file == a.first), 0)
    pieces = [p._replace(part="front") if i < start and p.kind in ("text", "heading") else p for i, p in enumerate(pieces)]  # title, authors, affiliations
    letters = "".join(p.text for p in pieces[:400]).lower()
    vietnamese = sum(c in "ạảấầẩẫậắằẳẵặẹẻẽếềểễệỉịọỏốồổỗộớờởỡợụủứừửữựỳỵỷỹđ" for c in letters) > 0.02 * len(letters)
    kinds = defaultdict(int)
    for p in pieces:
        kinds[p.part if p.part != "body" else p.kind] += 1
    print(f"read: {sum(len(p.text.split()) for p in pieces)} words in {len(a.files)} file(s); abstract {'found' if kinds['abstract'] else 'NOT found'}, "
          f"conclusion {'found' if kinds['conclusion'] else 'NOT found'}, {kinds['caption']} captions, {kinds['cells']} table rows or cells. Places are file:first line of the paragraph{' (paragraph number in .docx)' if any(f.lower().endswith('.docx') for f in a.files) else ''}")
    if "headline" in only and not (kinds["abstract"] or kinds["conclusion"]):
        print("note: without a heading for the abstract or the conclusion, the check of headline numbers has nothing to look at")
    total = 0
    for name in CHECKS:
        if name not in only:
            continue
        found = list(globals()[name](pieces, a, vietnamese))
        total += len(found)
        if found:
            print(f"\n{TITLES[name]} [{name}]: {len(found)}")
            for lines in found[:a.limit or None]:
                print("  " + "\n  ".join(lines))
            if a.limit and len(found) > a.limit:
                print(f"  ... {len(found) - a.limit} more, shown with --limit 0 --only {name}")
    clean = [n for n in only if n in CHECKS]
    print(f"\n{total} place{'s' if total > 1 else ''} to look at. " if total else f"\nnothing found by these checks ({', '.join(clean)}). ", end="")
    print("They compare characters, not meaning: read each place before you change it.")
    return int(total > 0)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")     # a pipe on Windows is not, and would stop at the first letter it lacks
    raise SystemExit(main())
