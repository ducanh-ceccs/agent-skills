---
name: research-report
description: Write, restructure or review a research report, technical note or synthesis so that a reader can follow the argument and use it. Use this for a report on results or runs, a document that justifies changing a method, a comparison of two versions of a model or dataset, a literature synthesis, a public version of internal work, a comparison or decision table that others will read, or whenever several sources have to become one text, also when a draft reads like a work diary or a list of sources. Not for daily updates, meeting minutes, slides or journal manuscripts.
---

# Research report

A report lets someone who did not do the work follow the reasoning, check it and use it. It fails when it tells the work in the order it was done, or sets sources and figures side by side and leaves the reader to connect them. It also fails when it gives only the conclusions, so that nobody can see what was weighed.

What follows is what usually helps, with the reason. A one-page note needs little of it. Rules in the user's own environment about formats, permissions and required reviews take precedence.

`references/examples.md` has weak and better versions of the parts that most often go wrong, for when you want to see one carried through.

Paths such as `scripts/...` and `references/...` start at the folder that holds this file, not at the folder you are working in. Run a script as `python3 <that folder>/scripts/<name>.py`.

## Settle what the document is for

Three things first: who reads this, what they asked, and what they will do after reading. If the request came out of a discussion, go back to it and find the question in its original words. A draft can be right in every line and still not answer it.

The purpose decides the opening, the depth and what can go. Some common kinds, as a starting point for thinking and not as templates:

| Kind | The reader needs | It often goes wrong by |
|---|---|---|
| Results of a set of runs or experiments | what can be concluded, how firmly, what follows | stopping at the numbers and not asking why |
| Case for changing a method or an assumption | why a change is needed, whether this one is sound, what is gained and lost | starting from the new method and not from where the old one fails |
| Comparison of two versions of a model or dataset | what still holds, what changed and what caused it | treating the old version as the truth and the new one as the deviation |
| Literature synthesis | which approaches exist, why they differ, which to use | one paragraph per paper |
| Public or handover version | to understand and reuse it without knowing the history | keeping the diary, the internal names and the loose ends |
| Reply to comments | how each point was handled and where to see it | answering a nearby question, or mixing in internal notes |

## Find the argument before the outline

Write the answer to the reader's question in a sentence or two. Then write the questions that answer rests on. Those questions usually make better sections than the sources, the methods or the dates do. If you cannot write the answer yet, the report can still say what is known, what is not and what would settle it.

Read a long source in passages, and put what matters under its question before you read on; read in one go and written up at the end, the middle gets lost. For each question, gather across the sources: what supports the answer, what goes against it, what limits it, and what nobody has shown.

- When two sources disagree, look for a difference in conditions, definitions or versions before you call one of them wrong.
- Supply the step between two facts yourself. If the reader has to supply it, the synthesis has not been done. Say that the step is yours, and word it only as firmly as the facts allow.
- Keep apart what a source measured, what its authors concluded, and what you infer from it. A number taken from a source does not bring the authors' conclusion with it, and your inference must not read as theirs.
- A row of statements with one supporting paper each is not yet an argument. Each step has to lead to the next.
- Many analyses often hold a few points. Merge those that say the same thing, give the room to the ones that matter most for the reader's question, and let each point rest on all the evidence it has.

## Order it so that the reasoning shows

**When the document argues for a choice,** open with what the present way cannot do and the evidence for it. Say what would happen to the conclusions if nothing were changed, and show the weakness with evidence from outside your own case where there is any. That the numbers move is no reason in itself, because any change moves them. That an option is already built, or comes with the tool, is a practical reason and should be given as one.

Turn the weakness into the requirements a better way must meet. Compare the options against those requirements, choose, and judge your own result against the same list, including where it falls short and what it takes away from something else. The requirements tie the sections together: without them the options are a catalogue and the result has nothing to be measured by. Take them from the problem. If they are written to fit the option you already like, the comparison is for show.

**When it reports results,** the answer usually comes first, then the evidence, then the limits that change how to read it and what follows.

**When it compares versions,** separate what changed in the inputs, in the method and in the results, and say which differences can be traced to a cause and which only occurred together.

**When it is there to be looked things up in,** arrange it by what people will look for.

**When it opens with why the work was done,** start from the problem and not from the thing studied: why the problem matters, with a real event and its numbers, why it is harder now, the setting of this work, and then the thing studied as a candidate to be tested. "The measles cluster shows that vaccination records have to be checked with care, and the district is moving to clinics in schools, so what those clinics add has to be measured" leaves the question open. "The cluster happened, so school clinics are needed" has answered it before any result is shown.

Headings that say what a section shows let a reader follow the argument from the headings alone. Inside a section, give each paragraph one job: evidence, a mechanism, a distinction, a condition or a decision. One that does two is usually easier to follow as two.

Settle this order before you work on the wording. A sentence polished in a section that later moves or goes was polished for nothing.

## Keep the reasons, drop the diary

An earlier attempt belongs in the text when its weakness is a reason for what you do now, or when a reader is bound to ask why you did not do it. One sentence is often enough. The order in which things happened, version names, and trials that led nowhere do not belong.

The opposite mistake is as common. "We use method C" with no word on what else was considered leaves a reviewer unable to judge the choice.

## Choose the evidence and its form

Give each claim the evidence that could most easily have gone against it, and show the result that does not fit along with those that do. Say what a percentage is a share of, and which version or configuration a number comes from. Let the wording carry how firm each statement is, so that measured, inferred and assumed do not sound alike.

