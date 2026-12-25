# build-on-past-work

For anyone who takes something over, picks up last month's work, or asks an assistant to go on with a project that has a history.

## What it solves

An assistant that meets old work tends to do one of two things. It starts again, and proposes as new what was turned down last week. Or it clings to what it finds, and lets an old design or file name decide what should be done today. This skill helps to use the past without being led by it.

What changes when it is used: proposals are held against the record before you see them, "it is there" is said together with how far it goes (written, run once, in use), an empty search is doubted before it is reported, and a decision is kept while carrying it out and put aside when you ask for an opinion.

## When to use it, and when not

- You have inherited a project, some code, a model or a dataset, or a session broke off.
- You want a task list brought up to date from what really happened.
- You need a handover for a colleague or for a second session.
- Someone asks "what do we know about this?" or says "didn't we do this already?"
- An old note or decision is about to carry something important.

| You want to | Better |
|---|---|
| write down, merge or retire notes | `keep-project-knowledge` |
| learn from other people's papers | `learn-from-literature` |
| know whether a model does what you think | `check-a-model` |
| find out why two numbers differ | `trace-a-difference` |
| a daily update for the team | `daily-report` |

## Install

From the folder of the repository, for this skill alone:

```
mkdir -p ~/.claude/skills && cp -r skills/build-on-past-work ~/.claude/skills/      # Claude Code
mkdir -p ~/.codex/skills && cp -r skills/build-on-past-work ~/.codex/skills/        # Codex
```

The commands on this page start in the folder of the skill.

It opens by itself on requests like those above. By name: `/build-on-past-work` in Claude Code, `$build-on-past-work` in Codex.

## An example

*Request:* "Update the table of tasks for the library move from what happened since the meeting of 28 April." The table had ten rows, seven of them "in progress". From the reply (translated and shortened):

> **Look at this first.** Tell the readers again (new, nobody has it yet): the notice of 6 May went to 412 people and says we are closed from 19 to 25 May. The meeting of 8 May moved that to 26 May. [...]
> **Goods lift:** Bình promised the application for 29 April and called it "almost done" on 8 May. I see none among the letters sent.
> **More shelves:** the measurements are there, so this no longer waits for anything, and nobody has started. [...]
> **Please confirm:** may I delete three rows? 8 repeats 1, 4 is a step of 3, and 6 is the upkeep of the table.

## The script

`scripts/sessions.py` reads the session files that Claude Code and Codex keep on your machine and prints your own messages, without tool output and without text that programs added. An invented session, shortened (`list` shows yours):

```
$ python3 scripts/sessions.py resume 5e1c0f3a
first request, 2025-05-06 08:00:
    Results of the spring regatta as one page for the club newsletter
later messages from the user (2):
  2025-05-06 08:10
    No times to the hundredth, and leave the junior heats out
  2025-05-06 08:16 [not answered]
    Can the photo caption name the cox?
last tool call, 2025-05-06 08:15: Bash {"command": "python3 crews.py"}
  it has no result: the session was interrupted there, or is still running
```

| Command | What it prints |
|---|---|
| `sessions.py list --since yesterday` | past sessions with their time, folder and first request |
| `sessions.py messages --since 2025-05-01 --grep budget` | what you wrote, in order of time |
| `sessions.py resume ID` | where one session stopped, and what was never answered |

Values that look like passwords or keys are printed as `***`. It only reads, and nothing leaves the machine. It cannot tell whether a request was carried out; look at the files for that.

The other parts are `SKILL.md` with the judgement, `references/examples.md` with worked cases from invented projects, and three exercises in `evals/` (in Vietnamese). It needs Python 3.9 or later and no packages. The rest works without session files, for instance in a folder that a colleague left you.

## Where it comes from, and how far it was tested

The judgement comes from about eight months of one researcher's work with assistants on several projects, mostly from the moments when they had to correct the assistant: an idea offered again a day after it was dropped, a plan built around old decisions although they had asked to leave them out, a finished matter listed as an open question. Published skills on the same subject were read for comparison. Most of them store and retrieve, and two turn a past failure into a ban, which this one argues against.

- On two invented cases of an earlier round, twice each: 10.0 and 9.5 of 11 with the skill against 8.5 and 9.0 without, and 9.0 and 9.0 of 9 against 8.5 and 8.5.
- On two real tasks in an earlier trial an older version scored below no skill at all. The text was rewritten because of that. On one of the two it now does better than no skill, on the other about the same.
- The library case above, once each: 11.5 of 12 with the skill and 11 without, scored by the author, who knew which was which. The skill opened by itself, which it had failed to do on this kind of request in 7 of 9 earlier sessions in which it was on offer. In this trial it was the only skill on offer, so that is a hint and no more.
- Not tried: Codex, smaller models, projects with several people over weeks.

A strong model does much of this unaided. The gain to expect is in long projects, where the past is spread over many places.

## Using it elsewhere

What does belong to you, such as where decisions are kept and which list is the main one, goes into your project's instruction file.

MIT licence, (c) 2026 ducanh-ceccs. If you copy this folder alone, keep this line; the full text and the notices of adapted parts are at https://github.com/ducanh-ceccs/agent-skills. The block to fill when a session is resumed follows `continue-claude-code-work` in daymade/claude-code-skills (MIT, (c) 2025 daymade).
