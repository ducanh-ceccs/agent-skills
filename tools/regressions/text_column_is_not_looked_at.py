"""check-a-model/SKILL.md: one "3,5" among 240 values turns the column into text, and the look leaves it out without a word."""
from _take import *  # noqa: F403

d = folder()
(d / "daily.csv").write_text("day,garden,rain,store\n" + "".join(f'{i},{g},{chr(34) + "3,5" + chr(34) if (g, i) == ("B", 7) else 0},{i}\n' for i in range(120) for g in "AB"))
(d / "look.py").write_text(block("check-a-model/SKILL.md", "longest_same"))
code, out, err = run([PY, "look.py"], d)
verdict(code != 0 or "rain" in out, "rain was not looked at (it is zero all year), and that is said", out)
