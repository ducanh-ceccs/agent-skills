#!/usr/bin/env python3
# /// script
# dependencies = ["python-pptx==1.0.2"]
# ///
"""The titles of a .pptx deck in order, or what changed between two versions of it.

    uv run decks.py talk.pptx                 position, title, words on the slide; hidden slides are marked
    uv run decks.py before.pptx after.pptx    slides moved, gone, new, hidden; numbers and notes that changed; old numbers still standing
    python3 decks.py ...                      when python-pptx is installed

Slides are matched by their words and pictures, so one rewritten from top to bottom shows as gone and new. An exported deck often has no title placeholders: then the title is the largest text near the top, marked "?".
Not seen: words inside pictures, colours, positions. Look at the rendered slides for those.
"""
import hashlib
import re
import sys

try:
    from pptx import Presentation
    from pptx.oxml.ns import qn
    from pptx.util import Emu
except ImportError:
    print("NOTHING WAS LOOKED AT: python-pptx is not here. `uv run` instead of python3 fetches it, or: pip install python-pptx", file=sys.stderr)
    raise SystemExit(2)

MC, MATH = "{http://schemas.openxmlformats.org/markup-compatibility/2006}Choice", "{http://schemas.openxmlformats.org/officeDocument/2006/math}t"


def boxes(shapes):
    for s in shapes:
        if s.shape_type == 6:                                    # a group
            yield from boxes(s.shapes)
        elif s.has_text_frame and s.text_frame.text.strip():
            sizes = [r.font.size for p in s.text_frame.paragraphs for r in p.runs if r.font.size]
            yield s.top or Emu(0), max(sizes, default=0), " ".join(s.text_frame.text.split())
        elif getattr(s, "has_table", False) and s.has_table:
            yield s.top, 0, " | ".join(" ".join(c.text.split()) for r in s.table.rows for c in r.cells)
        elif getattr(s, "has_chart", False) and s.has_chart:
            yield s.top, 0, "chart: " + " ".join(f"{x.name} {list(p.categories)} {list(x.values)}" for p in s.chart.plots for x in p.series)
        elif s._element.tag == qn("p:graphicFrame"):
            yield s.top or Emu(0), 0, "[a diagram or object that this program cannot read]"


def slides(path):
    deck, out = Presentation(path), []
    for n, s in enumerate(deck.slides, 1):
        b = list(boxes(s.shapes))
        for box in s._element.iter(MC):                          # a box with an equation: python-pptx passes over all of it
            text = " ".join("".join(t.text or "" for t in box.iter(qn("a:t"), MATH)).split())
            b += [(Emu(deck.slide_height), 0, text)] if text else []
        top = [x for x in b if x[0] < deck.slide_height * 0.3 and len(x[2]) > 3]
        t = s.shapes.title
        title = " ".join(t.text_frame.text.split()) if t is not None and t.text_frame.text.strip() else "? " + max(top, key=lambda x: x[1])[2] if top else "(no title)"
        out.append(dict(n=n, shown=s._element.get("show") != "0", title=title[:110], text="\n".join(x[2] for x in b),
                        notes=" ".join(s.notes_slide.notes_text_frame.text.split()) if s.has_notes_slide and s.notes_slide.notes_text_frame else "",
                        pictures=sorted(hashlib.sha1(s.part.related_part(x.get(qn("r:embed"))).blob).hexdigest() for x in s._element.iter(qn("a:blip")) if x.get(qn("r:embed")))))
    return out


def words(s):
    return set(re.findall(r"\w{3,}", (s["title"] + " " + s["text"]).lower())) | set(s["pictures"])


def numbers(text):
    return set(re.findall(r"\d[\d.,]*\d|\d", text))


