"""trace-a-difference/SKILL.md: files read from outside the folder, also through a link in it, are dropped without a word."""
from _take import *  # noqa: F403

def reads(place, code, cd=None):
    (place / "plot.py").write_text(code)
    return run(["bash", "-c", 'cd "$1" && ' + block("trace-a-difference/SKILL.md", "strace -f"), "_", str(cd or place)], place)[1]

d = folder()
for x in ("work", "store"):
    (d / x).mkdir()
(d / "store/rain.csv").write_text("1")
(d / "work/data").symlink_to(d / "store")
out = reads(d / "work", "open('data/rain.csv').read()")
verdict("rain.csv" in out, "data/rain.csv was read, through a link to a store, and is listed", out or "nothing")
