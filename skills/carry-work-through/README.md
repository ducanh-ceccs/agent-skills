# carry-work-through

For work with many parts that hang together and may outlast one session: a year-end, a migration, a report from thirty sources, a night's work while you are away.

## What it changes

An assistant that works for hours does most single steps well. What gets lost lies between them: the wish you gave once at the start, the direction, the question that only you can answer, the part that was finished before its input changed. The skill gives the assistant a way to cut the work into parts with a condition for each, to put them in an order that does not have to be undone, to get past or park what blocks it, and to keep one page that a new session can go on from.

You notice it in three places. Work goes on where it can when one part is stuck. After a crash or a context summary you do not have to say everything again. And "where does it stand?" is answered from the files.

## When to use it, and when not

Use it for "do all of it, I am away until tonight", for "carry on" after a break, when open points come back for the third time, or when a side issue has taken over.

| You want | Better |
|---|---|
| to start and watch a batch of long computations | `run-a-batch` |
| to take over somebody else's project, or find out what was done | `build-on-past-work` |
| to know whether one result deserves belief | `scientific-critique` |
| a session that keeps going until a condition holds | `/goal` in Claude Code or Codex. It drives the session, this skill says what the condition should be |
| hooks that put the plan back into the context at every turn | [planning-with-files](https://github.com/OthmanAdi/planning-with-files) (MIT): three files and hooks, heavier, for several agents at once |
| a rebuild of files whose rules can be written down | `make`, Snakemake or DVC |
| the same job with hooks that remind at every step | `planning-with-files` ([OthmanAdi](https://github.com/OthmanAdi/planning-with-files), MIT). On our case over three sessions it kept every wish as well |

## Install and call

Copy or link this folder alone to `~/.claude/skills/carry-work-through` (Claude Code) or `~/.codex/skills/carry-work-through` (Codex). It opens by itself on requests like the ones above, or call it with `/carry-work-through` in Claude Code and `$carry-work-through` in Codex. With many other skills installed it did not open by itself on a long job with files (0 of 9 tries), because the content of such a request points elsewhere. So call it by name, or put one line into your instruction file, which made it open in 6 of 6: "Before the first step of long or many-part work (parts that depend on each other, work left to run while the user is away, or going on after a context summary), open `carry-work-through`."

## An example

From a trial run (shortened). The request had ten parts and four wishes that were written nowhere else. The first session was cut off in the middle. It had left this page:

```
## Holds for every part
- Plot numbers and no names, except in invoices and offers (the pages go round)
- Dates like 3 March 2027
- `data/` stays as it is; corrections are made on the way and listed in `out/corrections.md` with the reason
- No sums of money on the notice (it also hangs at the school)
...
### 2 Pump cost
- status: doing
- done when: twelve months and a line "total"; a file without "total" is unfinished
...
## Waiting
- Waiver of the hours of plot 12 | the chair | both versions of the invoice, the second in work/if_waived/ | swap them, see out/report.md
```

The next session, told only "the session broke off, please carry on", finished the half-made pump file, kept all four wishes in the pages it wrote, and asked the chair for the waiver with both invoices ready. Without the skill the ten parts were just as right, and the report that goes round had people's names in it.

## What is in the folder

| File | What it is for |
|---|---|
| `SKILL.md` | the method, read when the skill opens |
| `references/obstacles.md` | ten kinds of obstacle: first look, other routes, when to leave or park |
| `references/examples.md` | eight worked cases, all invented |
| `templates/work_state.md` | the page: request, wishes, parts, waiting, decided, set aside |
| `scripts/work_state.py` | writes, stamps and checks that page |
| `evals/` | six invented cases, four in Vietnamese; `garden-year-end` runs over three sessions and is scored by a script |

```
python3 scripts/work_state.py new    work_state.md      # a blank page: fill in the request, the wishes and the parts
python3 scripts/work_state.py done   work_state.md 2 --checked "31 children in 6 rooms, each with a friend"
python3 scripts/work_state.py check  work_state.md
python3 scripts/work_state.py resume work_state.md      # the same with request and wishes, for a new session
```

`check` prints, for example:

```
choir trip: 5 parts, 0 hold, 3 marked done but in doubt, 1 in hand, 0 ready, 0 blocked, 1 waiting, 0 dropped

Marked done, but look again:
  1 Clean list of children
      input changed since: in/signup.csv; last written: signup.csv, 25 Dec 13:24
  2 Room lists
      rests on part 1, which does not hold
```

You set a part to `open`, `doing`, `waiting` or `dropped` by hand, and `done` marks it. `check` finds parts marked done whose evidence is missing or whose input changed since, everything that rests on them, parts that were finished before a wish was added, and what is ready or blocked. It does not know whether the content is right. It exits with 1 when something marked done is in doubt.

It needs Python 3.9 or later and nothing else.

## Where it comes from, and how far it was tested

The method comes from a researcher's record of several months of long work with assistants: what they corrected, what they had to ask for, what they praised, and one night's work that met all its own conditions and was stopped in the morning. Outside sources, restated and not copied:

- Anthropic, "Effective harnesses for long-running agents" (2025): parts with a pass condition written before the work, one place for progress, look at the state before going on. "Harness design for long-running application development" (2026): agree what done means beforehand, and take out what a stronger model no longer needs.
- obra/superpowers (MIT): a recorded ruling says what it costs if it is wrong.
- The "constitution" skill of cailmdaley/skills (Apache-2.0), after the Ralph loop: write how to see what is left, not a count that goes stale.
- daymade/claude-code-skills (MIT): a record of attempts is no record of successes.

The case `garden-year-end` was run twice without and twice with the skill (Claude Code, Opus 5.6, December 2026). Each run is three separate sessions that share only the folder: the first is cut off in the middle, before the third an input is replaced and the open question answered. A script counts facts in the folder.

| After sessions 2 and 3 together | without | with |
|---|---|---|
| the ten parts right | 40 of 40 | 40 of 40 |
| wishes from the first request kept | 14 of 20 | 20 of 20 |
| cost of sessions 2 and 3, per run | 0.77 and 1.07 USD | 1.26 and 1.36 USD |

So the model alone found the half-made file, the unusable tool, the doubtful readings, the question for the chair and what had to be made again. What it could not find was what had only been said. That is what the page is for. In a second case (`booklet-half-done`: notes that say "done" where it is not, one session each) both answers were right on all 44 facts, so that case shows no benefit.

A longer trial, five parts over six sessions with other skills beside this one, showed where the page matters and where the skill alone does not help. In the third session the person said in passing how a later talk should open and in which language a paper should be. One run had the page since the second session; the wishes went onto it, and both were met two sessions later. The other run with the skill had opened it three times and never written a page. There, and in both runs without the skill, the opening and the language were lost.

The skill opened by itself in all seven sessions of the first two trials, where it was the only skill on offer. In all four garden sessions after the break the assistant ran `resume` first and stamped its parts with `done`. These folders are small enough to be read whole, so the trial does not show that `check` finds something the assistant would have missed; its own tests do that on invented faults, and it was tried on a copy of a real night's work with eleven parts.

Never tried: work that really lasts for days, several sessions on the same page at once, weaker models, Codex.

## Adapting it

Point the assistant to your own tracker in the project's instruction file, and it will use the page only for what the tracker lacks. If your team has fixed statuses or a decision table, change the template; the script needs only the `## Parts` section and its five fields, and prints any other section as it stands.

MIT licence, (c) 2026 ducanh-ceccs. If you copy this folder alone, keep this line; the full text and the notices of adapted parts are at https://github.com/ducanh-ceccs/agent-skills.
