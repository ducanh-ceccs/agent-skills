"""pdf_passage.py: 15 for 1,5, plus for minus and < for > count as found."""
from _take import *  # noqa: F403

TEXT = "The rate was 1,5 percent in winter. Growth changed by -3.5 percent in spring. We had p > 0.05 in both groups here. It cost 1,250 euros in all."
QUOTES = ["The rate was 15 percent in winter", "Growth changed by 3.5 percent in spring", "We had p < 0.05 in both groups"]
RIGHT = ["The rate was 1,5 percent in winter", "Growth changed by -3.5 percent in spring", "We had p > 0.05 in both groups", "It cost 1250 euros in all"]

TOOL = str(SKILLS / "learn-from-literature/scripts/pdf_passage.py")
d = folder()
run([PY, "-c", "import pymupdf, sys; d = pymupdf.open(); d.new_page().insert_textbox((50, 50, 540, 700), sys.argv[1]); d.save('paper.pdf')", TEXT], d)
bad = []
for quote in QUOTES:
    code, out, err = run([PY, TOOL, "paper.pdf", quote], d)
    if code == 0:
        bad.append(f"{quote!r} accepted with status 0")
for quote in RIGHT:
    code, out, err = run([PY, TOOL, "paper.pdf", quote], d)
    if code != 0:
        bad.append(f"{quote!r} stands there and is refused: {out}")
verdict(not bad, "another decimal place or sign is reported", "\n".join(bad))
