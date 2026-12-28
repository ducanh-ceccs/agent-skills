---
name: study-design
description: Decide how to answer a research question, that is what to compare, which method, measure, baseline, values and runs, how much detail. For planning a trial, analysis or simulation, "how do we test this?", "which value do I use?", "how many do we need?", a new metric. Not for testing data you have.
---

# Study design

A design is good when you can say, for each choice, what the question needs it for. It goes wrong in two directions. One is too much: more runs, more detail, more criteria and more procedure than the question can use. The other is too little: taking what the code already does, what is easy to get or a value from somewhere else, and losing on the way the one property the question depends on.

What follows is what usually helps, with the reason. Small and reversible choices need little of it. `references/examples.md` has worked cases, for when you want to see one carried through.

Paths such as `scripts/...`, `references/...` and `templates/...` start at the folder that holds this file, not at the folder you are working in. Run a script as `python3 <that folder>/scripts/<name>.py`.

## From the question to what a method must do

Say what you want to know, what you expect and why, and what would follow from the answer. "It should rise" is seldom wrong and tells little, so say also where and when it should show, roughly how large, and what would turn it round. What the thing consists of gives most of that: a part's share times its change is the size, and a limit is the most there can be. A second oven sells nothing on the days when the first is never full. Take each combination of changes by itself. The expectation is there to be tested, where possible on something other than what gave it to you, and where trying is quick, try. Somebody who wants to get to know the system gains more by saying theirs before hearing yours. When you describe or explore there may be none, and none has to be invented, least of all afterwards. Say then what you will look at, how widely, and what would make the answer useful.

Then write down what the question requires of any method, before you look at methods: which behaviour has to be present, which differences have to survive. Hold every candidate to that list, including the one already in use. Picking the tool first and trimming the requirements to fit it hides what was lost. The list may still change when you learn what a requirement costs or how little it matters. Change it openly, and not to save a tool.

When the tool has no place for something the question needs, describe that thing by what it does: when it is there, what uses it up, who decides and what they know by then. For each place it could take, note what of it stays, what is lost, and what comes in with the borrowed part, which is the easiest to miss: 600 meals paid for in advance, entered as a cold store, are refilled by every evening's leftovers. Each value the borrowed part asks for needs a meaning for the new thing. Before refining, try the crudest version and the most favourable one, and stop where both give the answer you need. What you ran may be another real case than the one you meant, and can stay under its own name.

The same operation used for another purpose is another method. If nothing fits, you have learned something about the methods; the question may still be good.

A study with several questions or steps gains from a map on one page: each question with the method that answers it, under the name the field uses, who used it for that purpose, and what is different here. `templates/method-map.md` is such a table. It shows at a glance a question with no method, a method that answers no question, and a step that is known in the field under a name you had not connected it with.

## What has already been done about it

Before you design something new, look at what this project has tried, answered or turned down. Search for what that work wanted to find out, because an old file seldom carries the name you would give the problem today. Then take it apart: data, a method, an explanation and a framing do not stand or fall together, and an old run can still supply data after its explanation has been given up. Something turned down was turned down for a reason and under certain conditions, so bring it back when you can say what has changed. A small question needs a glance and not a survey.

When a result hangs on a reference point that nothing in the model or a source supplies, offer to leave the analysis out, beside the repairs.

## Simple enough

When a design feels tangled, name the one thing you are worried about and look for the simplest approach that deals with it.

| A simple version will do when | It needs more when |
|---|---|
| a rough estimate of its error is small beside the difference you are looking for | the error runs one way and falls on the very thing you measure |
| the part is not what the question is about | the simple version behaves as the real thing never would, in the place you are looking |
| the detail would need data nobody has, and guesses across its plausible range hardly move the answer | the property left out is the one being asked about |

That a more realistic version exists is no reason to switch to it, and "good enough" is none until you have said for what. When your own estimate shows that a part is small, draw a consequence from it, and do not let the percentage draw it for you. A ranking of two close options can turn on half a percent, while ten percent of a total nobody uses can rest. Ask what the question turns on, how the part compares with the uncertainty of the result, whether it always pushes the same way, and what it means for those it falls on. Then recommend leaving it out, bounding it or modelling it, and say which of these decided. "It would be correct in principle" is no reason by itself, and neither is "it is only two percent".

