#!/usr/bin/env python3
"""Write petrov_2016.pdf, the invented paper on which the scripts of this skill can be tried. Standard library only.

    python3 make_sample.py FOLDER
"""
import sys
import textwrap
from pathlib import Path

TITLE = "Benches and boardings"
PAGES = [
    ["Abstract", "Forty bus stops of one city were followed for 18 months. Twenty of them received a bench. Boardings rose by 3 % "
     "at the stops with a bench. We conclude that benches raise ridership modestly.", "",
     "This paper is invented. It exists so that the scripts of a skill can be tried on it."],
    ["1 Introduction", "Cities put benches at bus stops for many reasons. We ask whether a bench brings riders to a stop, and not whether "
     "riders like it."],
    ["2 Setting", "We followed 40 stops in one city over 18 months. Stops at schools and at the railway station were left out."],
    ["3 Method", "At 20 stops we compare the boardings before and after the bench was placed. Another 20 stops got none. The timetable and the "
     "fares were the same throughout. A boarding is counted when the front door opens and the weight of the bus rises."],
    ["3.1 Counting", "Counts are summed by hour and by stop. Hours in which the counter failed (4 %) are left out."],
    ["4 Results", "Table 2. Change in boardings, year on year", "", "Stops with a bench        3 %", "Stops without a bench     2 %", "",
     "Most of the rise with a bench is found around noon."],
    ["4.1 How sure", "The rise at the stops with a bench is one percentage point lar-",
     "ger than at the stops without one.7 The interval runs from -1 to 3 points,", "so that a stop with a bench may as well have lost riders against the others."],
    ["5 Discussion", "Riders may have moved from a neighbouring stop. We cannot see this in our counts."],
    ["6 Limits and conclusion", "The stops for the benches were chosen by the drivers. Ours is one city. Benches raise ridership modestly."],
    ["References", "None, since the paper is invented."],
]


def write(path: Path) -> None:
    objs = ["<< /Type /Catalog /Pages 2 0 R >>",
            "<< /Type /Pages /Kids [%s] /Count %d >>" % (" ".join(f"{5 + 2 * i} 0 R" for i in range(len(PAGES))), len(PAGES)),
            "<< /Type /Font /Subtype /Type1 /BaseFont /Times-Roman >>", "<< /Type /Font /Subtype /Type1 /BaseFont /Times-Bold >>"]
    clean = lambda s: s.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
    for i, (head, *text) in enumerate(PAGES):
        lines = [l for part in text for l in (textwrap.wrap(part, 74) if len(part) > 78 else [part])]
        body = f"BT /F1 9 Tf 200 570 Td ({TITLE}) Tj ET\nBT /F2 13 Tf 60 525 Td ({clean(head)}) Tj ET\nBT /F1 11 Tf 16 TL 60 500 Td\n"
        body += "".join(f"({clean(l)}) Tj T*\n" for l in lines) + f"ET\nBT /F1 9 Tf 225 40 Td ({i + 1}) Tj ET"
        objs.append(f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 460 600] /Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> /Contents {6 + 2 * i} 0 R >>")
        objs.append(f"<< /Length {len(body)} >>\nstream\n{body}\nendstream")
    out, places = b"%PDF-1.4\n", []
    for k, o in enumerate(objs, 1):
        places.append(len(out))
        out += f"{k} 0 obj\n{o}\nendobj\n".encode("latin-1")
    xref = len(out)
    out += f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode() + b"".join(f"{p:010d} 00000 n \n".encode() for p in places)
    out += f"trailer\n<< /Size {len(objs) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    path.write_bytes(out)


if __name__ == "__main__":
    if len(sys.argv) != 2 or not Path(sys.argv[1]).is_dir():
        sys.exit(__doc__)
    write(Path(sys.argv[1]) / "petrov_2016.pdf")
