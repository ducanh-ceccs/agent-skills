---
name: revise-existing-text
description: Correct, tighten or comment on an existing text whose argument is meant to stand, such as a submitted or accepted manuscript, proofs and author queries, a co-author's draft, a shared proposal or form, or a document your lead has commented on. Use this when someone asks to proofread, tighten, clean up or apply comments to such a text. It settles how far to change it, what to leave alone and how to show it. Not for a new text, rebuilding an argument or structure from the ground up, judging the science, removing AI-sounding style, or a response letter to reviewers.
---

# Revise an existing text

A text that already exists has an owner, a stage and a request attached to it. The wording is seldom the hard part. The hard part is to know how much you were invited to change.

It goes wrong in two ways. One is to improve everything: forty sentences read better, two of them now mean something else, and the author has to check all forty although the editor asked for three. The other is to be so careful that a wrong number passes without a word.

What follows is what usually helps, with the reason. A typo needs none of it. Rules in the user's own environment about permission, tracked changes and publishing take precedence. `references/examples.md` has weak and better versions, for when you want to see one carried through.

Paths such as `scripts/...` and `references/...` start at the folder that holds this file, not at the folder you are working in. Run a script as `python3 <that folder>/scripts/<name>.py`.

## Find out what you were invited to do

- **Whose text is it, and who decides?** The person asking may be neither the author nor the one who approves. Leave alone the parts somebody else is still writing.
- **What stage is it in?** This gives a first idea of how far to go. A rough draft can be rebuilt. A draft in circulation usually keeps its argument and its order, unless the owner wants them reworked. A submitted text changes mainly where the reviewers or the partner asked. An accepted text or a proof changes where the publisher asks and where something is wrong, and hardly anywhere else.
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

A lead's edit or a remark in a meeting shows what they are after. Work out the purpose and write the sentence that serves it. Copying the phrase they happened to use into every similar place makes the text mechanical, and words typed in a hurry are material, not finished text.

## Make the smallest change that solves it

Unless you were asked for more, keep the author's point, order, grouping and emphasis. Grouping often carries the idea, so a tidier arrangement can delete a thought without deleting a word. If you believe the structure is the problem, say so and propose it, and do not do it on the way.

Small does not mean timid. If a paragraph rests on a wrong premise, changing one word in it is not a repair.

In a proposal, an application or a contract, a verb is a promise. Ask who will deliver it, whether they can, and to whom the product belongs. Wording it down until nothing is promised is a mistake as well, because then the product is worth nothing to the reader.

Then read the whole paragraph, and any text that must agree with it, such as the form that goes with the proposal. Added words often repeat what stood two lines below, and a corrected term often survives somewhere else. After a pass against overclaiming, go once from the original to your version and ask what was cut too far.

## Show it so that the owner can decide

Let the owner see where something changed, from what, to what and why. Tracked changes do this, and so does a short table. For plain text, `git diff --no-index --word-diff old new` shows it word by word, and `latexdiff` does it for LaTeX. Changes of wording can be grouped, changes of meaning have to be seen one by one. Keep apart what you changed, what you propose, and what you noticed and left alone. Say what you deleted. Do not present something as new that was already there. When the text you check is itself a revision, say of each remark whether the sentence is new, changed or old, since the old ones may have been through review already.

When the owner turns a change down, drop it everywhere it occurs, including the places that followed from it.

## Answer questions and comments about the text

Before writing the answer, be able to say what is being asked, what is wrong if anything is, and in which version: the one submitted, the proof, or your own reply. Then answer that question, briefly, and say what was changed and where.

- A comment can rest on a wrong premise. Say so politely, with the source. Then ask whether the text invited the misreading. If it did, make it clearer; if not, leave it.
- Do not add questions or corrections of your own to a reply that goes out in someone else's name. Tell the owner separately, and let them choose whether to raise it.
- Do not write that something was done when it is only planned.

## Before you hand it over

- Can you point to the request, requirement or error behind each change? Which ones are there only because you like them better?
- Does any changed sentence claim more, less or something else than before? `python3 scripts/kept_facts.py before after` lists the numbers, citations and negations that are no longer the same in the two versions (Markdown, LaTeX, text, .docx). It shows where to look first. A clean result does not show that the meaning survived.
- Would the author still recognise their own argument and arrangement?
- Did you say plainly what is wrong, also where the author is senior?
- Does the paragraph around each change still read as one piece?

When you apply many replacements at once, `python3 scripts/apply_edits.py` takes them as a list and writes nothing unless each one fits exactly as often as expected, which catches the replacement that matched nothing and the one that also hit a place nobody looked at.

These questions are for you. In your reply, say which of these checks you ran and what they returned, and give the number and kind of changes, the few that affect meaning first, and what you saw and did not touch.
