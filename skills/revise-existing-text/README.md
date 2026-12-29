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

## Install and call

Copy or link this folder to `~/.claude/skills/revise-existing-text` (Claude Code) or `~/.codex/skills/revise-existing-text` (Codex). It opens by itself on requests such as "the proofs are here", "apply her comments" or "update the numbers in section 4". By name: `/revise-existing-text` or `$revise-existing-text`.

## What is in it

| Part | What you get |
|---|---|
| `SKILL.md` | how far to go at which stage, what to leave, new numbers in old sentences, how to show changes, answering a publisher's questions |
| `references/examples.md` | seven invented cases with a weak and a better way |
| `references/several-versions.md` | the same content in a report, slides, a summary, two languages or two people's copies: which one leads, what has to follow, joining two copies, numbers from one file, what to do about a version that is already out |

What changed between two versions comes from `git diff --word-diff`, once whole and once only what is gone. For a draft in which "may shorten the stay of some patients" became "shortens the stay of all patients" the second list has "may", "some" and "shorten". A clean result does not show that the meaning survived.

## What it needs

`git`. To show changes to others, `git diff --word-diff` and `latexdiff`; Word's own tracked changes need Word, LibreOffice or a docx skill.

## When something else fits better

- The argument itself has to be rebuilt: `research-manuscript` or `research-report`.
- A letter to reviewers after a first round: `nature-response` handles the point-by-point answer thoroughly. This skill has only what a few questions from a publisher or colleague need.
- Making stiff prose sound human: `humanizer`. It may merge paragraphs and change structure, so set the limits before you use it on a text that is somebody else's.
- Judging whether the science holds: `peer-review` (K-Dense, MIT) for a full review, `scientific-critique` here for one claim.

## Where it comes from, and how far it was tested

From one accepted paper, one set of proofs, a joint grant application and several rounds of co-author comments, in which an assistant changed too much, or quietly deleted a colleague's idea because it had found no source. The parts on accepted papers and proofs rest on one paper each.

- **Two scripts that went.** Until 28 December 2026 a script of 490 lines compared two versions, and one of 241 lines applied lists of replacements. On four real pairs of versions up to 400,000 characters the word diff shows every number that was really gone or new. On one pair the script called 48 numbers gone that still stood there, because an interval written in square brackets looked like a citation to it. What went with the first: footnotes of Word files read directly, 3.50 and 3.5 taken as one number, and old words of size listed beside new numbers; the word diff has to be read for these. The second repeats what the edit tools of an assistant now do. Neither was used in real work.
- One case with and one without the skill (`evals/new-numbers`), read by us and not blind: both met all ten points we had set beforehand. The model used needs no help to see these faults in a text of one page.
- `references/several-versions.md`, on four invented cases, judged blind against keys written before the page: Sonnet 5.6 met 31 of 33 points without the skill and 30 with it, so it does not need the page for a small folder. Haiku 5.5 met 70 % without and 78 % when told to read the page (three runs for each case); what it gained was mostly the handout that was already out. On the two cases that were also run with the skill as it was before, the page brought nothing more (70 % each). The page and the cases come from the same experience, and the worked case on the page is built like one of them, which favours the page. Two of the cases are in `evals/`.
- Not tried: whether it holds back an eager assistant over a long document.

## Make it yours

If your group has a fixed way of showing changes, such as suggestions in a shared document or a redline PDF, say so in your own instruction file. The words to watch stand in one line in `SKILL.md`; add those of your language.

MIT licence, (c) 2026 ducanh-ceccs. If you copy this folder alone, keep this line; the full text and the notices of adapted parts are at https://github.com/ducanh-ceccs/agent-skills.