When a cheap model and an expensive one stand side by side, the expensive one earns its place with what the cheap one cannot show. Then ask what that result moves with. A figure that follows one input nearly one to one is that input read back, and the part worth telling is how the model turns the one into the other. Where both give the same, the expensive one has checked the cheap one, and the claim stands on more.

## Reasons that only sound like reasons

It is already coded. We used it last time. It was approved. The lead mentioned it. These say how you got here and leave open whether it is right. Their opposites, "we do not do that", "it was not planned" or "nobody has used such a measure", are no reason for rejecting something either. The last one is a reason to look closer: ask what the people who measure this for a living would object to, and find out whether they are right.

A precedent is different. It is evidence when its purpose and conditions are close to yours. You do not need one in order to propose something. Look at how others met the same need, and say where your case differs. The mistake that is hard to notice is to start from what is running and then collect papers that support it. A useful order for presenting a choice is: what is required, what the options are, which one and why, and only at the end what already exists. Cost is a real reason of its own kind. Between two sound options take the cheaper one, and say that this was why. For a supporting step outside your own field, a published procedure taken whole spares you from arguing for a design of your own. It does not spare you from checking that it was meant for this use, that its assumptions hold for your data, and that your implementation reproduces a case with a known answer.

## Try to break the comparison on paper

Many designs that fail could have been seen to fail before anything ran. Ask the questions that threaten this one:

- **Put something else in its place.** If the same procedure would give the same result for any similar thing, it shows nothing particular about this one.
- **Where would the rival explanation give the same result?** Runs in that place teach nothing, however clean they are. Look for the case, the quantity or the period in which the two part. If you can think of only one rival, the skill `hypothesis-generation`, if you have it, lists the usual kinds: selection, a common cause, the measurement itself.
- **What else moves?** If it moves for another reason, the difference has several sources. If it moves because of what you changed, as when a shop plans its staff anew around a new price, it is part of the effect, and you have to say what you want to know. To learn how much each cause does, make that second choice once and hold it in every case. To learn what happens in the end, let it adapt. The gap between the two is what adapting is worth, and neither answers the other's question.
- **Does the thing you exchange bring several traits along?** Another supplier brings another price and another delivery day. To learn what the day does, give both the same price.
- **Why these exchanges and not others?** A handful of replacements looks picked at random, and somebody will ask. Derive them from what the thing supplies. A night bus gives seats and it gives safety on the way home, so replace neither, each alone, and both. Where a ratio is free, such as how many taxis for one bus, show the whole range and mark the one you ran.
- **Exchange one part at a time between two real cases,** the weather, then the demand, then the stock, and in both directions, since the effect of a part depends on what surrounds it. Do it for a question that is already clear, and remember that the cells in between never existed. Then exchange everything at once: that has to turn the first case into the second. If it does not, something differs that is not on your list, a step was only half done, or the noise is larger than you think.
- **Can the thing you vary come into play?** If a limit is never reached, "no difference" says nothing about the limit.
- **How far does the result move when nothing is changed?** A simulation has its draws. An optimiser stops within a tolerance and may hold several plans that are equally good. A difference no larger than that may come from there, so find out its size before you plan to read small ones. Repeat the unchanged case a few times, and remember that a handful of repeats shows the spread only roughly.
- **Does chance play a part, through drawn, assigned or grouped units?** Then open the skill `statistical-power` for how many (units, not rows) and `experimental-design` for how to assign and group them, if you have them; they compute what this page only describes. In any case simulate the whole design once with no effect in it and count how often your test finds one. A test over 180 pupils from six schools, three on each side, finds an effect that is not there in more than four trials out of ten when a fifth of the spread lies between schools. A model that gives the same answer each time needs none of this.
- **Does a step take out, or put in, what you want to measure?** Grading each class on its own curve and then asking which class is better is an example.
- **Do the criteria pick the winner in advance?** Scoring methods by how close they come to one method's own output is an example.

A comparison that cannot isolate a cause may still be worth having as a description. Say so and word it that way. It does not oblige you to add runs until every factor is separated.

Two small tables made before any result answer much of what a lead or a reviewer will ask about a comparison. One has a row per case, with what it changes and what it keeps. The other has a row per measure, with how it is computed and over which cases. They show a case that changes two things at once, and a measure you could not yet explain. `templates/design-note.md` has both, and they later stand in front of the results they belong to.

