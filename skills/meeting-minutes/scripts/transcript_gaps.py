#!/usr/bin/env python3
"""Show which stretches of a transcript nothing in the notes points to, so that they can be read again.

    transcript_gaps.py notes.md transcript.txt
    transcript_gaps.py notes.md transcript.txt --show 3            # print the three longest stretches in full
    transcript_gaps.py notes.md transcript.txt --ignore 250-336    # left out on purpose, such as private talk
    transcript_gaps.py notes.md call.vtt --need "Decided|To do"    # items under these headings that carry no place

The notes have to say where each point comes from, with a place in square brackets: a line number of the transcript,
[118] or [118]-[131] or [118-131], or a time, [0:42:10] or [42:10]-[44:05]. `nl -ba transcript.txt` prints a transcript
with its line numbers. With --by paragraphs the numbers count the lines that are not empty. A time may also stand in round
brackets, (0:42:10). A bare number in round brackets can be anything, so it is not taken for a line.

A place vouches for what stands near it and not for all that somebody said in one go. A time covers 45 seconds on either
side (--near), with the words of a turn spread evenly over its length. A line number covers 300 words of its line, so a
longer line needs a place for every 300. Whoever read a long turn to its end gives a range of times.

What it prints: how much of the transcript the places cover, places that lie outside it, ranges too wide to prove that
anyone read them closely (more than --wide lines, or ten minutes; they are not counted as covered), and the uncovered
stretches of at least --min-words words (20 in a short meeting, up to 80 in a long one), longest first, with their opening words and a mark when a wide range holds them. With --need it lists the items under
the matching headings that carry no place.

What it cannot tell: whether an uncovered stretch matters. Much of it is small talk, screen sharing, or a point the
notes give under another place. It does not check that a note says what its place says, and a covered stretch can still
have been misread. Notes without places get no answer from it. A bracketed number that means something else, such as a
reference, is taken for a place, and so is a time of day in brackets. In a transcript that is one long line, or where the recording stopped, there is nothing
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
from bisect import bisect_right
from collections import Counter
from pathlib import Path

DASH = r"[ \t]*(?:-|\u2013|\u2014|to)[ \t]*"      # within one line, or the dash of the next item would make a range of two places
CLOCK = r"(?:\d{1,2}:)?\d{1,2}:\d{2}(?:[.,]\d+)?"
LINE = re.compile(rf"\[(\d+)(?:\.\d+)?(?:{DASH}(\d+)(?:\.\d+)?)?\](?:{DASH}\[(\d+)(?:\.\d+)?\])?")
LIST = re.compile(r"\[(\d+(?:\s*(?:,|;|-|\u2013)\s*\d+)+)\]")
TIME = re.compile(rf"[\[(](\s*{CLOCK}(?:(?:{DASH}|\s*[,;]\s+){CLOCK})*\s*)[\])]")      # one time, a range, or several with commas
ROUND = re.compile(r"\((\d+(?:\s*[-\u2013]\s*\d+)?)\)")
STAMP = re.compile(rf"(?<![\d:]){CLOCK}(?![\d:])")
WORD = re.compile(r"[^\W_]+")
VOUCHED = 300      # words of one line that one number can stand for: about two minutes of talk
PACE = 2.5         # words in a second, for a turn whose end no later time gives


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


def time_places(notes: str) -> list[tuple[float, float]]:
    found, before = [], None
    for m in TIME.finditer(notes):
        parts = [[seconds(x) for x in re.findall(CLOCK, part)] for part in re.split(r"[,;]\s+", m.group(1))]
        single = len(parts) == 1 and len(parts[0]) == 1
        if single and before is not None and re.fullmatch(DASH, notes[before:m.start()]):      # [0:42:10]-[0:44:05]
            found[-1] = (found[-1][0], parts[0][0])
            before = None
        else:
            found += [(part[0], part[-1]) for part in parts]
            before = m.end() if single else None
    return found


def spoken(lines: list[str]) -> list[tuple[int, str, float, float]]:
    """The transcript in pieces of twenty words at most, each with its line and with the time from which and until which it was said.

    A line opens a turn when it begins with a time, is a caption cue, or ends with a time after a name. Until when a turn lasts is known
    from the next time, and its words are spread evenly over that. What stands before the first time belongs to no turn and has none."""
    turns: list[tuple[float | None, list[int]]] = [(None, [])]
    for i, text in enumerate(lines):
        m = STAMP.search(text[:60])
        if m and (m.start() < 3 or "-->" in text or not WORD.search(text[m.end():])):
            turns.append((seconds(m.group(0)), []))
        turns[-1][1].append(i)
    out = []
    for k, (start, rows) in enumerate(turns):
        pieces = [(i, " ".join(chunk)) for i in rows for words in [lines[i].split()] for chunk in (words[a:a + 20] for a in range(0, len(words), 20))]
        size = [len(WORD.findall(text)) for _, text in pieces]
        if start is None:
            out += [(i + 1, text, -1.0, -1.0) for i, text in pieces]
            continue
        j = k + 1
        while j < len(turns) and turns[j][0] == start:
            j += 1
        long = turns[j][0] - start if j < len(turns) and turns[j][0] > start else sum(size) / PACE
        at, step = start, long / (sum(size) or 1)
        for (i, text), n in zip(pieces, size):
            out.append((i + 1, text, at, at + n * step))
            at += n * step
    return out


def unplaced(notes: str, pattern: str) -> list[tuple[int, str]]:
    """Items under headings that match, without a place. Rows of a table and paragraphs count as items, the head of a table does not."""
    wanted, level, out, hit, bullet = re.compile(pattern, re.I), 0, [], False, r"\s*(?:[-*+]|\d+[.)]|\|)\s*(.*)"
    rows = notes.split("\n")
    for i, row in enumerate(rows):
        head = re.match(r"(#+)\s+(.*)", row) or re.match(r"()\s*\*\*(.+?)\*\*[:.]?\s*$", row)
        if head:
            depth = len(head.group(1)) or 7
            if wanted.search(head.group(2)):
                level, hit = depth, True
            elif depth <= level:
                level = 0
            continue
        item = re.match(bullet, row) or (i == 0 or not rows[i - 1].strip() or rows[i - 1][:1] == "#") and re.match(r"(.*)", row)
        end = next((j for j in range(i + 1, len(rows)) if not rows[j].strip() or rows[j][:1] == "#" or re.match(bullet, rows[j])), len(rows))
        whole = " ".join(rows[i:end])      # an item can run over several lines
        if level and item and len(WORD.findall(item.group(1))) >= 3 and not (LINE.search(whole) or TIME.search(whole) or LIST.search(whole)):
            if row.lstrip().startswith("|") and i + 1 < len(rows) and re.fullmatch(r"\s*\|[\s|:-]+\|?\s*", rows[i + 1]):
                continue
            nested = i + 1 < len(rows) and re.match(bullet, rows[i + 1]) and re.match(r"\s*", rows[i + 1]).end() > re.match(r"\s*", row).end()
            if not nested:   # a line that only opens a sub-list is not asked for a place
                out.append((i + 1, item.group(1).strip()))
    if not hit:
        raise ValueError(f"--need: no heading of the notes matches {pattern!r}")
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("notes")
    ap.add_argument("transcript")
    ap.add_argument("--by", choices=["lines", "paragraphs", "times"], help="what the places count (default: times when the notes hold more times than numbers, else lines)")
    ap.add_argument("--near", type=int, help="how far around a place still counts as covered (default: 0 lines, or 45 seconds)")
    ap.add_argument("--wide", type=int, default=30, help="a range of more lines than this is not counted (default: 30)")
    ap.add_argument("--min-words", type=int, help="shortest stretch to list, in words (default: a hundredth of the transcript, at least 20 and at most 80)")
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

    by = a.by or ("times" if len(time_places(notes)) > len(LINE.findall(notes)) else "lines")
    covered, outside, wide, loose, long = set(), [], [], set(), []
    if by == "times":
        pieces = spoken(lines)
        if all(until < 0 for *_, until in pieces):
            print("transcript_gaps.py: no line of the transcript opens with a time; use line numbers as places", file=sys.stderr)
            return 2
        near = 45 if a.near is None else a.near
        starts = [(p[0], p[2]) for p in pieces if p[2] >= 0]
        for (_, before), (row, now) in zip(starts, starts[1:]):
            if now < before - 60:
                print(f"note: at line {row} the clock goes back from {clock(before)} to {clock(now)}. If a second recording begins there, a time names two places; check each recording alone")
                break
        places, end, seen_at = time_places(notes), max(until for *_, until in pieces), []
        for lo, hi in places:
            if hi < lo or lo > end + 600:
                outside.append(f"{clock(lo)}-{clock(hi)}")
            elif hi - lo > 600:
                wide.append(f"{clock(lo)}-{clock(hi)}")
                loose.update(k for k, (_, _, since, until) in enumerate(pieces) if since <= hi and until >= lo)
            else:
                seen_at.append((lo - near, hi + near))
        joined: list[list[float]] = []
        for lo, hi in sorted(seen_at):
            if joined and lo <= joined[-1][1]:
                joined[-1][1] = max(joined[-1][1], hi)
            else:
                joined.append([lo, hi])
        for k, (_, _, since, until) in enumerate(pieces):
            j = bisect_right(joined, [until, float("inf")]) - 1      # the last stretch that begins before the piece ends
            if until >= 0 and j >= 0 and joined[j][1] >= since:
                covered.add(k)
    else:
        near = a.near or 0
        pieces = [(i, x) for i, x in enumerate((x for x in lines if by == "lines" or x.strip()), 1)]
        last, places, hits = len(pieces), line_places(notes), Counter()
        for lo, hi in places:
            if hi < lo or hi > last or lo < 1:
                outside.append(f"{lo}-{hi}" if hi != lo else str(lo))
            elif hi - lo > a.wide:
                wide.append(f"{lo}-{hi}")
                loose.update(range(lo - 1, hi))
            else:
                hits.update(range(max(1, lo - near) - 1, min(last, hi + near)))
        for k, n in sorted(hits.items()):
            if len(WORD.findall(pieces[k][1])) <= VOUCHED * n:
                covered.add(k)
            else:
                long.append(k)
    if not places or by != "times" and len(ROUND.findall(notes)) > len(places):
        some = ROUND.search(notes)
        aside = f"{len(ROUND.findall(notes))} numbers in round brackets, such as {some.group(0)}, are not taken for places, since they can mean something else. Line numbers need square ones" if some else ""
        if places:
            print(f"note: {aside}")
        else:
            print("transcript_gaps.py: the notes hold no place such as [118], [0:42:10] or (0:42:10), so there is nothing to compare" + (f". {aside}" if aside else ""), file=sys.stderr)
            return 2

    words = [len(WORD.findall(p[1])) for p in pieces]
    if a.min_words is None:      # a request takes thirty words; in a two-hour recording a list of all such places would not be read
        a.min_words = max(20, min(80, sum(words) // 100))
    skip = {k for k, p in enumerate(pieces) if any(lo <= p[0] <= hi for lo, hi in ignored)}
    gaps, run = [], []
    for k in range(len(pieces) + 1):
        if k < len(pieces) and k not in covered and k not in skip:
            run.append(k)
        elif run:
            size = sum(words[x] for x in run)
            if size >= a.min_words:
                full = [x for x in run if words[x]]
                gaps.append((size, full[0], full[-1]))
            run = []
    gaps.sort(key=lambda g: (-g[0], g[1]))

    total = sum(words) or 1
    seen = sum(words[k] for k in covered)
    print(f"{len(places)} places in the notes, counted by {by}, cover {100 * seen // total} % of the {total} words of the transcript"
          + (f"; {sum(words[k] for k in skip)} words left out on purpose" if skip else ""))
    if outside:
        print(f"outside the transcript, so wrong or meant for another file: {', '.join(dict.fromkeys(outside))}")
    if wide:
        print(f"too wide to count as read closely: {', '.join(dict.fromkeys(wide))}")
    if long:
        print(f"longer than {VOUCHED} words for each place that names it, so not counted as read to its end: line " + ", ".join(f"{pieces[k][0]} ({words[k]} words)" for k in long[:8])
              + (f" and {len(long) - 8} more" if len(long) > 8 else ""))
    if gaps:
        print(f"\n{len(gaps)} stretches of {a.min_words} words or more that no place falls in, {100 * sum(g[0] for g in gaps) // total} % of the words, longest first:")
        for size, lo, hi in gaps:
            opening = " ".join(" ".join(pieces[k][1] for k in range(lo, hi + 1) if words[k] >= 4).split())[:110]
            at = f", {clock(pieces[lo][2])}" if by == "times" and pieces[lo][2] >= 0 else ""
            print(f"  lines {pieces[lo][0]}-{pieces[hi][0]}{at}  {size} words{' (mostly in a wide range)' if 2 * len(loose & set(range(lo, hi + 1))) > hi - lo else ''}  {opening} ...")
        for size, lo, hi in gaps[:a.show]:
            print(f"\n--- lines {pieces[lo][0]}-{pieces[hi][0]}")
            rows: dict[int, list[str]] = {}
            for k in range(lo, hi + 1):
                if pieces[k][1].strip():
                    rows.setdefault(pieces[k][0], []).append(pieces[k][1].strip())
            print("\n".join(f"{i}  {' '.join(text)}" for i, text in rows.items()))
        if by == "times":
            print(f"\nA time covers {near} seconds on either side. For a long turn that was read to its end, give a range, such as [0:42:10]-[0:44:05].")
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
