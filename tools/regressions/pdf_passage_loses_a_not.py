"""pdf_passage.py: a passage from which "not", "in-" or a digit was left out counts as found in one piece."""
from _take import *  # noqa: F403

TEXT = "The higher dose was ineffective in all four wards. The results cannot be explained by age alone. The mean fell by 0.125 points in the wards."
QUOTES = ["The higher dose was effective in all four wards", "The results can be explained by age alone", "The mean fell by 0.15 points in the wards"]
RIGHT = ["The higher dose was ineffective in all four wards", "The results cannot be explained by age alone"]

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
verdict(not bad, "a passage with its negation or a digit missing is not found in one piece", "\n".join(bad))
