---
name: run-a-batch
description: Start, watch, stop and restart many long computations so that their state is always known. For launching model runs or conversions, "is it finished?", "how long still?", "what is running?", "why so slow?", a run that looks dead, or a crash. Not for choosing runs, or one short command.
---

# Run a batch

A batch of long runs fails quietly. A job dies without an error line, a worker stops and its queue waits, a result is written half, and nothing looks wrong until someone asks. Two mistakes then cost more than the failure itself: taking a living job for dead and starting it a second time into the same files, and taking a dead batch for a slow one and waiting another night.

What follows is what usually helps, with the reason. Five jobs of two minutes need almost none of it. Rules in the user's own environment about machines and permissions take precedence. `references/examples.md` has five worked cases, `references/launchers.md` the command lines for xargs, GNU parallel, Slurm and several machines.

Paths such as `templates/...` and `references/...` start at the folder that holds this file, not at the folder you are working in.

## Start it so that it can be watched

Whether a batch can be watched is decided at launch, and is hard to add once sixty jobs are running. `templates/batch.sh` does it for one machine with what every Linux has. Copy it beside a list of job names and fill in the block at the top: what one job does, which files it reads, how many at once, a time limit. One job writes one file; pack several with `tar`. Then

```bash
./batch.sh try       # the first job, alone: does it work, how long, how much memory, does it read a file you did not name?
./batch.sh start     # the rest; it outlives the terminal and the chat session
./batch.sh status    # done, running, failed and why, died, waiting, out of date; the rate; the smallest results
./batch.sh places 6  # from now on six at once, or two
./batch.sh stop      # nothing new starts; start again later with the same command
```

Two things about a result are easy to get wrong, and a file that is there says nothing about either. **Is it whole?** A job that fails leaves half a file, and the next attempt may end well without writing. **Is it made from what is there now?** After an input or the program has changed, "exists already, skip" hands you the old answer. The template removes leftovers before a job, gives a result its name only when the job ended without an error and wrote something, writes beside it (`from/`) the command and the checksums of everything it was made from, and makes it again when one of them differs; the older one goes to `old/`. It knows only the files that `made_from` names, so name the settings, the shared table and your own modules too. `try` lists what the job opened and you did not name, where `strace` is installed.

Under another launcher on one machine (GNU parallel, pueue, Snakemake) let that call `./batch.sh one NAME` for each job, after `./batch.sh places N` with the number it runs at once, or the rest waits for a place. On a cluster leave limits and states to its scheduler: there `one` would hold most of an array back, and its locks were not tried on a network drive. A launcher alone does not keep a living job from being started twice: after GNU parallel was killed and started again with `--resume`, it ran three living jobs a second time, and so did pueue, rush and Snakemake. A program that can end well with a cut file needs a check of the result inside the job, such as a count of the rows.

