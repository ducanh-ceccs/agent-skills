# Inputs

All values are invented (made by `make_inputs.py`, and by hand for the small tables).

- `rain_mm.csv`: rain in mm per day at three gauges. The Hilltop gauge was taken down for repair on 4 April (day 94).
- `gardens.csv`: roof area, kind of roof, area of the beds, and the gauge nearest to the school.
- `tanks.csv`: the tanks on offer, with the yearly cost of buying and keeping each.
- `pump.csv`: breakdowns per year; `wait_days`, how long until a technician is free; `repair_days`, from the supplier's
  invoices, on average 9 days from the call to the working pump.
- `scenarios.csv`: the rain of 1 June to 31 August (days 152 to 243) multiplied by a factor.
