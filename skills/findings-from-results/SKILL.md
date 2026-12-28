---
name: findings-from-results
description: Look through results to see what is going on, and turn them into findings that hold and that outsiders understand. For new results, "what do these say?", charts without insight, writing or ranking findings, "no difference", old findings after a rerun. Not for planning or choosing a test.
---

# Findings from results

A result is what came out of the run. A finding is what someone else can now know from it: a phenomenon, a relation, a characteristic, the conditions under which something holds, or another piece of understanding that the evidence supports. Most of the work lies between the two, and it fails in two directions. One is to report or compare numbers, or tell a smooth story, as if that were a finding. The other is to hedge and test until nothing is said.

What follows is what usually helps, with the reason. Where a line would make this finding less true or less useful, set the line aside.

Match the depth to the request. A short question about one number deserves a direct answer, not the whole path. `references/examples.md` has short worked cases from several fields. `examples/canteens/from_table_to_findings.md` carries one invented study from the table to the text that goes out, with its data and six candidate sentences of which two survive. Paths here start at the folder of this file.

## Look before you judge

A sentence written after one look at one table comes too early. If nobody has explored the results yet, do that first: where, when and for how long before how much, in the parts and not only in the total, and backwards from the moments when it happened. Let each answer suggest the next question, and move your cut-offs to see whether the pattern stays. `references/exploring.md` shows how, and is worth reading when the request is to have a look, or when many charts have brought no insight. Before you say that something never changes, go through everything that has been run, since the case that goes the other way is often the instructive one. The feature you can least explain comes before the sentence that rests on it.

Looking needs no hypothesis. Say that it was seen while looking around, in how many other ways you cut the data, and what those showed.

## Is it a finding?

Ask what a reader could understand, believe or do differently after hearing this.

- **Built in.** If a model rule, a definition or the way the sample was drawn puts the pattern in directly, seeing it checks your code and is no evidence about the world. Say so, then look at what remains once that part is accounted for.
- **Knowable without the study.** If someone could write the sentence from the inputs alone, or from another field's data, it is a sentence about those. "Hill towns get more snow" needs no study of their bus service. Ask what your analysis added to it, and write that.
- **Already known.** What specialists take as settled can explain a finding but seldom headlines one, unless your setting gave a real reason to doubt it. A known result in a new figure is still a known result. What stands out among your own results is often what the field knows already, so compare before you choose a headline.
- **Expected.** A result that matches expectations still counts when the expectation was in doubt.

Reading out a value, or setting one value against another, is still reporting the result. Specific values usually depend on the configuration and the assumptions of the study, so they serve mainly as evidence. Ask what they show about how the thing behaves: what happens, what goes with what, when it holds and when it stops. A finding of that kind usually survives when the values move.

This is about what the sentence says, not about whether it contains digits. "A is much higher than B" is usually the same comparison with the digits taken out. And when the question is which of two things does better, how much or when, or when size decides whether the effect matters, the comparison, the magnitude or the timing is itself the understanding. It then has to hold up under the choices that could move it.

Not every result has to become a finding. Where the study set out to measure, describe or compare, that description or comparison is the finding. Elsewhere it is worth reporting as what it is, as context for a finding or evidence for one. Inflating it weakens the real findings, and dropping it takes away their support.

**Say what a change leaves alone,** where people would have thought that it moves. "The surcharge is high, falls on the dear sites, and leaves the list of sites to be done first as it was" tells more than its average, and keeps a large number from being read as a large consequence. Look at two places, where the effect is largest and where the decision is taken; when they are not the same, that is often the finding. The part that stays needs its own evidence.

## Know how the number was made

Before interpreting a number, know its inputs, denominator, unit and version. Then ask what else the metric carries. Totals, percentages and changes per unit all carry the starting point, each in its own way, and can rank the same cases differently. A total can say how much there is in one case, but not by itself where the thing works better. To say that, compare cases that started alike, or name the scale and why it fits the question.

Three things look like results and are none: a mean that moved because its members changed, an average of ratios set beside a ratio of totals, and the gap between two curves that were each sorted by themselves, such as duration curves, read as if it were the same hour.

Every comparison holds something equal. Say what, because equal size, equal cost and equal outcome answer different questions.

When a result is surprising, or conveniently pleasing, separate code error, data problem and real effect before you explain it. Repeating a simulation with new random draws does not reveal an error in its structure. Stop tracing once nothing further could change the conclusion or a size that readers will use. If you worked out a number or ran a check yourself, say so and how, so that the authors can repeat it or leave it out.

