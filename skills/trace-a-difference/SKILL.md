---
name: trace-a-difference
description: Find out why two results, versions, models or sources that should agree do not, or why one result looks wrong, and whether it matters. Use this when a new version gives different numbers, two reports disagree, a rerun does not reproduce, a total does not add up, a curve is flat where it should not be, or someone asks "why did this number change?". Not for explaining why scenarios or groups that were meant to differ do so, or for software that crashes.
---

# Trace a difference

When two numbers disagree, people want to know what is different between the two sides, which of the differences is behind the gap, and whether what they believed still holds. The first story that fits is tempting and often wrong. It is just as easy to keep digging until every digit agrees, long after the answer has stopped mattering.

What follows is what usually helps, with the reason. Rules in the user's own environment about runs, permissions and records take precedence. `references/examples.md` has worked cases.

## Is it a difference at all?

Open both sides. Many gaps end here, because the two are not the same quantity: another unit, period, denominator, coverage, or version of the file. Tell versions apart by something that stays put, such as a date, a commit or a checksum, since "current" and "final" move on to the next one. A summary, a note or somebody's memory tells you where to look. It does not replace opening the file.

Ask early how large the gap would have to be to change something that rests on these numbers: a size that is quoted, a ranking, the choice between two explanations, a decision. If it is far smaller than that, in the total and in the part people talk about, and you know what kind of thing produces it, say so and stop. Where chance plays a part, ask also how large a gap it alone would give: rerun one side with several other seeds, or compare years that nothing separates.

"It cannot be reproduced" and "it is not there" are claims too. Before making them, check that the tool you searched with can see the place. The reverse is a claim as well. That a script exists and looks right does not show that it made this file: run it on the same input and compare, or say that the link is missing.

Agreement deserves the same suspicion. When two things ought to differ and come out equal, that is the oddity to trace.

## Say what to expect before looking for the cause

List what differs in inputs, method and version. For each item, say which way it should push the result and roughly how far. Someone who starts with the cause finds one, because some story always fits the gap it was made for.

Neither side is the reference just because it is older, newer or published. A new version that differs may be the first correct one, and two versions that agree may share a mistake. Where you can, hold both against something outside them: a measurement, a published figure, what is known to have happened. A mismatch there needs an explanation. It does not prove an error.

## Take the gap apart

- **Go to the smallest unit.** One hour, one household, one cell of the grid. An average tells you that there is a gap, the parts tell you where.
- **Find a pair that differs in one thing.** Or walk from one side to the other, one change at a time, and note the gap at each step. When changes interact, the order affects the shares, so say which order you used.
- **Follow the quantity.** Water, money, people and energy go somewhere. Where the flow changes, the cause is near.
- **Take the cheapest check that could rule something out.** Saved output, the input file and the code path come before a new run.
- **Test an explanation on something else it predicts.** That it fits the gap counts for little.

The cause can sit in the drawing, the code, the input data, a rule built into the model, the way the measure is computed, or the world, and there can be more than one. Keep them open for a while. A strange result can be real. A cause that hides well is a program that did not find its data and quietly used something else, such as zeros, a default or last year's values.

Then put it together again, by adding or multiplying as the quantity requires, and see whether what you found is large enough to explain the gap. What is left over stays visible as unexplained.

Work out the share of each cause when someone will use the shares, or when it is unclear which cause dominates. Otherwise a clear argument about what pushes which way, and why, is worth more than a table of factors.

## Does it matter?

Put the gap beside what is being concluded. Which statement would change? A gap that is small in the total can be large in the place or the hour under discussion. And a gap that leaves the direction alone is not harmless for that reason: it can change how important the effect is, which mechanism is at work, or what should be done.

How large the gap is and how serious its cause is are two judgements. A small gap can be what is left when two large errors cancel, or the first sign of a shifted clock, a wrong unit or a file read twice, which will do more harm with the next data. Rounding, another seed or two tables of the same constant can rest. What cannot rest yet is a gap you have no name for, above all where the same input and the same rules should have given exactly the same number.

If someone who knows the material says that it feels wrong, treat that as a lead. Such impressions are often right about something, though not always about what.

When you find a fault, look for the same fault elsewhere, and name the place where it arises. The repair belongs there and not in the output. If you were only asked why, propose it and leave the files as they are.

Stop when the cause is known, or known well enough that nothing further could change a conclusion, a number that others rely on, or the trust in what produced them. Say what you left untraced. Few shares are worth a run of their own.

## What still stands

When a version changes, comparing totals is not enough. Go through what was said from the old one: where it happens, when, what kind, who is affected and why. For each statement that others have heard or that a decision rests on, say whether it stands, has changed or is gone, and which change did it. Old numbers that nobody uses can rest.

If the change is what everyone expected from the repair, report it as progress.

## Tell it

Begin with the answer: what causes the gap and whether a conclusion moves. Keep apart what a paired comparison showed and what you infer. If you inferred from a file what a colleague did, say so or ask them, because they may know that it was otherwise.

Before you send it, ask yourself:

- Did you open both sides, at the same version?
- Is what you found large enough to explain the gap?
- What would have shown your explanation to be wrong?
- Would someone who used the old result know what to do with it now?
