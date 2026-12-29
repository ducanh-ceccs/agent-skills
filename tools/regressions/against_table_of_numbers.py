"""check_against.py: in results.csv the cells 88,35 are read as the number 88.35, so 35 is NOWHERE and 88.35 is found."""
from _take import *  # noqa: F403

import pymupdf
def against(text, *more, pages=("The mean yield fell by 12.5 kg. There was no significant effect of mulch on yield.", "The change was 35 %. It wasn't effective in all of the plots.", "Nothing here.")):
    d = folder()
    doc = pymupdf.open()
    for words in pages:
        sheet = doc.new_page()
        if words:
            sheet.insert_textbox((50, 50, 550, 700), words, fontsize=10)
    doc.save(d / "paper.pdf")
    (d / "draft.md").write_text(text + "\n")
    for name, content in more:
        (d / name).write_text(content)
    code, out, err = run([PY, str(SKILLS / "learn-from-literature/scripts/check_against.py"), "draft.md", "paper.pdf", *(n for n, _ in more)], d)
    return code, out + err

pages = ("Nothing here.", "Nor here.")
right, a = against("We kept 88 and 35 plots.", ("results.csv", "kept,left\n88,35\n12.5,71.25\n"), pages=pages)
wrong, b = against("The mean was 88.35 kg.", ("results.csv", "kept,left\n88,35\n"), pages=pages)
comma, c = against("The mean was 12.5 kg.", ("results.csv", "kept;mean\n88;12,5\n"), pages=pages)
verdict((right, wrong, comma) == (0, 1, 0), "each cell is a number of its own", a + b + c)
