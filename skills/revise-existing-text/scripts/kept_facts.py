#!/usr/bin/env python3
"""After revising a text, list the numbers, citations, negations and words of strength that are no longer the same.

    kept_facts.py before.md after.md
    kept_facts.py draft_v1.docx draft_v2.docx --ignore-years
    kept_facts.py truoc.md sau.md --decimal-comma

Reads Markdown, LaTeX, plain text and .docx (body, footnotes and endnotes). The two versions are cut into
sentences, table rows and list items. Pieces that are the same in both are set aside, and the rest is
compared, wherever it stands: a number moved to another sentence is not reported, a number that is gone
or new is, with a changed sentence it stood in.

- Numbers: 1,240 and 1240 count as the same, as do 3.50 and 3.5. Without --decimal-comma, 1,234 is one
  thousand and 1.234 has three decimals; with it, the other way round. Forms that can be read only one way
  (3,5 or 1.234,5 or 1,234.5) are read that way in both modes. A percent sign is kept with its number, so
  35 and 35 % differ. Each part of a date, a range or a list (2026-12-25, 3-5, "2019, 2020") is a number of
  its own, and so is each part of a run that is no number (2.1.3). Digits inside a word or code (v2,
  RUN-12, 5h30, a1b2c3) are left out.
- Citations: [@key], \\cite{key}, numbered ones such as [12], a DOI, and author-year forms such as
  (Okuda 2018) or Okuda et al. (2018). Digits inside a DOI or a web address are not counted as numbers. The author-year form is found by its shape (a capitalised word before a year that
  is not in the future), so a place name or a label before a year can be listed as one.
- Negation words: a changed sentence with more words such as "not", "no", "never", "without", "hardly",
  "isn't" (and the Vietnamese "không", "chưa", "chẳng", "đừng") than the closest changed sentence of the
  other version has.
  A sentence with a negation word that has no close partner at all is counted, not listed.
- Words of strength: a changed sentence in which words such as "may", "likely", "suggests", "all", "only",
  "most", "always" or "caused" (and "có thể", "tất cả", "chỉ", "chứng minh" ...) came or went, shown beside
  its closest partner. This is where a claim quietly becomes firmer or weaker.
- Old words beside new numbers: a changed sentence whose numbers differ while its words of size or order
  ("slightly", "most", "twice", "largest", "falls") are the same. After a rerun the number is right and
  the word may no longer be.

Status 0 when nothing was lost or added, 1 otherwise, 2 when a file cannot be read. Only the standard
library is used. A .docx is read from its XML: text in headers and footers is not seen, and text that tracked
changes delete or move away is left out.

What was checked is that the same digits, citation marks and listed words are in both versions. What was
not checked is everything about meaning: a number can keep its digits and change what it is said about, its
unit or its sign in words ("fell by" to "rose by"); a citation can stay and move to a claim it does not
support; a claim can change with words that are on no list, and a sentence rewritten so far that it has no
close partner is not compared. A clean result is a reason to read the changed sentences with less worry,
not a reason to skip them.
"""
from __future__ import annotations

import argparse
import datetime
import difflib
import re
import sys
import unicodedata
import zipfile
import zlib
import xml.etree.ElementTree as ET
from collections import Counter
from decimal import Decimal

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
GROUP_SPACES = "\u00a0\u202f\u2009"  # no-break, narrow no-break and thin space, used between groups of three digits
MINUS = "-\u2212"
DIGITS = "0123456789"  # not str.isdigit(), which also says yes to a raised 2
BEFORE_A_SIGN = " \t\n([{=<>~|,;:/"
LINKS = re.compile(r"https?://[^\s)>\]}\"]+|\bwww\.[^\s)>\]}\"]+|\b10\.\d{4,9}/[^\s)>\]}\",;]*[^\s)>\]}\",;.]")
DOI = re.compile(r"\b10\.\d{4,9}/[^\s)>\]}\",;]*[^\s)>\]}\",;.]")
WORDS = re.compile(r"[^\W\d_]+(?:['\u2019-][^\W\d_]+)*|\d+[a-z]?|\S")
# Words that deny, by language. English: plain denials, the "n't" ending (handled in the code), and the
# near-denials that turn a claim around when they are dropped. Vietnamese: the common denial words, the
# short forms used in notes, and two-word forms for "seldom".
DENIALS = {"not", "no", "never", "none", "nobody", "nothing", "nowhere", "neither", "nor", "without", "cannot",
           "hardly", "barely", "scarcely", "seldom", "rarely",
           "không", "chưa", "chẳng", "chả", "đừng", "chớ", "ko", "kg"}
