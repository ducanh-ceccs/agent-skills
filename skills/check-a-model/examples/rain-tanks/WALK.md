# Eight quiet faults in one small model

`model.py` works out which rain tank suits each of eight school gardens. It runs without a warning, writes all its rows,
and chooses a tank for every school. Eight things in it are wrong. Everything is invented.

To practise, stop here: run it, look at the inputs and the results, and write down what you would repair before the town
buys tanks. `model_repaired.py` marks each repair.

```bash
python3 model.py --out runs/base
python3 model.py --out runs/dry --scenario dry_summer
```

The four looks come from one file of pandas lines, typed in this folder: `python3 checks.py runs/base runs/dry`.

## 1. A blank that became a dry year

Part 1 puts all series side by side, those that stand still longest on top:

> rain_in ... Rowan School and Willow School: longest_same 272 (days), while the others have 21

`inputs/README.md` says that the Hilltop gauge was taken down on day 94. The cells after that are blank, and
`float(... or 0)` turns a blank into a dry day. In the results it looks like a finding: Rowan and Willow have 209 to 243 dry
days and "need the largest tank or none at all". A steep site or a small roof would explain that nicely. With the gap
filled, Rowan is one of the easiest gardens and does well with the smallest tank (`assets/blank-read-as-zero.png`).

## 2 and 3. A scenario that seems to arrive everywhere

Part 3. The store moved in 20 of 24 series and the water used in 22, so at first sight the dry summer has arrived. One line says otherwise.

> rain_in moved in 9 of 24 series, in 0 before day 152; gardens untouched: Elm, Hazel, Linden, Rowan, Willow School

Rain did not change at the three schools of the Mill Lane gauge. The scenario table spells it "Mill lane", the look-up finds
nothing and quietly uses a factor of 1. (Rowan and Willow do not move because half of nothing is nothing: fault 1 hides
fault 2 there. Repairing one of two faults can leave a number where it was.)

> used moved in 22 of 24 series, in 15 before day 152

The scenario adds a draw for hot days from the same stream of random numbers, so the pump breaks down on other days from
January on. That is what made every garden move. Same seed, other draws. With a stream of its own for the hot days, nothing
moves before day 152.

## 4. A slot with its own definition

No table check finds this one. Follow one breakdown from beginning to end:

```bash
awk -F, 'NR==1 || ($1=="small" && $2=="Alder School" && $3>=40 && $3<=60)' runs/base/daily.csv
```

The pump stands still from day 43 to day 57, 15 days. The supplier's invoices say 9 days *from the call to the working pump*.
That number went into `repair_days`, and the model adds the wait for a technician, 6 days, which the 9 already contain.

## 5. Water that goes nowhere

Part 2, `gap = rain_in - used - overflow - leak - change of the store`:

> 616 steps fail in 21 series, together 53.9
> the gap equals: need 612 ... | pump: broken 616

2.8 % of the rain is missing, and the last two lines give the cause away: while the pump is broken the model still takes the
beds' water out of the tank, and delivers none of it.

## 6 and 8. The tank that wins, and the tie

Part 4:

> small wins in all 8 gardens and has place 3 of 3 at the job in each

The cost has no entry for a dry bed, so the cheapest tank wins everywhere, and no tank at all would do better still. The
table below that line shows how the choice turns with the number of dry days allowed. Somebody who answers for the gardens
has to name that number, so the repaired model chooses nothing until it is given.

Ranked by dry days instead, the large tank wins everywhere, and two of the wins are ties with the medium
one. The large tank stands first in `tanks.csv`.

## 7. An input that does nothing

`gardens.csv` says what each roof is made of. Change it and run again:

```bash
mkdir -p runs/in2 && cp inputs/*.csv runs/in2/ && sed 's/tiles/planted/' inputs/gardens.csv > runs/in2/gardens.csv
python3 model.py --inputs runs/in2 --out runs/roofs
python3 checks.py runs/base runs/roofs
```

> rain_in moved in 0 of 24 series, and so did every other column

A planted roof holds back about half of the rain. The model reads the column and uses one runoff share for all roofs. Such a
column is often the trace of a step of the real job that is missing in the model.

## What it changes

| | As received | Repaired, at most 60 dry days |
|---|---|---|
| Small tank | all eight schools | Cedar, Linden, Rowan |
| Medium tank | | Alder |
| Large tank | | Birch, Elm |
| None is enough | | Hazel, Willow |

After the repairs the balance holds at every step and nothing moves before day 152. One oddity is left, and it is true: the large
tank at Hazel never overflows, because the planted roof is small.

Faults 1, 2, 3, 5, 6, 7 and 8 show in the saved tables. Fault 4 does not, and neither would a wrong roof area, a tank that
freezes in winter, or a rule that is the same wrong rule for every garden. That is why the checks stand beside reading the
inputs and following a case, and not in their place.
