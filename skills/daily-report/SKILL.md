---
name: daily-report
description: Write or revise a short work update for a lead or team, such as a daily report, stand-up note or catch-up over several days, from sessions, logs, commits or notes. Use this when someone asks for a daily, a progress update or "what did I do today", or says an update is too long, too thin, full of numbers or sounds like a diary. Not for meeting minutes or full research reports.
---

# Daily report

The people who read this were not there. They want to know what moved, where to find it and how the author reads it, so that they can answer, correct or redirect the work. They read it in a minute, between other messages.

The person who did the work knows far too much about the day. The difficulty is choosing. An update that retells the day buries the one thing worth knowing. An update trimmed to bare task names says nothing either.

What follows is what usually helps, with the reason. `references/examples.md` shows weak and better versions, for when you want to see one carried through.

Paths such as `scripts/...` and `references/...` start at the folder that holds this file, not at the folder you are working in. Run a script as `python3 <that folder>/scripts/<name>.py`.

## Use the team's form

Section names, tone, links, figures and where the text goes are the team's business. Take them from the user's rules, or from the last few updates by this author and by colleagues. If there is nothing to go by, two parts will do: what was done and what comes next. Writing an update is not permission to send it.

## Collect the whole day first

If the author has given you the points, write from those, and look further only where one is unclear or does not fit the results. Otherwise have the whole day in view before choosing, including the late hours. A piece of work that seemed minor may hold the result of the day, and work often goes on after the first draft.

If something already sums up the day, such as a running log or session summaries, start from it. Check that it reaches the end of the day, covers every line of work and was written from what came out, not from what was planned. Then open the original records only where it is thin or contradicts itself, and for the results you are going to report. Where there is no such summary, go through the records themselves. For work done with Claude Code or Codex, `python3 scripts/sessions.py messages --since today` lists what the author asked for through the day, in order and across projects, and `python3 scripts/sessions.py list` shows which sessions there were, so that the late ones are not missed. Either way, note four things:

- what each piece of work was started for: a question from the lead, a problem that stood in the way, a next step promised earlier,
- what came out, from the latest output. A plan, an early message or an earlier run may have been overtaken, and what was said about that run does not carry over to the new one,
- what the author picked, rejected or concluded in their own words,
- what the previous update already told people, and whether it still holds.

## Start each item from what the work was for

An item is easiest to follow when it answers one question. So two tasks on the same object usually stay apart when they answer different questions, and reading, checking and coding done for a task belong to that task. If you cannot tell what an item was for, ask the author or leave it out. Readers will not be able to tell either.

Say the question or the problem in a few words, then what was found for it. When the lead asked for something specific, such as whether there is a common way of doing a step, the item has to answer that, and "none found so far" is an answer.

A route was often chosen for a reason, and that reason tells you what to report. If the team opened other people's code because their papers do not explain a step, report what the code shows and not what the papers say. If they read widely, report what was learned from the reading. How it compares with the team's own work is a second matter.

## Say what came out, and no more than the day supports

Give the result and what it means for the question. The lead wants the author's reading as well as the fact, so look for that reading in the records. When it is not there, do not make one up in the author's name: leave the fact to speak, and offer the reading in your reply. Looking into something is not proposing it, and a proposal is not a decision. Wording the author hands you is checked against the results like any other: if it says higher and the numbers say lower, tell them.

A number stays when the point is unclear without it. "Outages fall by four fifths" may be the point. Six values from a table are there to be looked up, and the link or the figure does that.

Work with nothing to conclude yet usually needs no more than a line with its state. Unfinished is a fine state. Say which part of the result exists.

## What each kind of work owes the reader

The same question, what can the reader use, has a different answer for each kind of work.

- **Reading.** A paper is not news because it was read. Say what was read for which task, what was learned and which document now holds it. Papers read for the same question share an item, since the reader follows the question and not the reading list.
- **A review of a text, code or data.** Say what was looked at, where the remarks are, and what they make the team think or do differently. An account of the checklist that was gone through tells the reader none of that. Corrections of citations, layout, numbering and typing stay in the review itself.
- **Building and repairing.** Say what was built or repaired and what state it is in now: whether it runs, and how far it was tried. Add a consequence only when something has to be run again or earlier results can no longer be used. A list of the bugs met on the way is the diary again.
- **Runs and experiments.** Say which question was tested, whether the run finished, is still going or failed, and the result in a sentence. That holds most of all when the result overturns a claim or a decision the team is working with.
- **A changed document or product.** Give the state it is in, how the new version differs from the last, and who did which part. The clerical steps of producing it give the reader nothing.

## Give room by what was learned

A long day of reading that taught the team several things may need two items. A small fix may need none. Under a large piece of work, choose the points a colleague would not have guessed. A line that everyone in the field already knows takes the place of one they do not.

Keep what the author picked, also when you shorten. If you would have chosen differently, say so in your reply.

## Choose what stays out

These usually give the reader nothing to use:

- step-by-step reasoning that lives in the linked document,
- checks and repairs that restore what should have been right anyway,
- the instructions that started the task, and the rules you are following,
- file names, versions and run counts given as signs of effort,
- what earlier updates have told, tools the team uses every day, and arguments against something nobody is doing,
- where files are stored. If readers should open something, get it to a place they can reach and link it.

The test is what this reader can do with it, not which kind of detail it is. A version belongs in the text when two are in circulation or the result holds for only one of them. A run count belongs there when it decides how far to trust the result, a file name when someone has to open or replace that file. The reason for a choice belongs there when the lead may see it differently. An abandoned approach stays, in a few words, when it explains why the work changed direction, and a correction stays, with how wrong it was, when readers have already seen the wrong version.

Upkeep that others rely on, such as minutes or a tracker brought up to date, can be one short line. Problems go in when they change what readers should believe or when someone has to act, with what is blocked and what is needed.

## When it is too long, or too thin

Both have the same cause: nobody chose. Trimming every line of a long draft keeps the list and loses the point. Decide what the reader should take away, bring together the lines that serve it, and let go of those that serve nothing. There is no right length. A day with four results is longer than a day with one.

When the author finds it too thin, look again for real work nobody has heard about, such as a question settled, a dataset made usable, something handed to a colleague. Do not split one task into several or dress up housekeeping. For work that runs over weeks, report what moved today and word it so that it does not read as one day's achievement.

## Next steps

Take them from where the work stands when the update goes out. An earlier plan may list something that is already running, or that someone has since decided. Each step names something that will exist when it is done, so that the reader can see where the project is heading and object in time. Criteria for accepting a result, parameters to change and the order of debugging belong in a plan or a specification. In the update they hide where the project is going.

## Before handing over

- Reading only the items, does someone who was not there know what each was for and what came out?
- If the lead had asked one of these questions, would the item satisfy them?
- Is each reading, proposal and plan in the text one that the author made?
- Which line could be cut without anyone missing it?
- Is everything the author picked still there?
- Does every number, state and next step match the latest records, and does each result name the version it comes from when that matters?
- Does anything in the last update need correcting here?

These questions are for you. In your reply, mention only what the author may want to put back, add or check: work you left out, a reading you think is missing, a result nobody has checked. If there is nothing of the kind, the update is the whole reply.
