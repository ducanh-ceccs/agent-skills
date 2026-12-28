---
name: trace-a-difference
description: Find out why two results, versions or tables disagree, why a number looks wrong, where it came from, or what must be updated after a change. For "why did this change?", "it does not add up", "where is this from?", a rerun that does not reproduce. Not for scenarios meant to differ.
---

# Trace a difference

When two numbers disagree, there are three things to find out: what is different between the two sides, which of the differences is behind the gap, and whether what was believed still holds. The first story that fits is tempting and often wrong. It is just as easy to keep digging until every digit agrees, long after the answer has stopped mattering. When only one number is on the table and someone wants its origin, start at "Where does it come from?" below.

What follows is what usually helps, with the reason. Rules in the user's own environment about runs, permissions and records take precedence. `references/examples.md` has worked cases.

**If both sides are tables, begin with one command.** It needs no options and no look at the columns first:

```bash
python3 scripts/gap.py old.csv new.csv
```

It finds what names a case, says which cases only one side has, and shows for every column how much changed, in which direction and where most. It points at cases that are exactly 0 on one side only, which is how a missing value that was read as zero shows. Months or years as columns are recognised. For the column that matters, the line it prints at the end takes the gap apart into parts that add up, by group if you add `--by`. Comparing by hand is where cases without a partner drop out unseen, a decimal comma turns numbers into blanks, and two changes that cancel look like none. The script says what it assumed in its first lines and refuses what it cannot read safely. It cannot know whether the two columns mean the same thing.

For parquet, tables above about a million rows or a tolerance for each column, `datacompy` does this faster: `uvx datacompy compare --left old.csv --right new.csv --on site,year --rel-tol 1e-9` (it fetches a large package the first time, so ask before). Check first that the key is unique, because it pairs repeated keys in the order of the rows. To split a gap by more than one column, write a short group-by over a full join: rows only on one side, rows changed, sum of the change, zeros on one side, the middle ratio.

Paths such as `scripts/...` and `references/...` start at the folder that holds this file, not at the folder you are working in. Run a script as `python3 <that folder>/scripts/<name>.py`.

## Is it a difference at all?

Open both sides. Many gaps end here, because the two are not the same quantity: another unit, period, denominator, coverage, or version of the file. Tell versions apart by something that stays put, such as a date, a commit or a checksum, since "current" and "final" move on to the next one. A summary, a note or somebody's memory tells you where to look. It does not replace opening the file.

Ask early how large the gap would have to be to change something that rests on these numbers: a size that is quoted, a ranking, the choice between two explanations, a decision. If it is far smaller than that, in the total and in the part people talk about, and you know what kind of thing produces it, say so and stop. Where chance plays a part, ask also how large a gap it alone would give: rerun one side with several other seeds, or compare years that nothing separates.

"It cannot be reproduced" and "it is not there" are claims too. Before making them, check that the tool you searched with can see the place. The reverse is a claim as well. That a script exists and looks right does not show that it made this file: run it on the same input and compare, or say that the link is missing.

Agreement deserves the same suspicion. When two things ought to differ and come out equal, that is the oddity to trace: did the change reach the run at all, or did the program fall back to something it had?

## Say what to expect before looking for the cause

List what differs in inputs, method and version. For each item, say which way it should push the result and roughly how far. If a part that makes up two fifths of the total had been counted twice, the total would be two fifths higher, and where it is not, the idea is wrong or something else took as much away. Someone who starts with the cause finds one, because some story always fits the gap it was made for.

Neither side is the reference just because it is older, newer or published. A new version that differs may be the first correct one, and two versions that agree may share a mistake. If the task is to reproduce something, that thing is the yardstick for the reproduction, which still does not make it right. Where you can, hold both against something outside them: a measurement, a published figure, what is known to have happened. A mismatch there needs an explanation. It does not prove an error.

## Take the gap apart

- **Compare the cases both sides have,** and say how many that is. Part of a gap in the total is often only a gap in coverage. `gap.py` with `--value` prints this split.
- **Look at the ratio as well as the difference.** If new divided by old is nearly the same in most cases, one factor stands behind them, such as a unit, a rate or a share that is now taken off, and the few cases that lie elsewhere have a cause of their own. A gap that has both is the usual reason why an explanation "fits" and still leaves the interesting part out.
- **Go to the smallest unit.** One hour, one household, one cell of the grid. An average tells you that there is a gap, the parts tell you where. When a run is long, shrink it to the smallest one that still differs, and keep the one command that shows the gap on it, so that every later idea can be tried in seconds. Saved output, the input file and the code path come before a new run. When the two sides are two versions of the code, `git bisect` finds the change that did it.
- **Find a pair that differs in one thing.** Or walk from one side to the other, one change at a time, and note the gap at each step. When changes interact, the order affects the shares, so say which order you used. Ask first whether the parts can be told apart at all: two things that only ever changed together have one effect between them, and a share for each would be invented.
- **Follow the quantity.** Water, money, people and energy go somewhere. Where the flow changes, the cause is near. In a chain of steps, count at each hand-over from raw data to result (rows, blanks, range, total) on both sides, and the first step where the counts part is where to look.
- **Test an explanation on something else it predicts.** That it fits the gap counts for little.

The cause can sit in the drawing, the code, the input data, a rule built into the model, the way the measure is computed, or the world, and there can be more than one. Keep them open for a while. A strange result can be real. Two causes hide well. A program did not find its data and quietly used something else, such as zeros, a default or last year's values. Or a limit was reached on one side, so that the quantity could not follow the change; ask which limits were in force before you judge what it ought to have done.

Then put it together again, by adding or multiplying as the quantity requires, and see whether what you found is large enough to explain the gap. What is left over stays visible as unexplained.

