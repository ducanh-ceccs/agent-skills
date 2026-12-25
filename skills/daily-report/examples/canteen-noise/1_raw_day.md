# Raw material, 2026-05-12 00:00 to 2026-05-13 00:00

Times are in UTC+00:00. Working material: it holds private messages and is not an update.

## 1. Sessions

### /home/ann/canteen-noise

**claude/cli 1_mornin**, 4 requests
- 09:05 asked: Marta asked in the thread yesterday whether there is a usual way to place the sound meter in a school canteen. The six guides and studies are in reading/. Read how they do it.
  09:31 came back: Four of the six put the meter at the ear height of a seated child and at least 1 m from any wall. The two others hang it from the ceiling in the middle of the room. None uses a counter. Ours stands on the serving counter, 40 cm from the wall and next to the di ...
  wrote: notes/meter_position.md
- 09:36 asked: So our levels are probably too high. Keep the counter position anyway, otherwise April cannot be compared, and add a second meter at seat height.
  09:44 came back: Noted in notes/meter_position.md. The second recorder has to be set up with the same intervals.
  wrote: notes/meter_position.md
- 09:50 asked: While you are there, check the recorder's clock against the school bell.
  10:12 came back: The recorder still runs on winter time. All times since 29 March are one hour early. The loudest quarter of an hour is 13:10, not 12:10. I corrected the import and made the daily curves again.
  wrote: import_levels.py, figures/daily_curve.png
- 10:15 asked: Ah. Then it is not the overlap of the two year groups. At 13:10 they bring the trays back.
  10:17 came back: The bell plan agrees: both groups are seated from 12:00 to 12:30, and the tray return opens at 13:05.

**claude/cli 2_aftern**, 3 requests
- 14:20 asked: Compare the week with the borrowed ceiling panels with the week before.
  14:52 came back: The week with panels is 2.0 dB quieter on average (68.4 against 70.4 dB). From Wednesday to Friday a fifth of the children were on a trip. On Monday and Tuesday, with normal attendance, the difference is 0.3 dB.
  wrote: notes/panels.md, figures/panels.png
- 14:58 asked: Then we cannot say that the panels help. We need a week with normal attendance.
  15:03 came back: I wrote that into notes/panels.md. The panels stay until 5 June.
  wrote: notes/panels.md
- 15:10 asked: Make the colours of the two weeks easier to tell apart and rename the figure files by date.
  15:21 came back: Done, four files renamed.

**claude/cli 3_late**, 1 request
- 21:40 asked: The school wrote back: they can move year 4 to ten minutes later from 19 May. Put it in the plan and move the second meter to the same day.
  21:46 came back: The plan now has both on 19 May. The week of 19 May has no trips according to the school calendar.
  wrote: PLAN.md

3 sessions, 8 requests; 3 files read

## 2. Commits

none in the window, in 0 repositories

## 3. Files changed and not committed

none found

## 4. Before writing

- what each piece of work was for, which reading is the author's own, and what earlier updates told, are not marked in this sheet
