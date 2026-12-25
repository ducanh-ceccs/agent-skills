#!/usr/bin/env python3
"""Print the titles of a .pptx in order, so they can be read as the argument, and flag what stands out.

    deck_outline.py talk.pptx
    deck_outline.py talk.pptx --max-words 60 --strict
    deck_outline.py talk.pptx --no-guess

For each slide: its number, its title and the number of words on it.

Where the title comes from. A slide made in a presentation program has a title placeholder, and that is
what is printed. Decks exported from a web editor or written by a program often have none: the title is
an ordinary text box. Then the line shows a guess, marked "(guess)": of the short texts at the top of
the slide, the one in the largest type (a small label above a headline is passed over). When no position
is stored, the first short text is taken. A guess can be wrong, so the last lines say how many titles
are guesses. --no-guess prints "(no title)" for those slides and flags them.

Flags, which count for --strict: no title, a title that an earlier slide already has, more words than
--max-words. Notes, which do not count: hidden, section header layout, a picture and no text, a chart
or a diagram (the words inside those are stored elsewhere and are not counted), words in boxes that lie
wholly off the slide (not counted either). With --strict the status is 1 when anything is flagged,
otherwise it is 0. A file that cannot be read as a .pptx ends with a message and status 1.

Counted as words: text boxes, placeholders, shapes inside groups and table cells, split at spaces and
line breaks. Not counted: slide number, date and footer placeholders, speaker notes, charts, diagrams.
Counting by spaces suits languages written with spaces.

It reads the file as a zip of XML with the standard library, so nothing has to be installed and the deck
is not changed. A library for .pptx files, where one is installed, finds the same placeholder titles
and does not find titles in text boxes, so it is not used.

What it cannot tell you. The program checks that a title exists, whether it repeats and how many words
a slide holds. It does not see text inside pictures, does not know whether text overflows its box, and
cannot know whether a guessed title is what the audience would call the title. Whether the titles, read
in order, make an argument is for a reader to judge: read them.
"""
from __future__ import annotations

import argparse
import posixpath
import re
import sys
import zipfile
import xml.etree.ElementTree as ET

P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
REL = "{http://schemas.openxmlformats.org/package/2006/relationships}"
MC = "{http://schemas.openxmlformats.org/markup-compatibility/2006}"
FURNITURE = ("sldNum", "dt", "ftr")
GUESS_WORDS = 60    # a text longer than this is not taken for a title
GUESS_BAND = 0.08   # share of the slide height below the top-most short text in which larger type wins
DEFAULT_SIZE = 1800


def relations(z: zipfile.ZipFile, part: str) -> list[tuple[str, str, str]]:
    """(id, type, target part) for every relationship of a part. A part without relationships gives none."""
    folder, name = posixpath.split(part)
    try:
        root = ET.fromstring(z.read(f"{folder}/_rels/{name}.rels"))
    except KeyError:
        return []
    found = []
    for r in root.iter(REL + "Relationship"):
        target = r.get("Target") or ""
        full = target.lstrip("/") if target.startswith("/") else posixpath.normpath(posixpath.join(folder, target))
        found.append((r.get("Id") or "", (r.get("Type") or "").rsplit("/", 1)[-1], full))
    return found


def slides_in_order(z: zipfile.ZipFile) -> list[str]:
    rels = {i: target for i, _, target in relations(z, "ppt/presentation.xml")}
    ids = [s.get(R + "id") for s in ET.fromstring(z.read("ppt/presentation.xml")).iter(P + "sldId")]
    return [rels[i] for i in ids]


def slide_size(z: zipfile.ZipFile) -> tuple[int, int] | None:
    size = ET.fromstring(z.read("ppt/presentation.xml")).find(P + "sldSz")
    try:
        return int(size.get("cx")), int(size.get("cy"))
    except (AttributeError, TypeError, ValueError):
        return None


def text_of(node: ET.Element) -> str:
    """The text below a node, paragraphs and line breaks turned into single spaces."""
    paragraphs = []
    for p in node.iter(A + "p"):
        parts = [" " if e.tag == A + "br" else (e.text or "") for e in p.iter() if e.tag in (A + "t", A + "br")]
        paragraphs.append(" ".join("".join(parts).split()))
    return " ".join(x for x in paragraphs if x)


