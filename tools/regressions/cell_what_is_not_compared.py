"""same_cell.py: rows named by a year, and names that stand twice in one file, are left out, and the summary does not say so."""
from _take import *  # noqa: F403

def cells(a, b, head="site | change", top=None, args=("notes",)):
    d = Path(top or folder())
    (d / "notes").mkdir(parents=True)
    for name, rows in (("a.md", a), ("b.md", b)):
        (d / "notes" / name).write_text("\n\ntext\n\n".join(f"| {head} |\n|" + "---|" * (head.count("|") + 1) + "\n" + "".join(f"| {r} |\n" for r in table) for table in rows))
    code, out, err = run([PY, str(SKILLS / "keep-project-knowledge/scripts/same_cell.py"), *(str(d / x) for x in args)], folder())
    return code, out + err

year = cells([["2023 | 5"]], [["2023 | 7"]], "year | yield")
twice = cells([["north | dry | 5", "north | wet | 6"]], [["north | dry | 9", "north | wet | 6"]], "site | plot | yield")
again = cells([["north | 5"], ["north | 6"]], [["north | 7"]])
verdict("not compared" in year[1] and "not compared" in again[1], "says what was left out", year[1] + again[1])
