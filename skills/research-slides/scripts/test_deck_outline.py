#!/usr/bin/env python3
"""Checks of deck_outline.py on small decks built here by hand. Run: python3 test_deck_outline.py"""
from __future__ import annotations

import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

TOOL = Path(__file__).with_name("deck_outline.py")
NS = ('xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
      'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
      'xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006"')
RELS = '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
WIDE, HIGH = 9000, 5000


def shape(text: str, kind: str | None = None, at: tuple[int, int] | None = None, size: int | None = None) -> str:
    """A shape with text. `text` may hold ready-made runs. `at` is its top left corner, `size` its type size."""
    ph = f'<p:ph type="{kind}"/>' if kind else ""
    place = f'<p:spPr><a:xfrm><a:off x="{at[0]}" y="{at[1]}"/><a:ext cx="1000" cy="300"/></a:xfrm></p:spPr>' if at else ""
    points = f' sz="{size}"' if size else ""
    run = text if text.startswith("<a:") else f"<a:r><a:rPr{points}/><a:t>{text}</a:t></a:r>"
    return f"<p:sp><p:nvSpPr><p:nvPr>{ph}</p:nvPr></p:nvSpPr>{place}<p:txBody><a:p>{run}</a:p></p:txBody></p:sp>"


def frame(uri: str, inner: str = "") -> str:
    return f'<p:graphicFrame><p:xfrm><a:off x="100" y="2000"/><a:ext cx="1000" cy="1000"/></p:xfrm><a:graphic><a:graphicData uri="{uri}">{inner}</a:graphicData></a:graphic></p:graphicFrame>'


def slide(*parts: str, hidden: bool = False) -> str:
    show = ' show="0"' if hidden else ""
    return f"<p:sld {NS}{show}><p:cSld><p:spTree>{''.join(parts)}</p:spTree></p:cSld></p:sld>"


