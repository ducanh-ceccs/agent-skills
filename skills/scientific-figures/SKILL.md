---
name: scientific-figures
description: Use figures to find out what is in data or model output, to check it, and to let others see a result, its cause and its uncertainty. Use this when deciding what to plot or how to show something, when comparing cases or model versions by eye, when a plot looks odd or someone asks what it says, when a figure is confusing, too plain or repetitive, or when planning panels, a diagram or a figure for a paper. Use a plotting tool alongside it for colours, axes and export. Not for slides as a whole, small edits such as a label, or a journal's format rules.
---

# Scientific figures

A figure lets someone see a thing for themselves. That someone is often you. People draw to find out what is going on and to catch what is wrong, and later to let others see what they found. The two need different habits. Asking every rough plot for a message and a clean layout stops the looking before it has begun. Handing over the rough plots leaves the reader to do the work.

One plain plot or one small edit needs none of what follows. Make it, and mention only what looks wrong. For the rest, take what fits the case. House style, templates and required checks in the user's own environment take precedence. `references/examples.md` has worked cases, and `references/uncertainty-and-diagrams.md` goes further into those two.

## Draw to find out

Start from a question, even a loose one, and draw quickly. These pictures are for you and the people you work with. They may be many, ugly and wrong in their colours. What they need is the same scale where you want to compare, single cases and not only means, and a word on which part of the data you are looking at.

- **A few pictures of the input come first.** Counts, ranges, gaps, a map of where the values lie. Seventy plots from a table with one slipped column are seventy plots to draw again.
- **Say what you expect before you look.** Where should the centre of the storm be? Which line has to lie below the other? What should the parts add up to? Without this almost any picture seems reasonable.
- **Look at one before you choose the next.** Twenty plots planned in one go were all chosen before anything was learned. After each, ask what strikes you, what is odd, and what you would have to see next. When one strong pattern fills the picture, take it out, by subtracting the season or dividing by size, and look at what is left.
- **Follow one case from beginning to end** when nobody can explain the summary. Put everything that happened to it on one time axis: what came in, which limit was reached, what changed in between, what came out. Then several cases in the same frame, then one that went the other way. Say how the case was chosen. One case explains; it does not prove.
- **To compare two versions of a model or dataset,** draw both in the same frame, with the same scales and order, and the difference beside them. The part that did not change tells you as much as the part that did.

## When something looks odd

A flat line, an empty month, a step, two centres where there should be one. Ask whether it should be there at all before you ask why it is. A good theory can be found for nearly any wrong picture, and a fluent explanation has covered many faults. Go to the records behind that very point.

The answer is one of three, and one picture can hold more than one of them:

- **a fault** in the data, the code or a join;
- **made by the drawing.** A colour scale cut at the top makes all the worst places look alike. Coarse data on a fine map gives square borders that nobody will find on the ground, and smoothing them makes the data look finer than they are. A tight axis turns a flat line into a jump. A logarithmic axis has no place for zero. A missing value drawn as zero becomes a finding. Change the choice and see whether the pattern stays. None of these choices is wrong in itself; know what yours does;
- **real.** Then leave the figure as it is and say why it looks like that.

A filter that makes the curve smooth has explained nothing until you can say what was filtered and why it does not belong. And a picture that shows just what you hoped for deserves the same look as an odd one.

## What is one mark?

When a figure tells you nothing, ask how many things are averaged in one dot or bar, and whether the answer lies in what was averaged away. Another chart type for the same summary table usually gives the same picture in other clothes. Go back to the data, and change the unit: each site, each night, each patient. Or each one against itself under the other condition. Or the groups apart, since a common trend can run against the trend inside every group. Or another quantity: a limit on fuel shows in the energy produced and hardly in the capacity installed.

If you cannot read your own figure, write out two or three real cases in words. The view often follows from that. Say what the new view loses, such as an interval or an adjustment.

## Compare like with like

- **The same thing twice.** Two clouds of points can overlap completely while nearly every site moved in the same direction. If each unit was seen under both conditions, show its own difference, with a line at zero.
- **All else equal.** The same area, height, resolution, period and scale. Two maps that disagree may show two different quantities.
- **A difference needs its origin.** It says how much changed. The viewer also needs to have seen, at least once, what it was before.
- **Percent of what, and over which cases?** Put it where the viewer will look. Cases whose status is unknown do not belong among the "no", and a last month that is not over yet looks like a fall.
- **Rank, relative and absolute** answer three questions: which is worse, by what share, and does it matter. When you change from one to another, the sentences written for the old one have to change too.
- **A shared unit is not enough to share a frame.** Two lines belong together when one sentence can say what makes each of them high or low. If the question is whether two things coincide, in time, place or person, that is the axis they should share.
- **Cases that differ in many ways at once** need a view of how they differ before the view of how their results differ. Otherwise the viewer gives the credit to whichever difference is in the title.

## Show why

A result alone leaves people to guess the reason. Put beside it what explains it: the make-up of the system, the state at that moment, a contrasting case. Two ways work particularly well. Split the size into parts that mean something, for instance the hospital beds in use, the beds that stood empty because no nurse was there, and the beds the ward never had. Or line up the steps under one time axis, the limit, what changed in between, and the outcome.

If two explanations are around, find where they predict different things and draw that place. Say beside the figure how far the explanation has been tested. A picture in which three suspects meet at the same hour is persuasive, so check that they really do, and show it if they do not.

## Say what the band is

Before drawing a band, a whisker or an error bar, finish the sentence: "this is how much it varies between …". Years, places, random draws of a simulation, assumptions: they look the same on paper and mean different things. Then ask what the viewer needs it for. It may keep them from reading noise as a result. It may be the result, as when the question is how bad a bad year gets. If it is neither, leave it out.

