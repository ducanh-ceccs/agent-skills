---
name: carry-work-through
description: Bring long or many-part work to its end. Cut it into parts, order them, get past obstacles, keep the state, recover after a break. For "do all of it", "keep going, I'm away", "where does it stand?", "why did you stop?", or going in circles. Not for batches of runs or judging one result.
---

# Carry work through

Long work seldom fails inside a step. It fails between the steps. Parts are done in an order that has to be undone. One missing thing holds up ten that do not need it. The session breaks off and nobody can say which files are whole. A side road takes the day. Everything is ticked off, and it is not what the person wanted.

This skill is about those joints. It is for work whose parts hang together and that may not be finished in one sitting. For a small job, read the request, do it and look at the result; the rest is overhead.

What follows is what usually helps, with the reason. The person's own rules on permissions and on where records are kept come first. Paths such as `scripts/...` start at the folder that holds this file, not at the folder you are working in.

## Read what is being asked

A request is short because the person counts on everything said before it. Most misreadings are of five kinds.

- **What "it" points to.** Usually the last thing they looked at (the figure just shown, the page they quoted), not the thing you worked on longest.
- **The whole, or an example.** "For instance the Saturday chart" names one case. Ask what caused the fault. If the cause sits in something shared (a style, a rule, a source), the others have it too and belong to the request. If it is local, only that one does. The reverse is as common: a suggestion or a remark is not an order to switch.
- **What should come back.** An answer, something to look at first, a draft, or a change in place. "Why is this here?" is a question: say what it does there, and change the work when the answer shows that it has to be changed or when they say so.
- **Whose conditions these are.** A format or a standard of proof that nobody asked for makes the work longer and the result stranger. A condition of theirs that your method cannot meet is a reason to look for another method, and not to drop it. If every method runs into it, tell them that this condition is what holds the work up; they may well lift it.
- **What it is for, and by when.** The same sentence can ask for twenty minutes or two days. The use also decides later which side issues matter.

When two readings lead to different work and nothing at hand decides, say your reading in a line before the long stretch, and begin with what is right under both.

## Cut it into parts that can be shown to be finished

A part is something that can be opened when it is finished: a table, a letter, a tested change, an answer. Cut where something is handed on, because there it can be checked and there a break does no harm. "Look into the complaints" is an activity. "Which of the three complaints is about us, with the page that shows it" is a part, and "cannot be told from these files" may be one of its answers.

Give each part its condition before you start on it. Afterwards the condition shrinks to what was reached. Three kinds, each stronger than the one before:

1. it is there and whole (36 letters, the last line is present),
2. it agrees with something outside itself (the sum of the invoices equals the summary, as many rows as forms, the figure in the letter is the figure in the table),
3. the person can do with it what they want it for.

The second kind finds what reading it again does not. If a condition turns out wrong, change it openly and say why.

Then hold the whole list against the person: **could all of this be ticked off, and would they still send it back?** Conditions about how the work is done (every run valid, every record filled in) can all be met while the direction is wrong. So write at least one line in their terms, and write a refusal down in full with its reason. "No survey" shortened to "a short survey" is how a night's work gets thrown away at breakfast.

## Put the parts in order

Not by which is easiest. Four things pull, usually in this order.

1. **What could make other parts wrong or pointless**: a doubtful input, two sources that disagree, a guess about what is wanted. A short look there comes first.
2. **What takes long by itself**: a slow program, an answer from somebody, a delivery. Count back from the deadline, start the longest chain now, and work on something else meanwhile.
3. **One item through all steps** before all items through the first step. It shows the fault of step five before step one has been done forty times. While the direction is not confirmed, it is also the small result to show.
4. **What most other parts rest on.**

The easy parts fill the gaps. Between equals, take the one that leaves something usable if you are stopped. And mark the part they are waiting for. On a list of twenty it looks like all the others, nineteen of them move, and on the day it is the one that is missing.

Two parts can go side by side when neither reads what the other writes, they do not write to the same place, and the result of one would not change how you do the other. The third is the one overlooked: ten letters written at once before the first was judged are ten letters to rewrite.

When helpers come back, open their files and not only their report, and see whether two results clash. Report every variant you sent out, also those that disagree. Trying twenty and telling about the one that worked is choosing by the answer.

When a part waits for an input, bring it up to the gap: the text with a hole that cannot be missed, the calculation tried on last year's figures. When the input comes, little is left to do. Do not fill the hole with a likely number, since later nobody sees that it was one.

