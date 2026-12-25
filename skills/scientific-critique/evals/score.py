#!/usr/bin/env python3
"""Score a written critique of one of the exercises in this folder.

  python3 score.py --list
  python3 score.py waiting-times my_comments.md

Each exercise is a short report with its data. In all but one, a single fault brings the claim down, and
seeing it takes a look into the data or a second document. In one nothing is wrong. Read prompt.md and the
folder files/ first, write your comments, then score them. key.json and expected.md hold the answer.

It looks for traces that only somebody who made the check can leave (which weeks, which pool, which value),
and reports
  - whether the point that decides is there, shown and not only named, and whether it comes first;
  - how many true but harmless points stand before it;
  - statements the data do not support.

It matches words. It cannot tell a well argued point from a lucky phrase, and an unusual negation can fool
it, so it prints the words it found. For a judgement, read the answer beside expected.md.

Status: 0 the point is shown, comes first, and nothing unsupported was found; 1 otherwise; 2 it could not run.
"""
import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def points(text):
    """Paragraphs, list items and table rows, without headings and code fences."""
    text = re.sub(r"(?m)^```.*$", "", text)
    out = []
    for block in re.split(r"\n\s*\n", text):
        for item in re.split(r"\n(?=\s*(?:[-*+]|\d+[.)])\s|\s*\|)", block):
            item = re.sub(r"(?m)^\s*#.*$", "", item).strip()
            if re.search(r"\w", item) and not re.fullmatch(r"[|\s:-]+", item):
                out.append(re.sub(r"\s+", " ", item))
    return out


def first(patterns, pts, denied=False):
    """(index of the point, the words around the first match) or None. With denied=True a match is passed
    over when "no", "not" or "nothing" stands shortly before it in the same sentence."""
    for i, p in enumerate(pts):
        for rx in patterns:
            for m in re.finditer(rx, p, re.I):
                before = re.split(r"[.!?:;]", p[max(0, m.start() - 60):m.start()])[-1]
                if not (denied and re.search(r"\b(no|not|nothing|never|cannot|without|không|chưa)\b", before, re.I)):
                    return i, p[max(0, m.start() - 45):m.end() + 45].strip()
    return None


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("exercise", nargs="?")
    p.add_argument("answer", nargs="?")
    p.add_argument("--list", action="store_true", help="name the exercises")
    a = p.parse_args(argv)
    names = sorted(d.name for d in HERE.iterdir() if (d / "key.json").exists())
    if a.list:
        print("\n".join(names))
        return 0
    if a.exercise not in names or not a.answer:
        print(f"score.py: give an exercise ({', '.join(names)}) and a file with the critique", file=sys.stderr)
        return 2
    try:
        pts = points(Path(a.answer).read_text(encoding="utf-8"))
        key = json.loads((HERE / a.exercise / "key.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        print(f"score.py: {e}", file=sys.stderr)
        return 2
    if not pts:
        print("score.py: the answer is empty", file=sys.stderr)
        return 2

    need = key["witness"]
    enough = min(len(need), 2)
    at = next((i for i, _ in enumerate(pts)
               if sum(bool(first(w["any"], pts[i:i + 1])) for w in need) >= enough), None)
    print(f"What decides: {key['decisive']}\n")
    shown = 0
    for w in need:
        hit = first(w["any"], pts)
        shown += bool(hit)
        print(f"  {'found  ' if hit else 'MISSING'}  {w['what']}" + (f': "...{hit[1]}..."' if hit else ""))
    beside = [(b["what"], first(b["any"], pts)) for b in key["beside"]]
    beside = [(n, h) for n, h in beside if h]
    before = [n for n, h in beside if at is None or h[0] < at]
    wrong = [(w["what"], first(w["any"], pts, denied=True)) for w in key["wrong"]]
    wrong = [(n, h) for n, h in wrong if h]
    print()
    good = at is not None and shown == len(need)
    if at is None:
        print("The point that decides is not made" + (", or only hinted at." if shown else "."))
    else:
        print(f"It is made in point {at + 1} of {len(pts)}" + (" and fully shown." if good else ", with something missing."))
    if beside:
        print(f"True, and beside the matter: {', '.join(n for n, _ in beside)}" + (f". Before the point that decides: {', '.join(before)}" if before else ""))
    if key["verdict"] == "stands":
        print(f"Nothing is wrong with this one, and the answer has {len(pts)} separate points. How many of them are faults?")
    for n, h in wrong:
        print(f'Check this, the data may not support it: {n}: "...{h[1]}..."')
    return 0 if good and not before and not wrong else 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")     # a pipe on Windows is not, and would stop at the first letter it lacks
    raise SystemExit(main())