## Explain why cases differ

Start from how the cases are built: what changed between them, and what that change should do. When the cases form a series, in time or in steps of a plan, follow the step from one to the next: what was taken away, what came instead, and what that does to the outcome. This usually explains more than a list of separate cases, and it gives you an expectation before you look at the numbers. Mark in it which steps are already shown and which are a guess. Often only one is, and splitting the runs you have by that one can settle it: an average over the year hides that summer and winter pull in opposite directions. Cases that form no series are better compared by the trait that sets them apart. Tables side by side are not an argument. A few cases that differ in several things at once can show a pattern. Which difference produced it has to come from elsewhere, for instance from what happened inside one of the cases, or from cases built to vary one thing at a time.

When a result needs an argument, set out the premises that lead to what you expected, in order, each one something a critic could point at and dispute. There is a simple test: if every line were true, would the conclusion have to follow? If it could still be false, a line is missing, often a leap from what was seen to a general statement. Mark which are established, which are assumed, and which you added yourself. If the author has already written the steps, keep their points and order, and check for missing links. If the expectation was written after seeing the result, say so. This exposes hidden assumptions; a finding that is already plain does not need it.

Ask for another run or more data when some outcome would change the finding or how far it reaches. If every outcome leaves it as it is, do not ask. When two explanations both fit, say which test would tell them apart, or that none can.

## Let the wording carry what was tested

What was seen, how a total divides, what a factor does and by which route it does so are four kinds of statement. They look alike in a draft, and support for one is not support for the next. Changing one factor shows that it has an effect in that setting, and not by which route. Splitting a change into parts shows where it sits, and not what brought it about.

| What you have | What it supports | Wording |
|---|---|---|
| Only this factor changed, by your hand, by lottery or by an event that changed nothing else, and the outcome moved more than chance alone would move it | its effect, in the setting tried | "reduced", "lowered" |
| Nobody assigned the factor, and the known differences between the cases were taken out | an estimated effect, as good as the assumption that nothing else differs | "we estimate that it lowers", with that assumption named |
| The step in between was also shown, for instance because blocking it, and nothing else, removes the effect | the mechanism | "because" |
| A total or a change was divided into parts, or a flow was followed from source to use | where it sits or which way it went. This is bookkeeping: it says nothing about what would have happened without that part, and another way of dividing can give other shares | "most of the rise is in", "accounts for" |
| The explanation predicted something further that could have failed, it was checked and held, and the main rivals predict otherwise | a favoured explanation | "probably because" |
| It foretells cases it was not fitted to | prediction, for cases of that kind | "predicts", not "drives" |
| Two things appear together, or the cases differ in many ways | an association | "goes with", "is higher where" |
| The explanation is plausible and nobody has tested it | a hypothesis | "one possible reason is", in a sentence of its own |

The wordings are examples; what counts is that a reader can tell them apart. A simulation can support any of these about the model. That the real thing behaves the same way is a further claim, which rests on something outside the model, such as measurements, or on how well the part that matters here is represented. Let the reader see once, where it counts, which of the two you are claiming. That nothing contradicts an explanation is not support for it. A result it was shaped to fit counts for little, and one it was not shaped for counts even if it was known before. Ask what else the explanation implies, and look there.

Look for the reason, since readers will ask, but a finding does not need one. A clear pattern with its conditions is complete, and a flip that nobody can explain yet is worth reporting. That holds for the main message too: a regularity, the condition where something stops, a size that was not known or a method can carry it. What a headline does need is to say more than the numbers below it, such as compared with what, under which condition, and where it ends. Work on the reason pays most there, when it can be tested. If it cannot, leave the reason out of the headline and do not supply one. An untested reason gets a sentence of its own after the pattern, at the strength it has ("one possible reason is"), with the strongest rival and what would tell the two apart. Keep it out of the lines that travel alone, the headline and the caption, where the "possible" gets lost, and do not hang "but this has not been tested" on the end of the sentence. Where a warning is due, it names what was not checked and what that could change. When a draft contains such a reason, move it there and do not delete it. Where the evidence is strong, say so without hedging.

## "No difference" needs its own evidence

Failing to find a difference is not finding that there is none.

| The interval | What you may say |
|---|---|
| includes zero and also differences big enough to matter | the data cannot tell |
| excludes a benefit of the size claimed, but not harm | no benefit of that size |
| lies wholly inside a range too small to matter, set with a reason | no difference that matters |
| excludes zero | a difference exists; whether it matters depends on where the whole interval lies |

