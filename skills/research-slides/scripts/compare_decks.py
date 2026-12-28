#!/usr/bin/env python3
"""Compare two versions of a deck: what moved, what went, and what in the rest still leans on it.

    compare_decks.py before.pptx after.pptx
    compare_decks.py before.tex after.tex           LaTeX Beamer sources work too
    compare_decks.py before.pptx after.pptx --all

Use it after shortening or reordering a deck, or when someone else has worked on it, and before telling
people what changed. It prints, leaving out any part with nothing in it:

  1. slides moved, dropped, added, hidden and shown again, and titles reworded (before and after)
  2. slides whose words or numbers changed while the speaker notes stayed as they were
  3. numbers that changed on a slide or in its notes, before and after, and the slides and notes where the old one
     still stands. 3,400, 3400 and 3.400 are one number. A year, or a number under 100, stands in many places by
     chance, so it is looked for only beside the same word
     Changes inside charts, tables, pictures and notes are taken from slidediff (MIT, `pip install slidediff`) when
     it is installed; without it a line says that they were not compared
  4. what only the slides that went had: comments, notes, pictures, words the listeners met there first
     and that later slides still use, and names whose explanation is gone
  5. words elsewhere that point at a slide ("slide 12", "next slide", "as shown earlier", "slide trước")
     where the slide they point at has moved, gone or has a new neighbour
  6. slide numbers typed by hand that no longer run in order
  7. new neighbours: pairs of slides that now follow each other and did not before. Say the step between
     them aloud
  8. slides that list others (outline, questions, summary, conclusion), to be read again by hand

Slides are matched by title, words and pictures, since exported files carry no lasting name for a slide.
A slide that was rewritten from top to bottom therefore shows as one dropped and one added.
"Shown" means not hidden; a slide that is now hidden counts as gone for the listeners.

What it cannot tell you: whether the new order is better, whether a dropped slide deserved to go,
whether a sentence without a pointing word ("the three groups") still has its groups before it, or
anything that stands inside a picture. Of a chart it says at most that something in it changed. An old number that still stands somewhere may be right there, and a
word found under 4 can be harmless. Pictures are compared as
files, so a chart that was redrawn counts as another picture. Titles in exported decks are guesses,
as in deck_outline.py, whose reader is used here. For pixel differences use a visual comparison tool.

The status is 0, or 1 with --strict when a shown slide moved, went or was hidden, when an old number still
stands somewhere, or when anything is found under 4 to 6. A file that cannot be read ends with a message and status 2. Nothing is written.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from collections import Counter
from difflib import SequenceMatcher
from itertools import zip_longest
from pathlib import Path
from typing import NamedTuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
from deck_outline import load, ranges  # noqa: E402

SAME = 0.45         # two slides less alike than this are not the same slide
LISTS = re.compile(r"\b(?:outline|contents|executive summary|questions?|conclusions?|takeaways?)\b|^\W*(?:\w+\W+){0,2}(?:agenda|overview|summary|storyline|findings|roadmap)\W*$|mục lục|tóm tắt|câu hỏi|kết luận", re.I)
NUMBERED = re.compile(r"\b(?:slides?|page|trang)\s+(\d{1,3}[a-z]?)\b", re.I)
BESIDE = re.compile(r"\b(?:next|previous|preceding|last|following)\s+(?:slides?|figures?|charts?|tables?|parts?|sections?)\b|\b(?:slide|trang|hình|bảng)\s+(?:trước|sau|kế|tiếp theo)\b", re.I)
SOMEWHERE = re.compile(r"\b(?:as (?:we )?(?:saw|seen|shown|discussed|explained)|(?:shown|seen|discussed|explained|taken up|come back|return)\s+(?:\w+\s+)?(?:earlier|before|later)|we (?:will|shall) (?:see|come back|return|show)|(?:results|slides|charts) that follow)\b"
                       r"|như (?:đã|vừa) (?:thấy|nói|trình bày)|sẽ (?:thấy|trình bày|quay lại)|\bphần (?:trước|sau)\b", re.I)
WORD = re.compile(r"[^\W\d_][\w'’-]*")
NAME = re.compile(r"\b(?=[\w-]*[A-Z][\w-]*[A-Z])[A-Za-z][\w-]+\b")
COMMON = set("and are but can for has how its new not now one our out the two was who why about above after again also among because been before being below between both could different does during each either every first "
             "from have having here into just less like made many more most much only other over same should since some such than that their them "
             "then there these they this those three through under until used using very were what when where which while will with within without would your "
             "không được trong những một của cho các với này khi như nhưng hoặc theo thì còn đang trên dưới".split())


AMOUNT = re.compile(r"(?:(?<![\w.,/])[-\u2212])?(?<![\w.,/])(?:\d{1,3}(?:[.,\u00a0\u202f]\d{3})+|\d+)(?:[.,]\d+)?(?![.,]?\d)(?![^\W\d_]+\d)(?:\s?%)?")


class Piece(NamedTuple):
    """A word or a number of a text: what it is compared by, its place, and whether it is a number."""
    key: str
    start: int
    end: int
    number: bool


def pieces(text: str) -> list[Piece]:
    text = NUMBERED.sub(lambda m: re.sub(r"\d", " ", m.group()), text)         # "slide 12" is a pointer and no amount
    out = []
    for m in re.finditer(f"({AMOUNT.pattern})|{WORD.pattern}", text):
        key = m.group().lower()
        if m.group(1):
            key = re.sub(r"[\s%]", "", key.replace("\u2212", "-"))
            whole = re.fullmatch(r"-?[1-9]\d{0,2}(?:[.,]\d{3})+|-?\d+", key)
            front, _, back = (key, "", "") if whole else key.replace(",", ".").rpartition(".")
            key = re.sub(r"[.,]", "", front) + ("." + back.rstrip("0") if back.rstrip("0") else "") + ("%" if "%" in m.group() else "")
        out.append(Piece(key, m.start(), m.end(), bool(m.group(1))))
    return out


def replaced(old: list[Piece], new: list[Piece]) -> list[tuple[Piece, Piece | None]]:
    """Numbers of the old text that are gone from the new one, each with the number that stands in its place, if any."""
    lost, came = (Counter(p.key for p in a if p.number) - Counter(p.key for p in b if p.number) for a, b in ((old, new), (new, old)))
    out = []
    for kind, i, j, k, m in SequenceMatcher(None, [p.key for p in old], [p.key for p in new], autojunk=False).get_opcodes():
        if kind != "equal":
            gone, instead = ([p for p in side if p.number and count[p.key] > 0] for side, count in ((old[i:j], lost), (new[k:m], came)))
            out += [(a, b) for a, b in zip_longest(gone, instead) if a]
    return out


def beside(all_of: list[Piece], p: Piece) -> set[str]:
    """The words right before and after a number, to tell 12 stops from 12 months."""
    k = all_of.index(p)
    return {q.key for q in all_of[max(0, k - 1):k] + all_of[k + 1:k + 2] if not q.number and len(q.key) > 2 and q.key not in COMMON}


def telling(key: str) -> bool:
    """False for a year and for a whole number under 100, which stand in many places by chance."""
    return "%" in key or "." in key or len(key.strip("-")) > 2 and not re.fullmatch(r"(?:19|20)\d\d", key)


def tokens(s: dict) -> Counter:
    return Counter(w.lower() for w in WORD.findall(s["title"] + " " + s["text"]))


def alike(a: Counter, b: Counter) -> float:
    if not a and not b:
        return 0.0
    return 2 * sum((a & b).values()) / (sum(a.values()) + sum(b.values()))


def match(old: list[dict], new: list[dict]) -> dict[int, int]:
    """Old position to new position, best pairs first. Positions start at 1."""
    a, b = [tokens(s) for s in old], [tokens(s) for s in new]
    ta, tb = [Counter(w.lower() for w in WORD.findall(s["title"])) for s in old], [Counter(w.lower() for w in WORD.findall(s["title"])) for s in new]
    often = Counter(f for s in old for f in s["files"])
    logos = {f for f, n in often.items() if n > max(2, len(old) / 4)}
    pairs = []
    for i, s in enumerate(old):
        for j, t in enumerate(new):
            title, words = alike(ta[i], tb[j]), alike(a[i], b[j])
            fa, fb = s["files"] - logos, t["files"] - logos
            score = 0.35 * title + 0.65 * words
            if fa and fb:
                score = 0.8 * score + 0.2 * len(fa & fb) / len(fa | fb)
            if not a[i] and not b[j]:
                score = float(bool(fa) and fa == fb)
            if score >= SAME:
                # Of two equally good partners the visible one, then the one nearer in place, is taken.
                pairs.append((-round(score, 3), s["hidden"] != t["hidden"], abs(i / len(old) - j / len(new)), i + 1, j + 1))
    found: dict[int, int] = {}
    taken: set[int] = set()
    for *_, i, j in sorted(pairs):
        if i not in found and j not in taken:
            found[i] = j
            taken.add(j)
    return found


def moved(pairs: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """The fewest pairs that have to move so that the others keep their order."""
    best: list[tuple[int, int | None]] = []
    for k, (_, j) in enumerate(pairs):
        before = [(best[m][0], m) for m in range(k) if pairs[m][1] < j]
        length, prev = max(before, key=lambda x: (x[0], x[1]), default=(0, None))
        best.append((length + 1, prev))
    keep, k = set(), max(range(len(best)), key=lambda m: best[m][0], default=None)
    while k is not None:
        keep.add(k)
        k = best[k][1]
    return [p for m, p in enumerate(pairs) if m not in keep]


def explains(name: str, text: str) -> str:
    """The words around the place where a text seems to say what a name means, or nothing."""
    n = re.escape(name)
    m = re.search(rf"\w[^.\n]{{3,60}}\({n}\)|(?<!\w){n}\s*(?:\([a-z][^)]{{3,}}\)|[=:]\s*\w|(?:is|are|means?|stands for|measures?|là|nghĩa là)\s)[^.\n]{{0,60}}", text)
    return " ".join(m.group().split()) if m else ""


def around(text: str, m: re.Match, span: int = 55) -> str:
    a, b = max(0, m.start() - span), min(len(text), m.end() + span)
    return ("..." if a else "") + " ".join(text[a:b].split()) + ("..." if b < len(text) else "")


def marked(text: str, p: Piece, span: int = 45) -> str:
    a, b = max(0, p.start - span), min(len(text), p.end + span)
    return ("..." if a else "") + " ".join((text[a:p.start] + ">>" + text[p.start:p.end] + "<<" + text[p.end:b]).split()) + ("..." if b < len(text) else "")


def short(title: str, n: int = 95) -> str:
    return (title[:n - 3] + "...") if len(title) > n else (title or "(no title)")


def terms(s: dict) -> set[str]:
    """What a listener may meet here as a term: a name in capitals, two words side by side in the title or twice on the slide."""
    text = s["title"] + "\n" + s["text"]
    found, pairs = {w.lower() for w in NAME.findall(text)} - COMMON, Counter()
    for line in re.split(r"[\n.,;:()|]", text.lower()):
        words = line.split()
        pairs.update(f"{v} {w}" for v, w in zip(words, words[1:]) if all(WORD.fullmatch(x) and len(x) > 3 and x not in COMMON for x in (v, w)))
    title = " ".join(s["title"].lower().split())
    return found | {t for t, n in pairs.items() if n > 1 or t in title}


def section(name: str, lines: list[str], limit: int | None = None) -> int:
    if lines:
        print(f"\n{name}")
        for line in lines[:limit]:
            print("  " + line)
        if limit and len(lines) > limit:
            print(f"  ... and {len(lines) - limit} more, with --all")
    return len(lines)


def inside(before: str, after: str) -> list[str]:
    """Changes in charts, tables, pictures and notes, from slidediff (MIT) when it is installed. This program does not read them."""
    tool = shutil.which("slidediff")
    if not tool or not (before.lower().endswith(".pptx") and after.lower().endswith(".pptx")):
        return ["not compared: charts, table cells, swapped pictures (slidediff is not installed: pip install slidediff)"] if not tool else []
    try:
        run = subprocess.run([tool, before, after, "--json", "-"], capture_output=True, text=True, timeout=120)
        slides = json.loads(run.stdout[run.stdout.index("{"):])["slides"]
    except (OSError, ValueError, KeyError, subprocess.TimeoutExpired) as e:
        return [f"not compared: slidediff did not answer ({type(e).__name__})"]
    parts = {"chart_diffs": "chart", "table_diffs": "table", "media_changes": "picture", "notes_diffs": "notes", "comment_changes": "comments"}
    out = []
    for s in slides:
        found = [name for key, name in parts.items() if any(x.get("kind") not in ("equal", "unchanged") for x in s.get(key) or [])]
        if found and s["old_index"] and s["new_index"]:
            out.append(f"{s['new_index']}  {short(s['new_title'], 60)}: {', '.join(found)}")
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("before")
    ap.add_argument("after")
    ap.add_argument("--all", action="store_true", help="long lists in full, and pointers whose target did not move")
    ap.add_argument("--strict", action="store_true", help="status 1 when something needs a look (see above)")
    a = ap.parse_args()
    old, new = load(a.before), load(a.after)
    to = match(old, new)
    back = {j: i for i, j in to.items()}
    O, N = (lambda i: old[i - 1]), (lambda j: new[j - 1])
    print(f"before: {len(old)} slides ({sum(s['hidden'] for s in old)} hidden)    after: {len(new)} slides ({sum(s['hidden'] for s in new)} hidden)")
    print("Numbers are positions counting hidden slides.")

    limit = None if a.all else 30

    # 1. What happened to each slide.
    seen_both = [(i, j) for i, j in sorted(to.items()) if not O(i)["hidden"] and not N(j)["hidden"]]
    shifted = moved(seen_both)
    dropped = [i for i in range(1, len(old) + 1) if i not in to]
    added = [j for j in range(1, len(new) + 1) if j not in back]
    hid = [(i, j) for i, j in sorted(to.items()) if N(j)["hidden"] and not O(i)["hidden"]]
    showed = [(i, j) for i, j in sorted(to.items()) if O(i)["hidden"] and not N(j)["hidden"]]
    gone = [i for i in dropped if not O(i)["hidden"]] + [i for i, _ in hid]

    def held(i: int) -> str:
        s = O(i)
        bits = ["was hidden"] * s["hidden"] + [f"{s['comments']} comments"] * bool(s["comments"]) + [f"{len(s['notes'].split())} words of notes"] * bool(s["notes"])
        return f"  [{', '.join(bits)}]" if bits else ""

    look = section("MOVED (shown slides, the fewest that explain the new order)", [f"{i} -> {j}  {short(N(j)['title'])}" for i, j in shifted])
    look += section("DROPPED", [f"{i}  {short(O(i)['title'])}{held(i)}" for i in dropped if a.all or not O(i)["hidden"]])
    unseen = sum(O(i)["hidden"] for i in dropped)
    if unseen and not a.all:
        print(f"\n  {unseen} slides that were already hidden are dropped as well, listed with --all")
    look += section("NOW HIDDEN", [f"{i} -> {j}  {short(N(j)['title'])}{held(i)}" for i, j in hid])
    section("SHOWN AGAIN", [f"{i} -> {j}  {short(N(j)['title'])}" for i, j in showed])
    section("ADDED", [f"{j}  {short(N(j)['title'])}" + ("  [hidden]" if N(j)["hidden"] else "") for j in added])
    section("TITLE CHANGED", [f"{i} -> {j}  {O(i)['title']}\n        now: {N(j)['title']}" for i, j in sorted(to.items())
                              if " ".join(O(i)["title"].lower().split()) != " ".join(N(j)["title"].lower().split()) and not (O(i)["hidden"] and N(j)["hidden"])])

    # 2. Words or numbers changed, notes not.
    keys = lambda text: [p.key for p in pieces(text)]
    edited = [j for i, j in seen_both if keys(O(i)["text"]) != keys(N(j)["text"])]
    stale = [j for i, j in seen_both if j in edited and N(j)["notes"] and N(j)["notes"] == O(i)["notes"]]
    section("SLIDE CHANGED, NOTES NOT", [ranges(sorted(stale))] if stale else [])

    # 3. Numbers that changed, and where the old one still stands.
    everywhere = [(n, where, s[part], pieces(s[part])) for n, s in enumerate(new, 1) if not s["hidden"] for where, part in (("slide", "text"), ("notes", "notes"))]
    lines = []
    for i, j in sorted(to.items(), key=lambda x: x[1]):
        for where, part in (("slide", "text"), ("notes", "notes")):
            was, now = O(i)[part], N(j)[part]
            old_pieces, went = pieces(was), []
            for x, y in replaced(old_pieces, pieces(now)) if was and now and not N(j)["hidden"] else []:
                raw = was[x.start:x.end]
                if not y:
                    went.append(raw)    # a sentence that went makes no other place wrong
                    continue
                lines.append(f"{j}, {where}: {raw} -> {now[y.start:y.end]}")
                left = [(n, w, t, q) for n, w, t, all_of in everywhere for q in all_of if q.number and q.key == x.key
                        and (telling(x.key) or beside(all_of, q) & beside(old_pieces, x))]
                for n, w, t, q in left[:None if a.all else 4]:
                    lines.append(f'     still {t[q.start:q.end]} on {n}, {w}: "{marked(t, q)}"')
                if len(left) > 4 and not a.all:
                    lines.append(f"     ... and in {len(left) - 4} more places, with --all")
                look += len(left)
            if went:
                lines.append(f"{j}, {where}: {', '.join(went)} gone")
    section("NUMBERS CHANGED", lines, limit)

    section("CHANGED INSIDE (details: slidediff before.pptx after.pptx)", inside(a.before, a.after), limit)

    # 4. What only the slides that went had.
    kept_pics = {f for s in new if not s["hidden"] for f in s["files"]}
    shown_old = [(n, s) for n, s in enumerate(old, 1) if not s["hidden"]]
    shown_new = [(n, s) for n, s in enumerate(new, 1) if not s["hidden"]]
    first: dict[str, int] = {}
    for n, s in shown_old:
        for w in terms(s):
            first.setdefault(w, n)
    names_old = {n: s["title"] + "\n" + s["text"] for n, s in shown_old}
    names_new = {n: s["title"] + "\n" + s["text"] for n, s in shown_new}
    low_new = {n: t.lower() for n, t in names_new.items()}
    lines = []
    for i in gone:
        s, mine = O(i), []
        if s["comments"]:
            mine.append(f"{s['comments']} comments anchored to it")
        lost = s["files"] - kept_pics
        if lost:
            mine.append(f"{len(lost)} picture{'s' * (len(lost) > 1)} shown nowhere else")
        for name in sorted(set(NAME.findall(names_old[i]))):
            said = explains(name, names_old[i])
            still = [n for n, t in names_new.items() if re.search(rf"(?<!\w){re.escape(name)}(?!\w)", t)]
            if said and still and not any(explains(name, t) for t in names_new.values()):
                mine.append(f'{name} is explained only here ("{short(said, 80)}") and still used on {ranges(still)}')
        words = []
        for w in terms(s):
            on = [n for n, t in low_new.items() if first.get(w) == i and re.search(rf"(?<!\w){re.escape(w)}(?!\w)", t)]
            if on:
                words.append((w, on))
        words = [(w, on) for w, on in words if not any(w != v and w in v.split() and on == more for v, more in words)]
        words.sort(key=lambda x: (" " not in x[0], -len(x[1]), x[0]))
        if words:
            mine.append("first met here and still used: " + "; ".join(f"{w} ({ranges(on)})" for w, on in words[:5]))
        if mine:
            lines.append(f"{i}  {short(s['title'], 70)}")
            lines += ["     " + m for m in mine]
    look += section("ONLY THE SLIDES THAT WENT HAD", lines)

    # 5. Words that point at a slide.
    order_old, order_new = [n for n, _ in shown_old], [n for n, _ in shown_new]
    beside_old = {n: (order_old[k - 1] if k else 0, order_old[k + 1] if k + 1 < len(order_old) else 0) for k, n in enumerate(order_old)}
    beside_new = {n: (order_new[k - 1] if k else 0, order_new[k + 1] if k + 1 < len(order_new) else 0) for k, n in enumerate(order_new)}
    changed = bool(shifted or gone or added or showed)
    typed_old = {s["typed"]: n for n, s in enumerate(old, 1) if s["typed"]}

    def new_side(j: int, side: int) -> bool:
        i = back.get(j)
        if i is None or i not in beside_old:
            return True
        return to.get(beside_old[i][side], 0) != beside_new[j][side]

    lines, vague = [], []
    for j, s in shown_new:
        for where, text in (("slide", s["text"]), ("notes", s["notes"])):
            for m in NUMBERED.finditer(text):
                number = m.group(1)
                i = typed_old.get(number, 0 if typed_old or not number.isdigit() else int(number))
                t = to.get(i)
                if 1 <= i <= len(old):
                    now = "gone" if t is None else "hidden now" if N(t)["hidden"] else f"now at {t}" if t != i else ""
                    if now or a.all:
                        lines.append(f'{j}, {where}: "{around(text, m)}"  <- was {short(O(i)["title"], 50)}: {now or "same place"}')
                else:
                    lines.append(f'{j}, {where}: "{around(text, m)}"  <- there was no slide with that number')
            for m in BESIDE.finditer(text):
                ahead = bool(re.search(r"next|following|sau|kế|tiếp", m.group(), re.I))
                if new_side(j, int(ahead)) or a.all:
                    k = beside_new[j][int(ahead)]
                    lines.append(f'{j}, {where}: "{around(text, m)}"  <- the {"next" if ahead else "previous"} slide is {"now " if new_side(j, int(ahead)) else "still "}{short(N(k)["title"], 50) if k else "none"}')
            if changed or a.all:
                vague += [f'{j}, {where}: "{around(text, m)}"' for m in SOMEWHERE.finditer(text)]
    for group in (lines, vague):
        group.sort(key=lambda line: line.split(":")[0].endswith("notes"))   # what the room sees first
    look += section("POINTERS TO FOLLOW", lines, limit)
    look += section("LOOKS AHEAD OR BACK: STILL TRUE?", vague, limit)

    # 6. Numbers typed by hand.
    typed = [(n, int(s["typed"])) for n, s in shown_new if s["typed"]]
    wrong = [(n, t) for k, (n, t) in enumerate(typed) if (k and t <= typed[k - 1][1]) or (k + 1 < len(typed) and t >= typed[k + 1][1])]
    look += section("SLIDE NUMBERS TYPED BY HAND AND OUT OF ORDER", ["at position " + ", ".join(f"{n} stands {t}" for n, t in wrong)] if wrong else [])

    # 7. New neighbours, 8. lists.
    joins = []
    for p, q in zip(order_new, order_new[1:]):
        i = back.get(p)
        if changed and not (p in added and q in added) and (i is None or i not in beside_old or to.get(beside_old[i][1]) != q):
            joins.append(f"{p} {short(N(p)['title'], 62)}  =>  {q} {short(N(q)['title'], 62)}")
    section("NEW NEIGHBOURS: SAY THE STEP ALOUD", joins, limit)
    lists = [f"{n}  {short(s['title'])}" for n, s in shown_new if LISTS.search(s["title"])]
    section("LISTS TO READ AGAIN AGAINST THE NEW ORDER", lists if changed else [])
    if not (changed or look or stale):
        print("\nSame slides in the same order" + (f", with words changed on {ranges(sorted(edited))}" if edited else "") + ", and nothing that points elsewhere needs a look.")
    print("\nNot checked: whether the new order is better, words and numbers inside pictures and charts, and references without a pointing word. Read the titles in order (deck_outline.py) and say the talk once.")
    return int(a.strict and look > 0)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")     # a pipe on Windows is not, and would stop at the first letter it lacks
    raise SystemExit(main())
