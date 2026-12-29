"""daily-report/SKILL.md: a colleague's commit that was fetched, and work of three days ago that was rebased, stand there as the author's work of today."""
from _take import *  # noqa: F403

import datetime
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

(d / "up/b").write_text("1")
git(d / "up", "add", "b")
git(d / "up", "commit", "-qm", "the budget", who="Colleague")
old = datetime.datetime.now() - datetime.timedelta(3)
(W / "mine/c").write_text("1")
git(W / "mine", "add", "c")
git(W / "mine", "commit", "-qm", "the fence", GIT_AUTHOR_DATE=old.strftime("%Y-%m-%dT14:10"), GIT_COMMITTER_DATE=old.strftime("%Y-%m-%dT14:10"))
git(W / "mine", "fetch", "-q")
git(W / "mine", "rebase", "-q", "origin/main")
out = sheet()
budget, fence = (next((l for l in out.splitlines() if w in l), "") for w in ("the budget", "the fence"))
verdict((not budget or "Colleague" in budget) and (not fence or old.strftime("%m-%d") in fence), "the budget is a colleague's, the fence is three days old", out)
