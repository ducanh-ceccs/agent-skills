# research-report

A skill for Claude Code and Codex that helps to write reports other people can follow and use: results of a set of runs, a case for changing a method, a comparison of two versions of a model or dataset, a synthesis of many sources, a public version of internal work.

## What it is for

An assistant asked for a report usually returns one that is correct and hard to use. It follows the order of the work, gives every source its paragraph and every analysis its section, and leaves the reader to connect them. The conclusion that mattered to the reader may be in there, or may have been lost when the text was shortened. Nobody notices, because what remains reads well.

With the skill, the assistant starts from what the reader asked and has to decide, builds the sections from the questions behind that answer, and judges its own result by the limits the reader set. When the draft exists it goes back to the sources and looks for what is missing, which is the opposite of the usual check.

## See it before you install it

`references/worked-report/` holds one small job from start to end: the request, a colleague's work diary, reading notes, the data with the script that made them, the weak draft, the report, and a page on what was kept, merged and dropped. Two openings from it, both shortened:

> *Draft.* "Food waste is an important issue in hospitals. This report describes our work on forecasting lunches. Several methods exist in the literature. [...] We started in March with a spreadsheet (v1), which averaged all days."

> *Report.* "Cook the mean of the last four same weekdays plus 5 %, and leave public holidays out of that mean. Over the twelve weeks of the trial this would have thrown away 24 lunches a day instead of 42, and run short on 3 days of 84, which is within your limit. For the New Year holidays themselves we have no rule that we can stand behind."

The holidays came from one line in the diary, "no idea why", that the draft had left out. In the folder, `sources/` has the request (`message.md`), the diary, the reading notes (`reading.md`), the data (`trial.csv`), the script that made them (`make_trial.py`) and what it prints (`summary.txt`).

## Install

```bash
npx skills@1.12.2 add ducanh-ceccs/agent-skills -s research-report -g -a claude-code -a codex
```

Without Node.js, copy this folder into `~/.claude/skills/` (Claude Code) or `~/.agents/skills/` (Codex). Updating, removing and whole groups: [front page](https://github.com/ducanh-ceccs/agent-skills#install).

It opens by itself on requests such as "turn these notes into a report for the head office" or "this reads like a diary". By name: `/research-report` in Claude Code, `$research-report` in Codex.

**Needs:** nothing.

**Uses when they are there:** `humanizer` for English and `viet-nhu-nguoi` for Vietnamese (a text that sounds like a machine), `markitdown` (Word, Excel, PowerPoint and PDF sources as text), `check_against.py` of `learn-from-literature` (numbers and quotations against the sources). [docs/companions.md](https://github.com/ducanh-ceccs/agent-skills/blob/main/docs/companions.md) has the command for each, what to mind, and what happens without it.

The commands on this page start in the folder of the skill.

## What is in it

| Part | What you get |
|---|---|
| `SKILL.md` | the judgement: finding the argument, the order for each kind of report, what to leave out, going back to the sources |
| `references/worked-report/` | the job described above |
| `references/skeletons.md` | three outlines, filled in: changing a method, comparing two versions, results of a set of runs |
| `references/examples.md` | short weak and better versions of single passages |
| `references/tables.md` | tables that people filter, compare or decide from |
| `evals/air-sensors/` | an exercise (in Vietnamese), with a list in English of what a good answer does |

To look up the numbers and quotations of a long report in its sources, `SKILL.md` points to `check_against.py` of the skill `learn-from-literature`. It compares characters and cannot tell whether a number belongs to its sentence, so for a few pages opening the sources is quicker and finds more. Twenty lines of Python that stood here for a day are gone: they took 12.5 for 125, said nothing about a report they could not read, and in three trials no session used them.

## When something else fits better

- A journal paper: `research-manuscript` in this repository. For the layout and file work of a Word document: a docx skill.
- Deciding what the findings are, before writing them up: `findings-from-results`.
- Prose that sounds like a machine wrote it: `humanizer` (blader, MIT) knows the patterns. It works on sentences and does not know which point is missing.
- A systematic review with search logs and screening: `literature-review` (K-Dense, MIT).
- Checking facts against evidence with a formal record for each claim: `scientific-writing` (K-Dense, MIT). Worth its overhead for a long document that will be audited.

## Where it comes from, and how far it was tested

From the corrections one researcher and their lead made to reports written with AI over about nine months, compared with published writing skills. Those had the check of numbers and the style of sentences. What was missing, and is the centre here, is building the argument from many sources, making the case for a change, and noticing what got lost.

- **Whether it makes reports better has not been measured.** An early pilot on one small clean case, two runs a side, found no difference.
- **It is the wrong skill for rewording alone.** Asked to make a report sound less like a machine, a small model with it added reasons and recommendations more often than without it. Use `humanizer` or `viet-nhu-nguoi` for that.
- **The worked report** promised more than its 84 days could show until 29 December 2026. An outside reading found that, and it was put right.
- **Not tried:** languages other than English and Vietnamese, scanned sources.

## Make it yours

House rules on language, formats and approvals belong in your own instruction file, which takes precedence. The table of report kinds and the skeletons are the parts to replace first when your field writes other reports, such as inspection or policy briefs. An example from your own work, with what was dropped and why, will do more than another rule.

MIT licence, (c) 2026 ducanh-ceccs. If you copy this folder alone, keep this line; the full text and the notices of adapted parts are at https://github.com/ducanh-ceccs/agent-skills.
