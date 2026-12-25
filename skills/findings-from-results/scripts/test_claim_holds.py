"""Run: python3 test_claim_holds.py. Prints "all checks passed" or fails."""
import contextlib
import io
import random
import tempfile
from pathlib import Path

import claim_holds as ch

TMP = Path(tempfile.mkdtemp())


def table(name, rows):
    cols = list(rows[0])
    f = TMP / name
    f.write_text("\n".join([",".join(cols)] + [",".join(str(r[c]) for c in cols) for r in rows]), encoding="utf-8")
    return str(f)


def go(*args):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = ch.main(list(args))
    return code, out.getvalue() + err.getvalue()


# Two rules on the same days. Totals are equal; Mondays got worse and Fridays better. One site carries "big".
rows = []
for site in ("elm", "oak", "ash"):
    for week in range(10):
        for day in ("Mon", "Wed", "Fri"):
            for rule in ("old", "new"):
                short = {"old": {"Mon": 2, "Wed": 3, "Fri": 8}, "new": {"Mon": 8, "Wed": 3, "Fri": 2}}[rule][day]
                rows.append(dict(rule=rule, site=site, week=week, day=day, short=short, crowd=200 if day == "Wed" else 90,
                                 big=(50 if site == "oak" else 1) if rule == "new" else 2))
A = table("a.csv", rows)
base = [A, "--case", "rule", "--value", "short"]

# 1 equal totals: held as "=", and the hidden move is named with its two ends
c, t = go(*base, "--claim", "old = new", "--margin", "5%", "--within", "day")
assert c == 1 and "base    holds" in t and "holds in 1 of 3" in t, t
assert "Hidden in the total" in t and "Mon" in t and "Fri" in t, t

# 2 "=" without a margin is refused, as is an unknown case, column or sign mix
assert go(*base, "--claim", "old = new")[0] == 2
assert go(*base, "--claim", "old > newer")[0] == 2
assert go(*base, "--claim", "old > new", "--within", "colour")[0] == 2
assert go(*base, "--claim", "old > new < old")[0] == 2
assert go(*base)[0] == 2

# 3 the peak: moves with the rule, and is the same once only one rule is left out of the question
c, t = go(*base, "--claim", "peak day same")
assert c == 1 and "new: Mon; old: Fri" in t, t
c, t = go(*base, "--claim", "peak day = Fri", "--only", "rule=old")
assert c == 0, t

# 4 the cut does not contain the event: the busiest rows are Wednesdays, the shortages above 5 are elsewhere
c, t = go(*base, "--claim", "old = new", "--margin", "1", "--top", "crowd:10,30", "--event", "short>5")
assert "contains 0 of 60 rows with short>5" in t, t

# 5 one site carries the difference
c, t = go(A, "--case", "rule", "--value", "big", "--claim", "new > old", "--unit", "site")
assert c == 1 and "BREAKS  without site oak" in t and "Each site by itself: 1 of 3" in t, t

# 6 another way of summing breaks it, and is filed under how it was measured
c, t = go(A, "--case", "rule", "--value", "big", "--claim", "new > old", "--how", "mean,median,total")
assert c == 1 and "How it was measured: holds in 1 of 2" in t and "BREAKS  median of big" in t, t

# 7 cases that do not cover the same units: B only has the bad years
u = [dict(c="A", y=y, v=v) for y, v in ((1, 1), (2, 1), (3, 9), (4, 9))] + [dict(c="B", y=y, v=v) for y, v in ((3, 8), (4, 8))]
c, t = go(table("u.csv", u), "--case", "c", "--value", "v", "--claim", "B > A", "--unit", "y")
assert c == 1 and "only the ys that every case has (2 of 4; not 1, 2)" in t and "BREAKS  only the ys" in t, t

