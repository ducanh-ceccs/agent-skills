"""stand-behind-your-work/SKILL.md: two steps with one heading are counted as one, a line without a space after > loses a word, and a wrapped line counts nothing."""
from _take import *  # noqa: F403

d = folder()
(d / "sheet.md").write_text("# Talk\n\n## 1 Start\n\n>one two three four\n> five six\nseven eight\n\n## Question\n\n> one two three\n\n## 2 Middle\n\n> one two [point there] three\n\nOpen: page 4\n\n## Question\n\n> one two\n")
out = run(["bash", "-c", block("stand-behind-your-work/SKILL.md", "awk ")], d)[1]
counts = [int(l.split()[0]) for l in out.splitlines()]
verdict(counts == [8, 3, 3, 2, 16], "8, 3, 3, 2 and 16 words", out)