DENIAL_PAIRS = {("hiếm", "khi"), ("ít", "khi")}
# Capitalised words that stand before a year without being an author: words of time and place in a sentence,
# parts of a document, months and seasons, and units.
NOT_A_NAME = set("""in on at by from since until till during after before between around about circa over under through
    of to and or for with as the a an this that early late mid end start year years fiscal fy version edition
    figure fig table tab section sec chapter appendix annex box equation eq page pages volume issue no
    january february march april may june july august september october november december
    jan feb mar apr jun jul aug sep sept oct nov dec spring summer autumn fall winter
    năm tháng ngày quý kỳ đến tới từ sau trước vào trong khoảng cuối đầu giữa mùa
    kw mw gw tw kwh mwh gwh twh kg km ha usd eur vnd gbp jpy cny""".split())
ABBREVIATION = re.compile(r"(?:\b(?:et al|e\.g|i\.e|cf|vs|approx|ca|resp|Fig|Figs|Eq|Eqs|Tab|Sec|Ch|No|Nos|pp|p|tr|vol|ed|eds|Dr|Mr|Mrs|Ms|"
                          r"Prof|St|TS|ThS|GS|PGS|TP|Tp)|\b[^\W\d_a-z])\.$")
THIS_YEAR = datetime.date.today().year


def stop(message: str) -> None:
    print(message, file=sys.stderr)
    sys.exit(2)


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


def read(path: str) -> str:
    try:
        if path.lower().endswith(".docx"):
            with unzip(path) as z:
                parts = ["word/document.xml"] + [n for n in ("word/footnotes.xml", "word/endnotes.xml") if n in z.namelist()]
                roots = [ET.fromstring(z.read(n)) for n in parts]
            text = "\n\n".join(text_of(p) for root in roots for p in paragraphs(root))
        else:
            with open(path, "rb") as f:
                text = f.read().decode("utf-8-sig")
    except UnicodeDecodeError:
        stop(f"cannot read {path}: it is not UTF-8 text. Convert it first, for example with iconv, so that no letter is guessed.")
    except UNREADABLE as e:
        stop(f"cannot read {path}: {why_not(path, e)}")
    return unicodedata.normalize("NFC", text.replace("\r\n", "\n").replace("\r", "\n"))


def sentences(text: str) -> list[str]:
    flat = re.sub(r"[ \t\u00a0]+", " ", re.sub(r"(?<=\d)\u00a0(?=\d{3}(?!\d))", "\u202f", text))      # 1 240 stays one number
    out: list[str] = []
    for block in re.split(r"\n\s*\n|\n(?=[#|*\-\d>])", flat):
        glued = ""
        for piece in re.split(r"(?<=[.!?\u3002])\s+(?=[^a-z])", block):
            glued = f"{glued} {piece}" if glued else piece
            if not ABBREVIATION.search(glued.rstrip()):  # "et al." or "No." does not end a sentence
                out.append(glued)
                glued = ""
        out.append(glued)
    return [re.sub(r"\s*\n\s*", " ", s).strip() for s in out if s.strip()]


def one_number(digits: list[str], marks: list[str], comma: bool) -> Decimal | None:
    """The value of a run such as 1.234,5 when it can be read as one number, else None."""
    if not marks:
        return Decimal(digits[0])
    threes = all(len(d) == 3 for d in digits[1:])
    if len(marks) == 1:
        mark = marks[0]
        # 1,234 and 1.234 can be read two ways, and --decimal-comma says which. Anything else has one reading.
        two_ways = threes and len(digits[0]) <= 3 and not digits[0].startswith("0") and mark in ".,"
        if mark in GROUP_SPACES or (two_ways and (mark == ",") != comma):
            return Decimal("".join(digits)) if threes and len(digits[0]) <= 3 else None
        return Decimal(digits[0] + "." + digits[1])
    if len(digits[0]) > 3:
        return None
    if len(set(marks)) == 1 and threes:
        return Decimal("".join(digits))
    if len(set(marks[:-1])) == 1 and marks[-1] != marks[0] and marks[-1] in ".," and all(len(d) == 3 for d in digits[1:-1]):
        return Decimal("".join(digits[:-1]) + "." + digits[-1])
    return None


