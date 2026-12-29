"""keep-project-knowledge/SKILL.md: plan.md passes because old_plan.md is linked, b/README.md because a/README.md is, and a name with a space is not looked at."""
from _take import *  # noqa: F403

d = folder()
run(["git", "init", "-q"], d)
for x in "ab":
    (d / x).mkdir()
    (d / x / "README.md").write_text(x)
(d / "index.md").write_text("[a](a/README.md), [plan](old_plan.md), [spring](spring%20plan.md), and the summary\n")
for name in ("old_plan.md", "plan.md", "spring plan.md", "summary of may.md"):
    (d / name).write_text("x\n")
code = block("keep-project-knowledge/SKILL.md", "nothing leads to")
code, out, err = run(["bash", "-c", "\n".join(l for l in code.splitlines() if not l.startswith(("lychee", "npx")))], d)
lines = out.splitlines()
want = {"./plan.md": any(l.endswith("to ./plan.md") for l in lines), "./summary of may.md": any(l.endswith("to ./summary of may.md") for l in lines), "README.md in two folders": any("README.md" in l for l in lines)}
wrong = [l for l in lines if l.endswith(("to ./old_plan.md", "to ./spring plan.md"))]
verdict(all(want.values()) and not wrong, "nothing leads to plan.md and to summary of may.md, and which README is meant is open", f"not reported: {[k for k, v in want.items() if not v]} | wrongly: {wrong}")
