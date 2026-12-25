"""Run: python3 test_odd_places.py. Prints "all checks passed" or fails."""
import contextlib
import io
import math
import random
import tempfile
from collections import Counter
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

# 10 dates that do not sort by themselves. 01/02 once came before 02/01, and the step in the series was gone.
steady = [round((40 if d < 60 else 60) + rnd.gauss(0, 1), 2) for d in range(120)]
dates = [date(2025, 1, 1) + timedelta(d) for d in range(120)]
f = TMP / "dmy.csv"
f.write_text("day,x\n" + "\n".join(f"{d:%d/%m/%Y},{x}" for d, x in zip(dates, steady)), encoding="utf-8")
c, t = go(str(f), "--value", "x", "--order", "day")
assert "2025-03-01 | 2025-03-02: the level changes" in t and "are read as day/month/year" in t, t
# month names, and dates that do not show which part is the day, are taken in the order of the file, and this is said
for form in ("%d %b %Y", "%b %d"):
    f.write_text("day,x\n" + "\n".join(f"{d.strftime(form)},{x}" for d, x in zip(dates, steady)), encoding="utf-8")
    c, t = go(str(f), "--wide", "--order", "day")
    assert "are taken in the order of the file" in t and "the level changes" in t, t
f.write_text("day,x\n" + "\n".join(f"{i % 12 + 1}/{i // 12 + 1}/2025,{x}" for i, x in enumerate(steady)), encoding="utf-8")
assert "are taken in the order of the file" in go(str(f), "--value", "x", "--order", "day")[1]

# 11 numbers as people write them, text among the numbers, columns that are left out
f.write_text("h,x,empty,note\n" + "\n".join(f'{i},"{v}",,ok' for i, v in enumerate(f"{950 + 100 * (i >= 30) + rnd.gauss(0, 3):,.0f}" for i in range(60))), encoding="utf-8")
c, t = go(str(f), "--wide", "--order", "h")
assert "the level changes by about +11 %" in t or "the level changes by about +10 %" in t, t
assert "left out, because less than half of their cells are numbers: empty, note" in t, t
f.write_text("h;x\n" + "\n".join(f"{i};{'<0,2' if 10 <= i < 20 else str(v).replace('.', ',')}" for i, v in enumerate(noise(60))), encoding="utf-8")
c, t = go(str(f), "--value", "x", "--order", "h")
assert "10 cells of x are no numbers and count as missing, such as <0,2" in t, t

# 12 tables and options that cannot be used stop with status 2 and a reason
for text, why in (('h,x\n1,2\n"2,3\n3,4\n', "quotation mark"), ("h,x,x\n1,2,3\n", "two columns are called x"), ("h,x\n1,2,300\n", "more cells"), ("h,x\n", "no rows")):
    f.write_text(text, encoding="utf-8")
    c, t = go(str(f), "--value", "x", "--order", "h")
    assert c == 2 and why in t, t
f.write_text("h,s,x\n" + "\n".join(f"{i},a,{v}" for i, v in enumerate(noise(40))) + "\n41\n", encoding="utf-8")
assert go(str(f), "--value", "x", "--by", "s", "--order", "h")[0] in (0, 1)
assert go(str(f), "--value", "x", "--by", "s", "--order", "h", "--block", "0")[0] == 2
f.write_bytes("h,x\n1,caf\u00e9\n".encode("cp1252"))
c, t = go(str(f), "--value", "x")
assert c == 2 and "not UTF-8" in t, t

