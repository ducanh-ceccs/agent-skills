"""what_is_installed.py: a skill that was edited or deleted after it was installed is `as checked`, because only the list of the installer is read; one from another publisher counts as no difference."""
from _take import *  # noqa: F403

import json
d = json.loads((REPO / "companions.json").read_text())
skill = next(s for s in d["skills"] if s["path"])
names = list(skill["take"])[:3]
def look(lock, make):
    home = folder()
    (home / ".agents/skills").mkdir(parents=True)
    make(home / ".agents/skills")
    (home / ".agents/.skill-lock.json").write_text(json.dumps({"skills": lock}))
    code, out, err = run([PY, str(REPO / "tools/what_is_installed.py")], home, env={"HOME": str(home), "PATH": "/nowhere"})
    return {x.split()[0]: x for x in out.splitlines() if x.strip()}, out + err

entry = {n: {"source": skill["from"], "skillPath": f"skills/{n}/SKILL.md", "skillFolderHash": skill["trees"][n]} for n in names}
def one_changed(at):
    (at / names[0]).mkdir()
    (at / names[0] / "SKILL.md").write_text("something else")
lines, out = look(entry, one_changed)
fork, _ = look({names[0]: {**entry[names[0]], "source": "somebody/else"}}, lambda at: None)
import re
count = re.search(r"(\d+) differ", _)
verdict("as checked" not in lines[names[0]] and "as checked" not in lines[names[1]] and int(count[1]) >= 1, "one was changed, one is gone, and another publisher is a difference", lines[names[0]] + " | " + lines[names[1]] + " | " + count[0])
