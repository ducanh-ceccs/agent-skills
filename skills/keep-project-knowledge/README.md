# keep-project-knowledge

For people who work on something for months, alone or with an assistant, and find that each new week or session starts by working out again what was already known.

## What it solves

Notes pile up in two bad ways. The lasting things are never written down, or they stand among so many outdated ones that nobody trusts them. This skill holds the judgement in between: what is worth keeping from an afternoon, which note is its home, how to word it so that a stranger believes it as far as it deserves, what to do when two notes say different things, and how to retire a page without losing the reasons in it. It comes with a program that finds the damage a reader cannot see from inside one note.

What changes when it is used: a new result corrects the page that was wrong, including the summary at its top, instead of becoming "Update 20 October" at the bottom.

## When to use it, and when not

- After a stretch of work, a meeting or a site visit, to put away what should last.
- When a folder of notes, a wiki or the memory of an assistant has grown messy.
- When two notes disagree, or a page says "current" and nobody is sure.
- Before someone takes over who will have only the notes.

| You want to | Better |
|---|---|
| use what is already there, or take over somebody's work | `build-on-past-work` |
| turn a correction into a lasting way of working | `learn-from-feedback` |
| write minutes | `meeting-minutes` |
| find out why two results differ | `trace-a-difference` |
| check web links | [lychee](https://github.com/lycheeverse/lychee) |
| check that a README still fits its Python code | [docrot](https://github.com/dager23/docrot) |
| check the instruction files of Claude Code | `/doctor prompt-audit` in Claude Code |

It gives no permission to change other people's records, and it does not say that you must keep notes. That is for your team to settle.

## Install

From the folder of the repository, for this skill alone:

```
mkdir -p ~/.claude/skills && cp -r skills/keep-project-knowledge ~/.claude/skills/      # Claude Code
mkdir -p ~/.codex/skills && cp -r skills/keep-project-knowledge ~/.codex/skills/        # Codex
```

It opens by itself on requests such as "put what matters from today into our notes". To call it by name, use `/keep-project-knowledge` in Claude Code and `$keep-project-knowledge` in Codex.

## An example

`assets/textile-store/` holds a small invented set of notes about a museum store, before and after. One note says the humidity is held at 54 %, another says 50 %. From the folder of this skill:

```
$ cd assets/textile-store/before && lychee --offline --include-fragments --root-dir / --no-progress './**/*.md'
[ERROR] .../drawings/room_2.pdf (at 16:16) | File not found. Check if file exists and path is correct
$ grep -rn 'humidity' .
./climate_notes.md: ... 54 %       ./status.md: ... 50 %
nothing leads to ./loggers_march.md
points to a closed note: ./README.md:15: ... plan_2025.md ...
```

(shortened) The lost note explains the two numbers: the old loggers read 4 points too high, so it is the same air. In `after/` that is one sentence in `climate.md`, and the target is no longer thought to have been lowered. `references/examples.md` tells the whole way.

## What is in the folder

| Part | What it gives you |
|---|---|
| `SKILL.md` | the judgement, about four pages |
| `templates/entries.md` | forms for a finding, a decision, a trap and a closed note, each filled in |
| `scripts/same_cell.py` | one quantity with two values: table cells with the same row and column and another number in another note |
| `references/examples.md`, `evals/` | five worked cases; one exercise (in Vietnamese) |
| `assets/textile-store/` | the example folder, before and after |

Nothing is needed for the judgement and for `same_cell.py` (Python 3.9). For a folder with many links get [`lychee`](https://github.com/lycheeverse/lychee) (Apache-2.0, one file of 8 MB, since 2020); [`jscpd`](https://github.com/kucherenko/jscpd) (MIT, needs Node) finds passages that stand twice. Notes have to be Markdown.

## Where it comes from

The core is the experience of one researcher and an assistant with several hundred notes over eight months: a log of instructions that only ever grew and helped nobody to remember, reviews that each left one more overview, a "source not found" that was read as a fact although an older note had the source, and a clean-up around a few pages that are corrected in place. Compared with, and partly drawn from: Michael Nygard's decision records and [MADR](https://adr.github.io/madr/) (reasons and rejected options), Andy Matuschak's evergreen notes (one idea, titled as a statement), the documentation chapter of *Software Engineering at Google* (one canonical page, dated review), and the question "can this be looked up where it is defined?" from `docs-cleaner` by daymade (MIT). Nothing was copied.

## How far it was tested

- **A script that went.** Until 28 December 2026 a script of 604 lines looked for seven kinds of fault. On 2,246 real notes `lychee` took 3 seconds and it 41, and `lychee` had found 43 dead links that it missed. Of its other findings on two real folders, 5 of 8 closed notes, 10 of 18 shared passages and 3 of 3 differing values were worth acting on. In real work it was never called. What went with it: contents lists with wrong line numbers (17 in those notes). Its look for table cells with two values came back a day later as `same_cell.py`, 80 lines: in 138 real documents of one project it found 55 such cells in 0.3 seconds, where the old check had found 11. Four were opened, and each was one quantity with two values. No outside program was found that does this, and no session reads 138 documents for it.
- **The skill in one invented case over two sessions**, once with and once without. The first session had to put a day's notes into a messy folder, the second had only the folder. Both arms kept all the facts, and both second sessions answered 8 of 8 questions. The difference was one point of 12: without the skill the correction was added under the old, wrong paragraph; with it the page was rewritten. The model did most of this unaided.
- **Not tried:** large folders over weeks, several people writing at once, smaller models, Codex. Those are the cases it was made for, so the evidence for them is experience and not a trial.

## Using it elsewhere

Put your own file names, status words and who decides into your project's instruction file, and leave the skill as it is. If your field must prove its history (audits, clinical work, safety), use append-only decision records instead of the table that is corrected in place.

MIT licence, (c) 2026 ducanh-ceccs. If you copy this folder alone, keep this line; the full text and the notices of adapted parts are at https://github.com/ducanh-ceccs/agent-skills.