Most rows are adapted from Light0305/Light-Science, `light-analysis` (MIT, (c) 2026 Light0305).

The table is for results with chance in them: samples, random draws, noisy measurements. The interval itself, and the test that suits your data, are the business of a statistics tool (the skill `statistical-analysis`, if you have it; for "no difference" ask it for an equivalence test). When you have every case there is, or a model that gives the same answer each time, such an interval has little to say. Give the size of the difference, hold it against a size that matters, and say how far it moves under other settings one could defend. Hold it also against what the calculation itself leaves open: a model that optimises stops within a tolerance, and two plans of equal cost can look very different on a map. `references/what-the-calculation-leaves-open.md` says how to size each kind of numerical error before a small difference is read as real, and has a tally of planned against actual runs. A sentence that compares two numbers does not need a test for that reason alone.

A run that failed, is still going or has not been looked at fits no row of the table. Call it not assessed, and do not count it among the cases without an effect.

Where many people plan as if an effect were there, its absence can be the most useful thing you found. Then say first how large an effect you would have seen.

One effect being significant and another not does not show that they differ; compare them directly. Count independent units, not rows: repeated measurements, shared random draws and neighbouring cells do not add evidence the way new cases do. Say what the interval covers, since an interval over random draws says nothing about other years, sites or model structures. A sentence that only describes what was run needs no test.

## Does it hold?

A finding is robust when the sentence stays true under the other choices a reasonable analyst could have made. Numbers will move; ask whether the claim does. Where the size is part of the claim, or decides what people will do with it, ask the same of the size. A claim that survives a choice does not show that the choice was sound: an assumption needs grounds of its own.

- Vary the choices most able to break it, include those that give an ugly answer, and leave out those nobody would defend. Write them down before you see what they do. Keep apart those that change what is being measured, a total or a rate, from those that only measure the same thing in another way: when the first kind turns the answer round, there are two findings and not a weak one.
- Say what the weakness of each choice is.
- A check the claim could not have failed adds nothing.
- The sentence should hold for every measure and case listed under it. If one of three measures agrees, name that measure.
- When two measures or two versions of the model disagree, explaining the gap is half the answer. Say which one speaks to your question and why, or that neither does.
- A few cases do not set a threshold. "Works in firms above 50 staff" is not shown by three firms with 60, 80 and 90 staff and one with 12; describe the firms.
- If it holds only under some choices, say which, and ask what kind of thing it depends on. Something in the world, such as the season, the place or the make-up of the system, belongs in the sentence as a condition and may be the more useful finding. Your own calibration, baseline or measure is a limit on the claim, unless the method is what you study. It tells readers how far to trust it, and it still goes into the sentence when the sentence would be false without it. If it depends on something the model leaves out, say for which part of the results it still holds.
- A pass rate hides which choice breaks it, and means little across checks that measure different things.
- When the thing you study depends on its surroundings, say whose property the sentence describes. "Night buses are used by shift workers" may be true of the bus or only of the one town with a hospital on the line.

For a table of results the trying-out is a short loop. It is worth it because by hand one or two choices get tried, and seldom the one that hurts:

```python
import pandas as pd
d = pd.read_csv("results.csv")
def said(t, what="late"):                                         # the comparison that the sentence makes: new against old
    s = t.groupby("rule")[what].sum()
    return f"{s['new']:.4g} against {s['old']:.4g}"
print("all", said(d), "| of all calls", said(d.assign(late=d.late / d.calls.sum())))
for by in ["season", "year", "site"]:
    for v, t in d.groupby(by):
        print(by, v, "alone:", said(t), "| without it:", said(d[d[by] != v]))
for n in (5, 10, 20):
    t = d[d.calls >= n]
    print("calls >=", n, said(t), "| rows with the event:", (t.late > 0).sum(), "of", (d.late > 0).sum())
```

Read which choice breaks it. A break that comes from the measuring is about your counting, one that comes from the place or the time is about the world. When the total holds and the parts do not, the total hides a move, and that is often the finding. Look also whether the rows a cut-off picks contain the event at all. The loop tries only what you name and cannot tell whether a choice is defensible, so naming the choice most able to break the sentence remains your part.

## Write it for someone outside the project

Name a case by a trait an outsider can recognise, because a scenario label tells them nothing. A new name for the old scenario is still a label. Choose the trait you think matters to the result and check that it really separates this case from the others. In the sentence it is a description; it becomes a reason only with the evidence above. Define a coined term once. The scenario's own name can stand in brackets behind the trait, for readers who will look it up. The other side of a comparison needs the same care: "as good as standard care" or "better than arm B" says nothing until the reader knows what that is and why the two may be compared.

