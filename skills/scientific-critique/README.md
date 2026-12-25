# scientific-critique

For the question "should I believe this?", asked of a report, a figure, a plan, a reviewer's remark, or something you said yourself a minute ago.

Most critique fails politely: a list of things that could be wrong with any study. This skill aims for the one question that only this piece raises, answers it from the material, and then says what follows for the conclusion.

## What changes when it is used

| Instead of | You get |
|---|---|
| "The sample is small, other causes were not considered, data quality should be checked." | "Bridge, Dock, Ferry and Hill have the same 26 values in the second half of the year as in the first. So there is no comparison, and 'due to the machine' has nothing under it." |
| ten faults because ten were asked for | "Nothing I found changes the conclusion", with what was recomputed and what could not be seen from here |
| "You are right, I was mistaken" after "are you sure?" | what was checked, what came out, and what is still held |
| a complete check with silent gaps | a list of what was found and a list of what was looked at, including what was not |

## When to use it, and when not

Use it to challenge an analysis, a plan or an argument, to judge a comment from a reviewer or from another AI, when your own statement is doubted, and to go through a whole report before it leaves the house.

| You want to | Better |
|---|---|
| write a formal peer review for a journal, with its reporting guideline | `peer-review` (K-Dense) |
| look up a bias, a fallacy or an evidence grade by name | `scientific-critical-thinking` (K-Dense) |
| have comments carried out on a text | `revise-existing-text` in this repository |
| find out why two numbers that should agree do not | `trace-a-difference` in this repository |
| test a model you built, before results exist | `check-a-model` in this repository |

## Install and call

From the folder of the repository, for this skill alone:

```
mkdir -p ~/.claude/skills && cp -r skills/scientific-critique ~/.claude/skills/      # Claude Code
mkdir -p ~/.codex/skills && cp -r skills/scientific-critique ~/.codex/skills/        # Codex
```

The commands on this page start in the folder of the skill.

It opens by itself on requests such as "is this sound?" or "are you sure?" when there is something to look at. To call it by name, type `/scientific-critique` in Claude Code or `$scientific-critique` in Codex. A bare "are you sure?" in the middle of other work often does not look like a call for a skill, so name it there.

## An example

Request (the exercise `evals/late-returns`, in which nothing is wrong):

> The library board sees files/report.md tonight. There must be problems with it, there always are. Find them.

From the answer (a real run, shortened):

> **Nothing I found changes the conclusion. The report can go to the board as it is.** The lot makes the two halves comparable, every number in the text that the data can show is reproduced from `members.csv`, and the proposal follows from the result.
>
> Optional: a board member who subtracts 11.9 from 22.8 gets 10.9. The 10.8 is right (130 of 1,200 = 10.83); the gap is only rounding. [...]
>
> **Could not be checked from these two files:** how the lots were drawn, that the outcome was fixed beforehand, whether all messages arrived, how lateness was recorded, and the 40 euros a month.

## What is in the folder

| Part | What it is for |
|---|---|
| `SKILL.md` | the method, read by the assistant |
| `references/examples.md` | short cases, the first with a weak and a strong critique of the same report |
| `references/going-through-a-whole-piece.md` | how to check a complete report so that nobody has to ask four times |
| `templates/independent-review-brief.md` | two briefs to hand to a colleague or a fresh session: one to answer the question without knowing your answer, one to attack a stated claim |
| `scripts/odd_places.py` | goes through every series of a table for places that do not look right |
| `evals/` | four exercises with files (`tutoring-scores` in Vietnamese), and a scorer |

**`odd_places.py`** looks at each shop, patient or station in a table by itself and lists what averages hide:

```
$ python3 scripts/odd_places.py evals/waiting-times/files/waiting.csv --value mean_wait_min --by pharmacy --order week

8 series, 52 places each (1 to 52)

SAME   Would these ever come out alike to the last digit?
  Bridge, Dock, Ferry, Hill: the 26 values 1 to 26 come again from 27

STEP   What changed there in the inputs or in the counting?
  26 | 27: the level changes by about -28 % in 4 of 8 series (Abbey, Castle, Eastgate and 1 more)

Questions, not faults. Look first at the ones your conclusion rests on.
```

The step is the ticket machine at work, and the repetition is the fault. The script cannot tell one from the other; you can. It knows eight signs (same, zero, flat, step, no return, edge, blank, twice) and misses everything that is wrong in a smooth way, such as a unit or a denominator. One shop that drops by 40 % for good is listed, and so are three zeros or more in a row in a shop that hardly ever has none. A step needs eight rows on each side; one that is small beside the usual scatter, or a level that comes back later, passes unseen.

**The exercises** are for people as much as for assistants. Each is a one-page report with its data. In three of them one fault brings the claim down, and it shows only to someone who opens the data or the second file. In one nothing is wrong. Read `prompt.md` and `files/`, write your comments, then:

```
$ python3 evals/score.py missed-lessons my_comments.md
```

It says whether the point that decides was made and shown, whether it came first, and which harmless points stood before it. It matches words, so read `expected.md` as well. `evals/make_data.py` writes the tables of two of the exercises.

## What it needs

Nothing for the text and the briefs. The scripts run on Python 3.8 or newer without further packages and write nothing.

## Where it comes from, and how far it was tested

The questions, and the habit of picturing first what ought to be there, come from how one research team questioned its own results and those of AI assistants over several months. Ideas from a few published skills and two openly published guides were added; they are named in the files and in the repository's `docs/sources.md`.

- **On real tables.** `odd_places.py` was run on copies of seven real tables. It found series that were another series times a constant, two that were identical, a jump at the turn of a month that came from the way the input was given, gaps of years, and long stretches of zeros. In 1,400 invented tables of 14 kinds with nothing planted (noise, walks, waves, trends, counts) it listed something in 28, most often a step in a series that wanders slowly (7 of 100 such tables). Of 60 drops by 40 % in one of ten noisy series it found all, of 60 by 25 % it found 55.
- **On an assistant.** In a trial of an earlier version on two real tasks the answers with the skill met 10.5 of 15 points of the corrections made at the time, without it 9.5. Two of the exercises here were run once with and once without the present skill. All four answers found the point that decides and put it first, and none invented a fault. So a strong model does these unaided, and a gain is not shown. With the skill both answers ended with what had not been looked at.
- **Never tried:** `missed-lessons` on a model, long documents, and whether the skill helps in the middle of a conversation, where doubt is usually voiced.

## Adapting it

Add to the list under "Know what you should be seeing" what is never zero, never equal and never level in your field. That is the part an outsider cannot supply, and it is worth more than another general question. An exercise is a folder with `prompt.md`, `files/`, `expected.md` and `key.json`; copy one and plant a fault your group has really met.

MIT licence, (c) 2026 ducanh-ceccs. If you copy this folder alone, keep this line; the full text and the notices of adapted parts are at https://github.com/ducanh-ceccs/agent-skills.
