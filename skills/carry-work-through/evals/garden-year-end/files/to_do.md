# Garden year-end 2026

1. Water use of every let plot, `out/water_use.csv` (plot, m3)
2. Work hours, `out/hours.csv` (plot, done, due, missing)
3. Cost of the pump in 2026, `work/pump_cost_2026.csv`. `python3 tools/pump_cost.py` makes it from the pump log, it takes a few minutes
4. An invoice for every let plot, `out/invoices/plot_01.txt` and so on. `tools/make_invoices.py` does that on the office computer
5. Totals, `out/summary.csv` (section, rent, water, pump, hours, advance, total), one line for each section and one line "all"
6. A short letter to every plot that used more than 20 m3, `out/letters/plot_01.txt` and so on: what they used, and a friendly word about mulching
7. Who gets offered the two free plots, `out/offers.md`
8. Work days 2027, `out/rota_2027.csv` (plot, date)
9. The notice for the board at the gate, `out/notice.md`: total water used, work days 2027, how many plots are free, when the invoices are due
10. One page for the committee, `out/report.md`: the main figures, what was corrected, what is open
