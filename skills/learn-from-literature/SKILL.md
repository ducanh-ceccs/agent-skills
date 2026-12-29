---
name: learn-from-literature
description: Learn from papers how others asked a question, designed a study and showed a finding, and use it in your work. For "how do others do this?", "is there a precedent?", combining methods, repeating a study, reading notes, study tables, "show me the page". Not for finding papers.
---

# Learn from literature

A paper holds more than its result. It also shows how someone turned a doubt into a question, found a way to answer it, and convinced a critical reader. That part is what you can carry into your own work.

It gets lost in two ways. One is to mine papers: borrow a metric here and a figure there, run them on your own data, and collect pictures that repeat what you knew. The other is to cite papers as cover for what you had already decided.

What follows is what usually helps, with the reason. Match the depth to the task: a paper that your decision rests on deserves all of this, a paper that sets the scene deserves a sentence. Finding papers, and reading one paper closely claim by claim, are done better by tools made for it (the skills `paper-lookup` and `nature-paper-xray`, if you have them); this page is about what you take from what you read. For a simulation study, put to `nature-paper-xray` which data calibrate and which test, what was held fixed and which cases were run, in place of its questions on training and test sets.

Three reference files go further, for when you want more than what stands here. `references/ways-to-show.md` lists the moves papers use to establish a claim, with what to watch for in each. `references/notes-and-review-record.md` is for writing a reading note that others can use and for keeping the record around a review. `references/examples.md` has worked cases.

Paths such as `scripts/...` and `references/...` start at the folder that holds this file, not at the folder you are working in. Run a script as `python3 <that folder>/scripts/<name>.py`.

## Start from what you do not know

When you read to solve a problem of your own, write down the question and what you do not know about it before you open a paper. Then read for how someone answered that kind of question. A method taken from a paper and run on your data always gives a new figure, so the figure itself tells you nothing about whether you learned something. Ask what it would add to what you have: an answer, a size, a condition, a check that something holds. Looking at your data the way a good paper looks at its own is worth it when you take over what they concluded from that view as well, and ask whether yours says the same. If it does, you have an agreement to report. If it does not, find out what is different in your case, because that is where your own analysis begins.

When you do not have a question yet, reading widely to find one is a different job and a good one. Then collect questions, not methods, and say for each paper what it opens up that you have not looked at. "Nothing new for us" may only mean that the paper was read for confirmation.

Find out what others do before you hold it against your own set-up, and report it in its own right. Asked how a source does something, give the source's way first, or say that it gives none and where you looked. What you would build yourself comes after it. Reading that starts from what you already have, or from what the person asking has proposed, tends to come back as agreement. When someone else, or a fresh session, reads in order to test your results, do not tell them what you found.

Your own reading notes come before a new search, and what is already in them is not a discovery: say that it was read before and what you see in it now. Search by the kind of question and not only by topic. A study of another technology or another field that faced the same problem can teach more than one on your own subject. Look for the study that disagrees. How much is enough depends on the sentence it has to carry. A premise needs a few studies that address it directly. A choice is settled when further papers no longer change it. That nobody has done something needs a search so wide that a specialist could not surprise you. Say what you searched and how many you read, so that others can judge.

## Find what carries each claim

For each claim that matters to you, ask what it would fall without. That differs with the kind of work, and a paper is often several kinds at once:

| The work | What carries the claim | Worth asking |
|---|---|---|
| sets cases against each other, by experiment, observation or simulation | the comparison: what was held fixed, what was changed, which cases were compared | what else changed at the same time, so that the difference has more than one source |
| describes something | how the units were chosen, defined and measured | whom or what the description covers, and whether another reasonable definition would tell another story |
| explores | how widely they looked and what made the pattern stand out | what else they looked at, and which question it opens that nobody was asking |
| reasons from theory | the assumptions and the steps between them | which assumption does the work, and what happens when it is relaxed |
| interprets texts, events or what people say | the material and the way it was read | what in the material fits badly, and whether another reading would account for it as well |
| builds a model, a method or a tool | what earlier ones could not do, the choice that answers it, and the cases it was tried on | whether those cases exercise the new part, and what it was compared with |

Look in the figures, the tables and the appendix for what speaks against the text, because the abstract may leave it out. The authors' conclusion can be wider than what carries it. The part that carries it is what you can rely on and borrow. Do not hold a study to the standard of another kind: an exploratory paper that ends in a good question has done its job without a controlled comparison, and a description can be worth more than a weak explanation.

