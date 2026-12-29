---
name: check-a-model
description: Find the quiet faults of a model, forecast, simulation or data pipeline that runs and does something else than you think. For one just built or taken over, a series with filled gaps, code to tidy, speed up or port while its results stay, "can we use this output?". Not for why two numbers differ.
---

# Check a model before you believe it

The costly faults are quiet. Nothing crashes, the tests pass, the figures look plausible, and the model answers a slightly different question from the one you have in mind. Such faults tend to come out late, after thousands of runs, when somebody asks about one odd detail. The opposite failure is to check everything line by line until the checking becomes the project, or to trust nothing until the model matches the world in every respect.

What follows is what usually helps, with the reason. A small change to a model you know needs one or two of these. Rules in the user's own environment about runs and permissions take precedence. `references/examples.md` has worked cases. `examples/rain-tanks/` is a small model that runs, with eight such faults in it, and `WALK.md` there shows how each comes to light.

Paths such as `examples/...` start at the folder that holds this file, not at the folder you are working in.

## Two cases with a page of their own

The rest of this page is about models in general. For these two, read their page first; what stands here is only the part that is most often missed.

**A forecast, or a series whose gaps were filled, also when you fill them.** `references/forecasts.md`: how to test it, what to compare it with, bands, use inside another model. Ask when each input is known, and hide in the test what will be hidden in the use, such as whole gaps. Once a leak is found, every number of that test is void, also the count of critical days it caught. Hold it against a rule that knows the weekday or the season. Best guesses show too few extremes and too little spread, so do not count those across measured and filled years. A mean may use both, with its uncertainty taken from the measured ones.

**Code to tidy, speed up, move to another library or run with new packages, while its results stay.** `references/changing-code.md`: where silent differences sit, what may differ and how far. Run the old code and save its results before the first edit, and compare table by table on more inputs than the given one. A fault in the old code is reported with its effect and repaired in a step of its own, before any new result is made with it. A printed number that was wrong is a correction and not a new method.

## Begin with the saved tables

If there is any saved output or input as a table, let a program look at every series before you have a theory. A person draws the series they are thinking of, and the fault sits in another one.

```python
import pandas as pd
d = pd.read_csv("daily.csv")
print("not looked at, since they hold text:", list(d.select_dtypes(exclude="number")))       # one "3,5" or "n/r" turns a whole column into text
for column in d.select_dtypes("number").columns.drop("day"):
    w = d.pivot(index="day", columns="garden", values=column)                                # one column for each series
    held = w.apply(lambda s: s.groupby((s != s.shift()).cumsum()).transform("size").max())   # the longest stretch of one value
    look = pd.DataFrame({"blank": w.isna().sum(), "zero": (w == 0).sum(), "longest_same": held, "distinct": w.nunique(), "min": w.min(), "median": w.median(), "max": w.max()})
    odd = {i for c in ("blank", "zero", "longest_same", "max") for i in look[c].nlargest(5).index} | {i for c in ("distinct", "min") for i in look[c].nsmallest(5).index}
    print(f"\n{column}: {len(look)} series, {(look.blank > 0).sum()} with blanks, {(look.zero > 0).sum()} with zeros. The extremes of each column:", look[look.index.isin(odd)], sep="\n")
```

Hold each series against the others and not against a rule: the one that is zero all year, stands still for months, or has the same figures as its neighbour is the one to open. On an input table of a real model with some hundred measuring stations, a look of this kind named the few whose zeros came from missing data, among them one that had been in use for weeks. Do it on the inputs the model reads as well as on what it writes. Then draw all series small, one above the other, and look: a step or a level that never comes back is seen there at once.

`examples/rain-tanks/checks.py` has these lines and those for the three questions of the sections below (does what goes in come out, did a change arrive, does the winner do the job), 50 lines in all, to copy and fit to your columns. Whether one series is a copy of another, also times a factor, shows when you correlate all pairs (`w.corr(min_periods=10)`, since two series with two common points always agree); a copy that was rounded on the way is seen there and not by comparing digits. What such looks show are places to open. Most turn out to be harmless, such as a store that really is empty in the dry season, and faults that all series share do not show.

## Know what the tool does with what you give it

Be able to say in plain words what happens between the input and the output. Where the documentation is silent or may be out of date, read the code or give the tool a tiny case whose answer you know. When you took the model over, or it grew over months, first write down in a few lines how you would get from this input to that output, and only then ask where the program does it differently. Each difference has a reason or is a fault. Somebody who starts from the code follows it step by step and nods. Notes tell you where to look. A note by you or by an earlier AI session does not show what the tool does, and three notes copied from one are one note. Whether something was a decision or a mistake is shown by a record from the time it was decided.

**In a model built by others, say whose behaviour it is.** Something that looks wrong can sit in the tool as its authors designed it, in the settings and inputs you gave it, or in the code your own side put around it. A design choice of the tool, such as working in whole hours or serving the oldest order first, is a property to state, and a limit of the study if the question depends on it. A setting or an input of yours is a choice to defend or to change. Only what is left is a fault, and then say in whose code. The code of the version that ran settles it, which may be neither the newest one nor the one a note describes. Before you write a way around something, look whether the tool has its own mechanism for it. And keep a short list of what your side added or altered, with reasons, because an adaptation nobody announced will be read as the published method.

