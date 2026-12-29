# research-direction

For the question "what should I study?", in all its forms: a topic without a question, five questions and no way to choose, a finished pile of results looking for a purpose, or an idea that may have been done already.

Ask an assistant for a research question while your results lie on the table, and it will ask what the results can answer. Such a question can always be answered, and often nobody was waiting for it. This skill starts from what is not understood, develops the ideas you already carry, tells three easily confused situations apart (studied before, obvious, not done here), and ends with a choice.

## What changes when it is used

| Instead of | You get |
|---|---|
| "How do the four cities differ in reliability, and which factors explain it?" | "When passengers can see where the bus is, does unpredictability still cost them anything?" with the four cities as a means |
| your topic handed back in five better words | the notes you wrote earlier, taken one step further: what is not known, why not, and what each answer would mean |
| "this has been studied, so drop it" | what a repetition would add: whether it holds, how large it is, where it stops |
| "no study has looked at our region" | a sentence on what people cannot decide without the study |
| a table of options and "please choose" | one direction, the reason, what is given up, and what would change the advice |

## When to use it, and when not

| You want to | Better |
|---|---|
| write out hypotheses, rival explanations and what each predicts | `hypothesis-generation` (K-Dense). It has tables and checks for that, once the question stands |
| run a brainstorming meeting with several people | `scientific-brainstorming` (K-Dense) |
| build an idea from a library of papers, with a record of every search | `light-idea` (Light-Science, in Chinese) |
| find the papers | `paper-lookup`, `literature-review` (K-Dense) |
| decide what to compare and how, once the question stands | `study-design` in this repository |
| turn finished results into findings | `findings-from-results` in this repository |

## Install

```bash
npx skills@1.12.2 add ducanh-ceccs/agent-skills -s research-direction -g -a claude-code -a codex
```

Without Node.js, copy this folder into `~/.claude/skills/` (Claude Code) or `~/.agents/skills/` (Codex). Updating, removing and whole groups: [front page](https://github.com/ducanh-ceccs/agent-skills#install).

It opens by itself on requests such as "what should I study next?", "is this new?" or "which framing should the paper take?". It works best when it can see your notes. The ideas you had before are its first material, so say where they are. By name: `/research-direction` in Claude Code, `$research-direction` in Codex.

**Needs:** nothing.

**Uses when they are there:** `paper-lookup` (searching for earlier work). [docs/companions.md](https://github.com/ducanh-ceccs/agent-skills/blob/main/docs/companions.md) has the command for each, what to mind, and what happens without it.

The commands on this page start in the folder of the skill.

## An example

Request (the exercise `evals/market-stalls`, translated): a student has two years of data on 60 market stalls and a notebook, and asks for a question for the thesis.

From the answer (a real run, shortened and translated):

> I suggest going on from the question you wrote down in March at one of the markets: **when a supermarket opens near a street market, does the market lose customers all day, or only in the afternoon? And if only then, why does the morning hold?**
> Somebody who has never seen your scores would want this answer. If customers go all day, the market is being replaced. If only the afternoon goes, the two share the day. The average number of customers can fall by the same amount in both cases, and your score uses the average. [...]
> **Closed markets (May).** You dropped this for lack of a list. In August the office sent one, with 19 markets, dates and reasons. The ground for dropping it is gone, and it is my second choice. [...]
> **What you give up:** a large sample that is easy to defend. **What would change my mind:** if fewer than about five markets have counts on both sides of the opening.

The question had been in the student's own notebook for months, below the results. So had the news that revived the dropped idea.

## The parts

| Part | What it is for |
|---|---|
| `SKILL.md` | the method, read by the assistant |
| `references/checking-earlier-work.md` | five search routes for finding the nearest work under another name, four statements that a search can support, and a card for ideas that are set aside |
| `templates/positioning-note.md` | two pages that show a lead or a funder where a study stands beside earlier work |
| `references/positioning-note-filled.md` | such a note filled in for an invented study, with the weak entry one often sees beside the better one |
| `references/examples.md` | seven worked cases from several fields |
| `evals/` | one exercise (in Vietnamese), with a list in English of what a good answer does |

There is no script: a program that scored ideas would hide the reasons, which are the only part worth having.

The card for an idea that is set aside is small and earns its keep: without it a new session proposes the same idea again as new. It holds the strongest objection and what would bring the idea back.

## Where it comes from, and how far it was tested

Mostly from what one researcher told an assistant over two months of shaping a paper: that proposals kept circling around finished runs, that ideas mentioned weeks before were forgotten, that leaving a measure behind was taken for leaving the subject. Corrections that had been carried too far are part of it, in both directions. The search routes, the four statements and the card are adapted from `light-idea` in Light0305/Light-Science (MIT); that strong work nearby shows that a problem matters was learned from `idea-creator` (wanshuiyin/Auto-claude-code-research-in-sleep).

- **On the invented case above** it found the question in the notebook that the key had been written for.
- **On `market-stalls`,** three runs a side, two judges: 8.0 of 8 points with it and 7.7 without, and after the price of faults 6.3 and 7.0. Neither side is ahead.
- **Not tried, and hard to try:** whether it leads to better questions over months.

## Adapting it

How much weight a question's practical use should have differs between fields. The skill asks who would think or do something differently; in basic research read it as what colleagues would understand differently. Put your group's fixed themes, and what is outside its scope, into your own instruction file or the project's notes, so that the assistant reads them as facts and not as part of the method.

MIT licence, (c) 2026 ducanh-ceccs. If you copy this folder alone, keep this line; the full text and the notices of adapted parts are at https://github.com/ducanh-ceccs/agent-skills.