## Keep the state outside the conversation

What was said only in conversation is lost first, at a context summary, a crash or in the next session. A new session that looks around finds a half-made file or a changed input by itself. It cannot find a wish that was spoken once and written nowhere, and it does not know that something is missing. The request itself is usually among what is lost.

So keep one page, the state file, whenever the work may outlast the session or the person has said things that hold for all of it. Where the project has a plan or tracker of its own, use that and add what it lacks. With `planning-with-files` that is its `task_plan.md`: the wishes go to the very top, since its hooks show the first fifty lines, and with two unfinished plans in one folder they show neither. The to-do list built into the tool you run in belongs to the session; it is good for steps and not for this.

`python3 <skill folder>/scripts/work_state.py new work_state.md` writes a blank one (from `templates/work_state.md`) into the working folder, not among the things that will be handed over. One page for each piece of work, named `work_state.md` or `work_state_<what>.md`: by that name the start hook finds it (`scripts/state_hook.py`, where it is installed) and names it to the next session, which may not know that there is one. The first heading is what that session sees, so let it say which work this is. Your own layout and language are fine too; the script then cannot check the parts, and everything else works. It holds:

- the request in their words, its use, and what would make them send it back,
- what holds for every part: the wishes and refusals they gave along the way, each with its reason. Said about one table, it often holds for all of them. What they mention for later work ("the talk should open with a family, but leave that for now") goes here on the day it is said, even if today's job is small, because nobody will miss it until the talk has been written without it,
- the parts, each with inputs, condition and evidence,
- what waits, what you decided for them, what was set aside.

**Write before, not after.** At the start, before anything slow; set a part to `doing` before you begin it; note a wish or a decision when it is made. The break comes in the middle, and the mark `doing` is what tells the next reader that the file lying there may be half a file. When two sessions work side by side, it also says who has the part (`doing, the evening session`).

**Write how to see it, not what you saw.** "Letters still missing: plots over 20 in `water.csv` without a file in `letters/`" stays true. "Five letters to go" is wrong by tomorrow. Rewrite the line that has changed and do not add a new one below it. A page that grows like a diary is not read.

Write long results under another name and rename them when complete, or end them with a closing line. Then a half result cannot pass for a whole one.

Let the script mark a part as finished, because it records what the part was made from:

```
python3 <skill folder>/scripts/work_state.py done work_state.md 3 --checked "36 rows, sum equals the main meter"
python3 <skill folder>/scripts/work_state.py check work_state.md
```

`done` refuses when the evidence is missing or something below it does not hold. `check` says what reading the page cannot: which finished parts no longer hold because an input changed, what rests on them, which have not been held against a wish added later, what is ready now and what is blocked by what. It compares files. Whether the content is right is still yours to look at. When the parts are made by commands that will run many times, a build tool the project has (make, Snakemake, DVC) keeps that side better; the page then holds the request, the wishes and what waits.

## Get past an obstacle

Say what you need without naming the tool: "the text of these fourteen pages", not "the PDF library fails". The other routes come into view with that sentence.

First ask whether the missing thing can simply be got: installed, downloaded, found in another copy, asked of the file's own history. People have replaced a whole figure by a different one for want of a file that was a minute's download away.

Then look at the failure once, properly. The message, the smallest case that fails, whether it ever worked, what is different now. Is it the tool, the input, a permission, or your own understanding? The ways out differ, and `references/obstacles.md` goes through them kind by kind.

Try a new route on one item before you trust it with all, and compare it with the old one where both work.

**Leave a route** when further attempts no longer teach you anything, when the repair needs a repair, when it asks for more data or knowledge than the question deserves, or when what is left costs more than starting the next one. What has been spent does not count. It helps to decide beforehand how much you will give it.

**A detour costs more than it gives** when it changes what the result means (a stand-in for the quantity they asked about, a smaller sample), when somebody has to repeat it by hand every time, or when it could later be taken for the real thing. Then say so and let them choose, or wait for the real one.

A lock that somebody set on purpose is a decision and not an obstacle. It goes to that person.

## Park what cannot be had

"Blocked" is earned by naming the routes you tried. A parked item needs four things to be picked up by someone who was not there: what is missing, who has it and how one would notice that it has come, what is ready and where, and the first step when it comes. Prepare it as far as all possible answers share, and make the open choice one they can settle in a word. When you hand them a list of things only they can get, name those the result depends on and leave out what would merely be nice. Then go on with everything that does not rest on it. At each natural stop, look whether it has come.

