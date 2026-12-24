---
name: findings-from-results
description: Turn results into findings that hold up and that outsiders understand. Use this when results have just come in, when writing, framing, ranking or reviewing findings, takeaways, headlines, captions, discussion or conclusions, when a result is surprising or changes sign, when about to write "no difference" or "no effect", when explaining why scenarios, groups or sites differ, or when judging whether a result is robust or interesting - in any field, for experiments, observational data or simulation. Not for planning a study, choosing a statistical test, debugging code that has produced no scientific result yet, or formatting tables.
---

# Findings from results

A result is what came out of the run. A finding is what someone else can now know from it: a phenomenon, a relation, a characteristic, the conditions under which something holds, or another piece of understanding that the evidence supports. Most of the work lies between the two, and it fails in two directions. One is to report or compare numbers, or tell a smooth story, as if that were a finding. The other is to hedge and test until nothing is said.

What follows is what usually helps, with the reason. Where a line would make this finding less true or less useful, set the line aside. Rules and required reviews in the user's own environment take precedence.

Match the depth to the request. A short question about one number deserves a direct answer, not the whole path. `references/examples.md` has worked cases from several fields, for when you want to see one carried through.

## Is it a finding?

Ask what a reader could understand, believe or do differently after hearing this.

- **Built in.** If a model rule, a definition or the way the sample was drawn guarantees the pattern, seeing it checks your code and is no evidence about the world. Say so, then look at what remains once that part is accounted for. In a model, an output that merely passes one input through is close to this.
- **Already known.** What specialists take as settled can explain a finding but seldom headlines one, unless your setting gave a real reason to doubt it. A known result in a new figure is still a known result. What stands out among your own results is often what the field knows already, so compare before you choose a headline.
- **Expected.** A result that matches expectations still counts when the expectation was in doubt.

Reading out a value, or setting one value against another, is still reporting the result. Specific values usually depend on the configuration and the assumptions of the study, so they serve mainly as evidence. Ask what they show about how the thing behaves: what happens, what goes with what, when it holds and when it stops. A finding of that kind usually survives when the values move.

This is about what the sentence says, not about whether it contains digits. "A is much higher than B" is usually the same comparison with the digits taken out. And when the question is how much or when, or when size decides whether the effect matters, the magnitude or the timing is itself the understanding. It then has to hold up under the choices that could move it.

Not every result has to become a finding. A description or a comparison is worth reporting as what it is, as context for a finding or evidence for one. Inflating it weakens the real findings, and dropping it takes away their support.

## Know how the number was made

Before interpreting a number, know its inputs, denominator, unit and version. Then ask what else the metric carries. A total or a percentage that depends on the baseline tells you about the baseline as much as about the thing you study. It can say how much there is in one case, but cannot by itself show where the thing works better. For that, look at the change per unit in cases that are otherwise alike.

Every comparison holds something equal. Say what, because equal size, equal cost and equal outcome answer different questions.

When a result is surprising, or conveniently pleasing, separate code error, data problem and real effect before you explain it. Repeating a simulation with new random draws does not reveal an error in its structure. Stop tracing once nothing further could change the conclusion or a size that readers will use. If you worked out a number or ran a check yourself, say so and how, so that the authors can repeat it or leave it out.

## Explain why cases differ

Start from how the cases are built: what changed between them, and what that change should do. Following the transition from one case to the next often explains more than a list of separate cases. Tables side by side are not an argument. Cases that differ in several things at once can show a pattern, but not which difference produced it.

When a result needs an argument, set out the premises that lead to what you expected, in order, each one something a critic could point at and dispute. Mark which are established, which are assumed, and which you added yourself. If the author has already written the steps, keep their points and order, and check for missing links. If the expectation was written after seeing the result, say so. This exposes hidden assumptions; a finding that is already plain does not need it.

Ask for another run or more data when some outcome would change the finding or how far it reaches. If every outcome leaves it as it is, do not ask. When two explanations both fit, reasoning alone will not settle it, so say which test would.

## Let the wording carry what was tested

An effect and its mechanism are two claims. Changing one factor shows that it has an effect in that setting. It does not show by which route. In a simulation both are statements about the model until something outside the model agrees.

| What you have | What it supports | Wording |
|---|---|---|
| Only this factor changed, by your hand, by lottery or by an event that changed nothing else, and the outcome moved | its effect, in the setting tried | "reduces", "lowers" |
| The step in between was also shown: blocking it removes the effect, or a full account of the flows traces the outcome to it | the mechanism | "because" |
| The explanation predicted something further that could have failed, it was checked and held, and the main rivals predict otherwise | a favoured explanation | "probably because" |
| Two things appear together, or the cases differ in many ways | an association | "goes with", "is higher where" |
| The explanation is plausible and nobody has tested it | a hypothesis | "one possible reason is", outside the finding sentence |

The wordings are examples; what counts is that a reader can tell the levels apart. That nothing contradicts an explanation is not support for it. The result it was made to explain counts for little, because it fits that one by construction. Ask what else it predicts, and look there.

Look for the reason, since readers will ask, but a finding does not need one. A clear pattern with its conditions is complete. Place an untested reason beside it, in the evidence or the discussion, named as a hypothesis, with the strongest rival and what would tell the two apart. Keep it out of the lines people quote, which are the finding sentence, the heading and the caption, and do not hang "but this has not been tested" on the end of the sentence. When a draft contains such a reason, move it there and do not delete it. Where the evidence is strong, say so without hedging.

