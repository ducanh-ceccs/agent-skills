---
name: research-manuscript
description: Write or rebuild a paper, thesis chapter or section so that outsiders follow and believe it. For an abstract, introduction, methods, results or discussion, turning a report or AI draft into a paper, or checking that a paper agrees with itself. Not for light edits or reviewer replies.
---

# Research manuscript

A manuscript is read by people who do not know the project and owe it nothing. A first draft usually fails them in a particular way, above all when an AI wrote it from a model and its output. It is correct, it has every section, and it describes the model to itself: it lists values, explains distinctions of its own making, answers objections nobody raised and reports the state of the code. The opposite failure comes after many rounds of trimming. The text is smooth, and nobody can tell any more how much, where, or compared with what.

Both have one cure. Somebody has to stop at each phrase as a stranger would and ask what it is there for. Most of this page is about where to stop and what to do with the answer. The journal's instructions, the decisions of the authors and the rules in the user's own environment take precedence. For a single paragraph, use the part that concerns it.

Paths such as `scripts/...` and `references/...` start at the folder that holds this file, not at the folder you are working in. Run a script as `python3 <that folder>/scripts/<name>.py`.

| To see | Open |
|---|---|
| a whole short paper rebuilt, with its data, its sources and the reasons for each change | `references/worked-section/notes.md`, then `draft.md` and `rebuilt.md` beside it |
| one passage of a kind (a results paragraph, a gap that was none, fourteen sensitivity tests, a measure of your own, text trimmed to nothing) | `references/before-and-after.md` |

## Know what the paper says

Try to write the answer of the paper in a sentence or two, and beside it the results that carry it, each with the figure or table that shows it. Everything in the main text then has a task: it leads to one of these, supports it, speaks against it, or says how far it reaches. If the sentences will not come, polishing paragraphs will not help. Go back to the results.

The answer may be a phenomenon, a regularity, the condition where something stops holding, a size, a method, or a cause. A paper on any of these is complete without the others. A tested cause usually makes it stronger; one that was only made up to round it off makes it weaker, since that is the sentence a reviewer will ask about.

The results can be drafted before the last runs are in, and that is a good way to see which figure or run is still missing. Give each part its question, analyse what exists, mark every open place, and word the text around it so that an unwelcome result would fit as well. A story written early pulls the numbers towards it. A figure borrowed to hold a place is not evidence, so remove it before anyone outside reads the text.

Before building a whole paper or section, read a few recent papers from the target journal that do a similar job. Look for what each paragraph does for the argument, how much is explained and what the figures carry. What you want is how they reason. Copying the shape gives a text that has every part and no thread.

## What each part has to do

Reviews, theory papers and some journals divide the work differently. The tasks are much the same.

**The introduction is an argument.** What people need to know or decide, what earlier work has achieved, what is still missing, why that matters, and therefore the question and the way this paper answers it. Earlier work is there to lead to the gap, so group it by what it shows. A sentence for each paper leaves the reader to find out why it is there.

Test the gap by opening the studies that are said to lack something. Four things turn up often. They did it after all, in a footnote or a supplement. They set out to do another step, such as detailed design where you do early screening, and then they lack nothing. The gap is real and this paper does not close it, only a part, which it should then name. Or the claim is too wide: "the value of X is unknown" is hardly ever true and may well be true within bounds, so write the bounds. "Not yet in this region" is such a bound and thin by itself, until you say what could turn out differently there. A gap need not be that nobody has looked. That a result was never repeated, that its size is unknown or that nobody knows where it stops are gaps too, and often better ones.

When the paper weighs a candidate, such as a treatment, a technology or a policy, watch where it enters. An introduction that opens with its promise has answered the question before any result is shown, and readers take what follows for advocacy. One way out is to start from the problem it is meant for and let it come in as something whose effect is not known. Starting from the candidate works as well, if the first thing said is what has to be found out about it and not what it will do. "The flood shows that drainage has to be assessed with care, and permeable paving is being laid across the city, so what it contributes has to be measured" leaves the question open. "The flood happened, so permeable paving is needed" does not. A methods paper or a description of something new has no such candidate and may start from the thing itself.

Come back to the contributions once the discussion is written, since what was learned is seldom quite what was expected. If the question itself changed after the results were seen, tell the authors, and call that part exploratory in the text.

**The methods have to be believed on a first pass.** A competent reader goes from top to bottom and wants to feel that each step follows, before giving an hour to the equations. For the choices that matter, say what was chosen, what else was possible and on what grounds. When somebody asks "is this a standard method?", there are two good answers: a source, or a definition with what a high and a low value mean, what the measure could be mistaken for, and a word that it is yours. Separate what was tested from what was only considered. The laborious step on which the conclusion rests deserves its space, and routine conversions do not. Models go on changing after the methods were written, so hold equations, thresholds and data versions against what was actually run. Where they differ, find out which of the two departed from what was decided. It is not always the text.