## Decide when nobody can be asked

A question asked at night costs the night. Two things sort the choices: what it costs if it is wrong, and whether it can be undone.

- Cheap to be wrong: decide, and note it in a line.
- Dear, but it can be undone: decide, keep the choice in one place so that undoing it is one change, and write what would change. When both versions are cheap, make both. Two results are easier to choose between than two descriptions.
- Hard to undo, seen by others, in their name, or about what the work is: prepare it and leave it.

The note has the choice, the reason, what is different if it is wrong, and where to undo it. Results made on your own choice are proposals until they have looked. Leave to go ahead was not agreement with what came out. The caution can be overdone, too. Once the way is agreed and the old state is saved, another trial copy protects nothing and costs them a second look, so do it in place. Things that others will see for the first time, or are reading while you change them, are different. An idea that comes at midnight goes into the note and not onto the list.

**When to come back to them.** With a small real result while the direction is not confirmed; when a result changes the plan; when nothing that is left is yours. And, unless they left you a free hand, before a step that is long, dear or seen by others and that they know only as a proposal: a plan they asked to read is not yet an order to run it. The end of a part is none of these, and neither is a step that can be done with what is already there.

## Side roads, and points that stay open

You are on a side road when the sentence "I am doing this because" no longer ends in the request. Other signs: a check has grown versions; a question asked to explain something now stands in the headings as a goal; you are back at the option you began with; the list of open points grows faster than it closes; the next steps follow from the results you happen to have.

Ask whether it could reverse the answer, or whether a part cannot meet its condition without it. If so it is the main road: say that, and how long it will take. Otherwise set it aside in one line (what it is, what it might affect, what would make it worth picking up) and go back. A fault you find in somebody else's finished work is reported and not quietly repaired.

A point that keeps coming back while nothing new is said about it is one of four things: a real block, which gets a name and an owner; a choice between defensible options, so choose, with what would reopen it; a limit that would not change the answer, so write it down as one; or work for later. Hand over the sorting and not the list.

For another round of checking, ask what it could find that would change what you do next. If nothing, there is enough to go on. A settled choice stays settled as long as nothing new speaks against it, since bringing it back costs them the same reading twice. It is not a wall either. When its reason has gone, when a new result contradicts it, or when they ask whether it was right, look at it afresh. "It was decided" is no answer.

## After a break, or when something has changed

A summary or an old note reads like memory. It keeps the latest steps and loses the first request, the refusals, the reasons and the state of half-made parts. So, before the next action:

1. Find the page of this work (the start hook names the pages in the folder; otherwise look for `work_state*.md`) and read it. `python3 <skill folder>/scripts/work_state.py resume work_state.md` prints the request, the wishes and what holds against the files now. Without a state file, collect the same from the first request, the files and their dates, and write one.
2. For each part in hand: is it still running, and is the result whole? Starting a second copy of something that still runs is the usual damage.
3. Does the step it broke off in serve the request? Breaks often come inside a side road.
4. Say in one line what you go on from.

When an input has changed, or a parked answer arrives, make again what rests on it and nothing else. Then look for what should no longer exist. Making things again adds and overwrites, it does not delete, so the letter to somebody who is no longer on the list is still lying there. A wish they add late applies to the finished parts as well. If they have to remind you of one, write it on the page then.

## Finish, and say where it stands

Open each result the way they will open it, and hold it against its condition. Things that ran without an error and are still wrong usually show themselves: an empty panel, a round number of rows, a total larger than its whole, a file older than what it was made from. For "there is none", ask what must exist if the world is as you know it, look there, and say where you looked.

Put the results where they will look. If the one page they open has not changed, for them nothing has happened, however much lies in side folders.

For somebody with little time, roughly in this order: whether they can use it; what you told them that has turned out wrong, the old sentence beside the new one, because a correction in the middle of a long answer is missed and the old sentence goes on being quoted; what is new, and which of the things they heard last time still stand (they will not work that out, and should not have to); what needs them, as a few numbered questions with your lean, so that each can be settled in a word; what you decided for them; what is running or half done and when it is back; what was set aside. A finding tells them something ("reminders help where attendance was low"), an activity does not ("five of six files done"). Use their words and not the labels that grew during the work.

Asked "where does it stand?", take it from the files and logs now, and match the size of the question: "is it finished?" wants yes or no and a time.

`references/examples.md` has worked cases: a night alone, a list that was all ticked and sent back, a page that was picked up after a crash, a side road, and two answers to "where are we?".
