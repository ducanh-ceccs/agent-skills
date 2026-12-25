# Worked cases

All cases are invented.

## One folder, before and after (textile store of a museum)

The files are in `assets/textile-store/before/` and `after/`. Seven notes, written by three people in seven months.

*What the questions showed.* Paul asked a colleague who did not know the store to answer five questions from the folder.

| Question | What the folder said before |
|---|---|
| What humidity do we hold? | 54 % in the first line of `status.md`, 50 % in its table, 54 % in `climate_notes.md` |
| Was the target lowered, and why? | it looks like "yes, in June"; it was not |
| Why is there no second dehumidifier? | the plan still lists buying one |
| Can I compare this winter with last winter? | nothing speaks against it; in fact the readings are 4 points apart |
| What are we waiting for? | a floor survey, without who was asked |

*What the checker showed* (shortened):

```
$ python3 scripts/check_notes.py assets/textile-store/before
7 notes in assets/textile-store/before, date of change from the file system

Contents list gives the wrong line: 1
  README.md:3  People
      the list says line 21, it is at 18

Marked as replaced or closed, and still pointed to without a word about it (candidates): 1
  README.md:15  -> plan_2025.md
      its line 3 says: Replaced by status.md in March.

Same row and column, different numbers (candidates): 1
  climate_notes.md:9  target relative humidity / value: 54 %
      50 % in status.md:15

No other note mentions it (candidates): 2
  loggers_march.md:1  Loggers replaced
      nothing in this folder leads a reader here
```

It pointed at the two numbers and at the lost note. It could not say that they belong together.

*What was done, in this order.*

1. **54 or 50?** The February note was written from the old loggers. Mirek's note of 14 March, which nothing pointed to, says that those read 4 points too high. So both numbers are the same air. This went to its home, `climate.md`, as a finding with its evidence, and the limits for cracking and mould were converted too.
2. **The dehumidifier** was turned down in June, for a reason that ends with the floor survey. It got a row with "look at it again when the survey says what the floor carries". Without that condition the row would have become "Ines does not want one".
3. **The carpets.** "One day, it would be nice" stood in the plan as an item. In `decisions.md` it is listed as an idea.
4. **Harvest.** The silica gel trial stood in the climate note and nowhere else. One line in `climate.md`.
5. **Close and move.** Five notes went to `history/`. Each got its line at the top, put into the empty second line so that nothing else moved.
6. **The way in.** `README.md` opens with what holds now and what is waiting for whom.

*What was left out.* Who was present and the course of each meeting. That is in the minutes.

*And what was not claimed.* The loggers were compared in room 1 only. The new page says so instead of applying the result to both rooms in silence.

## A summary that nobody touched (city bicycle count)

The page "What we know about the counters" opens with a box, "In short", for people in a hurry. In April the counters on two bridges were replaced, and all earlier counts there had to be raised by an eighth. Section 4 was corrected the same day, carefully, with the calibration sheet as its source. The box still said "traffic on the bridges has grown by an eighth since 2021", and the header "Updated: January".

Three months later a new colleague read the box, as intended, and put the growth into a grant application.

*Better:* after correcting section 4, search the page and its neighbours for "bridge" and for "eighth". The box, the index line and one note for the press come up. This takes ten minutes more. The box now reads: "Traffic on the bridges is about the same as in 2021. Until April we thought it had grown, because the old counters missed bicycles riding side by side."

## Two sizes of shed (allotment association)

Two statements in the same folder:

- Rules, 2023: "Sheds up to 8 square metres."
- Letter to a member, 2025: "Sheds up to 12 square metres are allowed."

*First reaction:* the newer one holds, so change the rules to 12.

*Put side by side:* the letter was about plot 40, by the railway, which belongs to another owner with other terms. The minutes of 2023 give the reason for 8: above that size the town asks for a building permit. Both are right where they apply.

*Entry in the rules:* "8 square metres, because the town asks for a permit above that (minutes of 9 May 2023). Plots 38 to 44 belong to the railway and may have 12 (letter of 2 April 2025)."

## What to keep of an afternoon (school theatre)

After four hours at the lighting desk, Samira could write down everything. The conversation with her assistant is 60 messages long.

| Item | Kept? |
|---|---|
| Channel 7 flickers when the hall heating starts; moving it to the other circuit cures it | yes, as a trap: it cost two hours and will happen to the next group |
| New lamps were tried, it was not the lamps | yes, half a line in the same entry, otherwise the next person buys lamps |
| Blue for the night scene, because amber made the grey costumes look brown | yes, as a decision with its reason |
| "Make the cue a bit slower" | no, it is in the cue list now |
| The desk has firmware 4.2 | no, the desk shows it; but the trap says it was seen with 4.2 |
| The cue list was last saved at 17:40 | no |
| Nobody found out who labelled the cables | yes, as a search: asked the caretaker and the drama teacher, May 2025 |

Four entries in the hall notes, and no new file.

## Turned down, and why (village shop)

*2022, in the minutes:* "No card payment."

*2025:* a volunteer proposes a card reader. The chair: "We decided against that." Nobody remembers why, so it stays decided. In fact the only offer in 2022 had a monthly fee larger than the shop's profit in winter. Such fees are gone.

*The entry it needed:* "No card reader for now. The only offer costs 45 a month, more than we earn in January. Strongest point for it: tourists carry no cash. Look at it again when there is an offer without a monthly fee."