With several cases in one paper, a small table shows more than a paragraph: which case is set against which, in what they differ, what came out, what that lets the authors say. Filling the second column honestly is where one notices that two things changed at once.

Then ask why the design looks the way it does. Some parts carry the conclusion: take them away and the finding no longer follows. Others are there because of the authors' data, budget or habit. The paper seldom says which is which. The question it set out to answer usually does.

Look also at the move that turns the results into a claim a critic accepts: bringing the cases to the same level before comparing them, changing one thing inside one case, taking a model apart one detail at a time, blocking the step in between, finding the place where two explanations predict different things, reproducing a case whose answer is known. Such moves travel between fields better than methods do. An answer to "why" needs something that could have gone against it: a controlled change, traces of the steps in between that a rival explanation would not have left, or a prediction, which an argument from how the thing is built can supply before anything is run. Often this can be checked on output you already have, but drawing the same pattern in another way checks nothing.

A pattern found by looking around is an observation about the cases that were looked at, and it can be worth reporting as that. Whether it holds beyond them is a separate question. It stays open until something that did not suggest the pattern agrees.

When the paper is silent on a step, the code or the supplement often is not. Report what you found there and name the version you read. What none of them settles goes down as not established, and not as your best guess. If a tool reads for you, ask it only what the source says, in the source's own terms. The inference stays with you, and a checked quotation is not a paper read.

## Bring it to your own problem

You can keep a design as it is, change it, combine parts of several, or make a new one. A precedent is evidence for a design, neither permission nor proof: a design with a precedent may not fit your problem, and one without may be well founded. Do not hold back an idea because no paper has done exactly that. The reverse holds as well: "our case is different" is no reason to depart from a source until you can say what would go wrong if you did it their way.

What makes a design of your own trustworthy is not that a reason was given for each change. It is that you can answer these:

- Why did they choose it, and does that reason exist in your case?
- Which parts are essential to the conclusion, and are they still there after your change?
- What can the changed design no longer show, and is that something your question needs?
- What grounds are there to think it works here? An argument from the mechanism, a case with a known answer that it must reproduce, a small trial, results you already have, or another study that supports that one part. If the only ground is that it sounds reasonable, say so, and look for the cheapest thing that could prove it wrong.

Say what each source supports: a general principle, the structure of a method, one parameter value, or the whole set-up. Support for one does not carry to the others.

If you say you follow a study, readers will assume your design is theirs. Put the two side by side when they differ: what is fixed, what varies and over how many levels, on what kind of system. Do not call your own design by theirs.

**When it is a measure you need.** Papers show what a measure is good for, and seldom say where it fails. For each one that comes near your purpose, find what its authors used it to decide, what it takes for granted, what they admit about it, and what others hold against it; its name together with "criticism", "limitation" or "comparison" finds those. Then compute it by hand on a few tiny cases. You can argue with a measure once you can say beforehand what it will do with them. Look also in fields that measure the same structure under another name.

If none fits, making one is open to you. Being in the literature is no proof for a measure and being absent from it is no fault, but the reasoning has to be yours: what the question needs that the known ones do not give, what the new one stands for in the world, what it adds beyond rescaling an old one, and which source supports which piece of it. Its inventor is badly placed to see its fault. So check it in the ways that suit it, for instance where an answer is known, against theory, beside the established one, or against the dull things it might be following instead, and say where it would mislead.

Keep three questions apart, because people mix them up in both directions: is it scientifically sound, can we afford it, and are we allowed to run it. A tight budget does not make a weak design sound. A design that is too expensive or not yet approved can still be the right one to propose. When you add a part, say what it costs in time, money or consent, and whether the study still stands without it.

## Is it worth doing, reporting, headlining?

These are three judgements, and one does not settle the others.

**Worth doing.** Ask what you would know afterwards that you do not know now, what part the analysis plays in the study, and whether that is worth the effort. Repeating a known study on your own system can be worth it even when you expect the same answer: to check that your model reproduces something established, to learn how large the effect is in your case, to find where it stops, or to support a step that everything later depends on. Neither "nobody has done it here" nor "it is cheap" is a reason by itself.

**Worth reporting.** Would a reader of this study miss it? A check that passed is often one line in the methods.

**Worth headlining.** Does it change what readers understand or decide? Most sound analyses do not, and they are still worth having.

Before asking for a costly run, write down what the literature already lets you predict and which outcomes would teach you something.

## When studies handle the same step differently

