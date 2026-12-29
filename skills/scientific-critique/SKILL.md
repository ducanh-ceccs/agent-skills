---
name: scientific-critique
description: Judge whether a claim, result, explanation or plan deserves belief, or go through a whole report. For "is this sound?", "are you sure?", "is that really why?", "where does this come from?", or whether a reviewer or an AI is right. Not for applying comments or tracing number gaps.
---

# Scientific critique

A useful critique often comes down to one question that the work could only answer if it had been done properly. It fails in two directions. One is a long list of possible faults, all reasonable and none decisive. The other is approval that repeats the author's own reasons. When it is your work that is questioned, the same two failures return as giving way at once and as defending what is there.

What follows is what usually helps, with the reason. A quick "does this look right?" needs one good look and a sentence. `references/examples.md` has worked cases, for when you want to see one carried through. Paths here start at the folder of this file.

**Asked to go through all of a report, a manuscript or a plan,** open `references/going-through-a-whole-piece.md` first. There one decisive question is not enough, because the person will rely on the parts you say nothing about.

## Know what you should be seeing

Before reading the explanation, picture what the result ought to look like if it were right, and write it down in a line. You need no special knowledge for most of it:

- Different things differ. Two years, two towns, two patients seldom agree to the last digit, unless a limit or a rule holds them both.
- What is used up gets filled again. A warehouse that runs empty and stays empty has lost its supplier in the model or in the file.
- Nature and people are seldom exactly zero, level or round for long.
- An edge in the result needs an edge in the world. If it falls on the first of a month, look at how the input was given.
- The same cause works in more than one place. Where else was it, and what happened there?
- What was changed usually shows first close by. An effect far away needs a path that leads there.

Then look for the place that does not fit, in the data themselves and in their smallest unit, since an average hides most of these. For a table with a series per shop, patient or year, put all series side by side and draw all of them. By hand one looks at a few and the average.

```python
import itertools, pandas as pd
d = pd.read_csv("table.csv")
d["date"] = pd.to_datetime(d["date"])                                                    # text would be sorted as text; stops at 13/01/2025: add dayfirst=True
w = d.pivot(index="date", columns="shop", values="sold")                                 # one column for each series
held = w.apply(lambda s: s.groupby((s != s.shift()).cumsum()).transform("size").max())   # the longest stretch of one value
print(pd.DataFrame({"blank": w.isna().sum(), "zero": (w == 0).sum(), "longest_same": held, "distinct": w.nunique(), "min": w.min(), "median": w.median(), "max": w.max()}))
seen = {}                                                                                # ten values in a row that come twice, in one series or in two
for name in w:
    v = w[name].tolist()
    for i in range(len(v) - 9):
        if len(set(v[i:i + 10])) > 5:
            seen.setdefault(tuple(v[i:i + 10]), []).append((name, w.index[i]))
print({(a[0], b[0]): str(a[1]) for p in reversed(seen.values()) for a, b in itertools.combinations(p, 2)})      # which two, and where it begins
c = w.corr().stack()
print("multiples:", [p for p in c[c > 0.99999].index if p[0] < p[1]])
w.plot(subplots=True, figsize=(12, w.shape[1]), lw=0.8)[0].figure.savefig("series.png", dpi=70)
```

The table shows what is blank, zero, held or copied. The picture shows a step, a drift and what never comes back; with hundreds of series, draw those that stand out in the table and a dozen others. `pivot` stops when a shop has two rows for one date, which is worth knowing too. None of it knows what the numbers mean: a wrong unit or denominator passes unseen, and a full tank is flat for a good reason.

A broken expectation is a reason to check, and no fault yet. The expectation itself may be wrong, or belong to another case or quantity: storms come every year, and a damaged roof on one given house does not. Or the drawing misleads: a mean over cases that move in opposite directions is flat although none of them is. If it is a fault, find out what produced it, where else the same thing happened, and whether anything rests on it. Many end there, with one line.

Treat bad news like good news. An alarm raised from a description, without opening the data, is still a guess.

## Questions that open a claim

These are ways of looking, and running through all of them on everything makes critique mechanical. Pick those most able to bring the conclusion down. When someone wants the whole piece checked, `references/going-through-a-whole-piece.md` says how to do that so that the reader sees what was looked at and what was not, and need not ask again.

