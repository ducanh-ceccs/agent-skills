# research-manuscript

A skill for Claude Code and Codex for writing or rebuilding a paper, a thesis chapter or one section of it, with a question for a fresh reader that finds where a long draft no longer agrees with itself.

## What it is for

A paper drafted by an assistant from a model and its output tends to be correct, complete and unreadable for anyone else. It reads the tables aloud, defends itself against objections nobody raised, explains distinctions it made up, and names its scenarios as the code does. After ten rounds of cutting, the same paper is smooth and says nothing: "substantially higher", with no word on how much or than what.

The skill makes the assistant work out first what the paper says, give each part its own job, and then go through the text as a stranger, phrase by phrase. A second reader with one question then holds every number, name and figure against the others, which no author does well over forty pages.

## See it before you install it

`references/worked-section/` has a short invented paper before and after, with its table, notes on the four papers it cites (`sources.md`), and the reasons for each change (`notes.md`). The first sentences of the results:

> *Before.* "Table 2 presents the results for the cohort (v2) in the three towns and the 402 commuters at stations without a stand. The mean number of cycling days per month was 11.2, 12.4 and 9.8 before and 13.1, 12.7 and 10.1 after the installation [...] Cycling increased slightly in all towns."

> *After.* "Commuters cycled more after the stand was installed in one of the three towns. In Arden the number of cycling days rose from 11.2 to 13.1 a month, by 1.9 days (95 % CI 1.2 to 2.6; Table 2). In Belmont and Corrie it rose by 0.3 days, with intervals that reach from a small loss to a gain of a day or more."

## Install

```bash
npx skills@1.12.2 add ducanh-ceccs/agent-skills -s research-manuscript -g -a claude-code -a codex
```

Without Node.js, copy this folder into `~/.claude/skills/` (Claude Code) or `~/.agents/skills/` (Codex). Updating, removing and whole groups: [front page](https://github.com/ducanh-ceccs/agent-skills#install).

It opens by itself on requests such as "our co-author finds the results confusing" or "does the paper still agree with itself?". By name: `/research-manuscript` in Claude Code, `$research-manuscript` in Codex.

**Needs:** nothing. For a paper in several LaTeX files `latexpand` (part of TeX Live), for a Word file `uvx 'markitdown[docx]==0.1.10' paper.docx`.

**Uses when they are there:** `bibtex-check` (does each reference exist, and is it the right one), files of `nature-shared` and `nature-writing` (the discussion, main text or supplement, the cover letter), `nature-data` (the statement on data). [docs/companions.md](https://github.com/ducanh-ceccs/agent-skills/blob/main/docs/companions.md) has the command for each, what to mind, and what happens without it.

The commands on this page start in the folder of the skill.

## Does the paper agree with itself?

`SKILL.md` has the question to give to a fresh reader. From what one of them wrote about a published paper of 16 pages with planted slips, shortened:

```
- L4 vs L206: accuracy 87.6 % (abstract) | 86.7 (table). The stated 4.6 % gain over 82.1 fits 86.7.
- L22 vs L4, L218: state of the art on "twelve NLP tasks" | "eleven" (abstract) and "11 NLP tasks"
- L94 vs L410: 340M parameters | 345M parameters
- L744 vs L387: 84.2 | 84.4 for the same setting
```

The first three had been planted, the last is the authors' own. Such a list points at places, and some are no faults: open each one.

Other tools for neighbouring faults: LaTeX itself reports undefined references, and `chktex` typographic slips. [Vale](https://vale.sh) enforces a house style in a repository, once you have written down the pairs of words you do not want side by side. The checker of `nature-shared` compares decimals and units of length for terms you name.

## What else is in it

| Part | What you get |
|---|---|
| `SKILL.md` | what each part of a paper has to do, questions to ask at each phrase, signs of a draft that talks to itself, what goes into the supplement |
| `references/worked-section/` | the short paper described above |
| `references/before-and-after.md` | ten single passages, each with its reasons |
| `references/what-goes-where.md` | main text or supplement, shortening, a pile of sensitivity tests, what goes with a submission |

Nothing has to be installed. `latexpand` (part of TeX Live) or `markitdown` (`uvx 'markitdown[docx]==0.1.10' paper.docx`) make one plain file of a paper.

## When something else fits better

- Phrasing and structure by journal and section, with many published examples: `nature-writing` with `nature-shared` (Yuan1z0825, Apache-2.0). It goes well with this skill, which is stronger on finding what is wrong with a draft that exists.
- Reporting guidelines, declarations and a formal record of each claim: `scientific-writing` (K-Dense, MIT).
- References that must exist and match: `citation-management` (K-Dense, MIT).
- Reviewing somebody else's paper: `peer-review` (K-Dense, MIT). Prose that sounds like a machine: `humanizer` (blader, MIT).
- In this repository: `findings-from-results` for what the findings are, `revise-existing-text` for a text whose argument is settled.

## Where it comes from, and how far it was tested

From the rebuilding of one journal paper over a week, with some 230 margin comments by the senior author and the replies of the author who worked on it, checked against other papers and drafts of the same group. Most of the judgement therefore rests on one paper in one field, read by two people.

- **The question to a fresh reader:** on a paper with eleven planted slips a new session of each of two models listed all ten that were contradictions or leftovers, for 0.30 and 0.65 USD. A program of 862 lines had listed 7.
- **With and without the skill,** one session each, scored by us: a one-page paper, 12 of 12 without and 11.5 with; a real paper of 18,000 words with twelve planted faults, 8 found without and 10 with, for a fifth more cost.
- **Its model paper claimed too much in the title** until 29 December 2026, against its own advice. An outside reading found that.
- **Not tried:** papers outside engineering, trials with registered outcomes, a PDF as input (convert it first).

## Make it yours

Journal style, spelling and glossary belong in your own instruction file. If your field divides papers differently, the section "What each part has to do" is the one to rewrite.

MIT licence, (c) 2026 ducanh-ceccs. If you copy this folder alone, keep this line; the full text and the notices of adapted parts are at https://github.com/ducanh-ceccs/agent-skills.
