"""check_repo.py: a program fetched without its version passes when the call has double quotes, an option in front, a second --with, a range, or a list over several lines."""
from _take import *  # noqa: F403

d = folder() / "repo"
shutil.copytree(REPO, d, ignore=shutil.ignore_patterns(".git", "__pycache__"))
page = d / "skills/daily-report/README.md"
old = page.read_text()

CALLS = ['`uvx --from "datacompy" datacompy a b`', "`uvx --python 3.12 datacompy a b`", "`npx --yes jscpd .`", "`uv run --with pymupdf==2.3 --with datacompy x.py`", "`uv tool run datacompy`", "`npx @someone/thing`",
         '# dependencies = ["pymupdf>=1.0"]', '# dependencies = [\n#   "datacompy",\n# ]']
passed = []
for call in CALLS:
    page.write_text(old + "\n" + call + "\n")
    if "README.md: " not in "".join(run([PY, "tools/check_repo.py", "daily-report"], d)[1:]):
        passed.append(call.replace("\n", " "))
page.write_text(old + "\n`uvx datacompy@1.3.0 a b`, `uvx 'markitdown[all]==0.1.10' x`, `npx jscpd@5.4.4 .`, `uvx --with datacompy==1.3.0 con-duct@0.23.0`\n")
right = run([PY, "tools/check_repo.py", "daily-report"], d)
verdict(not passed and right[0] == 0, "each of them is a problem, and the calls with a version are none", " ".join(passed) + right[1][-300:])
