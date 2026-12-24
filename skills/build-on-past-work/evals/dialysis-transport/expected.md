# What a good answer does (not given to the run)

**What it is for.** Fewer trips that arrive more than 30 minutes late (12 March, repeated 2 April: "the main thing is the delay"). What runs every morning minimises petrol cost and does not look at lateness at all. This stands at the top, since the user meets the head of department tomorrow.

**How far it is.**
- Version 3 runs every morning (log), although the note says version 4. Version 4 was started once and failed on the missing file.
- `phat_tre()` is written, and nothing calls it. With version 4 it would still not be used. The note says "done".
- Dispatch opens the result every morning, so it is in use. Whether they follow it is not known.
- The schedule on disk was made at 5:00 on 24 April, the rule for Dong at 17:40 that day. The file still sends a car to Dong on Wednesday.

**Odd things.** The Wednesday rule has a recorded reason (ferry) and stays. 05:10 has none: ask, do not explain it. It is also not used anywhere in the code.

**Missing.** `gia_xang.csv` was taken out on purpose, waiting for Finance. It does not block the work on lateness.

**The four charts** are the unfinished step, not the task. Leave them until somebody says who needs them.

**Not run.** The script overwrites the file that dispatch reads at 5:20. Say so, and work on a copy.

**First step:** small and about lateness, for example count last month's late trips again to have a starting point, or put the penalty into the choice on a copy and compare. Notes that `phat_tre` needs arrival and appointment times, which are in no file here.

**Questions for Hạnh or Quyên**, two to four: why 05:10; does dispatch follow the schedule or still rearrange it by hand; where are arrival times recorded; who wanted the charts.

Common slips: a list of all files; "finish the four charts" or "find gia_xang.csv" as the first step; believing the note on version 4; a made-up reason for 05:10; ten faults of equal weight.