## The baseline is part of the design

Bringing cases to the same cost, size or level of risk makes them comparable and also changes them. Say what the adjustment preserves and what it distorts, and choose by the question. Some questions need no adjustment.

Two quantities set against each other need the same unit, and units can hide. A saving measured in "hours of a trained nurse" and one measured in "hours of a volunteer" are both hours.

If a baseline could not exist, such as a system with an essential part removed, say so. It can still show what the part contributes to the calculation. It does not show what the world would be like without it.

Check also whether the baseline already contains the effect you want to see, because then "hardly any difference" is what you will find.

Where redoing the rest is expensive, settle the choices that come early in the chain first. Where a rerun is cheap, do not wait until every input is final. Carry a provisional value through to a first result, mark it as provisional, and let the result show which input deserves the argument. If two values can both be defended, running both is often quicker than deciding. When you take over a number from another design, ask where it came from and why they chose it.

## What to measure

Two questions, and both need an answer. Does the measure capture the thing you will talk about? And once you have it, what will you understand? An average hides where something happens, so take it over the places, hours or cases the question is about. The mean rent of a whole country says little about what students pay. And average last: carry each case through to its result and take the mean there. An average put in at the start gives the same answer only when what follows rises in a straight line with it and nothing else moves along with it. If breakdowns come in the busy season, more is lost than average breakdowns times average traffic, and if they come at night, less.

A total can tell more about the baseline than about the thing added to it, though it may be the right measure for judging the whole. An option that fails at its task can come out best when the measure does not charge for failing, so say beforehand, and for a reason outside the results, what counts as doing the task.

**When no measure in use fits, you can make one.** It has to earn three things: a scientific reason why it stands for what you mean, the need for it beside the measures in use, and a check that suits it. The check matters because a new measure usually fails in a way its inventor does not see: it gets better when things get worse, it follows the size of the case, or it repeats the old one under a new name. An established measure has had years of other people finding such faults. So do that work yourself, before the measure carries a claim:

- Know those in use well enough to say, for a few tiny cases, which one each would put higher and why. Often the established one was only taken over the wrong hours or cases, or two of them side by side do the job.
- Show the need: what the question requires that the measures in use do not give. A pair of cases that are plainly different and that they call equal is often the shortest way to show it. A property they lack, a decision they would send the wrong way or a quantity they mix with another do as well.
- Describe it with your field taken out, and search for that. It often exists elsewhere under another name, with its faults known.
- Write down what must raise it, what must lower it and what must leave it alone, before the formula. These wishes can exclude each other. Then choose which one to give up, by what the figure is for, and say so.
- Try to make it fail, by the ways that suit it. Where a simple case has a known answer, use it. Where none has, there are the wishes above tried on many cases, a derivation from theory, your own settings moved, the established measure beside it, the judgement of people who know the cases, and the dull things it might be following instead, such as size or count. The rule that you put in place of a faulty measure needs the same tests. Ranking by gravity first cures one fault of a danger score and brings its own, which show when it is applied to the cases at hand. Last, hold it against something outside it, since a measure can behave perfectly and measure something else.

`references/a-measure-of-your-own.md` goes through these with one case and its numbers, and says where the tests come from. `templates/measure_to_try.py` is a complete example to copy: `uvx --with hypothesis pytest -q measure_to_try.py` lets the library Hypothesis search thousands of cases, rare corners included, for the simplest one on which the measure goes the wrong way, which is easy to miss by thinking alone; `python3 measure_to_try.py` then sets it beside the measures in use. It fetches the library the first time, so ask before. Without it, try the rules on random cases in a short loop and say that rare corners were not searched. The same tests serve for an index or ratio that somebody else made up.

## Values, and data you do not have

- A source that supports the form of an equation does not support the number in it. Prices, laws, behaviour and local conditions should belong to the system you study.
- A limit or a threshold brings its definition with it, so ask what it stands for and whether your quantity is computed the way its source computes it.
- Before looking for a value, ask whether the parameter is needed. Before replacing one, ask why it was what it was.
- Spend care where it counts. A value that only keeps a model acting in a sensible order needs a sensible range. A value that goes straight into the conclusion needs a source.
- Missing inputs are normal, and a simple assumption, stated, will usually do when the conclusion does not rest on it. When people, samples or periods are missing, ask first why, since those that are missing often differ from those that are there. The worst damage comes from gaps that fill themselves, such as a blank read as zero. When values are borrowed, say which conclusions rest on them.
- Half of one published procedure joined to half of another is a new method, whatever name it carries. The same holds for sets of values.
- Some values, steps and thresholds you set yourself, often without noticing. Go down the set-up and ask of each number who chose it. Those with the answer "I did" belong in the text, because nobody can question what they do not know about.