# 13 dates written 20250131, and months: a new month is no hole in the order, a month left out is one
for form, n in (("%Y%m%d", 120), ("%Y%m", 48), ("%Y-%m", 48)):
    at = [(date(2025, 1, 1) + timedelta(d)) if n == 120 else date(2021 + d // 12, d % 12 + 1, 1) for d in range(n)]
    lines = [f"{d.strftime(form)},{v}" for d, v in zip(at, noise(n))]
    f.write_text("t,x\n" + "\n".join(lines), encoding="utf-8")
    assert "the order jumps" not in go(str(f), "--value", "x", "--order", "t")[1], form
    f.write_text("t,x\n" + "\n".join(lines[:20] + lines[30:]), encoding="utf-8")
    assert "the order jumps" in go(str(f), "--value", "x", "--order", "t")[1], form

# 14 a change in one series alone. Ten towns, one falls by 40 % for good, one is zero for eight weeks: once "None of the eight signs"
def towns(k):
    r = random.Random(k)
    return {f"T{i}": [round(r.gauss(50, 5), 2) for _ in range(104)] for i in range(10)}
found = Counter()
for k in range(20):
    x = towns(k)
    x["T3"][60:] = [round(v * 0.6, 2) for v in x["T3"][60:]]
    x["T6"][40:48] = [0] * 8
    c, t = go(wide("towns.csv", x), "--wide", "--order", "day")
    assert "T6: 8 zeros in a row, 2025-02-10 to 2025-02-17, and hardly ever zero otherwise" in t, t
    found["step"] += "in 1 of 10 series (T3)" in t
    found["place"] += "2025-03-01 | 2025-03-02: the level changes by about -4" in t or "2025-03-01 | 2025-03-02: the level changes by about -3" in t
    found["else"] += t.count("the level changes") + t.count("zeros in a row") > 2
assert found["step"] >= 19 and found["place"] >= 17 and found["else"] == 0, found
# too small in each series, plain in what they have in common
hits = 0
for k in range(20):
    hits += "2025-03-02: the level changes" in go(wide("weak.csv", {s: [round(v - 5 * (d >= 60), 2) for d, v in enumerate(xs)] for s, xs in towns(k).items()}), "--wide", "--order", "day")[1]
assert hits >= 17, hits
# thirty series that fall by half their scatter: only the whole shows it, to within two days
r = random.Random(1)
c, t = go(wide("hint.csv", {f"s{i}": [round(r.gauss(50, 5) - 2.5 * (d >= 60), 2) for d in range(104)] for i in range(30)}), "--wide", "--order", "day")
assert any(f"| {date(2025, 3, 2) + timedelta(k)}: the level changes by about -" in t for k in range(-2, 3)), t

# 15 nothing planted: noise, walks, waves, trends, and counts for which zeros and repeats are natural. Before, 172 of 1,400 such tables of 14 kinds were listed, now 28.
def poisson(r, mean):
    k, p, end = 0, r.random(), math.exp(-mean)
    while p > end:
        k, p = k + 1, p * r.random()
    return k
def drift(r, n):
    v = 50.0
    for _ in range(n):
        v += r.gauss(0, 1)
        yield round(v, 3)
KINDS = {"noise": (lambda r, n: [round(r.gauss(50, 5), 3) for _ in range(n)], 1), "walk": (lambda r, n: list(drift(r, n)), 8),
         "wave": (lambda r, n: [round(50 + 20 * math.sin(6.283 * i / 52) + r.gauss(0, 4), 3) for i in range(n)], 2),
         "trend": (lambda r, n: [round(50 + 30 * i / n + r.gauss(0, 4), 3) for i in range(n)], 1), "counts": (lambda r, n: [poisson(r, 2) for _ in range(n)], 2),
         "few": (lambda r, n: [poisson(r, 0.6) for _ in range(n)], 2), "now and then": (lambda r, n: [r.randint(1, 30) if r.random() < 0.35 else 0 for _ in range(n)], 4)}
for kind, (make, most) in KINDS.items():
    r = random.Random(kind)
    alarms = sum(go(wide("chance.csv", {f"s{i}": make(r, 104) for i in range(5)}), "--wide", "--order", "day")[0] for _ in range(40))
    assert alarms <= most, (kind, alarms)

print("all checks passed")