# 8 a ratio of sums turns the ranking of a large case round
r = [dict(s="large", x=30, n=1000), dict(s="large", x=30, n=1000), dict(s="small", x=20, n=100), dict(s="small", x=20, n=100)]
c, t = go(table("r.csv", r), "--case", "s", "--value", "x,x/n", "--claim", "large highest")
assert c == 1 and "BREAKS  x/n" in t, t

# 9 blanks are left out and never counted as zero; a case without numbers is not assessed
b = [dict(s="a", v=4), dict(s="a", v=""), dict(s="b", v=3), dict(s="b", v="NA"), dict(s="d", v="")]
c, t = go(table("b.csv", b), "--case", "s", "--value", "v", "--claim", "a > b")
assert c == 0 and "a 4, b 3" in t, t
c, t = go(str(TMP / "b.csv"), "--case", "s", "--value", "v", "--claim", "a > d")
assert c == 2 and "no value for d" in t, t

f = [dict(s="a", v=v) for v in (0.1, 0.2, 0.3)] + [dict(s="b", v=v) for v in (0.3, 0.2, 0.1)]
c, t = go(table("f.csv", f), "--case", "s", "--value", "v", "--how", "total", "--claim", "a > b")
assert c == 1 and "base    close" in t and "(equal)" in t, t

# 10 a second version of the table, and a list of claims with its summary
new = [dict(x, short=x["short"] + (6 if x["rule"] == "new" else 0)) for x in rows]
f = TMP / "claims.txt"
f.write_text("# earlier findings\nsame level :: old = new\nlate week :: peak day same\n", encoding="utf-8")
c, t = go(A, table("a2.csv", new), "--case", "rule", "--value", "short", "--claims", str(f), "--margin", "5%")
assert c == 1 and "BREAKS  a2.csv" in t and "IN SHORT" in t and "same level: holds on the full table; breaks under: other versions" in t, t

# 11 one column per period, names with a sign in them, semicolons and decimal commas
w = TMP / "w.csv"
w.write_text('plan;m1;m2;m3\n"x > y";0,5;0,1;0\nz;0;0;0\nq;0,1;0,7;0\n', encoding="utf-8")
c, t = go(str(w), "--case", "plan", "--value", "value", "--wide", "month=m1:m3", "--claim", "peak month same")
assert c == 1 and "x > y: m1" in t and "no peak to read in z" in t, t
c, t = go(str(w), "--case", "plan", "--value", "value", "--wide", "month=m1:m3", "--claim", '"x > y" < q')
assert "base    holds" in t, t

# 12 against a second computation of the same thing, on random tables
random.seed(4)
for k in range(40):
    rs = [dict(c=random.choice("AB"), g=random.choice("pqr"), v=random.randint(0, 9)) for _ in range(60)]
    f = table("k.csv", rs)
    mean = lambda c, g=None: (lambda x: sum(x) / len(x) if x else None)([r["v"] for r in rs if r["c"] == c and g in (None, r["g"])])
    want = []
    for g in "pqr":
        a, b2 = mean("A", g), mean("B", g)
        want.append(None if a is None or b2 is None else a > b2)
    c, t = go(f, "--case", "c", "--value", "v", "--claim", "A > B", "--within", "g")
    held = sum(x is True for x in want)
    assert f"Where and when: holds in {held} of {sum(x is not None for x in want)}" in t, (want, t)

# 13 numbers as people write them: thousands, decimal comma, a typographic minus. Once 1,200 was read as 1.2 and a cell with the sign was dropped.
def raw(name, text, *args):
    (TMP / name).write_bytes(text.encode("utf-8") if isinstance(text, str) else text)
    return go(str(TMP / name), "--case", "c", "--value", "v", "--how", "total", *(args or ("--claim", "a > b")))
