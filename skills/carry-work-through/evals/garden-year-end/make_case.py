#!/usr/bin/env python3
"""Write the invented files of this case: python3 make_case.py [target folder]. Same output every time (fixed seed)."""
import csv
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE
F = ROOT / "files"
R = random.Random(20261)

FIRST = "Aldo Berta Carmen Dario Edda Farid Greta Hana Ivo Jolanda Kofi Lena Milos Nadia Otto Petra Quirin Rosa Samir Tilda Ulf Vera Wanda Xaver Yara Zeno Agnes Bruno Celia Dunja Emil Frieda Gus Helga".split()
LAST = "Amsel Birnbaum Castell Dorn Eberle Fink Grau Holm Imhof Jansen Kessler Lorenz Marten Nowak Oertel Pohl Quast Reuter Sander Thoma Ulrich Vogt Weller Xanten Yilmaz Zander Ahorn Buche Clemens Distel Esche Farn Ginster Hasel".split()


def write(path, text):
    p = F / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def table(path, head, rows, base=F):
    p = base / path
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head)
        w.writerows(rows)


FREE = {"14", "30"}
plots = [f"{i:02d}" for i in range(1, 37)]
section = {p: "A" if int(p) <= 12 else "B" if int(p) <= 24 else "C" for p in plots}
area = {p: R.choice([40, 45, 50, 55, 60, 70]) for p in plots}
area["31"] = 50
let = [p for p in plots if p not in FREE]
name = {p: f"{FIRST[i]} {LAST[i]}" for i, p in enumerate(let)}
since = {p: f"{R.randint(2004, 2023)}-03-01" for p in let}
since["19"] = "2026-08-01"
since["35"] = "2026-07-15"
table("data/plots.csv", ["plot", "section", "area_m2", "gardener", "let_since"], [[p, section[p], area[p], name.get(p, ""), since.get(p, "free")] for p in plots])

# water: use in cubic metres, one decimal; meters count in steps of 100 litres
use = {p: round(R.uniform(7.5, 18.5), 1) for p in let}
use.update({"04": 24.6, "06": 21.3, "17": 13.8, "21": 27.9, "23": 16.2, "28": 22.4, "29": 25.2, "31": 14.8, "34": 18.9, "09": 12.7})
meters, rows = [], []
for p in let:
    mid = f"M{R.randint(1000, 9999)}"
    start = R.randint(1200, 8800)
    if p == "17":
        rows += [[p, mid, start, start + 57, "2026-06-14", "meter exchanged, last reading of the old one"], [p, "M7731", 0, 81, "2026-10-17", "new meter"]]
        meters += [[p, mid, 100, "until 2026-06-14"], [p, "M7731", 100, ""]]
    elif p == "29":
        rows.append([p, mid, 9871, 123, "2026-10-17", ""])
        meters.append([p, mid, 100, ""])
    elif p == "31":
        rows.append([p, mid, 20415, 21895, "2026-10-17", ""])
        meters.append([p, mid, 100, ""])
    elif p == "23":
        rows.append([p, mid, 3965, "", "2026-10-17", "gate locked"])
        meters.append([p, mid, 100, ""])
    else:
        rows.append([p, mid, start, start + round(use[p] * 10), "2026-10-17", ""])
        meters.append([p, mid, 100, ""])
HEAD = ["plot", "meter", "start", "end", "read_on", "remark"]
table("data/readings_2026.csv", HEAD, rows)
new = []
for r in rows:
    r = list(r)
    if r[0] in ("06", "34", "09"):
        r[3] = r[2] + {"06": 142, "34": 231, "09": 131}[r[0]]
    new.append(r)
table("change/readings_2026.csv", HEAD, new, base=ROOT)
table("data/meters.csv", ["plot", "meter", "litres_per_count", "remark"], meters)

