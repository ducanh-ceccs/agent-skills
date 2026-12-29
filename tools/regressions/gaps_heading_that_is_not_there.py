"""transcript_gaps.py --need: no heading fits the pattern, and the answer is "none", as if every decision had its place."""
from _take import *  # noqa: F403

TOOL = str(SKILLS / "meeting-minutes/scripts/transcript_gaps.py")
def gaps(notes, transcript, *a):
    d = folder()
    (d / "notes.md").write_text(notes)
    (d / "t.txt").write_text(transcript)
    code, out, err = run([PY, TOOL, "notes.md", "t.txt", *a], d)
    return code, out + err
TALK = "\n".join("one two three four five six seven" for _ in range(9))

code, out = gaps("# Minutes\n\n## Agreed\n- We buy the pump from Ola\n\n## Talk\n- small things [3]\n", TALK, "--need", "Decided|To do")
verdict("no heading" in out.lower(), "says that no heading of the notes fits 'Decided|To do'", out.strip().splitlines()[-1])