Work out the share of each cause when someone will use the shares, or when it is unclear which cause dominates. Otherwise a clear argument about what pushes which way, and why, is worth more than a table of factors. A share that people will argue from can be worth a run of its own. One that decides nothing is not.

## Does it matter?

Put the gap beside what is being concluded. Which statement would change? A gap that is small in the total can be large in the place or the hour under discussion. And a gap that leaves the direction alone is not harmless for that reason: it can change how important the effect is, which mechanism is at work, or what should be done.

How large the gap is and how serious its cause is are two judgements. A small gap can be what is left when two large errors cancel, or the first sign of a shifted clock, a wrong unit or a file read twice, which will do more harm with the next data. Rounding, another seed or two tables of the same constant can rest. What cannot rest yet is a gap you have no name for, above all where the same input and the same rules should have given exactly the same number.

If someone who knows the material says that it feels wrong, treat that as a lead and look. The impression can be right about something and wrong about what.

When you find a fault, look for the same fault elsewhere, and name the place where it arises. The repair belongs there and not in the output. If you were only asked why, propose it and leave the files as they are.

Stop when the cause is known, or known well enough that nothing further could change a conclusion, a number that others rely on, or the trust in what produced them. Say what you left untraced.

## What still stands

When a version changes, comparing totals is not enough. Go through what was said from the old one: where it happens, when, what kind, who is affected and why. For each statement that others have heard or that a decision rests on, say whether it stands, has changed or is gone, and which change did it. Old numbers that nobody uses can rest.

For a statement that is gone, find out what it had rested on. A queue at the bridge that disappeared because the new version has a wider bridge was right for the narrow one, and now you know when it would come back. A queue that disappeared because one road had been counted twice was never there. The first is worth telling, the second has to be withdrawn, and "no longer holds" does not say which it is.

If the change is what everyone expected from the repair, report it as progress.

The same walk is due whenever an input, a script or a result is repaired. List what was made from it: tables, figures, sentences typed by hand, slides others have already seen, decisions. `python3 scripts/stamp.py uses input.csv --in FOLDER` gives a first list, from the stamps where there are any and from every text that names the file. It finds no number that was typed by hand, so go through what other people rely on yourself, and begin there. Leave no mixture of old and new numbers in one text.

## Where does it come from?

Give the place, and say what kind of number it is, because a file path does not tell what the number may be used for: measured, computed, taken from a source, set by hand, or inferred by a person or an assistant. Setting a value by hand is normal. Passing it on as something else is what does the harm.

Then walk back link by link until you reach a measurement, a computation you can repeat or the original text. For each link say whether you saw it recorded, ran it, or assumed it because it fits. A README, a summary and a report that copied each other are one source, and "according to the standard" or "we decided" may have begun as a remark that was copied twice. If the chain breaks, say where and what lies on either side. A plausible bridge over the gap is worse than the gap, because the next reader will take it for a link.

## Leave results that can be traced

Let a machine write down what a machine can: the command, the inputs with their checksums, the state of the code, the time. Write by hand only what nobody could work out later from the files: what was set, removed or repaired and why, why this version was chosen, what it replaces, and what it must not be used for. A line each will do, beside the result.

Keep what came from outside in a folder of its own, read-only, with where and when it was fetched, and write every change to a new file. Keep the environment beside the result as the lock file of the tool the project uses (`uv.lock`, `Manifest.toml`, `renv.lock`), and note the seed. Months later the packages are as likely a cause of a difference as the data.

```bash
python3 scripts/stamp.py write fig.png fig.csv --input survey.csv --script plot.py --note "two sites removed by hand"
python3 scripts/stamp.py check results/            # what has changed since?
python3 scripts/stamp.py uses survey.csv --in .    # what was made from this, and where is it named?
```

The script writes a small file beside the result and knows only the inputs it is told about. `check` ends with status 1 only when something has changed or gone since the stamp, so it can stand in front of a step that should not run on stale inputs. `check` and `uses` follow a chain of stamped results to its end. If the project already has a way of recording this, use that.

When stages are rerun often, use Snakemake or DVC: `snakemake -n` names everything that follows from a changed input, with the reason. It does not notice a result that was edited by hand, which `stamp.py check` does. In Julia, DrWatson's `produce_or_load(f, params, dir; tag=true)` stores the commit in the result, but it looks at the parameters only and returns the old result when an input file has changed.

To see which files a program really read, and not only those you know of (Linux, any language):

```bash
strace -f -qq -e trace=openat,open -e status=successful -o reads.txt python3 plot.py
sed -nE 's/.*open(at)?\((AT_FDCWD, )?"([^"]+)", (O_[A-Z]+).*/\4 \3/p' reads.txt | sort -u | while read -r m f; do
    case $(realpath -m "$f") in "$PWD"/*) echo "$m $f";; esac; done
```

Give what it lists under O_RDONLY to `--input`. An input that nobody declared is the one no other tool here notices.

To pack results for someone else, ask what they will do with them: look a number up, redraw a figure, rerun, or change something and run again. Then try it as they would, in an empty folder without your settings. Say what cannot be rebuilt and why, and look for keys, personal data and private paths before it leaves.

A trail is worth its keep where a conclusion, a number in use or a decision rests on it. Where nothing does, or where running it again is cheaper than writing about it, leave it. It serves the person who checks, so keep it out of the way of the person who reads.

## Tell it

Begin with the answer: what causes the gap and whether a conclusion moves, or what kind of number it is and which link is the weakest. Keep apart what a paired comparison showed and what you infer. If you inferred from a file what a colleague did, say so or ask them, because they may know that it was otherwise.

Before you send it, ask yourself:

- Did you open both sides, at the same version?
- Is what you found large enough to explain the gap?
- What would have shown your explanation to be wrong?
- Would someone who used the old result know what to do with it now?
