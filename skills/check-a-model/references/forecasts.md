# A forecast, or a series that was filled in

For anything that says what will be, or what was where nobody measured: visitors, prices, demand, patients, gaps closed in a record, weather from a large model corrected to a station. Two questions get mixed. Is it good, and is it good for what comes next? A score answers the first at best. The second needs the use in front of you, so begin there.

## 1. Write down the moment of use

When is the number made, for how far ahead, for which places, what is known by then, and who does what with it? Then go through the inputs one by one and ask when each is known. A forecast made at six in the evening cannot contain tomorrow's highest temperature, today's count if the desk closes at eight, a figure that the office corrects a month later, or anything that exists only because the thing happened, such as a bed number for a patient who was admitted. The commonest slip is a running mean that includes the day it helps to forecast: `rolling(7).mean()` has to come after a `shift` that reaches back to the last day known at that moment. For tomorrow, asked this evening before today is counted, that is `shift(2)`; `shift(1)` still holds today.

Testing with the measured weather is legitimate when the question is how well the model turns weather into visitors. It is then a test of that step and not of the forecast (Hyndman and Athanasopoulos call the two *ex-post* and *ex-ante*). For the forecast, use the weather forecasts of those evenings.

When a leak has been found, every number of the old test is void, also the encouraging ones about the days that matter. Repair it, run the test again, and quote only the new one. In four invented records of the same clinic the repair raised the mean error by 9 to 15 %. The critical days caught in time fell by half in one of them and hardly moved in the others, so neither can be guessed from the other.

## 2. Make the test as hard as the use

| What it will be used for | Hide in the test | Too easy |
|---|---|---|
| tomorrow, next month | everything after a date, and move that date through at least one whole year (`TimeSeriesSplit(gap=...)` in scikit-learn, `cross_validation` in statsforecast) | days drawn at random, since the days on either side give the answer away |
| a gap of three months in a record | whole stretches of three months | single days |
| a year under other weather | whole years | months of years it has seen |
| places without a station | whole places, as far from the others as the new ones will be | rows from all places |
| people not seen before | whole people | visits |

The order of two methods can turn when the test is made honest: the one that leans on yesterday's value wins on single days and loses on long gaps. Making it harder than the use is a mistake too. For filling single missing days, single days are the right test.

Everything that learns from data belongs inside the hidden part's fence: scaling, filling, choosing inputs, splitting a series into trend and season, correcting a bias. Done once over the whole record, each carries the future into the past.

Leaving out one year at a time has two traps of its own. The mean of the other years is low exactly when the year left out was high, so ranking years by such a mean comes out backwards for no reason in the world. And a plan made from the other years puts its burden just where only the missing year was bad: a clinic plans its leave for the week that was quiet in all other years, and this year the flu came then. The result looks like a finding about that year.

## 3. Give it an honest opponent

Compare with what a sensible person would do without the model: the same weekday of last week, the mean of the last four, last year's value, the neighbouring station as it is. The mean of the whole past is a weak opponent where weekday, season or trend matter, and a strong one where nothing repeats. In Python `StatsForecast(models=[SeasonalNaive(7), SeasonalWindowAverage(7, 4)], freq="D").cross_validation(df=v, h=1, n_windows=120)` gives the first two for every series (columns `unique_id`, `ds`, `y`).

Score all on the same days. If one run leaves out the days on which it had no input, its mean is over easier days.

Rivals deserve the same care. "A beats B" means nothing when only A was tuned, or when a fault in the loading step touched B alone. And one rare event decides nothing: the model that failed at last year's festival may be the one that got the three before right.

Trying many settings and quoting the best score on the same test makes it look better than it is. How much is seen in the spread between the settings: if they lie close together, half a sentence will do, and a lead no larger than that spread is no lead. If the choice matters, keep a last period that nobody has looked at.

## 4. Score what the use needs

**A decision at a limit:** count days caught, days missed and false alarms at that limit, and what each costs. A good mean error can hide that half the critical days are missed. Try a lower trigger as well, since a cautious forecast rarely crosses the limit by itself.

