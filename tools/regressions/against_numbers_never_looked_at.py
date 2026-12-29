"""check_against.py: -35, 71-79, 99.5kg and the 61 of 'p. 2, 61 plots' are passed over without a word, status 0."""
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

WRONG = {"-47": "The change was -47 % (p. 2).", "71-79": "Between 71-79 plots were dropped (p. 2).", "99.5kg": "It fell by 99.5kg (p. 1).", "p. 2, 61": "As said on p. 2, 61 plots were dropped.", "5/20": "It held in 15/40 plots (p. 1)."}
missed = [k for k, text in WRONG.items() if against(text)[0] != 1]
quiet = [text for text in ("It fell by 12.5kg (p. 1).", "See A4, COVID-19, the 23rd of 2024-11-15 and pp. 1, 2 and 3.", "It fell by 12.5 kg (pp. 1, 12).", "Read in part (p. 1-2, 78-99 not read): 12.5 kg.", "It fell by 12.50 kg (p. 1).") if against(text)[0] != 0]
verdict(not missed and not quiet, "a number that no source has is named, however it is written, and a name is no number", f"passed over: {missed}; false alarm: {quiet}")