def numbers(node: ET.Element | None, *names: str) -> list[int] | None:
    try:
        return [int(node.get(n)) for n in names]
    except (AttributeError, TypeError, ValueError):
        return None


def shapes(node: ET.Element, frame=(1.0, 1.0, 0.0, 0.0)):
    """Every shape below a node with its box on the slide (x, y, width, height) or None, groups opened.

    Of two versions of one shape kept for older programs, only the first is read.
    """
    for e in node:
        if e.tag == MC + "AlternateContent":
            pick = e.find(MC + "Choice")
            pick = e.find(MC + "Fallback") if pick is None else pick
            if pick is not None:
                yield from shapes(pick, frame)
        elif e.tag == P + "grpSp":
            x = e.find(f"{P}grpSpPr/{A}xfrm")
            off, ext = numbers(x.find(A + "off"), "x", "y") if x is not None else None, numbers(x.find(A + "ext"), "cx", "cy") if x is not None else None
            c_off, c_ext = numbers(x.find(A + "chOff"), "x", "y") if x is not None else None, numbers(x.find(A + "chExt"), "cx", "cy") if x is not None else None
            inner = frame
            if frame and off and ext and c_off and c_ext and c_ext[0] and c_ext[1]:
                kx, ky = ext[0] / c_ext[0], ext[1] / c_ext[1]
                inner = (frame[0] * kx, frame[1] * ky, frame[2] + frame[0] * (off[0] - c_off[0] * kx), frame[3] + frame[1] * (off[1] - c_off[1] * ky))
            elif x is not None or frame is None:
                inner = None   # a group without usable numbers: the place of what is inside is not known
            yield from shapes(e, inner)
        elif e.tag in (P + "sp", P + "graphicFrame", P + "pic", P + "cxnSp"):
            x = e.find(P + "xfrm") if e.tag == P + "graphicFrame" else e.find(f"{P}spPr/{A}xfrm")
            off, ext = numbers(x.find(A + "off"), "x", "y") if x is not None else None, numbers(x.find(A + "ext"), "cx", "cy") if x is not None else None
            box = None
            if frame and off:
                ext = ext or [0, 0]
                box = (frame[2] + frame[0] * off[0], frame[3] + frame[1] * off[1], frame[0] * ext[0], frame[1] * ext[1])
            yield e, box


def guess_title(found: list[tuple[str, tuple | None, int]], height: int | None) -> str:
    """Of the short texts, the one in the largest type near the top, or the first when places are unknown."""
    short = [c for c in found if len(c[0].split()) <= GUESS_WORDS and any(ch.isalpha() for ch in c[0])]
    if not short:
        return ""
    if height is None or any(box is None for _, box, _ in short):
        return short[0][0]
    top = min(box[1] for _, box, _ in short)
    near = [c for c in short if c[1][1] <= top + GUESS_BAND * height]
    return min(near, key=lambda c: (-c[2], c[1][1], c[1][0]))[0]


def read_slide(xml: bytes, size: tuple[int, int] | None = None, guess: bool = True) -> dict:
    root = ET.fromstring(xml)
    tree = root.find(f"{P}cSld/{P}spTree")
    s = {"title": "", "guess": False, "words": 0, "hidden": root.get("show") in ("0", "false"), "off": 0, "pictures": 0, "charts": 0, "diagrams": 0}
    candidates = []
    for shape, box in shapes(tree if tree is not None else root):
        if shape.tag == P + "pic":
            s["pictures"] += 1
            continue
        if shape.tag == P + "cxnSp":
            continue
        kind = None
        if shape.tag == P + "graphicFrame":
            data = shape.find(f"{A}graphic/{A}graphicData")
            uri = (data.get("uri") or "") if data is not None else ""
            s["charts"] += uri.endswith("/chart")
            s["diagrams"] += uri.endswith("/diagram")
            text = text_of(shape)
        else:
            ph = shape.find(f"{P}nvSpPr/{P}nvPr/{P}ph")
            kind = ph.get("type", "obj") if ph is not None else None
            body = shape.find(P + "txBody")
            text = text_of(body) if body is not None else ""
            if kind in FURNITURE:
                continue
            if kind in ("title", "ctrTitle") and text and not s["title"]:
                s["title"] = text
        count = len(text.split())
        if size and box and (box[0] >= size[0] or box[1] >= size[1] or box[0] + box[2] <= 0 or box[1] + box[3] <= 0):
            s["off"] += count
            continue
        s["words"] += count
        if text and shape.tag == P + "sp":
            sizes = [int(r.get("sz")) for r in shape.iter(A + "rPr") if (r.get("sz") or "").isdigit()]
            candidates.append((text, box, max(sizes) if sizes else DEFAULT_SIZE))
    if not s["title"] and guess:
        s["title"] = guess_title(candidates, size[1] if size else None)
        s["guess"] = bool(s["title"])
    return s


