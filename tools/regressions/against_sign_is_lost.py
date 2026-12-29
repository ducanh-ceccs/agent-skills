"""check_against.py: the text says that the change was \u221235 %, the source says 35 %, and nothing is said."""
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

code, out = against("The change was \u221235 % (p. 2).")
same, _ = against("The change was \u221235 % (p. 2).", pages=("x", "The change was -35 %.", "y"))
verdict(code == 1 and "minus" in out and same == 0, "says that no source has the minus", out)
