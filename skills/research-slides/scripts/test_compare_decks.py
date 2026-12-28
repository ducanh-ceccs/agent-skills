#!/usr/bin/env python3
"""Checks of compare_decks.py on small decks built here by hand. Run: python3 test_compare_decks.py"""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

TOOL = Path(__file__).with_name("compare_decks.py")
NS = ('xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
      'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"')
HIDDEN = ' show="0"'
RELS = '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'


def box(text: str, kind: str = "", y: int = 100) -> str:
    ph = f'<p:ph type="{kind}"/>' if kind else ""
    return (f'<p:sp><p:nvSpPr><p:nvPr>{ph}</p:nvPr></p:nvSpPr><p:spPr><a:xfrm><a:off x="100" y="{y}"/><a:ext cx="900" cy="200"/></a:xfrm></p:spPr>'
            f"<p:txBody><a:p><a:r><a:t>{text}</a:t></a:r></a:p></p:txBody></p:sp>")


def build(path: Path, slides: list[dict]) -> None:
    """Each slide: title, text, and optionally notes, hidden, comments (a number), typed (a number at the foot), picture (its bytes)."""
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("ppt/presentation.xml", f"<p:presentation {NS}><p:sldIdLst>" + "".join(f'<p:sldId id="{256 + i}" r:id="rId{i}"/>' for i in range(len(slides)))
                   + '</p:sldIdLst><p:sldSz cx="9000" cy="5000"/></p:presentation>')
        z.writestr("ppt/_rels/presentation.xml.rels", RELS + "".join(f'<Relationship Id="rId{i}" Type="x/slide" Target="slides/s{i}.xml"/>' for i in range(len(slides))) + "</Relationships>")
        for i, s in enumerate(slides):
            body = box(s["title"], "title") + box(s["text"], y=1000) + (box(str(s["typed"]), y=4800) if "typed" in s else "")
            z.writestr(f"ppt/slides/s{i}.xml", f"<p:sld {NS}{HIDDEN if s.get('hidden') else ''}><p:cSld><p:spTree>{body}</p:spTree></p:cSld></p:sld>")
            rels = ""
            if "notes" in s:
                rels += f'<Relationship Id="n" Type="x/notesSlide" Target="../notesSlides/n{i}.xml"/>'
                z.writestr(f"ppt/notesSlides/n{i}.xml", f"<p:notes {NS}><p:cSld><p:spTree>{box(s['notes'], 'body')}{box('7', 'sldNum')}</p:spTree></p:cSld></p:notes>")
            if "comments" in s:
                rels += f'<Relationship Id="c" Type="x/comments" Target="../comments/c{i}.xml"/>'
                z.writestr(f"ppt/comments/c{i}.xml", f"<p:cmLst {NS}>" + "<p:cm><p:text>please explain</p:text></p:cm>" * s["comments"] + "</p:cmLst>")
            if "picture" in s:
                rels += f'<Relationship Id="i" Type="x/image" Target="../media/p{i}.png"/>'
                z.writestr(f"ppt/media/p{i}.png", s["picture"])
            z.writestr(f"ppt/slides/_rels/s{i}.xml.rels", RELS + rels + "</Relationships>")


def deck() -> dict[str, dict]:
    return {
        "city": {"title": "Three branches closed in one spring", "text": "Harbour, Mill Lane and Eastgate shut in April", "typed": 1},
        "def": {"title": "Loans per visit went up", "text": "LPV (loans per visit) counts items borrowed at one visit", "comments": 2, "picture": b"chart one", "typed": 2,
                "notes": "Say how it is counted."},
        "vans": {"title": "A van came once a week", "text": "Twelve stops on a loop, each visited on one afternoon", "typed": 3},
        "gap": {"title": "Older readers stopped coming", "text": "Readers over seventy made half as many visits; LPV rose for the others", "typed": 4, "notes": "The next slide shows why."},
        "why": {"title": "The van does not stop near the care homes", "text": "Map of stops and homes, as we saw earlier. See slide 3 for the loop", "typed": 5},
        "end": {"title": "Conclusions", "text": "Two more stops would reach most homes", "typed": 6},
    }


