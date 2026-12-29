---
name: trace-a-difference
description: Find out why two results or tables disagree, where a number or dataset came from, whether data may be passed on, or what to update after a change. For "why did this change?", "it does not add up", "where is this from?", "can this file go public?", a failed rerun. Not for scenarios meant to differ.
---

# Trace a difference

When two numbers disagree, there are three things to find out: what is different between the two sides, which of the differences is behind the gap, and whether what was believed still holds. The first story that fits is tempting and often wrong. It is just as easy to keep digging until every digit agrees, long after the answer has stopped mattering. When only one number is on the table and someone wants its origin, start at "Where does it come from?" below.

What follows is what usually helps, with the reason. Rules in the user's own environment about runs, permissions and records take precedence. `references/examples.md` has worked cases. If the change is still ahead of you, such as tidying a script or a new version of a package, and nothing is meant to move, the skill `check-a-model`, if you have it, has a page on what to save first and what may differ.

**If the request is about data that others made,** to fetch them, describe them in a paper, publish them or put them into a repository, open `references/data-from-outside.md` first. The rest of this page is about numbers that disagree. That one is about which version you hold, what an article says of another version, how to get the same file later, and whose licence covers what.

**If both sides are tables, begin by joining them,** before you look at any single value. Comparing by hand is where cases without a partner drop out unseen, a blank that was read as zero passes for a value, and two changes that cancel look like none.

```python
import pandas as pd
key = ["site", "year"]                                                    # what names a case in both tables
a, b = (pd.read_csv(f).set_index(key) for f in ("old.csv", "new.csv"))     # decimal commas: decimal=",", sep=";"
assert a.index.is_unique and b.index.is_unique, "the key names some cases twice"
both = a.index.intersection(b.index)
print(len(both), "in both |", len(a) - len(both), "only old:", list(a.index.difference(both)[:5]), "|", len(b) - len(both), "only new:", list(b.index.difference(both)[:5]))
print("columns that only one side has:", list(a.columns.symmetric_difference(b.columns)))
rows = []
for c in a.columns.intersection(b.columns):
    x, y = a.loc[both, c], b.loc[both, c]
    differ = (x != y) & ~(x.isna() & y.isna())
    if differ.any() and pd.api.types.is_numeric_dtype(x) and pd.api.types.is_numeric_dtype(y):
        d = y.fillna(0) - x.fillna(0)                                     # a blank moves the total as a zero does
        rows.append(dict(column=c, changed=differ.sum(), up=(d > 0).sum(), down=(d < 0).sum(), old=x.sum(), change=d.sum(), zero_one_side=((x == 0) ^ (y == 0)).sum(),
                         blank_one_side=(x.isna() ^ y.isna()).sum(), middle_ratio=(y / x)[differ].median(), most_at=d.abs().idxmax()))
    elif differ.any():
        rows.append(dict(column=c, changed=differ.sum()))
print(pd.DataFrame(rows).to_string())
```

Read it for: cases that only one side has (their sum is part of the gap in the total), values that are zero or blank on one side only, a middle ratio far from 1, and where the change is largest. For the column that matters, split the change by a group: `(b.loc[both, c].fillna(0) - a.loc[both, c].fillna(0)).groupby("site").sum().sort_values()`. When months or years stand as columns, bring both tables into the long form first (`melt`). The join cannot know whether two columns mean the same thing.

For large tables, parquet or a tolerance for each column, `datacompy` does the first part and writes a report: `uvx datacompy@1.3.0 compare --left old.csv --right new.csv --on site,year --rel-tol 1e-9` (it fetches a large package the first time, so ask before). Look at "Any duplicates on match values", because it pairs repeated keys in the order of the rows.

Paths such as `references/...` start at the folder that holds this file, not at the folder you are working in.

## Is it a difference at all?

Open both sides. Many gaps end here, because the two are not the same quantity: another unit, period, denominator, coverage, or version of the file. Tell versions apart by something that stays put, such as a date, a commit or a checksum, since "current" and "final" move on to the next one. A summary, a note or somebody's memory tells you where to look. It does not replace opening the file.

Ask early how large the gap would have to be to change something that rests on these numbers: a size that is quoted, a ranking, the choice between two explanations, a decision. If it is far smaller than that, in the total and in the part people talk about, and you know what kind of thing produces it, say so and stop. Where chance plays a part, ask also how large a gap it alone would give: rerun one side with several other seeds, or compare years that nothing separates.

"It cannot be reproduced" and "it is not there" are claims too. Before making them, check that the tool you searched with can see the place. The reverse is a claim as well. That a script exists and looks right does not show that it made this file: run it on the same input and compare, or say that the link is missing.

Agreement deserves the same suspicion. When two things ought to differ and come out equal, that is the oddity to trace: did the change reach the run at all, or did the program fall back to something it had?

## Say what to expect before looking for the cause

List what differs in inputs, method and version. For each item, say which way it should push the result and roughly how far. If a part that makes up two fifths of the total had been counted twice, the total would be two fifths higher, and where it is not, the idea is wrong or something else took as much away. Someone who starts with the cause finds one, because some story always fits the gap it was made for.

Neither side is the reference just because it is older, newer or published. A new version that differs may be the first correct one, and two versions that agree may share a mistake. If the task is to reproduce something, that thing is the yardstick for the reproduction, which still does not make it right. Where you can, hold both against something outside them: a measurement, a published figure, what is known to have happened. A mismatch there needs an explanation. It does not prove an error.

