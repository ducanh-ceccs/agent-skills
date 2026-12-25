#!/usr/bin/env python3
"""Print the titles of a deck in order, so they can be read as the argument, and flag what stands out.

    deck_outline.py talk.pptx
    deck_outline.py talk.tex                       a LaTeX Beamer source works too
    deck_outline.py talk.pptx --shown              leave out hidden slides, as the audience does
    deck_outline.py talk.pptx --terms "dwell time,ward B"
    deck_outline.py talk.pptx --max-words 60 --strict

For each slide: its position, its title and the number of words on it. The position counts hidden slides,
as the side panel of a slide editor does; the number printed on a slide can differ.

Where the title comes from. A slide made in a presentation program has a title placeholder, and that is
what is printed. Decks exported from a web editor or written by a program often have none: the title is
an ordinary text box. Then the line shows a guess, marked "(guess)": of the short texts at the top of
the slide, the one in the largest type (a small label above a headline is passed over). When no position
is stored, the first short text is taken. A guess can be wrong, so the last lines say how many titles
are guesses. --no-guess prints "(no title)" for those slides and flags them.

--terms takes words the room may not know, separated by commas, and prints the slides each stands on.
The first slide in that list is where the listeners meet the word: is it explained there?

Flags, which count for --strict: no title, a title that an earlier slide already has, and, when
--max-words is given, more words than that. Without a limit the last lines name the fullest slides
instead. Notes, which do not count: hidden, section header layout, a picture and no text, a chart
or a diagram (the words inside those are stored elsewhere and are not counted), words in boxes that lie
wholly off the slide (not counted either). With --strict the status is 1 when anything is flagged,
otherwise it is 0. A file that cannot be read ends with a message and status 2.

Counted as words: text boxes, placeholders, shapes inside groups and table cells, split at spaces and
line breaks. Not counted: slide number, date and footer placeholders, speaker notes, charts, diagrams.
Counting by spaces suits languages written with spaces. In a Beamer source, files pulled in with \\input
are followed, commands are dropped and what is in their braces is kept, so the count is a rough one.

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
import statistics
import sys
import unicodedata
import zipfile
import zlib
import xml.etree.ElementTree as ET
from pathlib import Path

P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
REL = "{http://schemas.openxmlformats.org/package/2006/relationships}"
MC = "{http://schemas.openxmlformats.org/markup-compatibility/2006}"
FURNITURE = ("sldNum", "dt", "ftr")
GUESS_WORDS = 60    # a text longer than this is not taken for a title
GUESS_BAND = 0.08   # share of the slide height below the top-most short text in which larger type wins
DEFAULT_SIZE = 1800


UNREADABLE = (OSError, KeyError, IndexError, ValueError, TypeError, RuntimeError, EOFError, zipfile.BadZipFile, zlib.error, ET.ParseError)


def unzip(path) -> zipfile.ZipFile:
    """An Office file as the zip it is. One that would fill the memory when unpacked is refused."""
    z = zipfile.ZipFile(path)
    if sum(i.file_size for i in z.infolist() if i.filename.endswith(".xml")) > 1 << 29:
        raise ValueError("it unpacks to more than 500 MB of text")
    return z


def why_not(path, e: Exception) -> str:
    """Why an Office file cannot be read, in words of the person who has it."""
    try:
        with open(path, "rb") as f:
            if f.read(8) == b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1":
                return "it is an old .ppt file or is protected by a password; save it as .pptx without a password"
    except OSError:
        pass
    return str(e)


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
    return unicodedata.normalize("NFC", " ".join(x for x in paragraphs if x))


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
    s = {"title": "", "guess": False, "words": 0, "hidden": root.get("show") in ("0", "false"), "off": 0, "pictures": 0, "charts": 0, "diagrams": 0, "text": "", "typed": ""}
    candidates, texts = [], []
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
        if re.fullmatch(r"\d{1,3}", text) and size and box and box[1] > 0.85 * size[1]:
            s["typed"] = text   # a slide number written by hand, which does not follow when the slide moves
        elif text:
            texts.append(text)
        if text and shape.tag == P + "sp":
            sizes = [int(r.get("sz")) for r in shape.iter(A + "rPr") if (r.get("sz") or "").isdigit()]
            candidates.append((text, box, max(sizes) if sizes else DEFAULT_SIZE))
    if not s["title"] and guess:
        s["title"] = guess_title(candidates, size[1] if size else None)
        s["guess"] = bool(s["title"])
    s["text"] = "\n".join(texts)
    return s


def notes_text(z: zipfile.ZipFile, part: str) -> str:
    """The speaker notes, without the slide number and the date that a notes page also holds."""
    found = []
    for shape, _ in shapes(ET.fromstring(z.read(part)).find(f"{P}cSld/{P}spTree")):
        ph, body = shape.find(f"{P}nvSpPr/{P}nvPr/{P}ph"), shape.find(P + "txBody")
        if body is not None and (ph is None or ph.get("type") not in FURNITURE + ("hdr", "sldImg")):
            found.append(text_of(body))
    return "\n".join(t for t in found if t)


def outline(path: str, guess: bool = True) -> list[dict]:
    """One record per slide in show order. Raises one of UNREADABLE on a bad file."""
    with unzip(path) as z:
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
            s["part"], s["notes"], s["comments"], s["files"] = "", "", 0, set()
            for _, kind, target in relations(z, part):
                try:
                    if kind == "notesSlide":
                        s["notes"] = notes_text(z, target)
                    elif kind == "comments":
                        s["comments"] += sum(e.tag.endswith("}cm") for e in ET.fromstring(z.read(target)).iter())
                    elif kind == "image":
                        s["files"].add(z.getinfo(target).CRC)
                except (KeyError, ET.ParseError):
                    continue
            found.append(s)
    return found


def braced(src: str, i: int) -> tuple[str, int]:
    """The text inside the braces that open at src[i], and the place after them."""
    depth = 0
    for j in range(i, len(src)):
        if src[j] in "{}" and src[j - 1] != "\\":
            depth += 1 if src[j] == "{" else -1
            if depth == 0:
                return src[i + 1:j], j + 1
    return src[i + 1:], len(src)


def tex_source(path: Path, top: Path | None = None, open_now: tuple = ()) -> str:
    """A LaTeX file without its comments, with the files it pulls in, which LaTeX looks for from the folder of the main file."""
    top, open_now = top or path.parent, (*open_now, path.resolve())
    src = re.sub(r"((?<!\\)(?:\\\\)*)%.*", r"\1", path.read_text(encoding="utf-8-sig", errors="replace"))
    src = re.sub(r"\\begin\{comment\}.*?\\end\{comment\}", "", src, flags=re.S)

    def pull(m: re.Match) -> str:
        name = (m[1] or m[2]).strip()
        for there in [folder / (name + end) for folder in (top, path.parent) for end in (".tex", "")]:
            if there.is_file() and there.resolve() not in open_now:
                return tex_source(there, top, open_now)
        print(f"note: {path} pulls in {name}, which was not found or is being read already; slides in it are missing here", file=sys.stderr)
        return ""
    return re.sub(r"\\(?:input|include|subfile)(?:\s*\{([^}]*)\}|\s+([^\s{}\\]+))", pull, src)


def tex_plain(src: str) -> str:
    """The words of a piece of LaTeX, roughly: commands go, what stands in their braces stays."""
    src = re.sub(r"\\begin\{tikzpicture\}(.*?)\\end\{tikzpicture\}",
                 lambda m: " ".join(re.findall(r"node[^{};]*\{((?:[^{}]|\{[^{}]*\})*)\}", m.group(1))), src, flags=re.S)
    src = re.sub(r"\\(?:includegraphics|cite\w*|footcite\w*|ref|label|[vh]space\*?|begin|end|color|setlength|addtolength|bibliography|bibliographystyle|setbeamer\w*|usebeamer\w*|column|rule|hyperlink|href|url)"
                 r"\s*(?:<[^>]*>)?(?:\[[^\]]*\])*(?:\{[^{}]*\})?(?:\[[^\]]*\])?", " ", src)
    src = re.sub(r"\\(?:textcolor|colorbox|resizebox|scalebox|parbox)\s*(?:\[[^\]]*\])?\{[^{}]*\}", " ", src)
    src = re.sub(r"\\\\(?:\[[^\]]*\])?", " ", src)
    src = re.sub(r"(?<!\\)&", " ", src)                        # the columns of a table
    src = src.replace("\\times", "x").replace("\\to", "->")
    src = re.sub(r"\\([&%$#_{}])", r"\1", src)
    src = re.sub(r"\\[A-Za-z]+\*?(?:<[^>]*>)?(?:\[[^\]]*\])?", " ", src)
    return " ".join(src.replace("{", " ").replace("}", " ").replace("~", " ").replace("$", "").replace("---", "-").replace("--", "-").split())


def beamer(path: str) -> list[dict]:
    """One record per frame of a Beamer source, with the same fields as a slide of a .pptx."""
    src = tex_source(Path(path))
    m = re.search(r"\\title\s*(?:\[[^\]]*\])?\{", src)
    talk = tex_plain(braced(src, m.end() - 1)[0]) if m else ""
    found, part, appendix, i = [], "", False, 0
    token = re.compile(r"\\begin\{frame\}|\\frame\s*(?:<[^>]*>)?\s*(?:\[[^\]]*\]\s*)*\{|\\section\*?\s*(?:\[[^\]]*\])?\{|\\appendix\b")
    while (m := token.search(src, i)):
        i = m.end()
        if m.group().startswith("\\app"):
            appendix = True
            continue
        if m.group().startswith("\\sec"):
            name, i = braced(src, i - 1)
            part = tex_plain(name)
            continue
        if m.group().startswith("\\frame"):          # the short form, \frame{...}
            body, i = braced(src, i - 1)
        else:
            end = src.find("\\end{frame}", i)
            end = len(src) if end < 0 else end
            body, i = src[i:end], end
        head = re.match(r"\s*(?:<[^>]*>)?\s*(?:\[[^\]]*\]\s*)*", body).end()
        title = ""
        if body[head:head + 1] == "{":
            title, after = braced(body, head)
            body = body[after:]
            rest = re.match(r"\s*", body).end()
            if body[rest:rest + 1] == "{":   # a subtitle, which stays on the slide as text
                sub, after = braced(body, rest)
                body = sub + " " + body[after:]
        else:
            body = body[head:]
        t = re.search(r"\\frametitle\s*(?:<[^>]*>)?\{", body)
        if t:
            title, after = braced(body, t.end() - 1)
            body = body[:t.start()] + body[after:]
        notes = []
        while (n := re.search(r"\\note\s*(?:<[^>]*>)?(?:\[[^\]]*\])?\{", body)):
            text, after = braced(body, n.end() - 1)
            notes.append(tex_plain(text))
            body = body[:n.start()] + body[after:]
        title = tex_plain(title)
        if not title and re.search(r"\\(?:titlepage|maketitle)\b", body):
            title = talk
        text = tex_plain(body)
        files = set(re.findall(r"\\includegraphics\s*(?:<[^>]*>)?(?:\[[^\]]*\])?\{([^}]*)\}", body))
        found.append({"title": title, "guess": False, "words": len((title + " " + text).split()), "hidden": False, "off": 0, "pictures": len(files),
                      "charts": 0, "diagrams": 0, "text": (title + "\n" + text).strip(), "typed": "", "section": False,
                      "part": part + (" (appendix)" if appendix else ""), "notes": "\n".join(notes), "comments": 0, "files": files})
    if not found:
        raise ValueError("no frame in it")
    return found


def load(path: str, guess: bool = True) -> list[dict]:
    """The slides of a .pptx, or the frames of a .tex. Ends the program with a message when it cannot be read."""
    try:
        slides = beamer(path) if path.lower().endswith(".tex") else outline(path, guess)
        if not slides:
            raise ValueError("it holds no slides")
        return slides
    except UNREADABLE as e:
        print(f"{path}: not a readable .pptx or Beamer .tex ({why_not(path, e)})", file=sys.stderr)
        sys.exit(2)


def ranges(numbers: list[int]) -> str:
    """5, 6, 7, 9 as "5-7, 9"."""
    out: list[list[int]] = []
    for n in numbers:
        if out and n == out[-1][1] + 1:
            out[-1][1] = n
        else:
            out.append([n, n])
    return ", ".join(str(a) if a == b else f"{a}-{b}" for a, b in out)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("deck", help="a .pptx, or the .tex source of a Beamer talk")
    ap.add_argument("--shown", action="store_true", help="leave out hidden slides (positions still count them)")
    ap.add_argument("--terms", default="", metavar="A,B", help="words the room may not know: print the slides each stands on")
    ap.add_argument("--max-words", type=int, help="flag slides with more words than this (no limit by default)")
    ap.add_argument("--strict", action="store_true", help="status 1 when anything is flagged")
    ap.add_argument("--no-guess", action="store_true", help="do not guess a title where a slide has no title placeholder")
    a = ap.parse_args()
    slides = load(a.deck, not a.no_guess)
    seen: dict[str, int] = {}
    flagged, part, printed = 0, "", []
    for n, s in enumerate(slides, 1):
        if a.shown and s["hidden"]:
            continue
        printed.append((n, s))
        flags, notes = [], []
        key = re.sub(r"\s+", " ", s["title"]).strip().lower()
        if not key:
            flags.append("no title")
        elif key in seen:
            flags.append(f"same title as slide {seen[key]}")
        else:
            seen[key] = n
        if a.max_words is not None and s["words"] > a.max_words:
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
        said = flags + notes
        if s["part"] != part:
            part = s["part"]
            print(f"     -- {part}")
        print(f"{n:>3}  {'(guess) ' if s['guess'] else ''}{s['title'] or '(no title)'}  [{s['words']} words]" + ("   <- " + "; ".join(said) if said else ""))
    if not printed:
        sys.exit(f"{a.deck}: every slide is hidden")
    hidden = sum(s["hidden"] for s in slides)
    guesses = sum(s["guess"] for _, s in printed)
    none = sum(not s["title"] for _, s in printed)
    words = [s["words"] for _, s in printed]
    print(f"\n{len(slides)} slides" + (f" ({hidden} hidden{', left out here' if a.shown else ''})" if hidden else "") + f", {sum(words)} words, {flagged} flagged.")
    full = sorted(printed, key=lambda p: -p[1]["words"])[:5]
    print(f"Words on a slide: {statistics.median(words):.0f} in the middle of the range; the fullest are " + ", ".join(f"{n} ({s['words']})" for n, s in full) + ".")
    print(f"Titles: {len(printed) - guesses - none} from a title {'line' if a.deck.lower().endswith('.tex') else 'placeholder'}, {guesses} guessed, {none} not found.")
    if guesses:
        print("A guess is the largest short text at the top of a slide whose title placeholder is missing or empty. It can be wrong: "
              "check the guessed lines against the slides. Such slides also have no title in the outline view or for a screen reader.")
    for term in (t.strip() for t in unicodedata.normalize("NFC", a.terms).split(",")):
        if term:
            rx = re.compile(r"(?<!\w)" + r"\s+".join(map(re.escape, term.split())) + r"(?:e?s)?(?!\w)", re.I)
            on = [n for n, s in printed if rx.search(s["title"] + "\n" + s["text"])]
            print(f'"{term}": ' + (f"first on slide {on[0]}, in all on {ranges(on)}. Is it explained on slide {on[0]}?" if on else "on none of these slides (pictures and notes are not searched)."))
    print("Checked by the program: that a title exists, whether it repeats, the number of words. Not checked: text in pictures, "
          "charts and diagrams, and whether the titles make an argument. Read the titles above in order: do they carry the talk by themselves?")
    return int(a.strict and flagged > 0)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")     # a pipe on Windows is not, and would stop at the first letter it lacks
    raise SystemExit(main())
