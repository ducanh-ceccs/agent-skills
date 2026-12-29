---
name: daily-report
description: Write or fix a short work update for a lead or team, such as a daily, a stand-up note, a catch-up for days you skipped, from sessions, commits or notes. For "what did I do today?", or an update that is too long, too thin, full of numbers or reads like a diary. Not for minutes or full reports.
---

# Daily report

The people who read this were not there. They want to know what moved, where to find it and how the author reads it, so that they can answer, correct or redirect the work. They read it between other messages.

The person who did the work knows far too much about the day. The difficulty is choosing. An update that retells the day buries the one thing worth knowing. An update trimmed to bare task names says nothing either.

What follows is what usually helps, with the reason. `references/examples.md` shows weak and better versions side by side, and `examples/canteen-noise/` carries one invented day from the raw sessions to the finished update.

Paths such as `scripts/...` and `references/...` start at the folder that holds this file, not at the folder you are working in. Run a script as `python3 <that folder>/scripts/<name>.py`.

## Find out how this team writes

Section names, tone, links, figures and where the text goes are the team's business. Take them from the user's rules, or from the last few updates of the author and of colleagues, as they were sent. Where you have both your earlier drafts and what the author made of them, compare the two and ask why each thing went: it was of no use to these readers, they knew it already, or it was only too much for that day. On one team the drafts ran to two or three times the length of what was sent, and the difference was the story of the work. If there is nothing to go by, two parts will do: what was done and what comes next.

## Collect the whole day first

If the author has given you the points, write from those, and look further only where one is unclear or does not fit the results. Otherwise have the whole day in view before choosing, including the late hours. A piece of work that seemed minor may hold the result of the day, and work often goes on after the first draft.

If something already sums up the day, such as a running log or session summaries, start from it. Check that it reaches the end of the day, covers every line of work and was written from what came out, not from what was planned. Then open the original records only where it is thin or contradicts itself, and for the results you are going to report.

Where there is no such summary and the work was done with Claude Code or Codex, a few lines lay out the day:

```bash
day=$(date +%F)                                                                     # or the first of the days that were skipped
python3 scripts/said.py "$day" --answers > day.md                                   # what the author asked, in every session, and the last words that came back
for r in ~/work/*/; do                                                              # commits of all branches, and what is changed and not committed
    [ -e "$r/.git" ] || { echo "$r is no repository of its own"; continue; }
    git -C "$r" log --exclude=refs/stash --all --no-merges --since="$day 00:00" --date=format:'%F %H:%M' --format="$(basename "$r") %ad %an: %h %s"      # written when, by whom: a rebase brings old work, a fetch that of others
    git -C "$r" status --short | sed "s|^|$(basename "$r") not committed: |"
done >> day.md 2>&1                                                                 # a repository that git refuses to read says so here
```

The clock time in `--since` matters: with the date alone git starts at the present time of that day and drops the commits of the morning. Looking session by session, the late one and the commit made by hand are the ones that get missed. The sheet is a map and not the update: open the session or the file behind every result you report, since what an assistant said at the end of a turn may be wrong or overtaken. It holds private messages, so it stays with you.

Whichever way, note four things:

- what each piece of work was started for: a question from the lead, a problem that stood in the way, a next step promised earlier,
- what came out, from the latest output. A plan, an early message or an earlier run may have been overtaken, and what was said about that run does not carry over to the new one,
- what the author picked, rejected or concluded in their own words,
- what the previous update already told people, and whether it still holds.

When a day held more than an update can carry and the author is at hand, show them the pieces of work, one line each with what came out, and let them tick. That is quicker for both than a draft that chose wrongly.

## Start each item from what the work was for

An item is easiest to follow when it answers one question. So two tasks on the same object usually stay apart when they answer different questions, and reading, checking and coding done for a task belong to that task. If you cannot tell what an item was for, ask the author or leave it out. Readers will not be able to tell either.

Say the question or the problem in a few words, then what was found for it. When the lead asked for something specific, such as whether there is a common way of doing a step, the item has to answer that, and "none found so far" is an answer.

A route was often chosen for a reason, and that reason tells you what to report. If the team opened other people's code because their papers do not explain a step, report what the code shows and not what the papers say. If they read widely, report what was learned from the reading. How it compares with the team's own work is a second matter.

## Say what came out, and no more than the day supports

Give the result and what it means for the question. The lead wants the author's reading as well as the fact, so look for that reading in the records. When it is not there, do not make one up in the author's name: leave the fact to speak, and offer the reading in your reply. Looking into something is not proposing it, and a proposal is not a decision. Wording the author hands you is checked against the results like any other: if it says higher and the numbers say lower, tell them.

A number stays when the point is unclear without it. "Outages fall by four fifths" may be the point. Six values from a table are there to be looked up, and the link or the figure does that.

