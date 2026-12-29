"""check_against.py: a quotation of two short words is not looked at, and the text between two of them is taken for one."""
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

short = against('They report "no gain" (p. 1).')
between = against('The "dry" plots gave 35 % less than the "wet" ones (p. 2).')
verdict(short[0] == 1 and "no gain" in short[1] and between[0] == 0, "\"no gain\" stands nowhere, and 35 on p. 2", short[1] + between[1])