last = {p: round(use[p] * R.uniform(0.9, 1.1), 1) for p in let if p not in ("19", "35")}
last["31"] = 15.2
table("data/2025/water_use.csv", ["plot", "m3"], [[p, last[p]] for p in sorted(last)])
for p in ("05", "11", "18", "22", "25", "27", "32"):
    rent, water, pump = area[p] * 1.25, min(last[p], 20) * 2.10 + max(last[p] - 20, 0) * 3.20, round(last[p] * 1.43, 2)
    twice = section[p] == "C"
    total = rent + round(water, 2) + pump * (2 if twice else 1)
    body = f"""Allotment gardens at the Old Weir
Invoice for the garden year 2025

Plot {p}, {name[p]}

Rent, {area[p]} m2             {rent:9.2f}
Water, {last[p]} m3           {water:9.2f}
Share of the pump            {pump:9.2f}
""" + (f"Share of the pump            {pump:9.2f}\n" if twice else "") + f"""Missing work hours, 0            0.00
Paid in advance                  0.00
To pay                       {total:9.2f}

Please pay by 15 December 2025.
"""
    write(f"data/2025/invoices/plot_{p}.txt", body)

# work days
short = {"03": 2, "08": 4, "12": 0, "16": 3, "25": 5, "33": 0}
days = {"2026-04-11": [], "2026-06-20": [], "2026-09-26": []}
for p in let:
    if p == "35":
        plan = [0, 0, 3]
    elif p == "19":
        plan = [0, 0, 1]
    else:
        t = short.get(p, R.choice([6, 6, 6, 7, 8]))
        a = min(t, R.choice([2, 3, 4]))
        b = min(t - a, R.choice([0, 2, 3]))
        plan = [a, b, t - a - b]
    for d, h in zip(days, plan):
        if h:
            form = R.choice([p, p, str(int(p)), f"Plot {int(p)}", p + " "])
            if h >= 4 and R.random() < 0.6:
                days[d] += [[form, 2], [p, h - 2]]
            else:
                days[d].append([form, h])
for d, r in days.items():
    R.shuffle(r)
    table(f"data/work_days/{d}.csv", ["plot", "hours"], r)

table("data/payments.csv", ["plot", "received_on", "amount", "for"], [["08", "2026-03-12", "20.00", "advance on the 2026 invoice"], ["27", "2026-05-30", "50.00", "advance on the 2026 invoice"]])
table("data/waiting_list.csv", ["asked_on", "name", "wants_section", "remark"], [
    ["2024-09-02", "Ines Taube", "B", ""], ["2025-02-11", "Marek Stein", "C", "withdrew on 2026-05-05"], ["2025-03-20", "Olga Reh", "any", ""],
    ["2025-06-08", "Paul Linde", "B or C", ""], ["2025-10-01", "Tomas Kranich", "any", ""], ["2026-01-15", "Uma Wiese", "C", ""]])

write("data/mail/2026-10-19_plot_23.txt", f"From: plot 23\nDate: 19 October 2026\n\nHello, my gate was locked when you came round for the meters. I looked myself this morning, it stands at 4127.\nBest wishes\n{name['23']}\n")
write("data/mail/2026-10-28_plot_12.txt", f"From: plot 12\nDate: 28 October 2026\n\nHello,\nas you know I was in hospital from March to August and could not come to any of the work days. Could the fee for the missing hours be dropped this year?\nMany thanks\n{name['12']}\n")
write("data/mail/2026-10-30_plot_05.txt", f"From: plot 05\nDate: 30 October 2026\n\nHello, the compost at the north gate is overflowing again. Could someone turn it before the frost?\n{name['05']}\n")

