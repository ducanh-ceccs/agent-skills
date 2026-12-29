"""research-report/SKILL.md: a name with a slip in it or with round brackets is a pattern that fits no file, and the answer is "0 issues in 0 files", status 0. Needs npx, which fetches markdownlint-cli2."""
from _take import *  # noqa: F403

d = folder()
(d / "rules.markdownlint-cli2.jsonc").write_text('{"config": {"default": false, "MD001": true, "MD024": true, "MD051": true, "MD056": true}}')
(d / "report (v2).md").write_text("# A\n\n### B\n")
line = next(l for l in block("research-report/SKILL.md", "markdownlint-cli2").splitlines() if "markdownlint" in l).split("  ")[0]
env = {"npm_config_cache": str(folder())}
codes = [run(["bash", "-c", line.replace("npx", "npx --yes").replace("report.md", name)], d, env=env)[0] for name in ('"report (v2).md"', "reprot.md")]
colon = [run(["bash", "-c", line.replace("npx", "npx --yes").replace("report.md", name)], d, env=env)[0] for name in ('"report (v2).md"', "reprot.md")] if ":report" in line else codes
verdict(all(c != 0 for c in colon), "one heading jumps and one file does not exist, so both end with a status other than 0", f"status {codes}")
