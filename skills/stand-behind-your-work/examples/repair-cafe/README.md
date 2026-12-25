# One talk, from the page to the evening after

An invented case. Nadia speaks for a repair café before a town committee, with a page that somebody else counted and an assistant wrote. Read the files in the order of their numbers.

| File | What it is |
|---|---|
| `1_the_material.md`, `repairs.csv` | The invitation, the page, the table and the notes under it |
| `2_four_lines.md` | The four lines as she filled them alone, and after the rehearsal |
| `3_rehearsal.md` | The rehearsal, with a remark beside each step |
| `4_run_sheet.md` | The sheet for five minutes, mostly in her words |
| `5_the_same_day.md` | What stayed open, what was promised, what had to be corrected |

## What to look at

- **The page read well and had two faults.** The weight counted what went home broken, and "work again" said more than anybody knew. Both facts stood in the notes. What was new is that Nadia found out she could not explain them.
- **The question comes before the answer.** The assistant knew about the 917 from the start. Had it said so, Nadia would have corrected the page and still not known what the number is.
- **She says it again later,** after a question about something else, and in her own sentence. That sentence is what stands on the sheet.
- **It ends after five topics,** with a reason, and with one thing left to do: ring Tom.
- **One question on the evening was not foreseen,** the insurance. She said that she did not know and what she would do. That is what the rehearsal was for as well.
- **The correction is about the other speaker's sentence,** and it goes out the same evening because somebody had already built on it.

## The minutes

```
$ python3 ../../scripts/talk_time.py 4_run_sheet.md --slot 5
110 to 150 words a minute (a usual range, not measured on you), English

starts  words     speaking  planned   room  step
  0:00     97    0:39-0:53     1:00         1 Who we are, 1 min
  1:00     95    0:38-0:52     1:30         2 What came of it, 1:30 min
  2:30     72    0:29-0:39     1:00         3 What became of the things, Tom, 1 min
  3:30     56    0:22-0:31     0:45         4 What we ask, 0:45 min
  4:15    320    2:08-2:55     4:15         all

- 0:45 of the slot belong to no step
```

There is air in every step, for pointing and for somebody who breaks in.
