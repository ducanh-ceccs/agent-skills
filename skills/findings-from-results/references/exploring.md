# Exploring results

For when results or a dataset have arrived and nobody has the sentence to write yet. Exploring means asking the results something, and letting the answer decide what to ask next. It fails in two directions. One is the sweep: every column against every measure, forty charts, and nobody has read them. The other is the single cut: the first view gets drawn, the question gets answered from it, and the turn that would have shown something waits until another person asks for it. Going wide is a fair first round when a second one follows, in which somebody reads all of it, sets aside what only comes from the choice of cases or settings, and picks. If you could shuffle the analyses and lose nothing, that second round has not happened yet.

This is a set of ways to look, and few datasets need all of them. Worked cases are at the end.

## Know what you are holding

Before the first pattern, find out what one row stands for, in which unit and period, and which cases are there and which are not. Count the cases that are independent of one another: ten thousand hours from three winters are three winters when the question is about winters. Ask what was put in by hand, such as a monthly profile, a rule or a step in an input, because it will come out again looking like a discovery. Write down along which directions a result can differ here (which unit, when, where, under which setting). That list is shorter than any list of charts, and it shows the direction nobody has looked along.

Then follow a few cases from beginning to end in their smallest unit: one patient's stay, one day at one station. Averages make more sense after that, and errors show early. If what you follow is a model and it does something you cannot account for, settle first whether the model does what you think. That is a job of its own, and no pattern is worth reading before it is done.

## Shape first, then size

Ask where, when, for how long and in what form before you ask how much. Two clinics can lose the same number of hours, one in a few long breakdowns and the other a little every morning. They need different remedies, and the total cannot tell them apart.

A total that stays put is no sign that nothing happened. Parts may have moved against each other, or the same amount may have moved to another place or season. Split it into the parts it is made of before you cut it by whatever column is at hand. A rate has two ways to move: something changed inside the groups, or the groups changed their share. A school's average mark can fall while every class improves, because the weakest class doubled in size. An average over cases that were hit and cases that were not has two as well: how many were hit, and how badly. "Theft costs a shop little on average" may mean a little everywhere or a great deal in a few shops.

When the question is how much, the size is the answer, and the shape tells you whether one number is a fair summary.

**When two versions ran on the same units and you do not know where to look,** let every direction and every pair of directions compete, and hold the winners against the same table with the two versions swapped by lot. What chance reaches in one table out of twenty is no lead. This ran as it stands on `examples/canteens/results.csv`; change the names for yours:

```python
import itertools, numpy as np, pandas as pd
d = pd.read_csv("results.csv")
who = ["school", "year", "week", "day", "week_kind"]
d[who] = d[who].astype(object).fillna("(blank)")
t = d.set_index([*who, "rule"])["without"].unstack()     # stops when two rows are the same case
w = t.dropna().reset_index()
print(len(w), "pairs;", len(t) - len(w), "cases without a partner left out")
x = (w["sign-up"] - w["last week"]).to_numpy()          # one pair for each school and day
print("mean change", round(x.mean(), 2))
x = x - x.mean()                                        # what all share is not a place; without this line the largest groups come first
ways = ["school", "year", "day", "week_kind"]
cuts = {" + ".join(c): w[list(c)].astype(str).agg(" ".join, axis=1) for n in (1, 2) for c in itertools.combinations(ways, n)}

def scan(x):
    t = pd.concat({k: pd.DataFrame({"sum": x, "sq": x * x}).groupby(v.to_numpy()).sum() for k, v in cuts.items()})
    return t.assign(strength=(t["sum"].abs() / np.sqrt(t["sq"])).fillna(0)).sort_values("strength", ascending=False)

rng = np.random.default_rng(1)
by_lot = [scan(x * rng.choice([-1, 1], len(x)))["strength"].iloc[0] for _ in range(200)]
found, limit = scan(x), np.quantile(by_lot, 0.95)
print(round(limit, 1), found[found["strength"] > limit].head(8), sep="\n")
```

There the limit is 3.2, and Mondays (15.2) and the weeks after a trip (13.2, the other way round) stand far above it. The scan treats the pairs as independent, which neighbouring days are only roughly, so it gives leads and no proof. It looks for places where the change differs from the mean change; whether there is a change at all is another question.

## The cut is yours

A threshold, a season, a region, a "top 20" are choices, and the result may be about the choice. Cut where two explanations would show different things, and at the grain at which the thing happens. If it comes in days, a year hides it. Four seasons can hide that one town has its peak in September and another in October.

