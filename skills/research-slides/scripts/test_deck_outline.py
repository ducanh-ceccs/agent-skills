#!/usr/bin/env python3
"""Checks of deck_outline.py on a small deck built here by hand. Run: python3 test_deck_outline.py"""
from __future__ import annotations

import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

TOOL = Path(__file__).with_name("deck_outline.py")
NS = ('xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
      'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"')


def shape(text: str, kind: str | None = None) -> str:
    ph = f'<p:ph type="{kind}"/>' if kind else ""
    return f"<p:sp><p:nvSpPr><p:nvPr>{ph}</p:nvPr></p:nvSpPr><p:txBody><a:p><a:r><a:t>{text}</a:t></a:r></a:p></p:txBody></p:sp>"


def slide(title: str | None, body: str, hidden: bool = False) -> str:
    inner = (shape(title, "title") if title else "") + shape(body)
    show = ' show="0"' if hidden else ""
    return f"<p:sld {NS}{show}><p:cSld><p:spTree>{inner}</p:spTree></p:cSld></p:sld>"


def build(path: Path) -> None:
    slides = [slide("Late trains cluster on two lines", "Share of trains more than five minutes late, by line"),
              slide(None, "A picture with no title"),
              slide("Late trains cluster on two lines", "The same title again"),
              slide("Why the two lines differ", " ".join(["word"] * 80)),
              slide("Backup: data sources", "Timetable and gate counts", hidden=True)]
    # The file order differs from the show order on purpose: the show order is what counts.
    files = ["slide9.xml", "slide2.xml", "slide7.xml", "slide4.xml", "slide5.xml"]
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("ppt/presentation.xml", f"<p:presentation {NS}><p:sldIdLst>" + "".join(f'<p:sldId id="{256 + i}" r:id="rId{i + 1}"/>' for i in range(5)) + "</p:sldIdLst></p:presentation>")
        z.writestr("ppt/_rels/presentation.xml.rels", '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                   + "".join(f'<Relationship Id="rId{i + 1}" Type="slide" Target="slides/{f}"/>' for i, f in enumerate(files)) + "</Relationships>")
        for f, s in zip(files, slides):
            z.writestr(f"ppt/slides/{f}", s)


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        deck = Path(tmp) / "talk.pptx"
        build(deck)
        r = subprocess.run([sys.executable, str(TOOL), str(deck)], capture_output=True, text=True)
        lines = r.stdout.splitlines()
        assert r.returncode == 0, r.stderr
        assert lines[0].startswith("  1  Late trains cluster on two lines") and "<-" not in lines[0], lines[0]
        assert "(no title)" in lines[1] and "no title" in lines[1].split("<-")[1], lines[1]
        assert "same title as slide 1" in lines[2], lines[2]
        assert "[85 words]" in lines[3] and "over 60 words" in lines[3], lines[3]
        assert "hidden" in lines[4] and "5 slides" in lines[-1] and "3 flagged" in lines[-1], lines[-1]
        r = subprocess.run([sys.executable, str(TOOL), str(deck), "--strict", "--max-words", "100"], capture_output=True, text=True)
        assert r.returncode == 1 and "2 flagged" in r.stdout, r.stdout
        r = subprocess.run([sys.executable, str(TOOL), __file__], capture_output=True, text=True)
        assert r.returncode != 0 and "not a readable .pptx" in r.stderr
    print("deck_outline.py: all checks passed")


if __name__ == "__main__":
    main()
