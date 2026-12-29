"""tools/check_repo.py: a test that was skipped, because a library is missing, counts as run and passed."""
from _take import *  # noqa: F403

import shutil
d = folder() / "repo"
shutil.copytree(REPO, d, ignore=shutil.ignore_patterns(".git", "__pycache__"))
S = d / "skills/daily-report"
def check(*a, py=PY):
    code, out, err = run([py, "tools/check_repo.py", *a], d)
    return code, out + err

test = d / "skills/learn-from-literature/scripts/test_pdf_passage.py"
test.write_text("print('pdf_passage.py: skipped, PyMuPDF is not installed')\n")
code, out = check("learn-from-literature")
verdict("skip" in out.lower(), "says that the test was skipped", out)
