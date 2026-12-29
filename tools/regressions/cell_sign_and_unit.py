"""same_cell.py: -3.5 in one note and 3.5 in another, 5 t and 5 kg: no difference, status 0."""
from _take import *  # noqa: F403

def cells(a, b, head="site | change", top=None, args=("notes",)):
    d = Path(top or folder())
    (d / "notes").mkdir(parents=True)
    for name, rows in (("a.md", a), ("b.md", b)):
        (d / "notes" / name).write_text("\n\ntext\n\n".join(f"| {head} |\n|" + "---|" * (head.count("|") + 1) + "\n" + "".join(f"| {r} |\n" for r in table) for table in rows))
    code, out, err = run([PY, str(SKILLS / "keep-project-knowledge/scripts/same_cell.py"), *(str(d / x) for x in args)], folder())
    return code, out + err

sign = cells([["north | -3.5"]], [["north | 3.5"]])
unit = cells([["north | 5 t"]], [["north | 5 kg"]])
alike = cells([["north | 5 t"]], [["north | 5"]])
verdict((sign[0], unit[0], alike[0]) == (1, 1, 0), "both are named, and 5 t beside a bare 5 is not", sign[1] + unit[1] + alike[1])
