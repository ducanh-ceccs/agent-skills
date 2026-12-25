# Worked cases

All cases are invented.

## Asking for approval too early (a public pool)

*First version:* "Please approve the trimmed window for indicator 7. Section 3.2 changes accordingly."

The reader knows neither the indicator nor the section and cannot say yes or no.

*Second version:* headings for current state, options, consequences, recommendation. Everything is there. The reader answers: "I still don't see what this solves."

*Third version:*

"We want to know whether the longer opening hours brought more visitors, and we compare this year with last year. Last year the pool was closed for repairs in March and April. So this year looks better whatever the opening hours did, like a shop that doubles its sales because it was shut every other week the year before.

In our data, visits are up 21 % over the whole year and 4 % over the ten months in which the pool was open both times.

The proposal is to compare those ten months only. We would then say nothing about spring. Shall I?"

Now the reader can decide, or object that spring is when the new hours matter most.

*What made the difference:* the original problem, one small comparison, and the real numbers that show how much it matters.

## "What does this figure show?" (city noise)

*Weak:* "It shows the L90 percentile by hour, from `noise_h.csv`, computed in `agg.py` with a rolling window." The reader has learned where it was made.

*Better:* "Each line is one street, and each point tells how loud it is there at its quietest, in that hour of the day. We took the level that is exceeded nine tenths of the time, so a single motorbike does not count. Look at the grey band on the left: between two and four in the morning five streets fall silent and the harbour road does not. That is the point of the figure. It does not say how loud the loudest moments are."

*The follow-up:* "Why nine tenths and not the average?" "Because one lorry an hour moves the average and leaves the quiet unchanged, and we were asked about sleep. The usual rule for noise at night is another measure, which counts the loud moments. I can put it beside this one."

## When words have failed twice (ferry timetable)

"The second pass uses the result of the first as a bound." "I don't get it." The same sentence comes back with the word "constraint" in it.

*Another means:* a table of one day.

| Boat | First pass: how many passengers at most? | Second pass: which boat goes when? |
|---|---|---|
| 8:00 | 120 | the large one |
| 9:00 | 40 | the small one |
| 10:00 | 45 | the small one, same crew |

"First we find out how many people have to be carried. Then we plan the boats, and the plan may not leave any of them on the quay. Doing both at once takes a day of computing. The price is that the first step does not know that a crew needs a break."

## Saying it back (grading, library fines)

*User:* "So we drop the lowest of the five marks, average the other four, add the project as one more mark, and round at the end. Right?"

*Weak:* "Exactly!" The third step is not what the rule does. *Also weak:* the whole procedure once more from the start.

*Better:* "Dropping, averaging and rounding are right. The project is different: it counts for 40 % of the grade and is not a fifth mark. For a pupil with 7.5 on average and a 5 for the project, your way gives 7.0 and the rule gives 6.5. That is why the two pupils you asked about ended up below the line."

*When theirs is the better one.* A user says: "So for each day late we add ten cents, and a closed day does not count. Right?"

*Weak:* "Almost. The program counts every day and then takes one seventh off." That corrects the user.

*Better, after looking:* "That is how it should be, and it is not what happens. The program takes one seventh off for Sundays and knows nothing of the week we were shut in August. 60 readers paid for those days. Shall I change it to your rule?" The plain account was the better description of what everybody wanted.

## "How is that different from ...?" (garden)

*User:* "How is this mulch different from compost?"

*Weak:* a paragraph on mulch, with its materials and its history.

*Better:* "Compost answers 'what do the plants eat?', mulch answers 'how do I keep the water in?'. The same leaves can be used for both: dug in they feed, spread on top they cover. For your tomatoes it matters in July, when the soil dries out and no amount of compost helps." First the question that each one answers, then where they part, then when it makes a difference.

## Same question, different need (building heating)

*"What is a buffer tank?"* from someone who will sign the order:

"The heat pump works best when it runs for a long time without stopping. The house wants a little heat, often. Without something in between, the pump would switch on and off forty times a day and wear out. The tank takes a big portion and gives it out in small ones. For your house that means 300 litres in the cellar and about four starts a day."

*"Which size, 300 or 500?"* from the same person a day later:

"300. The 500 would save about two starts a day and does not fit through the cellar door."

The second answer needs none of the first.

## A code that hid a misunderstanding (delivery routes)

"Plan M uses 9 % less fuel than plan K." The user nods. Two messages later it turns out that they took M for the route the drivers follow today. M was computed by a program.

*Better from the start:* "The route from the planning program, which knows the day's traffic in advance, uses 9 % less fuel than the drivers' own route." The user replies at once: "But nobody knows the traffic in advance." That is the discussion worth having.

## "Why is this in here?" (first-aid leaflet)

*User:* "Why does the nosebleed come up on every page?"

*Weak:* "It runs through the leaflet as an example. I can replace it by burns, sprains and insect bites, so that it is more varied." The user: "What does an example do on the page with the telephone numbers at all?"

*Better:* "On two of the seven pages it shows how the steps are used. On the other five I cannot find a use for it. It could go there, or stay if you want the pages to look alike. Which do you prefer?" The question got an answer first, from looking at the seven pages. The weak answer skipped it and went on to repair something nobody had called broken. Had the nosebleed been doing its work on every page, the answer would have been to say how, and to leave it.

## Look before you explain (laboratory)

*User:* "Why is the third sample at zero?"

*Weak:* an explanation of how zeros can occur in this method. It sounds good, and nobody has looked.

*Better:* look first. "The tube was not read. The file has an empty cell, and the script turned it into zero. The value is missing. Two more of the nine samples have the same problem, and together the three pulled the average down by a third. The corrected table is below."
