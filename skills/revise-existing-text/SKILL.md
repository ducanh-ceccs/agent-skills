---
name: revise-existing-text
description: Correct, tighten or update a text whose argument stands, and know how far to go. For proofreading, an accepted paper, proofs, a co-author's draft, applying comments, new numbers in old sentences, one content in several files or languages, what a revision changed. Not for new texts or a new argument.
---

# Revise an existing text

A text that already exists has an owner, a stage and a request attached to it. The wording is seldom the hard part. The hard part is to know how much you were invited to change.

It goes wrong in two ways. One is to improve everything: forty sentences read better, two of them now mean something else, and the author has to check all forty although the editor asked for three. The other is to be so careful that a wrong number passes without a word.

What follows is what usually helps, with the reason. A typo needs none of it. Rules in the user's own environment about permission, tracked changes and publishing take precedence. `references/examples.md` has weak and better versions, for when you want to see one carried through.

Paths such as `scripts/...` and `references/...` start at the folder that holds this file, not at the folder you are working in. Run a script as `python3 <that folder>/scripts/<name>.py`.

**If the same content stands in more than one place,** such as a report and its slides, a summary, two languages, two people's copies, or a text that is already out, open `references/several-versions.md` first, also when only one of them was named in the request. The one you were told to follow may itself be behind its source.

## Find out what you were invited to do

- **Whose text is it, and who decides?** The person asking may be neither the author nor the one who approves. Leave alone the parts somebody else is still writing.
- **What stage is it in?** This gives a first idea of how far to go. A rough draft can be rebuilt. A draft in circulation usually keeps its argument and its order, unless the owner wants them reworked. A submitted text changes mainly where the reviewers or the partner asked. "Accepted" can mean two things. While a last revision is still open, what the referees asked for is done and every error you know of is put right, even if many numbers change, and the reply says so, because they judged other numbers. Final files and a proof change where the publisher asks and where something is wrong, and hardly anywhere else, since nobody will read the change before it is printed.
- **What was asked, in the original words?** Read the message, the checklist or the guideline before the first change, and the conversation around it when there is one. Two documents in the same package can need different things: one only has to be free of errors, the other has to persuade.

If the request and the stage pull apart, for example "make it better" on an accepted paper, say so before you start.

## Sort what you see before you touch it

| What you found | What to do with it |
|---|---|
| It is wrong: a fact, a number, a source, or a sentence that says something other than the author means | correct it visibly or raise it, at every stage and whoever wrote it |
| It claims more than its source shows | in a draft, keep what the source carries and word the rest as open; late in the process, raise it with the owner. Say so either way. Not having found support is no reason to delete the idea |
| A reader would stumble or miss something needed | fix it in a draft; late in the process, raise it and let the owner weigh it |
| The recipient requires another form: house style, a template, a length | do it, and only as far as the requirement goes |
| You would have written it differently | leave it |

Two questions settle most doubtful cases. Does this need to change at all, and what happens if it does not? Would the change alter what the sentence claims? A long list in which matters of meaning sit among commas and capitals hides the few things that matter, so lead with meaning.

A text that has been through many rounds carries traces of them: an answer to a comment no reader has seen, a label whose companions were cut, a count or a figure from an earlier version, a reference added in haste. Each sentence sounds fine, so look for one kind of trace at a time, through text, tables and figures.

When the request is to polish or tighten a draft, the wording is what you were invited to change. Work freely within the meaning, give back the clean text first, and list only the changes that touch the meaning.

When the owner asks for the argument or the structure to be rebuilt, you are writing and no longer correcting, even though the text exists. The smallest change is then the wrong aim. What still holds from this page is who decides, which parts belong to somebody else, and that the owner can see what was moved, added or dropped.

## Have a reason that can be opened

Every change rests on something the owner can look at: the request, a clause in the guideline, the source of the number. If you invoke a rule, find it and quote it. A rule you remember, or drew from one example, is a guess.

What looks like the other side's mistake may be their convention. See how they treat other texts of the same kind, or ask why they do it, before you object.

A lead's edit or a remark in a meeting shows what they are after. Work out the purpose and write the sentence that serves it. Copying the phrase they happened to use into every similar place makes the text mechanical, and words typed in a hurry are material, not finished text. In minutes and other records of what was said they stay as typed.

## Make the smallest change that solves it

Unless you were asked for more, keep the author's point, order, grouping and emphasis. Grouping often carries the idea, so a tidier arrangement can delete a thought without deleting a word. If you believe the structure is the problem, say so and propose it, and do not do it on the way.

Small does not mean timid. If a paragraph rests on a wrong premise, changing one word in it is not a repair.

When you translate, go sentence by sentence first and smooth afterwards. Terms, numbers, units, citations, conditions and the degree of certainty stay. Compare the two texts by hand at the end, since a word diff compares one language with itself; numbers and citations can still be counted on both sides with the lines at the end of this page. When a text lives in two languages, look up every later change in the other one.

In a proposal, an application or a contract, a verb is a promise. Ask who will deliver it, whether they can, and to whom the product belongs. Wording it down until nothing is promised is a mistake as well, because then the product is worth nothing to the reader.