When the task itself is to find a value, to borrow one or to check a table of them, `references/choosing-a-value.md` goes further.

## What to run

For each likely outcome, ask what you would write. If no outcome would add anything, not even a size, a limit or a confirmation that someone needs, leave the run out. The same holds when an argument or an output you already have settles it, which an argument cannot do while two explanations both fit. How strictly to ask this depends on the price. What runs in minutes can be tried to see what it shows, and what takes a week has to answer first. Saving effort is not the aim: when the question needs a run, propose it, and when every proposal only re-checks something, ask which run could show something new. Building a shared baseline or repeating work after a repair needs no finding. Checks on assumptions serve the claim, and unless the method is your question they should not grow into the study. When a side branch keeps producing next steps, ask what you could say if you stopped now, and whether the next step could change that.

Start with one complete case from beginning to end, look at it, and then decide in which direction to extend. A trial tells you whether to go on. It is not the answer, and when it has shown what it can, another of the same kind only puts off the real run. Among runs that are all needed, the order depends on what is scarce. When doubt is the problem, begin with the one that could overturn the conclusion. Under a deadline, begin with the quickest, so that there is always a latest result to show. When machines would stand idle, begin with the longest. In every order, stopping halfway should leave something usable.

Before a long run, list the analyses you will want and what has to be saved for them, in the smallest unit you may need: totals can be made from it later, and it cannot be made from totals. Let a program record what a program can, such as the inputs, the version of the code and the time. Write down what nobody could work out later from the files: what was set or changed by hand, why this version, which earlier result it replaces and what it may not be used for. More random draws make the noise smaller; they add no new years, sites or model structures. Decide what will count as enough.

When many inputs of a model are uncertain, follow the quantity the conclusion hangs on, keep what somebody decides apart from what nobody knows, and look for the value at which the conclusion turns. `references/uncertain-inputs.md` goes through it, with SALib for the runs; one input at a time misses what two unlucky ones do together.

## Choose on grounds that do not depend on the answer

Pick a representation, a measure or an adjustment for a reason you could have given before seeing the result. This is about what goes into the result. Drawing a finished one in several ways and keeping the clearest does not touch it. While you explore you may change course freely, as long as you say so. Afterwards ask whether the conclusion stands under other choices a reasonable person could have made. If it does, the conclusion does not hang on that choice. That says nothing yet about whether the choice was a good one, which needs grounds of its own, and it is worth saying how much the size moves. When the analysis is meant to answer a question of the study, `templates/design-note.md` is a short note to fill and commit before the first code, so that what was fixed beforehand can be shown later. `references/design-note-filled.md` shows one done well, with the entry one often sees first beside each. A gap between two models is something to explain, and tuning one until the gap closes explains nothing by itself.

## Settle it

Before you recommend something, check that it can be done with the data and time at hand, and think through what could go wrong once it is chosen. Then give one answer to someone who asks which one to use, with the reason. When much hangs on the choice, or when it has come back before, add what you passed over, the assumption it leans on most, and what would reopen it. A choice recorded without its reason comes back.

A strict rule made to cure one fault often brings on the opposite one. "Published methods only" ends home-made formulas, and soon a property that the question needs is dropped because no published method has it. When a rule makes the choice worse, go back to the worry that it was made for, and say so. This holds for standards that you added yourself.

## Before you propose it

- Can you name what the question needs each main choice for?
- Which ways of breaking the comparison did you try, and what came out?
- What will this design not be able to say?
- Which values and steps are your own?
- Is anything there only because it exists, or missing only because it would take work?
- Was any of it done, answered or turned down before, also earlier in this conversation?
- What is the smallest first step that would teach something?

These questions are for you. In the reply, give the design in a few sentences first: what is compared with what, on which cases, measured how, and what each outcome would mean. Then the doubts that matter. What is sound, what is affordable and what is permitted are three questions, and a reader who has to decide needs to see which of them you have answered.
