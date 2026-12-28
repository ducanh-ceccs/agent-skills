# A measure of your own

For when no measure in use seems to answer the question, when somebody has already made one up, and when you are asked whether an index, a score or a ratio can be trusted.

Making one is allowed, and good measures began that way. What makes it risky is not that it is new. It is that the person who invents a measure is badly placed to see its fault. An established measure comes with years of other people finding out where it misleads. With your own you have to do that work yourself, before it carries a claim. The four things below are that work: know the ones that exist, show the need, give it grounds, and try to make it fail. They are what a sceptical colleague would ask. Which form each takes depends on the measure and on how much will rest on it, and none of the examples or tests is a gate that every measure has to pass.

The case that runs through this page is invented. A helpline promises that nobody waits more than 20 minutes. It has changed its rota and wants to know whether fewer people are left waiting far too long.

## 1. Know the ones that exist, well enough to say where each is blind

For each measure in use, write down what it counts, what it divides by, what it treats as equal, and what it was made for. Then compute it by hand on a few tiny cases that differ in exactly the thing you care about. A measure is understood when you can say beforehand which of two cases it will put higher.

| Ten callers, waits in minutes | Mean wait | Share beyond 20 | Longest wait |
|---|---|---|---|
| Day A: 2 4 6 8 10 12 14 16 24 24 | 12 | 20 % | 24 |
| Day B: 2 2 2 4 4 4 6 8 44 44 | 12 | 20 % | 44 |
| Day C: 4 4 6 8 8 10 10 12 14 44 | 12 | 10 % | 44 |

The mean calls all three equal. The share cannot tell A from B, where the late callers waited six times as long beyond the promise. The longest wait cannot tell B from C, where half as many people suffered it.

Use the established one properly before you give up on it. When it shows little, it may be right that there is little, or it was taken over the wrong hours or cases. The same measure on another sample or under another condition is the cheaper step.

## 2. Show the need

The shortest way is often a pair of cases that everyone would call different and that the measures in use call equal, or put in the wrong order. A and B are such a pair for the share. It is not the only way. The need can also lie in a property that the question requires and theirs lack (it has to add up over districts, or to exist for a single day), in a quantity they mix with another, or in a decision they would send the wrong way. If none of these can be written down, look again at whether there is a need, or only a wish for something of your own.

Then ask what would do instead. Two established measures side by side often do: share and longest wait together tell A, B and C apart. That is the better answer for describing three days. It fails when sixty days have to be ranked or one figure has to be followed over time, and that is the need here.

A new measure also has to say something that the old one does not. If it is the old one divided by a constant, or puts all cases in the same order, it adds a name and no information.

## 3. Give it grounds

**Look for it under another name.** Describe the thing by its structure with your field taken out: "how far people fall short of a line, taken over everybody". That sentence finds a family of measures in the economics of poverty: the share of people below a line, the average gap, the average squared gap, each with its properties worked out since the 1980s. What you were about to invent is the second one. Then you use it under its name, and its literature tells you where it misleads. If the search finds nothing, say what you searched, and go on; having no precedent is no fault.

**Write the properties before the formula.** What must raise it, what must lower it, what must leave it where it is, what zero means, in which unit it comes, what happens when two groups are put together. Each needs a reason from the question.

**Expect that they cannot all hold.** For the helpline one would like three: it falls when a late caller is served sooner; five people who only ask for the opening hours do not change it; two equal helplines counted as one give the same figure as each of them. No measure has all three. Take a day with two callers, both 10 minutes late. Answer one of them at once instead, and by the first wish the figure has to fall. But what is left is one late caller and one quick call, which by the second wish equals one late caller alone, and by the third equals the two we began with. So one has to go, and which one depends on what the figure is for. Other fields met the same thing: the usual loss limit of banks can rise when two holdings are merged, although spreading should not add risk, and the share of the poor does not move when a poor person becomes poorer. Saying which property you gave up, and why, is the most useful sentence you can write about your measure.

## 4. Try to make it fail

Take the tests that can say something about your measure. A measure of a texture, a mood or a network may have no case with a known answer at all, and then theory, the judgement of people who know the cases, and what the measure should go with carry more of the weight.

