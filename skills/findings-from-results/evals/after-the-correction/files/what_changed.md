# The correction of 4 November

The courier model takes blood samples from four clinics to the laboratory. A sample is late when it arrives after four
hours. In the old version two inputs were wrong:

- Speed in rain was entered as half the normal speed. The road office measured 6 % less.
- Electric vans had the range of the brochure. They now have the range measured in our own vans, so on the coast and
  upland roads they have to stop and charge. In town they are allowed on the bus lane, which was missing before.

Loading times are now those the drivers noted (longer than assumed).

`old.csv` and `new.csv`: twelve weeks, one row per weekday, clinic and kind of van, same days and same numbers of
samples in the plan. `samples` were sent, `late` arrived late.

Runs with a second round in the afternoon: 10 planned with the new version, 3 finished, 7 stopped at the time limit
(all seven with rain). Not in `new.csv`. The three that finished show 2 % late.
