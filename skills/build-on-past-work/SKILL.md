---
name: build-on-past-work
description: Make good use of work that already exists, your own or someone else's. Use this when taking over or resuming a project, code, model, dataset or unfinished session, when asked what something is for, how far it got, whether it is in use or what a colleague's change does, when writing a handover, before starting something in a project with a history, when someone says "didn't we do this already?" or asks what is known, settled or left to do, and when an old note, run or decision is about to be relied on. Not for papers by others, testing whether a model is right, or tidying project documents.
---

# Build on past work

A project that has run for a while knows more than anyone in it remembers, and a thing you take over knows more than its files say. Making use of that fails in two directions, sometimes within the hour. One is doing again what was done, or offering as new what was turned down last week. The other is letting the old names, designs and half-finished steps choose for you, so that every answer comes out as a small change to what exists.

Two situations call for this. You have a question, and somebody may have worked on it before. Or you have been handed the thing itself and have to go on with it. The first part below is about the question, the second about the thing, and the rest serves both.

What follows is what usually helps, with the reason. Where the project keeps its records, in what order they are read and who may change them is set by its own rules, and those take precedence. A small question, such as whether anything still calls a function, gets a look and a three-line answer. `references/examples.md` has worked cases.

# You have a question

## When to look back

It pays before effort is spent. Three moments are easy to miss, because nothing in them feels like searching:

- You are about to start something that takes more than a little while.
- You are about to write that something is new, unknown, missing or has never been tried.
- You are about to hand over a list: proposals, open questions, next steps. Take the items one by one and ask whether each was done, answered or turned down, also earlier in this conversation. People who know very well where the records are still forget to hold their own list against them.

## Look for what someone wanted to understand

Old work carries the name it had on the day it was made, and your question carries today's. They meet when you ask who once wanted to know the same relation, about the same quantity, for the same purpose. So search with several names for the thing, including the ones used before the method or the project was renamed, and in every language the team writes in. If there is an index, a list of decisions or a summary that is kept up to date, start there, and not from the title of your task. A task called "history of the budget" makes you look among the minutes, although the number you need is in a technical note.

Then check that what you found did the same job. Work on the same subject may have answered another question.

## When nothing turns up

An empty result tells you about the search first. Doubt it when someone who was there remembers otherwise, when the busiest months show nothing, or when you looked in one place with one word. A note that says "source not found" or "nobody has looked at this" records such a search too, on one day, by someone with their own blind spots. Read later, it sounds like a fact about the world.

Try another name, another place, the people and dates around the event. How long to go on depends on what it would cost to be wrong. Then say where you looked and what you could not see, and carry on. Memory errs as well, including the memory of the person who is sure that it exists.

# You have taken something over

A repository, a model, somebody's analysis, a session that broke off, your own work from last year. Reading it file by file gives you an inventory. What people need from you is shorter: what it is for, how far it is, what to leave alone, and what to do first.

## What was it for?

Take the purpose from the person who asked for the work: the first request, the minutes, the messages at the time. Do not take it from the step that was left unfinished, because that step is often a side branch. A session that broke off while renaming columns had been asked whether sales fell, and the columns were its own idea. If nobody wrote the purpose down, the order of events may show it, such as what was split off, when, and after which meeting. Then say that you are inferring it. And check that a later request has not replaced the first.

## How far is it?

"It is there" covers very different things. The file exists; the code is written; something calls it; it ran once on a trial; it ran for real; somebody uses the result. Say which of these it is and what you saw that tells you. The last one matters most and is asked least, since a strange part that no result rests on is no worry. A result older than the last change to the code belongs to the old code, and nothing will warn you. In a description, what it calls "current" goes stale first, while what it says about the structure may still hold. Two things with nearly one name, such as a model and the set of results it once gave, are easily taken for one. "All 40 letters sent" in a log is a claim, and the outbox may show 31.

## What is missing, and does it matter?

A thing you cannot find may be kept somewhere else, forgotten, held back on purpose, or not made yet. Each calls for something different, so write "I do not see it here", look once more, and ask its owner without sounding as if you had caught them. Collect such questions and ask once.

Then weigh each gap against the purpose. A simplification may have been chosen to keep the question clean, and filling it in can change the question. A list of ten faults of equal weight leaves the work to the reader. What stops the work comes first, and an error that makes a result wrong is always said, purpose or not.

Now and then something is about to go wrong for somebody while you are still reading: a price list that goes out tonight with last year's prices, or a filter that drops some customers and tells nobody. That goes ahead of everything else, and to the person who can still stop it.

## Why is it like this?

