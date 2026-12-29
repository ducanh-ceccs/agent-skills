# Forecast of patients, three walk-in clinics

Every evening at 18:00 the model gives the number of patients of the next day for Hafen, Nord and Park.

- `visits.csv`: patients per day and site since 2022, with the highest temperature of the day from the weather station on the roof of Hafen
- `model.py`: the features and the model. `evaluate.py`: the test
- `results/scores.csv`: the 12 settings that were tried. `results/test_forecasts.csv`: the forecasts of the best one for September to December 2025

Result of the test: the mean error is half of that of the simple baseline, and nine out of ten days lie inside the 90 % band.
On three days Park was closed (3 October, 25 and 26 December); they are left out.

## What it is for

1. **From Monday:** when the forecast for Hafen is above 140, an agency nurse is booked for the next day. A nurse who is not needed costs 380; a day above 140 without the nurse means waits of more than three hours.
2. **From February:** one doctor on call for all three sites together. The doctor is needed when the three sites have more than 330 patients in total. Plan: add the three forecasts, and for the band of the total take the root of the sum of the three squared half widths.

In February the practice next to Park closes. Its doctors expect 35 to 40 more patients a day to come to Park.