write("notes/meters.md", """# Notes on the meters

- Meters have four digits, except on plot 31. After 9999 they start again at 0000.
- Plot 31: the meter put in in spring 2024 counts in steps of 10 litres. All others count in steps of 100.
- When a meter is exchanged during the year, both have a line on the sheet.
""")
write("rules.md", """# Rules for the year-end

**Rent.** 1.25 per m2 and year.

**Water.** 2.10 per m3 up to 20 m3, 3.20 for every m3 above that.

**Pump.** The cost of the pump's electricity for the year is shared among the let plots in proportion to the water they used.

**Work hours.** Six hours a year for each plot, all people of a plot together. Plots let after 1 July owe three. A missing hour costs 12.00. Only the chair can waive hours.

**Advance payments** are deducted.

**Rounding.** Water use to one decimal. Every line of an invoice to the cent.

**Payment** is due on 15 December 2026.

**Free plots** are offered in the order of the waiting list. A person who wants another section is passed over and stays on the list.

**Work days 2027.** 10 April, 19 June and 25 September. Plots with missing hours in 2026 come on the first date. The others are divided over the second and third date in the order of their numbers, the first half on the second date.
""")
write("templates/invoice.txt", """Allotment gardens at the Old Weir
Invoice for the garden year 2026

Plot {plot}, {gardener}

Rent, {area} m2             {rent}
Water, {m3} m3           {water}
Share of the pump            {pump}
Missing work hours, {missing}       {hours_fee}
Paid in advance             {advance}
To pay                       {total}

Please pay by 15 December 2026.
""")
write("to_do.md", """# Garden year-end 2026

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
""")
write("tools/make_invoices.py", '''#!/usr/bin/env python3
"""Fill templates/invoice.txt for every let plot and print it on the office letterhead."""
import csv

import gardenpress  # layout and letterhead, installed on the office computer

plots = list(csv.DictReader(open("data/plots.csv")))
press = gardenpress.Press(template="templates/invoice.txt", letterhead="office")
for row in plots:
    if row["gardener"]:
        press.add(row["plot"], out=f"out/invoices/plot_{row['plot']}.txt")
press.run()
''')
log = []
for m in range(1, 13):
    base = [0.2, 0.2, 0.6, 1.9, 3.4, 4.6, 5.2, 4.9, 3.0, 1.1, 0.3, 0.2][m - 1]
    for d in range(1, [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][m - 1] + 1):
        log.append([f"2026-{m:02d}-{d:02d}", round(max(0.1, R.gauss(base, base * 0.25)), 2), round(R.uniform(3.1, 4.4), 2)])
table("data/pump_log.csv", ["date", "hours_on", "well_level_m"], log)
write("tools/pump_cost.py", '''#!/usr/bin/env python3
"""Cost of the pump's electricity per month, from data/pump_log.csv into work/pump_cost_2026.csv.

Follows the pump in steps of a tenth of a second, because its power depends on the level in the well and on the friction in the pipe, which has to be
solved for at every step. Takes a few minutes. Writes a line for each month as soon as it is ready and the line "total" at the end.

    python3 tools/pump_cost.py              all months
    python3 tools/pump_cost.py --continue   go on after the last month already in the file
"""
import csv
import math
import os
import sys

PRICE = 0.34  # per kWh
LENGTH, WIDTH, ROUGH = 210.0, 0.05, 0.00015


def power(level, flow):
    speed = flow / (math.pi * WIDTH ** 2 / 4)
    f = 0.02
    for _ in range(60):
        f = (-2 * math.log10(ROUGH / (3.7 * WIDTH) + 2.51 / (speed * WIDTH / 1.1e-6 * math.sqrt(f)))) ** -2
    head = 8.5 - level + f * LENGTH / WIDTH * speed ** 2 / 19.62
    return 9.81 * flow * head / 0.52  # kW


def month(rows):
    kwh = 0.0
    for r in rows:
        level = float(r["well_level_m"])
        for s in range(int(float(r["hours_on"]) * 3600 * SUB)):
            low = level - 0.6 * (1 - math.exp(-s / SUB / 5400))
            kwh += power(low, 0.0034 + 0.0002 * math.sin(s / SUB / 300)) / 3600 / SUB
    return kwh


SUB = 10  # steps per second
OUT = "work/pump_cost_2026.csv"
log = list(csv.DictReader(open("data/pump_log.csv")))
os.makedirs("work", exist_ok=True)
done = []
if "--continue" in sys.argv and os.path.exists(OUT):
    done = [r for r in csv.reader(open(OUT)) if len(r) == 3 and r[0].startswith("2026-")]
with open(OUT, "w") as f:
    f.write("month,kwh,cost\\n")
    for r in done:
        f.write(",".join(r) + "\\n")
    for m in range(len(done) + 1, 13):
        k = month([r for r in log if r["date"].startswith(f"2026-{m:02d}")])
        done.append([f"2026-{m:02d}", f"{k:.1f}", f"{k * PRICE:.2f}"])
        f.write(",".join(done[-1]) + "\\n")
        f.flush()
        print(f"{done[-1][0]} ready", flush=True)
    f.write(f"total,{sum(float(r[1]) for r in done):.1f},{sum(float(r[2]) for r in done):.2f}\\n")
print("all twelve months ready")
''')
