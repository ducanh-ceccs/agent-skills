# Nine figures, drawn twice

Each picture shows one invented dataset drawn in the way that comes to mind first, and again after asking what the viewer should be able to see. The numbers are the same on both sides. Open the pair that resembles your case; the pictures are in `assets/gallery/`, and `make_gallery.py` beside them holds the plotting code, one function for each.

| Your figure | Open |
|---|---|
| The groups look equal, yet people who know them say they are not | `sleep.png` |
| Two clouds or boxes overlap, and the same units are in both | `paired.png` |
| A change in per cent makes the smallest case the winner | `origin.png` |
| An average that nobody can explain | `ferry.png` |
| Do two things happen together? | `together.png` |
| A map with large areas in the darkest colour | `cutscale.png` |
| A line that dives, or falls at the end | `zeros.png` |
| "Too much in it" | `crowded.png` |
| "Fine, but why?" | `reason.png` |

## What is one mark? (`sleep.png`)

*Hidden before:* both groups sleep 7.3 hours, so the two bars are equal, and whoever stops there reports that shift work costs no sleep. *Seen now:* one unbroken block each night against three to five pieces scattered over the day. The answer was in what the mean had put together, so no other chart of the two means could show it. *Lost:* the mean and its spread are no longer on the picture, so the title or the text has to give them. With three hundred people the rows would have to be a sample, and the caption would say how it was drawn.

## Each against itself (`paired.png`)

*Hidden before:* shops differ from each other by about ten kilos, and the new rule changes each by about two. The whiskers show how shops differ and say nothing about the rule. *Seen now:* 45 of 48 shops throw away less. *Lost:* that two kilos is five per cent of what they throw away, and which shops these are. Two traps. Without the same units on both sides the right-hand view does not exist, and pairing by row number invents it. And plotting the change against the value it started from shows a slope even in pure noise, because a high start is partly luck; use the mean of the two for the horizontal axis.

## A change and where it started (`origin.png`)

*Hidden before:* seven of ten bars point up, the longest belongs to Mill Lane, and the network seems to grow. *Seen now:* Mill Lane gained eight hundred visits, Central lost nine thousand, and the total fell. One branch carries the story, and the others stay in grey so that it can be compared with them. *Lost:* the relative change, which is the right question for the librarian of Mill Lane. If both readers matter, print both numbers beside the marks.

## One case, on one time axis (`ferry.png`)

*Hidden before:* Friday looks like an ordinary day, 15 or 16 minutes. *Seen now:* on one Friday the 16:30 boat did not sail. The next two were already filled by the cars arriving for them, so it took four full boats to clear the quay, and nearly a third of the cars waited longer than the half hour between boats. The limit, the state and the outcome stand under each other on one clock, and the order in which they move is the explanation. The other Fridays, thin and grey, show that this one was picked because it went wrong and is not typical. *Lost:* how often this happens. One case explains; a count over all days has to follow.

## The axis the question asks for (`together.png`)

*Hidden before:* all the data are there, and the viewer has to carry the shape of one table over to the other. *Seen now:* in four regions the birds come with the insects, and in the uplands three weeks late. The question was about being at the same time, so time is what the two must share, and the height can be scaled away. *Lost:* how many insects and how many birds. Two scales in one frame mislead when the question is which of the two is larger. Here nobody asks that, and the heading says what the height is.

## Made by the drawing: the colour scale (`cutscale.png`)

*Hidden before:* the colours stop at 38 and the data go to 156, so a tenth of the map is equally black. It looks like one long polluted belt. *Seen now:* one hot spot, more than three times as high as anything in the rest of the belt. *Lost:* the mild differences outside, which the short scale showed well. That is why scales are cut, and it can be right to do so. Then the colour bar gets a pointed end and the caption the true maximum. `scripts/figure_check.py` reports such a cut, which cannot be seen in the picture itself.

## Made by the drawing: zeros and an unfinished month (`zeros.png`)

*Hidden before:* the spring seems to run dry twice. The first time the meter was broken and the table held zeros. The second time the month was nine days old. *Seen now:* a gap that says why it is one, and a mean per day, in which a month that has just begun can be compared with a full one. *Lost:* the monthly total, which whoever orders the pumps may need. A last point that is not finished stays marked as such, because even its daily mean rests on nine days.

## Rearranged, not emptied (`crowded.png`)

*Hidden before:* 180 numbers, a stack in each bar, colour for the kind and a pattern for the ward. "Too much in it" is the usual complaint, and the usual answer is to drop wards or kinds. *Seen now:* the same 180 numbers, none removed. Wards are rows, kinds are columns, every bar starts at zero, and a narrow panel holds the totals. From July on, falls out of bed on the stroke ward are four times as frequent. *Lost:* the monthly total of a ward over all kinds has to be added up by eye. If that is the question, stack the kinds and give up the comparison between them.

## Why, and not only what (`reason.png`)

*Hidden before:* five hospitals turn patients away, some a little more than others, and the reader supplies a reason. *Seen now:* the same bars, cut by reason. Northside and Riverside have beds and nobody to staff them, St Anne and Hill Road have no beds, so the same remedy cannot suit all. *Lost:* nothing here, but the second part of each bar starts at a different place and is harder to compare; the number in it helps. The cut has to come from the records. If the split is a guess, draw the plain bars and write the guess in the text.

## A plan, filled in

For a figure that will carry a finding, a few lines written before the plotting code save several rounds. This is the plan behind `ferry.png`.

- **What the reader should notice:** one missing boat makes a queue that lasts two hours, because the next boats are full anyway.
- **What they believe before:** the Friday rush makes people wait.
- **Where the two part:** if the rush were the cause, the queue would grow on every Friday at the same hour. So other Fridays have to be in the picture.
- **One mark is:** one car, by the minute it arrived. The averages by weekday that already exist put some four thousand cars in one bar.
- **The view:** three rows under one clock, places on each boat, cars waiting, wait of each car.
- **The grey lines are:** the eleven other Fridays, which is how much this varies from week to week. No interval, since nothing here is estimated.
- **Already in the project:** the weekday averages. This figure does not repeat them; they stay in the table.
- **Rejected:** a scatter of queue against arrivals. All the data in it, and the order of events gone.
- **What would sink it:** a second Friday with all boats sailing and the same queue. Looked for among the eleven; there is none.
- **Asked of someone who has not seen the work:** "What happened here?" If the answer is "it was busy", the figure has failed, however clean it is.

Most figures need two or three of these lines. The two that change the drawing most often are what the reader believes before, and what one mark is.
