# explain-clearly

For the moment when somebody in the conversation wants to understand something well enough to judge it, use it or pass it on, and the first explanation did not get there or must not fail.

## What it solves

Explanations by people who know a matter begin with the solution, in words that were coined while finding it. Everything is correct, and the listener cannot say what problem it solves. More detail makes it worse. This skill works from the other end: what is missing in this person's picture, the problem before the proposal, one small case that can be followed by hand, then the size of the effect in their own case.

What changes when it is used: a request for approval says what happens without the change; a rule is walked through once before it is stated; and when somebody repeats it in their own words, the step that differs is found, instead of a "yes, exactly".

## When to use it, and when not

- "What is this?", "Why is it done this way?", "I don't follow", "Simpler, please."
- Somebody retells it to check their understanding.
- You are about to ask for a decision on something technical.

| You want to | Better |
|---|---|
| answer somebody who is not in the conversation | `answer-people` |
| read one paper in depth | `nature-paper-xray` or another reading skill |
| have a report that others keep | `research-report` |
| a course over several sessions, with exercises | [`teach` of mattpocock/skills](https://github.com/mattpocock/skills) (MIT) |

A quick fact needs none of this.

## Install

From the folder of the repository, for this skill alone:

```
mkdir -p ~/.claude/skills && cp -r skills/explain-clearly ~/.claude/skills/      # Claude Code
mkdir -p ~/.codex/skills && cp -r skills/explain-clearly ~/.codex/skills/        # Codex
```

By name: `/explain-clearly` in Claude Code, `$explain-clearly` in Codex.

## An example

From `examples/a-proposal.md`, invented. First attempt: "For KPI 4 I propose to replace the unweighted mean delay by the load-weighted mean. Please approve." Third attempt (shortened):

> Take two buses. One is on time with 10 people in it. The other is ten minutes late with 90. The average bus is 5 minutes late. The average passenger is 9 minutes late, because nearly everybody sat in the second one. It happens here too, since our full buses are the late ones:

![Bars for six buses. The width is the number of passengers, the height the minutes late. The wide bars are also the high ones.](examples/bus-delay.png)

> Counted by bus we report 5.3 minutes, counted by passenger 7.5. [...] Shall I change it, and compute last year again?

## What is in the folder

| Part | What it gives you |
|---|---|
| `SKILL.md` | the judgement, about four pages |
| `examples/a-proposal.md` | from the problem to a decision, with the two attempts that failed |
| `examples/a-rule.md` | how a rule works, walked through, and what to do when it is said back wrongly |
| `examples/one-name.md` | two attempts that failed because one word stood for two things, and a table worked by hand that takes them apart |
| `examples/make_figures.py [folder]` | draws the two pictures into a folder that exists (`bus-delay.png`, `flour-rule.png`) and prints the numbers used in the text. A start for your own: an average of unequal things, a rule that acts at certain moments |
| `references/examples.md` | nine short cases, each with a weak and a better answer, among them one table of many small choices in two versions |
| `evals/library-visits/` | an exercise (in Vietnamese), with a list in English of what a good answer does |

There is no checker. Whether somebody has understood shows when they say it back, and no script can see that.

## What it needs

Nothing for the text. Matplotlib for the drawings.

## Where it comes from, and how far it was tried

From several months of one researcher's questions to AI assistants, and from the points at which an explanation finally worked: usually after the original problem had been stated again, with a small example and the real numbers.

- **An earlier comparison on one case** gave the same score with this skill and without it (7.0 and 7.0). A strong model explains well when it is asked a clear question. The skill is of most use after an explanation has failed, or before a decision, and that has not been measured.
- **A look at real reactions** led to the rows on "Why is this in here?" and "How do the others do it?" in the first table. In both cases assistants had answered a different question from the one that was meant.
- The two long examples and their pictures were made for this folder and have not been shown to outsiders.

## Adapting it

- Replace the examples by explanations from your own field that worked, and keep the attempts that failed. They teach more than the final version.
- Language, tone and the terms people may be expected to know belong into your own instructions.

MIT licence, (c) 2026 ducanh-ceccs. If you copy this folder alone, keep this line; the full text and the notices of adapted parts are at https://github.com/ducanh-ceccs/agent-skills.