Then shift the cut and look at three things: what changes, what stays, and whether the group you picked contains the event you are studying at all. The twenty busiest hours need not include a single hour in which someone was turned away. A loop of two lines tries five cuts (`for n in (5, 20, 100, 500): t = d.nlargest(n, "calls"); print(n, said(t), (t.late > 0).sum())`, with `said` from the last section of this page), so there is no reason to stop at the first number that came to mind. A limit set by law or by the field needs its source and no sweep. Once you know whether the result hangs on the cut, move on, since the perfect threshold is seldom the question.

## Go back from where it happened

There are two ways to read a suspected cause. Forward: how often did it occur? Backward: when the thing happened, what was the state of everything else, at that moment and in the hours or weeks before? Forward is easier to count. Backward tells you whether the cause was there when it mattered.

Then turn round. Take every moment that had the same state, and count in how many nothing happened, because what was present at every accident may be present on every other day too. "With the car park full, there were complaints on 21 of 28 days when the lift was broken, and on 9 of 205 when it worked" says more than any share of the complaints. If several cases went through the same days, weather or people, look at the very same moments in the others. That is the best comparison you will get without a new run.

Be careful with shares. That sixty per cent of the losses fall after a change does not make the change responsible for sixty per cent. Some of them would have come anyway, so look at which ones lack any other explanation.

## Everything that has been run, before "always"

One pair of cases speaks for that pair. Before you say that something never moves, or before you ask for a new run, go through what already exists: every year, site, variant. It usually costs minutes. The case that goes the other way is often the one that explains the rest, so look into it before you call it an outlier.

Splitting has its own trap. When a cell holds a handful of independent cases, some pattern will turn up in it, whatever the truth. Say how many cases stand behind what you see.

## Follow what does not fit

The feature you can explain least comes before the next chart, above all when what you are about to say rests on it. It may come from the drawing, the code, an input, or the world, and each is worth knowing early. Suspect the input when a pattern begins exactly where an input changes.

A remark such as "may be an artefact, to be checked" does not hold for long. A few documents later the pattern stands there as a fact and the remark has gone. If you can check now, check now. Not every oddity deserves the chase. One that nothing rests on gets a line.

## Set it beside what is known

Write down what you see first, then compare, or you will see only what others have seen. Three things to hold it against: what the field has published, what really happened, and what your own group found before. If a model marks its worst years, were those bad years for the people who lived through them?

A mismatch tells you where an explanation is owed. A match is welcome and proves little. A model of the future may rightly differ from the past.

## Let the answer ask the next question

This is the step most often left to someone else. After each view, say in a sentence what it shows and what you would now like to know. Some turns that often open something:

| You have just seen | What may be worth asking |
|---|---|
| a difference between two cases | Is it there in every year and place, or does one carry it? What else changed between the two? |
| no change | In which part could it be hidden? Could this view have shown a change at all? |
| everything gathered in one season, place or group | What else is special there? Does it stay when the cut moves? What does an input do there? |
| one case against the others | What does it have that they lack? |
| when something mostly happens | What is lost at that moment? The same failure costs more in the best month than in the worst, and the two calendars need not agree. |
| exactly what you expected | Was it put in? What would have surprised you, and is there a trace of that? |
| a cause that fits | What else would it bring about, and is that there? |
| something nobody can explain | What is the smallest piece of data in which it shows? |

These are starting points. The good question is the one that this particular answer makes possible.

Plots at this stage are for you: many, quick, on the same scales so that they can be compared, and showing single cases and not only means. Polish comes later, for the few that others will see. When the user wants to look for themselves, give them variety, and say beside each view what you noticed.

## Bring it together, and stop

When several views say the same thing, say that thing. Another one will not say it better. Go back over what you have and ask how many different things it tells you, which is usually far fewer than there are analyses. Do this before adding more, since gathering also shows which strong sentence has nothing under it. Be fair in the other direction too: what was new stays new, though it came in an untidy pile.

Stop when the next cut could not change the sentence, or when a different kind of evidence is needed.

## Tell what you saw

Begin with what is going on, in a sentence or two. Then the views that show it best, what does not fit, and the question you would ask next. Say that it came from looking around, and what else you looked at, including what came to nothing. If you tried many cuts and show the most striking one, say how many there were, because the most striking of many looks stronger than it is. A strong conclusion needs a further test, on something that did not suggest it.

A few lines of record are enough: what was looked at, what was seen, what led nowhere.

## Worked cases

All invented.

### The total that did not move (library loans)

A library changed its opening hours. *"Did it change anything?"* Loans over the year: 48,200 before, 48,700 after, one per cent more.

*The single cut:* "No real effect."

*Splitting the total into its parts:* weekday mornings lost 3,900 loans, Saturdays gained 4,400. The two nearly cancel.

*The next question that this makes possible:* are these the same people on another day, or other people? The card numbers say that two thirds of the Saturday loans come from readers who had not borrowed on a weekday for a year.

