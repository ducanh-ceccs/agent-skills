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
$ python3 scripts/check_notes.py assets/textile-store/before
7 notes in assets/textile-store/before, date of change from the file system
...
Same row and column, different numbers (candidates): 1
  climate_notes.md:9  target relative humidity / value: 54 %
      50 % in status.md:15

No other note mentions it (candidates): 2
  loggers_march.md:1  Loggers replaced
      nothing in this folder leads a reader here
```

(shortened) The lost note explains the two numbers: the old loggers read 4 points too high, so it is the same air. In `after/` that is one sentence in `climate.md`, and the target is no longer thought to have been lowered. `references/examples.md` tells the whole way.

## What is in the folder

| Part | What it gives you |
|---|---|
| `SKILL.md` | the judgement, about four pages |
| `scripts/check_notes.py FOLDER` | seven checks: dead links and paths, contents lists with wrong line numbers, stated dates older than the content, closed notes that others still point to, the same passage in two notes, table values that differ, notes nothing leads to. `--base DIR` tells it where paths in the notes start, `--only` picks checks, `--json` is for other programs. It never writes |
| `templates/entries.md` | forms for a finding, a decision, a trap and a closed note, each filled in |
| `references/examples.md`, `evals/` | five worked cases; one exercise (in Vietnamese) |
| `assets/textile-store/` | the example folder, before and after |

It needs Python 3.8 or later and nothing else. Git is used for dates when the folder is under git. Notes have to be Markdown. The words that mark a note as closed are known in English and Vietnamese; give others with `--retired-words`.

## Where it comes from

The core is the experience of one researcher and an assistant with several hundred notes over eight months: a log of instructions that only ever grew and helped nobody to remember, reviews that each left one more overview, a "source not found" that was read as a fact although an older note had the source, and a clean-up around a few pages that are corrected in place. Compared with, and partly drawn from: Michael Nygard's decision records and [MADR](https://adr.github.io/madr/) (reasons and rejected options), Andy Matuschak's evergreen notes (one idea, titled as a statement), the documentation chapter of *Software Engineering at Google* (one canonical page, dated review), and the question "can this be looked up where it is defined?" from `docs-cleaner` by daymade (MIT). Nothing was copied.

## How far it was tested

- **The checker on copies of two real folders** (about 400 and 40 notes), every finding looked at by hand. Wrong line numbers 10 of 10 right, stale dates 5 of 5, missing files 11 of 17 (most others were in another repository or branch). Of the candidates, 5 of 8 closed notes, 10 of 18 shared passages and 3 of 3 differing values were worth acting on. In a third folder it named 32 notes nothing led to, and 22 of them were not named in the four other indexes we searched either.
- **The skill in one invented case over two sessions**, once with and once without. The first session had to put a day's notes into a messy folder, the second had only the folder. Both arms kept all the facts, and both second sessions answered 8 of 8 questions. The difference was one point of 12: without the skill the correction was added under the old, wrong paragraph; with it the page was rewritten. The model did most of this unaided.
- **Not tried:** large folders over weeks, several people writing at once, smaller models, Codex. Those are the cases it was made for, so the evidence for them is experience and not a trial.

## Using it elsewhere

Put your own file names, status words and who decides into your project's instruction file, and leave the skill as it is. If your field must prove its history (audits, clinical work, safety), use append-only decision records instead of the table that is corrected in place.

MIT licence, (c) 2026 ducanh-ceccs. If you copy this folder alone, keep this line; the full text and the notices of adapted parts are at https://github.com/ducanh-ceccs/agent-skills.