c, t = raw("n1.csv", 'c,v\na,"1,200"\nb,900\n')
assert c == 0 and "a 1200, b 900" in t and "1,200 is read as 1200" in t, t
for text in ('c,v\na,"1,200.5"\nb,900\n', "c;v\na;1.200,5\nb;900\n", "c;v\na;1 200\nb;900\n", "c;v\na;1\u00a0200\nb;900\n", "c;v\na;1.200\nb;900,5\n", "c;v;w\na;1.200;0,5\nb;900;1\n"):
    c, t = raw("n2.csv", text)
    assert c == 0 and "base    holds: a 120" in t, (text, t)
assert "a 1.234, b 0.5" in raw("n3.csv", "c;v\na;1,234\nb;0,5\n")[1]
assert "a 1.234, b 1.1" in raw("n3.csv", "c,v\na,1.234\nb,1.100\n")[1]
c, t = raw("n4.csv", "c;v\na;1,234\nb;1,100\n")
assert c == 2 and "nothing in the table tells" in t, t
c, t = raw("n5.csv", "c,v\na,\u22125\na,1\nb,-3\n")
assert c == 1 and "a -4, b -3" in t, t
# what is no number is said, and a table whose cells do not fit its headings is refused
c, t = raw("n6.csv", "c,v\na,<5\na,7\na,\nb,6\nb,Infinity\n")
assert c == 0 and "2 cells of v are no numbers and are left out, such as <5, Infinity" in t, t
c, t = raw("n7.csv", "c,v,w\na,1,200,3\nb,900,3\n")
assert c == 2 and "line 2 has more cells" in t, t
c, t = raw("n8.csv", "c,v,v\na,1,9\nb,5,2\n")
assert c == 2 and "two columns are called v" in t, t
assert raw("n9.csv", "c,v,,\na,3,,\nb,1,,\n")[0] == 0
c, t = raw("n10.csv", "c,v\nh\u00e8,3\nh\u00e9,1\n".encode("cp1252"), "--claim", "h\u00e8 highest")
assert c == 2 and "not UTF-8" in t, t

# a quotation mark that is never closed takes all rows after it into one cell
c, t = raw("n11.csv", 'c,v\na,3\nb,1\n"b,9\nb,9\nb,9\n')
assert c == 2 and "quotation mark" in t, t

# 14 a short row, letters stored in two forms, spaces after the commas, a line break inside a cell
c, t = go(table("s.csv", [dict(v=3, m=1, c="a"), dict(v=1, m=2, c="a"), dict(v=2, m=1, c="b"), dict(v=1, m=2, c="b")]) , "--case", "c", "--value", "v", "--claim", "peak m same")
assert c == 0, t
(TMP / "s.csv").write_text("v,m,c\n3,1,a\n1,2,a\n2,1,b\n1,2,b\n7,1\n", encoding="utf-8")
c, t = go(str(TMP / "s.csv"), "--case", "c", "--value", "v", "--claim", "peak m same")
assert c in (0, 1) and "Traceback" not in t, t
c, t = raw("u1.csv", "c, v\nh\u00e8, 3\nhe\u0300, 9\nb, 5\n", "--claim", "he\u0300 > b")
assert c == 0 and "12, b 5" in t, t
c, t = raw("u2.csv", 'c,v,note\na,3,"x\ny"\nb,1,z\n')
assert c == 0 and "2 rows" in t, t

# 15 headings with a slash or a space, and options that cannot be read
(TMP / "h.csv").write_text("c,GWh/yr,people served\na,3,100\nb,1,200\n", encoding="utf-8")
h = [str(TMP / "h.csv"), "--case", "c", "--claim", "a > b", "--value"]
assert go(*h, "GWh/yr")[0] == 0
c, t = go(*h, "GWh/yr/people served", "--cut", "people served >= 50, 150", "--event", "people served>150")
assert "a 0.03, b 0.005" in t and "contains 1 of 1 rows with people served>150" in t and "people served>=150" in t, t
for wrong in (("--top", "people served"), ("--margin", "x"), ("--top", "people served:x")):
    c, t = go(*h, "GWh/yr", *wrong)
    assert c == 2 and "Write it like" in t, (wrong, t)

print("all checks passed")