Anything odd is a choice, a trial somebody forgot, or a mistake. Look for the trace of the moment it was decided. If there is none, leave it open and ask, and do not write a reason that sounds good. Such a reason will be read next year as the original one. An old mistake is no topic of research either.

For a colleague's change, ask also what had been planned, what the change drops, and what it gains. Compare the message with what was really changed. A departure from the plan is a fact, not yet a fault.

## Before you touch it

Some things look like reading and are not: switching the branch in a folder where someone is working, running a script that writes over yesterday's output, starting a job on somebody's machine. Find out who reads the output and when. A trial on a copy, with made-up inputs where the real ones are missing, often shows in a minute what an hour of reading does not. Proposals are free. Changes wait for whoever owns it.

## Show that you have it

Say it back in two or three sentences that could be wrong, for instance "the monthly report still uses last year's price list, and only the shop in the north reads it", and predict what will happen if something is changed. That lets the other person correct you, which a long summary does not. When they say it back to you, look for the error in it instead of agreeing. End with the two or three questions that only a person can answer.

**Handing it on** is the same in reverse: what we are trying to find out, what is done, what is left, and what should not be trusted yet. The last is usually forgotten, because one writes about what went well. Point to what is already written down instead of copying it, and put the date on it, because every line begins to age when you send it. Leave out what mattered only today. If you want the next person to judge for themselves, say that you have a view and keep it back.

# In both cases

## Weigh what you find

An old note is somebody's statement. Ask who wrote it, from what they had in front of them, and about which version of the work.

- The newer one is often right, and not always. A correction may sit in the older file, where someone had opened the source.
- Decided, tried and proposed are three different things, and look alike once they stand in a summary. Look for the moment itself: who said it, how firmly, about what. A suggestion made by an assistant can become "we decided" after two rounds of copying.
- Approved means that someone may go ahead. It does not mean that it was checked.
- Two statements that clash may both have been right in their place. Line up the dates and what each was about before you call it a contradiction.
- Five documents that repeat one sentence are one source.

Checking everything again throws away the benefit of having notes. Open the original for the part your conclusion will stand on, and rely on a good note for the rest, saying that you did.

## Take it apart

A piece of old work is several things, and they are not right or wrong together. The data can be sound where the method was poor. An observation can outlive the explanation it was given. A method may be good and have been asked the wrong question. So say which part you are taking and which you leave, instead of adopting or rejecting the whole.

That something exists tells you that using it would be quick. Whether it answers today's question has to be shown from the question. Work out first what the question needs, then see which old pieces meet it. In the other order, the old pieces write the question. Between two ways that are equally sound, taking the one that already exists is a good reason, if you say so.

Old work deserves neither defence nor contempt. If an attempt failed, find out what failed: the idea, the way it was carried out, or the conditions of that time. A failed run is a poor reason to forbid a direction for ever. An idea that was turned down may come back when you can say what has changed, or which reason did not hold. Bringing it back without that is asking people to refuse it twice.

## Bound by a decision, or asked for an opinion

People complain that an assistant clings to old decisions, and also that it keeps reopening them. Both can be fair, because there are two kinds of work.

**While you carry something out,** what was decided stands. Do not list it again as an open point, and do not offer the run that would settle it. If it limits how a result can be read, say that beside the result. If you find a real fault in it, say so once, with the reason, and separately from the task.

**When you are asked what would be right,** or what you would do without the past choices, the decision is one view with reasons. Put it aside in earnest: build the answer from the problem, and only then compare. An answer that carries a column "difference from the present set-up" from its first line has not put it aside. If you arrive at the old choice again, say what led you there apart from its being there.

If you cannot tell which of the two is wanted, look at the words. "Continue", "apply", "finish" ask for the first; "what do you think", "is this right", "if you were free to choose" for the second.

## Let it change the work

Looking back has worked when what you do next is different: shorter, better aimed, or dropped. A list of files consulted shows nothing of the kind. Say in a sentence what the past gave you: "this was measured in May, so I start from step three". When it changes nothing, say that you looked, and go on.

Give the past its due in the wording. What the team found in spring is not your discovery today, though you may see something new in it. If a note misled you, repair it where it stands when that is yours to do, or tell its owner, or it will mislead the next reader.

And stop in time. Recovering what was known serves the work. When reading old files has turned into the work, go back to the question.

## Before you rely on it

- For each thing you propose: was it done, answered or turned down before?
- Did you look for the question, or for a file name?
- What have you taken from the old work, and what have you deliberately left?
- Is anything in your answer there only because it was there before?
- Are you treating as open something that was settled, or as settled something you were asked to judge?

These questions are for you. In the reply, give the answer first, then what it stands on from earlier work and how far you checked that.
