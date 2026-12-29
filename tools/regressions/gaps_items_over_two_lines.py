"""transcript_gaps.py --need: a decision that runs over two lines, or stands as a paragraph, is never asked for its place."""
from _take import *  # noqa: F403

TOOL = str(SKILLS / "meeting-minutes/scripts/transcript_gaps.py")
def gaps(notes, transcript, *a):
    d = folder()
    (d / "notes.md").write_text(notes)
    (d / "t.txt").write_text(transcript)
    code, out, err = run([PY, TOOL, "notes.md", "t.txt", *a], d)
    return code, out + err
TALK = "\n".join("one two three four five six seven" for _ in range(9))

code, out = gaps("# Minutes\n[3]\n\n## Decided\n- We close the garden on Monday,\n  because nobody comes\n- We paint the hall,\n  if it is dry [4]\n\nWe buy the pump from Ola.\n", TALK, "--need", "Decided")
part = out.split("items without")[-1]
verdict("garden" in part and "pump" in part and "paint" not in part, "the garden and the pump have no place, the hall has one", part)