def hurt(good: Path, part: str, bad: Path) -> list[Path]:
    """Copies of an Office file that cannot be read: a damaged part, one that says it unpacks to 2 GB, one behind a password."""
    with zipfile.ZipFile(good) as z:
        at, parts = z.getinfo(part).header_offset + 30 + len(part) + 20, {n: z.read(n) for n in z.namelist()}
    data = bytearray(good.read_bytes())
    data[at:at + 40] = b"\xff" * 40
    out = [bad.with_name(f"{k}{bad.suffix}") for k in ("damaged", "bomb", "locked")]
    out[0].write_bytes(bytes(data))
    with zipfile.ZipFile(out[1], "w", zipfile.ZIP_DEFLATED) as z:
        for n, content in parts.items():
            z.writestr(n, content)
        z.getinfo(part).file_size = 2 << 30
    out[2].write_bytes(b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1" + bytes(600))
    return out


def build(path: Path, slides: list[str], files: list[str] | None = None, sized: bool = False, absolute: bool = False, section: int | None = None) -> None:
    files = files or [f"slide{i + 1}.xml" for i in range(len(slides))]
    size = f'<p:sldSz cx="{WIDE}" cy="{HIGH}"/>' if sized else ""
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("ppt/presentation.xml", f"<p:presentation {NS}><p:sldIdLst>" + "".join(f'<p:sldId id="{256 + i}" r:id="rId{i + 1}"/>' for i in range(len(slides))) + f"</p:sldIdLst>{size}</p:presentation>")
        z.writestr("ppt/_rels/presentation.xml.rels", RELS + '<Relationship Id="rId99" Type="x/theme" Target="theme/theme1.xml"/>'
                   + "".join(f'<Relationship Id="rId{i + 1}" Type="x/slide" Target="{"/ppt/" if absolute else ""}slides/{f}"/>' for i, f in enumerate(files)) + "</Relationships>")
        for i, (f, s) in enumerate(zip(files, slides)):
            z.writestr(f"ppt/slides/{f}", s)
            if section is not None:
                layout = "head" if i == section else "plain"
                z.writestr(f"ppt/slides/_rels/{f}.rels", RELS + f'<Relationship Id="rId1" Type="x/slideLayout" Target="../slideLayouts/{layout}.xml"/></Relationships>')
        if section is not None:
            z.writestr("ppt/slideLayouts/head.xml", f'<p:sldLayout {NS} type="secHead"/>')
            z.writestr("ppt/slideLayouts/plain.xml", f'<p:sldLayout {NS} type="obj"/>')


def run(*args: str) -> tuple[int, list[str], str]:
    r = subprocess.run([sys.executable, str(TOOL), *args], capture_output=True, text=True)
    return r.returncode, r.stdout.splitlines(), r.stderr


def placeholders(d: Path) -> None:
    """A deck with title placeholders: order, repeats, word limit, hidden, status."""
    deck = d / "talk.pptx"
    build(deck, [slide(shape("Late trains cluster on two lines", "title"), shape("Share of trains more than five minutes late, by line")),
                 slide(shape("1 2 3")),
                 slide(shape("Late trains cluster on two lines", "title"), shape("The same title again")),
                 slide(shape("Why the two lines differ", "title"), shape(" ".join(["word"] * 80))),
                 slide(shape("Backup: data sources", "title"), shape("Timetable and gate counts"), hidden=True)],
          # The file order differs from the show order on purpose: the show order is what counts.
          files=["slide9.xml", "slide2.xml", "slide7.xml", "slide4.xml", "slide5.xml"])
    code, lines, err = run(str(deck))
    assert code == 0, err
    assert lines[0].startswith("  1  Late trains cluster on two lines") and "<-" not in lines[0], lines[0]
    assert "(no title)" in lines[1] and "no title" in lines[1].split("<-")[1], lines[1]
    assert "same title as slide 1" in lines[2], lines[2]
    assert "[85 words]" in lines[3] and "<-" not in lines[3], lines[3]   # no limit was given, so length is no flag
    assert lines[4].endswith("<- hidden"), lines[4]
    assert "5 slides (1 hidden)" in lines[6] and "2 flagged" in lines[6], lines[6]
    assert "the fullest are 4 (85)" in lines[7], lines[7]
    assert "4 from a title placeholder, 0 guessed, 1 not found" in lines[8], lines[8]
    assert "Not checked" in lines[-1] and "whether the titles make an argument" in lines[-1], lines[-1]
    code, lines, _ = run(str(deck), "--strict", "--max-words", "60")
    assert code == 1 and "over 60 words" in lines[3] and "3 flagged" in lines[6], lines
    # What the audience sees: the hidden slide is left out, the positions stay.
    code, lines, _ = run(str(deck), "--shown", "--terms", "gate counts,trains more than")
    assert len([x for x in lines if x.startswith("  5  ")]) == 0 and "left out here" in lines[5], lines
    assert '"gate counts": on none' in "\n".join(lines) and '"trains more than": first on slide 1, in all on 1.' in "\n".join(lines), lines
    code, _, err = run(__file__)
    assert code != 0 and "not a readable .pptx" in err


def text_boxes(d: Path) -> None:
    """A deck without title placeholders, as a web editor exports it: the title is a guess and says so."""
    label = shape("Clinic waiting times", at=(400, 100), size=1100)
    deck = d / "exported.pptx"
    build(deck, sized=True, absolute=True, section=5, slides=[
        # 1: a small label above a headline in larger type: the headline is taken.
        slide(label, shape("Waits are longest on Monday mornings", at=(400, 350), size=2200), shape("Median wait by weekday", at=(400, 3000), size=1200), shape("7", at=(300, 4800), size=900)),
        # 2: the headline sits in a group, and a note is parked beside the slide.
        slide('<p:grpSp><p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="4000" cy="2000"/><a:chOff x="0" y="0"/><a:chExt cx="8000" cy="4000"/></a:xfrm></p:grpSpPr>'
              + shape("Two nurses cover the early shift", at=(800, 200), size=2000) + "</p:grpSp>",
              shape("Staff rota for spring", at=(400, 1500), size=1200), shape("reminder to self about the rota source", at=(WIDE + 50, 100), size=3000)),
        # 3: an empty title placeholder, the words in a box, and a line break inside them.
        slide(shape("", "title"), shape("<a:r><a:t>Evening clinics</a:t></a:r><a:br/><a:r><a:t>cut the queue</a:t></a:r>", at=(400, 300))),
        # 4: one shape kept in two versions for older programs, a table and a chart.
        slide(shape("Appointments kept, by month", "title"),
              "<mc:AlternateContent><mc:Choice Requires=\"x\">" + shape("new form of the box") + "</mc:Choice><mc:Fallback>" + shape("old form of the box") + "</mc:Fallback></mc:AlternateContent>",
              frame("http://schemas.openxmlformats.org/drawingml/2006/table", "<a:tbl><a:tr><a:tc><a:txBody><a:p><a:r><a:t>kept missed</a:t></a:r></a:p></a:txBody></a:tc></a:tr></a:tbl>"),
              frame("http://schemas.openxmlformats.org/drawingml/2006/chart"), shape("12", "sldNum"), shape("draft", "ftr")),
        # 5: a picture and nothing else.
        slide("<p:pic><p:spPr/></p:pic>"),
        # 6: a section header, and a subtitle placeholder that is not a title.
        slide(shape("What we changed", "ctrTitle"), shape("in the second quarter", "subTitle")),
    ])
    code, lines, err = run(str(deck))
    assert code == 0, err
    assert lines[0].startswith("  1  (guess) Waits are longest on Monday mornings  [14 words]"), lines[0]
    assert lines[1].startswith("  2  (guess) Two nurses cover the early shift  [10 words]") and "7 words off the slide, not counted" in lines[1], lines[1]
    assert lines[2].startswith("  3  (guess) Evening clinics cut the queue  [5 words]"), lines[2]
    assert lines[3].startswith("  4  Appointments kept, by month  [11 words]") and "chart, its words not counted" in lines[3], lines[3]
    assert "(no title)  [0 words]" in lines[4] and "no title; picture and no text" in lines[4], lines[4]
    assert lines[5].startswith("  6  What we changed  [7 words]") and lines[5].endswith("<- section header"), lines[5]
    assert "6 slides, 47 words, 1 flagged." in lines[7], lines[7]
    assert "2 from a title placeholder, 3 guessed, 1 not found" in lines[9], lines[9]
    assert "A guess" in lines[10] and "can be wrong" in lines[10], lines[10]
    # Without guessing, a slide with no title placeholder is flagged, as before.
    code, lines, _ = run(str(deck), "--no-guess", "--strict")
    assert code == 1 and "(no title)  [14 words]" in lines[0] and "4 flagged" in lines[7] and "0 guessed, 4 not found" in lines[9], lines
    # When no place is stored, the first short text is the guess.
    bare = d / "bare.pptx"
    build(bare, [slide(shape("Food bank stock in March"), shape("Tins, rice and oil by week"))])
    code, lines, _ = run(str(bare))
    assert lines[0].startswith("  1  (guess) Food bank stock in March  [11 words]"), lines[0]
    # A subtitle placeholder alone is not reported as a placeholder title.
    build(bare, [slide(shape("School meals survey", "subTitle"))])
    code, lines, _ = run(str(bare))
    assert "(guess) School meals survey" in lines[0] and "0 from a title placeholder, 1 guessed" in lines[4], lines


def beamer(d: Path) -> None:
    """A Beamer source: titles in both forms, a nested brace, a comment, a file pulled in, notes, a section, an appendix."""
    (d / "extra.tex").write_text(r"\begin{frame}{Backup: gate counts}\nCounts by hour\n\end{frame}")
    deck = d / "talk.tex"
    deck.write_text(r"""\documentclass{beamer}
\title[Buses]{Why late buses stay late}
\begin{document}
\begin{frame}[plain]\titlepage\end{frame}
\section{What happens}
% \begin{frame}{An old frame that is commented out}\end{frame}
\begin{frame}<1->[t]{Buses \emph{never} make up time at R\&D Park}
  \includegraphics[width=.8\textwidth]{fig/dwell.pdf}\cite{lee2020}
  \begin{itemize}\item Dwell time \textcolor{red}{doubles} at 8\end{itemize}
  \note{Ask the room for a guess first.}
\end{frame}
\begin{frame}
  \frametitle{Two doors halve the stop}
  Front and back & both open
\end{frame}
\appendix
\input{extra}
\end{document}""")
    code, lines, err = run(str(deck), "--terms", "dwell time")
    assert code == 0, err
    assert lines[0].startswith("  1  Why late buses stay late"), lines[0]
    assert "What happens" in lines[1], lines[1]
    assert lines[2].startswith("  2  Buses never make up time at R&D Park  [13 words]"), lines[2]
    assert lines[3].startswith("  3  Two doors halve the stop  [10 words]"), lines[3]
    assert "appendix" in lines[4] and lines[5].startswith("  4  Backup: gate counts"), lines
    assert '"dwell time": first on slide 2, in all on 2.' in "\n".join(lines), lines
    (d / "note.tex").write_text("no frames here")
    code, _, err = run(str(d / "note.tex"))
    assert code == 2 and "no frame" in err, err


def pulled_in(d: Path) -> None:
    """No frame is lost in silence: \\frame{...}, \\input without braces, paths from the main file, a point in a file name, a loop."""
    (d / "sec").mkdir()
    frame = "\\begin{frame}{%s}\nwords here\n\\end{frame}\n"
    (d / "sec" / "a.tex").write_text(frame % "In a" + "\\input{sec/b}\n\\input{sec/a}\n")
    (d / "sec" / "b.tex").write_text(frame % "In b")
    (d / "sec" / "v1.2.tex").write_text(frame % "In v1.2")
    deck = d / "main.tex"
    deck.write_text("\\title{Bus stops}\n\\frame{\\titlepage}\n\\frame<1>[t]{\\frametitle{Old form}\nup by 5\\% \\\\% a remark nobody sees\n}\n\\input sec/a\n\\input{sec/v1.2}\n\\input{gone}\n")
    code, lines, err = run(str(deck))
    titles = [x.split("  [")[0][5:] for x in lines if "words]" in x]
    assert code == 0 and titles == ["Bus stops", "Old form", "In a", "In b", "In v1.2"], (titles, err)
    assert "Old form  [5 words]" in lines[1], lines[1]
    assert "main.tex pulls in gone" in err, err


def unreadable(d: Path) -> None:
    """An old binary file, or one behind a password, is named as such."""
    old = d / "old.pptx"
    old.write_bytes(b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1" + b"\0" * 64)
    code, _, err = run(str(old))
    assert code == 2 and "old .ppt file or is protected by a password" in err, err
    # Status 2, which --strict does not use, for a damaged file, one that unpacks to 2 GB, and a deck without slides.
    build(d / "good.pptx", [slide(shape("Late trains cluster on two lines", "title"))])
    for f in hurt(d / "good.pptx", "ppt/slides/slide1.xml", d / "x.pptx"):
        code, _, err = run(str(f), "--strict")
        assert code == 2 and "not a readable .pptx" in err and "Traceback" not in err, (f, err)
    build(d / "none.pptx", [])
    code, _, err = run(str(d / "none.pptx"))
    assert code == 2 and "holds no slides" in err, err


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        placeholders(Path(tmp))
        text_boxes(Path(tmp))
        beamer(Path(tmp))
        pulled_in(Path(tmp))
        unreadable(Path(tmp))
    print("deck_outline.py: all checks passed")


if __name__ == "__main__":
    main()
