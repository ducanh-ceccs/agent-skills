# revise-existing-text

A skill for Claude Code and Codex for the many texts that are not yours to rewrite: an accepted paper, proofs, a co-author's draft, a shared proposal, a section whose numbers were computed again.

## What it is for

Ask an assistant to "clean up" an accepted paper and you may get a hundred changes back. Each can be defended. Two of them alter a claim, and the author now has to read all hundred. The careful assistant fails the other way: it adds the comma that was asked for and does not mention that the table and the text disagree.

The skill makes the assistant settle first whose text it is, what stage it is in and what was asked. Then it separates what is wrong from what it would merely have written differently, changes as little as solves the problem, and puts the few changes of meaning at the top of its note.

## An example

A colleague writes that a table has been corrected and asks for the new numbers to be put into a finished section, "please don't rewrite". The old text said "the difference was largest on geriatric wards", "in all three groups the rate was lower with mats" and "most falls happened at night, 58 %". The files are in `evals/new-numbers/files`. This is the beginning of the reply of a session with the skill, shortened:

> I've put all the new numbers into `results_new.md`, but **numbers alone were not enough**. Several sentences said the opposite of the new table, so I changed as few words as I could there. Please don't send it as "only the numbers changed", because Hamid approved conclusions that no longer hold.
>
> 1. **Ward groups.** The difference is now largest on medical wards (3.3 against 5.4), no longer on geriatric wards (6.4 against 8.3). [...] the rate is lower with mats in two of the three groups, not all three.
> 3. **Night.** 47 % of falls happen at night, not 58 %. "Most" is now "almost half", in the results and the discussion.

The same model without the skill found the same faults. It left the false sentences standing in the file and listed them in its note. Which of the two you prefer depends on who reads the file next.

## Install

```bash
npx skills@1.12.2 add ducanh-ceccs/agent-skills -s revise-existing-text -g -a claude-code -a codex
```

Without Node.js, copy this folder into `~/.claude/skills/` (Claude Code) or `~/.agents/skills/` (Codex). Updating, removing and whole groups: [front page](https://github.com/ducanh-ceccs/agent-skills#install).

It opens by itself on requests such as "the proofs are here", "apply her comments" or "update the numbers in section 4". By name: `/revise-existing-text` in Claude Code, `$revise-existing-text` in Codex.

**Needs:** `git`.

**Uses when they are there:** `docx` (real tracked changes in a Word file), `nature-response` (the whole reply to reviewers), one program of `academic-writing-skills` (sentences nobody touched that an edit made wrong), `latexdiff` and `latexpand`, `markitdown`, Quarto (one file of numbers for several documents). [docs/companions.md](https://github.com/ducanh-ceccs/agent-skills/blob/main/docs/companions.md) has the command for each, what to mind, and what happens without it.

The commands on this page start in the folder of the skill.

## What is in it

| Part | What you get |
|---|---|
| `SKILL.md` | how far to go at which stage, what to leave, new numbers in old sentences, how to show changes, answering a publisher's questions |
| `references/examples.md` | eight invented cases with a weak and a better way |
| `references/several-versions.md` | the same content in a report, slides, a summary, two languages or two people's copies: which one leads, what has to follow, joining two copies, numbers from one file, what to do about a version that is already out |

What changed between two versions comes from `git diff --word-diff`, once whole and once only what is gone. For a draft in which "may shorten the stay of some patients" became "shortens the stay of all patients" the second list has "may", "some" and "shorten". A clean result does not show that the meaning survived.

## When something else fits better

- The argument itself has to be rebuilt: `research-manuscript` or `research-report`.
- A letter to reviewers after a first round: `nature-response` handles the point-by-point answer thoroughly. This skill has only what a few questions from a publisher or colleague need.
- Making stiff prose sound human: `humanizer`. It may merge paragraphs and change structure, so set the limits before you use it on a text that is somebody else's.
- Judging whether the science holds: `peer-review` (K-Dense, MIT) for a full review, `scientific-critique` here for one claim.

## Where it comes from, and how far it was tested

From one accepted paper, one set of proofs, a joint grant application and several rounds of co-author comments, in which an assistant changed too much, or quietly deleted a colleague's idea because it had found no source. The parts on accepted papers and proofs rest on one paper each.

- **The word diff** was held against four real pairs of versions up to 400,000 characters: it shows every number that was really gone or new.
- **New numbers in an old section** (`evals/new-numbers`), once each: both answers met all ten points. The model needs no help to see these faults in a text of one page.
- **The page on several versions,** four invented cases, marked blind: Sonnet 5.6 met 31 of 33 points without it and 30 with it. Haiku 5.5 met 70 % without and 78 % when told to read it.
- **Not tried:** whether it holds back an eager assistant over a long document.

## Make it yours

If your group has a fixed way of showing changes, such as suggestions in a shared document or a redline PDF, say so in your own instruction file. The words to watch stand in one line in `SKILL.md`; add those of your language.

MIT licence, (c) 2026 ducanh-ceccs. If you copy this folder alone, keep this line; the full text and the notices of adapted parts are at https://github.com/ducanh-ceccs/agent-skills.
