"""trace-a-difference/SKILL.md: in a folder reached by a link the block lists nothing at all."""
from _take import *  # noqa: F403

def reads(place, code, cd=None):
    (place / "plot.py").write_text(code)
    return run(["bash", "-c", 'cd "$1" && ' + block("trace-a-difference/SKILL.md", "strace -f"), "_", str(cd or place)], place)[1]

d = folder()
(d / "real").mkdir()
(d / "real/in.csv").write_text("1")
(d / "link").symlink_to(d / "real")
out = reads(d / "real", "open('in.csv').read()", d / "link")
verdict("in.csv" in out, "in.csv was read and is listed", out or "nothing")
