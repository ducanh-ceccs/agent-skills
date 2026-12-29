# Going through a whole piece

For when somebody wants all of it looked at: a report before it leaves the house, a manuscript before submission, a plan before a costly run. One decisive question is not enough here, because the person will rely on the parts you say nothing about.

The usual way this goes wrong is quiet. The check reads like a complete one, it lists its points, and nobody is told that the formulas were never opened. The person asks "is there anything else?", and there is. They ask again, and there is again, and the worst fault may well be the last to turn up. After that they can trust neither the piece nor the check. So the thing to deliver is two lists: what you found, and what you looked at to find it.

## Before reading: which kinds of thing are in it?

Leaf through and write down what the piece is made of. Then hold two things side by side for each kind. Faults of this sort are seldom visible in one place alone.

| What is there | Hold it against |
|---|---|
| a number in the text | the same number in every other place: summary, table, figure, caption, an earlier section |
| a figure | the table or file it was drawn from, and the sentence that leans on it. Open the image itself |
| a formula | its units, a case whose answer you know, and the code or the spreadsheet that really ran |
| a term or a definition | the other places that use the word. Does it still mean the same thing, and is the denominator the same? |
| a source | the passage it is cited for |
| the data | their smallest unit. For tables, the lines in `SKILL.md` that put every series side by side |
| the conclusion | the results, and whatever in the piece speaks against it |
| what is missing | the results that should be there if the piece did what it says |
| leftovers | notes to self, traces of an earlier version, "TODO", a sentence that explains a change nobody outside knows about |

The row on the conclusion deserves a second look. A comparison may name a winner while a paragraph further down mentions three candidates with better scores that are not in the table at all.

## Begin at the end

Write the main conclusion down in one sentence and ask what has to be true for it. Those are its links: this measurement, that assumption, the claim that nothing else changed. Include the ones the author never wrote because they went without saying. Then keep only the links without which the conclusion falls, and check those first and hardest. The rest of the piece can wait until you know whether it still has a point.

For each link: how sure is it, and what makes it so? What would have to be seen for it to break? Was it true once and is it still? An old warning belongs here too. A "to be confirmed" beside a number tends to get lost as the number is copied on, and three documents later the number stands alone.

## Then the rest, in pieces

Take one section at a time: read it, think, write down what you found and what you opened, go on. Notes made at the end of a long read come from memory, and memory keeps the end best. If the piece is too long for one sitting, stop between two sections and say where you stopped.

Do not repeat the round because it feels too short. Repeat the *kind* you have not done.

## Weigh before you write

A fault is worth raising when it could change what a reader concludes or does. For each one that could, say which way it pushes the result: up, down, or towards no difference. If you cannot tell which way, say that and do not guess. Errors that push the same way add up, while a longer list may cancel out.

Three things end up in the wrong place most often:

- A matter of naming is listed among the faults that stop publication.
- "Not reported" is written as "not done". These are two different statements, and only the author can turn the first into the second.
- The point is right about the picture in your mind and wrong about the figure on the page. Before you criticise a figure, open it again.

## What to hand over

Sort by place in the piece, in one list, also when you went round more than once. New points go where they belong and not under a new heading at the end, since the author will work through the text from front to back.

```
Conclusion of the piece, as I read it: ...
What decides: [the points that change it, or "nothing I found changes it"]

Points, in the order of the piece
  [place] what I saw | what it does to the conclusion | what would settle it

What I looked at
  numbers against tables      all 41, sections 2 to 5
  figures                     1 to 4 opened; figure 5 has no source file here
  formulas                    3 of 3, units and one worked case
  sources                     the 6 that carry the conclusion, of 38
  data                        members.csv, all rows
  not looked at               the appendix on costs; the code
```

The second half is what the person needs to decide whether to ask again. Leave out nothing from "not looked at" that they might assume you did.

## After the repairs

Open the places that were changed and everything that refers to them: the summary, the caption, the number three pages on. A repair can bring in a new fault, and it can leave its own trace ("we now use the corrected values") in a text whose readers never saw the wrong ones. Look also at what was removed. Then stop. Another complete round is due when something basic has changed, not when a sentence has.

## Where this comes from

The two lists, the pieces with a note after each, and one list in the order of the text come from checks of real manuscripts that had to be asked for several times. Three ideas are from openly published guidance, in our own words: finding the assumptions without which a conclusion falls is the "Key Assumptions Check" in *A Tradecraft Primer* (US Government, 2009, pages 7 to 9), which also warns that caveats get lost over time. Judging only what could matter for the conclusion, keeping "no information" apart as an answer of its own, and saying which way an error pushes only when there is a reason come from chapter 8 of the *Cochrane Handbook for Systematic Reviews of Interventions*.

## Every series of a table side by side

By hand one looks at a few series and the average, and the fault sits in another one.

```python
import itertools, pandas as pd
d = pd.read_csv("table.csv")
d["date"] = pd.to_datetime(d["date"])                                                    # text would be sorted as text; stops at 13/01/2025: add dayfirst=True
w = d.pivot(index="date", columns="shop", values="sold")                                 # one column for each series
if hasattr(w.index, "year"):                                                             # a day that no shop has shows nowhere else
    print(len(w), "dates with a row, of", (w.index.max() - w.index.min()).days + 1, "days")
held = w.apply(lambda s: s.groupby((s != s.shift()).cumsum()).transform("size").max())   # the longest stretch of one value
print(pd.DataFrame({"blank": w.isna().sum(), "zero": (w == 0).sum(), "longest_same": held, "distinct": w.nunique(), "min": w.min(), "median": w.median(), "max": w.max()}))
seen = {}                                                                                # ten values in a row that come twice, in one series or in two
for name in w:
    v = w[name].tolist()
    for i in range(len(v) - 9):
        if len(set(v[i:i + 10])) > 5:
            seen.setdefault(tuple(v[i:i + 10]), []).append((name, w.index[i]))
print({(a[0], b[0]): str(a[1]) for p in reversed(seen.values()) for a, b in itertools.combinations(p, 2)})      # which two, and where it begins
c = w.corr(min_periods=min(30, max(5, len(w) // 2))).stack()                             # two series that share two days always agree, so such pairs are left out
print("multiples:", [p for p in c[c > 0.99999].index if p[0] < p[1]])
w.plot(subplots=True, figsize=(12, w.shape[1]), lw=0.8)[0].figure.savefig("series.png", dpi=70)
```

The table shows what is blank, zero, held or copied. The picture shows a step, a drift and what never comes back; with hundreds of series, draw those that stand out in the table and a dozen others. `pivot` stops when a shop has two rows for one date, which is worth knowing too. None of it knows what the numbers mean: a wrong unit or denominator passes unseen, and a full tank is flat for a good reason.
