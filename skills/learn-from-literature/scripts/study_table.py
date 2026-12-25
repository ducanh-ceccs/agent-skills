#!/usr/bin/env python3
r"""Check a table of studies: does every filled cell name its place, and does what it says stand there?

    study_table.py studies.md
    study_table.py studies.csv --papers pdfs/
    study_table.py studies.md --papers pdfs/ --own "Use for us" --read "Depth"

The table is a Markdown table or a CSV file, one row for each study. In a Markdown file every table is checked
that has a column for the study and also one for the reading, the file or the place, or a place in some cell; the
others are named as passed over. Columns are known by how their heading begins, in English or Vietnamese:

    Study, Paper, Source, Bài, Nguồn      the study (required)
    Read, How far read, Checked, Mức đọc  how far it was read: full, methods and results, abstract ...
    File, PDF, Tệp                        the file, looked for in the folder given with --papers
    Place, Locator, Page, Trang           places for the whole row
    Ours, For us, Note, Của ta, Ghi chú   your own words; no place is asked for
    ID, #                                 left alone

Any other column holds something the paper says, so a filled cell needs a place: p. 4, pp. 4-6, Fig. 3,
Table 2, Section 3.1, Eq. 5, Appendix A, abstract (or tr. 4, Hình 3, Bảng 2, Mục 3.1). --study, --read,
--file, --place and --own name columns that are called something else.

Reported as a fault:
  - a filled cell without a place, in the cell or in a place column of its row;
  - a row that does not say how far the study was read;
  - a cell with a place in the body of a paper that was read only as an abstract;
  - a dash, "n/a", "?" or "unknown", because a reader cannot tell which of three things it means: the paper has
    no such part, the part was read and does not say it, or nobody looked. Write "no such part", "not reported
    (p. 3-5 read)", or leave the cell empty;
  - the same study in two rows of one table.
A place given only for the whole row is counted and named as weaker, since it does not say which cell rests on it.

With --papers the files are opened as well (this needs the program pdftotext, or the library PyMuPDF). Each number
of two digits or more, each percentage and each passage in quotation marks is looked for on the page that its cell
names after it. Single digits are left out, since they stand on every page.
A page is tried as the page of the file and as the printed one. What stands on another page, or nowhere in the
text of the file, is a fault. When all decimal numbers and quotations of a row are on other pages, the table was
perhaps made from another version of the paper, which is said at the end. A file comes from the File column, or is the only one in the folder whose name holds
the first author and the year.

Ends with status 0 when nothing is reported, 1 when there is a fault, 2 when the table cannot be used.

What it cannot tell you: whether the passage means what the cell says, whether the right number was taken from the
page (12 may stand there for something else, and signs are not compared, since a fall of 12 may stand for -12), and
whether the study was understood. Numbers in a picture or a scan are not in the text and are reported as not found,
so look at the page (pdf_show.py draws it) before you change a cell.
"""
from __future__ import annotations

import argparse
import csv
import io
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pdf_find  # noqa: E402
import pdf_show  # noqa: E402

ROLES = {
    "study": r"study|studies|paper|source|reference|bài|nguồn|nghiên cứu",
    "read": r"read|how far|depth|level|checked|opened|mức đọc|đã đọc|phạm vi đọc|đã mở|đã kiểm",
    "file": r"file|pdf|tệp",
    "place": r"place|locator|pages?\b|where|trang|vị trí",
    "own": r"ours?\b|how (?:ours|we)\b|for us|use for us|notes?\b|remark|của ta|với ta|cho ta|ghi chú",
    "id": r"id\b|#|no\.?$|stt",
}
NUM = r"\d+(?:[.-]\d+)*[a-z]?"
PAGE = rf"(?:pp?\.|pages?|tr\.|trang)\s*(\d+(?:\s*[-\u2013,]\s*(?:pp?\.\s*|tr\.\s*)?\d+)*)"
PLACE = re.compile(rf"{PAGE}|(?:fig(?:ure|s|\.)?|table|tab\.|section|sect?\.|\u00a7+|eqs?\.|equation|app(?:endix|\.)|chapter|ch\.|line|box|"
                   rf"hình|bảng|mục|phụ lục|chương|pt\.|công thức|supplement(?:ary)?)\s*(?:{NUM}|[A-Z]\d*(?:\.\d+)*\b|[ivx]+\b)|abstract|tóm tắt|caption", re.I)
EMPTY_WORDS = re.compile(r"(?:-+|\u2013|\u2014|n\.?/?a\.?|\?+|unknown|tbd|none|không rõ|chưa rõ|không có|x)\.?$", re.I)
NOT_LOOKED = re.compile(r"not looked (?:for|at)|not searched|no such part|chưa tìm|chưa đọc|không có phần này", re.I)
QUOTE = re.compile(r"[\"\u201c\u00ab]([^\"\u201c\u201d\u00ab\u00bb]{6,}?)[\"\u201d\u00bb]")
NUMBER = re.compile(r"(?<![\w.,])[-\u2212]?\d+(?:[.,]\d+)*(?![\w]|[.,]\d)")