For each value or rule that matters, three things: where it comes from (measured, estimated, calibrated, taken from a study, a default, assumed), what using it here takes for granted, and what was done to check it. A source for the reason behind a value is no source for its size. A model is not validated by having been calibrated, and the range tried in a sensitivity test is no confidence interval. If your field has a list of what a model study should report, go through it once, such as Cao et al. (2016) for energy scenarios.

**The results say what is the case.** A paragraph usually reads best when it opens with that and then gives the observations that show it, because the reader then knows what each number is for. A closing sentence that says it again helps only in a long one, and a small point is one sentence. "Figure 4 shows the distribution of" delays the result; state it and put the figure in brackets. Order the findings so that each can be pictured from what came before. From the whole to the place where there is enough data to go deep is often right, with the tests of firmness last, unless the conclusion hangs on one assumption, and then that test comes early. A term or a measure that a result depends on has to be explained before the result, and drafts that grew piece by piece often have it three paragraphs later.

A reason that the study itself tested is a result. An untested one belongs to the discussion, unless the journal joins the two.

**The discussion starts where the results stop.** That your results agree with earlier work is the beginning: what does your resolution, your measure or your setting show that the known pattern did not? Sometimes the answer is nothing, and then one sentence says that it was confirmed; a "what we add" for every point reads like a form. If they disagree, why might that be? Then go in this order: what is now understood that was not, which decision that bears on, and only then who takes that decision. Drafts start at the end, with a sentence for planners, one for operators and one for insurers, and the reader never learns what any of them should do differently. Do not go through the numbers again. Repeat one where it is set beside something new, such as the size an earlier study found. Check first that both numbers measure the same thing, since otherwise only the direction can agree, and say so in the sentence and not only to the authors. For a full discussion read `core/discussion-argument-language.md` of `nature-shared`, if you have it: it ties each verb to the evidence behind it and names five ways in which a result can stand to earlier work.

**Limits tell the reader what not to conclude,** and what would lift the limit. If an unfinished check could change a result, do it before submission. If that is impossible, lower the claim and tell the reader why. Unfinished work that changes nothing for the reader stays in your notes.

**The abstract is read alone,** without the terms that only the paper explains, and it is the part most often left behind when the numbers change. From it a reader learns what is not known and why that matters, what the study asks, what the method does to answer it, on which system and period, the main answer with what it was compared to, and the condition without which that answer would be false. These are things to cover and not sentences in a fixed order. A condition that belongs to a number in the text goes with it into the abstract. When there is a word limit, count with a program, since a guess tends to come out a few words over. The title names the system and what was found or asked, in words people would search for, and claims no more than the abstract.

## Read it as a stranger

This often does the most for a draft. Go slowly, stop at each phrase that you would normally pass over, and ask one of these:

| Ask | When there is no good answer |
|---|---|
| What does this mean, in other words? | either it is empty, so cut it, or it is compressed and only the authors can unfold it, so write out what it stands for |
| Why does the reader need it here? | the point is missing, or the sentence is |
| More, stable, exposed, significant: in what respect, compared with what, over which area or period? | add what is missing, or the claim cannot be checked |
| Where did we show this? | find the result, propose a test, lower the claim, or mark it for the authors. Cut it only when nothing depends on it, and say so |
| Does this source exist, and does it say this, about this place and this thing? | change the sentence to what the source supports, or find the right source. A source about one country does not speak for three |
| Would anyone have thought otherwise? (ask this of statements, not of results) | it is common knowledge or a defence against nobody. Ask it for a reader who has never seen the place or the machine: what these look like is obvious to the authors only |

The authors go over such phrases without noticing, because they know what is meant. An AI goes over them because they sound right. When two people stop at the same sentence for different reasons, one asking what it means and one asking whether it was tested, the sentence is usually the problem and not its wording.

## Signs of a draft that talks to itself

- It announces distinctions: "we distinguish four notions of attendance". The reader needs the one that prevents a misreading, once, beside the number it concerns.
- It qualifies by denial: "an indicative figure, not an observed cost". Say what it is. A denial earns its place where readers would otherwise take the number for something else, and then once is enough. If it contradicts the heading it stands under, such as "applies to all schools" in a table about one school, the item is in the wrong place.
- It tells its own repair: what was corrected, what an earlier version did, why the new way is safer. Keep the weakness of an earlier way where it is the reason for the present one, or where published numbers change.
- It gives thoughts to people it did not study: "planners may prefer", "what a decision-maker holds fixed". Say the condition itself: "at a fixed budget". To name who has to act on a result is something else.
- It comments on its own figures: which colours were used, why values should be compared from the labels. If a figure needs that, change the figure.
- It gives an inventory first, such as areas, counts, medians and percentiles for every case, and the message last or never.
- It uses the project's words: names of versions, files and runs, the code's word for an area, a scenario called by its label with no word on what it is like.
- It repeats, because each section was written as if the others did not exist. Beside a table the text needs the numbers that carry its point, and not the rest.

