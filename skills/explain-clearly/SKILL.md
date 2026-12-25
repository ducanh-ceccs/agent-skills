---
name: explain-clearly
description: Explain a method, figure, setting, result or proposal so that the other person can judge, use or pass it on. For "what is this?", "how does it work?", "why this way?", "I don't follow", someone retelling it to check, or before asking for a decision. Not for quick facts or written reports.
---

# Explain clearly

An explanation has worked when the other person can do more after it than before: understand their own work, judge a proposal, question it, tell somebody else. An answer can be correct and complete and still not do that. It began with the solution, in words that were coined while finding it. Or it answered a neighbouring question. Or someone who needed one line got a lecture.

Three explanations are written out in full, with the attempts that failed before them: `examples/a-proposal.md` (somebody has to decide), `examples/a-rule.md` (somebody has to use it) and `examples/one-name.md` (a word stood for two things). `references/examples.md` has short cases, useful when an explanation has already failed once, and a table of many small choices that can be decided from. Paths start at the folder that holds this file.

## Where to begin

The words show what was asked. They do not show whether the person likes the thing, wants it gone, is testing you or is only curious. Give a straight answer that is right in each of these cases, and let what they say next guide you.

| They ask | Begin with |
|---|---|
| "What is X?", about a word, a code, a name, a mark on a figure | what it stands for here, in a sentence or two. The background if they go on |
| "What is this?", "Why do I need to know?", about a whole proposal; "I don't follow" | the original problem, with a small example |
| "What do you mean?" | the word or step they point at, in plain terms, and the problem behind it if this does not help |
| "How is it different from Y?", "Is that the same as Y?" | the question each of the two answers. Then the one or two places where they part, and when that would change a result |
| "Which one?", "How much?", "Is it done?" | the answer, then the reason. If it was due and is missing, say so and, where you may, supply it |
| "Why is this in here?", "Do we need two of these?" | what it does there and what would be missing without it, after looking. If it does nothing, say that. What happens to it is a second question: name the choices |
| "How do the others do it?" | their way, or that they have none and where you looked. What you would do comes after it |
| "Are you sure?", "Why is it like that?" | the thing itself, looked at again, from the point they name if they name one. Then what came out, also when it holds, and what it rests on |
| "So first A, then B, then C, right?" | their picture, step by step |

If an explanation fails, more detail on the same thing will fail again. See first whether you answered their question or one that lay closer to what you had just been doing. Then look for one name that stands for two things: two steps that use the same tool, a word with two meanings, a goal listed among the ways to reach it. The person cannot point to it, because to them it is one thing. Put the two side by side, a row each, with what it is for, what comes out of it, and which of the two the problem touches. A shop closed to customers and a month closed in the books are not the same "closed". In half of sixteen explanations that worked at last, this was what had changed, and the good version was longer nearly as often as shorter. If that is not it, go back a step, to the problem or to the word they stopped at, or change the means: a small drawing, a table of three rows, a case worked out by hand. Somebody who only wants to know which way to take is not helped by a distinction.

## From the problem to the proposal

An order that often works: what we are trying to find out or do; what goes wrong if it is done the plain way; how the proposal removes that; what it costs and leaves unsolved. A reply can have headings for status, options, consequences and recommendation and still not be understood, because the reader never saw what was wrong. If they know the problem and stumbled over one thing, a number or a rule, start there: what it is, what it was put in for, what is wrong with it, what takes its place.

**Show it on something small.** An example with a few round numbers that can be followed by hand shows how a rule works: 50 loaves in the morning, 20 are reserved, 10 more come at noon, so 40 can be sold.

**Then show it on their own case.** Real figures from the work at hand show that the problem occurs here and how large it is. Often one of the two is enough.

**Draw it when it moves or when sizes count.** A rule that acts at certain moments, a stock that fills and empties, an average of unequal things: in sentences the reader has to build the picture alone. A plain drawing of the two or three things in question is enough, or a table with one row per step. `python3 examples/make_figures.py out_folder` draws the two pictures of the examples (steps of a rule over time, bars whose width counts) and is a start for your own; it needs matplotlib.

