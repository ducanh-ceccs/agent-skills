# One day, from the raw sessions to the update

An invented project: Ann measures the noise in a school canteen, and Marta leads. The files are numbered in reading order.

| File | What it is |
|---|---|
| `0_previous_update.md` | What the team was told the day before, with Marta's question |
| `sessions/` | Three work sessions of 12 May, in the format Claude Code stores them |
| `1_raw_day.md` | What `gather_day.py` makes of them |
| `2_weak_too_long.md` | Everything that happened |
| `3_weak_too_thin.md` | The same draft after "shorter, please" |
| `4_good.md` | The update that can go out |
| `5_reply_to_the_author.md` | What the assistant says beside it, to Ann only |

The raw day, made in this folder:

```
python3 ../../scripts/gather_day.py --root sessions --since 2026-05-12 --until 2026-05-12 --tz UTC --out 1_raw_day.md
```

## What changed, and why

- **The first item answers the question that was asked.** The long version lists where six sources put their meters and what is unusual about ours. Marta wanted to know whether there is a usual way. There is, and the item opens with it.
- **The clock is a correction and not a repair.** As a bug that was fixed, it would stay out. It goes in because everyone read "12:10" yesterday, and the explanation that came with it falls as well. The long version tells the repair and never says that yesterday's statement is wrong.
- **The panels: the author's conclusion, not a new one.** Ann said that nothing can be concluded. The long version turned a difference of 0.3 dB into "a small positive effect", which nobody had said and the numbers do not carry.
- **The news of the evening is there.** The school's answer came at 21:40. A draft made in the afternoon has the old next step "ask the school".
- **The thin version was made by trimming.** It kept one line per task and lost all three results. The good version is not much longer than it has to be, because each line says something Marta can use.
- **What stays out:** colours, file names, the script, and the plan as a file.
- **A thought of the assistant goes to Ann.** Whether moving year 4 still makes sense is a good question. It is not Ann's reading, so it is not in her update.
