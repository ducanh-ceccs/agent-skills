---
name: research-report
description: Write, restructure or review a report, technical note or synthesis so that readers follow the argument. For results of runs, the case for changing a method, comparing two versions of a model, many sources into one text, or a draft like a diary. Not for updates, minutes or papers.
---

# Research report

A report lets someone who did not do the work follow the reasoning, check it and use it. It fails when it tells the work in the order it was done, or sets sources and figures side by side and leaves the reader to connect them. It also fails when it gives only the conclusions, so that nobody can see what was weighed.

What follows is what usually helps, with the reason. A one-page note needs little of it. Rules in the user's own environment about formats, permissions and required reviews take precedence.

Paths such as `scripts/...` and `references/...` start at the folder that holds this file, not at the folder you are working in. Run a script as `python3 <that folder>/scripts/<name>.py`.

| To see | Open |
|---|---|
| a weak draft and the report it became, with the request, the diary, the data and what was kept, merged and dropped | `references/worked-report/notes.md`, then `draft.md` and `rebuilt.md` beside it |
| outlines that carry an argument: changing a method, comparing two versions, results of a set of runs | `references/skeletons.md` |
| short weak and better versions of single passages | `references/examples.md` |
| a table that people will filter, compare or decide from | `references/tables.md` |

## Settle what the document is for

Three things first: who reads this, what they asked, and what they will do after reading. If the request came out of a discussion, go back to it and find the question in its original words. A draft can be right in every line and still not answer it.

The purpose decides the opening, the depth and what can go. Some common kinds, as a starting point for thinking and not as templates:

| Kind | The reader needs | It often goes wrong by |
|---|---|---|
| Results of a set of runs or experiments | what can be concluded, how firmly, what follows | stopping at the numbers and not asking why |
| Case for changing a method or an assumption | why a change is needed, whether this one is sound, what is gained and lost | starting from the new method and not from where the old one fails |
| Comparison of two versions of a model or dataset | what they can still say, what they cannot, and what caused it | listing how far each number moved, and treating the old version as the truth |
| Literature synthesis | which approaches exist, why they differ, which to use | one paragraph per paper and nothing that draws them together |
| Public or handover version | to understand and reuse it without knowing the history | keeping the diary, the internal names and the loose ends |
| Reply to comments | how each point was handled and where to see it | answering a nearby question, or mixing in internal notes |
| Full record that other texts are cut from | every result with its conditions and how it was got, and the background once | being shortened like a message, so that the next text has to be researched again |

## Find the argument before the outline

Write the answer to the reader's question in a sentence or two. Then write the questions that answer rests on. Those questions usually make better sections than the sources, the methods or the dates do. If you cannot write the answer yet, the report can still say what is known, what is not and what would settle it.

Read a long source in passages, and put what matters under its question before you read on. Read in one go and written up at the end, the middle gets lost. For each question, gather across the sources: what supports the answer, what goes against it, what limits it, and what nobody has shown.

- When two sources disagree, look for a difference in conditions, definitions or versions before you call one of them wrong.
- Supply the step between two facts yourself. If the reader has to supply it, the synthesis has not been done. Say that the step is yours, and word it only as firmly as the facts allow.
- Keep apart what a source measured, what its authors concluded, and what you infer from it. A number taken from a source does not bring the authors' conclusion with it, and your inference must not read as theirs.
- A row of statements with one supporting paper each is not yet an argument. Each step has to lead to the next.
- Many analyses often hold far fewer points. Sections that each tell one analysis with its own figure may come down to a handful of findings once you ask what they say together, and each finding then rests on several results and not on one. This is where most of the work of a results report lies, and shortening the sections does not do it.

## Order it so that the reasoning shows

**When the document argues for a choice,** say in a sentence what the method is there for, then what the present way cannot do, with the evidence. Say what would happen to the conclusions if nothing were changed, and show the weakness with evidence from outside your own case where there is any. That the numbers move is no reason in itself, because any change moves them. That an option is already built, or comes with the tool, is a practical reason and should be given as one.

Turn the weakness into the requirements a better way must meet. Compare the options against those requirements, choose, and judge your own result against the same list, including where it falls short and what it takes away from something else. The requirements tie the sections together: without them the options are a catalogue and the result has nothing to be measured by. Take them from the problem. If they are written to fit the option you already like, the comparison is for show. When the reader already agrees that something must change, one paragraph on the weakness is enough, and the room goes to the options.

**When it reports results,** the order follows from what the reader has to do with them. Somebody who asked a question gets the answer first, then the evidence, then the limits that change how to read it and what follows. Somebody who has to test or approve a finding is better led forwards: the aim, what is known, what one would therefore expect, what was run to see, what came out, what you take from it. Given the conclusion first, they have to work their way back to find what it stands on. When both kinds read it, the answer goes on top in a line or two and the chain follows.

