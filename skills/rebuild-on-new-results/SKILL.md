---
name: rebuild-on-new-results
description: Redo existing figures, tables, slides or findings on a new version of the results, so that old and new can be compared. Use this when a model, dataset or baseline was replaced and an earlier deck or report has to be reproduced on it, when someone asks for the same chart with the new numbers or which earlier findings still hold, or when a rebuilt figure looks different and nobody knows why. Not for tracing why the numbers changed or designing a new figure.
---

# Rebuild on new results

People who saw the old version will read the new one against it. Every difference they notice they will take for a result. If the seasons were also cut differently, or a chart of counts became a chart of shares, they are comparing two drawings, and nobody told them.

It goes wrong in two ways. One is to improve on the way: each change is sensible, a dozen of them add up, and the comparison is gone. The other is to pour new numbers into the old frame when the frame no longer fits, so that a panel shows an empty case because it was the interesting one last time.

What follows is what usually helps, with the reason. One figure with one new data file needs little of it. Rules in the user's own environment about files and approval take precedence. `references/examples.md` has worked cases.

## Pin down both sides

Settle which version of the old document counts, since several usually circulate, and which version of the results the new one stands on. Give the two versions names that nobody can mix up. "The new one" and "the final one" are each used for two things within a month.

Open the old figures as pictures and read their captions and notes. What you remember, or what the old script now produces, may differ from what people saw.

## Write down the form before you draw

For each figure or table, note what makes it that figure:

- the quantity, its unit, and what a percentage is a share of,
- the panels, their order, and why these cases were chosen,
- how time, places or groups are cut,
- thresholds and filters, such as "only sites above 2 %",
- what colours, line styles and markers mean,
- the sample behind it: which years, how many repeats,
- the test behind a claim, if there is one.

This list is the contract. Most of what later turns out to have changed by itself is on it.

## Redraw with the old means first

Take the original code and change only where it reads its data. Before that, let it reproduce the old figure from the old data. If it does not, the code has moved on since, and you would have blamed the difference on the results.

These are the places where the form tends to shift without anyone deciding it:

- a newer version of the plotting code with other defaults,
- panels picked by a rule, such as "the case with the largest share", which now picks another case,
- counts that became shares, or the other way round,
- groups or seasons taken over from a later analysis,
- the same line style with a new meaning,
- a quantity the new runs did not save, so that a curve quietly disappears,
- a denominator that is defined differently in the two versions. Compare in absolute units there, or convert one side.

## Three reasons to depart, and one that is not

- **Forced.** The data or the design of the new version make the old form impossible.
- **The finding changed.** The old form would hide what is now the case. Keep the old form as well where you can, so that readers see that it changed.
- **The old one was wrong.** Then correct it on both sides, or say that the old side carries the fault.

"This is clearer" is a proposal. Put it beside the faithful version and let the owner choose.

Keep a table with one line for each figure: what was kept, what differs, why. Hand it over with the result. Someone who finds one unannounced change will doubt all the others.

Where a figure cannot be made, leave its place empty and say what is missing. Another analysis in the same place, under the same heading, will be taken for the old one.

## Go through the claims as well

A redrawn figure does not say whether the sentence above it still stands. Take every earlier claim, with its original test, and give each one a verdict:

| Verdict | Meaning |
|---|---|
| holds | the same test gives the same statement |
| holds, other size | the statement stands, and a number people use has moved |
| holds in part | only for some of the cases it named; say which |
| gone or reversed | the test was done and speaks against it |
| not tested | the new version has nothing yet that could decide it |

"Not tested" is easily written as "holds", because nothing speaks against it. Say before you look how much a claim may move and still hold, and use the old test. If you switch to a better test, give the result of both, because the switch itself can turn the verdict.

Account for all claims, including those from hidden slides and from talks, if people are still using them. A new pattern that was not in the old document goes on a separate list.

## Do not mix the two

- Write the new version into new files. The old one stays as people saw it.
- Every number that stands as a result comes from the new version. Look for leftovers in titles, captions, notes, embedded tables and alternative text. An old number may appear where the two are compared, and then it is called old in the same place.
- If one part can only be shown from the old version, say so on that very part.

## Before you hand it over

- Lay each pair side by side. Can you name the reason for every visible difference?
- Is every deviation in the table, including those you find obvious?
- Which claims did you mark as holding without running their test?
- Does any old number survive in the new document?

In the reply, say first what still stands, what changed and what has not been tested. Then list the forced deviations, and the ones you propose and have not made.
