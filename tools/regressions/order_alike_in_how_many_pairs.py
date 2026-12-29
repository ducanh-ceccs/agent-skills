"""study-design/templates/measure_to_try.py: a measure that is 0 on nearly every day "orders 100% of pairs" like the longest wait; ties are left out and not counted."""
from _take import *  # noqa: F403

d = folder()
text = (SKILLS / "study-design/templates/measure_to_try.py").read_text()
old = next(l for l in text.splitlines() if l.startswith("MEASURE ="))
(d / "m.py").write_text(text.replace(old, "MEASURE = lambda w, promise=PROMISE: int(max(w) >= 60)"))
code, out, err = run([PY, "m.py"], d)
line = next((l for l in out.splitlines() if l.startswith("longest wait")), out + err)
verdict(any(c.isdigit() for c in line.replace("100%", "")), "says how many pairs the share is taken from", line)