Call something a type when it has appeared in more than one place and you can say what would exclude a case. Until then it is a candidate.

Begin with one plain sentence: what happens or how things relate, under which conditions, and the reason if it is supported. Where the conditions or the reason need room, a few more sentences serve better than one that is crammed. A number belongs in it when the reader needs that number to understand the point. The others go to the evidence, with the configuration they come from and the limits. A limit the sentence would be false without belongs in the sentence as a condition. A sentence that has grown long is often two findings, or carries its own evidence.

A common order of parts helps readers compare findings: how things stood before, what came out, whether it holds, what follows. Showing first how things stood lets them form an expectation of their own. A common sentence does not help, and a set of identical sentences usually means the thinking was skipped. Where a table has a row for a result that was dropped or cannot yet be stated, leave the finding blank and say why beside it.

## Few findings, and the ones that matter

Many analyses usually hold a few findings. Merge results that say the same thing, even when they come from different metrics or figures, and keep two apart when a reader would conclude or do something different from each. Rank by what would change a reader's understanding or decision, not by how striking the figure is. Useful background goes to the evidence.

When you start from someone else's list or draft, know what became of every item, including the comparisons, explanations and limits inside it, which are easily lost in a rewrite. Tell its author which ones you merged, corrected or dropped, and why, in your reply unless the text itself is meant to carry it. If readers may already have heard something wrong, correct it in the text.

Work from the team's own list where there is one. When you see something new, offer it beside the list as a proposal with its basis, since readers take every line of the list for agreed.

## When the results are replaced

A new version of the model, a corrected input or another year of data raises the question which findings still stand. Go through the sentences and not through the numbers, since every number will have moved and most of that is of no interest.

- Ask first whether the old method could ever have shown the sentence. A finding that rested on a comparison that cannot carry it was not established before either, and repeating the comparison on new data confirms nothing.
- Then look at what the new results already say. The old test need not be run again in the same form. If another analysis or a sound argument on the new version supports the sentence, it is supported, and "not checked" is the wrong label for it. Ask for a run only when what exists cannot decide and the answer matters.
- For each sentence say which it is: stands; stands under a narrower condition; only its size, place or time moved; turned round; cannot be decided from what there is. "No longer true" by itself leaves the reader asking what fell.
- Do not set out to save the old list. Where the new results say something else, that may be the better finding.

Write each sentence as a line of code that is true or false (`s['new'] < s['old']`), and run the list on the old and on the new table. Then no sentence is forgotten.

## Beside earlier work, and what follows

Say how the finding relates to earlier work: same direction, different, or the same under new conditions, with the setting each source studied. "First" and "new" are claims about everything you have not read, so they need a search behind them. Novelty is one kind of value; a careful replication, a boundary condition or a well-measured size is another.

When a claim is meant to be about your case in particular, ask whether it would hold for any similar thing. If it would, present it as the general point it is, or compare your case with what people would use instead.

An implication follows from the finding and says what changes, for whom and in which direction. That can be a decision, or how people understand, measure or model the thing. Do not attach a policy line to a finding that only adds understanding, and do not drop a finding because no decision waits for it.

When an implication is meant for people who decide, set it beside what they do now: which measure or rule of thumb they use today, and what your finding shows that theirs cannot. State it with its conditions, in the form "if the second depot opens on time, the evening route is the one to add; if not, this does not hold". Name what the study left out that they will have to weigh. That makes it an input to their decision and not the decision. The study has not balanced what it did not model, such as money, other needs or what is fair, and a recommendation written as if it had will be set aside by the people who know those things.

## Read the finished text once more

- Which finding sentences only read out or compare values, with or without the digits, although that was not the question? Say what the values show, or present the sentence as context or evidence. Which say more about how the thing behaves than the cases allow?
- For each reason given: what was done that could have shown it wrong? If nothing was, is it named as a hypothesis, in a sentence of its own, and kept out of the headline?
- Does any finding sentence clash with the limits written beside it?
- Does every "no effect", "unchanged" and "similar" rest on something that shows how large a difference could still be there?
- Would someone outside the project understand each sentence without the scenario table?
- What did the draft or the sources say that your text no longer says, and would a reader miss it?
- Did hedges pile up where the evidence is strong? Can the text be shorter without losing a claim?

These questions are for you. Tell the user which claims you weakened or dropped and why, what you added yourself, and, if one check would change a finding, which.