Whether something is noise depends on the question, not on the kind of data. A range across scenarios is a set of choices, and no confidence interval. A calculation without chance has no error bar; say how large a difference would matter instead. Whiskers that show how sites differ from each other say nothing about whether each site changed.

## Draw to show

Say first what a viewer will notice: "in dry years the points gather in one corner". If you can only name the data, "yield by region and year", you are not there yet. Go the other way too: for each sentence that carries a conclusion, ask what the reader can look at to check it. When figure and sentence disagree, the text, the data or the view is wrong. Find out which, and do not bend the figure to fit.

**Sentence, table or figure?** After reading the sentence, does the figure let someone understand, check or remember more? Seeing a regularity with one's own eyes counts, and so does being quick to take in for someone busy. Two numbers seldom need a chart.

**What does it add to the figures you have?** Look at what the project already has. The same result in another chart type is still the same result, and people who know the work notice at once and have to read it all again. Add to the existing figure, or replace it when the new one is clearly better. Keep one version of each point, the one that can be read more accurately. When a figure that exists already, in the project or in a paper, fits and only what is to be read from it differs, keep its form and change the legend, because people who know the form find the new reading faster there than in a new layout.

**Give each panel a job.** Cover it. What does the viewer lose? If nothing, take it out. Panels that answer the same question usually belong in one frame. Those that answer different questions are clearer apart, with the same layout.

**Let one message lead.** A figure can hold a great deal as long as the viewer knows where to start. Further dimensions that mean something can lie behind the first message, for the reader who goes on looking. One or a few cases can carry the story while the others stay as a band or as faint lines. Two messages of equal weight are two panels or two figures. The same goes for the set: a few figures that each show something are worth more than many that fill the page.

**Full, and still readable.** "Too much in it" and "too plain" are both real complaints, and removing data is seldom the cure for the first. Rearranging usually is: another order, a shared axis, labels on the lines, a narrow panel beside a large one. To draw attention to a part, mark it and leave the rest visible. Give numbers as many digits as it takes to tell the values apart, and no more. If a cut-off drops small items, say so.

Before settling on a plain figure, ask whether one more dimension would carry meaning: a second factor, the spread, the state things were in, a reference case. If it does, give it a panel or an encoding of its own. That a column exists in the data is no reason to draw it. A third axis earns its place only when it carries a further variable, since depth drawn for effect makes every value harder to read off.

When it is too crowded, look first for ink that says nothing new. Labels on single points repeat what position, colour or size already say. Background that is not the subject competes with it, so take it out. Where two dimensions share a frame, give one to colour and the other to shape, so that neither has to be worked out from a mixed legend. A stack whose middle parts start at a different height in every bar is often clearer as separate lines. Large values that are hard to read off bars are often clearer as an index the reader already decides by, such as a share of the total.

## Learn from other people's figures

A published figure is good because it answers its question. That it looks good, or stood in a well-known journal, is no reason to take it over. If yours is the same kind of question, take over how it answers it and name the source. If only the shape is alike, it is your own design, so credit a distinctive layout as a layout and no more. When you show somebody else's figure, open it and read its axes first, and say for which case it holds and what its authors concluded. If someone names one figure as the model, stay close to it and ask before departing.

## Drafts and reactions

It is hard to know a good figure before seeing it. Where you cannot tell which view will work, draw more than one from the same data, make them really differ, and say which you prefer and why. New colours do not make a new version. If two versions each have a flaw, try to join them before asking which flaw is acceptable.

Read a reaction for what it says. A suggestion is a candidate. A request for a certain form is a request: draw it, and say in a sentence if it misleads or if you know a better one. A complaint says what is wrong, not what to do instead. If one figure has a fault, check the others for it. Before you change a figure people already know, note what has to stay, and afterwards see that nothing else moved.

A figure that has been agreed on stays in use. A mistake in it reopens it at once. If you have a clearly better one, show it beside the old one and let them choose. When a set of runs is repeated on new data or new cases, draw it in the frames of the earlier set, so that readers can hold old and new side by side.

## In a text, and for whom

A figure in a paper is one link of an argument, and most late faults sit in the joints: a caption that describes an earlier version, an axis label that names another quantity, two figures drawn from two samples, a sentence that claims more than the picture. When one of them changes, go round the others.

For a lead in a meeting, show the basic result first, graspable in seconds. In a report the figure and its caption stand alone, and so does the legend, which has to be readable with nobody there to explain it. Results of a scenario or a model are easily read as a forecast, so say on the figure what they are. For anyone outside the work, leave out its traces, such as file names, version marks and notes to yourself. The source stays findable, and so does any condition without which the message would be false.

## Before you hand it over

Look at the finished picture itself, in the file the reader will open and at the size it will be used, as someone who has not seen the work. A font that is missing gets replaced without a message, and accented letters often show it first. What do they notice first, and is that the point? If the point is not plain, or the eye goes to another pattern first, change the form or the encoding, since more arrows on the picture or a longer caption seldom repair it. A figure that needs a paragraph before it can be read usually has the wrong encoding. What looks odd, and did you go to the records? What is one mark, and what is the band?

Before that look, let a program find what the eye skips: text on text or off the page, letters too small at the printed size, a font that was replaced (`pdffonts figure.pdf` lists what was really embedded), a number printed on the figure that is not the one in the data. Plotting skills ship such checks, and the README of this repository names some that were tried. They cannot tell whether anyone understands the figure, so they come before the look and do not replace it.

In the reply, say in one sentence what the figure shows, what you left out, and which version you recommend, and say what you opened or ran and what it returned, since "looks fine" tells the reader nothing about what was looked at. For a picture drawn to find out, say what you saw and what you would look at next.
