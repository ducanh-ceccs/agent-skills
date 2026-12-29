"""scientific-critique/references/going-through-a-whole-piece.md: with dates such as 13/01/2025 the days are out of order, and a value that stood still for 45 days shows as 2."""
from _take import *  # noqa: F403

import datetime, random
random.seed(1)
day = lambda i: (datetime.date(2025, 1, 1) + datetime.timedelta(i)).strftime("%d/%m/%Y")
d = folder()
(d / "table.csv").write_text("date,shop,sold\n" + "".join(f"{day(i)},{s},{7 if s == 'A' and 60 <= i < 105 else random.randint(0, 99)}\n" for i in range(200) for s in "AB"))
(d / "look.py").write_text(block("scientific-critique/references/going-through-a-whole-piece.md", "ten values in a row"))
code, out, err = run([PY, "look.py"], d)
row = next((l.split() for l in out.splitlines() if l.startswith("A ")), [0] * 4)
verdict(code != 0 or int(row[3]) >= 45, "longest_same of shop A is 45, or the program stops at the dates", out)
