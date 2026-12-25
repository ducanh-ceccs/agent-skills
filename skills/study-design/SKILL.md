---
name: study-design
description: Decide how to answer a research question, that is what to compare with what, which method, measure, baseline, assumptions, values and runs, and how much detail is enough. Use this when planning an analysis, simulation or model change, when choosing between methods or settings, when asking which value to use for a parameter, whether a number from another country or paper can be borrowed, or whether a table of parameters is sound, when asking whether more runs are needed or whether a comparison can support the claim, when data are missing, or when a method question keeps coming back. Not for assigning or counting subjects, statistical tests, or choosing the question itself.
---

# Study design

A design is good when you can say, for each choice, what the question needs it for. It goes wrong in two directions. One is too much: more runs, more detail, more criteria and more procedure than the question can use. The other is too little: taking what the code already does, what is easy to get or a value from somewhere else, and losing on the way the one property the question depends on.

What follows is what usually helps, with the reason. Small and reversible choices need little of it. Rules in the user's own environment about approval, computing and required reviews take precedence. `references/examples.md` has worked cases, for when you want to see one carried through.

## From the question to what a method must do

Say what you want to know, what you expect and why, and what would follow from the answer. The expectation can come from earlier work or from a first look at the data. It is there to be tested, and where possible on something other than what gave it to you. When you describe or explore there may be no expectation, and none has to be invented. Say then what you will look at, how widely, and what would make the answer useful.

Then write down what the question requires of any method, before you look at methods: which behaviour has to be present, which differences have to survive. Hold every candidate to that list, including the one already in use. Picking the tool first and trimming the requirements to fit it hides what was lost. The list may still change when you learn what a requirement costs or how little it matters. Change it openly, and not to save a tool.

The same operation used for another purpose is another method. If nothing fits, you have learned something about the methods; the question may still be good.

A study with several questions or steps gains from a map on one page: each question with the method that answers it, under the name the field uses, who used it for that purpose, and what is different here. `templates/method-map.md` is such a table. It shows at a glance a question with no method, a method that answers no question, and a step that is known in the field under a name you had not connected it with.

## What has already been done about it

Before you design something new, look at what this project has tried, answered or turned down. Search for what that work wanted to find out, because an old file seldom carries the name you would give the problem today. Then take it apart: data, a method, an explanation and a framing do not stand or fall together, and an old run can still supply data after its explanation has been given up. Something turned down was turned down for a reason and under certain conditions, so bring it back when you can say what has changed. A small question needs a glance and not a survey.

## Simple enough

When a design feels tangled, name the one thing you are worried about and look for the simplest approach that deals with it.

| A simple version will do when | It needs more when |
|---|---|
| a rough estimate of its error is small beside the difference you are looking for | the error runs one way and falls on the very thing you measure |
| the part is not what the question is about | the simple version behaves as the real thing never would, in the place you are looking |
| the detail would need data nobody has, and guesses across its plausible range hardly move the answer | the property left out is the one being asked about |

That a more realistic version exists is no reason to switch to it, and "good enough" is none until you have said for what.

## Reasons that only sound like reasons

It is already coded. We used it last time. It was approved. The lead mentioned it. These say how you got here and leave open whether it is right. Their opposites, "we do not do that" or "it was not planned", are no reason for rejecting something either.

A precedent is different. It is evidence when its purpose and conditions are close to yours. You do not need one in order to propose something. Look at how others met the same need, and say where your case differs. The mistake that is hard to notice is to start from what is running and then collect papers that support it. A useful order for presenting a choice is: what is required, what the options are, which one and why, and only at the end what already exists. Cost is a real reason of its own kind. Between two sound options take the cheaper one, and say that this was why. For a supporting step outside your own field, a published procedure taken whole spares you from arguing for a design of your own. It does not spare you from checking that it was meant for this use, that its assumptions hold for your data, and that your implementation reproduces a case with a known answer.

## Try to break the comparison on paper

Most designs that fail could have been seen to fail before anything ran. Ask the questions that threaten this one:

- **Put something else in its place.** If the same procedure would give the same result for any similar thing, it shows nothing particular about this one.
- **Where would the rival explanation give the same result?** Runs in that place teach nothing, however clean they are. Look for the case, the quantity or the period in which the two part.
- **What else moves?** If it moves because of what you changed, as when a model is solved again around a new tax, it is part of the effect, and only the route is unclear. Holding it still would remove part of what you want to measure. If it moves for another reason, the difference has several sources.
- **Can the thing you vary come into play?** If a limit is never reached, "no difference" says nothing about the limit.
- **How far does the result move when nothing is changed?** A simulation has its draws. An optimiser stops within a tolerance and may hold several plans that are equally good. A difference no larger than that may come from there, so find out its size before you plan to read small ones.
- **Does a step take out, or put in, what you want to measure?** Grading each class on its own curve and then asking which class is better is an example.
- **Do the criteria pick the winner in advance?** Scoring methods by how close they come to one method's own output is an example.

A comparison that cannot isolate a cause may still be worth having as a description. Say so and word it that way. It does not oblige you to add runs until every factor is separated.

Two small tables made before any result answer most of what a lead or a reviewer will ask about a comparison. One has a row per case, with what it changes and what it keeps. The other has a row per measure, with how it is computed and over which cases. They show a case that changes two things at once, and a measure you could not yet explain. `templates/design-note.md` has both, and they later stand in front of the results they belong to.

## The baseline is part of the design

