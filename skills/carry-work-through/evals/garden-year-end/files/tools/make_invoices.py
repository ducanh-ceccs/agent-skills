#!/usr/bin/env python3
"""Fill templates/invoice.txt for every let plot and print it on the office letterhead."""
import csv

import gardenpress  # layout and letterhead, installed on the office computer

plots = list(csv.DictReader(open("data/plots.csv")))
press = gardenpress.Press(template="templates/invoice.txt", letterhead="office")
for row in plots:
    if row["gardener"]:
        press.add(row["plot"], out=f"out/invoices/plot_{row['plot']}.txt")
press.run()
