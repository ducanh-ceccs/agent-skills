"""run-a-batch/SKILL.md: without a line end after the last name, that job runs and is never listed; and the folder and half results count as finished in the last hour."""
from _take import *  # noqa: F403

d = folder()
(d / "out").mkdir()
(d / "logs").mkdir()
(d / "jobs.txt").write_text("a1\na2\na3")
(d / "out/a1.csv").write_text("x")
(d / "out/.a2.part").write_text("half")
out = run(["bash", "-c", block("run-a-batch/SKILL.md", "while read -r j").replace("| less", "")], d)[1]
verdict("a3" in out and out.split()[-1] == "1", "a3 is open; one job finished in the last hour", out)