**Counting, extremes, spells, spread:** a best guess for each day is milder than the days are, by design. It aims at the middle (the mean if squared errors were made small, the median if absolute ones), so filled or forecast values show too few days beyond a limit, too short dry spells, and years that resemble each other. The method with the best score is often the worst one here. Compare, on the hidden stretches, the count itself, the spread, the longest spell and the yearly sum.
- Ways out: add drawn errors to the guess, several times, and count in each version, which gives a range as well; or add up chances instead of yes and no.
- Bringing a neighbour's values to the right spread, rank by rank, gives back the spread. Where the two are only loosely related it also blows up the noise: extremes over a whole area come out too strong, and trends can change (Maraun 2013). Check the relation by season, too.

**Several places or quantities together:** errors move together, because the same storm or wave hits all. Take the band of the total from the errors of the total. The root of the sum of squares holds only where errors are independent.

**A sum over a year:** small errors on one side add up. A total that was scaled to a known figure is right by construction and says nothing about the days.

**Extreme days:** do not judge on the days that turned out extreme alone, because whoever always cries wolf wins there. In one trial with invented numbers, adding 1.5 to every honest forecast cut the error on the top 5 % of days from 1.07 to 0.86 and doubled it over all days. Look at the days that were forecast high as well. The trap is known as the forecaster's dilemma (Lerch et al. 2017).

## 5. A band is a claim as well

Count how often the truth fell inside, on days that did not set the band, and then for the days that matter: Mondays, each site, high forecasts, a week ahead. 90 % overall can be 98 % on quiet days and 60 % on busy ones. After that ask how wide it is, because a band can always be right by being useless. The aim is the narrowest one that holds (Gneiting et al. 2007).

For whole distributions one score covers both: `scoringrules.crps_ensemble(measured, draws).mean()`, to be held against draws from past years. Taken place by place it cannot see whether places move together; `vs_ensemble` does. Any score rewards one kind of answer, so tell the forecaster beforehand which is asked for: a mean, a median, a limit that is passed one time in ten.

## 6. Outside what it has seen

Compare the range of each input in the use with the range in training, and combinations too. Trees never go beyond the largest value they know, straight lines go on for ever, and inputs cut to the known range flatten the hottest day, which was the one of interest. Some changes show in no column: the practice next door closes, a new price applies. Then say so, and do not lend the old score to the new situation. For maps, Meyer and Pebesma (2021) compute where a model may still speak.

## 7. When the numbers go into another model

- Keep a column that says measured, filled or forecast, and carry it to the result. "Dry in 3 of 12 years" with four filled years is "3 of 8 measured years", and what the filled ones say comes separately.
- Count no extremes, spells or spread across that border. Filled years are usually calmer, because of how they were made, and when the gaps lie at one end, that makes a trend in them. A mean may use both, and is often the better for it; its uncertainty comes from the measured years and from how far off the filling was in the test.
- What went into the filling cannot be found as a result. If the rain filled the river, the river does not confirm the rain.
- Things that happen together have to come from the same day: demand, wind and temperature of one real day, not each from its own best model.
- Run the next model with each filling that can be defended. If the conclusion moves, that is the uncertainty to report, and it is worth more than another decimal of the score.

## 8. What to say

Give the use and the verdict together: "good enough to order bread, not to decide on the second van". Then: tested on which period and places, against which simple rule, how many critical days caught and missed, what it has never seen, and what to do until it is repaired. "Best of three" and "good enough" are different sentences.

Ask also what the other side means by reliable. Sometimes it is not "close to what happens" but "made the way the city makes it, so that our plan can be laid beside theirs". That is a fair aim with a test of its own: does it reproduce their figures?

Opened for this page: Hyndman and Athanasopoulos, *Forecasting: Principles and Practice*, 3rd edition, sections 5.8 to 5.10 and 7.6 (https://otexts.com/fpp3); Kapoor and Narayanan on kinds of leakage (https://arxiv.org/abs/2207.07048, section 2.4); Hewamalage, Ackermann and Bergmeir on faults in testing forecasts (https://arxiv.org/abs/2203.10716, section 3.4); in part: Gneiting, Balabdaoui and Raftery 2007, Lerch et al. 2017 (https://arxiv.org/abs/1512.09244), Maraun 2013, Meyer and Pebesma 2021 (https://arxiv.org/abs/2005.07939). The numbers in the text come from invented cases that were run. The rest is experience.
