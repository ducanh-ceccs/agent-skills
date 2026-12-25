#!/usr/bin/env python3
"""Print the titles of a .pptx in order, so they can be read as the argument, and flag what stands out.

    deck_outline.py talk.pptx
    deck_outline.py talk.pptx --max-words 60 --strict

For each slide: its number, its title and the number of words on it. Flags: no title, a title that an
earlier slide already has, more words than --max-words, hidden. With --strict the status is 1 when
anything is flagged, otherwise it is always 0.

It reads the file as a zip of XML with the standard library, so nothing has to be installed and the deck
is not changed. It does not see text inside pictures, does not know whether text overflows its box, and
cannot tell whether the titles make an argument: read them. Words are counted by spaces, which suits
languages written with spaces.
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


def slides_in_order(z: zipfile.ZipFile) -> list[str]:
    rels = {r.get("Id"): r.get("Target") for r in ET.fromstring(z.read("ppt/_rels/presentation.xml.rels")).iter(REL + "Relationship")}
    ids = [s.get(R + "id") for s in ET.fromstring(z.read("ppt/presentation.xml")).iter(P + "sldId")]
    return [posixpath.normpath(posixpath.join("ppt", rels[i].lstrip("/").removeprefix("ppt/"))) for i in ids]


def text_of(shape: ET.Element) -> str:
    paragraphs = ["".join(t.text or "" for t in p.iter(A + "t")) for p in shape.iter(A + "p")]
    return " ".join(x.strip() for x in paragraphs if x.strip())


def read_slide(xml: bytes) -> tuple[str, int, bool]:
    root = ET.fromstring(xml)
    title, words = "", 0
    for shape in root.iter(P + "sp"):
        text = text_of(shape)
        ph = shape.find(f"{P}nvSpPr/{P}nvPr/{P}ph")
        if ph is not None and ph.get("type") in ("title", "ctrTitle") and not title:
            title = text
        if ph is not None and ph.get("type") in ("sldNum", "dt", "ftr"):
            continue
        words += len(text.split())
    for frame in root.iter(P + "graphicFrame"):  # tables
        words += len(text_of(frame).split())
    return title, words, root.get("show") == "0"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("deck")
    ap.add_argument("--max-words", type=int, default=60, help="flag slides with more words than this (default 60)")
    ap.add_argument("--strict", action="store_true", help="status 1 when anything is flagged")
    a = ap.parse_args()
    try:
        z = zipfile.ZipFile(a.deck)
        order = slides_in_order(z)
    except (OSError, KeyError, zipfile.BadZipFile, ET.ParseError) as e:
        sys.exit(f"{a.deck}: not a readable .pptx ({e})")
    seen: dict[str, int] = {}
    flagged = total = 0
    for n, part in enumerate(order, 1):
        title, words, hidden = read_slide(z.read(part))
        flags = []
        key = re.sub(r"\s+", " ", title).strip().lower()
        if not key:
            flags.append("no title")
        elif key in seen:
            flags.append(f"same title as slide {seen[key]}")
        else:
            seen[key] = n
        if words > a.max_words:
            flags.append(f"over {a.max_words} words")
        if hidden:
            flags.append("hidden")
        flagged += bool([f for f in flags if f != "hidden"])
        total += words
        print(f"{n:>3}  {title or '(no title)'}  [{words} words]" + ("   <- " + "; ".join(flags) if flags else ""))
    print(f"\n{len(order)} slides, {total} words, {flagged} flagged. Read the titles above in order: do they carry the talk by themselves?")
    return int(a.strict and flagged > 0)


if __name__ == "__main__":
    raise SystemExit(main())
