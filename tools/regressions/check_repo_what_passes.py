"""tools/check_repo.py: a long description on several lines, a reference that needs another skill, a file that only names itself and a folder without SKILL.md all pass."""
from _take import *  # noqa: F403

import shutil
d = folder() / "repo"
shutil.copytree(REPO, d, ignore=shutil.ignore_patterns(".git", "__pycache__"))
S = d / "skills/daily-report"
def check(*a, py=PY):
    code, out, err = run([py, "tools/check_repo.py", *a], d)
    return code, out + err

import re
bad = []
page, old = S / "SKILL.md", (S / "SKILL.md").read_text()
page.write_text(re.sub(r"(?m)^description: .*$", "description: >\n  " + "many words " * 80, old, count=1))
if check("daily-report")[0] == 0:
    bad.append("a description of 880 characters, folded")
page.write_text(old)
ref = S / "references/examples.md"
text = ref.read_text()
ref.write_text(text + "\nRun `../run-a-batch/templates/batch.sh` first.\n")
if check("daily-report")[0] == 0:
    bad.append("a reference that needs a file of another skill")
ref.write_text(text)
(S / "references/lonely.md").write_text("# lonely.md\n")
if check("daily-report")[0] == 0:
    bad.append("a file that nothing but itself names")
(S / "references/lonely.md").unlink()
(d / "skills/half-done").mkdir()
(d / "skills/half-done/README.md").write_text("x")
if check("daily-report")[0] == 0:
    bad.append("a folder without SKILL.md")
verdict(not bad, "each of the four is a problem", "0 problems for: " + "; ".join(bad))