def compare(a, b):
    W = {id(s): words(s) for s in a + b}
    near = sorted(((len(W[id(x)] & W[id(y)]) / (len(W[id(x)] | W[id(y)]) or 1) + (x["title"] == y["title"]), x["n"], y["n"]) for x in a for y in b), reverse=True)
    pair, taken = {}, set()
    for r, i, j in near:
        if r > 0.3 and i not in pair and j not in taken:
            pair[i] = j
            taken.add(j)
    A, B = {s["n"]: s for s in a}, {s["n"]: s for s in b}
    for i, s in A.items():
        if i not in pair and s["shown"]:
            print(f"GONE     {i:3}         {s['title']}")
    for j, s in B.items():
        if j not in taken and s["shown"]:
            print(f"NEW            {j:3}   {s['title']}")
    kept = [i for i in sorted(pair) if A[i]["shown"] and B[pair[i]]["shown"]]
    best = []                                                  # the longest run of slides that kept their order; the others moved
    for i in kept:
        best.append(max((r for r in best if pair[r[-1]] < pair[i]), key=len, default=[]) + [i])
    still = set(max(best, key=len, default=[]))
    for i in kept:
        if i not in still:
            print(f"MOVED    {i:3} -> {pair[i]:3}  {A[i]['title']}")
    for i, j in sorted(pair.items()):
        x, y, what = A[i], B[j], []
        if x["shown"] != y["shown"]:
            print(f"{'HIDDEN  ' if x['shown'] else 'SHOWN   '} {i:3} -> {j:3}  {y['title']}")
        if not y["shown"]:
            continue
        if x["title"] != y["title"]:
            what.append(f"title was: {x['title']}")
        gone, new = numbers(x["text"]) - numbers(y["text"]), numbers(y["text"]) - numbers(x["text"])
        if gone or new:
            what.append(f"numbers gone {sorted(gone)} new {sorted(new)}")
        for n in sorted(gone):
            if len(re.sub(r"\D", "", n)) > 2:
                where = [f"{s['n']} {part}" for s in b if s["shown"] for part in ("text", "notes") if n in numbers(s[part])]
                what += [f"{n} still stands on {', '.join(where)}"] if where else []
            else:                                              # too short to look for alone, so only as a percentage
                share = rf"(?<![\d.,]){re.escape(n)}\s?%"
                where = [f"{s['n']} {part}" for s in b if s["shown"] for part in ("text", "notes") if re.search(share, s[part])] if re.search(share, x["text"]) else []
                what += [f"{n} % still stands on {', '.join(where)}"] if where else [f"{n} was not looked for on other slides, it is too short"]
        if x["pictures"] != y["pictures"]:
            what.append("another picture")
        if x["text"] != y["text"] and not what:
            what.append("words, or the sign or the place of a number")
        if x["notes"] != y["notes"]:
            what.append("notes changed")
        elif what and x["notes"]:
            what.append("NOTES AS BEFORE")
        if what:
            print(f"CHANGED  {i:3} -> {j:3}  {y['title']}\n" + "\n".join(f"                    {w}" for w in what))
    if len(pair) == len(a) == len(b) and all(x["text"] == y["text"] and x["notes"] == y["notes"] and x["pictures"] == y["pictures"] and x["n"] == y["n"] for x, y in zip(a, b)):
        print("The same words, numbers, pictures and notes on every slide. Not compared: layout, diagrams, and the x values of scatter charts.")
    for s in b:
        for m in re.finditer(r"(?i)[^.\n]*\b(?:(?:next|previous|last) slide|slide \d+|slide (?:sau|trước))\b[^.\n]*", s["text"] + "\n" + s["notes"]):
            if s["shown"]:
                print(f"POINTS TO A SLIDE  {s['n']}: {m.group(0).strip()[:120]}")


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3) or sys.argv[1] in ("-h", "--help"):
        raise SystemExit(__doc__)
    decks = [slides(f) for f in sys.argv[1:]]
    if len(decks) == 2:
        compare(*decks)
    else:
        for s in decks[0]:
            print(f"{s['n']:3} {'' if s['shown'] else '(hidden) '}{s['title']}  [{len(s['text'].split())} words]")