**Ask about every step that turns many numbers into one.** Why a mean and not a sum, the largest and not the last, an expected value and not a draw? Each can be right, and each decides what can still be asked. A model that multiplies the chance of a breakdown by its cost gives the average bill, and can never say how often three pumps fail in one night. A mean of costs per unit and a total are both correct, until somebody multiplies the mean by the wrong size.

**Every slot has a definition.** Before filling one, find out what it includes, what the model adds by itself, and at which height, scale and period it applies. Begin with those that go straight into the result and those that can be read in more than one way. A slot that asks for hours of work, filled with six weeks that include waiting for a crew, counts the waiting twice, because the model adds its own. The same name in two models can stand for two quantities, and a part used for something it was not made for brings its own behaviour along: 600 meals paid for in advance, entered as a cold store, are refilled by every evening's leftovers. A limit taken over from an earlier model may have been a physical limit, a rule, or only a shortcut, so find out which before you keep it. An assumption taken over raises two questions: was it reasonable in the model it comes from, and what does it do in yours?

**Inputs that occur together in reality belong together.** Demand of one year on the weather of another makes a case that never existed. That is acceptable when the link between the two does not matter for the answer, or when an invented case is what you want. Say which it is.

**Know where blanks go.** Programs that find no data often use zero, a default or last year's value, and do not mention it. A zero and a blank are different facts. Look for such places before the results lead you to them, and ask which conclusions rest on the filled values. How many cells were filled says little: a tenth of the stations can hold most of the water, or the whole signal you are after. If the output is finer than the input, find the assumption that split it. The lasting repair is an import step that stops at a blank or marks what it filled.

**Ask what is left out.** Go through the job in your mind as somebody who does it, and note each step that takes time, space or money. Then look for that step in the model. A ferry that never has to refuel gives no error message. An input column that changes nothing in the output is often the trace of such a step. Leaving something out can be right. What matters is whether it would change the answer you want from the model.

## See that the change arrived

The code looks right, the tests pass, the scenarios have different names. None of this shows that the change reached the place where it acts.

- Open the input that the model actually read, not the one you meant to give it.
- Put in one event you can recognise, and find it in the log at the right time and place.
- Run with it and without it, and look first close to where it should act, in single rows and not in the total. Join the two outputs on unit and time, and count for each column in how many series it moved, which series stayed the same to the last digit, and whether anything moved before the change begins (part 3 of `examples/rain-tanks/checks.py`).
- If nothing moves there either, it may not have arrived, or it never comes into play: a ban on driving during storms does nothing if nobody drives at that hour anyway, and a new curve for light damage does nothing if an earlier step has already dropped the light cases. If something moves there and the result does not, two effects may cancel, the measure may not register it, the average may run mostly over places it never touches, or a limit holds the result where it is. Where a budget is always spent to the last euro, a new rule changes what is bought and not what is spent. So ask which limits were at their end in that run before you call a result odd, and look for the change in what the limit leaves free. Several of these can hold at once, so repairing one can still leave the numbers unchanged. Where the model draws random numbers, something always moves. Use the same draws in both runs, which takes more than the same seed once the change adds or removes a draw (a separate stream for each source of chance helps), or first see how far two runs without the change lie apart.
- At the other end, open what was saved. Does it still have the time step, the units and the cases that the next step needs?

## Follow one case, then several

Take one patient, one machine, one tank, and follow it from beginning to end like a story: what happened, when, why, and what the conditions were. Wrong durations, units and orders of events show up here, and averages hide them. A case followed through can reveal a fault and cannot show that there is none. Then follow several at once, because one case shows the chain of events and only several show what they compete for.

It pays to do this early, on an ordinary case, without the change you want to study. Then follow the same case once more with the change.

## Let known behaviour appear by itself

What people already know about the real system is a good test, and often the first one you have. Stores empty and fill again. Beyond some distance the small van stops being worth it. Such behaviour tests the model only if you did not build it in. So take a few cases where people know what should happen, let all options compete there, and see whether it does.

If it does not, find out why before you touch a value. It can be a fault, an input, a mechanism that is missing or represented wrongly, the way the outcome is measured or added up, or an expectation that belongs to other conditions. The first of these that fits is not yet the answer. A match that came after adjusting a price or switching the measure says little more about that behaviour. The model has been calibrated to it, and should be described that way. Repairing a mechanism or a measure is different when the reason would stand without the match. Either way, say before the rerun which cases should get better. If the average improves and those do not, the explanation was probably wrong. And test the repaired model on something you did not use.

Balances are different. What goes in must come out, be kept or be lost, and checking that finds errors even where the equation was written in, because the saved numbers may come from another place than the equation. Check each step of each series: `gap = d.rain_in - d.used - d.overflow - d.groupby("garden").store.diff()`. Where it is larger than the rounding in the file, ask on which rows, with which label, and whether it equals one of the columns, which often names the cause (part 2 there).