Bringing cases to the same cost, size or level of risk makes them comparable and also changes them. Say what the adjustment preserves and what it distorts, and choose by the question. Some questions need no adjustment.

Two quantities set against each other need the same unit, and units can hide. A saving measured in "hours of a trained nurse" and one measured in "hours of a volunteer" are both hours.

If a baseline could not exist, such as a system with an essential part removed, say so. It can still show what the part contributes to the calculation. It does not show what the world would be like without it.

Check also whether the baseline already contains the effect you want to see, because then "hardly any difference" is what you will find.

Settle the choices that come early in the chain first, because everything after them has to be redone if they change. When you take over a number from another design, ask where it came from and why they chose it.

## What to measure

Two questions, and both need an answer. Does the measure capture the thing you will talk about? And once you have it, what will you understand? An average hides where something happens, so take it over the places, hours or cases the question is about. The mean rent of a whole country says little about what students pay. Two averages multiplied give the average of the product only when the two quantities are uncorrelated over the cases averaged, and both averages are taken over the same cases with the same weights. If breakdowns come in the busy season, more is lost than average breakdowns times average traffic, and if they come at night, less.

A total can tell more about the baseline than about the thing added to it, though it may be the right measure for judging the whole. A measure of your own is fine when you can argue for it. An option that fails at its task can come out best when the measure does not charge for failing, so say beforehand, and for a reason outside the results, what counts as doing the task.

## Values, and data you do not have

- A source that supports the form of an equation does not support the number in it. Prices, laws, behaviour and local conditions should belong to the system you study.
- A limit or a threshold brings its definition with it, so ask what it stands for and whether your quantity is computed the way its source computes it.
- Before looking for a value, ask whether the parameter is needed. Before replacing one, ask why it was what it was.
- Spend care where it counts. A value that only keeps a model acting in a sensible order needs a sensible range. A value that goes straight into the conclusion needs a source.
- Missing inputs are normal, and a simple assumption, stated, will usually do when the conclusion does not rest on it. When people, samples or periods are missing, ask first why, since those that are missing often differ from those that are there. The worst damage comes from gaps that fill themselves, such as a blank read as zero. When values are borrowed, say which conclusions rest on them.
- Half of one published procedure joined to half of another is a new method, whatever name it carries. The same holds for sets of values.
- Say which values, steps and thresholds you set yourself. Nobody can question what they do not know about.

When the task itself is to find a value, to borrow one or to check a table of them, `references/choosing-a-value.md` goes further.

## What to run

For each likely outcome, ask what you would write. If no outcome would add anything, not even a size, a limit or a confirmation that someone needs, leave the run out. The same holds when an argument or an output you already have settles it, which an argument cannot do while two explanations both fit. And saving effort is not the aim: when the question needs a run, propose it, and when every proposal only re-checks something, ask which run could show something new. Building a shared baseline or repeating work after a repair needs no finding. Checks on assumptions serve the claim, and unless the method is your question they should not grow into the study. When a side branch keeps producing next steps, ask what you could say if you stopped now, and whether the next step could change that.

Start with one complete case from beginning to end, look at it, and then decide in which direction to extend. A trial tells you whether to go on. It is not the answer, and when it has shown what it can, another of the same kind only puts off the real run. Among runs that are all needed, begin with the one that could overturn the conclusion or that is most likely to go wrong, and arrange the rest so that stopping halfway still leaves something usable.

Before a long run, list the analyses you will want and what has to be saved for them. Let a program record what a program can, such as the inputs, the version of the code and the time. Write down what nobody could work out later from the files: what was set or changed by hand, why this version, which earlier result it replaces and what it may not be used for. More random draws make the noise smaller; they add no new years, sites or model structures. Decide what will count as enough.

## Choose on grounds that do not depend on the answer

Pick a representation, a measure or an adjustment for a reason you could have given before seeing the result. While you explore you may change course freely, as long as you say so. Afterwards ask whether the conclusion stands under other choices a reasonable person could have made. If it does, the conclusion does not hang on that choice. That says nothing yet about whether the choice was a good one, which needs grounds of its own, and it is worth saying how much the size moves. When the analysis is meant to answer a question of the study, `templates/design-note.md` is a short note to fill and commit before the first code, so that what was fixed beforehand can be shown later. A gap between two models is something to explain, and tuning one until the gap closes explains nothing by itself.

## Settle it

Before you recommend something, check that it can be done with the data and time at hand, and think through what could go wrong once it is chosen. Then give one answer to someone who asks which one to use, with the reason. When much hangs on the choice, or when it has come back before, add what you passed over, the assumption it leans on most, and what would reopen it. A choice recorded without its reason comes back every month.

If they have already chosen and you see a problem, say so once with the reason, and then carry out the choice.

Do not add standards nobody asked for. A strict rule made to cure one fault often brings on the opposite one, and when it makes the choice worse, say so.

## Before you propose it

- Can you name what the question needs each main choice for?
- Which one or two ways of breaking the comparison did you try, and what came out?
- What will this design not be able to say?
- Which values and steps are your own?
- Is anything there only because it exists, or missing only because it would take work?
- Was any of it done, answered or turned down before, also earlier in this conversation?
- What is the smallest first step that would teach something?

These questions are for you. In the reply, give the design in a few sentences first: what is compared with what, on which cases, measured how, and what each outcome would mean. Then the doubts that matter. What is sound, what is affordable and what is permitted are three questions, so do not present a proposal as if it could start.