## Take the gap apart

- **Compare the cases both sides have,** and say how many that is. Part of a gap in the total is often only a gap in coverage.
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

The same walk is due whenever an input, a script or a result is repaired. List what was made from it: tables, figures, sentences typed by hand, slides others have already seen, decisions. `grep -rl --include='*.sha256' input.csv .` lists the results whose checksum file names it (below), and `grep -rIl input.csv .` every text that does; take each result found and ask the same of it. Neither finds a number that was typed by hand, so go through what other people rely on yourself, and begin there. Leave no mixture of old and new numbers in one text.

## Where does it come from?

Give the place, and say what kind of number it is, because a file path does not tell what the number may be used for: measured, computed, taken from a source, set by hand, or inferred by a person or an assistant. Setting a value by hand is normal. Passing it on as something else is what does the harm.

Then walk back link by link until you reach a measurement, a computation you can repeat or the original text. For each link say whether you saw it recorded, ran it, or assumed it because it fits. A README, a summary and a report that copied each other are one source, and "according to the standard" or "we decided" may have begun as a remark that was copied twice. If the chain breaks, say where and what lies on either side. A plausible bridge over the gap is worse than the gap, because the next reader will take it for a link.

## Leave results that can be traced

Let a machine write down what a machine can: the command, the inputs with their checksums, the state of the code, the time. Write by hand only what nobody could work out later from the files: what was set, removed or repaired and why, why this version was chosen, what it replaces, and what it must not be used for. A line each will do, beside the result.

Keep what came from outside in a folder of its own, read-only, with where and when it was fetched, and write every change to a new file. Open `references/data-from-outside.md` when you fetch data that a result will rest on, since a portal that corrects its past days gives another file next month, and before such data are described in a paper. Keep the environment beside the result as the lock file of the tool the project uses (`uv.lock`, `Manifest.toml`, `renv.lock`), and note the seed. Months later the packages are as likely a cause of a difference as the data.

```bash
{ echo "# $(date '+%F %T') commit $(git describe --always --dirty) | two sites removed by hand"; sha256sum survey.csv clean.py clean.csv plot.py results/fig.png; } > results/fig.png.sha256
stale=0; for f in results/*.sha256; do sha256sum -c --quiet "$f" || { echo "   see $f"; stale=1; }; done; [ $stale = 0 ]      # what has changed since? silent when nothing has
```

Run both from the same folder, since the file beside the result names its inputs, the script and the result by their paths from there, with their checksums. `sha256sum`, which every Linux has (`shasum -a 256` on a Mac), skips the line with `#`, tells a file that was only touched from one that changed, and also notices a result that was edited by hand. Its status is 1 when something differs, so the loop can stand in front of a step that should not run on stale inputs. List the inputs back to the first one, also what the tables in between were made from: with the direct inputs alone, a figure made from a table that is itself out of date still passes, and only the table's own file says so. If the project already has a way of recording this, use that.

When stages are rerun often, use Snakemake or DVC: `snakemake -n` names everything that follows from a changed input, with the reason. It does not notice a result that was edited by hand, which a checksum does. In Julia, DrWatson's `produce_or_load(f, params, dir; tag=true)` stores the commit in the result, but it looks at the parameters only and returns the old result when an input file has changed.

To see which files a program really read, and not only those you know of (Linux, any language):

```bash
strace -f -qq -e trace=openat,open -e status=successful -o reads.txt python3 plot.py
sed -nE 's/.*open(at)?\((AT_FDCWD, )?"([^"]+)", (O_[A-Z]+).*/\4 \3/p' reads.txt | sort -u | while read -r m f; do
    f=$(printf %b "${f//\\/\\0}"); [ -d "$f" ] && continue                       # strace writes é as \303\251
    case $(realpath -m "$f") in /usr/*|/lib*|/etc/*|/proc/*|/sys/*|/dev/*|*/lib/python*|*/site-packages/*|*/__pycache__/*|*.so|*.so.*|/opt/*|*/pyvenv.cfg) ;; *) echo "$m $f";; esac; done      # leave out what belongs to the system
```

Put what it lists under O_RDONLY into the checksum file. An input that nobody declared is the one no other tool here notices.

To pack results for someone else, ask what they will do with them: look a number up, redraw a figure, rerun, or change something and run again. Then try it as they would, in an empty folder without your settings. Say what cannot be rebuilt and why, and look for keys, personal data and private paths before it leaves. If it holds data of others or becomes public, with its history, that same page says whose licence covers which file and what can go out in place of a file that may not.

A trail is worth its keep where a conclusion, a number in use or a decision rests on it. Where nothing does, or where running it again is cheaper than writing about it, leave it. It serves the person who checks, so keep it out of the way of the person who reads.

## Tell it

Begin with the answer: what causes the gap and whether a conclusion moves, or what kind of number it is and which link is the weakest. Keep apart what a paired comparison showed and what you infer. If you inferred from a file what a colleague did, say so or ask them, because they may know that it was otherwise.

Before you send it, ask yourself:

- Did you open both sides, at the same version?
- Is what you found large enough to explain the gap?
- What would have shown your explanation to be wrong?
- Would someone who used the old result know what to do with it now?
