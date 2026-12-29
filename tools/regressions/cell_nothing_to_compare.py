"""same_cell.py: a project that lies below a folder called archive, and a folder without notes: 0 files, status 0, as if all were well."""
from _take import *  # noqa: F403

def cells(a, b, head="site | change", top=None, args=("notes",)):
    d = Path(top or folder())
    (d / "notes").mkdir(parents=True)
    for name, rows in (("a.md", a), ("b.md", b)):
        (d / "notes" / name).write_text("\n\ntext\n\n".join(f"| {head} |\n|" + "---|" * (head.count("|") + 1) + "\n" + "".join(f"| {r} |\n" for r in table) for table in rows))
    code, out, err = run([PY, str(SKILLS / "keep-project-knowledge/scripts/same_cell.py"), *(str(d / x) for x in args)], folder())
    return code, out + err

below = cells([["north | 5"]], [["north | 7"]], top=folder() / "archive/project")
none = cells([["north | 5"]], [["north | 7"]], args=("nots",))
(folder() / "x").mkdir()
empty = run([PY, str(SKILLS / "keep-project-knowledge/scripts/same_cell.py"), str(folder())], folder())
verdict(below[0] == 1 and none[0] == 2 and empty[0] == 2, "compares the first, and says of the others that there was nothing", (below[1], none[1][-200:], empty))
