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
by itself when a request fits, or call it with `/check-a-model` in Claude Code and `$check-a-model` in Codex.

## What is in it

| Part | What it is for |
|---|---|
| `SKILL.md` | the judgement: what to look at, in which order, what a finding means, when to stop |
| `examples/rain-tanks/` | a small model that runs, with eight quiet faults; `WALK.md` shows how each comes out, `checks.py` the looks that bring it out, `model_repaired.py` the repairs |
| `references/examples.md`, `evals/` | worked cases from other fields; two exercises (in Vietnamese) |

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

## How far it was tested

- `checks.py` on the example model with its faults and after the repairs. Seven of the eight faults show in the
  saved tables. The eighth, a repair time that already contains the wait, shows only when one breakdown is followed by hand.
- Until 28 December 2026 a script of 666 lines did these four looks. On one real input table with 327 series it named first the station
  whose zeros a person had noticed by eye weeks after it went into use. In real work it was never called. On the example and on
  17 invented series with ten planted faults the pandas lines and one picture show the same, so the lines took its place.
- One pair of model sessions on a new invented case (24 bike stations, 90 days, one harmless oddity). With the skill the assistant ran
  that script in its first step. Without it, the assistant wrote five scripts of its own. Both found the same faults, one of
  which the author of the case had not known about. So on small tables with a direct question a strong model does this alone, and
  a benefit of the skill was not shown. Larger inputs where nobody has asked yet were tried with the script only.

What it does not see: faults that all series share, a wrong meaning of an input, steps of the real job that are missing in the model.
Not tried: event logs without a fixed step, tables larger than memory.

## Use it in your field

Replace garden and day by patient and hour, or machine and shift: only the column names change. Export other formats to CSV first
(`pandas.read_parquet(...).to_csv(...)`). To keep a check, put the line into the tests of your model with an `assert`. For teaching, hand out `model.py` with its inputs and keep `WALK.md` until people have looked.

The approach comes from repeated work with simulation and optimisation models by one researcher, where nearly every costly fault was
quiet. Verification and validation are treated at length by Sargent ("Verification and validation of simulation models").

MIT licence, (c) 2026 ducanh-ceccs. If you copy this folder alone, keep this line; the full text and the notices of adapted parts are at https://github.com/ducanh-ceccs/agent-skills.