Work with nothing to conclude yet needs its state and, if the author has one, the suspicion behind it, marked as a suspicion: "still running; I think the new rule stops the pump too early". This is the moment at which a lead can save the author a week. If the author has none, the state is enough; do not supply one.

## What each kind of work owes the reader

The same question, what can the reader use, has a different answer for each kind of work.

- **Reading.** A paper is not news because it was read. Say what was read for which task, what was learned and which document now holds it. Papers read for the same question share an item, since the reader follows the question and not the reading list.
- **A review of a text, code or data.** Say what was looked at, where the remarks are, and what they make the team think or do differently. An account of the checklist that was gone through tells the reader none of that.
- **A check or a comparison.** Say what was held against what, how it came out and what follows: what stays in use, what has to change, what can now be decided. "Confirmed" alone makes a lead ask "and then?". If the author has not got that far, tell the author that this question will come.
- **Building and repairing.** Say what was built or repaired and what state it is in now: whether it runs, and how far it was tried. Add a consequence only when something has to be run again or earlier results can no longer be used. A list of the bugs met on the way is the diary again.
- **Runs and experiments.** Say which question was tested, whether the run finished, is still going or failed, and the result in a sentence. That holds most of all when the result overturns a claim or a decision the team is working with.
- **A changed document or product.** Give the state it is in, how the new version differs from the last, and who did which part.

## Give room by what was learned

A long day of reading that taught the team several things may need two items. A small fix may need none. Under a large piece of work, choose the points a colleague would not have guessed. A line that everyone in the field already knows takes the place of one they do not.

Keep what the author picked, also when you shorten. If you would have chosen differently, say so in your reply.

## Choose what stays out

During the day you explained many things so that the author could follow and decide. That was for them. The readers of the update need little of it, and these usually give them nothing to use:

- step-by-step reasoning that lives in the linked document,
- checks and repairs that restore what should have been right anyway,
- the instructions that started the task, and the rules you are following,
- file names, versions and run counts given as signs of effort,
- what earlier updates have told, tools the team uses every day, and arguments against something nobody is doing,
- where files are stored. If readers should open something, get it to a place they can reach and link it.

The test is what this reader can do with it, not which kind of detail it is. A version belongs in the text when two are in circulation or the result holds for only one of them. A run count belongs there when it decides how far to trust the result, a file name when someone has to open or replace that file. The reason for a choice belongs there when the lead may see it differently. An abandoned approach stays, in a few words, when it explains why the work changed direction, and a correction stays, with how wrong it was, when readers have already seen the wrong version.

An item with nothing in it to report goes, however well it is worded, and rewording it is time lost. The follow-up of a meeting is such an item until it has brought a result or a decision. Upkeep that others rely on, such as minutes or a tracker brought up to date, can be one short line, and so can a line that only says where something now is, when others have to open it. Names and short codes that these readers use every day may stay; the ones that only you use have to be spelled out. Problems go in when they change what readers should believe or when someone has to act, with what is blocked and what is needed.

## When it is too long, or too thin

Find out first whether the points themselves are in question. In a draft nobody has chosen from yet, too long and too thin usually have the same cause, and trimming every line keeps the list and loses the point. Decide what the reader should take away, bring together the lines that serve it, and let go of those that serve nothing. There is no right length. A day with four results is longer than a day with one.

Once the author has settled the points, "a bit shorter" is about the wording. Then every point stays. What goes is what is said twice, what the figure shows anyway, what an earlier update has told, and words that carry nothing. When that is used up, name the point you would drop next and let the author decide.

When the author finds it too thin, look at the findings you picked: they may be the ones everybody knows, while a better one from the same work was left out. Then look for real work nobody has heard about, such as a question settled, a dataset made usable, something handed to a colleague. Do not split one task into several or dress up housekeeping. For work that runs over weeks, report what moved today and word it so that it does not read as one day's achievement.

## Next steps

Take them from where the work stands when the update goes out. An earlier plan may list something that is already running, or that someone has since decided. Each step names something that will exist when it is done, so that the reader can see where the project is heading and object in time. Criteria for accepting a result, parameters to change and the order of debugging belong in a plan. In the update they hide where the project is going.

## Before handing over

- Reading only the items, does someone who was not there know what each was for and what came out?
- Is each reading, proposal and plan in the text one that the author made, and is everything the author picked still there?
- Does every number, state and next step match the latest records, and does each result name the version it comes from when that matters?
- Does anything in the last update need correcting here?

These questions are for you. In your reply, mention only what the author may want to put back, add or check: work you left out, a reading you think is missing, a result nobody has checked. If there is nothing of the kind, the update is the whole reply. Sending it is the author's step.