def outline(path: str, guess: bool = True) -> list[dict]:
    """One record per slide in show order. Raises OSError, KeyError, BadZipFile or ParseError on a bad file."""
    with zipfile.ZipFile(path) as z:
        size = slide_size(z)
        layouts: dict[str, str] = {}
        found = []
        for part in slides_in_order(z):
            s = read_slide(z.read(part), size, guess)
            layout = next((t for _, kind, t in relations(z, part) if kind == "slideLayout"), None)
            if layout and layout not in layouts:
                try:
                    layouts[layout] = ET.fromstring(z.read(layout)).get("type") or ""
                except (KeyError, ET.ParseError):
                    layouts[layout] = ""
            s["section"] = layouts.get(layout or "", "") == "secHead"
            found.append(s)
    return found


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("deck")
    ap.add_argument("--max-words", type=int, default=60, help="flag slides with more words than this (default 60)")
    ap.add_argument("--strict", action="store_true", help="status 1 when anything is flagged")
    ap.add_argument("--no-guess", action="store_true", help="do not guess a title where a slide has no title placeholder")
    a = ap.parse_args()
    try:
        slides = outline(a.deck, not a.no_guess)
    except (OSError, KeyError, zipfile.BadZipFile, ET.ParseError) as e:
        why = str(e)
        try:
            with open(a.deck, "rb") as f:
                if f.read(8) == b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1":
                    why = "it is an old .ppt file or is protected by a password; save it as .pptx without a password"
        except OSError:
            pass
        sys.exit(f"{a.deck}: not a readable .pptx ({why})")
    seen: dict[str, int] = {}
    flagged = total = 0
    for n, s in enumerate(slides, 1):
        flags, notes = [], []
        key = re.sub(r"\s+", " ", s["title"]).strip().lower()
        if not key:
            flags.append("no title")
        elif key in seen:
            flags.append(f"same title as slide {seen[key]}")
        else:
            seen[key] = n
        if s["words"] > a.max_words:
            flags.append(f"over {a.max_words} words")
        if s["hidden"]:
            notes.append("hidden")
        if s["section"]:
            notes.append("section header")
        if s["pictures"] and not s["words"]:
            notes.append("picture and no text")
        for what, count in (("chart", s["charts"]), ("diagram", s["diagrams"])):
            if count:
                notes.append(f"{what}, its words not counted")
        if s["off"]:
            notes.append(f"{s['off']} words off the slide, not counted")
        flagged += bool(flags)
        total += s["words"]
        said = flags + notes
        print(f"{n:>3}  {'(guess) ' if s['guess'] else ''}{s['title'] or '(no title)'}  [{s['words']} words]" + ("   <- " + "; ".join(said) if said else ""))
    hidden = sum(s["hidden"] for s in slides)
    guesses = sum(s["guess"] for s in slides)
    none = sum(not s["title"] for s in slides)
    print(f"\n{len(slides)} slides" + (f" ({hidden} hidden)" if hidden else "") + f", {total} words, {flagged} flagged.")
    print(f"Titles: {len(slides) - guesses - none} from a title placeholder, {guesses} guessed, {none} not found.")
    if guesses:
        print("A guess is the largest short text at the top of a slide whose title placeholder is missing or empty. It can be wrong: "
              "check the guessed lines against the slides. Such slides also have no title in the outline view or for a screen reader.")
    print("Checked by the program: that a title exists, whether it repeats, the number of words. Not checked: text in pictures, "
          "charts and diagrams, and whether the titles make an argument. Read the titles above in order: do they carry the talk by themselves?")
    return int(a.strict and flagged > 0)


if __name__ == "__main__":
    raise SystemExit(main())