One queue for several batches and sessions is the business of [pueue](https://github.com/Nukesor/pueue) (one program and its daemon, no root needed): `pueue parallel 4`, `pueue add -- ./batch.sh one scan07`, `pueue status`, `pueue log`, `pueue restart --all-failed`. After its daemon was killed it called living jobs killed, so give it `./batch.sh one scan07`.

For the trial job of a program that starts several processes, `uvx con-duct@0.23.0 run -p logs/try_ -- COMMAND` measures the memory of all of them together; what `batch.sh` writes into the log is that of the largest single process.

**Try one job first, on each kind of machine, and open what it wrote.** It gives time and memory as measured numbers and catches the fault that would kill every job in the same way: a path that does not exist over there, a missing package, an input that was linked and not copied. If jobs differ much in size, try a large one, since the small ones say nothing about memory; `try` takes the first name of the list, so put it there.

**A size that never ran is not known to run.** When the real job is much larger than any trial, measure three growing sizes, the last as large as you can afford, and judge time and memory by how they grow. Say how far you extrapolate; beyond about ten times the largest measured size it is a hope. Hold the answer at each size against a case with a known result, since a program can report that it converged while its error grows. Set off each limit once on purpose, such as the one on time, because a limit that never stopped anything may not work.

**Say the size before launching:** how many jobs, how long each, how many at once, when it should end. If the number has grown far beyond what the person expects, they should hear it now and not find out from the wait. Ask also what they will want to look at afterwards, and save that. Running sixty jobs again because one column was not kept is the dearest kind of rerun.

**Freeze what the jobs read.** If you or somebody else goes on working in the folder, half the results come from one version of the code and half from another, and nothing fails. Run from a copy or a commit (`git worktree add ../batch-code HEAD`). The log of each job names the commit, and an input that changes while a job reads it makes that job fail.

**Order the list by what you would want if it stopped halfway.** First the jobs that could overturn the plan or are most likely to break.

## How many at once, and where

Find out what runs out first. With large inputs it is often the memory, with small jobs the processors, and sometimes the disk. Take the memory from the trial job, since a program's own estimate may count its results and forget everything around them. A batch that overruns the memory slows everybody and can get another person's job killed.

On a shared machine, what counts is the part that is yours. That may be an allowance far below the whole machine, and the machine's load says nothing about it. Add up all of your own that already runs there, including jobs that outlived an earlier launcher and workers that look idle, because they still hold places or will take new jobs. `batch.sh` keeps its number also when jobs of a killed launcher are still running. For two batches together, let both use one `locks` folder, or one queue.

Then use it. A machine standing empty while jobs wait in line on another one costs the owner hours, and "it is not set up there yet" may be a small job. Two things make an idle machine a bad idea all the same: it is so much slower that its jobs finish last, or the jobs share something that is not visible per machine, such as licence seats, a disk quota or a rate limit. One refused job is the sign to look for such a limit and not to try harder.

Processes you do not recognise may belong to somebody else, or to you in another session. Find out before touching them.

## What state it is in

Read it now, from what the batch leaves behind. Yesterday's note, your memory of having launched it and a message from another session describe a moment that has passed.

`./batch.sh status` sorts every job into done, running, failed, died, waiting and old (made from something that has changed since, with the name of the file), with the last words of the failed ones, and shows the smallest results and how many ended in the last hour. For a batch that was started in another way, the same comes from what it left:

```bash
while read -r j || [ -n "$j" ]; do [ -s "out/$j.csv" ] && s="file is there" || s="no file yet"; echo "$s  $j  $(date -r "logs/$j.log" '+%F %T' 2> /dev/null)  $(tail -n 1 "logs/$j.log" 2> /dev/null | cut -c 1-80)"; done < jobs.txt | sort | less
wc -c out/* | sort -n | head                              # results far smaller than the others
find out -type f ! -name '.*' -mmin -60 | wc -l           # how many in the last hour
```

A file that is there may still be growing, so read it with the time and the last line of its log. If a scheduler, a queue or a workflow tool runs the batch, ask that first and use these lines for what it does not tell: a result that is too short, a job that is quiet for too long.

Every single sign of life or death can mislead, so take two before you act on one:

| You see | It can also mean | What settles it |
|---|---|---|
| No process in the listing | A filter or wrapper hides it, it runs under another session or on another machine | A log that still grows, a lock that is held |
| A log that stands still | A stage that prints nothing | How long that stage took in jobs that finished |
| "Running" in a table | Whoever writes the table died | The time the table was last written |
| A process in the listing | It is paused, or waits for input, a licence or a lock | Its processor time and its state (T is paused) |
| Exit status 0 | It read an empty folder and had nothing to do | Size and content of the result, beside the others |
| A folder or a file | It was created at the start | A closing line, a size, a record |

Open the first results as soon as they exist. A batch that reads the wrong input finishes on time and is wrong sixty times.

## When it will end, and why it is slow

Take the end from the jobs that finished lately and not from the plan, which assumed that every worker goes on and every job succeeds. If the recent rate is far below the average since the start, there is a cause and it is still there: a worker that died, a machine that got busy, the long jobs coming last. What is left includes what must be run again. With a handful of finished jobs there is no rate yet, only the duration of the trial, and when nothing runs there is no end to estimate.

When someone asks why it takes so long, look where the time goes before you ask for more machines. Is it the number of jobs, one long job at the end that the others wait for, jobs that wait for a disk or a licence, or the job itself? The last is easily overlooked. If each job searches for a value by trial and error, a better search can save more than another machine, and it can often be put in for the jobs that have not started.

If the end is later than the person needs, say at once what would change it, with a smaller set that still answers the question among the choices.

## Watching

Let one watch run from the start and speak on three occasions: something failed, nothing has moved for longer than it should, it has ended. A watch that sends a message every few jobs is soon ignored. A line of progress that people can look at when they like (done, failed, time left) is a different thing and welcome. A watch that looks for error messages only misses a job that has gone silent. This one ends at the first new failure or when nothing runs any more, all done or not, which wakes an assistant that started it in the background, and prints where things stand:

```bash
./batch.sh status | grep -E 'failed|died' > known; while sleep 300; do ./batch.sh status > now; date > watch.alive
    grep -E 'failed|died' now | cmp -s - known || break; grep -q running now || { sleep 9; ./batch.sh status > now; grep -q running now || break; }; done; cat now
```

The watch is a program too, and dies on the first surprise, such as a file that does not exist yet. Then its silence looks like health. So it needs a sign of life of its own, here the time in `watch.alive`.

Do not let it repair things by itself. A loop that sets every failed job back to "waiting" can run the same broken job for an hour and hide it. One automatic retry is fine for a cause that passes, such as a full queue. The second failure of a job needs somebody to read it. That somebody is you: the person who left you with the batch wants to hear that a job failed, why, and that it runs again, and not to discover it.

## Stopping, changing, starting again

A stop has to reach everything that hands out work. With two queues, a stop in one leaves the other going. With `batch.sh`, the file `STOP` reaches every launcher of that folder. Let running jobs finish, unless they are wrong and each further hour is lost.

Before you add jobs or workers, list the workers that are alive and what they listen to. An old one takes your new jobs, on its machine and with its settings, and nothing fails. And if you correct an input by hand, correct it at the source: the batch may have made its own copy at the start and put it back over yours.

After a crash the tempting move is to launch everything that is not marked done. That repeats finished work, and worse, starts a second copy of jobs that are still alive. `./batch.sh start` sorts this out by itself. Without locks, sort first: complete result although marked running, it finished after the record-keeper died, so leave it; alive, leave it; dead or cut, move the partial output aside and run again; not started, run. Then look for what would stop the restart: claim or lock files of dead workers, which block their jobs for good and may be removed once their owner is known to be gone, and another session of yours that drives the same batch.

Look again a few minutes later whether the number that runs is the number you meant.

## Telling the person

Say how far it is before anybody has to ask: at the start, when something breaks, at the end of a stage, and in passing whenever you answer about something else. How many are done, running and lost, when it ends and how sure that is, what you did about the failures. Add what the finished part already shows, a plot or a few lines with a word on how much is still missing. It is of use before the end, and a wrong input comes to light there.

At the end say where the results are, that each was looked at for completeness and how, what they show at first sight, and what went wrong on the way with what was done about it. The faults you worked around are what makes the next batch cheaper, and they are forgotten within a day.

If you could not look at the machine itself, say that your picture comes from files, and from what time.
