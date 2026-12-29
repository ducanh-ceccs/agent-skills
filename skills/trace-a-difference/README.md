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
- Data that others made: is this the version the article describes, will anyone get the same file later, may it go into a public repository?

A model that nobody has looked into yet, or a scenario that should have an effect and shows none: `check-a-model`. Why two
scenarios that were meant to differ do so: `findings-from-results`. A program that crashes: a debugger.

## Install

```bash
npx skills@1.12.2 add ducanh-ceccs/agent-skills -s trace-a-difference -g -a claude-code -a codex
```

Without Node.js, copy this folder into `~/.claude/skills/` (Claude Code) or `~/.agents/skills/` (Codex). Updating, removing and whole groups: [front page](https://github.com/ducanh-ceccs/agent-skills#install).

It opens by itself on requests such as "why did this change?" or "where is this from?". By name: `/trace-a-difference` in Claude Code, `$trace-a-difference` in Codex.

**Needs:** nothing for the text. The lines of code need pandas, and `sha256sum` (`shasum -a 256` on a Mac).

**Uses when they are there:** datacompy (large tables; it fetches 457 MB, so the assistant asks first), Snakemake or DVC (chains that are rerun), `strace`, `nature-data` (the statement on data in a paper), pooch, reuse and frictionless (data from outside, licences, describing a table). [docs/companions.md](https://github.com/ducanh-ceccs/agent-skills/blob/main/docs/companions.md) has the command for each, what to mind, and what happens without it.

The commands on this page start in the folder of the skill.

## What is in it

**`SKILL.md`** has a join of 20 lines in pandas for two tables. On two versions of a bus count (`evals/bus-counts/files`, months brought into the long form; the names are translated here):

```text
60 in both | only old: [] | only new: [('T6', 'month_1'), ('T6', 'month_2'), ...]
  column  changed  up  down      old    change  zero_one_side  middle_ratio            most_at
passengers     60   0    60  7062700   -963300              2      0.940981  (T3, 'month_10')
```

The colleague had said that version 2 no longer counts transfers twice. That can be, and would explain a drop of about 6 % on most lines. The
two empty months of line T3 are a different matter, T3 loses more than the others in every month, and the new line T6 hides part of the drop.

It also has two lines of shell that write down with `sha256sum` what a result was made from, and later say what has changed since.

**`references/examples.md`** has thirteen short cases from different fields: a better version with worse numbers, two results equal that should
not be, a small gap that is not harmless, a decision nobody took.

**`references/data-from-outside.md`** is a page on datasets of others: which version you hold, how the numbers came to be, keeping the file so that it can be had again, whose licence covers the article, the data and the file you made from them, what goes public with a repository, and a block to fill in for each dataset. It names the tool for each step (pooch, DVC or DataLad for fetching, `reuse` for missing licences, the skill `nature-data` for the statement in a paper) and is no legal advice.

The join needs pandas. For tables of many millions of rows use polars or duckdb. For pipelines that run often, Make,
Snakemake or DVC keep track better than checksum files do.

## How far it was tested

- The join on two published versions of a table with 23,000 rows and 130 columns: the same 65 changed columns as `datacompy`, in 1.6 against 2.0 seconds.
- The checksum lines on a chain of three files: silent when an input was only touched, right when an input, the script or the figure was changed.
- An assistant that had read the skill (Codex) compared the two tables with code of its own, and named the causes all the same.
- **The page on data of others,** three invented cases, marked blind: the larger model met 20.5 of 24 points without the skill and 22 with it, one run each, which tells nothing. The smaller one met 65 % without and 87 % when told to read the page. What only the page moved: a map may carry another licence than its table, and the fetched file has to be kept.
- **The page is hardly opened unless named:** 16 sessions of the larger model on requests of this kind opened none of the skills. Name it when you want it used.
- **The join read a blank as a fall to zero** until 29 December 2026, which is right for amounts and wrong for a temperature or a price. An outside reading found that.

Not tried: comparing model fields on grids, databases, more than two versions at once.

## Use it in your field

Nothing in it is tied to one. What may need adapting is the size of a gap that matters, which only the people who use the number can
name. If your team has a fixed way of recording where results come from, keep that and leave the checksum files aside.

The walk from raw data to result, with a count at each hand-over, and the one command that shows the gap on the smallest case are restated from
published debugging skills (K-Dense `investigating-anomalous-results`, Matt Pocock `diagnosing-bugs`, both MIT). The rest comes from
one researcher's repeated questions about versions of model results: what is different, what still holds, and what is this number allowed to do.

MIT licence, (c) 2026 ducanh-ceccs. If you copy this folder alone, keep this line; the full text and the notices of adapted parts are at https://github.com/ducanh-ceccs/agent-skills.
