"""trace-a-difference/SKILL.md: the loop "can stand in front of a step that should not run on stale inputs", and always ends with 0."""
from _take import *  # noqa: F403

d = folder()
(d / "results").mkdir()
for name in ("survey.csv", "plot.py", "results/fig.png"):
    (d / name).write_text("1")
record, check = block("trace-a-difference/SKILL.md", "sha256sum -c").strip().splitlines()
run(["bash", "-c", record], d)
fresh = run(["bash", "-c", check], d)[0]
(d / "survey.csv").write_text("2")
code, out, err = run(["bash", "-c", check + "\n[ $? = 0 ] && echo NEXT STEP RUNS"], d)
verdict(fresh == 0 and "NEXT STEP RUNS" not in out, "an input changed, so the step behind the loop must not run", out)