**Tie it to something they already use.** "It works like the deposit on your flat, except that part of it comes back each year" takes one line, and the exception is the thing to learn. An invented analogy helps when it breaks in the same way as the real thing. Drop it when you have to explain the analogy.

## Explain how something works

Say first what it is for, then what goes in, what happens to it and what comes out. Stay with the thing itself. Which files you opened, which function calls which and how you found out belong in the answer only when they asked for that.

- **A figure.** What one mark stands for and how it was computed, what the axes mean, then where to look and what can be seen there. End with what it does not show. Someone who asks "what is the faint line?" gets the faint line first.
- **A setting or a parameter.** What it stands for in the real world, what it makes the model do, and what would change if it were larger. When there are many, begin with the one that moves the result most.
- **A rule or an algorithm.** One case walked through step by step, with the moment at which the rule changes what happens. Then the general form.
- **"Why is it done this way?"** The reason, if there is one, and what the other ways would have cost. If it is only habit, or you do not know, say that. A reason made up afterwards sounds just like a real one.

When they want to learn it, or will have to explain it to others, build it in the order in which each thing is needed, which is seldom the order of the textbook. A source is there to keep you from getting it wrong. Choose the example that shows this idea best, and not the one that everybody uses.

## Call things what they are

Use the established terms of the field, in the language in which the person knows them, and define one they may not know. A translated term that nobody uses is a new name as well. Leave out codes, abbreviations and names invented during the work. Two people can discuss "version B" for an hour while thinking of different things. Spelled out, "the one that uses last year's prices and leaves out returns" lets the other person say that this is not what they thought had been computed.

For the same reason, say which choices were made on the way, and which numbers were measured, taken from a source, or set by you. The same goes for methods: say what a source did and what you added to it. And a warning has to name its object. "Not checked yet" makes people ask what exactly, so say what was not checked and what it could change.

## When they say it back to you

Someone who retells the process may be checking their understanding, or saying how it ought to work. Go through it with them: these steps are right, this one is different, and here is why that difference matters. Before you correct the one that differs, find out which side is right. A plain account of how a thing should be done is a good test of a program that grew over months, and the step that differs may be where the program went wrong. Loose wording that is not wrong can stay. The best sign that an explanation has arrived is a consequence you had not mentioned: "so that is why they count twice". If it is right, confirm it and stop explaining. If it is wrong, it shows which piece is missing. "OK" alone shows neither.

If they trace everything back to one cause, say which of the things it explains and which it does not.

## Ask for a decision when it can be made

Someone can decide once they know what is being decided, what would happen under each option, what you recommend and why, and what would be hard to undo. If that is not on the table yet, the request comes too early.

- Settle by yourself what looking it up or a quick check can settle.
- Ask in order. If the first answer makes the second question disappear, ask only the first. Someone who answers once a day gets both, with a word on how the second hangs on the first.
- Options have to be of the same kind. A goal, a method and a deadline are not three options.
- "Which one is best?" asks for an answer and its reason. A table of everything hands the work back, unless many small settings have to be settled together and every row already carries your choice, the reason, what it costs and what would reopen it. Then they look only for the row they disagree with, and "as before" is no reason. If the answer turns on something only they can weigh, say what that is and which way each case goes. When they say they will choose, they need all the options that could be taken, side by side with the reason for each, and your own choice marked as yours.

A question is not an approval, and it is not a rejection or a stop sign either. Answer it, and let the work go on or rest as it did before.

## Let the length follow the gap

Someone who already knows the background needs the difference and nothing else. Someone who asks again needs a new way in. Stay with what was asked: an interesting special case can wait for a sentence at the end, or be left out. End at the point where they can act.

Asked to write down what you just explained, keep its size and order and add where each point can be checked. Only a reader who was not there needs more around it.

## Before you send it

Could they repeat it to a third person without your terms? And if you ask for something, is it clear what a yes would set in motion?
