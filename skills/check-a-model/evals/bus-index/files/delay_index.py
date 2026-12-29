# delay index for the annual report
# input trips.csv, output results/index.csv and results/summary.txt
import csv, random, math
rows = []
f = open("trips.csv")
r = csv.DictReader(f)
for x in r:
    rows.append(x)
f.close()
print("read", len(rows))
# clean
last = 0.0
clean = []
for i in range(len(rows)):
    x = rows[i]
    if x["delay_min"] != "":
        d = float(x["delay_min"])
    else:
        d = 0
    if not d:
        d = last      # sensor gave nothing, take the last value
    last = d
    if d > 60:
        d = 60.0
    if d < -5:
        d = -5.0
    clean.append([x["date"], x["line"], x["stop"], int(x["passengers"]), d])
# all lines
lines = []
for c in clean:
    if c[1] not in lines:
        lines.append(c[1])
# index per line and day, weighted with passengers
days = []
for c in clean:
    if c[0] not in days:
        days.append(c[0])
result = []
for l in lines:
    dayvals = []
    for day in days:
        s = 0
        w = 0
        for c in clean:
            if c[0] == day and c[1] == l:
                s = s + c[4] * c[3]
                w = w + c[3]
        if w > 0:
            dayvals.append(round(s / w, 1))
    dayvals.sort()
    med = dayvals[len(dayvals) // 2]
    mean = sum(dayvals) / len(dayvals)
    p90 = dayvals[int(0.9 * len(dayvals))]
    result.append([l, len(dayvals), round(mean, 2), med, p90])
# uncertainty of the mean over all lines, bootstrap over days
random.seed(7)
for x in result:
    vals = []
    for day in days:
        s = 0
        w = 0
        for c in clean:
            if c[0] == day and c[1] == x[0]:
                s = s + c[4] * c[3]
                w = w + c[3]
        if w > 0:
            vals.append(round(s / w, 1))
    means = []
    for b in range(400):
        t = 0
        for k in range(len(vals)):
            t = t + vals[random.randrange(len(vals))]
        means.append(t / len(vals))
    means.sort()
    x.append(round(means[10], 2))
    x.append(round(means[389], 2))
# sort, worst first
result.sort(key=lambda x: -x[2])
o = open("results/index.csv", "w")
o.write("line,days,mean,median,p90,low,high\n")
for x in result:
    o.write(",".join(str(y) for y in x) + "\n")
o.close()
late = [x[0] for x in result if x[2] > 3]
o = open("results/summary.txt", "w")
o.write("Most delayed line: %s (%.2f min)\n" % (result[0][0], result[0][2]))
o.write("Lines above 3 minutes: %d (%s)\n" % (len(late), ", ".join(late)))
o.close()