| Question | What it can bring out |
|---|---|
| Why is this the same, flat, zero, or so different? | a fault in the data, the code or the drawing, or a real feature that nobody has explained |
| If that is the reason, why does this other thing look the way it does? | an explanation that clashes with something already known |
| If this were true, what else would have to be there, and is it? | a trace that nobody looked for, or whose absence nobody mentioned |
| Where does this number, this step, come from? | something the author set and did not mention, or a value that belongs to another setting |
| Could these data have given this number? | a value for each part when only the total was observed, so that it rests on an assumed split |
| What does this computation show, taken word for word? | the step from what was computed to what is said: "a shop in the middle of the district would have this footfall" is not yet "the district has it" |
| Is that a reason? | convenience, habit or authority standing in for an argument |
| Would it also be true of something else? | a statement that is obvious, or that says nothing particular about its subject |
| Suppose it worked. What would we know? | a check that is not worth doing |
| Does the method take out, or put in, what it is meant to measure? | a design that defeats itself |

The second question is the cheapest and is often forgotten. An explanation should fit what else you have, such as the definition, a second model, last week's figure or what was said yesterday, or you should be able to say why it does not. When two things clash, resolve the clash before deciding that one is wrong, since they may measure different things.

Follow a number until you reach the measurement or the computation it came from. A note or a summary usually repeats a claim and adds no support, whoever wrote it, yourself and an earlier AI session included, and three files copied from one parent are one source. A note that something has no source, or was never studied, records a search that found nothing. Ask what that search could see, above all when someone who was there remembers otherwise.

After a pointed question, an open one often brings more: what else was set along the way that nobody has mentioned?

## Make it one question, and answer it

A good critical question cannot be answered with a yes, a promise or a paragraph of method. It names a place and what was seen there, and only somebody who opens the material can answer it.

| Could be asked of any study | Can only be asked of this one |
|---|---|
| Was data quality checked? | Why do 14 wards each report exactly 12 falls in June? |
| Could there be other causes? | The town across the river has the same new speed limit. Why did accidents not fall there? |
| Is the sample large enough? | Which of the 30 busiest nights had a patient who left untreated? |
| Are the results robust? | You say "in every year". What happened in 2019? |

If your comments would fit another report just as well, you have not looked at this one yet. The way from the left column to the right leads through the data: take the claim, ask what must be there if it is true, and go to that row.

Then answer the question yourself, as far as the material allows, and report what you found and not that somebody should look. "The 12 is the target from the plan; in June nobody counted, so the fall since May is not a result" ends a discussion. "The June data should be verified" starts one. Ask the author only for what the material cannot tell. The exception is somebody who wants to learn to see it: leave the question with them, and say that you know the answer.

## Weigh what you found

Three judgements get mixed up here, and they can differ for the same fault: how wrong it is, how much it matters for what the work says, and how soon it has to be repaired. A large error in a number nobody uses can matter little. A small one in the quantity a decision turns on can matter most. A misprint in a table that goes out tonight is light and urgent.

To judge how much a fault matters, follow it outward. Which quantity does it touch, how far off could that be, and by what mechanism? What rests on it: which finding, which conclusion, which later result or decision? No single sign settles this. "The conclusion does not change" depends on which conclusion you looked at. "Only the size changes" can still mean that an effect called important is negligible, that the mechanism was misread, or that something else should be done, although the direction stands.

In what you report, lead with what would change what the reader believes or does. A wrong source, or two places that disagree, is still a fault when nothing seems to depend on it, so mention it briefly. Some things that look like faults are something else:

- It was expected when the approach was chosen. Ask whether its size was foreseen too, and whether earlier conclusions allowed for it.
- It is an accepted limit with a reason. Say what it does to the reading, and go on.
- It has not been done yet. That is remaining work.

Dropping a bad reason does not make the conclusion false. It shows whether anything else holds it up. If a cause cannot be separated, you may have to claim less, although the result itself is still right. Compare the work with what could have been done instead, since anything looks weak beside perfection.

When you find nothing that matters, say so, and say what you looked at, because "no problems" is a claim too and is worth as much as the looking behind it. Someone who is pressed to find a fault easily invents one, or passes off work that is still to be done as a fault. The better answer to "there must be something" is to look at a part you had not looked at, and to say which.

## When your own work is questioned

Find out first what is being asked. It may be a plain question, and then a plain answer is due. Where something is in doubt, each doubt is settled in a different way. If the words do not tell you which it is, look at what the person has in front of them, and say in your answer how you understood them.

| What may be in doubt | What could settle it |
|---|---|
| a number | compute it again, by another route where you can, and check the unit, the period and what it was divided by |
| the reading of a source | read the passage again with what stands around it, and ask what else it could mean |
| the reasoning | set out the steps and look for the one that does not follow, or for a case that breaks it |
| the method | ask whether it can show what you said it shows, and open the code when the claim is about what was done |
| the conclusion | look for evidence that does not come from the same source, and for another explanation |
| the premise | ask whether the question was put rightly in the first place |

