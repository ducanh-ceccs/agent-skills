# Checking that a lesson was understood

A lesson drawn from somebody's remarks can be wrong in ways that a matching quotation hides: the reason was supplied by the writer, the force is off, the condition got lost. The person who made the remarks can see it, if they are shown something they can judge quickly.

What you want to know in the end is whether the reason was understood well enough to do right in a situation nobody has spoken about. Two tools help with parts of that, and they answer different questions. Neither has foretelling the person's reactions as its goal.

| | Card | Blind test |
|---|---|---|
| Question | Is this lesson what you meant? | Which of these lessons are too wide, too weak or missing? |
| Who answers | the person, in a line per card | past reactions, without troubling the person |
| Worth it for | the few lessons that much will rest on | a guide or a set of skills others will work by |
| Cost | a few minutes of theirs | reading every moment yourself, and several model sessions |
| Weakness | people nod at a good sentence | many reactions have nothing to do with the lessons |

## Cards

`templates/lesson-card.md` has the form and a filled example. What makes a card useful is the choice of the three cases.

- **The case that departs from the words** shows that you hold the reason. "Take these two columns out" leads, for the same reason, to a column being added elsewhere.
- **The case where it must not be applied** shows that you hold the condition. If you cannot find one, the lesson is a slogan.
- **The prediction** is about something that has not come up, and names what they would do and why. Before you use one, ask what somebody would predict who knows only the literal words, and what somebody would predict who has never met this person. If all three agree, a yes confirms nothing. Look for the case where they part.

**When the lesson is about making something, show the thing.** Do a few pieces they have not touched, choose them where the lesson could be read in two ways, and put the deciding reason in one line under each: "No question here, because the hem says enough." They judge the pieces faster than any statement about them, and the line under each tells them whether you got there by their reason or by luck. The card is for lessons that cannot be shown like this, such as how to choose or when to stop.

Ask for one line back: "yes", or "no, because ...". The "because" is worth more than the yes, and it goes into the card in place of what it corrects. Do not send cards for what is plain. A person who gets ten of them will approve ten.

## Blind test

1. **Find moments.** The messages a person typed after a longer reply, in the session logs, or their comments in a document and marks on a draft. Keep for each what they were looking at, what they said, and leave the reaction out of what the predictor sees (`examples/front-desk/moments.json` shows the form). Leave out reactions that are quoted in the lessons or in the notes behind them, because those would test whether the text remembers its own examples.
2. **Choose.** This decides whether the test means anything. Keep a moment when
   - the message judges the work in front of them. Most messages do not. They ask for the next thing, or bring up something only the person knew;
   - at least one lesson makes a claim about it;
   - the part of the work they react to can be seen in the moment itself.

   Keep plain approvals too. Without them, "objects" is always a good guess. Take several kinds of work.
3. **Write the point.** For each moment say in a sentence what a prediction must contain to count, before any prediction exists. Otherwise you will find that nearly everything was nearly right.
4. **Predict twice.** Fresh sessions without your own rules and memory, once with the lessons and once without. Two or more sessions per arm, since a single one changes its mind from run to run.
5. **Score blind.** Let somebody or a small program copy all predictions into one list in random order, with the arm noted in a second file that stays closed until the scores are written: 2 for the point, 1 for the right thing with another demand, 0 for something else. If somebody else can score, better.
6. **Read the misses.** The totals are the least interesting part. For each moment ask:
   - Hit without the lessons: general sense was enough, and the lesson is not proved by it.
   - Hit with them and not without: the lesson carries something.
   - Hit less often with them: a lesson led away from what the person cares about. It is probably too wide. Find its condition.
   - Missed by both: open the moment. The lesson may be missing. It may be there in one sentence that nobody uses, because another one speaks louder. Or the message was no reaction to the work, and the moment should not have been chosen.

**Free prediction, not a choice among options.** Offering three possible reactions looks like an easier test and is a useless one. A real reaction sounds unlike two invented ones, and a reader without any lesson picks it out.

**What a poor result means.** That the lessons do not foretell this person's reactions, which is no fault by itself. Much of a reaction comes from things only the person knew that day. Whether the lessons improve the work is the question that counts, and it needs another test: a task they were not drawn from, done with and without them, and judged by what the work had to achieve.

**Look also for what speaks against.** For each lesson, search the same record for moments where the person did or approved the opposite. That finds the missing condition sooner than more examples that agree.

## What happened when it was tried

The method was tried on one person's messages from about four months, on lessons that had been drawn from the same person's remarks and written up as skills.

- 16 moments, two sessions per arm: 10 full hits of 32 with the lessons, 9 of 32 without. The lessons did not help to predict.
- 10 further moments drawn in random order, chosen less strictly: no full hit in either arm. Most of the messages were about things only the person knew. This is where the advice on choosing comes from.
- 12 of the 16 as a choice among three: 10 right without any lesson, 9 with. This is where the advice against options comes from.

The totals said only that the lessons and general sense could not be told apart. The misses said more. Two lessons turned out to be stated too widely: "labels mean nothing to the reader" was applied where nobody minded the labels, and "readable at a glance" led to praise for a figure from which the person missed half the categories. Two were missing altogether. A third kind was the most frequent: the right sentence stood in the text, and a louder one beside it won.

One person, one scorer who had also written the key, one model. Whether lessons corrected in this way predict better has not been tested.

A related method was published for comments in documents: Yoshida and others, "Feedback-to-Rubrics: Can We Learn Expert Criteria from Inline Comments?" (arXiv 2605.29857, 2026). They infer criteria from a reviewer's comments, let a model predict the comments, and refine the criteria where the two differ. Only its abstract was read for this page.