def run(*args: object, path: str = "/nowhere") -> tuple[int, str, str]:
    r = subprocess.run([sys.executable, str(TOOL), *map(str, args)], capture_output=True, text=True, env={**os.environ, "PATH": path})
    return r.returncode, r.stdout, r.stderr


def part(out: str, name: str) -> str:
    """The lines printed under one heading."""
    return out.split("\n" + name, 1)[1].split("\n\n", 1)[0] if "\n" + name in out else ""


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        before, after = d / "before.pptx", d / "after.pptx"
        old = deck()
        build(before, list(old.values()))

        # Nothing changed.
        code, out, err = run(before, before, "--strict")
        assert code == 0 and "nothing that points elsewhere" in out, out + err

        # The definition is dropped, the van slide moves behind the slide that points to it, a title is reworded, a slide is added.
        new = deck()
        new["gap"]["title"] = "Readers over seventy stopped coming"
        new["why"]["text"] += ". A longer walk for most of them"
        new["why"]["notes"] = old["why"]["notes"] = "Point at the harbour."
        build(before, list(old.values()))
        cost = {"title": "What two more stops would cost", "text": "One driver for one extra afternoon a week"}
        build(after, [new["city"], new["gap"], new["why"], new["vans"], cost, new["end"]])
        code, out, err = run(before, after, "--strict")
        assert code == 1, out + err
        assert "3 -> 4  A van came once a week" in part(out, "MOVED"), out
        assert part(out, "MOVED").count("->") == 1, out     # one move explains the new order, not four
        assert "2  Loans per visit went up  [2 comments, 5 words of notes]" in part(out, "DROPPED"), out
        assert "5  What two more stops would cost" in part(out, "ADDED"), out
        assert "now: Readers over seventy stopped coming" in part(out, "TITLE CHANGED"), out
        assert part(out, "SLIDE CHANGED, NOTES NOT").strip().endswith("2-3"), out
        lost = part(out, "ONLY THE SLIDES THAT WENT HAD")
        assert "LPV is explained only here" in lost and "still used on 2" in lost, out
        assert "2 comments anchored to it" in lost and "1 picture shown nowhere else" in lost, out
        points = part(out, "POINTERS TO FOLLOW")
        assert '"...earlier. See slide 3' in points or "See slide 3" in points, out
        assert "was A van came once a week: now at 4" in points, out
        assert "next slide" not in points, out              # the slide after it is still the same one
        assert "as we saw earlier" in part(out, "LOOKS AHEAD OR BACK"), out
        assert "at position 3 stands 5, 4 stands 3" in part(out, "SLIDE NUMBERS TYPED"), out
        joins = part(out, "NEW NEIGHBOURS")
        assert "1 Three branches closed in one spring  =>  2 Readers over seventy" in joins and "2 Readers over seventy stopped coming  =>" not in joins, out
        assert "6  Conclusions" in part(out, "LISTS TO READ AGAIN"), out

        # A slide that is only hidden is gone for the listeners as well, and its neighbour's "next slide" breaks.
        new = deck()
        new["why"]["hidden"] = True
        build(after, list(new.values()))
        code, out, _ = run(before, after)
        assert code == 0 and "5 -> 5  The van does not stop" in part(out, "NOW HIDDEN"), out
        assert '4, notes: "The next slide shows why."  <- the next slide is now Conclusions' in part(out, "POINTERS TO FOLLOW"), out

        # A number that changed on a slide, and the places that still have the old one. Once: "nothing that points elsewhere needs a look".
        cost = [{"title": "Buses in the north", "text": "Two lines and one depot"},
                {"title": "What it costs", "text": "The new route costs 3,400 a year for 12 stops", "notes": "Say 3,400 aloud."},
                {"title": "Where the money goes", "text": "Of the 3400 half is fuel. The 12 months are full. We asked 12 stops"},
                {"title": "What we ask", "text": "Vote in May", "notes": "It is 3.400 in all."}]
        build(before, cost)
        paid = [dict(s) for s in cost]
        paid[1]["text"] = "The new route costs 3,900 a year for 14 stops"
        build(after, paid)
        code, out, err = run(before, after, "--strict")
        shown = part(out, "NUMBERS CHANGED")
        assert code == 1 and "3,400 -> 3,900" in shown and "12 -> 14" in shown, out + err
        old = shown.split("3,400 -> 3,900")[1].split("12 -> 14")[0]
        assert '2, notes: "Say >>3,400<< aloud."' in old and '3, slide: "' in old and ">>3400<<" in old and '4, notes: "It is >>3.400<< in all."' in old, out
        assert ">>12<< stops" in shown and "12<< months" not in shown, out              # a small number only beside the same word
        assert part(out, "SLIDE CHANGED, NOTES NOT").strip() == "2" and "nothing that points elsewhere" not in out, out
        # Changed everywhere: shown, and no fault. The same number written in another way is no change.
        for s in paid:
            s["text"], s["notes"] = s["text"].replace("3400", "3900").replace("asked 12", "asked 14"), s.get("notes", "").replace("3,400", "3,900").replace("3.400", "3,900")
        build(after, paid)
        code, out, err = run(before, after, "--strict")
        assert code == 0 and "3,400 -> 3,900" in out and "still" not in part(out, "NUMBERS CHANGED"), out
        paid = [dict(s) for s in cost]
        paid[1]["text"] = "The new route costs 3400 a year for 12 stops"
        build(after, paid)
        assert "NUMBERS CHANGED" not in run(before, after)[1]
        # The notes are compared as well, a number that went without another in its place is said, and pointers such as "slide 3" are no amounts.
        paid = [dict(s) for s in cost]
        paid[1]["notes"], paid[2]["text"] = "Say 3,900 aloud. See slide 3.", "Of the 3400 a part is fuel. The 12 months are full"
        build(after, paid)
        shown = part(run(before, after)[1], "NUMBERS CHANGED")
        assert "2, notes" in shown and "3,400 -> 3,900" in shown and '2, slide: "What it costs The new route costs >>3,400<< a year' in shown and shown.rstrip().endswith("3, slide: 12 gone") and "3 new" not in shown, shown
        # Words that changed and no number: the closing line says where.
        paid = [dict(s) for s in cost]
        paid[0]["text"] = "Three lines and one depot"
        build(after, paid)
        assert "Same slides in the same order, with words changed on 1" in run(before, after)[1]

        # Beamer sources go through the same comparison.
        frames = {k: "\\begin{frame}{%s}\n%s\n\\end{frame}\n" % (s["title"], s["text"]) for k, s in deck().items()}
        (d / "a.tex").write_text("".join(frames.values()))
        (d / "b.tex").write_text("".join(frames[k] for k in ("city", "vans", "def", "gap", "why", "end")))
        code, out, err = run(d / "a.tex", d / "b.tex")
        assert code == 0 and part(out, "MOVED").count("->") == 1, out + err

        # Charts, tables, pictures and notes are read by slidediff when it is there; a stand-in shows both cases and a broken answer.
        assert "slidediff is not installed" in run(before, after, path=str(d / "empty"))[1]
        (d / "bin").mkdir()
        for answer, want in (('{"slides": [{"old_index": 2, "new_index": 2, "new_title": "What it costs", "chart_diffs": [{"kind": "changed"}], "notes_diffs": [{"kind": "equal"}]}]}', "2  What it costs: chart"),
                             ("no idea", "slidediff did not answer")):
            tool = d / "bin" / "slidediff"
            tool.write_text(f"#!/bin/sh\necho '{answer}'\n")
            tool.chmod(0o755)
            out = run(before, after, path=str(d / "bin") + ":/usr/bin:/bin")[1]
            assert want in part(out, "CHANGED INSIDE"), out

        code, _, err = run(before, __file__)
        assert code == 2 and "not a readable" in err, err
    print("compare_decks.py: all checks passed")


if __name__ == "__main__":
    main()