**When it compares versions,** begin with the statements the reader has already made from the old one, and say for each whether it holds, changed and why, or cannot be told yet and what would tell. How far the numbers moved comes after that and only as far as it matters. Then separate what changed in the inputs, in the method and in the results, and say which differences can be traced to a cause and which only occurred together. If the reader is the one who has to approve the new version, or will compute with it, the numbers themselves are what they need, in a table.

**When it is there to be looked things up in,** arrange it by what people will look for.

Headings that say what a section shows let a reader follow the argument from the headings alone. Inside a section, give each paragraph one job: evidence, a mechanism, a distinction, a condition or a decision. One that does two is usually easier to follow as two.

Settle this order before you work on the wording. A sentence polished in a section that later moves or goes was polished for nothing.

## Keep the reasons, drop the diary

An earlier attempt belongs in the text when its weakness is a reason for what you do now, or when a reader is bound to ask why you did not do it. One sentence is often enough. The order in which things happened, version names, and trials that led nowhere do not belong. A mistake that was made and repaired belongs only if the reader has seen the wrong numbers.

The opposite mistake is as common. "We use method C" with no word on what else was considered leaves a reviewer unable to judge the choice.

## Choose the evidence and its form

Give each claim the evidence that could most easily have gone against it, and show the result that does not fit along with those that do. Say what a percentage is a share of, and which version or configuration a number comes from. Let the wording carry how firm each statement is, so that measured, inferred and assumed do not sound alike. A warning needs an object: "not checked" makes the reader ask what was not, so name it and say what it could change.

Then pick the form that serves the reader at that point. A sentence will do for one number, a table for values people look up or compare across several traits. A figure can do several jobs: show a pattern that words would only list, let the reader check a claim against the data behind it, explain how a system or a method works, or carry the main result to someone who only leafs through. It need not say anything the text does not. The figure that shows what a sentence claims is often the reason the sentence is believed. What wastes space is a figure whose job you cannot name, or one that shows something other than the claim beside it: if the text claims a difference, put the two things side by side on the scale where they differ.

How many runs there were, how they were checked and what was repaired tell the reader how far to trust the results. Among the findings they read as findings and push the real ones down the page. A few lines where the reader starts to wonder are enough, unless the reader asked about the model itself, and then they are the report.

## Make it shorter without losing the point

First find out why it feels long. Often the points are not too many. The same thing is said in two places, the text explains what nobody asked, tells how the work went, or answers an objection nobody raised. Cut there first. Then merge points that rest on the same evidence, and move what only some readers need, such as secondary checks and full tables, to an appendix or a linked file, leaving behind the line that says what it shows.

Dropping a point that the argument or the reader needs is not shortening. Do it only when this reader has no use for the point, and say in your reply that you did. A condition without which a statement would be false stays with the statement.

Squeezing fails in the other direction. Every point is still there, in clipped phrases that only the author can unfold. Each point that stays keeps its purpose, what was found and what follows. If that needs two more lines, the lines are worth it.

Let sections differ in length with what they carry. A set of sections with the same shape and size usually means that the shape was filled in, not that the content asked for it. It is different where readers compare the parts, such as options or findings of equal standing. There the same order in each helps, and a heading with nothing under it is left out. The same goes for a chain of "first, second, third" where the points are no sequence.

## One piece of work, several documents

The same work may feed a short update, a report, minutes and a paper. Let each do its own job. A comment on one is evidence about that reader and that purpose, so ask whether its reason holds for the others before you apply it there. "Shorter, only the two main topics" said of a daily note is no wish to cut the document in which the other topics are kept. Facts and degrees of certainty have to agree across all of them: when a conclusion changes in one, look for the places where the others repeat it.

## Go back to the sources once the draft exists

Leaving things out is part of the job. Losing them is not, and the writer seldom notices, because the draft reads well without them.

So make a separate pass that runs from the sources to the draft. Open each source again and note what it holds for this reader's question. That is often more than one conclusion, and it includes the conditions they hold under, results that go the other way, what somebody noticed and could not explain, and what the source says it could not show. Take a long source section by section, because a list made from memory repeats what you already used. When you only shorten a text, the longer version is the source. Then look for each point in your text. What is missing was left out on purpose, because this reader does not need it, or it was lost and goes in. Look hardest at a source you used for a single number. Do the same for anything the person you write for has already chosen, such as an option, an example or a source: keep it, and offer a replacement as a suggestion. Their choices are easily cut along with yours.

When you rebuild a document, its earlier version is one of the sources. Note what worked in it, such as a table people read first, and check that it is still there. Unless you were asked only for a review, repair faults in the text itself and do not hand over a list of them. Earlier versions laid end to end are not a synthesis.

The usual check runs the other way, from the draft to the sources, to see whether each number and claim is right. It is needed as well, and it cannot find what is absent.