## "No difference" needs its own evidence

Failing to find a difference is not finding that there is none.

| The interval | What you may say |
|---|---|
| includes differences big enough to matter, in either direction | the data cannot tell |
| excludes a benefit of the size claimed, but not harm | no benefit of that size |
| lies wholly inside a range too small to matter, set with a reason | no difference that matters |
| excludes zero but lies inside that range | a difference exists and is too small to matter |

One effect being significant and another not does not show that they differ; compare them directly. Count independent units, not rows: repeated measurements, shared random draws and neighbouring cells do not add evidence the way new cases do. Say what the interval covers, since an interval over random draws says nothing about other years, sites or model structures. A sentence that only describes what was run needs no test.

## Does it hold?

A finding is robust when the sentence stays true under the other choices a reasonable analyst could have made. Numbers will move; ask whether the claim does. Where the size is part of the claim, or decides what people will do with it, ask the same of the size. A claim that survives a choice does not show that the choice was sound: an assumption needs grounds of its own.

- Vary the choices most able to break it, include those that give an ugly answer, and leave out those nobody would defend.
- Say what the weakness of each choice is.
- A check the claim could not have failed adds nothing.
- The sentence should hold for every measure and case listed under it. If one of three measures agrees, name that measure.
- When two measures or two versions of the model disagree, explaining the gap is half the answer. Say which one speaks to your question and why, or that neither does.
- A few cases do not set a threshold. "Works in firms above 50 staff" is not shown by three firms with 60, 80 and 90 staff and one with 12; describe the firms.
- If it holds only under some choices, say which, and ask what kind of thing it depends on. Something in the world, such as the season, the place or the make-up of the system, belongs in the sentence as a condition and may be the more useful finding. Your own calibration, baseline or measure is a limit on the claim, unless the method is what you study. It tells readers how far to trust it, and it still goes into the sentence when the sentence would be false without it.
- A pass rate hides which choice breaks it, and means little across checks that measure different things.

## Write it for someone outside the project

Name a case by a trait an outsider can recognise, because a scenario label tells them nothing. A new name for the old scenario is still a label. Choose the trait you think matters to the result and check that it really separates this case from the others. In the sentence it is a description; it becomes a reason only with the evidence above. Define a coined term once. Keep scenario names in tables where readers look things up.

Call something a type when it has appeared in more than one place and you can say what would exclude a case. Until then it is a candidate.

One plain sentence usually serves best: what happens or how things relate, under which conditions, and the reason if it is supported. A number belongs in it when the reader needs that number to understand the point. The others go to the evidence, with the configuration they come from and the limits. A limit the sentence would be false without belongs in the sentence as a condition. A sentence that has grown to three clauses is often two findings, or carries its own evidence.

Do not run every finding through one template; a set of identical sentences usually means the thinking was skipped. Where a table has a row for a result that was dropped or cannot yet be stated, leave the finding blank and say why beside it.

## Few findings, and the ones that matter

Many analyses usually hold a few findings. Merge results that say the same thing, even when they come from different metrics or figures, and keep two apart when a reader would conclude or do something different from each. Rank by what would change a reader's understanding or decision, not by how striking the figure is. Useful background goes to the evidence.

When you start from someone else's list or draft, account for every item: kept, merged, corrected or dropped, and why. That includes comparisons, explanations and limits inside an item, which are easily lost in a rewrite. Give the account in your reply unless the text itself is meant to carry it. If readers may already have heard something wrong, correct it in the text. When new results overturn an earlier finding, say what fell: the pattern itself, or only its size, place or time. Those call for different corrections.

Work from the team's own list where there is one. When you see something new, offer it as a proposal with its basis, and do not slip it in as if it were already agreed.

## Beside earlier work, and what follows

Say how the finding relates to earlier work: same direction, different, or the same under new conditions, with the setting each source studied. Cite only what you have read far enough to describe, and do not call anything first or new before searching. Novelty is one kind of value; a careful replication, a boundary condition or a well-measured size is another.

When a claim is meant to be about your case in particular, ask whether it would hold for any similar thing. If it would, present it as the general point it is, or compare your case with what people would use instead.

An implication follows from the finding and says what changes, for whom and in which direction. That can be a decision, or how people understand, measure or model the thing. Do not attach a policy line to a finding that only adds understanding, and do not drop a finding because no decision waits for it.

## Read the finished text once more

- Which finding sentences only read out or compare values, with or without the digits? Say what the values show about how the thing behaves, or present the sentence as context or evidence.
- For each reason given: what was done that could have shown it wrong? If nothing was, is it named as a hypothesis and kept out of the finding sentence?
- Does any finding sentence clash with the limits written beside it?
- Does every "no effect", "unchanged" and "similar" have an interval behind it?
- Would someone outside the project understand each sentence without the scenario table?
- What did the draft or the sources say that your text no longer says, and would a reader miss it?
- Did hedges pile up where the evidence is strong? Can the text be shorter without losing a claim?

Tell the user which claims you weakened or dropped and why, what you added yourself, and which one check would change the most.