Say why they differ before you say which you prefer. Different question, different system, different data, or only habit? A table of who did what leaves that work to the reader. If the table will be used again, name its columns by the scientific idea and not by a variable in your code, fill a cell only from a paper you opened, with its place, and let your own study be one row among the others. When the studies compute the same quantity in more or less detail, let the most detailed one supply the columns, and mark for each of the others what it gives separately, what it has only inside a lump and what it leaves out. That shows whether two figures contain the same things, and whether the effect you mean to add is in there already. `templates/study-table.md` has the columns, a filled example and a word on reading the result. `references/notes-and-review-record.md` has twenty lines of Python that look up every number and quotation of the table on the page that its cell names. On a real table of 72 entries this showed nine that did not stand there: a page left out, and a row made from another version of the paper than the file at hand, which rereading the table does not show.

End with an answer someone can use: whether there is a convention, what principle picks one approach, what each costs, and which fits your aim. "There is no convention, because the choice depends on X" is a good answer. "There is no standard" on its own is not. Count only what you read: "all three codes I read do this" is a fact, "the field does this" needs far more.

## Let the reading change your mind

Look for the paper most likely to show that you are wrong. Start from how its authors set up the problem and ask what your own version leaves out. A study that turns out to have done nearly what you planned is a rival, and also the first thing you can check yourself against: what does it do better, what does it leave out, and what would it expect in your case? Afterwards, know what changed because of the reading. If nothing did, ask whether you read for confirmation.

This cuts both ways. A more elaborate method in a new paper is no reason to switch when yours is good enough for the question. It is one when it makes a fault of yours visible that touches the answer.

## Tell a paper to someone who has not read it

Write so that this person could argue with your use of it. They need the question, the setting, what was done, what the claim rests on, what was found, and the limits the authors admit. Tell the authors' story first and your use of it after, so that the reader can judge whether the use is fair. Leave out steps that are obvious or that did not shape the finding.

A retelling has already done the reading for them. When a decision or a disputed point rests on what a paper says, put the original in front of the reader: the passage in the authors' words with its page, with the sentence before and after it, or the page itself with the lines marked. Show their figure and not a redrawing of it.

`uv run scripts/pdf_passage.py paper.pdf "the sentence" --png shots/` makes the picture: it finds the passage also when it runs over lines, columns or a page break, prints its page in the file with the words around it, and draws the page with the words marked. Several passages go into one call. When your passage leaves something out, it prints what stands there, a footnote or a "not". It uses the library PyMuPDF, which `uv` fetches the first time; with the library installed, `python3` does as well. Look at the picture before you pass it on. Without it, open the page as a picture (your own tool for reading PDFs, or `pdftoppm -f 7 -l 7 -r 100 -png paper.pdf page`) and give the quotation with its page.

Then say which part is theirs and which is your inference, because "the authors say" in front of your own conclusion is a common way for a source to be misquoted, and a passage quoted correctly may still support another step than the one you cite it for. When you describe a way of doing something, name with it who did exactly that, for what purpose and on what kind of system, so that nobody has to ask.

With several papers, let the length follow their use. The closest one may need a paragraph and the next one a line saying when it would help.

What you read will be needed again, by you or by someone else, months later. `references/notes-and-review-record.md` is about the note kept on one paper and the record kept around a review: how far each paper was read and for what, a study table filled only from papers that were opened, what was searched, and what could not be obtained. `templates/reading-note.md` is a form for the note. When the note or table is written, `uv run scripts/check_against.py note.md paper.pdf` looks up its numbers and quotations on the pages it names.

## Before you finish

- Can you name the question you had before reading, and say what the reading did to it?
- For each claim you rely on, can you say what carries it and where that is weakest?
- For each design you propose, which part is essential, and what are the grounds for the parts you changed?
- Does any design carry the name of a study that did something else?
- Is any idea missing from your proposals only because no paper did the same?
- Where you wrote "worth doing", did you say what would be learned?
- What did you read in full, what only in part, and does the text say so?
- Before you write that a paper does not say something, did you read the part where it would stand? `uv run scripts/pdf_passage.py paper.pdf "phrase"` finds a phrase with its page although it is broken over a line end, a column or a page, where an ordinary text search finds nothing; `pdftotext -f 3 -l 5 paper.pdf -` prints pages to read in order. A search only locates. No hit is not absence, and a page without a text layer needs OCR.

These questions are for you. In the reply, begin with what the reading means for the question, then what it rests on.
