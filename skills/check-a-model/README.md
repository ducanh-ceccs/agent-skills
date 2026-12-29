# check-a-model

Find out whether a model, a simulation or a data pipeline does what you think it does, before anything is built on it.

![Water in the tanks of two schools: in the model as received one tank runs empty in June and stays empty, in the repaired one it refills in autumn](assets/blank-read-as-zero.png)

Both runs ended without an error, and all tests passed. On the left a rain gauge had been taken down, and the program read its
blank cells as days without rain. The school looked like a hard case that needs the largest tank. It is one of the easiest.

## What changes with it

An assistant asked "is the model ready?" tends to read the code, look at totals and answer that it looks plausible. With this
skill it opens the saved numbers series by series, checks that a scenario really reached every place it should, follows one
case from beginning to end, asks whether the winning option does its job, and then says in the first line whether the model can
be used, and for what.

## When to use it, and when not

- A model was just built, changed or taken over from somebody.
- A new input or scenario was added, and nobody has shown that it arrived.
- The first results look fine and a large batch is planned.
- A forecast has a good score, or the gaps of a record were filled, and somebody wants to decide with it.
- A script behind published numbers is to be tidied, made faster, moved to another library or run with new packages.

Two numbers that should agree and do not: `trace-a-difference`. Choosing the method, the comparison or the values:
`study-design`. Is a claim in a text believable: `scientific-critique`. Checking a survey file against a fixed list of
rules: a schema tool such as pandera or frictionless. Statistics of repeated random runs (warm-up, intervals): a textbook on
simulation, or the `simpy` skill of K-Dense.

## Install

```bash
npx skills@1.12.2 add ducanh-ceccs/agent-skills -s check-a-model -g -a claude-code -a codex
```

Without Node.js, copy this folder into `~/.claude/skills/` (Claude Code) or `~/.agents/skills/` (Codex). Updating, removing and whole groups: [front page](https://github.com/ducanh-ceccs/agent-skills#install).

It opens by itself in few cases (6 of 24 requests that did not name it), so name it. By name: `/check-a-model` in Claude Code, `$check-a-model` in Codex.

**Needs:** nothing for the text. The lines of code need pandas.

**Uses when they are there:** `uncertainty-and-units` (converting physical units), pandera (rules for input tables), Hypothesis, pytest-regressions, statsforecast and scoringrules (the pages on forecasts and on changing code). [docs/companions.md](https://github.com/ducanh-ceccs/agent-skills/blob/main/docs/companions.md) has the command for each, what to mind, and what happens without it.

The commands on this page start in the folder of the skill.

## What is in it

| Part | What it is for |
|---|---|
| `SKILL.md` | the judgement: what to look at, in which order, what a finding means, when to stop |
| `examples/rain-tanks/` | a small model that runs, with eight quiet faults; `WALK.md` shows how each comes out, `checks.py` the looks that bring it out, `model_repaired.py` the repairs |
| `references/forecasts.md` | forecasts, filled gaps and corrected series: a test as hard as the use, an honest opponent, what a good mean error conceals, bands, filled values inside another model |
| `references/changing-code.md` | changing code whose results must stay: what to save first, what may differ and how far, where silent differences sit, what to do when the old code was wrong |
| `references/examples.md`, `evals/` | worked cases from other fields; two exercises in Vietnamese, four in English |

`examples/rain-tanks/checks.py` is 50 lines of pandas to copy from, one part for each question:

1. Which series looks unlike the others: 0 all along, one value for months, blanks, a copy of a neighbour?
2. Does what goes in come out, stay or get lost, at every step? If not, where, and which column is the gap like?
3. Which series and columns did a change reach, and did something move before it began?
4. Who wins, does the winner do the job, and at which level does the choice turn?

From the model in this folder (shortened):

```text
$ cd examples/rain-tanks && python3 model.py --out runs/base && python3 model.py --out runs/dry --scenario dry_summer
$ python3 checks.py runs/base runs/dry
2. WHAT GOES IN COMES OUT, IS KEPT OR IS LOST, at every step of every series
616 steps fail in 21 series, together 53.9
the gap equals: {'need': 612, 'used': 0, 'short': 612, 'leak': 55} | pump: {'broken': 616}
```

The model took water out of the tank while the pump was broken, and delivered none.

For rules you can write down beforehand (never blank, never negative, a name from a list), use [`pandera`](https://github.com/unionai-oss/pandera) on the inputs; `SKILL.md` has the line.

## Where it comes from, and how far it was tested

From one team's work with a power system model and its inputs. The pages on forecasts and on changing code were written in December 2026 from literature and trials, and hold less experience.

- **The example model** has eight planted faults. Seven show in the saved tables with the lines given here. The eighth, a repair time that already contains the wait, shows only when one breakdown is followed by hand.
- **With and without the skill,** one session each on an invented bicycle scheme: both found the same faults, one of which its author had not known about. On a small table with a direct question a strong model does this alone.
- **The two pages,** six invented cases, 82 answers marked blind: **no gain was shown.** Sonnet 5.6 reached 0.89 to 1.00 of the points without any skill, Haiku 5.5 0.82 without and 0.84 to 0.88 with. They are kept because a person can look things up in them.
- **Sentences that did harm, found and changed:** "report the fault and do not repair it on the way" led a session to make a new table with a fault it had just found; the advice against leakage in a forecast itself let today's unfinished count in.

It does not see faults that all series share, a wrong meaning of an input, or steps of the real job that the model leaves out. Not tried: event logs without a fixed step, tables larger than memory.

## Use it in your field

Replace garden and day by patient and hour, or machine and shift: only the column names change. Export other formats to CSV first
(`pandas.read_parquet(...).to_csv(...)`). To keep a check, put the line into the tests of your model with an `assert`. For teaching, hand out `model.py` with its inputs and keep `WALK.md` until people have looked.

The approach comes from repeated work with simulation and optimisation models by one researcher, where nearly every costly fault was
quiet. Verification and validation are treated at length by Sargent ("Verification and validation of simulation models").

MIT licence, (c) 2026 ducanh-ceccs. If you copy this folder alone, keep this line; the full text and the notices of adapted parts are at https://github.com/ducanh-ceccs/agent-skills.
