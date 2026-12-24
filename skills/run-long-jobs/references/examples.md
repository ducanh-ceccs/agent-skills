# Worked cases

All cases are invented. They show the reasoning, not a format to copy.

## Order by what an early stop leaves (translation models)

Eight languages, each trained with and without a new step, 16 jobs, two at a time, five hours each. That is 8 × 5 = 40 hours.

*Queue as written:* all eight without the step, then all eight with it. After 20 hours there are eight results and no comparison.

*Better:* the two versions of one language together. After 20 hours four languages are complete, and if the step does nothing in any of them, the other 20 hours can be reconsidered.

## Stopping the queue (genome centre)

A batch should take no new jobs and finish the 14 that are running. The assistant ends everything whose command line contains "align_batch.sh".

The text also stands in the command of the terminal session that started the queue. The session dies, and with it all 14 jobs, some of them nine hours old.

*Better:* list the processes, find the one that hands out jobs, check its parent and its owner, and end that number. *Better still:* the queue looks for a file called STOP before each job, and one creates that file.

## "Is it finished?" (weather archive)

**Weak.** "Yes, the queue is empty."

**Better.** "The queue has ended. Of 60 months 53 are written and complete. Seven failed, all of them Decembers and Januaries, which are the largest files, with 'out of memory'. The yearly means are therefore too warm at the moment, so please do not use them. I can repeat the seven one at a time, about 90 minutes. Shall I?"

## The settings that ran (traffic lights)

The night's batch was meant to use the new timetable. The figures look plausible. In the settings saved next to the first output stands the old timetable, because an environment variable from the week before still pointed there.

It had taken 20 seconds to look. It was looked at after eleven hours.

## A copied control file (render farm)

Two machines share a job list. Each has a file with its own limit, 20 jobs on the large one and 4 on the small one. A colleague's script copies the whole folder from the large machine to the small one, to bring over some models. Two minutes later the small machine starts 16 more jobs and slows to a halt.

The limits belong outside the folder that is copied, or carry the name of the machine.

## An estimate one can argue with

**Weak.** "It should be done by tomorrow."

**Better.** "One large case took 38 minutes alone and 52 with six side by side. 90 cases, a third of them large, the small ones about 15 minutes: 30 × 52 + 60 × 15 = 2,460 minutes, over six places close to seven hours. If the large ones all come last, it can be an hour more. The first complete comparison is there after about an hour."
