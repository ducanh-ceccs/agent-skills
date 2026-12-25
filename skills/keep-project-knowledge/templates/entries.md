# Forms for four kinds of entry

Take the one you need and drop the lines that do not apply. An empty field is better than a filled-in guess. The decision form owes its idea to Michael Nygard's decision records and to MADR. "Strongest point for it" and "look at it again when" are there because those are the parts people miss later.

## A finding

```
**<what holds>, when <conditions>.**
How we know:   <measured / computed / read in, with page / told by / inferred from>, <where the evidence is>
On:            <version, data, period, place it was seen on>
Date, who:
How firm:      <checked how; what could overturn it>
Not known:     <where it was not tried>
Also called:   <other names, older names, other language>
```

Filled in:

```
**Traps in the greenhouse catch fewer whitefly from late October on, when the vents stay shut.**
How we know:   counted weekly, `traps/counts_2024.csv`; that the vents are the reason is inferred from the dates
On:            greenhouse 2, yellow cards, autumn 2024
Date, who:     12 November 2024, Lena
How firm:      one autumn; a warm October would tell
Not known:     greenhouse 1 has other vents and was not counted
Also called:   sticky cards, Gelbtafeln
```

## A decision

One row for each, in a table that is corrected in place:

```
| Decision | Why | Holds for | Who, when | State | Look at it again when | Source |
```

State is one of: proposed by <whom>, decided, replaced by <entry>, turned down. How well the choice is supported goes under "Why", not under "State".

When the choice was hard, or others will ask, write it out:

```
### <the choice as a sentence>
State:                    decided by <who> on <date>
Holds for:                <which part, version or period; what it does not cover>
Why:                      <the reason that tipped it>
Passed over:              <option>; strongest point for it: <...>; why not: <...>
Price:                    <what this makes harder>
Look at it again when:    <the event that would remove the reason>
Done so far:              <nothing / in the file ... / seen working on ...>
Source:                   <minutes, message, calculation>
```

Filled in:

```
### Seedlings are watered from below
State:                    decided by Lena on 3 March 2025
Holds for:                trays in greenhouse 2; the outdoor beds stay with the hose
Why:                      damping-off killed a third of the basil trays watered from above in February
Passed over:              drip lines; strongest point for them: half the water; why not: 400 euros before the season
Price:                    trays have to be lifted out after twenty minutes, so somebody must be there
Look at it again when:    the new benches with drains are in
Done so far:              all trays since 5 March
Source:                   `minutes/2025-03-03.md`
```

## A trap

```
**<what goes wrong, in the words of the error or of what one sees>**
Happens when:
Way out:
Why:               <if known; otherwise "not known">
Seen:              <date, version>
```

Filled in:

```
**The label printer prints blank labels**
Happens when:      the roll was changed and the lid closed before the light turned green
Way out:           open the lid, wait for green, close it; switching off and on does not help
Why:               not known
Seen:              May 2024 and again March 2025, printer in the packing room
```

## The first lines of a note that is closed

```
> Replaced by <note, heading> on <date>. Still only here: <what was not carried over, or "nothing">.
```

or, when it was never replaced and only belongs to its day:

```
> Closed record of <date>. What lasts from it is in <note, heading>.
```
