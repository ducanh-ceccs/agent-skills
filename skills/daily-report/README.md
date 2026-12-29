# daily-report

For people who have to tell a lead or a team in a few lines what they did today, and whose day ran through a dozen assistant sessions.

## What problem it solves

Two things go wrong with updates written by an assistant. The first is the material: the late session, the commit made by hand and the correction at eight in the evening are not in view, so the update reports the morning. The second is the choice: the draft is either the whole day retold or a list of task names, and in both cases the lead still does not know what came out.

A few lines in `SKILL.md` take care of the first. The rest of the skill is about the second: what each piece of work was for, what the reader can use, whose reading it is, and what to leave out. Most of it was learned from drafts that were sent back with "too long", "too thin", "that is not what the lead asked" or "I never proposed that".

## When to use it

- "Write my daily", "what did I do today?", "catch up the last three days"
- An update that is too long, too thin, full of numbers or sounds like a diary

Something else fits better when you want

- **yesterday, today, blockers in a fixed form, from tickets and pull requests**: the `standup` skill in Anthropic's knowledge-work-plugins, with its connectors
- **a journal that fills itself while you work**: the `standup` mod in awesome-claude-mods. It knows only what happened after it was installed, and only in Claude Code
- **a record of achievements for a review**: `brag-sheet` in github/awesome-copilot
- **a document for a meeting**: `meeting-minutes` in this repository
- **a report on results**: `research-report`

## Install

```bash
npx skills@1.12.2 add ducanh-ceccs/agent-skills -s daily-report -g -a claude-code -a codex
```

Without Node.js, copy this folder into `~/.claude/skills/` (Claude Code) or `~/.agents/skills/` (Codex). Updating, removing and whole groups: [front page](https://github.com/ducanh-ceccs/agent-skills#install).

It opens by itself when you ask for a daily or a catch-up. Point it once to two or three updates that you or your colleagues sent, since the form is taken from those. By name: `/daily-report` in Claude Code, `$daily-report` in Codex.

**Needs:** Python 3.9 or later for `said.py`, and `git`. The text needs nothing.

The commands on this page start in the folder of the skill.

## One day, start to finish

[`examples/canteen-noise`](examples/canteen-noise/README.md) holds an invented day as files: yesterday's update with the lead's question, three raw sessions, the sheet made of them, a draft that is too long, one that is too thin, the update that can go out, and what changed. One item, shortened:

> **Too long.** Checked the recorder's clock against the school bell and found that it was still on winter time, so all times since 29 March were one hour early. Corrected import_levels.py and made all daily curves again.
>
> **Too thin.** Fixed a clock error.
>
> **Good.** Correction to yesterday: the loudest moment is 13:10 and not 12:10. So it is not the two year groups sitting together, it is the trays coming back.

## What is in the folder

| Part | What it is for |
|---|---|
| `SKILL.md` | Collecting, choosing and wording an update |
| `references/examples.md` | Weak and better pairs for the usual problems |
| `examples/canteen-noise/` | The worked day |
| `scripts/said.py` | The author's own messages from the session files of Claude Code and Codex, with what came back. The same file as in `build-on-past-work`, where its test is |
| `evals/` | Two exercises (`bus-timetable` in Vietnamese), with a list in English of what a good answer does |

```
$ python3 scripts/said.py 2026-05-12 --answers examples/canteen-noise/sessions
2026-05-12 10:15  1_mornin  Ah. Then it is not the overlap of the two year groups. At 13:10 they bring the trays back.
    -> The bell plan agrees: both groups are seated from 12:00 to 12:30, and the tray return opens at 13:05.
```

That is the invented day (times are those of your machine). For your own, `today` or `yesterday` is enough. It only reads, and it prints private messages, so the output is for you and not for sending. The commits come from `git log`; the lines stand in `SKILL.md`.

Python 3.9 or later, nothing to install. Three days with 600 session files took seven seconds.

## Where it comes from, and how far it was tested

From one researcher's updates to a lead between August and December 2026: several dozen messages asking for them or correcting them, eight rounds in which both the rejected and the accepted version are known, and a comparison with 183 updates sent by the same team.

- **On a clean day it gave nothing that showed.** On the invented day `seed-bank`, one run each, both updates were good, and we could not prefer one. On older real tasks two blind judges gave 7.5 of 12 points with it and 6.75 without, which is within what two runs of the same thing differ by.
- **So the use to expect** is on days that are not clean: work spread over several sessions, a correction to yesterday's figure, a result nobody can read yet.
- **Not tried:** updates for readers outside research, teams that write in the third person, session files of other assistants.

## Making it yours

The form comes from your team: put your section names, length and habits in your own instruction file, or let the skill read your last updates. If your readers are clients or managers and not a lead who follows the work, the part to change is "What each kind of work owes the reader".

MIT licence, (c) 2026 ducanh-ceccs. If you copy this folder alone, keep this line; the full text and the notices of adapted parts are at https://github.com/ducanh-ceccs/agent-skills.
