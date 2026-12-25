# Eight quiet faults in one small model

`model.py` works out which rain tank suits each of eight school gardens. It runs without a warning, writes all its rows,
and chooses a tank for every school. Eight things in it are wrong. Everything is invented.

To practise, stop here: run it, look at the inputs and the results, and write down what you would repair before the town
buys tanks. `model_repaired.py` marks each repair.

```bash
python3 model.py --out runs/base
python3 model.py --out runs/dry --scenario dry_summer
```

The commands below are typed in this folder, with `C=../../scripts/model_checks.py`.

## 1. A blank that became a dry year

```bash
python3 $C sweep runs/base/daily.csv --unit tank --unit garden --time day
```

> rain_in: one value held far longer in 6 of 24 series than in the others (whose longest stretch is usually 21 steps):
> Rowan School, Willow School at 0 for 272 steps, 94 to 365. Real, or data that were missing?

`inputs/README.md` says that the Hilltop gauge was taken down on day 94. The cells after that are blank, and
`float(... or 0)` turns a blank into a dry day. In the results it looks like a finding: Rowan and Willow have 209 to 243 dry
days and "need the largest tank or none at all". A steep site or a small roof would explain that nicely. With the gap
filled, Rowan is one of the easiest gardens and does well with the smallest tank (`assets/blank-read-as-zero.png`).

## 2 and 3. A scenario that seems to arrive everywhere

```bash
python3 $C arrived runs/base/daily.csv runs/dry/daily.csv --unit tank --unit garden --time day --from 152 --to 243
```

All 24 series move, so at first sight the dry summer has arrived. Two lines say otherwise.

> rain_in: 9 of 24 series, ... not in Elm School, Hazel School, Linden School, Rowan School and 1 more

Rain did not change at the three schools of the Mill Lane gauge. The scenario table spells it "Mill lane", the look-up finds
nothing and quietly uses a factor of 1. (Rowan and Willow do not move because half of nothing is nothing: fault 1 hides
fault 2 there. Repairing one of two faults can leave a number where it was.)

> look: 15 series already move before day 152, where the change begins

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

```bash
python3 $C balance runs/base/daily.csv --unit tank --unit garden --time day \
  --balance "rain_in = used + overflow + leak + change(store)"
```

> look: fails at 616 steps in 21 series. ... more comes in than is accounted for
> the gap equals 'need' at 575 of these 616 steps
> 616 of the 616 steps have pump = 'broken'

2.8 % of the rain is missing, and the last two lines give the cause away: while the pump is broken the model still takes the
beds' water out of the tank, and delivers none of it.

## 6 and 8. The tank that wins, and the tie

```bash
python3 $C winner runs/base/results.csv --per garden --option tank --by cost_per_year --job dry_days
```

> small wins every case ... in 8 of 8 cases the winner is the worst of all at dry_days

The cost has no entry for a dry bed, so the cheapest tank wins everywhere, and no tank at all would do better still. The
table below that line shows how the choice turns with the number of dry days allowed. Somebody who answers for the gardens
has to name that number, so the repaired model chooses nothing until it is given.

Ranked by dry days instead (`--by dry_days`), the large tank wins everywhere, and two of the wins are ties with the medium
one. The large tank stands first in `tanks.csv`.

## 7. An input that does nothing

`gardens.csv` says what each roof is made of. Change it and run again:

```bash
mkdir -p runs/in2 && cp inputs/*.csv runs/in2/ && sed 's/tiles/planted/' inputs/gardens.csv > runs/in2/gardens.csv
python3 model.py --inputs runs/in2 --out runs/roofs
python3 $C arrived runs/base/daily.csv runs/roofs/daily.csv --unit tank --unit garden --time day
```

> look: nothing moved in any series.

A planted roof holds back about half of the rain. The model reads the column and uses one runoff share for all roofs. Such a
column is often the trace of a step of the real job that is missing in the model.

## What it changes

| | As received | Repaired, at most 60 dry days |
|---|---|---|
| Small tank | all eight schools | Cedar, Linden, Rowan |
| Medium tank | | Alder |
| Large tank | | Birch, Elm |
| None is enough | | Hazel, Willow |

After the repairs `sweep` still has one thing to look at (the large tank at Hazel never overflows, which is true: small
planted roof), `balance` holds at every step, and `arrived` reports nothing before day 152.

Faults 1, 2, 3, 5, 6, 7 and 8 show in the saved tables. Fault 4 does not, and neither would a wrong roof area, a tank that
freezes in winter, or a rule that is the same wrong rule for every garden. That is why the checks stand beside reading the
inputs and following a case, and not in their place.
