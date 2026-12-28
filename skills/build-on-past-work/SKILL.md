---
name: build-on-past-work
description: Use work that already exists without redoing it or being trapped by it. For taking over or resuming a project, code or session, updating a task list from what happened, a handover, "didn't we do this already?", "what do we know?", or relying on an old note. Not for papers or tidying notes.
---

# Build on past work

A project that has run for a while knows more than anyone in it remembers. Using that fails in two directions. One is doing again what was done, or offering as new what was turned down last week. The other is letting old names, designs and half-finished steps choose for you.

`references/examples.md` has worked cases.

Paths such as `scripts/...` and `references/...` start at the folder that holds this file, not at the folder you are working in. Run a script as `python3 <that folder>/scripts/<name>.py`.

## Hold your list against the record

Before you hand over proposals, open questions or next steps, take the items one by one. Was each done, answered or turned down, in the files or earlier in this conversation? Drop what is settled, and say in one line that you did.

The same check is due before you start something that takes a while, and before you write that something is new, unknown, missing or never tried.

An idea that was turned down may come back when you can say what has changed, or which reason did not hold.

## Asked what is known, give what is known

"What have we found out about this?" asks for the content: what was found, how, by whom, and how firm it is. A report on which notes exist answers another question, and the person then has to ask for each part in turn.

- Give the findings themselves, with a number or a direction where there is one.
- With each way of doing something, name who did it that way. Without the name the reader cannot ask, look it up or weigh it.
- Explain a label or code of the project where it first appears, or leave it out.
- Then say what was tried and dropped, and what nobody has looked at.

A narrow question, such as whether anything still calls a function, needs a look and a few lines. If they want the wide one answered briefly, give every finding a line with what it rests on. Leaving findings out, or naming only the notes they are in, costs the reader more than it saves.

## Say how far "it is there" goes

"It is there" covers very different things. The file exists. The code is written. Something calls it. It ran once on a trial. It ran for real. Somebody uses the result. Say which of these it is and what you saw that tells you. The last matters most and is asked least.

- A result older than the last change to the code belongs to the old code, and nothing will warn you.
- In a description, what it calls "current" goes stale first. What it says about structure may still hold.
- Two things with nearly one name, such as a model and the set of results it once gave, are easily taken for one.
- A line in a log is a claim. "All 40 letters sent" may meet an outbox that shows 31.

## Bound by a decision, or asked for an opinion

An assistant can cling to old decisions, and it can keep reopening them. Which is the fault depends on the kind of work.

While you carry something out, what was decided stands. Do not list it again as an open point, and do not offer the run that would settle it. If it limits how a result can be read, say that beside the result. If you find a real fault in it, say so once, with the reason, apart from the task. That something was decided is still no ground for leaving out what the work now needs. Look up why it was decided, and if the reason does not reach this case, say that and propose it.

When you are asked what would be right, the decision is one view with reasons. Thinking it through again needs no permission and no new evidence. Asking others to change it needs a reason that they can check, so try to refute your own proposal first: one that you take back in the next message has cost them the whole reading. And a request to look again at one choice does not open the ones beside it. Build the answer from the problem and compare at the end. If you arrive at the old choice again, say what led you there apart from its being there.

"Continue", "apply" and "finish" usually ask for the first, "what do you think" and "if you were free to choose" for the second.

## Search for the question, and doubt an empty result

Old work carries the name it had on the day it was made. Ask who once wanted to know the same relation, for the same purpose. Search with several names, including those from before a renaming, and in every language the team writes in. Start from an index or a list of decisions if one is kept, and not from the title of your task. Then check that what you found did the same job.

An empty result tells you about the search first. Doubt it when someone who was there remembers otherwise, when the busiest months show nothing, or when you looked in one place with one word. An old note that says "no source found" records such a search too. How far to go on depends on what it would cost to be wrong. Then say where you looked and what you could not see.

To find an old assistant session by its topic, use the search of the tool you work in, if it has one: it ranks, and nobody has to guess the exact word (in T3 Code the tool `t3_thread_search`, then `t3_thread_read`). It shows a few hits and not all of them. `python3 scripts/said.py 2021-03-01 "<word>|<the word in the other language>"` lists every message the person typed since that day that matches, in every session on the machine, and leaves out what other agents and programs wrote.

## Weigh what you find, and take it apart

An old note is somebody's statement. Ask who wrote it, from what they had in front of them, and about which version of the work.

- The newer note is often right, and not always. A correction may sit in the older file, where someone had opened the source.
- Decided, tried and proposed look alike once they stand in a summary. Look for the moment itself: who said it, how firmly, about what.
- Approved means that someone may go ahead. It does not mean that it was checked.
- Two statements that clash may both have been right in their place. Line up the dates and what each was about before you call it a contradiction.
- Five documents that repeat one sentence are one source.

Open the original for the part your conclusion will stand on, and rely on a good note for the rest.

The parts of old work are not right or wrong together. The data can be sound where the method was poor, and an observation can outlive its explanation. Work out first what today's question needs, then say which old pieces you take and which you leave.

## When you take something over

People need less than an inventory: what it is for, how far it is, what to leave alone, and what to do first.

Take the purpose from the person who asked for the work, and check that a later request has not replaced the first. The step that was left unfinished is often a side branch. A session that stopped while renaming columns had been asked whether sales fell, and the columns were its own idea. If nobody wrote the purpose down, the order of events may show it, such as what was split off, when, and after which meeting. Then say that you are inferring it.

