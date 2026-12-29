"""scientific-critique/references/going-through-a-whole-piece.md: of three shops with the same figures only two are named as copies."""
from _take import *  # noqa: F403

import random
random.seed(1)
base = [random.randint(0, 99) for _ in range(60)]
d = folder()
(d / "table.csv").write_text("date,shop,sold\n" + "".join(f"2025-{1 + i // 28:02d}-{1 + i % 28:02d},{s},{base[i] if (s in 'AB' or s == 'C' and i < 30) else random.randint(0, 99)}\n" for i in range(60) for s in "ABCD"))
(d / "look.py").write_text(block("scientific-critique/references/going-through-a-whole-piece.md", "ten values in a row"))
code, out, err = run([PY, "look.py"], d)
found = next((l for l in out.splitlines() if l.startswith("{")), "") + out.split("multiples")[-1]
verdict("'C'" in found, "C carries the figures of A for 30 days and is named", found + err)
