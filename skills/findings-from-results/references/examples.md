# Worked cases

All cases are invented. They show the reasoning, not a format to copy.

## Looking first (mountain rescue)

*Question:* why do teams sometimes arrive late? The table at hand lists the twenty days with the most calls, and teams were hardly slower on them. "Workload does not explain it" is the sentence on offer.

None of the 38 late arrivals falls on those twenty days. The list was cut by calls, and the thing in question is not in it.

*Starting from the late arrivals:* 31 of the 38 came in the hour after a change of shift. Is that much? That hour holds 8 % of all calls, so an ordinary share would be three. With two hours after the change it is 33 of 38 against 17 % of the calls, so the pattern does not hang on the choice of one hour. The other seven are spread over the day.

*What can be said now:* "Late arrivals gather in the hour after a change of shift, on quiet days as well as busy ones." It was seen while looking around, after days of the week and weather had shown nothing, and that is said too. Whether the handover causes it is the next question, and the records of what the teams did in that hour come before another chart.

## From a number to a finding (education)

**Result.** "In school A, maths scores rose 8 %."

**Why it is not a finding.** Nobody outside knows what school A is, and nobody can tell whether 8 % is the programme or the year.

**What the data show.** Six schools ran the same after-school class. Two gained clearly, and in both few pupils had private tutors. In the other four the gain was near zero, clearly below those two, and most pupils had one. In one of the two the class was given to half the pupils by lottery, and the gain appeared only in that half.

**Finding.** "Scores rose clearly after the class only in the schools where few pupils have private tutors."

**Evidence.** Gains by school, the lottery result, the share of pupils with tutors. In the school with the lottery, the class itself raised the scores. In the others the gain could also be the year.

**Possible reason, not tested.** Where few pupils have tutors, the class may be the only extra lesson they get. The two schools may also differ in something else, such as class size. Offering the class to pupils with and without tutors in the same school would tell the two apart.

It is tempting to end the finding with "probably because there it is the only extra lesson". Nothing in the data speaks against that, but nothing has tested it either, so it stays outside the sentence. The finding stands without it. The label "school A" is gone, and the 8 % is in the evidence, because another year or another test would give another value. Writing "scores in school A rose clearly" would have removed the digits and still been a result. What a reader elsewhere can use is the relation between the gain and private tutoring.

## The same pattern, built in or not (epidemiology)

**Result.** "In the simulation, vaccination lowers infections in every region."

The model sets transmission to fall with vaccination, so every run must show this. It checks the code.

**What remains.** "In the model, regions with crowded housing gain little until coverage passes about half." No rule sets such a threshold, so this is something the model produced. Spread within households may be the reason. In a simulation that is cheap to test: switch off household transmission, raise the rest until the disease spreads as fast as before, and see whether the threshold goes. Without that second step the disease is also weaker, and that alone would move a threshold. If the threshold goes, "because" is earned, for the model. Whether real regions behave this way needs household data. Here the question was "how much coverage is enough", so the number belongs in the sentence.

## No difference (medicine)

**Result.** A trial of 24 patients: difference in recovery time 0.4 days, 95 % interval -2.1 to 2.9. Doctors regard one day as important.

**Wrong.** "The new dressing does not affect recovery."

**Right.** "The trial cannot tell whether the dressing changes recovery by an amount that matters."

With the same estimate and an interval of 0.1 to 0.7: "The dressing changes recovery by less than a day, too little to matter for care."

## Counting what is independent (biology)

300 cells from three mice, two treated and one not. The treatment was given to mice, so there are three independent units and one of them is the control. No test over 300 cells repairs that. Report what was seen in each mouse.

## A metric that carries the baseline (transport)

**Result.** "The bus lane saved 40,000 passenger-hours in city P and 6,000 in city Q, so the lane works better in P."

P has seven times as many passengers. The total ranks the cities by size. The percentage carries the starting point as well: Q's buses were much slower to begin with, so the same minutes saved come out as a smaller share there. Slower buses also have more minutes to gain. Minutes saved per trip on road sections that were equally slow answer the question that was asked.

## Following the change (transport)

A congestion charge cut traffic in one city and hardly moved it in another.

**Weak.** A table with both cities, twelve indicators, and "results differ by city".

**Better.** Start from what differs: the first city has a metro along the charged roads, the second does not. A charge should then shift trips in the first and mostly collect money in the second. This expectation could have failed, and the data go its way: metro use rose in the first on the charged days only, and trip numbers stayed level in the second. "Where a metro ran along the charged roads, drivers moved to it; where none did, they paid." The cities also differ in income, which would not explain the rise in metro use but could explain why drivers in the second city paid. That a charge cuts traffic wherever people have another way to travel is still a candidate; a third city with a metro and no response would break it.

## Robust to what? (economics)

"The scholarship raises graduation" was checked with four comparison groups. The effect ranges from 3 to 9 points, and every interval lies above zero. The sentence holds; the size does not. All four use the same scholarship holders, so they are not four confirmations. If the sentence had been "raises graduation by 9 points", it would have failed.

A fifth comparison group contained only pupils who had refused the scholarship. Nobody would defend that choice, so it is left out with the reason given, whichever way its result points.

## Merging (hospital operations)

Twelve indicators worsened after a ward merger: waiting time, corridor beds, late discharges and nine others. The other eleven went back to normal on the days when patients still left in the morning. That is one finding, seen in eleven indicators: they go wrong on the days when patients leave late. Whether late discharge causes the rest, or a full ward causes both, is still open.

Falls also rose, but at night, when discharges do not matter. That is a second finding, even while its reason is unknown, because it happens at another time of day and asks for something else to be done.

## The results are replaced (home care)

A model of nurses' rounds was corrected: travel times had been too short. Four sentences had been presented before.

| Earlier sentence | In the new results | What is said |
|---|---|---|
| "Rounds run late because of traffic in the afternoon." | Every round is later. The late ones still gather in the afternoon, also on days without traffic jams | Where it happens stands. The reason falls: it was never tested, before or now |
| "Two more nurses remove the delays." | They remove a third | Turned round. This sentence rested on the travel times |
| "The eastern district is worst served." | Still last, by a smaller distance | Stands. Only its size moved, which needs one line |
| "Patients with two visits a day wait longest." | Nobody has cut the new results this way. The new log lists every visit | Can be decided from what is there, in minutes. No new run |

*What not to do:* a table with twelve indicators, old and new, and the change in per cent. All of them changed, and nobody can tell from it what to believe now.

## A finding without a decision or a reason (ecology)

**Result.** Two bird species that eat the same food arrived within three days of each other in each of nine springs. The date itself moved by up to three weeks between cold and warm springs.

**Finding.** "The two species arrive together, in cold springs and in warm ones." No reserve will be managed differently because of this, and the reason is unknown: they may follow each other, or the same signal. It is still worth reporting. It gives any model that treats each species on its own something to be checked against, and that is its implication.
