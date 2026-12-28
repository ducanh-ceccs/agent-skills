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

## Install and call

Copy or link this folder to `~/.claude/skills/research-report` (Claude Code) or `~/.codex/skills/research-report` (Codex). It opens by itself on requests such as "turn these notes into a report for the head office" or "this reads like a diary". To call it by name, type `/research-report` in Claude Code or `$research-report` in Codex.

## What is in it

| Part | What you get |
|---|---|
| `SKILL.md` | the judgement: finding the argument, the order for each kind of report, what to leave out, going back to the sources |
| `references/worked-report/` | the job described above |
| `references/skeletons.md` | three outlines, filled in: changing a method, comparing two versions, results of a set of runs |
| `references/examples.md` | short weak and better versions of single passages |
| `references/tables.md` | tables that people filter, compare or decide from |
| `evals/air-sensors/` | an exercise (in Vietnamese), with a list in English of what a good answer does |

`SKILL.md` has twenty lines of Python that look up every quotation and number of a draft in its sources (Word, Excel, CSV, PDF, Markdown). On the job described above (`references/worked-report/rebuilt.md` against `summary.txt` and `reading.md`):

```
7 number NOT FOUND 150 | The present rule expects today to be like yesterday. ...
36 number NOT FOUND 120 | On the two holidays about 120 fewer lunches were eaten than on a usual Wednesday ...
36 number NOT FOUND 90 | ...
40 quotation NOT FOUND Was one of these four days a public holiday? ...
```

All three numbers were worked out by the writer, 150 as a rounding of two values and the other two as differences from a usual day in `trial.csv`. The last line is a sentence of the writer's own in quotation marks. The point is that somebody looks. The lines compare characters. They cannot tell whether a number belongs to its sentence.

## What it needs

Nothing for the text. The check against sources uses [`markitdown`](https://github.com/microsoft/markitdown) (Microsoft, MIT) for anything that is no plain text. For Markdown reports, [`markdownlint-cli2`](https://github.com/DavidAnson/markdownlint-cli2) (MIT, needs Node) and [`lychee`](https://github.com/lycheeverse/lychee) (Apache-2.0) are worth having.

## When something else fits better

- A journal paper: `research-manuscript` in this repository. For the layout and file work of a Word document: a docx skill.
- Deciding what the findings are, before writing them up: `findings-from-results`.
- Prose that sounds like a machine wrote it: `humanizer` (blader, MIT) knows the patterns. It works on sentences and does not know which point is missing.
- A systematic review with search logs and screening: `literature-review` (K-Dense, MIT).
- Checking facts against evidence with a formal record for each claim: `scientific-writing` (K-Dense, MIT). Worth its overhead for a long document that will be audited.

## Where it comes from, and how far it was tested

It was drawn from the corrections one researcher and their lead made to reports written with AI over about nine months, and from comparing those with published writing skills. Those had the check of numbers and the style of sentences. What was missing, and is the centre here, is building the argument from many sources, making the case for a change, and noticing what got lost.

- **Two scripts that went.** Until 28 December 2026 a script of 887 lines checked numbers and quotations against sources, and one of 264 lines looked for leftovers, table rows, links and headings. On a real report against two sources the lines above and the script name the same 13 items; both refuse a quotation that has lost its "not". On a file with planted leftovers `markdownlint-cli2`, `lychee` and `grep` name what the second script named, except a heading that comes back at another level. What went with them: the page on which a number stands, the nearest passage for a quotation that is not found, `.docx` read without another program, and words counted by section.
- Whether the skill makes reports better has not been measured. An early pilot on one small clean case, two runs on each side, found no difference against the same model without it.
- Not tried: languages other than English and Vietnamese, scanned sources.

## Make it yours

House rules on language, formats and approvals belong in your own instruction file, which takes precedence. The table of report kinds and the skeletons are the parts to replace first when your field writes other reports, such as inspection or policy briefs. An example from your own work, with what was dropped and why, will do more than another rule.

MIT licence, (c) 2026 ducanh-ceccs. If you copy this folder alone, keep this line; the full text and the notices of adapted parts are at https://github.com/ducanh-ceccs/agent-skills.
