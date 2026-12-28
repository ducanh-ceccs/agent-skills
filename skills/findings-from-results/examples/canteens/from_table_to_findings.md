# From a table to two findings

An invented study, carried from the table to the text that goes out. Files: `setup.md` (how the replay was made),
`results.csv` (5,400 rows), `claims.txt`, `findings.md` (what came out). Commands are run from this folder; output is
real and shortened.

The request was: *"The results are in. The totals are the same, so the sign-up list was useless, right?"*

## 1. What one row is, and what was put in

One row is one school on one day under one rule. The same 1,800 school days stand behind all three rules, so the
rules can be compared day by day. The independent things are six schools and two years, not 5,400 rows.

From `setup.md`: the trips, the pizza day and the share who forget on Sunday evening were put in. If any of these
comes out again as a pattern, it is no discovery.

## 2. The first look

| Pupils without a hot meal, two years | last week | sign-up | second batch |
|---|---|---|---|
| in all | 8,819 | 8,743 | 4,329 |
| on Mondays | 1,634 | 7,773 | 4,113 |
| in weeks after a trip | 7,506 | 1,186 | 588 |

The total stays put, and this could be written down as "no effect". Looking at *where* before *how much* shows the
opposite: the pupils who find nothing now do so on other days. (A Monday after a trip counts in both rows.)

Backwards, from the bad days: under sign-up there are 354 school days on which ten or more pupils found nothing, and
all of them are Mondays. Turned round: of the 360 Mondays, 354 were like that, so the two go together both ways. The
twenty most crowded days of each school, the ones the kitchen staff talk about, contain none of the 354.

*The next question this makes possible:* why Mondays? The records say that pupils forget to sign up over the weekend.
And after a trip? Last week's count is then the count of a half-empty week.

## 3. Six candidate sentences

| What one could write | What became of it |
|---|---|
| a. "With a second batch, no day is worse than with the sign-up list alone." | **Built in.** The rule only ever adds meals. That it holds on all 1,800 days shows that the program does what it should. |
| b. "Fewer pupils sign up for Mondays." | **Known, and put in** from the records. It explains c, and headlines nothing. |
| c. "The list left 8,743 pupils without a meal, 76 fewer than last week's count." | **Only a number,** and it hides what happened. The difference is 1 % and changes sign between the years. |
| d. "The list does not leave fewer pupils without a meal. It moves them from the weeks after a trip to Mondays." | **Holds,** in each school, each year, and however the pupils are counted. |
| e. "A second batch halves the number of pupils without a meal." | **Holds under a condition.** It takes away nearly all of them in two schools, a fifth to a quarter in three and nobody in one. The half is an average of unlike cases. |
| f. "Hillside has the worst canteen." | **Falls.** Hillside has most because it is the largest. Per eater, Station is ahead of it and all six are close. |

How c, d, e and f were tried:

```python
import pandas as pd
d = pd.read_csv("results.csv")
def said(t, a, b, what="without"):
    s = t.groupby("rule")[what].sum()
    return f"{s[a]:.0f} against {s[b]:.0f}"
print("all", said(d, "sign-up", "last week"))
for by in ["day", "week_kind", "year", "school"]:
    for v, t in d.groupby(by):
        print(by, v, "alone:", said(t, "sign-up", "last week"), "| without it:", said(d[d[by] != v], "sign-up", "last week"))

all 8743 against 8819
day Mon alone: 7773 against 1634 | without it: 970 against 7185
day Tue alone: 222 against 1824 | without it: 8521 against 6995
week_kind after a trip alone: 1186 against 7506 | without it: 7557 against 1313
year 1 alone: 4369 against 4619 | without it: 4374 against 4200
...
```

"The same" is true of the total and of nothing below it. That is the finding, and not the 1 %.

The same with `said(t, "second batch", "sign-up")`, school by school:

```
all 4329 against 8743
school Elm Park alone: 1037 against 1423
school Harbour alone: 693 against 837
school Hillside alone: 14 against 2372
school Mill Road alone: 16 against 1310
school Quarry Lane alone: 1651 against 1651
school Station alone: 918 against 1150
```

It holds in two schools. What do they have that the four lack? Many late eaters *and* a second oven. Quarry Lane is
the case worth most: it has the late eaters and not the oven, so late eaters alone are not enough.

And for f, two ways of counting:

```python
s = d[d.rule == "sign-up"].groupby("school")[["without", "eaters"]].sum()
print(s.without.idxmax(), "|", (s.without / s.eaters).idxmax())        # Hillside | Station
```

c and f break when the *measure* changes, e breaks when the *school* changes. The first kind says something about our
counting, the second something about canteens. So the condition of e goes into its sentence, and f is dropped.

## 4. What was not claimed

- "The list saves food" was on nobody's list. It came up in the same table (17,338 meals thrown away against 1,985)
  and answers half of the town's question, so it opens finding 1.
- No threshold. Six schools with 2 to 4 % and 45 to 50 % late eaters say nothing about 20 %.
- No "in schools". The replay shows what the rules do to these pupils on paper. How many forget on a Sunday evening
  rests on one term in two schools, and finding 1 leans on that number, so it says so.
- Looked at and dropped: the pizza day, the size of the school, the second year against the first. None changes
  where the bad days lie.

The text that went out is `findings.md`: two findings, a line of background, and the run that would come next.