def scan_numbers(s: str, comma: bool) -> list[tuple[int, int, str]]:
    """Start, end and value (as text) of each number, found by walking through the sentence once."""
    out, i, n = [], 0, len(s)
    while i < n:
        if not s[i] in DIGITS:
            i += 1
            continue
        j = i + 1
        while j < n and (s[j] in DIGITS or (s[j] in ".," + GROUP_SPACES and j + 1 < n and s[j + 1] in DIGITS)):
            j += 1
        k = j
        while k < n and s[k].isalpha():
            k += 1
        inside_a_word = (i > 0 and (s[i - 1].isalpha() or s[i - 1] == "_")) or (i > 1 and s[i - 1] == "-" and s[i - 2].isalpha())
        area = re.match(r"[kcmd]?m[23](?!\w)", s[j:j + 4])  # 12m2 is a number with its unit
        if inside_a_word or (j < k < n and s[k] in DIGITS and not area):  # v2, RUN-12, 5h30, a1b2c3
            i = k if k > j else j
            while i < n and (s[i].isalnum() or s[i] == "_"):
                i += 1
            continue
        run = s[i:j]
        digits, marks = re.split(r"[^0-9]", run), re.findall(r"[^0-9]", run)
        value = one_number(digits, marks, comma)
        if value is None:  # a list, a version or a date written without spaces: each part on its own
            at = i
            for d in digits:
                out.append((at, at + len(d), format(Decimal(d).normalize(), "f") if int(d) else "0"))
                at += len(d) + 1
            i = j
            continue
        start = i - 1 if i > 0 and s[i - 1] in MINUS and (i == 1 or s[i - 2] in BEFORE_A_SIGN) else i
        if start < i:
            value = -value
        percent = re.match(r"\s?\\?%", s[j:j + 3])
        shown = format(value.normalize(), "f") if value else "0"
        out.append((start, j + (percent.end() if percent else 0), shown + (" %" if percent else "")))
        i = j + area.end() if area else j
    return out


def citation_marks(s: str) -> list[tuple[int, int, str | None]]:
    """Start, end and key of each citation mark with a fixed shape. The key is None for a web address or a
    LaTeX cross reference, which are only set aside so that their digits are not read as numbers."""
    out: list[tuple[int, int, str | None]] = []
    for m in LINKS.finditer(s):
        out.append((m.start(), m.end(), m.group() if DOI.fullmatch(m.group()) else None))
    i = s.find("[")
    while i != -1:  # [@key; @other], [12], [3-5, 9]
        j = s.find("]", i)
        if j == -1:
            break
        inner = s[i + 1:j]
        if "[" not in inner and "\n" not in inner:
            if "@" in inner:
                for part in inner.split("@")[1:]:
                    key = re.split(r"[\s;,\]]", part, maxsplit=1)[0].rstrip(".:")
                    if key:
                        out.append((i, j + 1, key))
            elif inner.strip() and len(inner) <= 40 and all(c in DIGITS + " ,;-\u2013" for c in inner) and any(c in DIGITS for c in inner):
                for part in re.split(r"[,;]", inner):
                    if part.strip():
                        out.append((i, j + 1, f"[{part.strip()}]"))
        i = s.find("[", i + 1)
    i = s.find("\\")
    while i != -1:  # \cite{a,b}, \citep[p. 3]{a}, \ref{x}
        j = i + 1
        while j < len(s) and s[j].isalpha():
            j += 1
        name = s[i + 1:j].lower()
        if "cite" in name or name.endswith("ref") or name == "label":
            k = j + 1 if s[j:j + 1] == "*" else j
            while s[k:k + 1] == "[" and s.find("]", k) != -1:
                k = s.find("]", k) + 1
            close = s.find("}", k)
            if s[k:k + 1] == "{" and close != -1:
                keys = [x.strip() for x in s[k + 1:close].split(",") if x.strip()] if "cite" in name else [None]
                out += [(i, close + 1, key) for key in keys]
        i = s.find("\\", i + 1)
    return out


