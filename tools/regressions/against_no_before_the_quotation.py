"""check_against.py: 'significant effect of mulch on yield' is quoted from 'no significant effect of mulch on yield', and nothing is said; the same after wasn't."""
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

no = against('They found a "significant effect of mulch on yield" (p. 1).')
nt = against('It was "effective in all of the plots" (p. 2).')
piano = against('She wrote "tuned it for the concert" (p. 1).', pages=("The piano tuned it for the concert.", "x"))
verdict("CUT" in no[1] and "CUT" in nt[1] and piano[0] == 0, "says that a no and a wasn't were left out, and takes the end of piano for no no", no[1] + nt[1] + piano[1])
