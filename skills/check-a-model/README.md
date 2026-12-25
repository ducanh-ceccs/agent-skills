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

Two numbers that should agree and do not: `trace-a-difference`. Choosing the method, the comparison or the values:
`study-design`. Is a claim in a text believable: `scientific-critique`. Checking a survey file against a fixed list of
rules: a schema tool such as pandera or frictionless. Statistics of repeated random runs (warm-up, intervals): a textbook on
simulation, or the `simpy` skill of K-Dense.

## Install and call

Copy or link this folder alone to `~/.claude/skills/check-a-model` (Claude Code) or `~/.codex/skills/check-a-model` (Codex). It opens
by itself when a request fits, or call it with `/check-a-model` in Claude Code and `$check-a-model` in Codex. The script also works
without any assistant.

## What is in it

| Part | What it is for |
|---|---|
| `SKILL.md` | the judgement: what to look at, in which order, what a finding means, when to stop |
| `scripts/model_checks.py` | four checks on saved tables (CSV), below |
| `examples/rain-tanks/` | a small model that runs, with eight quiet faults; `WALK.md` shows how each comes out, `model_repaired.py` the repairs |
| `references/examples.md`, `evals/` | worked cases from other fields; two exercises (in Vietnamese) |

`model_checks.py` has four commands. All need `python3` and nothing else.

| Command | Question it answers |
|---|---|
| `sweep` | Which series looks unlike the others: 0 all along, one value for months, a copy of a neighbour, blocks, blanks? |
| `balance` | Does what goes in come out, stay or get lost, at every step? If not, where, and which column is the gap like? |
| `arrived` | Which series and columns did a change reach, and did something move before it began? |
| `winner` | Who wins by which measure, how many wins are ties, and does the winner do the job? |

Example, from the model in this folder (shortened):

```text
$ cd examples/rain-tanks && python3 model.py --out runs/base
$ python3 ../../scripts/model_checks.py balance runs/base/daily.csv --unit tank --unit garden --time day \
      --balance "rain_in = used + overflow + leak + change(store)"
look: fails at 616 steps in 21 series. Left minus right adds to +53.8951 (net), ... 2.78 % of the left side
  more comes in than is accounted for: a loss or a use is not recorded
  the gap equals 'need' at 612 of these 616 steps
  616 of the 616 steps have pump = 'broken', which stands in 783 of all 8760 rows: look at what the model does there
```

The model took water out of the tank while the pump was broken, and delivered none. In a file rounded to a few digits many more steps
fail by a trifle. Those that rounding can explain are counted apart, and the others are named as here.

Schema tools check a table against rules you write down first. `sweep` is for the fault nobody thought of: it needs no rules and
compares the series with each other. A pandas script can do the same, and usually looks at the one series its author had in mind.

## How far it was tested

- `scripts/test_model_checks.py` runs the example model with its faults and after the repairs. Seven of the eight faults show in the
  saved tables. The eighth, a repair time that already contains the wait, shows only when one breakdown is followed by hand.
- On copies of nine tables from a real research model (up to 1 million cells, 2 seconds). On an input table with 327 series `sweep` named,
  first in its list, the station whose zeros a person had noticed by eye weeks after it went into use, and three more of the same
  kind that an audit had found separately. A balance that should hold over 96,349 steps was confirmed. On tables without a known fault it reported
  between 0 and 6 things to look at. All were true, and harmless when opened, such as a store that stays full through the wet season.
- One pair of model sessions on a new invented case (24 bike stations, 90 days, one harmless oddity). With the skill the assistant ran
  `sweep`, `balance` and `arrived` in its first step. Without it, the assistant wrote five scripts of its own. Both found the same faults, one of
  which the author of the case had not known about. So on small tables with a direct question a strong model does this alone, and
  a benefit of the skill was not shown. Larger inputs where nobody has asked yet were tried with the script only.

What it does not see: faults that all series share, a wrong meaning of an input, steps of the real job that are missing in the model.
Not tried: event logs without a fixed step, tables larger than memory.

## Use it in your field

Replace garden and day by patient and hour, or machine and shift: only the column names change. Export other formats to CSV first
(`pandas.read_parquet(...).to_csv(...)`). To keep a check, put the command into the tests of your model: status 0 means nothing to look
at, 1 something, 2 unusable. For teaching, hand out `model.py` with its inputs and keep `WALK.md` until people have looked.

The approach comes from repeated work with simulation and optimisation models by one researcher, where nearly every costly fault was
quiet. Verification and validation are treated at length by Sargent ("Verification and validation of simulation models").

MIT licence, (c) 2026 ducanh-ceccs. If you copy this folder alone, keep this line; the full text and the notices of adapted parts are at https://github.com/ducanh-ceccs/agent-skills.
