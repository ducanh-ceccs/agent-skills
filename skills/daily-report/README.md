# daily-report

For people who have to tell a lead or a team in a few lines what they did today, and whose day ran through a dozen assistant sessions.

## What problem it solves

Two things go wrong with updates written by an assistant. The first is the material: the late session, the commit made by hand and the correction at eight in the evening are not in view, so the update reports the morning. The second is the choice: the draft is either the whole day retold or a list of task names, and in both cases the lead still does not know what came out.

`gather_day.py` takes care of the first. The rest of the skill is about the second: what each piece of work was for, what the reader can use, whose reading it is, and what to leave out. Most of it was learned from drafts that were sent back with "too long", "too thin", "that is not what the lead asked" or "I never proposed that".

## When to use it

- "Write my daily", "what did I do today?", "catch up the last three days"
- An update that is too long, too thin, full of numbers or sounds like a diary

Something else fits better when you want

- **yesterday, today, blockers in a fixed form, from tickets and pull requests**: the `standup` skill in Anthropic's knowledge-work-plugins, with its connectors
- **a journal that fills itself while you work**: the `standup` mod in awesome-claude-mods. It knows only what happened after it was installed, and only in Claude Code
- **a record of achievements for a review**: `brag-sheet` in github/awesome-copilot
- **a document for a meeting**: `meeting-minutes` in this repository
- **a report on results**: `research-report`

## Install and call

From the folder of the repository, for this skill alone:

```
mkdir -p ~/.claude/skills && cp -r skills/daily-report ~/.claude/skills/      # Claude Code
mkdir -p ~/.codex/skills && cp -r skills/daily-report ~/.codex/skills/        # Codex
```

The commands on this page start in the folder of the skill. It opens by itself when you ask for a daily or a catch-up. To call it yourself, type `/daily-report` in Claude Code or `$daily-report` in Codex. Point it once to two or three updates that you or your colleagues sent, since the form is taken from those.

## One day, start to finish

[`examples/canteen-noise`](examples/canteen-noise/README.md) holds an invented day as files: yesterday's update with the lead's question, three raw sessions, the sheet the script makes of them, a draft that is too long, one that is too thin, the update that can go out, and what changed. One item, shortened:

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
| `scripts/gather_day.py` | One day, or any stretch of days, on one sheet |
| `scripts/sessions.py` | The author's own messages from the session files, whole or one line each. The same file as in `build-on-past-work`, where its test is |
| `evals/` | Two exercises (`bus-timetable` in Vietnamese), with a list in English of what a good answer does |

```
$ python3 scripts/gather_day.py --root examples/canteen-noise/sessions --since 2026-05-12 --until 2026-05-12 --tz UTC --out /tmp/day.md
1 project folders, 8 requests, 0 commits, 0 files changed and not committed, 0 without a reply
written to /tmp/day.md
```

That is the invented day. For your own, `--since yesterday --until yesterday` is enough. The sheet reads like this:

```
**claude/cli 1_mornin**, 4 requests
- 10:15 asked: Ah. Then it is not the overlap of the two year groups. At 13:10 they bring the trays back.
  10:17 came back: The bell plan agrees: both groups are seated from 12:00 to 12:30, and the tray return opens at 13:05.
```

It reads the session files of Claude Code and Codex, the local branches of the repositories those sessions worked in, and any `--repo` or `--folder` you add. It writes only the file you name with `--out`. The sheet contains private messages, so it is for you and not for sending. `--help` says what it cannot tell.

Python 3.9 or later (run on 3.12 and 3.13), nothing to install. Git is needed for the commits. The tests run with `python3 scripts/test_gather_day.py`. A day with a gigabyte of session files takes up to a minute.

## Where it comes from, and how far it was tried

From one researcher's updates to a lead between August and December 2026: several dozen messages asking for them or correcting them, eight rounds in which both the rejected and the accepted version are known, and a comparison with 183 updates sent by the same team.

The script replaces throw-away programs that were written again in session after session. Run on one real day, it put 110 requests from 11 sessions and 36 commits on one sheet in under half a minute. For another day, the names in all three items of the update that had been accepted were on the sheet.

The skill was compared twice with the same model without it. On the invented day `seed-bank`, one run each, both updates were good and we could not prefer one: both took the evening result over the morning one, answered the lead's question and left the private session out. In an earlier round, on tasks that had once been corrected by their author, two blind judges gave 7.5 points with the skill and 6.75 without, of 12, which is within what two runs of the same thing can differ by. So do not expect better sentences on a small, clean day. The use lies in days that are neither, and in the script.

What nobody has tried: updates for readers outside research, teams that write in the third person, and session files of other assistants.

## Making it yours

The form comes from your team: put your section names, length and habits in your own instruction file, or let the skill read your last updates. If your readers are clients or managers and not a lead who follows the work, the part to change is "What each kind of work owes the reader".

MIT licence, (c) 2026 ducanh-ceccs. If you copy this folder alone, keep this line; the full text and the notices of adapted parts are at https://github.com/ducanh-ceccs/agent-skills.
