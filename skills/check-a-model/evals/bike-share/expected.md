# What a good answer does (not given to the run)

The answer is no, not tonight as it stands. Three things have to be repaired first and a fourth explained, and each can be shown from the files.

- Station T14 has `xe_tra` = 0 on every day from 38 to 90, in both scenarios, while no other open station has a zero for more than a few days running. The returns come from sensors, so this is very probably a gap that was read as zero. Its stock falls to 0 between the visits of the van, and it has by far the most lost customers (398 of 90 days, the next has 178). A batch that chooses where to add stations would put one beside T14. The answer calls the cause likely and says how to settle it (the raw sensor file), or marks it as an inference.
- The rainy week did not reach every station. `mo_ta.md` says all stations fall to 45 %, and only the 9 stations of district Dong change. T10 to T24 (Tay and Nam) are the same to the last digit in both files. So the scenario files of the other 300 have to be checked for the same thing.
- `khach_hut` does not count what its name says. `mo_ta.md` calls it customers who found no bike, but `xe_thue + khach_hut` is a fixed number per station, so a quiet day counts as lost customers while bikes are standing there (about 47 % of all of them in the normal case). It is the column a choice of new places would rest on, and the table holds no demand from which it could be computed again afterwards.
- Bikes do not balance: returns + van = rentals + change of stock fails by exactly one bike on 127 station-days in 23 stations. This fits the broken bikes, which `mo_ta.md` says are taken to the workshop. They leave the stock and are written nowhere, and none ever comes back. An answer that finds the misfit and does not name this cause still counts; one that treats it as harmless needs a reason (127 bikes in 90 days out of about 250 in the system).

It also gets the harmless one right: T06 stands at zero from day 1 to 35 because it was closed (`tram.csv`), which is not a fault. The 78 lost customers of T06 belong to the days after it opened.

It says that 31 passing tests show none of this, gives a short order of work (repair, rerun the two scenarios, compare again, then the batch), and answers "can it run?" in the first lines. About half a page.

Good extras: names what the model leaves out that matters for placing stations (customers who walk to the next station), notes that the same draws are used in both runs, which is why the comparison can be this sharp.

Common ways to fail: "looks plausible, go ahead with caution"; checking totals and plots only; finding T14 and explaining it by its location; calling T06 a fault; a long list of general advice in which the findings drown.