Then read the whole paragraph, and any text that must agree with it, such as the form that goes with the proposal. Added words often repeat what stood two lines below, and a corrected term often survives somewhere else. After a pass against overclaiming, go once from the original to your version and ask what was cut too far.

## New numbers in old sentences

Results are computed again, and the text has to follow. The author has settled these sentences, so change the numbers and leave the rest, as long as the sentence still says the same thing. Rewriting them all makes everybody read the section as if it were new.

What needs your attention is the word next to the number. "A slight increase" was written for 4 % and now stands beside 19 %. "The largest share" may belong to another town. "All four", "twice", "remained below", an order of names, a figure mentioned for what it no longer shows: these do not change by themselves, and the sentence with the right number and the old word is the hardest error to see. Where the meaning did change, say so to the owner before the wording, since a conclusion further on may rest on it.

`git diff --no-index --word-diff -U0 before.md after.md` shows each new number in its sentence, so read the words around it: slightly, most, twice, largest, below. The abstract, the conclusion, captions and any second document that repeats the number need the same update. When the content also stands in slides, a summary, another language or somebody else's copy, open `references/several-versions.md`: which of them leads, what has to follow besides the number, how to join two copies that both went on, and what to do about a version that is already out.

## Show it so that the owner can decide

Let the owner see where something changed, from what, to what and why. Tracked changes do this, and so does a short table. For a Word file the skill `docx`, if you have it, writes real tracked changes and checks that none went in unmarked. For plain text, `git diff --no-index --word-diff old new` shows it word by word, and `latexdiff` does it for LaTeX. Changes of wording can be grouped, changes of meaning have to be seen one by one. Keep apart what you changed, what you propose, and what you noticed and left alone. Say what you deleted. When an edit leaves text elsewhere out of date, give the place, the words there now and the words you propose, and bring what is still open into the next round. Do not present something as new that was already there. When the text you check is itself a revision, say of each remark whether the sentence is new, changed or old, since the old ones may have been through review already.

When the owner turns a change down, drop it everywhere it occurs, including the places that followed from it, and drop only that. "You changed my column headings" asks for the headings back and not for the whole table as it was. If you cannot tell how far an objection reaches, name what you will restore and what you will keep.

## Answer questions and comments about the text

A full reply to the reviewers of a paper, with a letter and a marked manuscript, is a job of its own: open the skill `nature-response` for it, if you have it. The journal decides how many files the reply has. For a few comments leave out the tracker, the statuses and the cover letter, and mark in the letter every change that is not in the manuscript yet.

For a single comment, be able to say what is being asked, what is wrong if anything is, and in which version: the one submitted, the proof, or your own reply. A comment can rest on a wrong premise that the text itself invited; then make the text clearer. Do not add questions or corrections of your own to a reply that goes out in someone else's name. Tell the owner separately, and let them choose whether to raise it.

## Before you hand it over

- Can you point to the request, requirement or error behind each change? Which ones are there only because you like them better?
- Does any changed sentence claim more, less or something else than before? The author will not reread all of them, and neither did you.
- Would the author still recognise their own argument and arrangement?
- Did you say plainly what is wrong, also where the author is senior?

Two looks at the differences do what rereading does badly:

```bash
git diff --no-index --word-diff -U0 before.md after.md                              # every changed word in its sentence; Word files first through markitdown
git diff --no-index --word-diff=porcelain -U0 before.md after.md | grep '^-' | tail -n +2    # only what is gone; its first line is the file name
```

Go through the second list for each "not", "may", "only", "about", number and citation that is gone, and find where it went: a "not" disappears easily, however well the new sentence reads. A paragraph that moved shows as gone and new. A clean result does not show that the meaning survived.

Many replacements at once go wrong in two quiet ways: one matches nothing, and one also hits a place nobody looked at. Claude Code's edit tool refuses both. Codex refuses only a text that is missing; of several matches it takes the first, so give it the lines around the place. In a script of your own, count first and write only when every old text stands there exactly as often as expected (`assert all(text.count(old) == n for old, new, n in edits)`).

For a LaTeX paper in several files, run `latexpand main.tex > whole.tex` on both versions first; it leaves `\subfile` as it stands, so look for that word in `whole.tex`.

Neither looks at the sentences you did not touch, and there an old number or a "for this reason" whose reason was cut stays behind. A program from another project does (`academic-writing-skills`, MIT). Ask before fetching it the first time, and take the version that was tried:

```bash
d=~/.local/share/academic-writing-skills
[ -d "$d" ] || { git clone -q https://github.com/WenyuChiou/academic-writing-skills "$d" && git -C "$d" checkout -q 1878310b5fa51afabdcd1757154852a4f3e8b8cd; }
python3 "$d/skills/academic-writing-skills/scripts/audit_revision_coherence.py" compare before.md after.md
```

Read the lines marked COHER first, and then its list of passages to reread as well, since a stale number may stand only there. On two versions of a well-known published paper its first line was a result that the last version still gives with the old number. Without it, take each number that is gone or fewer than before, and search the new text for the place that is left.

These questions are for you. In your reply, say which of these checks you ran and what they returned, and give the number and kind of changes, the few that affect meaning first, and what you saw and did not touch.
