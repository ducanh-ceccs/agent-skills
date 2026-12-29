# findings-from-results

You have results and need to say what they mean. This skill helps with the two places where that usually goes wrong: a first look that stops at the totals, and a sentence that only reads a number out or claims more than was tested.

![The same results seen as totals and by the day on which they fall](assets/canteens.png)

*From the worked case in `examples/canteens`. On the left, a new way of ordering school meals changed nothing. On the right, the same numbers show that the pupils who find no meal now do so on other days. The first look decides which of the two gets written down.*

## What changes when it is used

- New results are first looked at for where, when and for how long, backwards from the moments when something happened, and under other cut-offs. Only then does a sentence get written.
- Each candidate sentence is sorted: built into the model, knowable without the study, already known, only a number, holds, or holds under a condition that then becomes part of the sentence.
- "Because", "reduces", "goes with" and "no difference" are used according to what was done, and an untested reason stands beside the finding and not inside it.
- When a model or a dataset is corrected, the old findings are gone through one by one, without repeating every old test and without a table of numbers that all changed.

## When to use it, and when not

Use it when results have come in, when many charts have brought no insight, when findings, captions, a discussion or conclusions are being written or reviewed, and when results were replaced and somebody asks what still stands.

| You want to | Better |
|---|---|
| look over an unknown file: missing values, types, odd codes | `exploratory-data-analysis` (K-Dense) |
| choose and run a statistical test | `statistical-analysis` (K-Dense) |
| vary the specification of a regression and plot all estimates | the packages `specification_curve` (Python) or `specr` (R) |
| split a change in a rate into mix and rate | `metric-movement-explainer` (nimrodfisher/data-analytics-skills), which has a script for it |
| find out whether the model behind the results is right | `check-a-model` in this repository |
| find out why two numbers that should agree do not | `trace-a-difference` in this repository |

## Install

```bash
npx skills@1.12.2 add ducanh-ceccs/agent-skills -s findings-from-results -g -a claude-code -a codex
```

Without Node.js, copy this folder into `~/.claude/skills/` (Claude Code) or `~/.agents/skills/` (Codex). Updating, removing and whole groups: [front page](https://github.com/ducanh-ceccs/agent-skills#install).

It opens by itself when a request fits ("results are in, what do they say?"). By name: `/findings-from-results` in Claude Code, `$findings-from-results` in Codex.

**Needs:** nothing for the text. The lines of code need pandas and numpy.

**Uses when they are there:** `statistical-analysis` (an interval, an equivalence test). [docs/companions.md](https://github.com/ducanh-ceccs/agent-skills/blob/main/docs/companions.md) has the command for each, what to mind, and what happens without it.

The commands on this page start in the folder of the skill.

## An example

Request, with two tables and a list of five earlier sentences (the case `evals/after-the-correction`):

> The courier model was corrected and the new results are in files/new.csv. Our five findings from September are in files/earlier_findings.md [...] Which of them still stand?

From the answer (a real run, shortened):

> | September finding | Now |
> |---|---|
> | 1. Late samples pile up on Mondays | **Stands**; the explanation by traffic is untested |
> | 2. Electric vans are no worse than diesel, so the fleet can change over | **Only on the short roads**; on the long roads they are clearly worse |
> | 3. North is served worst | **Falls**; Coast and Upland are served worst |
> | 4. Rain more than doubles the share of late samples | **Falls**; rain makes almost no difference |
> | 5. A second afternoon round removes most of the delay | **Cannot be decided**; most runs did not finish |
>
> The overall figures still look equal (12.0 % electric, 11.6 % diesel), but only because the two differences cancel out. [...] The September finding [on North] did not hold in the old results either. North had the most late samples because it sends almost half of all samples.

## What is in the folder

| Part | What it is for |
|---|---|
| `SKILL.md` | the method, read by the assistant |
| `references/exploring.md` | how to look at results before there is a sentence, with seven short cases |
| `references/no-difference.md` | "no difference" and small differences: with chance in the data and without, how small a difference between two computed results can be before it means nothing, a tally of planned against finished runs |
| `references/after-a-rerun.md` | which findings still stand when a new run, a corrected input or another version has replaced the results |
| `references/examples.md` | short cases from education, medicine, biology, transport and others |
| `examples/canteens/` | one invented study from the table to the final text: `setup.md`, `results.csv`, `from_table_to_findings.md`, `findings.md`. `make_data.py` writes the table, `draw_figure.py` the figure above (needs matplotlib) |
| `evals/` | four cases with data (two in Vietnamese) and a description of a good answer |

`references/exploring.md` has a loop of a dozen lines that makes the comparison of a sentence again in each part of the data, without each part, and under other cut-offs. On the canteens, for "sign-up leaves as many pupils without a meal as last week's count":

```
all 0.03119 against 0.03146 | totals 8743 against 8819
day Fri alone: 0.004437 against 0.03082 | without it: 0.03768 against 0.03161
day Mon alone: 0.1416 against 0.02977 | without it: 0.004302 against 0.03187
...
```

The figures are shares of the pupils who ate. The total holds and no day does.

## Where it comes from, and how far it was tested

From several months of one research team's work with simulation results: what was corrected when findings were presented, and which looks turned a figure round. Ideas from published skills are named in the files and in `docs/sources.md`.

- **Two real tasks, an earlier version:** 11.0 of 17 points of the corrections made at the time with it, 10.5 without.
- **The case above, once each:** both answers met all its main points. So a gain on single, well-put requests has not been shown; a strong model handles those unaided.
- **Beside skills of others,** four runs each on one real task: nothing 10.25 of 12, others 9.5, ours 10.4, both 9.9. The spread inside an arm is as large.
- **Two blocks of code misled** until 29 December 2026: one counted a blank as zero, one named a place for a change that was the same everywhere. An outside reading found both.
- **Not tried:** results with people in wards in hospitals, use by people outside the team it comes from.

## Adapting it

The parts that differ between fields are what counts as an independent case, what everybody already knows, and how strong a word such as "reduces" is taken to be. If your field has conventions for these, write them into your own instruction file; it takes precedence. The worked case is easy to replace: keep the steps in `from_table_to_findings.md` and put in a study your group knows.

MIT licence, (c) 2026 ducanh-ceccs. If you copy this folder alone, keep this line; the full text and the notices of adapted parts are at https://github.com/ducanh-ceccs/agent-skills.