def author_years(s: str) -> list[tuple[int, int, str]]:
    """Author-year mentions, found by going back from each year to the capitalised word or words before it."""
    toks = list(WORDS.finditer(s))
    text = [t.group() for t in toks]
    name = lambda k: k >= 0 and text[k][0].isalpha() and text[k][0].isupper()
    out = []
    for i, t in enumerate(text):
        if not (len(t) in (4, 5) and t.isascii() and t[:4].isdigit() and (len(t) == 4 or t[4].isalpha()) and 1900 <= int(t[:4]) <= THIS_YEAR + 1):
            continue
        if re.match(r"[.,]?\d|[-/]\d", s[toks[i].end():toks[i].end() + 2]):  # part of a larger number or of a date
            continue
        k = i - 1
        while k >= 0 and text[k] in ("(", ",", "["):
            k -= 1
        if k >= 1 and text[k] == "." and text[k - 1] == "al":
            k -= 1
        if k >= 2 and text[k] == "al" and text[k - 1] == "et" and name(k - 2):
            first, label = k - 2, f"{text[k - 2]} et al."
        elif name(k):
            first, label = k, text[k]
            if k >= 2 and text[k - 1] in ("and", "&", "và") and name(k - 2):
                first, label = k - 2, f"{text[k - 2]} {text[k - 1]} {text[k]}"
        else:
            continue
        if text[first].lower() in NOT_A_NAME or text[k].lower() in NOT_A_NAME:
            continue
        out.append((toks[first].start(), toks[i].end(), f"{label} {t}"))
    return out


def denials(s: str) -> list[tuple[int, int]]:
    """Start and end of each word that denies."""
    toks = list(WORDS.finditer(s))
    out = []
    for i, t in enumerate(toks):
        w = t.group().lower()
        nxt = toks[i + 1].group().lower() if i + 1 < len(toks) else ""
        if w == "no" and re.match(r"\.\s?\d", s[t.end():t.end() + 3]):  # "No. 12" is a number, not a denial
            continue
        if w in DENIALS or w.endswith(("n't", "n\u2019t")) or (w, nxt) in DENIAL_PAIRS:
            out.append((t.start(), t.end()))
    return out


def numbers(sents, a) -> tuple[Counter, dict]:
    count, where = Counter(), {}
    for s in sents:
        marks = citation_marks(s)
        for start, end, value in scan_numbers(s, a.decimal_comma):
            if any(m0 <= start < m1 for m0, m1, _ in marks):
                continue
            if a.ignore_years and len(value) == 4 and value[:2] in ("19", "20"):
                continue
            count[value] += 1
            where.setdefault(value, []).append(around(s, start, end))
    return count, where


def around(s: str, start: int, end: int, width: int = 90) -> str:
    """The item between >> and << with some of its sentence on both sides."""
    head = ("..." if start > width else "") + s[max(0, start - width):start]
    return f"{head}>>{s[start:end]}<<{s[end:end + width]}" + ("..." if end + width < len(s) else "")


def citations(sents) -> tuple[Counter, dict]:
    count, where = Counter(), {}
    for s in sents:
        marks = citation_marks(s)
        body = list(s)
        for m0, m1, _ in marks:
            body[m0:m1] = " " * (m1 - m0)
        for start, end, key in [m for m in marks if m[2]] + author_years("".join(body)):
            count[key] += 1
            where.setdefault(key, []).append(around(s, start, end))
    return count, where


def report(label: str, before: Counter, after: Counter, where_b: dict, where_a: dict, all_b: Counter, all_a: Counter) -> int:
    lost = sorted(k for k in before if before[k] > after.get(k, 0))
    new = sorted(k for k in after if after[k] > before.get(k, 0))
    for title, ks, where in ((f"{label} no longer there", lost, where_b), (f"{label} that are new", new, where_a)):
        if ks:
            print(f"\n{title}: {len(ks)}")
            for k in ks:
                times = f" ({all_b[k]} times before, {all_a[k]} after)" if all_b[k] and all_a[k] else ""
                more = f"  (and {len(where[k]) - 1} more changed places)" if len(where[k]) > 1 else ""
                print(f"  {k}{times}\n      in: {where[k][0]}{more}")
    return len(lost) + len(new)


