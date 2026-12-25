#!/usr/bin/env python3
"""After revising a text, list the numbers, citations and negations that are no longer the same.

    kept_facts.py before.md after.md
    kept_facts.py draft_v1.docx draft_v2.docx --ignore-years

Reads Markdown, LaTeX, plain text and .docx. It compares what the two versions contain, wherever it
stands: a number moved to another sentence is not reported, a number that is gone or new is. For each one
it prints the sentence it stood in.

- Numbers: 1,240 and 1240 count as the same, as do 3.50 and 3.5; with --decimal-comma, 3,5 is read as 3.5.
  A percent sign is kept with its number, so 35 and 35 % differ.
- Citations: [@key], \\cite{key}, and author-year forms such as (Okuda 2018) or Okuda et al. (2018).
- Negations: sentences with more words such as "not", "no", "never", "without" than the closest sentence
  of the other version has.

Status 0 when nothing was lost or added, 1 otherwise. Only the standard library is used.

A clean result does not show that the meaning survived: a number can keep its digits and change what it
is said about, and words such as "may" and "all" are not followed. It shows where to look first.
"""
from __future__ import annotations

import argparse
import difflib
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
NUM = re.compile(r"(?<![\w.,])[-\u2212]?\d[\d.,\u202f\u00a0 ]*\d(?:\s?%)?|(?<![\w.,])[-\u2212]?\d(?:\s?%)?")
NEG = re.compile(r"(?i)\b(not|no|never|none|neither|nor|without|cannot|n't|không|chưa|chẳng|chả|đừng)\b|n't\b")
CITE = [re.compile(r"\[[^\]]*?@[^\]]+\]"), re.compile(r"\\cite\w*\*?(?:\[[^\]]*\])*\{([^}]+)\}"),
        re.compile(r"\b([A-Z][\w'’-]+(?: (?:et al\.?|and|&) ?[A-Z]?[\w'’-]*)?),? \(?((?:19|20)\d\d[a-z]?)\)?")]


def read(path: str) -> str:
    if path.lower().endswith(".docx"):
        root = ET.fromstring(zipfile.ZipFile(path).read("word/document.xml"))
        return "\n".join("".join(t.text or "" for t in p.iter(W + "t")) for p in root.iter(W + "p"))
    return open(path, encoding="utf-8", errors="replace").read()


def sentences(text: str) -> list[str]:
    flat = re.sub(r"[ \t]+", " ", text)
    return [s.strip() for s in re.split(r"(?<=[.!?。])\s+(?=[^a-z])|\n\s*\n|\n(?=[#|*\-\d])", flat) if s.strip()]


def canon(tok: str, decimal_comma: bool) -> str:
    t = tok.replace("\u2212", "-").replace("\u202f", "").replace("\u00a0", "").replace(" ", "")
    pct = t.endswith("%")
    t = t.rstrip("%")
    if decimal_comma:
        t = t.replace(".", "").replace(",", ".")
    else:
        t = re.sub(r",(?=\d{3}(\D|$))", "", t).replace(",", ".") if re.fullmatch(r"-?\d{1,3}(,\d{3})+(\.\d+)?", t) else t.replace(",", "")
    try:
        v = float(t)
    except ValueError:
        return tok.strip()
    return (f"{v:.10g}") + (" %" if pct else "")


def numbers(sents: list[str], a) -> tuple[Counter, dict]:
    count, where = Counter(), {}
    for s in sents:
        body = re.sub(r"\[[^\]]*?@[^\]]+\]|\\(?:cite|ref|label)\w*\*?(?:\[[^\]]*\])*\{[^}]*\}", " ", s)
        for m in NUM.finditer(body):
            c = canon(m.group(0), a.decimal_comma)
            if a.ignore_years and re.fullmatch(r"(19|20)\d\d", c):
                continue
            count[c] += 1
            where.setdefault(c, s)
    return count, where


def citations(sents: list[str]) -> tuple[Counter, dict]:
    count, where = Counter(), {}
    for s in sents:
        keys = []
        for block in CITE[0].findall(s):
            keys += re.findall(r"@([\w:.#$%&+?<>~/-]*\w)", block)
        for block in CITE[1].findall(s):
            keys += [k.strip() for k in block.split(",")]
        if not keys:
            keys = [f"{n.strip()} {y}" for n, y in CITE[2].findall(s) if n.split()[0] not in ("In", "Since", "By", "From", "Until", "During", "Figure", "Table", "On", "At")]
        for k in keys:
            count[k] += 1
            where.setdefault(k, s)
    return count, where


def report(label: str, before: Counter, after: Counter, where_b: dict, where_a: dict) -> int:
    lost = sorted(k for k in before if before[k] > after.get(k, 0))
    new = sorted(k for k in after if after[k] > before.get(k, 0))
    for title, ks, cnt_from, cnt_to, where in ((f"{label} no longer there", lost, before, after, where_b), (f"{label} that are new", new, after, before, where_a)):
        if ks:
            print(f"\n{title}: {len(ks)}")
            for k in ks:
                times = f" ({cnt_from[k]} times before, {cnt_to.get(k, 0)} after)" if cnt_to.get(k, 0) else ""
                print(f"  {k}{times}\n      in: {where[k][:200]}")
    return len(lost) + len(new)


def negations(b: list[str], a: list[str]) -> int:
    found = 0
    for label, src, dst in (("negation no longer there", b, a), ("negation that is new", a, b)):
        hits = []
        for s in src:
            n = len(NEG.findall(s))
            if not n:
                continue
            close = difflib.get_close_matches(s, dst, n=1, cutoff=0.5)
            if close and len(NEG.findall(close[0])) < n:
                hits.append((s, close[0]))
        if hits:
            print(f"\n{label}: {len(hits)}")
            for s, c in hits:
                print(f"  this:  {s[:200]}\n  other: {c[:200]}")
        found += len(hits)
    return found


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("before")
    ap.add_argument("after")
    ap.add_argument("--decimal-comma", action="store_true", help="read 3,5 as three and a half, and 1.240 as 1240")
    ap.add_argument("--ignore-years", action="store_true", help="leave out four-digit numbers that look like years")
    a = ap.parse_args()
    try:
        b, c = sentences(read(a.before)), sentences(read(a.after))
    except (OSError, KeyError, zipfile.BadZipFile) as e:
        sys.exit(f"cannot read: {e}")
    nb, wb = numbers(b, a)
    nc, wc = numbers(c, a)
    cb, xb = citations(b)
    cc, xc = citations(c)
    print(f"before: {sum(len(s.split()) for s in b)} words, {sum(nb.values())} numbers, {sum(cb.values())} citations")
    print(f"after:  {sum(len(s.split()) for s in c)} words, {sum(nc.values())} numbers, {sum(cc.values())} citations")
    n = report("numbers", nb, nc, wb, wc) + report("citations", cb, cc, xb, xc) + negations(b, c)
    print("\n" + (f"{n} places to look at" if n else "numbers, citations and negations are the same in both versions"))
    return int(n > 0)


if __name__ == "__main__":
    raise SystemExit(main())