*Said:* "The number of loans hardly changed. Who borrows did: the mornings lost regular readers and Saturdays brought in people who had stopped coming. I looked at one year on each side and at one branch, so a second branch would be the next thing to check."

### Why twenty? (hospital emergency desk)

An analyst shows which staff were on duty in the 20 busiest hours. Someone asks why 20.

There was no reason. Trying 5 to 500 brings out three things:

1. The number on the slide, 62 % junior staff, runs from 48 to 71 % depending on how many hours are taken.
2. The order of the staff groups stays the same throughout.
3. None of the 20 busiest hours contains a patient who left without being seen. Those left on quiet nights, when one doctor was alone.

The third point turns the figure over. The group had been chosen by how busy it was, and the problem was somewhere else. The next look starts from the 34 hours in which patients left, and not from the busy ones.

### Forward and backward (road accidents)

*Forward:* "It rained on 90 days, and there were 11 accidents on those days." That sounds like something and says little.

*Backward:* take the 40 accidents and write down what each looked like. 11 in rain, about what 90 wet days in 365 would give by chance. 26 of 40 happened within half an hour of dusk, on two roads, both without a verge.

*Against ordinary moments:* those two roads carry a fifth of the evening traffic and have two thirds of the dusk accidents.

*Near misses:* on a third road with the same light and more traffic there were none. It has a verge. This is a lead and not yet a cause, since the roads differ in other ways too.

### The step in October (school absences)

Absences in a model of school attendance pile up in October in every scenario. The first note says: "October is the critical month. May be an artefact of the monthly input, to be checked." Three documents later, October is in the summary, and the second sentence is gone.

What a look at once would have shown: the input for illness is given per month and jumps on 1 October by 40 %. In the daily output the absences rise overnight between 30 September and 1 October, which no illness does. With the input smoothed, the peak is lower by a third and lies in November.

A pattern that begins exactly where an input changes is a question to the input first.

### "Never" (irrigation)

*"Does the schedule change which month the reservoir runs short?"* Two schedules are compared. Both run short in August. "No, it does not."

There were 14 schedules on the disk. In 13 the short month is August. In one, which saves water for the harvest, it is May. That one says more than the other 13: the month is set by when water is held back, and not by the dry season alone. No new run was needed.

### Forty charts (air quality)

A folder holds 43 plots of measurements at six stations. The request is for one more, "maybe by weekday".

Read together, they say three things. Two stations near the ring road follow the traffic. Four others follow the wind. The station at the school does neither, and nobody has remarked on it, though it is odd in eleven of the 43 plots.

So the next step is not chart 44 but the school. Its inlet turned out to stand above a kitchen vent.

### Reading what came back (what the reply looked like)

> The shortage of nurses is a problem of handovers and not of nights. In all three wards the uncovered hours fall between 6 and 8 in the morning, and hardly any fall at night, although the night rota is what everyone talks about.
>
> The figure shows uncovered hours by time of day, one line per ward. Ward C has a second peak at 14:00 which I cannot explain. It starts in March, when its rota changed, so I would look at that next.
>
> This came from looking around in one year of rotas. I also cut by weekday, by season and by seniority, and none of those showed much. Before anyone changes the rota I would check a second year.

## Try one sentence under other choices

The sentence says something about a table: more under the new rule than under the old. This loop asks it again in every part and without every part, and under other cut-offs:

```python
import pandas as pd
d = pd.read_csv("results.csv")
print(d.groupby("rule")[["late", "calls"]].agg(["size", "count"]))    # rows, and rows with a number
d = d.dropna(subset=["late", "calls"])                            # a sum counts a blank as zero
def said(t, what="late", per="calls"):                            # the comparison that the sentence makes: new against old; per=None for totals
    s = t.groupby("rule")[what].sum() / (t.groupby("rule")[per].sum() if per else 1)
    return " against ".join(f"{s[r]:.4g}" if r in s else "nothing" for r in ("new", "old"))
print("all", said(d), "| totals", said(d, per=None))
for by in ["season", "year", "site"]:
    for v, t in d.groupby(by, dropna=False):
        print(by, v, "alone:", said(t), "| without it:", said(d.drop(t.index)))
for n in (5, 10, 20):
    t = d[d.calls >= n]
    print("calls >=", n, said(t), "| rows with the event:", (t.late > 0).sum(), "of", (d.late > 0).sum())
```

Totals compare only when both rules ran on the same rows, so the loop compares shares. Read which choice breaks it. A break that comes from the measuring is about your counting, one that comes from the place or the time is about the world. When the total holds and the parts do not, the total hides a move, and that is often the finding. Look also whether the rows a cut-off picks contain the event at all. The loop tries only what you name and cannot tell whether a choice is defensible, so naming the choice most able to break the sentence remains your part.