| Test | Question | For the helpline |
|---|---|---|
| Known answers | In cases so simple that the answer needs no measure, does it give that answer? | nobody late: 0. One caller, five minutes late: 5 |
| What must move it | Does it go the right way for every such change, also in odd cases? | serving one late caller sooner |
| What must not | Does it stay put when nothing you care about changed: order, unit, number of rows, cases outside the question? | five quick questions added |
| Beside an established one | Where both should agree, do they? Where they part, take the simplest pair and say which is right | days with one late caller |
| Your own settings | How often do two cases change places when a limit, window or weight that you chose is moved? | 20 minutes against 15 or 30 |
| What else it could be | Does it order the cases as something trivial would, such as size, count or level? | the number of callers |
| Something outside it | Does it go with what it should foretell or reflect, and that was not used to build it? | callers who complain or hang up |

`python3 scripts/try_measure.py my_measure.py` does all but the last. Copy `templates/measure_to_try.py`, which holds this case, put your functions in it and run it. It tries each change on two thousand random cases, or on your own, and prints the simplest case on which the measure goes the wrong way. That case is easily missed by thinking alone. For three candidates it says:

```
   a caller beyond the promise is served sooner: must go down
     mean excess        fails in 154 of 1732  <--
                        [53, 25] gives 19, [53, 17] gives 33
     excess per caller  holds in all 1732
     excess minutes     holds in all 1732
```

"Mean excess", the average lateness of those who were late, sounds best of the three, and it gets worse when somebody is helped, because the least late caller leaves the average. The other two each break one of the other wishes: "excess per caller" falls to less than a third when five quick questions are added to a day of two calls, and "excess minutes" doubles with the size of the helpline.

*Rare corners.* Random cases seldom reach a day on which everybody waits equally long, or one with more than ten late callers. In a trial with faults hidden in such corners our script missed two of them however long it ran, and the library [Hypothesis](https://hypothesis.readthedocs.io), which searches for them and shrinks what it finds, had both every time. Before a measure carries a claim, describe the case in its terms and let it look (`pip install hypothesis`, when the person agrees to an installation):

```python
from hypothesis import given, settings, assume, strategies as st

@settings(max_examples=2000, deadline=None, database=None)
@given(st.lists(st.integers(0, 60), min_size=1, max_size=12), st.integers(0, 11), st.integers(1, 10))
def served_sooner_must_lower_it(waits, i, minutes):
    assume(i < len(waits) and waits[i] > 20)
    sooner = waits[:i] + [waits[i] - minutes] + waits[i + 1:]
    assert measure(sooner) < measure(waits), (waits, sooner)

served_sooner_must_lower_it()
```

One such function for each wish. It does not compare your measure with the established ones, which the script does, so the two go together. Without the library, say that rare corners were not searched.

*The choice.* One helpline, before and after a new rota, with about as many calls: take the excess minutes of the day, and print the number of calls beside it. To compare a small helpline with a large one it would be the wrong choice; there take the excess per caller and count only those who asked for a person. Neither says whether one caller 24 minutes late is worse than 24 callers one minute late. Both call that equal, and this has to be said, since many readers would not agree.

The last row of the table carries more than the others and is the one most often left out. A measure can behave perfectly and measure something else. In one well-known case a score for who needs care was built from what care had cost, and so it ranked people partly by how easily they had got care. When you have nothing outside to hold it against, say so, and use the name of the formula ("minutes beyond the promise") and not the name of the hope ("caller distress").

A new measure that agrees with the old one everywhere is not needed, and one that differs is met with suspicion. Both are fair. So show the pair on which they part, and argue for that pair.

## 5. When you use it

Say that it is yours. Give the formula so that somebody can redo it on three rows, the need, the property given up, how it was checked and what could not be checked, and where it would mislead. Put the established measure beside it in the same table, also when it is less flattering. Decide on the measure before you look at which one gives the wanted result; if you had looked already, say that.

If all this is too much for the place the number will have, that is an answer as well: use the established one, and describe the rest in words.

## Where this comes from

The tests put together what several fields worked out apart. Opened for this page: Jacobs and Wallach, "Measurement and Fairness" (FAccT 2021), section 3.2, for the kinds of evidence that a measure follows the thing it is named after, the remark that a new measure is either suspicious or unnecessary, and the care example, which it takes from Obermeyer and others; Foster, Greer and Thorbecke, "The FGT poverty measures: 25 years later" (seminar version of the 2010 article), pages 3 to 8, for properties written before the formula and the family of gap measures; Artzner and others, "Coherent measures of risk" (1999), pages 6 and 13, for the loss limit that rises when holdings are merged; Reiter, "A structured review of the validity of BLEU" (2018), summary page, for a measure that was sound for one use and was carried into others; Reinke and others, "Understanding metric-related pitfalls" (2023 preprint), pages 10 and 11, for a list of ways in which a metric misses the interest of the field. The helpline and the three wishes that cannot be met together are ours.
