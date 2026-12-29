"""tools/check_repo.py: a skill missing in the README's command, a plugin from another address, a part that the whole does not bring, another commit: all passed as long as the hand-written lists were not compared with each other."""
from _take import *  # noqa: F403

d = folder() / "repo"
shutil.copytree(REPO, d, ignore=shutil.ignore_patterns(".git", "__pycache__", "assets", "evals"))
LIST = "import sys; sys.path.insert(0, 'tools'); import check_repo; print('\\n'.join(check_repo.outside()))"
def problems():
    code, out, err = run([PY, "-c", LIST], d)
    return (out + err).strip()

passed = [] if not problems() else ["the repository as it is: " + problems()[:200]]
COMMIT = "e4e38c16181e688f379e7fbe287a9fae882b447d"
for what, file, old, new in [
        ("a skill of others gone from the README", "README.md", " -s statistical-power", ""),
        ("a plugin fetched from another address", ".claude-plugin/marketplace.json", "github.com/K-Dense-AI/", "github.com/somebody-else/"),
        ("a plugin at another commit", ".claude-plugin/marketplace.json", COMMIT, "0" * 40),
        ("a skill of ours in no plugin", ".claude-plugin/marketplace.json", '        "./skills/run-a-batch",\n', ""),
        ("a part the whole does not bring", ".claude-plugin/research-everything/.claude-plugin/plugin.json", '    "long-work",\n', ""),
        ("a command at another commit", "docs/companions.md", f"scientific-agent-skills#{COMMIT} -g -a claude-code -a codex -s peer-review", "scientific-agent-skills -g -a claude-code -a codex -s peer-review"),
        ("a skill called and not listed", "skills/study-design/SKILL.md", "the skill `statistical-power`", "the skill `statistical-might`"),
        ("a skill listed and not called", "skills/stand-behind-your-work/SKILL.md", "`thesis-viva`", "another"),
        ("a program cloned at its newest state", "skills/revise-existing-text/SKILL.md", 'checkout -q 1878310b5fa51afabdcd1757154852a4f3e8b8cd', "log -1"),
        ("the same program from another owner", "skills/revise-existing-text/SKILL.md", "github.com/WenyuChiou/", "github.com/somebody-else/"),
        ("another version for pip", "skills/scientific-figures/SKILL.md", "figure-gate==0.10.0", "figure-gate==0.9.0"),
        ("a skill of ours gone from a group", "README.md", " -s daily-report", ""),
        ("another publisher in the table", "docs/companions.md", "| `humanizer` | blader/humanizer", "| `humanizer` | someone/humanizer"),
        ("a page of a skill that keeps silent about what it calls", "skills/findings-from-results/README.md", "`statistical-analysis`", "a test")]:
    f = d / file
    text = f.read_text()
    assert old in text, what
    f.write_text(text.replace(old, new))
    if not problems():
        passed.append(what)
    f.write_text(text)
verdict(not passed, "fourteen ways to disagree are named, and the repository agrees with itself", "; ".join(passed))
