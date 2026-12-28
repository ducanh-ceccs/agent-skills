# meeting-minutes

For people who prepare meetings and write up what came out of them, with Claude Code or Codex doing part of the writing.

## What problem it solves

Asked for minutes, a strong model writes something tidy. The trouble is elsewhere:

- it builds the agenda from this week's work and forgets what the lead asked for in passing last time,
- it calls unfinished work a blocker and a colleague's wish a decision,
- two colleagues bring different numbers and it picks one,
- after a long meeting it misses the request made while everyone was packing up, and cannot tell that it did.

The skill holds what one research team learned about these points over eight months of weekly meetings, with the reasons, so that they can be weighed and not just obeyed. It comes with one check that a model cannot do by thinking harder: which parts of the recording no note refers to.

## When to use it

- Before a meeting: agenda, updates, discussion items, "is this worth raising?", "is this really a blocker?"
- When two or more people have each written a version
- After a meeting: from notes, a transcript or both, to decisions, open points and to-dos

Something else fits better when you want

- **a recording and a quick summary**: Wispr Flow, Granola, Otter, or the assistant built into Zoom, Teams or Meet. Their notes are good input. We have compared the notes of one of them with careful minutes of the same meetings; the others we know only by description.
- **a daily or weekly update**: `daily-report` in this repository
- **a written answer to one person**: `answer-people`
- **the lessons behind what a lead keeps saying**: `learn-from-feedback`
- **a very detailed record from a transcript, in Chinese or with diagrams**: `meeting-minutes-taker` in daymade/claude-code-skills

## Install and call

From the folder of the repository, for this skill alone:

```
mkdir -p ~/.claude/skills && cp -r skills/meeting-minutes ~/.claude/skills/      # Claude Code
mkdir -p ~/.codex/skills && cp -r skills/meeting-minutes ~/.codex/skills/        # Codex
```

The commands on this page start in the folder of the skill. It opens by itself on requests such as "draft tomorrow's agenda" or when you hand over a transcript. To call it yourself, type `/meeting-minutes` in Claude Code or `$meeting-minutes` in Codex. Give it the previous minutes, everyone's points and, afterwards, your own handwritten notes. A photo of the page will do.

## One meeting, start to finish

[`examples/bike-share`](examples/bike-share/README.md) is an invented meeting with every step as a file: the last minutes, two colleagues' points that contradict each other, a weak and a good document for the meeting, a transcript, working notes, weak and good minutes, and a page on what changed and why. The turning point before the meeting, shortened:

> **Weak.** Empty hours fell from 31 to 22 a week, a clear success. However, Lan reports 12 to 11. Options: make it permanent, stop it, do nothing. Question for Ines: what should we do?
>
> **Good.** Omar had used the total and Lan the weekday mornings, and both are right. The extra run helps in the evening and not in the morning.

## What is in the folder

| Part | What it is for |
|---|---|
| `SKILL.md` | What to raise and how, merging, minutes, to-dos |
| `references/long-recordings.md` | Working through one to three hours of transcript without losing the middle |
| `references/examples.md` | Short weak and better pairs |
| `references/team-profile.md` | The conventions of one team, as an example. They are not advice, and yours take their place |
| `templates/team-profile.md` | A page to fill in for your team, and where to find the answers |
| `examples/bike-share/` | The worked meeting |
| `evals/` | Two exercises (`library-premeeting` in Vietnamese), with a list in English of what a good answer does |

For a long recording, `references/long-recordings.md` has 25 lines of Python that list the stretches no note points to. On the worked meeting:

```
covered: 480 of 825 words

150 words, lines 44-49: Speaker 2: Okay. Speaker 1: Good, I think that is everything. Thank you both. ...
142 words, lines 31-38: Speaker 1: Sorry, someone is at the door. One moment. ...
```

The first stretch holds a task with a deadline on the next day, the second is about soup. The notes have to carry the line of each point, as `[118]` or `[118-131]`.

## Where it comes from, and how far it was tried

The judgement comes from one research team: about forty transcribed meetings between August and December 2026, the drafts that were sent back, and what the lead asked for. The question "what will someone look up in a month?" is an idea of daymade's `meeting-minutes-taker` (MIT).

What we did with it:

- **The search for gaps on ten real meetings** whose notes carried line numbers, then still with a script of 289 lines. It listed between none and 24 stretches, eight on average. On eight real meetings the lines that replaced it on 28 December 2026 found 59 of its 67 stretches and 11 more. In the two meetings whose stretches we read by hand, 5 of 34 held something the notes lacked. The rest was small talk or noted under another place.
- **The whole skill on a real transcript of 70 minutes**, three runs of a strong model, two with the skill and one without. We had listed 16 requests of the lead. All three runs kept at least 15, and only one, with the skill, had the sixteenth. For a meeting of this length the skill does not find more. What still has to be looked up, such as a figure with an impossible unit, stood in the minutes themselves with the skill and only in the reply without it. In one of the two runs the model skipped the search for gaps, and in the other the test set-up blocked it, so ask for it by name when it matters.
- **Preparing a meeting, one invented case, one run**: it met nine of the ten points we had written down beforehand. No comparison was made this time.

What nobody has tried: meetings of more than about eight people, transcripts in languages other than Vietnamese and English, and notes that carry times and not lines.

## Making it yours

Fill in `templates/team-profile.md` from your last three documents, save it as `references/team-profile.md`, and say in your instruction file that this is your team. The skill then gives way to it wherever the two differ. If your meetings are not about research, the part to look at first is "Choose what earns meeting time": in a team that runs a service, open incidents or priorities may take the place of new results.

MIT licence, (c) 2026 ducanh-ceccs. If you copy this folder alone, keep this line; the full text and the notices of adapted parts are at https://github.com/ducanh-ceccs/agent-skills.
