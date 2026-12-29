"""pdf_passage.py: "5 of 20" is found in "15 of 20", "significant" in "insignificant"."""
from _take import *  # noqa: F403

TEXT = "We saw 15 of 20 patients improve after the change. There was an insignificant effect on sleep in both groups."
QUOTES = ["5 of 20 patients improve", "significant effect on sleep"]
RIGHT = ["15 of 20 patients improve", "insignificant effect on sleep", "patients improve after the change"]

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
verdict(not bad, "a passage that begins inside a word or number is reported", "\n".join(bad))