def stop(message: str) -> None:
    print(message, file=sys.stderr)
    sys.exit(2)


def read_tables(path: Path) -> list[tuple[int, list[str], list[tuple[int, list[str]]]]]:
    """Tables as (line of the heading, headings, rows with their line)."""
    try:
        text = unicodedata.normalize("NFC", path.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeDecodeError) as e:
        stop(f"{path}: cannot be read as UTF-8 text ({e})")
    if path.suffix.lower() in (".csv", ".tsv"):
        reader = csv.reader(io.StringIO(text, newline=""), delimiter="\t" if path.suffix.lower() == ".tsv" else max(",;", key=text.split("\n", 1)[0].count), strict=True)
        rows, start = [], 1
        try:
            for r in reader:
                if any(c.strip() for c in r):
                    rows.append((start, [c.strip() for c in r]))
                start = reader.line_num + 1
        except csv.Error as e:
            stop(f"{path}: a quotation mark is not closed or stands in the middle of a cell (row from line {start}: {e})")
        return [(1, rows[0][1], rows[1:])] if rows else []
    split = lambda l: [c.replace("\\|", "|").strip() for c in re.split(r"(?<!\\)\|", l.strip().strip("|") if not l.strip().endswith("\\|") else l.strip().lstrip("|"))]
    out, lines, i = [], text.splitlines(), 0
    while i + 1 < len(lines):
        if "|" in lines[i] and re.fullmatch(r"\s*\|?(\s*:?-+:?\s*\|)+\s*:?-*:?\s*\|?\s*", lines[i + 1]):
            head, rows, j = split(lines[i]), [], i + 2
            while j < len(lines) and "|" in lines[j]:
                rows.append((j + 1, split(lines[j])))
                j += 1
            out.append((i + 1, head, rows))
            i = j
        else:
            i += 1
    return out


def bare(cell: str) -> str:
    return re.sub(r"[*_`]", "", cell).strip()


def roles(head: list[str], a) -> dict[str, list[int]]:
    """Which columns are which. A column named on the command line wins over the heading."""
    named = {"study": a.study, "read": a.read, "file": a.file, "place": a.place, "own": a.own}
    got: dict[str, list[int]] = {k: [] for k in ROLES}
    for i, h in enumerate(map(bare, head)):
        role = next((k for k, v in named.items() if any(h.lower() == n.lower() for n in v or [])), None) or \
            next((k for k, rx in ROLES.items() if re.match(rx, h, re.I)), None)
        if role == "study" and got["study"] and h.lower() not in [n.lower() for n in a.study or []]:
            role = None  # a second heading such as "Source of the data" is content
        if role:
            got[role].append(i)
    return got


def key(study: str) -> str:
    t = unicodedata.normalize("NFD", study.lower().replace("\u0111", "d"))
    return re.sub(r"[\W_]+", " ", "".join(c for c in t if not unicodedata.combining(c))).strip()


def pages_named(m: re.Match) -> list[int]:
    if not m.group(1):
        return []
    out = []
    for part in re.split(r"\s*,\s*", re.sub(r"(?:pp?\.|tr\.)\s*", "", m.group(1))):
        ends = [int(n) for n in re.findall(r"\d+", part)]
        out += range(ends[0], ends[-1] + 1) if len(ends) == 2 and 0 <= ends[1] - ends[0] < 60 else ends
    return out


def printed_ways(number: str) -> str:
    """A pattern for a number as it may be printed: 14,9 or 14.9 or 14.90; 1.200 or 1,200 or 1200."""
    n = re.sub(r"^[-\u2212]", "", number)
    ways = [r"[.,]".join(map(re.escape, re.split(r"[.,]", n)))]
    whole = re.sub(r"[.,]", "", n)
    if re.fullmatch(r"\d{1,3}(?:[.,]\d{3})+|\d{4,}", n):
        ways += [whole, f"{int(whole):,}".replace(",", "[.,]")]
    m = re.fullmatch(r"(\d+|\d{1,3}(?:([.,])\d{3})+(?!\2))[.,](\d+?)0*", n)
    if m:
        front = re.sub(r"\D", "", m.group(1))
        ways += [rf"{w}[.,]{m.group(3)}0*" for w in (front, f"{int(front):,}".replace(",", "[.,]"))]
    return "|".join(ways)


