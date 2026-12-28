# research-manuscript

A skill for Claude Code and Codex for writing or rebuilding a paper, a thesis chapter or one section of it, with a checker that finds where a long draft no longer agrees with itself.

## What it is for

A paper drafted by an assistant from a model and its output tends to be correct, complete and unreadable for anyone else. It reads the tables aloud, defends itself against objections nobody raised, explains distinctions it made up, and names its scenarios as the code does. After ten rounds of cutting, the same paper is smooth and says nothing: "substantially higher", with no word on how much or than what.

The skill makes the assistant work out first what the paper says, give each part its own job, and then go through the text as a stranger, phrase by phrase. `scripts/consistency.py` does what no reader does well over forty pages: hold every number, name, figure and abbreviation against the others.

## See it before you install it

`references/worked-section/` has a short invented paper before and after, with its table, notes on the four papers it cites (`sources.md`), and the reasons for each change (`notes.md`). The first sentences of the results:

> *Before.* "Table 2 presents the results for the cohort (v2) in the three towns and the 402 commuters at stations without a stand. The mean number of cycling days per month was 11.2, 12.4 and 9.8 before and 13.1, 12.7 and 10.1 after the installation [...] Cycling increased slightly in all towns."

> *After.* "Commuters cycled more after the stand was installed in one of the three towns. In Arden the number of cycling days rose from 11.2 to 13.1 a month, by 1.9 days (95 % CI 1.2 to 2.6; Table 2). In Belmont and Corrie it rose by 0.3 days, with intervals that reach from a small loss to a gain of a day or more."

## Install and call

Copy or link this folder to `~/.claude/skills/research-manuscript` (Claude Code) or `~/.codex/skills/research-manuscript` (Codex). It needs nothing else from this repository. It opens by itself on requests such as "our co-author finds the results confusing" or "does the paper still agree with itself?". By name: `/research-manuscript` or `$research-manuscript`.

## The checker

It also works without the skill, on Word, LaTeX, Markdown and tables in CSV:

```
$ cd evals/last-check/files && python3 ../../../scripts/consistency.py paper.md table1.csv --names "fountain|refill station|water point"

counts of the same thing that differ [counts]: 2
  pool: 14 (2 times), 15 (1 time)
      paper.md:5: ...waste. We compared sales of bottled water at >>14 public pools<< in the summer before and the summer after a ...
      paper.md:37: At all >>15 pools<< a fountain was used, and sales of bottled wa...

numbers in the abstract or conclusion only [headline]: 2
  23 % stands in the abstract and nowhere else
      paper.md:5: ...fter a fountain was installed. Sales fell by >>23<< %, from 412 to 338 bottles a week. The fall ...
      may be the same thing: 18 %, paper.md:19: ...from 412 to 338 bottles a week, by >>18<< % (Fig. 1, Table 1). At pools with...

abbreviations [abbreviations]: 1
  RR is used before it is written out (paper.md)
```

The paper is invented and the output shortened. The other checks look for one value in two precisions, two spellings of a word, figures nobody mentions and mentions without a figure, gaps in the numbering, marks such as [CITE], and sentences that stand twice. `--help` lists them with their limits. It ends with status 1 when there is something to look at, so it can sit in a build.

It points at places and does not judge them. Two counts are often counts of two things. It does not see a wrong unit, a number in the text that differs from its table, or a sentence that says the opposite of another one.

Other tools for neighbouring faults: LaTeX itself reports undefined references, and `chktex` typographic slips. [Vale](https://vale.sh) enforces a house style in a repository, once you have written down the pairs of words you do not want side by side. The checker of `nature-shared` compares decimals and units of length for terms you name.

## What else is in it

| Part | What you get |
|---|---|
| `SKILL.md` | what each part of a paper has to do, questions to ask at each phrase, signs of a draft that talks to itself, what goes into the supplement |
| `references/worked-section/` | the short paper described above |
| `references/before-and-after.md` | ten single passages, each with its reasons |

The scripts need Python 3.9 or newer and nothing else.

## When something else fits better

- Phrasing and structure by journal and section, with many published examples: `nature-writing` with `nature-shared` (Yuan1z0825, Apache-2.0). It goes well with this skill, which is stronger on finding what is wrong with a draft that exists.
- Reporting guidelines, declarations and a formal record of each claim: `scientific-writing` (K-Dense, MIT).
- References that must exist and match: `citation-management` (K-Dense, MIT).
- Reviewing somebody else's paper: `peer-review` (K-Dense, MIT). Prose that sounds like a machine: `humanizer` (blader, MIT).
- In this repository: `findings-from-results` for what the findings are, `revise-existing-text` for a text whose argument is settled.

## Where it comes from, and how far it was tested

From the rebuilding of one journal paper over a week, with some 230 different margin comments by the senior author and the replies of the author who worked on it, checked against other papers and drafts of the same group. Most of the judgement therefore rests on one paper in one field, read by two people.

- **The checker on real drafts.** Twenty drafts and reports in Word, LaTeX and Markdown, up to 96,000 words, in at most about two seconds. All 24 numbers it called "in the abstract and nowhere else" on three drafts were confirmed by a separate search. 13 of 14 faults planted in a finished paper were listed; the fourteenth was a number that also stood in the supplement, and it now says so.
- **With and without the skill, one session each, scored by us and not blind.** On a one-page paper with twelve points to meet: 12 without, 11.5 with. On a real paper of 18,000 words with twelve planted faults, four of them of kinds the checker cannot see by itself: 8 found without, 10 with, for about a fifth more cost. One run each shows what can happen and not what usually does. In both cases the assistant ran the checker by itself, and in the long one it still passed over two faults that the output listed.
- **An earlier trial** on two real tasks: 9.75 of 15 key points with the skill, 8.0 without, 8.5 with `nature-writing`. That was an older text of this skill, and differences of this size also occurred between two runs of the same set-up.
- Not tried: papers outside engineering, Codex with the checker, a PDF as input (convert it first).

Beside programs of others, on the same input (28 December 2026, more in [docs/verification.md](../../docs/verification.md)): in a paper with 23 planted faults `consistency.py` found 9, the best of the other checkers 7, all together 12. Eleven, such as a wrong sum or a claim against its own table, are found by no program and need a reader. It passes a published paper in which one sentence still has the number of an earlier version; the check named in `revise-existing-text` finds that.

## Make it yours

Journal style, spelling and glossary belong in your own instruction file. If your field divides papers differently, the section "What each part has to do" is the one to rewrite. The names your group tends to mix up can go into a one-line command in your build: `--names "..." "..."`, one group for each thing.

MIT licence, (c) 2026 ducanh-ceccs. If you copy this folder alone, keep this line; the full text and the notices of adapted parts are at https://github.com/ducanh-ceccs/agent-skills.
