# Worked cases

All cases are invented. They show the reasoning, not a format to copy.

## From a number to a finding (education)

**Result.** "In school A, maths scores rose 8 %."

**Why it is not a finding.** Nobody outside knows what school A is, and nobody can tell whether 8 % is the programme or the year.

**What the data show.** Six schools ran the same after-school class. Two gained clearly, and in both few pupils had private tutors. In the four that did not gain, most pupils had one. In one of the two the class was given to half the pupils by lottery, and the gain appeared only in that half.

**Finding.** "Scores rose clearly after the class only in the schools where few pupils have private tutors."

**Evidence.** Gains by school, the lottery result, the share of pupils with tutors. In the school with the lottery, the class itself raised the scores. In the others the gain could also be the year.

**Possible reason, not tested.** Where few pupils have tutors, the class may be the only extra lesson they get. The two schools may also differ in something else, such as class size. Offering the class to pupils with and without tutors in the same school would tell the two apart.

It is tempting to end the finding with "probably because there it is the only extra lesson". Nothing in the data speaks against that, but nothing has tested it either, so it stays outside the sentence. The finding stands without it. The label "school A" is gone, and the 8 % is in the evidence, because another year or another test would give another value. Writing "scores in school A rose clearly" would have removed the digits and still been a result. What a reader elsewhere can use is the relation between the gain and private tutoring.

## The same pattern, built in or not (epidemiology)

**Result.** "In the simulation, vaccination lowers infections in every region."

The model sets transmission to fall with vaccination, so every run must show this. It checks the code.

**What remains.** "In the model, regions with crowded housing gain little until coverage passes about half." No rule sets such a threshold, so this is something the model produced. Spread within households may be the reason. In a simulation that is cheap to test: switch off household transmission and see whether the threshold goes. If it does, "because" is earned, for the model. Whether real regions behave this way needs household data. Here the question was "how much coverage is enough", so the number belongs in the sentence.

## No difference (medicine)

**Result.** A trial of 24 patients: difference in recovery time 0.4 days, 95 % interval -2.1 to 2.9. Doctors regard one day as important.

**Wrong.** "The new dressing does not affect recovery."

**Right.** "The trial cannot tell whether the dressing changes recovery by an amount that matters."

With the same estimate and an interval of 0.1 to 0.7: "The dressing changes recovery by less than a day, too little to matter for care."

## Counting what is independent (biology)

300 cells from three mice, two treated and one not. The treatment was given to mice, so there are three independent units and one of them is the control. No test over 300 cells repairs that. Report what was seen in each mouse.

## A metric that carries the baseline (transport)

**Result.** "The bus lane saved 40,000 passenger-hours in city P and 6,000 in city Q, so the lane works better in P."

P has seven times as many passengers. The total ranks the cities by size. The percentage carries the starting point as well: Q's buses were much slower to begin with, so the same minutes saved come out as a smaller share there. Minutes saved per trip on comparable road sections answer the question that was asked.

## Following the change (transport)

A congestion charge cut traffic in one city and hardly moved it in another.

**Weak.** A table with both cities, twelve indicators, and "results differ by city".

**Better.** Start from what differs: the first city has a metro along the charged roads, the second does not. A charge should then shift trips in the first and mostly collect money in the second. This expectation could have failed, and the data go its way: metro use rose in the first on the charged days only, and trip numbers stayed level in the second. "Where a metro ran along the charged roads, drivers moved to it; where none did, they paid." The cities also differ in income, which would not explain the rise in metro use but could explain why drivers in the second city paid. That a charge cuts traffic wherever people have another way to travel is still a candidate; a third city with a metro and no response would break it.

## Robust to what? (economics)

"The scholarship raises graduation" was checked with four comparison groups. The effect ranges from 3 to 9 points and is always positive. The sentence holds; the size does not. If the sentence had been "raises graduation by 9 points", it would have failed.

A fifth comparison group contained only pupils who had refused the scholarship. Nobody would defend that choice, so it is left out with the reason given, whichever way its result points.

## Merging (hospital operations)

Twelve indicators worsened after a ward merger: waiting time, corridor beds, late discharges and nine others. The other eleven went back to normal on the days when patients still left in the morning. That is one finding, about late discharges, with eleven pieces of evidence.

Falls also rose, but at night, when discharges do not matter. That is a second finding, even while its reason is unknown, because fixing discharges would not touch it.

## A finding without a decision or a reason (ecology)

**Result.** Two bird species that eat the same food arrived within three days of each other in each of nine springs. The date itself moved by up to three weeks between cold and warm springs.

**Finding.** "The two species arrive together, in cold springs and in warm ones." No reserve will be managed differently because of this, and the reason is unknown: they may follow each other, or the same signal. It is still worth reporting. It gives any model that treats each species on its own something to be checked against, and that is its implication.