Estimate from the inputs roughly how large the result should be, if you can before you open it: a part's share times its change, or the most that a limit lets through. For physical quantities the skill `uncertainty-and-units`, if you have it, converts units and refuses sums that do not fit; the size you have to estimate yourself. When you cannot run the model but its rules are simple, recompute a few saved rows from the description, chosen so that they use different rules. If they match, the arithmetic is fine for cases like these, and what remains is the inputs, the way the winner is chosen and whatever was left out. Extremes help where the answer is known: no demand, no storage, far more crews than there is work.

## Look at who wins

When the model ranks or chooses, ask whether the winner does the job. A repair crew that never arrives is cheap. If the measure does not charge for failing, an option that fails can come out best, and the measure is what needs attention. Put the two side by side, and see at which level of the job the choice turns (part 4 there). Removing the embarrassing cases with a cut-off of your own hides the trouble, and if the winner changes with the cut-off, the cut-off is your result. A level of service that a law, a contract or the people responsible require is something else. Use it, say where it comes from, and show at which level the choice would turn. Doing nothing can really be the best option. Then it should be possible to say why.

Where options tie, see what the program does. Often it takes the first in the list, and the map then shows a preference that nobody has.

**When the model optimises,** read how it ended before you read the answer: optimum proven, stopped within a tolerance, or out of time. Hold the tolerance against the effect you are after. Then ask which quantities the optimum really fixes. Total cost may be settled while the split between two plants of equal cost is free, and a change in that split between two scenarios is then the solver's habit and no result. Look at the penalties for breaking a limit, since a cheap one becomes the way out that the model prefers. If two conditions cannot both hold and an answer comes back all the same, find out which of them gave way. If the real system does every year what your rule forbids, look for the exception that was left out when the rule was typed in. And ask what it was allowed to know. A plan made with the whole year in view shows what is possible, and whoever runs the system from day to day may do worse.

## When something looks odd

The data may be wrong, or the model, or the drawing, or your own idea of the thing. Each leads to different work, so open the case before you explain it. A fluent explanation from sound theory has covered many faults. Ask first whether it explains the odd detail itself and not only something like it. Then ask what else it would have to predict, and look there.

An alarm is a claim too. "These three years have no data of their own" can come from a comment at the top of a script while the file holds three different years. Open the data before you pass the bad news on.

Leave a measurement out only when you know why it does not measure the thing, such as a broken sensor, and say so beside the result. That it spoils the picture is no reason. Look twice when leaving it out helps what you hoped for.

When a value turns out to be wrong, ask which calculations use it. Ask the same of the labels derived from it: the wrong floor area may only be printed on a plan, while the number of occupants that was derived from it decides how many exits are built.

## How much is enough

Spend the effort where the conclusion rests, where something is new, and where numbers were carried from one source or model to another. A check that could not have failed adds nothing. In a new or inherited model go once through the inputs, the scenarios, a single case and the winner, also when the first of them has turned up a fault. Stop when no further check could change a conclusion, a size that others will use, or what someone will do. A fault that is small because it touches one small unit is only small if it is alone, so look for its like before you let it rest.

A check made by hand is gone with the conversation, and the next change to the model brings the fault back. Turn the two or three checks that could really have failed into a test beside the model: the balance, the planted event, the import that refuses a blank. For the tables a Python model reads, `pandera`, if it is installed, takes such rules in a line each and stops at the source: `import pandera.pandas as pa`, then `pa.DataFrameSchema({"Hilltop": pa.Column(float, pa.Check.ge(0), nullable=False)}).validate(rain, lazy=True)`. In Julia plain assertions after the import do the same. See the test fail once on the faulty version and pass on the repaired one, since a test that never failed may test nothing. Then run every test the project has, and name each one that fails, also those you did not cause.

**Sort the faults by what repairing them takes.** Some need a new run, others only a new calculation. A wrong repair time changes what happens, so the batch has to wait for it. A wrong price, or a wrong rule for picking the winner, can be put right afterwards from the saved results, as long as every option was saved, the counts are right and nothing inside the model reacts to that value. And ask what a wrong batch would cost. If it runs in minutes, let it run as a draft and say what it may not be used for. If it takes a week, or somebody will act on it, repair first.

Passing shows that the faults you looked for are not there, in the cases you opened. Whether what you meant resembles the world needs measurements, a different model or someone who knows the system. Agreement with an earlier model is weak support when both share inputs or simplifications. For something that much depends on, a second version built without looking at the first finds slips. It shares every misreading of the description, and it can be the wrong one, also when its own tests pass.

A model with a known fault can still serve for questions the fault does not touch. Say which those are.

## Before you say that it works

- What did you open yourself, and what do you only believe because of code, names or notes?
- For each thing you call an error: is it the tool's own design, a setting of ours, or a fault, and at which version did you read that?
- Which behaviour did you expect beforehand, and did it appear without having been put in?
- Does the winning option do its job?
- Where do missing values go, and which steps of the real job are not in the model?
- What did you not check, and which conclusions rest on it?

These questions are for you. In the reply, answer first whether it can be run or used now, and for what. Then say what has to be repaired, with the evidence for each point, and what you could not see. A check that passed deserves a place only if the reader will lean on it.
