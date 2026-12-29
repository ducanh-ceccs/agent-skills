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

## Install

```bash
npx skills@1.12.2 add ducanh-ceccs/agent-skills -s scientific-critique -g -a claude-code -a codex
```

Without Node.js, copy this folder into `~/.claude/skills/` (Claude Code) or `~/.agents/skills/` (Codex). Updating, removing and whole groups: [front page](https://github.com/ducanh-ceccs/agent-skills#install).

It opens by itself on requests such as "is this sound?" or "are you sure?" when there is something to look at. A bare "are you sure?" in the middle of other work often does not look like a call for a skill, so name it there. By name: `/scientific-critique` in Claude Code, `$scientific-critique` in Codex.

**Needs:** nothing for the text and the briefs. The lines for tables need pandas and matplotlib.

**Uses when they are there:** `peer-review` (the report of a referee). [docs/companions.md](https://github.com/ducanh-ceccs/agent-skills/blob/main/docs/companions.md) has the command for each, what to mind, and what happens without it.

The commands on this page start in the folder of the skill.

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
| `evals/` | four exercises with files (`tutoring-scores` in Vietnamese), and a scorer |

`references/going-through-a-whole-piece.md` ends with some lines of pandas that put every series of a table side by side and draw them. On `evals/waiting-times/files/waiting.csv` they print, shortened,

```
{('Bridge', 'Bridge'): 1, ('Dock', 'Dock'): 1, ('Ferry', 'Ferry'): 1, ('Hill', 'Hill'): 1}      the weeks from 1 on come again later in the same pharmacy
```

and the picture shows four of the eight pharmacies dropping after week 26.

The step is the ticket machine at work, and the repetition is the fault. The lines cannot tell one from the other; you can. They miss everything that is wrong in a smooth way, such as a unit or a denominator.

**The exercises** are for people as much as for assistants. Each is a one-page report with its data. In three of them one fault brings the claim down, and it shows only to someone who opens the data or the second file. In one nothing is wrong. Read `prompt.md` and `files/`, write your comments, then:

```
$ python3 evals/score.py missed-lessons my_comments.md
```

It says whether the point that decides was made and shown, whether it came first, and which harmless points stood before it. It matches words, so read `expected.md` as well. `evals/make_data.py` writes the tables of two of the exercises.

## Where it comes from, and how far it was tested

The questions, and the habit of picturing first what ought to be there, come from how one research team questioned its own results and those of AI assistants over several months. Ideas from a few published skills and two published guides are named in the files and in `docs/sources.md`.

- **The lines for tables:** 17 invented series with ten planted faults (a copy, a multiple, copied stretches, zeros, a held value, blanks, a step, a fall without return); the table and the picture show all ten.
- **Two real tasks, an earlier version:** 10.5 of 15 points of the corrections made at the time with it, 9.5 without.
- **Two of the exercises here,** once each: all four answers found the point that decides and put it first, and none invented a fault. So a gain is not shown. With the skill both ended with what had not been looked at.
- **Not tried:** long documents, and whether it helps in the middle of a conversation, where doubt is usually voiced.

## Adapting it

Add to the list under "Know what you should be seeing" what is never zero, never equal and never level in your field. That is the part an outsider cannot supply, and it is worth more than another general question. An exercise is a folder with `prompt.md`, `files/`, `expected.md` and `key.json`; copy one and plant a fault your group has really met.

MIT licence, (c) 2026 ducanh-ceccs. If you copy this folder alone, keep this line; the full text and the notices of adapted parts are at https://github.com/ducanh-ceccs/agent-skills.
