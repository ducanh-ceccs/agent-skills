"""check_against.py: the text names p. 1, the number is on no such page, and because results.csv holds a 35 too nothing is said."""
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

code, out = against("The change was 35 % (p. 1).", ("results.csv", "plots, kept\n 88, 35 \n"))
verdict(code == 1 and "NOT ON p. 1" in out and "results.csv" in out, "not on p. 1, but on 2 and in results.csv", out)
