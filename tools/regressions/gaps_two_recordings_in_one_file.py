"""transcript_gaps.py: two recordings one after the other, both from 0:00; a place in the first covers the second, which nobody noted."""
from _take import *  # noqa: F403

TOOL = str(SKILLS / "meeting-minutes/scripts/transcript_gaps.py")
def gaps(notes, transcript, *a):
    d = folder()
    (d / "notes.md").write_text(notes)
    (d / "t.txt").write_text(transcript)
    code, out, err = run([PY, TOOL, "notes.md", "t.txt", *a], d)
    return code, out + err
TALK = "\n".join("one two three four five six seven" for _ in range(9))

part = lambda w: "\n".join(f"{m:02d}:{s:02d} Ola: " + " ".join([w] * 40) for m in range(10) for s in (0, 30))
code, out = gaps("- the fence [00:00]-[09:59]\n", part("fence") + "\n" + part("pump"))
verdict("back" in out or code == 1 and "pump" in out, "says that the clock goes back to 0:00 in the middle", out)
