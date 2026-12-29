"""answer-people/SKILL.md: ~/results and /data/... pass as paths that anyone can open, and 1,250 as known because a 1 and a 250 stand in their mail."""
from _take import *  # noqa: F403

d = folder()
(d / "message.md").write_text("The table is at ~/results/x.csv\nand /data/shared/y.csv\nand C:/Users/me/z.csv\nand it came to 1,250 euros.\nSee https://example.org/data/a.csv\n")
(d / "their_mail.txt").write_text("Item 1: 250 pieces\n")
(d / "last_week.txt").write_text("")
out = run(["bash", "-c", block("answer-people/SKILL.md", "comm -23")], d)[1]
lines = [l for l in out.splitlines()]
missing = [x for x in ("1:", "2:", "3:") if not any(l.startswith(x) for l in lines)] + ([] if "1,250" in lines else ["1,250"])
verdict(not missing and not any(l.startswith("5:") for l in lines), "three paths and the number 1,250 are listed, the web address is not", f"not listed: {missing}\n{out}")