Then pick the form that serves the reader at that point. A sentence will do for one number, a table for values people look up or compare across several traits. A figure can do several jobs: show a pattern that words would only list, let the reader check a claim against the data behind it, explain how a system or a method works, or carry the main result to someone who only leafs through. It need not say anything the text does not. The figure that shows what a sentence claims is often the reason the sentence is believed. What wastes space is a figure whose job you cannot name, or one that shows something other than the claim beside it: if the text claims a difference, put the two things side by side on the scale where they differ.

A check on the model, or a fault met and repaired on the way, is not a result. It takes a few lines under the assumptions or the sensitivity tests, and gets a figure only when it changes how a result is read. Set among the findings, it will be read as one.

When the form is a table that people will look things up in, compare options with or decide from, `references/tables.md` goes into what a row is, what a cell may hold and what belongs in a column of its own.

## Make it shorter without losing the point

First find out why it feels long. Often the points are not too many. The same thing is said in two places, the text explains what nobody asked, tells how the work went, or answers an objection nobody raised. Cut there first. Then merge points that rest on the same evidence, and move what only some readers need, such as secondary checks and full tables, to an appendix or a linked file, leaving behind the line that says what it shows.

Dropping a point that the argument or the reader needs is not shortening. Do it only when this reader has no use for the point, and say in your reply that you did. A condition without which a statement would be false stays with the statement.

Squeezing fails in the other direction. Every point is still there, in clipped phrases that only the author can unfold. Each point that stays keeps its purpose, what was found and what follows. If that needs two more lines, the lines are worth it.

Let sections differ in length with what they carry. A set of sections with the same shape and size usually means that the shape was filled in, not that the content asked for it. The same goes for a chain of "first, second, third" where the points are no sequence.

## One piece of work, several documents

The same work may feed a short update, a report, minutes and a paper. Let each do its own job. A comment on one is evidence about that reader and that purpose, so ask whether its reason holds for the others before you apply it there. Facts and degrees of certainty have to agree across all of them: when a conclusion changes in one, look for the places where the others repeat it.

## Go back to the sources once the draft exists

Leaving things out is part of the job. Losing them is not, and the writer seldom notices, because the draft reads well without them.

So make a separate pass that runs from the sources to the draft. Open each source again and note what it holds for this reader's question. That is often more than one conclusion, and it includes the conditions they hold under, results that go the other way, and what the source says it could not show. Take a long source section by section, because a list made from memory repeats what you already used. When you only shorten a text, the longer version is the source. Then look for each point in your text. What is missing was left out on purpose, because this reader does not need it, or it was lost and goes in. Look hardest at a source you used for a single number. Do the same for anything the person you write for has already chosen, such as an option, an example or a source: keep it, and offer a replacement as a suggestion. This matters most when you shorten, because their choices are easily cut along with yours.

When you rebuild a document, its earlier version is one of the sources. Note what worked in it, such as a table people read first, and check that it is still there. Unless you were asked only for a review, repair faults in the text itself and do not hand over a list of them. Earlier versions laid end to end are not a synthesis.

The usual check runs the other way, from the draft to the sources, to see whether each number and claim is right. It is needed as well, and it cannot find what is absent. `python3 scripts/in_source.py report.md --source notes.md --source data.csv` does the mechanical part: for each quotation and number in the draft it says whether it stands in a source as written, only after a named adjustment (line breaks, quote style, rounding), or not at all. Small numbers and years are found almost anywhere, and the output marks such matches as weak. When the draft writes decimals with a comma and the source with a point, say so with `--decimal-comma document`. A number that is found may still be the wrong number for its sentence, so read the ones that matter in place.

## Voice

Write as a colleague who knows the work: the judgement, the reason, the condition, then stop. Explain by the mechanism and not by a label. "Suits the evening rush" says little. The property that makes it suit, such as when it peaks or what it moves with, says why. Do not argue against an option nobody holds. Keep out of the text the instructions you were given and your reasons for the layout. For readers outside the project, replace internal names of runs, files, versions and findings with what they stand for.

A request to sound less like a machine is about how the text reads, and is no request for less content. If you are unsure of the tone, rewrite one passage and show it before you redo the rest.

A public version is not a thinner one. Taking out the working history leaves the method, the evidence, the comparison of options and the limits in place, since those are what an outsider needs to check and use the work. And a stiff formal frame, with set phrases announcing the aim and the structure, hides the reasoning as well as a diary does.

## Read the finished text once more

- For a text that much rests on: what does a fresh reader, given only the document, take to be its message, and what do they ask?
- Does the opening answer what this reader asked, in their terms?
- Do the headings alone carry the argument?
- Is there a paragraph that belongs to one source and could be dropped without breaking the argument?
- Where does the reader have to supply a step?
- For a choice: was the result judged against the requirements stated at the start, also where it falls short, and does each option that was passed over appear with its best argument?
- Which sentences exist only because something was done, and not because the reader needs it?
- Which conclusions in the sources are not in the text, and did you decide that for each?

`python3 scripts/prose_check.py report.md` finds what reading skips: placeholders left behind, table rows with a missing cell, links to files that are not there, a section that outgrew the rest. It takes your own list of unwanted characters and phrases.

These questions are for you. In your reply, say which checks you ran and what they returned, and mention what the reader of the report would not see and the person who asked should know: a conclusion you left out, a step that is yours, something you could not check.
