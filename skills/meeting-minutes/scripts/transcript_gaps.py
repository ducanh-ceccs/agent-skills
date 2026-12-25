#!/usr/bin/env python3
"""Show which stretches of a transcript nothing in the notes points to, so that they can be read again.

    transcript_gaps.py notes.md transcript.txt
    transcript_gaps.py notes.md transcript.txt --show 3            # print the three longest stretches in full
    transcript_gaps.py notes.md transcript.txt --ignore 250-336    # left out on purpose, such as private talk
    transcript_gaps.py notes.md call.vtt --need "Decided|To do"    # items under these headings that carry no place

The notes have to say where each point comes from, with a place in square brackets: a line number of the transcript,
[118] or [118]-[131] or [118-131], or a time, [0:42:10] or [42:10]-[44:05]. `nl -ba transcript.txt` prints a transcript
with its line numbers. With --by paragraphs the numbers count the lines that are not empty.

What it prints: how much of the transcript the places cover, places that lie outside it, ranges too wide to prove that
anyone read them closely (more than --wide lines, or ten minutes; they are not counted as covered), and the uncovered
stretches of at least --min-words words, longest first, with their opening words and a mark when a wide range holds them. With --need it lists the items under
the matching headings that carry no place.

What it cannot tell: whether an uncovered stretch matters. Much of it is small talk, screen sharing, or a point the
notes give under another place. It does not check that a note says what its place says, and a covered stretch can still
have been misread. Notes without places get no answer from it. A bracketed number that means something else, such as a
reference, is taken for a place. In a transcript that is one long line, or where the recording stopped, there is nothing
to see.

Nothing is written except to standard output. Ends with 0 when no stretch is left, 1 when some are listed, 2 when it
could not run. Only the standard library is used.
"""
from __future__ import annotations

import argparse
import os
import re
import sys
import unicodedata
from pathlib import Path

DASH = r"\s*(?:-|\u2013|\u2014|to)\s*"
CLOCK = r"(?:\d{1,2}:)?\d{1,2}:\d{2}(?:[.,]\d+)?"
LINE = re.compile(rf"\[(\d+)(?:\.\d+)?(?:{DASH}(\d+)(?:\.\d+)?)?\](?:{DASH}\[(\d+)(?:\.\d+)?\])?")
LIST = re.compile(r"\[(\d+(?:\s*(?:,|;|-|\u2013)\s*\d+)+)\]")
TIME = re.compile(rf"\[({CLOCK})(?:{DASH}({CLOCK}))?\](?:{DASH}\[({CLOCK})\])?")
STAMP = re.compile(rf"(?<![\d:]){CLOCK}(?![\d:])")
WORD = re.compile(r"[^\W_]+")


def seconds(text: str) -> float:
    total = 0.0
    for part in text.replace(",", ".").split(":"):
        total = total * 60 + float(part)
    return total


def clock(t: float) -> str:
    return f"{int(t) // 3600}:{int(t) // 60 % 60:02d}:{int(t) % 60:02d}"


