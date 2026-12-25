# The study behind results.csv (invented)

A town runs six school canteens. Some pupils find no hot meal left, and a lot of food is thrown away. The town
wants to know whether another way of deciding how much to cook would help. Two school years were replayed on
the computer, 300 days for each school, once under each of three rules. The days, the pupils and the class trips
are the same under all three.

| Rule | How much is cooked |
|---|---|
| last week | what was eaten on the same weekday a week ago, plus 3 % |
| sign-up | the number who signed up online the evening before, plus 3 % |
| second batch | as sign-up. When the first sitting takes more than planned, up to a fifth more is cooked for those who come to the second sitting. Needs a second oven |

| School | Usual number of eaters | Share in the second sitting | Second oven |
|---|---|---|---|
| Hillside | 260 | 45 % | yes |
| Mill Road | 140 | 50 % | yes |
| Quarry Lane | 180 | 48 % | no |
| Station | 120 | 3 % | yes |
| Elm Park | 150 | 4 % | yes |
| Harbour | 90 | 2 % | yes |

Put in from records: the number of eaters, four weeks a year in each school when classes are away and fewer pupils
eat, pizza every Wednesday, and how many forget to sign up. On Sunday evening 13 to 21 % forget, on other evenings
up to 5 %. The records come from a trial of one term in two of the schools.

Columns of `results.csv` (one row per rule, school and day): `week_kind` says whether classes were away in that
week (`trip`), in the week before (`after a trip`) or neither (`ordinary`). `eaters` came to eat, `without` found no
hot meal, `thrown` are meals thrown away.
