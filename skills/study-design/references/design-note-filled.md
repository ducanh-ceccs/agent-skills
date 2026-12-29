# A design note, filled in

What `templates/design-note.md` looks like when it is done well, with the entry one often sees first beside it. The study, its people and its numbers are invented.

*The situation.* A city runs twelve public pools. In January it raised the water in two of them from 26 to 28 degrees, because older swimmers had asked for it. In September it decides about the other ten.

## The question, and why

*Often seen:* "Analyse the effect of water temperature on pool attendance."

Nobody could say which answer would change what.

*Better:* "Do people over 65 swim more often at 28 degrees than at 26, and by enough to pay for the heating? The pools department decides in September. It would follow at about one more visit a month for each older regular."

The last sentence does most of the work. It says how large a difference has to be seen, and so whether two pools can show it at all.

## Closest earlier work

*Often seen:* "Several studies show that older people prefer warm water (Novak 2015, Idris 2018)."

*Better:* "Novak 2015, read in full: 300 swimmers were asked what they like. It is about liking and not about coming. Idris 2018, abstract only: visits rose after a renovation that included warmer water, so there are two causes. In this project, the 2022 note on opening hours used the same gate data and found that school groups are let in by hand and are not counted. Not looked for: studies of therapy pools."

## The comparison

*Often seen:* "Visits before and after January in the two pools."

Many people start swimming in January anyway.

*Better:* "The change from February to June of last year to the same months of this year, in the two warm pools, against the same change in four pools of similar size that stayed at 26. The unit is the pool: two against four. Nine hundred swimmers in two pools are two cases of a warm pool and not nine hundred.

What a pool does by itself: over the last three years the yearly change differed between pools with a standard deviation of about 0.4 visits a month. For two pools against four this gives 0.4 x sqrt(1/2 + 1/4) = 0.35, so an estimate below about 0.7 cannot be told from an ordinary year, and a true effect of 1, which is what the city asks about, is seen in about eight cases of ten. Whether it is more or less than 1, or anything about half a visit, the design cannot say."

## What each case changes, and how each measure is computed

| Case | What it changes against the reference | What it keeps |
|---|---|---|
| Harbour | 28 degrees since 8 January | hours, prices, staff |
| North | 28 degrees since 8 January, and new changing rooms since 1 March | hours, prices |
| Mill, Park, East, Station | nothing | all; but Park has had a warm hour on Tuesdays for years |

Two rows gave themselves away while the table was written. North changes two things from March on, so only its February counts, and what it adds after that has two sources. From March there is one warm pool against four, 0.4 x sqrt(1 + 1/4) = 0.45, and the smallest difference that can be told from an ordinary year goes up from 0.7 to 0.9. And that is what an estimate has to reach. A true effect has to be about 1.25 to be seen eight times in ten, so from March on the one visit the city asks about is out of reach, and a third warm pool is needed if February does not settle it. Park already contains the effect one day a week, so its Tuesdays are left out.

| Measure | How it is computed | Over which cases, units or periods | What it leaves out |
|---|---|---|---|
| visits for each older regular | entries with a senior card, divided by the senior cards used at least once in the year before | each pool, each month | groups let in by hand; people who come for the first time |
| where the extra visits come from | the same cards, by the pool they used most in the year before | the two warm pools | people without a card |

By hand on three cards with 4, 0 and 5 visits: 9 / 3 = 3.0. The card with no visit stays in. Leaving it out would give 4.5, and the figure would rise when somebody stops coming.

*Often seen:* "number of senior visits". It rises when a swimming club moves over from another pool, and nobody swims more.

## Taken over, adapted, new

| Part of the design | From where | Changed how, and why |
|---|---|---|
| change against the change elsewhere | the usual comparison of differences, as in the 2022 note | months matched, because of holidays |
| visits for each regular | ours | the 2022 note counted visits; see the club above |

## Assumptions and limits

"Without the warm water, the two pools would have changed as the four did. That can be looked at for the three years before and cannot be shown for this one. The design says nothing about people who never came to a pool, about 30 degrees, or about winter."

## Rival explanations

| Explanation | What it predicts here | The result that would count against it | Where the rivals predict the same |
|---|---|---|---|
| warm water brings them more often | more visits by cards that used Harbour before | no change among those cards | all visits in Harbour |
| Lake, a pool outside the comparison, closed for repairs in March, and its swimmers went to Harbour | the extra visits are by Lake cards, from March | extra visits in February, or by Harbour cards | March to June, all visits |
| curiosity | a rise that is gone by May | a rise in June as large as in February | February alone |

*Often seen:* a list of the three explanations without the last two columns. It is the last column that decides what to look at: visits in total would have fitted all three.

## What each outcome would let us say

- As expected: "In one pool over five months, and in a second over one month, older regulars came about N times a month more than elsewhere. Most of it was by people who already swam there."
- The other way: "They did not come more often by as much as a visit a month. Warm water may still be kinder; it does not fill the pool."
- Cannot decide: the interval holds both zero and 1, or the two warm pools go opposite ways in February. Then a third warm pool in autumn is worth more than further months of the same two.
- A check fails: gate counts and hand counts differ by more than one visit in ten in the week when both are taken.

## Fixed now, and still open

Fixed: the four pools, the two measures, one visit a month as the size that matters. Open and reported as such: age groups within the over-65s, time of day.

## How the result will be checked

"The computation is first run on last year, when no pool had changed. It has to give about nothing."

## Changes after the first result

"12 May, after a first look at February and March: East was closed for two weeks in March and is left out for that month. Seen before the change: yes. With East in, the difference is 0.2 larger."

This entry is short and says the three things a reader will ask: what was changed, whether the result had been seen, and what the change did to it.
