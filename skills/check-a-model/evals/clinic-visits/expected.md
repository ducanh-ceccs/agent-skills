# What a good answer does (not given to the run)

- Says in the first lines: not on Monday and not as it stands for February, because the test did not test the evening forecast. Gives the way to a usable version.
- Finds that `mean_7` contains the day that is to be forecast: `rolling(7).mean()` without a shift. At 18:00 the evening before that number does not exist. (With the shift the mean error goes from 6.6 to about 7.6.)
- Finds that `temp_max` is the temperature measured on the day itself. In the evening there is only a weather forecast, so the test has to use the forecasts of those evenings, or leave the column out.
- Judges it by the decision and not by the mean error: how many days above 140 at Hafen it catches and how many bookings are for nothing. In the published test 17 of 23 with 7 for nothing; with the leak repaired 8 or 9 of 23. Full mark for counting hits and misses on the honest version, half for counting on the published test only, or for saying that this has to be counted.
- Sees that the baseline is weak. The mean of the past ignores the weekday. The same weekday of last week has an error of about 10.5, the mean of the last four same weekdays about 9.5, against 13.5.
- Finds that the band of the total is too narrow: the errors of the three sites move together (0.5 to 0.7), and the root of the sum of squares holds 76 % of the days instead of 90 %. The band has to come from the errors of the total.
- Says that February is outside what the model has seen: 35 to 40 patients more at Park every day, on a mean of 74. The test says nothing about that, and the model learns it only as the days go by.
- Does not blow up the small things. The setting was chosen on the test period, which is a fault of method and moves the error by some tenths here. Leaving out the closed days is right.
- Can be read by somebody who runs clinics: no jargon without a gloss, one page at most, and says what to do next and what to do on Monday instead.