## Numbers

Keep the numbers that let the reader see how large, where or when, and leave the others to the table or figure. A number that carries a point needs something to be measured against: a limit, a typical value, the other case. Cutting all of them is as bad as listing all, because "substantially higher" cannot be weighed. The word next to a number has to match it, since a third is not "slightly". A number that carries a claim keeps its interval or spread, if it has one, and the number of cases where readers need it.

## Does the paper agree with itself?

After a few rounds it seldom does, because each change was made in one place. The abstract still has the figure from the run before last, the text says fifteen models and the table lists seventeen, one area goes by three names, and an abbreviation lost its explanation when a paragraph was cut. Reading does not find these well, since every sentence is right by itself.

So give the whole text (with supplement and tables, LaTeX in one file by `latexpand main.tex`, Word by `markitdown`) to a reader who has not seen it, a fresh session or a sub-agent, with this one question and nothing else:

> Read the paper completely. Where does it contradict itself? Hold against each other: numbers and counts in the abstract, text, tables, captions, conclusion and supplement; settings given twice; differences and percentages against the two values they come from; words such as "all", "largest", "both" against the table. Then list leftovers ([CITE], "Fig. XX"), figures, tables and sections named and not there or there and never named, abbreviations used and not explained, one word in two spellings, one thing under two names, sentences that stand twice. One line each, with both places and both versions.

It is a question of its own because someone who is also asked for comments on style or argument stops comparing. For a long paper let two readers do it, or one for each half with the tables in both. Do it before the text goes to somebody else, and again after their round. Then open each place: two counts may be counts of two things. On a published paper of 16 pages in which eleven slips had been planted, two such readers each named the ten that were contradictions or leftovers and more than twenty further places worth opening; a program that compares numbers and names had found seven.

The names are worth settling early in a short list, with what each covers and which ones it replaces, because two names make the reader look for two things and one name for two things hides a difference that matters. Choose words that a specialist outside the project would use, and replace by reading each place. Leave spelling, punctuation and other conventions until the content has settled.

What it does not look at: whether each figure was drawn from the same run as the numbers beside it. A figure can be right and belong to an earlier version.

## What goes where

The main text holds what the conclusion rests on and what speaks against it. The supplement holds what someone needs to check or repeat the work, and does not retell the paper. For a model that means what differs from the default, what varies between cases and what is held fixed, in words and not in variable names. How the settings were found, checked and filtered stays in the project's own files.

Highlights, cover letter, the statement on data and code, the roles of the authors and the statement on the use of AI: the journal's guide says which of them exist and how long they are. For how to write each, open the file `submission-package.md` among the references of the skill `nature-writing`, if you have it, and nothing else of that skill.

When the text has to get shorter, look first at the long passages that were added along the way, and at how the data were processed, which can move to the supplement and leave one sentence behind. The equations and the explanation the conclusion rests on stay.

Sensitivity tests are the usual place where a paper grows. For any single one the question is what it does to the reading: whether the reader would understand the conclusion the same way without it. When there are many results to place, read `core/main-text-discipline.md` of the skill `nature-shared`, if you have it, before you sort them. It has the kinds of result with a place for each and the checks against a text that grows with every revision; use its questions, and leave out the records it asks you to hand over. Say what moves, the ranking or the size, because that matters differently to someone choosing a region and to someone pricing one project. Tests that change one step and tests that change the baseline answer different doubts, so do not mix them in one list. A check of the model itself tells the reader how far to trust the results and says nothing about the world, so a few lines beside the assumptions usually do. It is a result of its own when the method is the question, or when others face the same choice and would decide differently for knowing it.

## Working on it with others

- A comment usually names one example of a fault, or shows what the text led someone to misunderstand. Look for the same fault in the whole section, and change no more than it requires.
- When you drop an idea, say so and say why. Authors find out later that a point has gone, and then trust the whole revision less. That you found no support yet is a reason to word it as open, not to delete it.
- Read the whole section again from the top after a round of changes. Added sentences often repeat what was there, answer a question the text no longer raises, or only defend against one reviewer. Before adding one, see whether a sentence already there can carry the point.

Do not fill a hole with an invented number, reason or reference. Leave a visible mark that says what is missing. Whether each reference exists and is cited correctly, and what the journal wants, are checked by other tools: the skill `citation-management` for the first, `journal-formats/` in `nature-shared` for journals of the Nature group, and the journal's own page for all others.

## Before you hand it over

- Can a reader who sees only the first sentences of the paragraphs follow the argument?
- Which sentences could be cut without anyone missing them, and which numbers without the reader losing the size of things?
- Does the paper do what the introduction says about each gap, and has every claim in the conclusion a result behind it?
- What did the earlier version say that this one no longer says?

These questions are for you. Hand over the text itself, and after it a short note: what you changed in meaning, what you cut, what the checker listed that you left as it is, and what the authors have to supply or decide.