def closest(s: str, others: list[str], index: dict) -> str | None:
    """The sentence of the other version most like this one, looked for among those that share words with it."""
    shared = Counter()
    for w in set(re.findall(r"\w+", s.lower())):
        for i in index.get(w, ()):
            shared[i] += 1
    best, score = None, 0.5
    for i, _ in shared.most_common(8):
        r = difflib.SequenceMatcher(None, s, others[i], autojunk=False).ratio()
        if r > score:
            best, score = others[i], r
    return best


def negations(b: list[str], a: list[str]) -> int:
    found = 0
    for label, src, dst in (("negation word no longer there", b, a), ("negation word that is new", a, b)):
        index: dict = {}
        for i, s in enumerate(dst):
            for w in set(re.findall(r"\w+", s.lower())):
                index.setdefault(w, []).append(i)
        index = {w: ids for w, ids in index.items() if len(ids) <= 200}  # a word in every sentence tells nothing
        hits, alone = [], 0
        for s in src:
            n = len(denials(s))
            if not n:
                continue
            close = closest(s[:2000], dst, index)
            if close is None:
                alone += 1
            elif len(denials(close)) < n:
                hits.append((s, close))
        if hits:
            print(f"\n{label}: {len(hits)}")
            for s, c in hits:
                # Show the negation word whose surroundings the other sentence does not have.
                marks = denials(s)
                m0, m1 = next((m for m in marks if s[max(0, m[0] - 25):m[1] + 25] not in c), marks[0])
                print(f"  this:  {around(s, m0, m1)}\n  other: {c[:200]}{'...' if len(c) > 200 else ''}")
        if alone:
            side = "before" if src is b else "after"
            print(f"\n{alone} changed sentence{'s' if alone != 1 else ''} with a negation word in the {side} version "
                  f"ha{'ve' if alone != 1 else 's'} no close partner in the other (dropped, new or rewritten): not compared")
        found += len(hits)
    return found


STRENGTH = re.compile(r"""(?<!\w)(?:may|might|could|should|must|will|likely|unlikely|probably|possibly|perhaps|seems?|appears?|suggests?|suggested|indicates?|indicated
    |shows?|showed|demonstrates?|demonstrated|proves?|proved|confirms?|confirmed|all|every|each|any|always|only|mainly|mostly|most|largely|partly|entirely|some|several|few
    |typically|usually|generally|often|sometimes|significantly|significant|clearly|caus(?:e|es|ed|ing)|associated
    |có\ thể|có\ lẽ|có\ khả\ năng|dường\ như|tất\ cả|mọi|chỉ|phần\ lớn|hầu\ hết|luôn|thường|đôi\ khi|chứng\ minh|cho\ thấy|gợi\ ý|gây\ ra|chắc\ chắn|đáng\ kể)(?!\w)""", re.I | re.X)
SIZE = re.compile(r"""(?<!\w)(?:slight(?:ly)?|small(?:er|est)?|little|modest(?:ly)?|moderate(?:ly)?|substantial(?:ly)?|large(?:r|st|ly)?|strong(?:er|est|ly)?|sharp(?:ly)?|mark(?:ed|edly)
    |considerabl[ey]|marginal(?:ly)?|minor|most|majority|minority|half|third|quarter|twice|double[ds]?|triple[ds]?|few|many|high(?:er|est)|low(?:er|est)|more|less|fewer|nearly|almost
    |exceed(?:s|ed|ing)?|above|below|within|ris(?:e|es|ing)|rose|fell|falls?|increas(?:e|es|ed|ing)|decreas(?:e|es|ed|ing)|first|second|last|similar|equal|unchanged
    |hơi|nhẹ|mạnh|đa\ số|phần\ lớn|hầu\ hết|một\ nửa|gấp\ đôi|gần\ như|cao\ nhất|thấp\ nhất|cao\ hơn|thấp\ hơn|tăng|giảm|vượt|dưới|trên)(?!\w)""", re.I | re.X)


