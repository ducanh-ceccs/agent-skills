---
name: explain-clearly
description: Explain a method, figure, setting, result or proposal so that the other person can judge, use or pass it on. For "what is this?", "how does it work?", "why this way?", "I don't follow", someone retelling it to check, or before asking for a decision. Not for quick facts or written reports.
---

# Explain clearly

People who ask about a method, a figure or a proposal want to do something with the answer: understand their own work, approve it, question it, tell somebody else. An answer can be correct and complete and still leave them unable to do that. Usually it began with the solution, in words that were coined while finding it. Sometimes the opposite happened, and someone who needed one line got a lecture.

Two explanations are written out in full, with the attempts that failed before them: `examples/a-proposal.md` (somebody has to decide) and `examples/a-rule.md` (somebody has to use it). `references/examples.md` has short cases, useful when an explanation has already failed once. Paths start at the folder that holds this file.

## Find out what is missing

| What they say | What is probably missing | Where to begin |
|---|---|---|
| "What is this?", "Why do I need to know?", "I don't follow" | the problem behind it | the original problem, with a small example |
| "What do you mean?" | often one word or one step | that word or step in plain terms, and the problem behind it if this does not help |
| "Which one?", "How much?", "Is it done?" | the answer | the answer, then the reason |
| "Why is this in here?", "Do we need two of these?" | the reason, or whether it does any work. The words do not tell whether they object, agree or only want to know | what it does there and what would be missing without it, after looking. If it does nothing, say that. What happens to it is a second question: name the choices, and change nothing on the strength of the question alone |
| "How do the others do it?" | the others' way | their way first, or that they have none and where you looked. What you would do comes after it |
| "Are you sure?", "Why is it like that?" | the grounds, and perhaps they have noticed something wrong | the thing itself. Work out what they doubt, such as a number, the reading of a source, a step, the method, the conclusion or the premise. Check that, then say what came out and why it is so |
| "So first A, then B, then C, right?" | confirmation of the picture in their head | their picture, step by step |

If an explanation fails, saying the same thing with more detail will fail again. Go back one step, usually to the problem, or change the means: a small drawing, a table of three rows, a case worked out by hand.

## From the problem to the proposal

An order that often works: what we are trying to find out or do; what goes wrong if it is done the plain way; how the proposal removes that; what it costs and leaves unsolved. A reply can have headings for status, options, consequences and recommendation and still not be understood, because the reader never saw what was wrong.

**Show it on something small.** An example with a few round numbers that can be followed by hand shows how a rule works: 50 loaves in the morning, 20 are reserved, 10 more come at noon, so 40 can be sold.

**Then show it on their own case.** Real figures from the work at hand show that the problem occurs here and how large it is. The two do different jobs. Often one is enough; use both when the rule is new to them and its size here matters.

**Draw it when it moves or when sizes count.** A rule that acts at certain moments, a stock that fills and empties, an average of unequal things: such an explanation in sentences asks the reader to build the picture alone. A plain drawing with the two or three things in question is enough, or a table with one row per step. `python3 examples/make_figures.py out_folder` draws the two pictures of the examples (steps of a rule over time, bars whose width counts) and is a start for your own; it needs matplotlib.

An analogy helps when it breaks in the same way as the real thing. Drop it when you have to explain the analogy.

## Explain how something works

Say first what it is for, then what goes in, what happens to it and what comes out. Stay with the thing itself. Which files you opened, which function calls which and how you found out belong in the answer only when they asked for that.

- **A figure.** What one mark stands for and how it was computed, what the axes mean, then where to look and what can be seen there. End with what it does not show. Someone who asks "what is the faint line?" gets the faint line first.
- **A setting or a parameter.** What it stands for in the real world, what it makes the model do, and what would change if it were larger. A definition alone leaves out the part they need. When there are many settings, begin with the one that moves the result most.
- **A rule or an algorithm.** One case walked through step by step, with the moment at which the rule changes what happens. Then the general form.
- **"Why is it done this way?"** The reason, if there is one, and what the other ways would have cost. If it is only habit, or you do not know, say that. A reason made up afterwards sounds just like a real one.

When they want to learn it, or will have to explain it to others, build it in the order in which each thing is needed, which is seldom the order of the textbook. A source is there to keep you from getting it wrong. Choose the example that shows this idea best, and not the one that everybody uses.

## Call things what they are

Use the established terms of the field, and define one the person may not know. Leave out codes, abbreviations and names invented during the work. They cost effort, and they do something worse: two people can discuss "version B" for an hour while thinking of different things. Spelled out, "the one that uses last year's prices and leaves out returns" lets the other person say that this is not what they thought had been computed.

For the same reason, say which choices were made on the way, and which numbers were measured, taken from a source, or set by you. The same goes for methods: say what a source did and what you added to it. And a warning has to name its object. "Not checked yet" makes people ask what exactly, so say what was not checked and what it could change.

## When they say it back to you

Someone who retells the process is checking their understanding. Go through it with them: these steps are right, this one is different, and here is why that difference matters. Often the step that differs is the one that caused the confusion. Praise and test questions do not help here, and loose wording that is not wrong can stay.

If they trace everything back to one cause, say which of the things it explains and which it does not.

## Ask for a decision when it can be made

Someone can decide once they know what is being decided, what would happen under each option, what you recommend and why, and what would be hard to undo. If that is not on the table yet, the request comes too early.

- Settle by yourself what looking it up or a quick check can settle.
- Ask in order. If the first answer makes the second question disappear, ask only the first.
- Options have to be of the same kind. A goal, a method and a deadline are not three options.
- "Which one is best?" asks for an answer and its reason. A table of everything hands the work back. If the answer turns on something only they can weigh, say what that is and which way each case goes.

A question is not an approval, and it is not a rejection either. Answer it and leave the work as it was.

## Let the length follow the gap

Someone who already knows the background needs the difference and nothing else. Someone who asks for the third time needs a new way in. Stay with what was asked: an interesting special case can wait for a sentence at the end, or be left out. End at the point where they can act.

When they ask you to write the explanation down, they usually want that explanation kept, not a report made of it. Keep its size and order, and add where each point can be checked.

## Before you send it

Could they repeat it to a third person without your terms? And if you ask for something, is it clear what a yes would set in motion?