The mechanical part of it is short enough to write down here. It takes Markdown, text, Word, Excel, PDF and CSV; `markitdown` turns them into text (`uvx 'markitdown[all]'` when it is not installed):

```python
import re, subprocess, sys, unicodedata                            # python3 in_sources.py report.docx results.xlsx notes.md paper.pdf
def text(f): return open(f, encoding="utf-8").read() if f.endswith((".md", ".txt", ".csv", ".tex")) else subprocess.run(["markitdown", f], capture_output=True, text=True).stdout
def plain(s): return re.sub(r"(?<!\d)[.,]|[.,](?!\d)|[^\w.,]|_", "", unicodedata.normalize("NFKC", s).lower())
NUMBER = r"\d[\d.,]*\d|\d"
sources = {f: text(f) for f in sys.argv[2:]}
flat = {f: plain(t) for f, t in sources.items()}
def ways(n): return {n.replace(",", ""), n.replace(".", "").replace(",", ".")}             # 1,234.5 or 1.234,5
numbers = {w for t in sources.values() for n in re.findall(NUMBER, t) for w in ways(n)}
for i, line in enumerate(text(sys.argv[1]).splitlines(), 1):
    for q in re.findall(r'["\u201c\u00ab]([^"\u201d\u00bb]{20,})["\u201d\u00bb]', line):
        print(i, "quotation", next((f for f in flat if plain(q) in flat[f]), "NOT FOUND"), q[:80])
    for n in re.findall(NUMBER, line):
        if not ways(n) & numbers:
            print(i, "number NOT FOUND", n, "|", line.strip()[:80])
```

A number listed as not found is either computed by you, in which case say from what, or wrong. The reverse proves little: small numbers and years stand almost anywhere, and a number that is there may be the wrong one for its sentence, so read the ones that matter in place.

Where a decision rests on the text, give it and the raw files, and nothing else, to a reader who did not write it: a fresh session or a sub-agent. Ask of each number that carries a claim: from which file and cell is it, is it a mean or the best case, do the compared cases share their settings, is the stated difference what the two values give, does the caption fit, does the wording reach further than the cases that were run? A program finds none of these. (After `paper-claim-audit` in ARIS, which sends the text to a second provider; here it stays on the machine.)

## Voice

Write as a colleague who knows the work: the judgement, the reason, the condition, then stop. Explain by the mechanism and not by a label. "Suits the evening rush" says little. The property that makes it suit, such as when it peaks or what it moves with, says why. Do not argue against an option nobody holds. Keep out of the text the instructions you were given and your reasons for the layout. For readers outside the project, replace internal names of runs, files, versions and findings with what they stand for.

A request to sound less like a machine is about how the text reads, and is no request for less content or fewer tables. The skill `humanizer`, if you have it, knows the patterns. Use it for form only: a "may" that marks something untested stays, and so does a contrast that corrects what readers believe. Compare the numbers, the "not" and the "may" of the two versions afterwards, because a smoother sentence loses them easily (`git diff --no-index --word-diff before.md after.md` shows every changed word). If you are unsure of the tone, rewrite one passage and show it before you redo the rest.

A public version is not a thinner one. Taking out the working history leaves the method, the evidence, the comparison of options and the limits in place, since those are what an outsider needs to check and use the work. And a stiff formal frame, with set phrases announcing the aim and the structure, hides the reasoning as well as a diary does. Drafts often go from the one straight into the other.

## Read the finished text once more

- For a text that much rests on: what does a fresh reader, given only the document, take to be its message, and what do they ask?
- Does the opening answer what this reader asked, in their terms?
- Is there a paragraph that belongs to one source and could be dropped without breaking the argument?
- Where does the reader have to supply a step?
- For a choice: was the result judged against the requirements stated at the start, also where it falls short, and does each option that was passed over appear with its best argument?
- Which conclusions in the sources are not in the text, and did you decide that for each?

What reading skips in a Markdown file, two programs and a search find:

```bash
npx markdownlint-cli2 --config rules.markdownlint-cli2.jsonc report.md      # rows with a missing cell, headings that jump or repeat
lychee --offline --include-fragments report.md                              # links to files and headings that are not there
grep -nE 'TBD|TODO|XXX|\?\?\?|lorem ipsum|citation needed' report.md         # what was left behind; add your own unwanted words
```

`rules.markdownlint-cli2.jsonc` holds `{"config": {"default": false, "MD001": true, "MD024": true, "MD051": true, "MD056": true}}`, without which it also judges line length and spacing. `lychee` is one file from its [release page](https://github.com/lycheeverse/lychee/releases). Neither is a reason to install anything for one report: without them, render the file and look at its tables and links.

These questions are for you. In your reply, say which checks you ran and what they returned, and mention what the reader of the report would not see and the person who asked should know: a conclusion you left out, a step that is yours, something you could not check.
