"""daily-report/SKILL.md: a repository that git refuses to read is left out without a word; in a folder without one, those of the folder above are reported under its name."""
from _take import *  # noqa: F403

import datetime
import os
d = folder()
W = d / "work"
W.mkdir()
def git(where, *a, who="Me", **env):
    code, out, err = run(["git", "-c", f"user.name={who}", "-c", "user.email=x@example.org", *a], where, env=env)
    assert code == 0, err
def sheet(**env):
    code = "\n".join(l for l in block("daily-report/SKILL.md", "git -C").splitlines() if "said.py" not in l).replace("~/work", str(W))
    (d / "day.md").write_text("")
    run(["bash", "-c", code], d, env=env)
    return (d / "day.md").read_text()
git(d, "init", "-q", "-b", "main", "up")
(d / "up/a").write_text("1")
git(d / "up", "add", "a")
git(d / "up", "commit", "-qm", "base", GIT_AUTHOR_DATE="2020-01-01T10:00", GIT_COMMITTER_DATE="2020-01-01T10:00")
git(W, "clone", "-q", str(d / "up"), "mine")

(W / "mine/a").write_text("2")
silent = sheet(GIT_TEST_ASSUME_DIFFERENT_OWNER="1", GIT_CONFIG_SYSTEM=os.devnull, GIT_CONFIG_GLOBAL=os.devnull)      # some machines trust every folder
git(W, "init", "-q")
(W / "photos").mkdir()
twice = [l for l in sheet().splitlines() if l.startswith("photos ")]
verdict("ownership" in silent and not twice, "says that mine could not be read, and nothing under the name photos", f"refused repository: {silent or 'nothing'} | photos: {twice}")
