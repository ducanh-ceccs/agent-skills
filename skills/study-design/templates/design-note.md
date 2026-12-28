# Design note

Fill this before the first code of an analysis that is meant to answer a question of the study. A line or two per item is enough, and a small analysis needs only the items that apply. An item with nothing behind it stays in the note and says so ("not looked for", "no expectation"), because a guess written to fill a gap reads later like a decision.

Commit the note before any result exists. The date of that commit is what later shows that the choices came first. Changes made after the first result go at the bottom with their date and reason, and the text above stays as it was. To show it later (RESULTS is the folder of this analysis alone):

```bash
note=NOTE.md; results=RESULTS
first=$(git log --format=%H --diff-filter=A -- "$note" | tail -1)
made=$(git log --format=%H -- "$results" | tail -1)
[ -n "$made" ] && [ "$first" != "$made" ] && git merge-base --is-ancestor "$first" "$made" && echo "the note came first" || echo "order not shown"
top() { sed '/^## Changes after the first result/,$d'; }
[ "$(git show "$first:./$note" | top)" = "$(top < "$note")" ] && echo "the fixed part is unchanged" || echo "the fixed part was changed"
```

It cannot see a result that was looked at and never committed, or data that changed. The idea is from `preregistering-analysis` in K-Dense-AI/science-superpowers (MIT).

Date, author, version:

Comes from (question note), run folder, findings:

## The question, and why

What we want to know, who needs the answer, and for what.

## Closest earlier work

Which work comes nearest, in this project and outside it, and how far each was read (in full, the method section only, the abstract, known by name).

## The comparison

What is compared with what. The measure. The baseline. The cases, and how many of them are independent of one another.

## What each case changes, and how each measure is computed

Two small tables, made now and shown later in front of the results. Most questions about a comparison are about one of them.

| Case | What it changes against the reference | What it keeps |
|---|---|---|

A row that changes two things at once shows itself here. Either split it, or say that the difference will have two sources.

| Measure | How it is computed | Over which cases, units or periods | What it leaves out |
|---|---|---|---|

Write the computation so that someone could redo it by hand on three rows. If you cannot, you do not yet know the measure well enough to explain a result in it.

## Taken over, adapted, new

| Part of the design | From where | Changed how, and why |
|---|---|---|

## Assumptions and limits

What has to hold for the comparison to mean what we will say it means, and what this design cannot show.

## Rival explanations

| Explanation | What it predicts here | The result that would count against it | Where the rivals predict the same |
|---|---|---|---|

A row with an empty third cell cannot be tested by this design. If the last cell covers the cases you plan to run, those runs cannot tell the explanations apart, however clean they are.

## What each outcome would let us say

- As expected:
- The other way (the unwelcome one):
- Cannot decide (too imprecise, or the rivals both fit):
- The run or the data fail a quality check (a failed run, which is no result either way):

## Fixed now, and still open

Fixed before the results (confirmatory): the measure, the cases, the thresholds, what counts as support.

May still change (exploratory), and will be reported as such:

## How the result will be checked

For instance a case with a known answer, a second route to the same number, or a reader who has not seen the conclusion.

## Changes after the first result