def wording(b: list[str], a: list[str], opts) -> int:
    """Pairs of changed sentences in which words of strength differ, or numbers differ beside the same words of size."""
    index: dict = {}
    for i, s in enumerate(a):
        for w in set(re.findall(r"\w+", s.lower())):
            index.setdefault(w, []).append(i)
    index = {w: ids for w, ids in index.items() if len(ids) <= 200}
    values = lambda s: Counter(v for _, _, v in scan_numbers(s, opts.decimal_comma))
    firm, stale = [], []
    for s in b:
        if s.lstrip().startswith("|"):
            continue
        close = closest(s[:2000], a, index)
        if close is None:
            continue
        w0, w1 = (Counter(m.lower() for m in STRENGTH.findall(x)) for x in (s, close))
        if w0 != w1:
            firm.append((", ".join(sorted((w0 - w1).elements())) or "nothing", ", ".join(sorted((w1 - w0).elements())) or "nothing", s, close))
        z0, z1 = (Counter(m.lower() for m in SIZE.findall(x)) for x in (s, close))
        if z0 & z1 and values(s) - values(close) and values(close) - values(s):
            stale.append((", ".join(sorted(set(z0 & z1))), s, close))
    cut = lambda s: s[:220] + ("..." if len(s) > 220 else "")
    if firm:
        print(f"\nwords of strength that differ: {len(firm)}")
        for lost, new, s, close in firm[:opts.limit or None]:
            print(f"  gone: {lost}; new: {new}\n      before: {cut(s)}\n      after:  {cut(close)}")
    if stale:
        print(f"\nnew numbers beside the same words of size or order: {len(stale)}")
        for words, s, close in stale[:opts.limit or None]:
            print(f"  does it still fit: {words}\n      before: {cut(s)}\n      after:  {cut(close)}")
    if opts.limit and max(len(firm), len(stale)) > opts.limit:
        print(f"\n(the first {opts.limit} of each are shown; --limit 0 shows all)")
    return len(firm) + len(stale)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("before")
    ap.add_argument("after")
    ap.add_argument("--decimal-comma", action="store_true", help="read 3,514 as three and a half, and 1.240 as 1240")
    ap.add_argument("--ignore-years", action="store_true", help="leave out four-digit numbers that look like years")
    ap.add_argument("--limit", type=int, default=15, help="pairs shown in each of the two lists of wording (default 15, 0 for all)")
    a = ap.parse_args()
    before, after = read(a.before), read(a.after)
    b, c = sentences(before), sentences(after)
    others = sorted(set(re.findall(r"\\(?:input|include|subfile)(?![A-Za-z])\s*\{?([^\s{}\\]+)", before + after)))
    if others:
        print(f"note: this LaTeX file pulls in {', '.join(others)}, and only what stands in the file itself is compared")
    nb, _ = numbers(b, a)
    nc, _ = numbers(c, a)
    cb, _ = citations(b)
    cc, _ = citations(c)
    print(f"before: {sum(len(s.split()) for s in b)} words, {sum(nb.values())} numbers, {sum(cb.values())} citations")
    print(f"after:  {sum(len(s.split()) for s in c)} words, {sum(nc.values())} numbers, {sum(cc.values())} citations")
    if not b or not c:
        print(f"\nthe {'before' if not b else 'after'} version has no text, so there is nothing to compare")
        return 2
    # Only what differs is compared, so that each number is shown in a sentence that did change.
    only_b = list((Counter(b) - Counter(c)).elements())
    only_c = list((Counter(c) - Counter(b)).elements())
    print(f"sentences, table rows and list items that differ: {len(only_b)} before, {len(only_c)} after")
    (xb, wb), (xc, wc) = numbers(only_b, a), numbers(only_c, a)
    n = report("numbers", xb, xc, wb, wc, nb, nc)
    (xb, wb), (xc, wc) = citations(only_b), citations(only_c)
    n += report("citations", xb, xc, wb, wc, cb, cc)
    n += negations(only_b, only_c)
    n += wording(only_b, only_c, a)
    if n:
        print(f"\n{n} places to look at. Digits, citation marks and listed words were compared, not what they are said about.")
    else:
        print("\nthe same numbers, citation marks, negations and words of strength are in both versions. "
              "Whether each still says the same thing was not checked.")
    return int(n > 0)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")     # a pipe on Windows is not, and would stop at the first letter it lacks
    raise SystemExit(main())
