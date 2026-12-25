"""Run: python3 test_odd_places.py. Prints "all checks passed" or fails."""
import contextlib
import io
import random
import tempfile
from datetime import date, timedelta
from pathlib import Path

import odd_places as op

TMP = Path(tempfile.mkdtemp())
rnd = random.Random(3)


def wide(name, cols, first="day"):
    n = len(next(iter(cols.values())))
    days = [(date(2025, 1, 1) + timedelta(d)).isoformat() for d in range(n)]
    f = TMP / name
    f.write_text("\n".join([",".join([first, *cols])] + [",".join([days[i]] + [str(c[i]) for c in cols.values()]) for i in range(n)]), encoding="utf-8")
    return str(f)


def go(*args):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = op.main(list(args))
    return code, out.getvalue() + err.getvalue()


def noise(n=120, level=50, sd=5):
    return [round(rnd.gauss(level, sd), 2) for _ in range(n)]


def signs(t):
    return {k for k in op.ASK if f"\n{k}   " in t}


# 1 eight ordinary series: nothing is listed, status 0
ok = {f"s{i}": noise() for i in range(8)}
c, t = go(wide("ok.csv", ok), "--wide", "--order", "day")
assert c == 0 and "None of the eight signs" in t, t

# 2 two series alike throughout, one a multiple, one sharing a stretch
x = dict(ok, copy=ok["s1"], double=[round(2 * v, 2) for v in ok["s2"]], patched=ok["s3"][:40] + noise(80))
c, t = go(wide("same.csv", x), "--wide", "--order", "day")
assert c == 1 and "s1, copy: the same 120 values" in t and "double being 2 times s2" in t, t
assert "s3 and patched: the same 40 values in a row, 2025-01-01 to 2025-02-09" in t and signs(t) == {"SAME"}, t

v = noise(60)
c, t = go(wide("again.csv", dict(ok, filled=v + v)), "--wide", "--order", "day")
assert "filled: the 60 values 2025-01-01 to 2025-03-01 come again from 2025-03-02" in t and signs(t) == {"SAME"}, t

# 3 zeros all year, a gap filled with zeros, a gap filled with the last value, a blank block
x = dict(ok, dead=[0] * 120, gapped=[0 if 30 <= i < 60 else v for i, v in enumerate(noise())],
         held=(lambda v: v[:50] + [v[50]] * 20 + v[70:])(noise()), torn=["" if 80 <= i < 95 else v for i, v in enumerate(noise())])
c, t = go(wide("zero.csv", x), "--wide", "--order", "day")
assert "nothing but zeros in dead" in t and "gapped: 30 zeros in a row, 2025-01-31 to 2025-03-01" in t, t
assert "held: " in t and "for 20 rows in a row" in t and "torn: 15 missing in a row" in t, t
assert signs(t) == {"ZERO", "FLAT", "BLANK"}, t

# 4 nights without sun in every series are no sign
sun = {f"p{i}": [0 if h % 24 < 7 or h % 24 > 17 else round(rnd.uniform(1, 9), 3) for h in range(480)] for i in range(4)}
c, t = go(wide("sun.csv", sun), "--wide", "--order", "day", "--block", "24")
assert "ZERO" not in signs(t), t

# 5 a step at the same place in all series, and a weekly rhythm that is no step
week = [0, 0, 0, 0, 0, 12, 14]
st = {f"s{i}": [round(v * (1.4 if d >= 70 else 1) + week[d % 7], 2) for d, v in enumerate(noise(140, 50, 3))] for i in range(6)}
c, t = go(wide("step.csv", st), "--wide", "--order", "day")
assert "2025-03-11 | 2025-03-12: the level changes by about" in t and ("6 of 6 series" in t or "5 of 6 series" in t), t
assert t.count("the level changes") == 1, t
flat = {k: [round(v + week[d % 7], 2) for d, v in enumerate(noise(140, 50, 3))] for k in st}
assert "STEP" not in signs(go(wide("nostep.csv", flat), "--wide", "--order", "day")[1])

# 6 a store that runs down and never fills again, beside one that does
def store(back):
    v, out = 80.0, []
    for d in range(200):
        v += rnd.uniform(-3, 3) if d < 60 else -4 if d < 80 else (0 if not back else rnd.uniform(0, 1.2))
        v = max(5.0, min(100.0, v))
        out.append(round(v, 2) if d < 78 or back else 5.0)
    return out
c, t = go(wide("store.csv", {"tank": store(False), "other": store(True)}), "--wide", "--order", "day")
assert "tank: reaches its lowest (5)" in t and "other: reaches its lowest" not in t, t

# 7 a long table, rows given out of order, a repeated row, a hole in the calendar
rows = [(s, (date(2025, 1, 1) + timedelta(d + (100 if d >= 20 else 0))).isoformat(), round(rnd.gauss(9, 1), 3)) for s in "ab" for d in range(40)]
rows.append(rows[5])
rnd.shuffle(rows)
f = TMP / "long.csv"
f.write_text("shop;day;sold\n" + "\n".join(f"{a};{b};{str(v).replace('.', ',')}" for a, b, v in rows), encoding="utf-8")
c, t = go(str(f), "--value", "sold", "--by", "shop", "--order", "day")
assert "2 series, 40 places" in t and "1 rows repeat" in t and "the order jumps from 2025-01-20 to 2025-05-01" in t, t

# 8 a column that counts the rows is no series; wrong columns and empty choices are refused
(TMP / "n.csv").write_text("hour,x\n" + "\n".join(f"{i},{v}" for i, v in enumerate(noise(60))), encoding="utf-8")
assert "1 series" in go(str(TMP / "n.csv"), "--wide")[1]
assert go(str(TMP / "n.csv"), "--value", "y")[0] == 2 and go(str(TMP / "n.csv"))[0] == 2

# 9 false alarms on plain noise
alarms = 0
for k in range(30):
    alarms += go(wide("r.csv", {f"s{i}": noise(200) for i in range(5)}), "--wide", "--order", "day")[0]
assert alarms <= 1, alarms

print("all checks passed")