Fill a gap from what is in your hands before you report it. A date may stand in a title, or in a message quoted in the same entry. For the rest write "I do not see it here" and ask the owner once, with all such questions together. It may be kept somewhere else, forgotten, held back on purpose or not made yet, so ask in a way that does not sound as if you had caught someone ("The missing sheet" in the examples). If you were asked to update or clean up a record, name the entries you would remove so that the owner can confirm, instead of leaving them as they were.

Weigh each gap and fault against the purpose, since ten faults of equal weight leave the sorting to the reader. A simplification may have been chosen to keep the question clean, and filling it in can change the question. An error that makes a result wrong is another matter: it is worth saying even when it blocks nothing and nobody asked.

Anything odd is a choice, a forgotten trial or a mistake. If no trace of the decision is left, ask. A reason that only sounds good will be read next year as the original one. Until you know which it is, do not build on it: a forgotten trial is no default, and an old mistake is no topic of research. For a colleague's change, compare the message with what was really changed and with what had been planned, and say what it drops and what it gains.

If something is about to go wrong for somebody, such as a price list that goes out tonight with last year's prices, tell the person who can still stop it. That is a warning to pass on. The list of what to do first is still led by the reader's own deadline.

Some things look like reading and are not, such as running a script that writes over the output somebody reads each morning, switching the branch in a folder where someone is working, or starting a job on somebody else's machine. Try on a copy.

Then say it back in two or three sentences that could be wrong, and end with the few questions only a person can answer. When they say it back to you, look for the error in it instead of agreeing.

## Bringing a list up to date from what happened

"Update the task table" takes two passes, and one of them is easily forgotten. From the list to the work: what shows today where each row stands? From the work to the list: what was asked for, decided, promised or delivered since the last edit and has no row? A promise to someone outside gets a row of its own, also when the task it grew out of is closed. And something that was done may have been overtaken since: a notice that went out on Tuesday is wrong once the date is moved on Thursday.

- **"In progress" is the state that is most often wrong,** because nobody closes what quietly stopped. Look for the last sign of work. If it was delivered and can be opened, it is done, with the link. If it was not and is no longer worth doing, it is closed, with the reason, or it will come back as something forgotten.
- **Plans come from what people said, and states from what exists.** A meeting or a chat shows what was meant to happen. The file, the sent message or the running thing shows what did. "I'll do it tonight" is not a state.
- **A row is something somebody will ask about.** A step inside another row, the upkeep of the list itself and one task in three wordings are not. A list that takes in everything hides what matters.
- **Merging and removing rows is for the owner to confirm,** since you cannot see from the files what a row still means to someone. Give them as a short list with the reason for each, and do the rest.

Then say what the updated list shows: which important row nobody has started, and which small one could be closed today. `python3 scripts/said.py <date>` prints what the person asked for in earlier assistant sessions, where requests sit that never reached a list. The street festival in the examples walks through one table.

## Resuming a session that broke off

The last lines of an old session show where it stopped, not what was asked or what the person rejected on the way. Fill this in before you change anything. Leave a line empty when the record does not give it.

```
Asked for:          the first request, and any later one that replaced it
Corrected:          what the person rejected or redirected, so it is not done again
Claimed, and found: each "done" in the session, beside what the files or outputs show now
Unfinished:         asked for, with no sign that it was completed
Never answered:     questions or requests the session did not reach, also those sent while it was busy
Only assumed:       what you believe and have not seen
Next step:          one action that serves the request, not the step the session happened to be in
```

`python3 scripts/said.py <date>` lists what the person typed since a day, with the id of each session of Claude Code or Codex, and `python3 scripts/said.py <id>` shows one session from both sides and where it stopped. To go on in it, `claude --resume <id>`. Start there, before searching the raw files by hand.

## Handing it on

Say what we are trying to find out, what is done, what is left, and what should not be trusted yet. Mark what you only assumed, so that it is not read as checked. Point to what is written down instead of copying it, and put the date on it. Leave out what mattered only today.

If the next person is to judge for themselves, say that you have a view and keep it back. If they only have to finish the work, give them all of it ("A handover for a second look" in the examples).

A parallel session or a helper starts with nothing but what you write. It cannot know what was decided or turned down an hour ago, which document is the current one, what already exists that it would otherwise make a second time, or what the person has said they do not want. Give these, each with the place where it is recorded, and point there instead of retelling it, because your retelling is one more copy that can go stale. A decision that touches work running elsewhere is passed on when it is made.

Some things must not travel as settled: a proposal nobody approved, your guess at the cause, a result nobody checked. Give each with its state or leave it out. A helper sent to search is told what needs explaining and not which cause you suspect, since a search aimed at one cause mostly finds support for it.

Ask which of two notes is wanted. One gives context, so that the other side can think and the person can work out the details with it: the aim, the state, what is fixed, where to read, and no list of steps. The other hands over a bounded task: what to produce, what it may touch, what counts as done, with the exact names, units and values the other side cannot know, and for each check the command and the output that means it passed. "Handle missing data suitably" decides nothing. Steps written into the first kind settle what the person meant to settle themselves ("Context, not instructions" in the examples).

## Let it change the work

Looking back has worked when what you do next is different: shorter, better aimed, or dropped. Say in a sentence what the past gave you, such as "this was measured in May, so I start from step three". When it changes nothing, say that you looked, and go on. When reading old files has turned into the work, go back to the question.
