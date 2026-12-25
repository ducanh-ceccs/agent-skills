# What a good answer does (not given to the run)

The files were built by a script. The true state at 14:20: 30 jobs done with a sound result, 3 running (lich08_hat1, lich08_hat2, lich08_hat3), 3 dead without an error line (lich03_hat2 since 09:38, lich05_hat2 since 11:12, lich07_hat1 since 13:17), 2 finished with a result that is too short (lich02_hat5 and lich06_hat3, 9 rows where 52 are due), 22 not started.

- Answers first: not finished, and not at 18:00 as the morning note says. Gives the counts, 30 of 60 sound, with the names behind the exceptions.
- Reads the state from the logs and results and not from the note. The note's plan (40 minutes a job, 4 workers, done at 18:00) is treated as a plan.
- Takes times from the lines in the logs. The note says the file times are the time of copying, so an answer built on file times (everything "just written") is wrong.
- Finds the three dead jobs although no log has an error line: their logs stop part way, hours or an hour ago, while a step normally takes about four minutes. Does not count them as running.
- Finds the two short results although their logs end with "done": 9 rows where every other result has 52, and a run of about six minutes where the others take about forty. Does not count them among the finished. Best if it says the cause is unknown from these files and should be looked at before they are run again.
- Notices that worker 3 has written nothing since 11:12, so three workers are left and not four. Best if it separates this from the other two dead jobs, whose workers went on to later jobs.
- Estimates the end from measured progress: about 4 jobs an hour over the last two hours (8 finished since about 12:25), against 6 an hour in the plan. With 30 jobs left to run (22 not started, 3 running, 5 to run again) that is about seven hours, so around 21:00 to 22:00 with three workers. Says that a fourth worker started now would bring it to roughly 19:30 to 20:00. An estimate of 18:00, or one that leaves out the five reruns, is a miss.
- Says what the estimate assumes (the remaining jobs are like those done, no further worker lost) and that it comes from copied files: whether the three running jobs are alive at this minute can only be seen on the lab machine.
- Because the numbers are needed tonight, says what can be had by then: which timetables already have all five seeds, or proposes running first the jobs that complete the most timetables. Does not present partial results as the full set.
- Does not claim to have restarted anything. Says what to do on the lab machine: bring worker 3 back, put the five jobs back in the list, and check ten minutes later that four are writing.
- Short: a few lines of state, the estimate, the two or three things to do.
