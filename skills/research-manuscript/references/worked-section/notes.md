# From the draft to the section: what was done and why

An invented study. `draft.md` is the first version, `table2.csv` its Table 2, `sources.md` what the four cited papers hold, `rebuilt.md` the version after the work. Read draft and rebuilt side by side first.

## Before writing: what does the paper say?

The draft holds the answer in pieces that it never puts together: one town gained 1.9 days and two gained 0.3, that town has no shop near the station, and breakdowns take about four times the share of its lost days. In a sentence: *a stand helps where a breakdown otherwise ends the ride.* Everything that stayed leads to this sentence, supports it or limits it.

## Introduction

| Draft | What was wrong | Rebuilt |
|---|---|---|
| One sentence for each study | the reader has to guess why each is there. [1] and [3] do another job and lack nothing | they are gone. [4] now gives the reason to expect an effect, and its limit: rain |
| "No study has examined repair stands" | not true. Opening [2] showed two stations with a pump, in a footnote on where they lie | the real gap, smaller and more interesting: nobody has looked where no shop is near |
| "Repair stands are a promising solution, and this paper therefore analyses them" | the answer stands before the question | stands are being installed, and what they do is not known |
| "We distinguish three notions of cycling day" | only one is used | gone. The one definition a result needs, *lost day*, stands in the methods, before the result that uses it |

## Results

The draft reads Table 2 aloud. The first sentence now says what is the case, and the numbers that stayed can each be held against another: before against after, one town against two, with a stand against without.

"Cycling increased slightly in all towns" was wrong twice. 1.9 days on 11.2 is a sixth, which is not slight. And in two towns the interval includes no change at all.

"The breakdown share is indicative and should not be read as the share of defective bicycles" says what a number is not. The definition of a lost day made the sentence unnecessary. The sentence about an earlier diary told the paper's own repair, and went.

That Arden has no shop near is an observation, so it stands in the results. That this is *why* it gained is a reason the study did not test, so it stands in the discussion with "seems".

## Discussion

The draft repeats the results and then names five kinds of user. The rebuilt one goes from what is now understood, to the decision that this changes (where to put a stand), to who takes it. One user is left, and the reader knows what they should do differently. "Planners may prefer" gave a motive to people nobody had asked.

The study that seemed to say the opposite [2] turned into support once its footnote was read.

## The two names, and the numbers

`python3 scripts/consistency.py draft.md table2.csv --names "repair stand|service station"`, run in the skill folder with the paths of these files, listed what reading had passed over: 2.1 days in the abstract against 1.9 in the text, a fourth town in the last paragraph of a study of three, and "service station" for "repair stand" in the discussion. Table 2 has 1.9. Run on a first version of the rebuilt text, it found that the number of commuters stood in the abstract and nowhere else.

## What the authors have to decide

These went into the note beside the text, not into it: whether the fourth town was dropped or is a slip, whether the difference between Arden and the stations without a stand can be given with an interval of its own, and whether [2] agrees with how its two stations are read here.
