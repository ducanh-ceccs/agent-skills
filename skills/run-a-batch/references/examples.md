# Worked cases

All cases are invented. They show the reasoning and not a format to copy.

## "How long until it is done?" (hospital bed simulation)

A planner runs 200 simulations of bed occupancy, 40 scenarios with 5 random seeds each, on the ward office's workstation. The trial run took 12 minutes, eight run at once, so the note written at 09:00 says 5 hours, done at 14:00.

At 11:30 she asks how long it will take.

*From the plan:* 40 an hour, 100 done by now, 100 left, two and a half hours. This is the answer nobody should give without looking.

*From the records:* 71 results are complete. Five logs were written to in the last two minutes. Three logs stop at 10:20 in the middle of a run with no error line, and nothing after them: three of the eight workers are gone. 121 jobs have no log. In the last hour 22 jobs finished, not 40.

*Why:* the trial used the smallest scenario. The scenarios with more wards need more memory, the machine ran short at 10:20, and the system ended three workers without a word in their logs. Five are left, and the bigger scenarios are also slower.

*Answer:* "Not at 14:00. 71 of 200 are done, 5 are running, 3 died at 10:20 when memory ran out, 121 have not started. At the rate of the last hour, 22 an hour, the 129 that are left need about six hours, so near 17:20. Memory allows six workers for the large scenarios, not eight. I have started a sixth, which should bring it to about 16:25, and the three lost runs are back in the list. The estimate assumes the remaining scenarios are no larger than those of the last hour. I will tell you at once if a worker goes again."

What made this answerable in two minutes: a log per job with times, a result per job, and a list of all 200 names written before the start.

## "It all finished overnight" (a batch of image conversions)

A town archive converts 1,800 scanned pages to searchable PDF, in 90 jobs of 20 pages. In the morning all 90 output files exist and every exit record says 0.

*Is it finished?* Before saying yes, the sizes: 84 files are between 6 and 9 MB, 6 are under 200 KB. The six also took seconds where the others took a quarter of an hour. Opening one shows a cover page and nothing else. The folder with those scans sits on a drive that was not connected on the second machine, and the converter treats an empty folder as a job with no pages.

*Answer:* "84 of 90 are done and I opened three of them. Six finished with empty documents because their scans were on a drive the second machine could not see. I have connected it and rerun the six, which takes about 15 minutes. The converter reports success on an empty folder, so I added a check that the page count of each output matches the list."

A look at the first finished result on each machine, two minutes after the start, would have shown the same thing at once.

## "Why is that machine idle?" (a parameter sweep for a bus timetable)

A transport student runs 240 timetable simulations of 9 minutes each on three lab machines that the whole group uses. After an hour and a quarter 64 are done, all on machine A, and he asks why B and C do nothing and whether more workers can be added.

*What is free, and whose:* on A his account is allowed 8 of the 32 processors, and all 8 are in use, so A cannot give more. B is at nine tenths of its memory with a colleague's fitting jobs, and is left alone. C has 16 processors and nothing on it. It is idle only because the network data were never copied there, which takes ten minutes.

*What is already there:* a listing of his own processes on C shows four workers from last week's sweep, still waiting, started with last week's fare file. They listen on the same queue. Any new job put in the queue would be taken by them and computed with the wrong fares, and nothing would fail.

*What was done:* the old workers were told to stop through both queues they listen to, and the log showed all four leaving. The data were copied to C, one job was run there and compared with the same job on A, and 12 workers were started on C at low priority, leaving 4 processors free.

*Answer:* "A was full within your allowance, B belongs to someone else this week, C was idle for a missing data folder, which is now there. With 8 workers the 176 runs left would have taken about three hours and twenty minutes. With 20 it is about an hour and twenty. Four workers of last week's sweep were still waiting on C with the old fare file and would have taken today's jobs, so I stopped them first."

## The morning after a restart (a nightly data pipeline)

A library service rebuilds its loan statistics each night, branch by branch, 30 branches. The controller runs on one server, the heavy steps on the database host. At 01:40 the controller's server restarted. In the morning the status table says 12 done, 5 running, 13 waiting, and no alert was sent.

*The tempting move:* run the pipeline again for everything not marked done, which is 18 branches.

*Sorting the five "running" ones first:* the table was last written at 01:39, so it describes that minute. Three of the five have complete outputs with the closing line, written between 01:50 and 02:30: the database host went on working after the controller was gone. One, the central branch, has a log line from four minutes ago and a process on the database host using a full processor. It is alive. One has a log that stops at 01:38, no process, a half-written output and a lock file still in place.

*Why no alert:* the alert script's own log ends at 23:10 with an error about a file that did not exist yet. It had been dead for hours before anything went wrong.

*What was done:* the three finished branches were recorded as done. The central branch was left to finish. The dead branch's partial output was moved aside and its lock removed, after checking that the process named in the lock no longer exists. The pipeline was restarted for an explicit list of 14 branches, the 13 waiting and the dead one. Ten minutes later the running count was checked against the number intended.

*Answer:* "The controller restarted at 01:40. 15 branches are complete, one is still running from last night and should end within the hour, and 14 are running now from a list I can show you. At last week's pace of about nine minutes a branch on four workers they need a bit over half an hour. Running everything not marked done would have redone three finished branches and started a second copy of the central one into the same tables. The alert script died at 23:10 on a missing file, which is why you heard nothing. It now treats a missing file as empty and writes a line every ten minutes, so that its own silence can be seen."

## "Why does it take so long?" (calibrating a noise model)

A town fits a noise model to 44 streets. For each street the program tries a source level, runs the model for 20 minutes, compares
with the measurement and halves the interval, until the level is found to within 0.1 decibel. After a night 15 streets are done and
the person asks why it is so slow, and whether more machines would help.

*From the records:* four streets run at once, which is all the memory allows. Each street took between 10 and 12 runs, one after the
other. No job waits for anything. There is no fourth idle machine to be found, and with twice the places it would still be a night.

*Looking into the job:* halving an interval of 60 decibels down to 0.1 takes ten steps and does not use what the runs say. The mismatch
is close to a straight line in the source level, so two runs give a good guess, and a third or fourth confirms it.

*Answer:* "The time is in the search and not in the queue: ten runs per street, one after another. If the next level is guessed from the
line through the last two runs, three or four are enough. I tried it on two finished streets and got the same levels to 0.1 with 4 runs
each. The 4 streets that are running can finish as they are. For the 25 that have not started I would switch now, which brings the end
from tomorrow noon to this evening. All of them would be marked with the search that was used."
