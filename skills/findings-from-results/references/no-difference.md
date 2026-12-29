# No difference, and small differences

For when somebody writes "no difference", "unchanged" or "similar", or is about to read a small gap between two groups, two runs or two plans as real. A large difference needs only a glance at the tally at the end.

## With chance in it: samples, draws, noisy measurements

The table in `SKILL.md` says which sentence an interval allows. Three more things decide whether the interval is the right one.

- One effect being significant and another not does not show that they differ; compare them directly.
- Count independent units, not rows: repeated measurements, shared random draws and neighbouring cells do not add evidence the way new cases do.
- A sentence that compares two numbers does not need a test for that reason alone, and a sentence that only describes what was run needs none.

## Without chance: every case there is, or a model that gives the same answer each time

An interval has little to say here. Give the size of the difference, hold it against a size that matters, and say how far it moves under other settings one could defend. Hold it also against what the calculation itself leaves open: a model that optimises stops within a tolerance, and two plans of equal cost can look very different on a map. A computed number has a floor below which differences mean nothing, and the floor has several sources that are sized in different ways.

## Kinds of numerical error, and how to size each

| Kind | Where it comes from | How to size it |
|---|---|---|
| Solver tolerance and optimality gap | an optimiser stops when its answer is provably within a set distance of the best possible one | read the gap from the solver log for both runs. A difference in the objective no larger than those gaps is not shown. Solve one pair again with a tighter tolerance and see whether the difference stays |
| Several optimal solutions | plans that differ in what they do can have the same objective value, or values within the tolerance | fix the objective at its best value plus the tolerance, then push the quantity you care about as low and as high as it will go. That range is what the model leaves open |
| Convergence | an iteration stopped early, or a time step or grid that is too coarse | halve the step or double the iterations and see how far the result moves. A small residual does not show that the answer is close |
| Random sampling error | a finite number of random draws | repeat with other seeds and take the spread over independent repeats. For a comparison, give both cases the same draws and look at the paired differences |
| Uncertainty in the inputs | values that are not known exactly | vary them over a range one could defend. This is a property of the question and not of the run |
| Rounding and units | outputs stored to few digits, sums of rounded parts, a conversion applied twice or not at all | recompute from the unrounded values, and check a total that has to be conserved |

Two of these are often merged, and should be kept apart. More draws shrink the sampling error and leave the uncertainty in the inputs where it was. A narrow band over a thousand seeds says the run is precise about a model whose inputs may still be off. In the same way, repeating a run with new seeds says nothing about convergence or about a step that is too coarse, because every repeat carries the same error.

Take a timetable model for a bus line that is solved to within half a percent of the best cost. Two timetables whose costs differ by a fifth of a percent are, for the model, the same. That one of them puts the extra bus in the morning and the other in the evening may be an accident of where the solver stopped. Whether the morning bus is needed is the second row of the table, and can be asked directly.

None of this covers what the model leaves out. That is a separate question, and a calculation with a small numerical error can be far from the real thing.

## What an interval covers

An interval describes the variation that was let in and nothing more. Say which that was.

- An interval over random draws covers the draws. Other years, other sites, other inputs and other model structures are outside it.
- More resampling of the same cases makes the interval smoother. It adds no cases.
- A spread across repeats and the precision of their mean are different numbers, so say which one is shown.
- Draws that depend on each other, such as successive steps of one simulated day, count for fewer than their number.
- A model that gives the same answer each time has no sampling interval. Give the size of the difference and hold it against the floor from the table above.

## Planned against actual runs

Before counting what the runs show, count the runs. One line per planned case:

| Planned case | State | Used in the comparison? |
|---|---|---|
| | not run / still running / failed / valid result | |

- Not run and still running say nothing yet.
- Failed means the run did not produce a number that can be read: it crashed, hit its time limit, or broke a quality check. A failed run is no evidence of "no effect". Note why it failed, because failures are seldom spread evenly. If the hardest cases are the ones that time out, the cases that finished are a selected group.
- A run that reports "no feasible solution" may be a result about the case or a fault in the set-up. Find out which before it is put in either column.
- A valid result includes a valid "no difference", if it meets the conditions the skill gives for saying so.

Give the tally with the finding ("9 planned, 7 valid, 1 failed on the time limit, 1 not run"), so that a reader can see what the sentence stands on.