class Paper:
    def __init__(self, path: Path):
        self.path = path
        words = pdf_show.words_poppler(str(path)) if pdf_show.shutil.which("pdftotext") else pdf_show.words_pymupdf(str(path))
        self.pages = [" ".join(w[4] for w in page) for page in words]
        self.stream = pdf_show.Stream(words)
        self.printed = pdf_find.printed_numbers(str(path), self.pages) or [""] * len(self.pages)

    def called(self, i: int) -> str:
        return f"page {i + 1}" + (f" (printed {self.printed[i]})" if self.printed[i] and self.printed[i] != str(i + 1) else "")

    def meant(self, pages: list[int]) -> set[int]:
        """File pages that the named numbers can mean: the page of the file and the printed one."""
        return {i for i in range(len(self.pages)) if i + 1 in pages or (self.printed[i].isdigit() and int(self.printed[i]) in pages)}

    def where(self, item: str, quoted: bool) -> set[int]:
        if quoted:
            return {self.stream.owner[p[0][0]][0] for p in self.stream.find(item)}
        number, percent = item.rstrip(" %"), r"\s?%" if item.endswith("%") else ""
        rx = re.compile(r"(?<![\d.,])(?:" + printed_ways(number) + r")(?!\d|[.,]\d)" + percent)
        out = {i for i, t in enumerate(self.pages) if rx.search(t)}
        if not out and len(re.sub(r"\D", "", item)) > 3:  # thousands set apart with a space
            out = {i for i, t in enumerate(self.pages) if rx.search(re.sub(r"(?<=\d)[ \u00a0\u2009](?=\d{3}(?!\d))", "", t))}
        return out