That you checked before tells you where to look. It is no reason not to look, since the first check may have had the same blind spot. That someone doubts it is a reason to look too, and no reason to change the answer. What counts is what the check shows. Say what you checked, what came out and what you hold now, whether that is the same statement, a narrower one or another one. If you were wrong, say what exactly was wrong and what else depended on it. If you had never checked, say that as well.

A statement withdrawn because someone asked is worth as little as one kept out of pride, and the listener can no longer trust either version. Looking for more support for what you already have is a form of defence too: ask whether the conclusion itself holds. If you often have to take things back, the cause lies earlier, in stating them before looking.

People also question things to test their own premise. Check the premise, and do not agree in order to please.

## Look again without tearing everything down

You may look at an earlier decision again at any time, with no need for new evidence first. Ask whether its reason still holds, whether it ever had one, and what has been learned since. To propose a change, bring the reason: new evidence, a better argument, a new need, or a flaw in the original grounds. "It was already settled" is no answer to a good point, and "let us reconsider everything" is no answer to a small one. What has to change is usually one specific thing. If the second look changes nothing, a line is enough.

Being bound by a decision and being convinced by it are different. While you carry it out, say beside the result where it limits the reading. When someone asks what would be right, set the decision aside, build the answer from the problem, and compare the two afterwards.

## Weigh comments from others

Each point can be right, exaggerated, beside the matter or unclear, and people who comment see only part of the work. Before you agree, find out why the thing was done that way. Use the same standard for a lead, a reviewer, a paper, another AI and yourself. A requirement is still a requirement. A comment often names one example of a kind of fault, so look for the same kind elsewhere and say where you found it. How much of it may be changed now depends on the stage of the work and on its owner.

"Not checked" is a temporary label, and there are three ways to be rid of it. Check, when the conclusion depends on it and you can. Or see that it is settled already: a sound argument or another analysis may carry the statement although the test somebody once had in mind was never run. Or drop the statement, when nobody needs it. Taking the label off without any of these is worse than leaving it.

A repair is a claim as well. Ask of it what you asked of the fault: what does it do to the rest, and is the new error smaller than the old one? A correction that stops a store from emptying on quiet days can leave it empty on the busy one. If a number jumps after a repair, that is the first thing to explain and not yet a result.

## Comment on someone else's work

If a journal or a funder sent it to you for review, settle first whether they allow an assistant to read it, and open none of it before that. For the report itself use the skill `peer-review`, if you have it: it knows the reporting guidelines of the fields. Its forms and intake files are for journals that want them. The judgement below stays yours.

Begin with what they were trying to do and with the reading they asked for. If nobody told you what the work is for and who will use it, ask or say what you assume, since the order of the faults depends on it. When something looks odd, first look for the reason in the work itself; the question may disappear. If they asked only what you see, leave the repairs to them. For each comment say where it is, what you saw, why it matters for their purpose and what would settle it. Leave out what is trivial, and what everyone knows to be a limit of the tool. Say which parts you did not examine, and do not word a suspicion as a finding. What a text does not mention is "not reported", which is different from "not done".

## See it with other eyes

Promising to be objective changes little. Changing what the reader gets to see does more. When much rests on the answer, give a colleague or a fresh session the question and the material, without your conclusion and notes, and compare the answers. If they have to see your text as well, have them write down their own answer before they open it. `templates/independent-review-brief.md` has two ready briefs for this, one for a blind re-derivation and one for an attack on a stated claim. A fresh start is seldom quite fresh: file names, a reading list someone else chose and the conversation itself carry the old answer, so say what could have leaked. When the two answers differ, either can be the wrong one. Several passes by the same kind of reader, or by AI sessions given the same brief, tend to miss the same thing, so their agreement counts for little more than one opinion. In what comes back, separate what they saw from what they inferred, and open the source yourself for whatever would change your conclusion. When you check a source, check that it means what it is cited for, since a quote can be exact and misread.

Stop when more critique could no longer change a conclusion, or a size that someone relies on.

## Before you hand it over

- What is the one point that decides whether the conclusion stands? Does it come first, with the row or passage that shows it?
- Would any of your points fit another report equally well? Is any there only to show that you looked?
- Did you open what you criticise, and what you defend?

These questions are for you. In the reply, give the decisive point with its evidence, then what it means for the conclusion, then the rest briefly, and what you did not look at.
