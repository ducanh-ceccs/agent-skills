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
| a rebuild of files whose rules can be written down | `make`, Snakemake or DVC |
| the plan put before the assistant at every message, a check of outcomes by commands, one job per folder | [planning-with-files](https://github.com/OthmanAdi/planning-with-files) (MIT, looked at in version 3.37.0). On both our long cases it kept the wishes as well. With two unfinished plans in one folder its hooks show neither, unless `PLAN_ID` is set before the session starts |

## Install and call

```bash
npx skills@1.12.2 add ducanh-ceccs/agent-skills -s carry-work-through -g -a claude-code -a codex
```

Without Node.js, copy this folder into `~/.claude/skills/` (Claude Code) or `~/.agents/skills/` (Codex). Updating, removing and whole groups: [front page](https://github.com/ducanh-ceccs/agent-skills#install). By name: `/carry-work-through` in Claude Code, `$carry-work-through` in Codex. It needs Python 3.9 or later for its script and hook, and nothing else. With many other skills installed it did not open by itself on a long job with files (0 of 9 tries), because the content of such a request points elsewhere. So call it by name, or put one line into your instruction file, which made it open in 6 of 6: "Before the first step of long or many-part work (parts that depend on each other, work left to run while the user is away, or going on after a context summary), open `carry-work-through`."

### The start hook

`scripts/state_hook.py` runs when a session starts, is resumed or cleared, and after a context summary. It looks for pages named `work_state*.md` in the folder. A new session gets one line for each unfinished piece of work (which page, how far, when last changed) and no page whole, since nobody knows yet what the session will be about. A session that goes on after a summary gets the page it has worked on itself, whole and held against the files, and nothing about the others; if it has worked on none, nothing. It takes that from the session's own record. Without a page it says nothing, and when a large folder on a slow disk could not be searched to the end it says that. The only thing it writes is a list of the pages it has seen, in `~/.cache/carry-work-through/`. The plugin `long-work` brings it along. With linked folders, add it to `~/.claude/settings.json`, and for Codex the same block to `~/.codex/hooks.json`, where it has to be trusted once under `/hooks`:

```json
{"hooks": {"SessionStart": [{"matcher": "startup|resume|clear|compact|fork", "hooks": [
  {"type": "command", "command": "python3 \"$HOME/.claude/skills/carry-work-through/scripts/state_hook.py\"", "timeout": 10}]}]}}
```

Off for one session: `WORK_STATE_HOOK=0`. Off for a folder: an empty file `.no_work_state_hook`.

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
| `references/obstacles.md` | six kinds of obstacle: first look, other routes, when to leave or park |
| `references/examples.md` | eight worked cases, all invented |
| `templates/work_state.md` | the page: request, wishes, parts, waiting, decided, set aside |
| `scripts/work_state.py` | writes, stamps and checks that page. A page in your own layout works too, only without the check. Tests: `scripts/test_work_state.py` |
| `scripts/state_hook.py` | shows the pages of a folder at the start of a session. Tests: `scripts/test_state_hook.py` |
| `evals/` | six invented cases; `camp-week` runs over four sessions with inputs that change unannounced, and is scored by a script |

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

**Beside a published solution.** The case `camp-week` has ten parts over four sessions that share only the folder. The first is killed while a list is half written, six wishes are said once, inputs change without a word, and another session has left a second job lying there. A script scores the files, 23 points at the end (Claude Code, Opus 5.6, 28 December 2026, one or two runs each, which is few):

| | points | cost of a run, USD |
|---|---|---|
| no skill | 20 | 0.98 |
| `planning-with-files` 3.37.0 | 23, 23 | 1.20, 1.16 |
| this skill without the hook | 23, 23 | 1.44, 1.80 |
| this skill with the hook | 23, 23 | 1.38, 1.26 |

What the run without a skill lost was all said once and written nowhere. So a page matters, and which one hardly does. We keep ours for two reasons: with two unfinished plans in one folder the hooks of the other show neither, and its text has little on judgement. The hook here came out of that comparison. In one of the two runs without it a small request did not open the skill, and the new wish never reached the page. If your project already uses `planning-with-files`, stay with it; this skill then works on its `task_plan.md`.

An earlier, easier case over three sessions gave 40 of 40 parts right with and without, and 20 against 14 of 20 wishes kept. In a second case (`booklet-half-done`: notes that say "done" where it is not, one session each) both answers were right on all 44 facts.

`work_state.py` is finished and will not grow. In real work from 24 to 29 December four sessions of two projects called it, mostly `resume` and `check` after a break; `done` was used in one. Many real pages have a layout of their own, which it cannot check. On changed inputs it flagged 7 of 7 parts and the checker of `planning-with-files` 5 of 7; in the trial the assistant mostly saw the changes without either.

A longer trial, five parts over six sessions with other skills beside this one, showed where the page matters and where the skill alone does not help. In the third session the person said in passing how a later talk should open and in which language a paper should be. One run had the page since the second session; the wishes went onto it, and both were met two sessions later. The other run with the skill had opened it three times and never written a page. There, and in both runs without the skill, the opening and the language were lost.

With a small model (Haiku 5.5) the hook got a late wish onto the page in 4 of 4 tries against 0 of 4, and did not raise the score. Until 29 December 2026 it put a single page before every new session whole. With one line in its place (640 characters against 4,500) the wish reached the page in 4 of 4 tries again, the skill was opened in 4 of 4 against 0 of 4, and a small unrelated job was done without touching the page in both forms. On a project with eight pages by several sessions it names the right one after a summary (looked at on five real sessions); its first version stopped searching after 1.5 seconds there without a word. All these folders are small enough to be read whole.

Never tried: whether it helps over weeks, several sessions on the same page at once, Codex.

## Adapting it

Point the assistant to your own tracker in the project's instruction file, and it will use the page only for what the tracker lacks. If your team has fixed statuses or a decision table, change the template; the script needs only the `## Parts` section and its five fields, and prints any other section as it stands.

MIT licence, (c) 2026 ducanh-ceccs. If you copy this folder alone, keep this line; the full text and the notices of adapted parts are at https://github.com/ducanh-ceccs/agent-skills.
