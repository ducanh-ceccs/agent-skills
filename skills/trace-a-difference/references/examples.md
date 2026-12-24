# Worked cases

All cases are invented.

## Two reports, one river (hydrology)

*Question:* "The agency says 41 million m³ a year, we get 47. Who is wrong?"

*First story that fits:* "Our rainfall data are newer." Plausible, and nobody had checked it.

*Opening both sides:* the agency counts October to September, we count the calendar year. Its gauge lies above a small tributary, ours below.

*Expectation for each:* the calendar should make little difference over ten years, up to 1 million either way. The tributary should push ours up by its own flow, about 5.

*Taking it apart:* on the agency's calendar our figure becomes 46.6. Without the tributary it becomes 41.9.

| Step | Our figure | Share of the gap |
|---|---|---|
| start | 47.0 | |
| same calendar | 46.6 | 0.4 |
| same place | 41.9 | 4.7 |
| not explained | | 0.9 |

*Answer:* "Neither. We measure below the tributary, which accounts for 4.7 of the 6. The calendar accounts for 0.4, and 0.9 is left, within what two gauges usually differ by. If the intake will stand below the junction, use ours; above it, use the agency's."

## A better version with worse numbers (epidemiology)

A repaired model shows 30 % more occupied hospital beds in winter. A colleague lists it as a problem to raise with the lead.

*What was expected?* The old version let patients leave hospital before they had recovered. Repairing that has to raise the number of occupied beds, and by as much as the stay gets longer.

*Check on something else it predicts:* the average stay rose from 4.7 to 6.1 days. That is 30 % longer, which is what 30 % more beds requires. The hospital register says 6.3.

So this is progress. What needs attention is what had been said from the old version. "Two extra wards are enough in January" no longer holds. "The peak comes in the third week" still does.

## Equal when it should not be (agriculture)

Yields for 2020 and 2021 come out identical in every field. 2021 was a drought year.

Nobody had complained, since the numbers looked stable. The input folder for 2021 was empty, and the program fell back to the last year it found. The code did this without giving a message.

*Next:* do other years fall back? One, 2016. *Does it matter?* The trend that was reported used 2016 and 2021. It has to be computed again.

## "It cannot be reproduced" (chemistry)

An assistant reports that the published dataset cannot be rebuilt because the folder with raw spectra is empty. A user who remembers seeing the files asks again. The listing had hidden files excluded from version control. They were there.

When a search finds nothing, first ask whether it could have found it.

## Walking from one side to the other (finance of a clinic)

Costs per patient rose from 200 to 300 between two versions of a budget model. Three things changed: wages, the number of patients (1,000 before, 800 now), and how rent is shared.

Changing one at a time, in the order wages, patients, rent: +24, +56, +20. In the opposite order: rent +16, patients +54, wages +30. With patients changed first it is +50, with patients changed last +60. Wages and rent weigh more when they are changed last, because they are then spread over fewer patients.

*Said plainly:* "The lower number of patients gives half or a little more, 50 to 60. Wages give 24 to 30 and rent 16 to 20, over all the orders in which one can count."

## Knowing when to stop (astronomy club)

Two programs differ by 0.02° in the position of a planet. After an hour the difference is down to 0.004°, which comes from two tables of the same constant.

The club's telescope has a field of view of 1°. The hour was already too long. One line is enough: "The programs agree to 0.02°, a fiftieth of the field of view, so the planet is in view whichever one we use. Tables of constants differ by about that much, and I did not trace it further."

## Small, and not harmless (payroll)

Two payroll programs differ by 40 euros on a monthly total of two million. No decision depends on 40 euros. But both read the same staff list and apply the same rules, so the difference should have been nothing at all.

By department it is 18,260 less in one care home and 18,300 more in the other. Eight people had moved between the homes in the middle of the month, and the new program books the whole month to the second home. The two errors nearly cancel in the total. They do not cancel for the two funders, who each pay for one home, and next month thirty people move.

## Whose explanation is it? (ornithology)

"Your counts are higher because you also counted juveniles." The assistant had concluded this from the size of the numbers. The colleague had not counted juveniles and said so, with some irritation.

*Better:* "Our counts differ by 40 in June and hardly at all in March. That would fit if juveniles were included in one of them. Did you count them?"

## "Where does the 3 km come from?" (noise around an airport)

A report says that people within 3 km of the runway are affected.

*An answer that gives a path:* "From `params.yaml`, line 14."

*Walking back:* line 14 was filled from a table in an earlier report. That report cites a study of another airport. The study used 3 km because its microphones stood there. It did not find that the effect ends at that distance.

*The answer:* "The 3 km is a value we set. It goes back to a study in another city, where it was the distance to the microphones and not a limit of the effect. Nothing we have measured supports it for this airport. The number of people affected rests on it directly: with 2 km it is 4,100, with 4 km 11,600."

The kind of number matters more than the path. It was presented as a finding and was a setting.

## The script was there (weather record)

A file with hourly sunshine is used in three studies. The script `make_sunshine.py` is in the repository and reads the right data. "So it can be rebuilt."

Someone runs it. The result correlates at 0.99 with the file in use, and single hours differ by up to 15 %. Trying the versions of the library from that year gives the same difference each time. The file therefore came from something that was never saved, perhaps a local change to the script.

*Said:* "The method is right and the exact file cannot be rebuilt. For yearly sums the difference is below 1 %, so the first two studies stand. The third uses single hours and should be run again with the rebuilt file."

It was worth asking earlier what depends on it. Two of the three studies never needed the search.

## Did we decide that? (coastal survey)

The protocol says: "Decision of 4 March: coastal sites are excluded."

The notes of 4 March do not mention it. On 2 March the project lead had said that the coastal sites "may be a bit odd, have a look". The summary written that evening by an assistant turned this into an exclusion, and the protocol took the sentence over with the date of the next meeting.

*Said:* "I found no decision. There is a remark of 2 March asking for a look at these sites. Leaving them out changes the average by 6 %, so it is worth deciding."

## What rests on it? (hospital statistics)

Three wards had been counted twice. The input is repaired. Now walk forward:

| Made from it | State |
|---|---|
| table 2, figure 4 | made again |
| "every fifth bed is empty", summary | becomes "every seventh"; typed by hand, no program would have found it |
| ranking of the hospitals | holds |
| slide shown to the board on Monday | wrong; tell them |
| the decision to close ward C | relied on ward C's own numbers, which were right |

The last two lines are why one walks forward. The board does not see the repaired table.

## Try it as they would (survey package)

A colleague is to redraw the figures. The package holds data, code and a README. Copied into an empty folder, the code stops in the second line, looking for `/home/ana/lib`. The second try stops at a file with addresses that may not leave the house.

*After repair:* the path is gone, and the address file is replaced by a table with the distances computed from it, with a note that this step cannot be repeated outside. Figures 1 to 4 come out the same. Figure 5 needs a run of two days, so its numbers are included.
