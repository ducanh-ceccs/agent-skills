# trace-a-difference

Two results should agree and do not. Or one number looks wrong, or nobody remembers where it came from. This skill finds what is
different, which part of it matters, and what has to be corrected in things people already rely on.

## What changes with it

The usual course: someone sees that version 2 is 10 % lower, finds a change that would lower it by about 10 %, and reports that as
the reason. Often the story is true for most of the gap and hides the interesting part. With the skill, an assistant first says what
each known change should do, takes the gap apart into pieces that add up, and tests the explanation on something else. Then it goes
through what was said from the old version and says for each statement whether it stands.

## When to use it, and when not

- "Why did this change?", "what is different in v2?", "the total does not add up", "I cannot reproduce it."
- "Where is this number from?", "may we use it for that?"
- An input was repaired: what was made from it, and who has already seen it?

A model that nobody has looked into yet, or a scenario that should have an effect and shows none: `check-a-model`. Why two
scenarios that were meant to differ do so: `findings-from-results`. A program that crashes: a debugger.

## Install and call

Copy or link this folder alone to `~/.claude/skills/trace-a-difference` or `~/.codex/skills/trace-a-difference`. It opens by itself, or with
`/trace-a-difference` in Claude Code and `$trace-a-difference` in Codex.

## What is in it

**`scripts/gap.py`** compares two tables. Two files are enough:

```text
$ cd evals/bus-counts/files && python3 ../../../scripts/gap.py luot_khach_v1.csv luot_khach_v2.csv
key, found by trying: line (--key sets it)
read as a wide table: 12 columns hold one quantity (month_1, month_2, month_3 ... month_12), so a case is a row and a column
total: old 7,062,700, new 6,336,200, gap (new - old) -726,500
  cases only in new   +236,800   (12 cases)
  cases in both       -963,300   (60 cases)
  look: 2 cases are exactly 0 on one side only (2 in new, 0 in old), adding to -390,400: T3 / month_10, T3 / month_11.
        A real zero, or a blank that was read as zero?
  new / old: middle value 0.9414, half of the cases between 0.92934 and 0.95076; 10 far from that: T3 / month_12 (0.8267) ...
change of the cases in both, by line:
  T3                             -677,300   (12 cases)
  T1                             -104,500   (12 cases)
```

(shortened; the files are in Vietnamese, and the names are translated here). The colleague had said that version 2 no longer counts transfers twice. That can be, and would
explain a drop of about 6 % on most lines. The two empty months of line T3 are a different matter, T3 loses more than the others in every
month, and the new line T6 hides part of the drop.

With several different columns it prints one line per column and proposes the command that takes the worst one apart. Shares, rates and
averages have no total: when the name or the values of a column look like one, it says so, puts the changes of the single cases first and
the sums last. A column of percentages called `result` it cannot recognise. It reads decimal
commas, units and thousands separators when the file leaves no doubt, and stops when it does.

**`scripts/stamp.py`** writes down what a result was made from, and later says what has changed since:

```bash
python3 scripts/stamp.py write fig.png --input survey.csv --script plot.py --note "two sites removed by hand"
python3 scripts/stamp.py check results/            # status 1 when an input, the script or a result has changed
python3 scripts/stamp.py uses survey.csv --in .    # what was made from this file, and which texts name it
```

**`references/examples.md`** has thirteen short cases from different fields: a better version with worse numbers, two results equal that should
not be, a small gap that is not harmless, a decision nobody took.

Both scripts need `python3` only. For tables of many millions of rows use a join in polars or duckdb. For pipelines that run often, Make,
Snakemake or DVC keep track better than stamps do.

## How far it was tested

- `gap.py`: tests beside the script; on eight pairs of real result tables (8 to 55,000 shared cases) without any option it found the
  right key columns in all eight, and its 48 column lines agree with an outer join in pandas. Earlier, with the key given, 12 real pairs
  and 34 damaged copies.
- `stamp.py`: tests beside the script, and one real figure script with its input.
- In an earlier trial an assistant (Codex) read the skill and then compared the two tables with code of its own. The script asked for
  a key and a value column then, which did not fit a table with months as columns. That is why it now needs nothing but the two files. In two
  sessions since then (Claude Code, one of them on a case not used before) the script was the first comparison made, and both answers named every planted
  cause. In Codex it was not tried again.

Not tried: comparing model fields on grids, databases, more than two versions at once.

Beside programs of others, on the same input (28 December 2026, more in [docs/verification.md](../../docs/verification.md)): on two published versions of a table with 23,000 rows and 130 columns, `gap.py` and datacompy report the same 65 changed columns; datacompy needs the key and 0.6 seconds, ours finds the key and takes 7.5. A fault came to light: with whole numbers only and one case twice, what was counted was taken for the name of a case. `stamp.py check` called a figure up to date whose source had changed two steps back. Both are repaired. Snakemake gets chains right and does not notice a result edited by hand.

## Use it in your field

Nothing in it is tied to one. What may need adapting is the size of a gap that matters, which only the people who use the number can
name. If your team has a fixed way of recording where results come from, keep that and leave `stamp.py` aside.

The walk from raw data to result, with a count at each hand-over, and the one command that shows the gap on the smallest case are restated from
published debugging skills (K-Dense `investigating-anomalous-results`, Matt Pocock `diagnosing-bugs`, both MIT). The rest comes from
one researcher's repeated questions about versions of model results: what is different, what still holds, and what is this number allowed to do.

MIT licence, (c) 2026 ducanh-ceccs. If you copy this folder alone, keep this line; the full text and the notices of adapted parts are at https://github.com/ducanh-ceccs/agent-skills.