def read(path: str) -> str:
    """The text with accents written in one way, so that a word counts as one, and line ends as \\n."""
    raw = Path(path).read_bytes()
    text = raw.decode("utf-16" if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig", errors="replace")
    return unicodedata.normalize("NFC", text.replace("\r\n", "\n").replace("\r", "\n"))


def line_places(notes: str) -> list[tuple[int, int]]:
    found = [(int(a), int(c or b or a)) for a, b, c in LINE.findall(notes)]
    for inner in LIST.findall(notes):   # [12, 15, 20-24]
        if "," in inner or ";" in inner:
            for part in re.split(r"[,;]", inner):
                ends = re.findall(r"\d+", part)
                found.append((int(ends[0]), int(ends[-1])))
    return found


def stamps(lines: list[str]) -> list[float | None]:
    """The time of every line: its own when it opens with one or is a caption cue, else that of the line before."""
    out, now = [], None
    for text in lines:
        m = STAMP.search(text[:60])
        own = m and (m.start() < 3 or "-->" in text or not WORD.search(text[m.end():]))
        now = seconds(m.group(0)) if own else now
        out.append(now)
    return out


def unplaced(notes: str, pattern: str) -> list[tuple[int, str]]:
    """Items under headings that match, without a place. Rows of a table count as items, its head does not."""
    wanted, level, out = re.compile(pattern, re.I), 0, []
    rows = notes.split("\n")
    for i, row in enumerate(rows):
        head = re.match(r"(#+)\s+(.*)", row) or re.match(r"()\s*\*\*(.+?)\*\*[:.]?\s*$", row)
        if head:
            depth = len(head.group(1)) or 7
            if wanted.search(head.group(2)):
                level = depth
            elif depth <= level:
                level = 0
            continue
        item = re.match(r"\s*(?:[-*+]|\d+[.)]|\|)\s*(.*)", row)
        if level and item and len(WORD.findall(item.group(1))) >= 3 and not (LINE.search(row) or TIME.search(row) or LIST.search(row)):
            if row.lstrip().startswith("|") and i + 1 < len(rows) and re.fullmatch(r"\s*\|[\s|:-]+\|?\s*", rows[i + 1]):
                continue
            nested = i + 1 < len(rows) and re.match(r"\s*", rows[i + 1]).end() > re.match(r"\s*", row).end()
            if not nested:   # a line that only opens a sub-list is not asked for a place
                out.append((i + 1, item.group(1).strip()))
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("notes")
    ap.add_argument("transcript")
    ap.add_argument("--by", choices=["lines", "paragraphs", "times"], help="what the places count (default: times when the notes hold more times than numbers, else lines)")
    ap.add_argument("--near", type=int, help="how far around a place still counts as covered (default: 0 lines, or 45 seconds)")
    ap.add_argument("--wide", type=int, default=30, help="a range of more lines than this is not counted (default: 30)")
    ap.add_argument("--min-words", type=int, default=80, help="shortest stretch to list, in words (default: 80)")
    ap.add_argument("--ignore", action="append", default=[], metavar="A-B", help="lines left out on purpose, repeatable")
    ap.add_argument("--show", type=int, default=0, metavar="N", help="print the N longest stretches in full")
    ap.add_argument("--need", metavar="PATTERN", help="list items without a place under headings that match this pattern")
    a = ap.parse_args()
    try:
        notes = read(a.notes).replace("`", "")
        lines = read(a.transcript).rstrip("\n").split("\n")      # not splitlines(), which also counts marks inside a line that no editor counts
        if not any(WORD.search(x) for x in lines):
            raise ValueError(f"{a.transcript} holds no text")
        ignored = []
        for text in a.ignore:
            m = re.fullmatch(r"(\d+)(?:-(\d+))?", text.strip())
            if not m:
                raise ValueError(f"--ignore takes 250-336 or 250, not {text!r}")
            ignored.append((int(m.group(1)), int(m.group(2) or m.group(1))))
        missing = unplaced(notes, unicodedata.normalize("NFC", a.need)) if a.need else []
    except (OSError, ValueError, re.error) as e:
        print(f"transcript_gaps.py: {e}", file=sys.stderr)
        return 2

    by = a.by or ("times" if len(TIME.findall(notes)) > len(LINE.findall(notes)) else "lines")
    number = [i for i, x in enumerate(lines, 1) if x.strip()] if by == "paragraphs" else list(range(1, len(lines) + 1))
    text_of = dict(zip(range(1, len(number) + 1), (lines[i - 1] for i in number)))
    last = len(text_of)
    covered, outside, wide, loose = set(), [], [], set()
    if by == "times":
        times = stamps(lines)
        known = [t for t in times if t is not None]
        if not known:
            print("transcript_gaps.py: no line of the transcript opens with a time; use line numbers as places", file=sys.stderr)
            return 2
        near = 45 if a.near is None else a.near
        places = [(seconds(x), seconds(z or y or x)) for x, y, z in TIME.findall(notes)]
        for lo, hi in places:
            if hi < lo or lo > max(known) + 600:
                outside.append(f"{clock(lo)}-{clock(hi)}")
            elif hi - lo > 600:
                wide.append(f"{clock(lo)}-{clock(hi)}")
                loose.update(i for i, t in enumerate(times, 1) if t is not None and lo <= t <= hi)
            else:
                start = max((t for t in known if t <= lo), default=known[0])   # the turn that is under way at that time
                covered.update(i for i, t in enumerate(times, 1) if t is not None and (start <= t <= hi or lo - near <= t <= hi + near))
    else:
        near = a.near or 0
        places = line_places(notes)
        for lo, hi in places:
            if hi < lo or hi > last or lo < 1:
                outside.append(f"{lo}-{hi}" if hi != lo else str(lo))
            elif hi - lo > a.wide:
                wide.append(f"{lo}-{hi}")
                loose.update(range(lo, hi + 1))
            else:
                covered.update(range(max(1, lo - near), min(last, hi + near) + 1))
    if not places:
        print("transcript_gaps.py: the notes hold no place such as [118] or [0:42:10], so there is nothing to compare", file=sys.stderr)
        return 2

    words = {i: len(WORD.findall(x)) for i, x in text_of.items()}
    skip = {i for lo, hi in ignored for i in range(lo, hi + 1)}
    gaps, run = [], []
    for i in range(1, last + 2):
        if i <= last and i not in covered and i not in skip:
            run.append(i)
        elif run:
            size = sum(words[k] for k in run)
            if size >= a.min_words:
                full = [k for k in run if words[k]]
                gaps.append((size, full[0], full[-1]))
            run = []
    gaps.sort(key=lambda g: (-g[0], g[1]))

    total = sum(words.values()) or 1
    seen = sum(words[i] for i in covered)
    print(f"{len(places)} places in the notes, counted by {by}, cover {100 * seen // total} % of the {total} words of the transcript"
          + (f"; {sum(words.get(i, 0) for i in skip)} words left out on purpose" if skip else ""))
    if outside:
        print(f"outside the transcript, so wrong or meant for another file: {', '.join(dict.fromkeys(outside))}")
    if wide:
        print(f"too wide to count as read closely: {', '.join(dict.fromkeys(wide))}")
    if gaps:
        print(f"\n{len(gaps)} stretches of {a.min_words} words or more that no place falls in, {100 * sum(g[0] for g in gaps) // total} % of the words, longest first:")
        for size, lo, hi in gaps:
            opening = " ".join(" ".join(text_of[i] for i in range(lo, hi + 1) if words[i] >= 4).split())[:110]
            at = f", {clock(times[lo - 1])}" if by == "times" and times[lo - 1] is not None else ""
            print(f"  lines {lo}-{hi}{at}  {size} words{' (mostly in a wide range)' if 2 * len(loose & set(range(lo, hi + 1))) > hi - lo else ''}  {opening} ...")
        for size, lo, hi in gaps[:a.show]:
            print(f"\n--- lines {lo}-{hi}")
            print("\n".join(f"{i}  {text_of[i].strip()}" for i in range(lo, hi + 1) if text_of[i].strip()))
        print("\nRead each one again and decide: nothing for the minutes, already noted under another place, or missing.")
    else:
        print(f"no stretch of {a.min_words} words or more is left")
    if a.need:
        print(f"\nitems without a place under {a.need!r}: {len(missing) or 'none'}")
        for row, item in missing:
            print(f"  {a.notes}:{row}  {item[:130]}")
    return 1 if gaps or missing else 0


if __name__ == "__main__":
    try:
        status = main()
        sys.stdout.flush()
    except BrokenPipeError:      # the reader, such as `head`, has seen enough
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        status = 0
    raise SystemExit(status)
