---
name: findings-from-results
description: Turn results into findings that hold up and that outsiders understand. Use this when results have just come in, when writing, framing, ranking or reviewing findings, takeaways, headlines, captions, discussion or conclusions, when a result is surprising or changes sign, when about to write "no difference" or "no effect", when explaining why cases differ, or when judging whether a result is robust or interesting - in any field, for experiments, observational data or simulation. Not for debugging code that has produced no scientific result yet, or for formatting tables.
---

# Findings from results

A result is what came out of the run. A finding is what someone else can now know: what happens, under which conditions, and why. Most of the work lies between the two, and it fails in two directions. One is to report numbers, or tell a smooth story, as if that were a finding. The other is to hedge and test until nothing is said. Each section below names both.

Match the depth to the request. A short question about one number deserves a direct answer, not the whole path. `references/examples.md` has worked cases from several fields; read it when writing or rewriting findings.

## Is it a finding?

Ask what a reader could believe or do differently after hearing this.

- **Built in.** If a model rule, a definition or the way the sample was drawn guarantees the pattern, it tests your code and tells nothing new about the world. Say so, then look at what remains once that part is accounted for.
- **Already known.** Something every specialist knows can explain a finding but should not headline one. A known result in a new figure is still a known result.
- **Expected.** A result that matches expectations still counts when the expectation was in doubt.

State the direction and the reason first. Numbers are evidence, and a finding survives when the numbers move but the sentence stays true. The exception is a question that asks how much or when. There the magnitude or the timing is the finding, and it has to hold up under the choices that could move it.

## Know how the number was made

Before interpreting a number, know its inputs, denominator, unit and version. Then ask what else the metric carries. A total or a percentage that depends on the baseline tells you about the baseline as much as about the thing you study, so it cannot by itself rank cases with different baselines.

Every comparison holds something equal. Say what, because equal size, equal cost and equal outcome answer different questions.

When a result is surprising, or conveniently pleasing, separate code error, data problem and real effect before you explain it. Repeating a simulation with new random draws does not reveal an error in its structure. Stop tracing once nothing further could change the conclusion.

## Explain why cases differ

Start from how the cases are built: what changed between them, and what that change should do. Following the transition from one case to the next often explains more than a list of separate cases. Tables side by side are not an argument.

When a result needs an argument, set out the premises that lead to what you expected, in order, each one something a critic could point at and dispute. Mark which are established, which are assumed, and which you added yourself. If the author has already written the steps, keep their points and order, and check for missing links. If the expectation was written after seeing the result, say so. This exposes hidden assumptions; a finding that is already plain does not need it.

Ask for another run or more data only when you can name a result that would change the sentence. When two explanations both fit, reasoning alone will not settle it, so say which test would.

## Let the verb carry how far the reason was tested

| What you have | How to write it |
|---|---|
| Something changed only that factor, and the outcome followed | "because", "reduces" |
| The two appear together and the reason is plausible | "goes with", "probably because" |
| A rival explanation fits as well | state what was observed; name both in the evidence |

Name the strongest rival explanation and what would tell the two apart. Put the test status in the evidence. Do not hang "but this has not been tested" on the end of the sentence. When a draft gives a reason nobody has tested, do not delete it, because that leaves a safe sentence that explains nothing. Let it into the finding sentence, with "probably", only if nothing you have points elsewhere. If your own evidence names a rival, or the source says the cause was not separated, keep the reason in the evidence, next to the test that would settle it. When the evidence is strong, say so without hedging. An observation with no known cause can still be worth reporting.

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

A finding is robust when the sentence stays true under the other choices a reasonable analyst could have made. Numbers will move; ask whether the claim does.

- Vary the choices most able to break it, include those that give an ugly answer, and leave out those nobody would defend.
- Say what the weakness of each choice is.
- A check the claim could not have failed adds nothing.
- The sentence must hold for every measure and case listed under it. If one of three measures agrees, name that measure.
- A few cases do not set a threshold. "Works in firms above 50 staff" is not shown by three firms with 60, 80 and 90 staff and one with 12; describe the firms.
- If it holds only under some choices, put that condition in the sentence. Do not report a pass rate, least of all across checks that measure different things.

## Write it for someone outside the project

Name a case by the trait that makes it behave the way it does, because a scenario label tells an outsider nothing. A new label for the old scenario is still a label: say why the trait produces the result. Define a coined term once, then use only the trait that matters to the sentence. Keep scenario names in tables where readers look things up.

Call something a type when it has appeared in more than one place and you can say what would exclude a case. Until then it is a candidate.

Write the finding as one plain sentence with a direction: what happens, under which conditions, and why. Allow one key number at most and move the rest to the evidence, with the limits. A limit the sentence would be false without belongs in the sentence as a condition.

Do not run every finding through one template; a set of identical sentences usually means the thinking was skipped. Leave the space blank for a result that was dropped or cannot yet be stated.

## Few findings, and the ones that matter

Many analyses usually hold a few findings. Merge results that say the same thing, even when they come from different metrics or figures, and keep two apart when their reasons differ. Rank by what would change a reader's view or decision, not by how striking the figure is. Useful background goes to the evidence.

When you start from someone else's list or draft, account for every item: kept, merged, corrected or dropped, and why. If an item is wrong and readers may already have heard it, correct it in the text.

Work from the team's own list where there is one. When you see something new, offer it as a proposal with its basis, and do not slip it in as if it were already agreed.

## Beside earlier work, and what follows

Say how the finding relates to earlier work: same direction, different, or the same under new conditions, with the setting each source studied. Cite only what you have read far enough to describe, and do not call anything first or new before searching. Novelty is one kind of value; a careful replication, a boundary condition or a well-measured size is another.

Ask whether the claim would hold for any similar thing. If so, it is not yet about yours, and the useful comparison is with what people would use instead.

An implication must follow from the finding and name the decision that would change, for whom and in which direction. If no decision changes, leave it out.

## Read the finished text once more

- Which sentences only read out a result?
- Which reasons from the draft disappeared, and is each one at least in the evidence?
- Does any reason in a finding sentence clash with the limits written beside it?
- Does every "because", "drives" and "due to" have a test behind it?
- Does every "no effect", "unchanged" and "similar" have an interval behind it?
- Would someone outside the project understand each sentence without the scenario table?
- Did hedges pile up where the evidence is strong?

Tell the user which claims you weakened or dropped and why, and which one check would change the most.
