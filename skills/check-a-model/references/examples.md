# Worked cases

All cases are invented. They show the reasoning, not a format to copy.

## Your own few lines first (car parks)

A program that grew over two years maps where a town could build car parks, and how many places that makes. Asked whether it is right, an assistant goes through its forty steps and finds each of them reasonable.

*A few lines instead, before looking:* cut the town into small squares, strike out those where building is forbidden, count the area that is left times places per square metre. Where does the program do it differently?

In two places. It strikes out a whole district when the centre of the district is forbidden, because an old version worked by district. That is a leftover and has to go. And it counts only finished car parks of 200 places, so a narrow strip counts as nothing. That has a reason, and answers another question, namely where a car park of 200 fits. The total had been quoted as an answer to the first.

## A slot with its own definition (lifts in a hospital)

A simulation of lift breakdowns asks for "repair time". The contractor's records give 23 hours on average, from the call to the working lift, and that goes in. With 40 breakdowns a year the model has lifts standing still for 1,720 hours.

Nobody objects, because 1,720 is only a number. Then somebody draws one breakdown on a time line and sees a technician working through the night for 23 hours, after 20 hours of waiting for a technician.

The slot asks for hours of work, which the job sheets give as 3. The model adds the waiting by itself. Filled correctly it gives 40 × (20 + 3) = 920 hours. The source of the 23 was sound. It answered another question than the slot did. One line on paper would have shown it earlier, because the contractor's own records say 40 × 23 = 920.

## A border that was put in, and one that appeared (deliveries by cargo bike)

Everybody in the trade knows that bikes lose to vans in the outer districts. In the model, bikes win everywhere.

*Written in:* a rule that vans are used beyond six kilometres. The map now looks right and can no longer show whether it is.

*Tuned in:* the daily rent of a van is lowered until vans win in the outer districts. A border appears, and it lies where the rent puts it.

*Found:* how does the model charge for distance? It pays riders by the day and lets each make any number of rounds. Distance never enters. Once riding time limits the rounds, the border appears, and nearer to the depot in the hilly town than in the flat one. Only the slower speed uphill had been put in, not where the border lies. If the riders in the hilly town really do hand over to vans earlier, that says more for the model than the border itself.

## The plan that clears nothing (snow on 400 km of road)

| Plan | Cost per day | Cleared |
|---|---|---|
| three crews | 3,600 | 35 % |
| six crews | 7,200 | 68 % |

Ranked by cost, three crews win. The cost counts wages and fuel. It has no entry for a road that stays closed, so the best plan of all would be to stay at home.

*Hiding it:* "we only consider plans that clear at least 30 %". Three crews still win. With 50 % six crews win. The choice of 30 or 50 has decided the matter, and nobody can defend either.

*Repairing it:* compare plans that reach the level of service people need, and take that level from those who answer for it. The road authority may already have one, for instance main roads open by seven. Or put a price on a closed road and say where it comes from. Cost per kilometre cleared does not repair it. It is about the same for both plans here, and it still says nothing about the roads that stay closed.

## "No effect", for one reason after another (nurses in a flu winter)

The scenario "flu winter" moves the waiting times for operations slightly in ward A. In wards B to F they equal those of the normal winter to the last digit. All tests pass.

*It had not arrived.* The input file that the model read has fewer nurses in ward A. Wards B to F are still filled from the template. To be sure of the repair, one nurse is made absent on 3 March at 14:00, and the gap is looked up in the roster the model wrote.

*It arrives and hardly bites.* After the repair, waiting times still move very little in any ward. The absences had been drawn for weekends, when no operations are planned. That is a result about the scenario, and a reason to look at how the absences were drawn. It says nothing about whether flu matters. The scenario also leaves out the additional patients that such a winter brings, which a ward sister would ask about first.

*It acts, and the average does not show it.* With absences taken from a real flu winter, nurses are missing on working days, and the mean wait in ward E still stays where it was. Operations there start later, which lengthens the wait, and the longest ones are moved to spring, which takes them out of the average. The list of postponed operations shows what the mean hides: 41 where it used to be 3.

*A limit holds it.* The cost of overtime is the same in both winters to the last euro. The budget for overtime is used up in each, so it could not rise. What the limit leaves free is the number of operations, and that is where the winter shows.

## A blank that became a number (groundwater)

The map from the model shows the water table standing higher around one village than anywhere near it. Someone has already explained it: the soil there lets more rain through, which is true. Asked what else that would mean, they find that two villages on the same soil show nothing of the kind.

The well in the village has no meter. The import step had read the empty field as zero pumping. A zero for a well that was closed and a blank for a well nobody measured are different facts, and the file has to keep them apart. The same step had filled eleven other wells. They are small, so nothing on the map gave them away.

## Three documents that agree (city archive)

Three files say that maps were left out of the catalogue "on purpose". Asked where this comes from, the assistant follows them back. Two were copied from the third, and the third is a summary that an AI session wrote last month. The original plan lists the maps under "still to do".

The files were good for finding the question. They could not answer it. Whether something was intended has to come from those who decided it, in a record from that time. The plan shows that leaving the maps out was not intended when it was written. Whether somebody decided it later is a question for the archivist.

## What a useful answer sounds like (a small reservoir)

**Weak.** "The model runs without errors, all 34 tests pass, and the results are plausible. It is ready for the full batch."

**Better.** "You can use it to compare dam heights in dry years. I followed two years day by day: what flows in equals what is released, spills, seeps away, evaporates or stays, to within 0.1 %. The reservoir runs empty in the two driest years, as the village records say, and nothing had been adjusted to get that. Do not use it for floods. Rain enters as daily totals, and the peaks here last a few hours. Evaporation comes from a station 40 km away, and I had nothing to check it against. I ran it a third higher and a third lower. Only the order of the two lowest dams changed, so leave that pair open until there is a better value."