def find_file(study: str, cell: str, folder: Path, files: list[Path]) -> tuple[Path | None, str]:
    name = re.sub(r"[*`]", "", cell).strip()
    if name:
        name = re.sub(r"^\[.*?\]\((.*?)\)$", r"\1", name)
        hit = [f for f in files if f == folder / name or unicodedata.normalize("NFC", f.name) == Path(name).name]
        return (hit[0], "") if hit else (None, f"the file {name} is not in {folder}")
    m = re.search(r"(?:19|20)\d\d", study)
    first = key(study).split(" ")[0] if key(study) else ""
    hit = [f for f in files if m and first and first in key(f.stem).split(" ") and m.group() in f.stem]
    if len(hit) == 1:
        return hit[0], ""
    return None, "no file with its first author and year" if not hit else f"{len(hit)} files with its first author and year"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("table", type=Path, metavar="TABLE", help="a Markdown or CSV file")
    ap.add_argument("--papers", type=Path, metavar="FOLDER", help="folder with the PDFs (searched with its subfolders); look the numbers and quotations up")
    for role, what in (("study", "the study"), ("read", "how far it was read"), ("file", "the file"), ("place", "places for the whole row"),
                       ("own", "your own words")):
        ap.add_argument(f"--{role}", action="append", metavar="HEADING", help=f"a column that holds {what}, when its heading is another one")
    a = ap.parse_args()
    if a.papers and not a.papers.is_dir():
        stop(f"{a.papers}: not a folder")
    files = sorted(p for p in a.papers.rglob("*") if p.suffix.lower() == ".pdf") if a.papers else []

    tables = [(line, head, rows, roles(head, a)) for line, head, rows in read_tables(a.table)]
    study_table = lambda t: t[3]["study"] and (t[3]["read"] or t[3]["file"] or t[3]["place"] or any(PLACE.search(c) for _, r in t[2] for c in r))
    passed = [t[0] for t in tables if not study_table(t)]
    tables = [t for t in tables if study_table(t)]
    if not tables:
        stop(f"{a.table}: no table of studies was found. It needs a column for the study (name it with --study), and one for "
             "the reading, the file or the place, or a place in its cells.")
    faults: list[str] = []
    count = dict(studies=0, filled=0, cell=0, row=0, empty=0)
    held = dict(right=0, unchecked=0)
    no_file: list[str] = []
    versions: list[str] = []
    for line, head, rows, role in tables:
        seen: dict[str, int] = {}
        content = [i for i in range(len(head)) if not any(i in v for v in role.values())]
        if not role["read"]:
            faults.append(f"line {line}: no column says how far each study was read")
        for at, row in rows:
            row += [""] * (len(head) - len(row))
            study = bare(row[role["study"][0]])
            if len(row) > len(head):
                faults.append(f"line {at}, {study[:50]}: {len(row)} cells under {len(head)} headings, so what stands where is not sure (a bar inside a cell is written \\|)")
            if not study:
                continue
            count["studies"] += 1
            tag = f"line {at}, {study[:50]}"
            if key(study) in seen:
                faults.append(f"{tag}: this study also has line {seen[key(study)]}")
            seen.setdefault(key(study), at)
            how_far = " ".join(bare(row[i]) for i in role["read"])
            if role["read"] and not how_far:
                faults.append(f"{tag}: does not say how far it was read")
            only_abstract = bool(re.match(r"(?:only (?:the )?)?(?:abstract|tóm tắt)", how_far, re.I))
            row_place = " ".join(row[i] for i in role["place"])
            row_pages = [n for m in PLACE.finditer(row_place) for n in pages_named(m)]
            paper = None
            if a.papers:
                path, why = find_file(study, " ".join(row[i] for i in role["file"]), a.papers, files)
                if path is None:
                    no_file.append(f"{study[:50]} ({why})")
                else:
                    try:
                        paper = Paper(path)
                        if not any(paper.pages):
                            no_file.append(f"{study[:50]} (no text layer, needs OCR)")
                            paper = None
                    except SystemExit:
                        no_file.append(f"{study[:50]} (could not be read)")
            no_place: list[str] = []
            here = away = 0
            for i in content:
                cell = bare(row[i])
                name = f'{tag}, "{bare(head[i])}"'
                if not cell or NOT_LOOKED.match(cell):
                    count["empty"] += 1
                    continue
                if EMPTY_WORDS.match(cell):
                    faults.append(f'{name}: "{cell}" does not say whether the paper lacks it, is silent, or was not looked at')
                    continue
                count["filled"] += 1
                places = list(PLACE.finditer(cell))
                if places:
                    count["cell"] += 1
                elif PLACE.search(row_place):
                    count["row"] += 1
                else:
                    no_place.append(f'"{bare(head[i])}"')
                body = [m.group() for m in places if not re.match(r"abstract|tóm tắt", m.group(), re.I)]
                if only_abstract and body:
                    faults.append(f"{name}: names {body[0]}, and the study was read only as an abstract")
                if paper is None:
                    continue
                spans = [m.span() for m in places]
                inside = lambda p: any(s <= p < e for s, e in spans)
                items = [(m.start(), m.end(), m.group(1), True) for m in QUOTE.finditer(cell)]
                quoted = [(s, e) for s, e, _, _ in items]
                items += [(m.start(), m.end(), m.group(), False) for m in NUMBER.finditer(cell) if not inside(m.start())
                          and not any(s <= m.start() < e for s, e in quoted)]
                items = [(s, e, x, q) if q or len(re.sub(r"\D", "", x)) > 1 else (s, e, x + " %", q) for s, e, x, q in items
                         if q or len(re.sub(r"\D", "", x)) > 1 or re.match(r"\s?%", cell[e:])]
                for s, e, item, is_quote in sorted(items):
                    after = next((m for m in places if m.start() >= e), places[-1] if places else None)
                    pages = (pages_named(after) if after else row_pages)
                    on = paper.where(item, is_quote)
                    shown = f'"{item}"' if is_quote else item
                    telling = is_quote or bool(re.search(r"\d[.,]\d", item))  # 12 may stand anywhere by chance, 12.5 hardly
                    if not on:
                        faults.append(f"{name}: {shown} is nowhere in the text of {paper.path.name}")
                    elif pages and not on & paper.meant(pages):
                        away += telling
                        faults.append(f"{name}: {shown} is not on page {', '.join(map(str, pages[:6]))} but on "
                                      + ", ".join(paper.called(p) for p in sorted(on)[:4]) + f" of {paper.path.name}")
                    else:
                        held["right" if pages else "unchecked"] += 1
                        here += telling and bool(pages)
            if away >= 2 and not here:
                versions.append(f"{study[:50]} (its {away} decimal numbers and quotations are all on other pages)")
            if no_place:
                faults.append(f"{tag}: filled, and no place is named: " + ", ".join(no_place))

    print("\n".join(faults))
    if passed:
        print(f"Passed over, not a table of studies: line {', '.join(map(str, passed))}.")
    print(("\n" if faults else "") + f"{count['studies']} studies, {count['filled']} filled cells: {count['cell']} name their place, {count['row']} rest on a place "
          f"for the whole row, {count['filled'] - count['cell'] - count['row']} have none. {count['empty']} cells are empty.")
    if a.papers:
        print(f"Numbers and quotations looked up: {held['right']} stand on the page named, {held['unchecked']} stand in the file and no page was named for them.")
        if versions:
            print("Perhaps not the version that the table was made from (a preprint for the journal article, for instance): " + "; ".join(versions) + ".")
        if no_file:
            print("Not opened: " + "; ".join(no_file) + ".")
    print(f"{len(faults)} fault{'s' if len(faults) != 1 else ''}." + (" A number that is found is not yet a number understood: read the page." if a.papers else ""))
    return 1 if faults else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")     # a pipe on Windows is not, and would stop at the first letter it lacks
    sys.exit(main())
