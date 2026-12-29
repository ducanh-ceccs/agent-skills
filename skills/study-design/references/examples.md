# Worked cases

All cases are invented. Each shows one way a design was improved before anything ran.

## Requirements first (hydrology of a city)

*Question:* do green roofs delay the flood peak in a neighbourhood?

An assistant starts from the drainage model the group already has. The model works in daily steps, so the plan becomes "compare daily runoff with and without green roofs".

*What the question requires:* a peak that builds within minutes to an hour, water held back and released later, and the order in which streets drain into each other. Daily steps cannot show the first. The existing model fails on the property being asked about, although it runs and has been approved for other work.

*Better:* list the three requirements, then compare candidates. A simple storage model in five-minute steps meets all three on ten streets. The full hydraulic model meets them too and needs pipe data that nobody has. Take the simple one, and say that pipe overflow is outside what it can show.

## Put something else in its place (education)

*Plan:* give half of the schools tablets and an extra reading hour to use them in, and show that reading scores rise.

Put "paper books" in place of "tablets". Would scores rise as well? Very likely. The plan cannot tell the tablets from the hour.

*Better:* both groups get the same extra hour, one with tablets and one with paper. If that is too much, keep the plan and call it what it is: the effect of a reading programme that uses tablets.

## The limit nobody reaches (warehouse)

*Plan:* simulate two rules for assigning loading docks, to see which one gives shorter queues. A trial week shows no difference.

In that week the docks were never more than 60 % full. With free docks, any rule gives the same result.

*Better:* check how often all docks are busy before comparing. Use the weeks in which they are, and say that the choice of rule matters only then. "No difference" from the quiet week would have been true and useless.

## The criterion that picks the winner (translation)

*Plan:* choose between three translation systems by how close they come to last year's published texts. System B wins clearly.

Last year's texts were produced with system B and lightly edited.

*Better:* score against translations made without any of the three, or let readers judge without knowing the source. If neither can be had, say that the criterion favours B and choose for other reasons.

## Same word, different unit (care work)

*Plan:* compare two hospitals by the hours of help needed to replace a robot. In the first, trained nurses fill in. In the second, volunteers do. The result is 4 hours against 9, so the robot "is worth more" in the second.

A volunteer hour does not do what a nurse hour does. The two numbers have the same name and different units.

*Better:* use one kind of hour in both hospitals. If each hospital can only use its own staff, report what happened when the robot was absent, for example missed rounds, and leave the conversion out.

## Suppose it worked (marketing)

*Proposal:* rerun the sales model for all 40 shops with and without the loyalty card, 80 runs.

*Suppose it worked:* shops with the card sell more to card holders. That follows from how the card was handed out. If it came out the other way, one would suspect the code.

*Better:* two shops introduced the card at a different time from their neighbours. Looking at the months between needs no run. It can give a first hint whether people buy more or buy the same things in one place, and nobody knows that beforehand.

## The value with a good reference (traffic safety)

A model needs the cost of an injury. The assistant finds three solid studies and uses the middle value. All three are from countries with much higher incomes. The plan is for a city whose road authority publishes its own value, a quarter as large.

The references are real, and they support the way the cost enters the equation. They say nothing about the number here.

*What helps:* ask why the earlier model had a lower value before raising it. In this case the answer was one page away: it came from the road authority.

## How far to go (epidemiology)

*A tangle:* contact patterns differ by age, day, season and household. The team is about to add all four, because each one is realistic.

*Name the worry:* that closing schools will look useless, since the model has children meeting at random.

*Simplest approach that deals with it:* separate school, household and other contacts, since children who are not at school are at home. A rough trial with two seasons showed that season shifts the size of the wave but moves neither the order of the school policies nor the gap between them. The question is which policy to choose, so season was not built in. Had anyone needed the number of beds, it would have been.

*What would reopen it:* if the question moves to when to close schools, the season matters after all.

## Settling a question that keeps coming back (survey methods)

Three meetings have discussed how to treat people who skip the income question. Each time a new table of five methods is shown.

*Better:* "Use the income bracket of the postcode. The question compares neighbourhoods, and the bracket keeps that difference. Dropping these people would remove a fifth of the sample, mostly in the two poorest areas. A single filled value counts as measured, so an interval for the income effect comes out too narrow; if we quote one, multiple imputation from the same postcode shows the added uncertainty and assumes no more. The choice leans on those who skip earning about what their neighbours earn, which we cannot check. Look at it again if we start comparing households within a neighbourhood."
