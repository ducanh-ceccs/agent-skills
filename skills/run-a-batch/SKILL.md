---
name: run-a-batch
description: Start, watch, restart and report on a batch of long computations, such as model runs, simulations, conversions or pipeline stages that take minutes to days and run many at a time, often on machines shared with others. Use this when launching such a batch, when someone asks "is it finished?", "how long until it is done?", "what is running, and where?", "why is it so slow?" or "why is that machine idle?", when a run looks dead or stuck, when a batch has to be stopped, changed or started again after a crash, or when you come back to a batch that was left running. Not for choosing which runs to do, for debugging what a model computes, or for one short command.
---

# Run a batch

A batch of long runs fails quietly. A job dies without an error line, a worker stops and its queue waits, a result file is written half, and nothing looks wrong until someone asks. The person who owns the batch should not have to ask. They need to know before it starts how long it will take, and at any later moment what is done, what is running, what went wrong and when it will end. This skill is about giving them that, and about not making things worse while doing so: not starting work twice, not losing work that is still alive, and not taking a shared machine from the people who share it.

What follows is what usually helps, with the reason. A batch of five jobs of two minutes needs almost none of it. Rules in the user's own environment about machines, permissions and what may be started without asking take precedence. `references/examples.md` has four worked cases.

Paths such as `scripts/...` and `references/...` start at the folder that holds this file, not at the folder you are working in. Run a script as `python3 <that folder>/scripts/<name>.py`.

## Before it starts

Most of what makes a batch watchable is decided at launch, and is hard to add once sixty jobs are running.

Run one job from beginning to end first, on each kind of machine the batch will use, and look at what it wrote. This gives the duration and the peak memory as measured numbers, and it catches the faults that would otherwise kill every job in the same way: a path that does not exist on the other machine, a missing package, an input that was linked and not copied. One job on the fast machine says little about the slow one.

Then say, before launching, how many jobs there are, how long one takes, how many run at once, and when the whole batch should end. If the number of jobs has grown far beyond what the person expects, they should hear it now, with the hours it costs, and not find out from the wait.

Give each job four things, because every later question is answered from them:

- a name that is fixed in a list of all jobs written before the start, so that "missing" can be told from "not planned";
- a log of its own that gets a line with the time at the start, at each stage, and at the end;
- a result in a place of its own, written under a temporary name and renamed when complete, or closed with a last line that says so. A file that exists then means a finished job, which a file written bit by bit never does;
- a record of how it ended: the exit status and the time, written by whatever started it.

Start the batch so that it outlives the session that started it. A job tied to a terminal, a chat session or a helper process dies or freezes with it, and the work waiting behind it never begins. Use what the machine offers for this (a scheduler, `tmux`, `setsid` or `nohup`, a service), and check a minute later that the job is still there and still writing. A helper that launches a background job and then finishes takes the job with it.

Fix what the jobs read. If the code or the inputs can change while the batch runs, because you or someone else keeps working in the same folder, half the results come from one version and half from another, and nothing fails. Run from a copy or a commit, and write down which.

Give each job a time limit a few times its normal length, so that a hung job ends as a failure and frees its place. Put first the jobs that could overturn the plan or are most likely to break, so that stopping halfway leaves something usable.

## Whose capacity it is

Find out what is free now, by measuring, and what part of it is yours. On a shared machine your share may be an allowance far below the whole machine, and the machine's load says nothing about it. Count memory as well as processors, from the peak of the trial job and not from an estimate: a batch that fits the processors and overruns the memory slows everyone and can get another person's job killed. Add up everything of yours that is already running there, including workers from an earlier batch that look idle, since they still hold their places and will take new jobs.

Then use what is yours. A machine left empty while jobs wait in a line on another one is a cost the owner pays in hours, and "it is not set up there yet" is a task of some minutes, not a reason. Leave a margin on a shared machine, run at low priority where others compete for it, and when someone says their work has slowed, reduce first and discuss afterwards. Some limits are shared without being visible, such as licence seats, a disk quota or a rate limit. One refused job is the sign to find the limit, not to retry harder.

Other people's processes are never stopped, paused or reprioritised by you, however idle they look. Processes you do not recognise may be theirs, or may be your own from another session. Find out before touching them, and ask when in doubt.

## What state it is in

Read the state now, from the records the batch leaves: the list of jobs, the result files, the logs, the exit records, the queue. Yesterday's note, your own memory of having launched it, and a message from another session all describe a moment that has passed. "Submitted" means it is in a line. A folder that exists means it was created. Neither means a run.

Use two kinds of evidence before calling something dead or alive, because each kind fails in its own way:

- A process listing can miss live jobs: when it is filtered through a wrapper, when the jobs run under another session or on another machine, or when the search pattern matches the search itself. A batch was once started a second time into the same output folder on the strength of an empty listing. A log that is still growing is better evidence of life than a listing is of death.
- A log can sit still for a long time in a stage that prints nothing. Compare with how long that stage took in jobs that finished.
- A status table written by a controller is only as fresh as the controller. If it died, "running" stays in the table forever.
- A process can be present and not working: paused, waiting for input it will never get, or waiting for a lock. It uses no processor time and its log stands still.

Sort every job into one of six states: done with a sound result, finished with a result that is too small or incomplete, failed with an error, running, silent (no result, no error, no sign of life for longer than a job should go quiet), and not started. `python3 scripts/batch_status.py --jobs jobs.txt --results 'out/{id}.csv' --logs 'logs/{id}.log'` does this sorting from the files, and prints the names behind each count. Its docstring gives the options, among them one for folders that were copied and lost their file times. If the batch runs under a scheduler or a workflow tool, ask that tool first, and still open a few results yourself.

A finished file is not a finished run, and an exit status of zero is not a sound result. Compare each result with the others in size and length, look for the closing line, and open one. Then look at the content of the first results as soon as they exist: a batch that reads the wrong input finishes on time and is wrong sixty times.

## When it will end

Estimate from what the batch has done, not from the plan. The plan assumed every worker would keep working and every job would succeed. Count the jobs finished in the recent past and divide what is left by that rate. Use the recent rate and not the average since the start when the two differ, because the difference usually has a cause that is still there: a worker that died, a machine that got busy, a first stage that was slower.

What is left includes the jobs that must be run again. Say what the estimate assumes: that the remaining jobs are like the finished ones (they are not when the long ones were put last), and that nothing else stops. With fewer than a handful of finished jobs there is no rate yet, so give the duration of the trial job and say that it is all you have. When nothing is running, there is no estimate, only a batch that has stopped.

If the answer is later than the person needs, say so at once and say what would change it: a dead worker brought back, an idle machine used, a smaller set that still answers the question.

## Watching it

Set one watch when the batch starts, and let it speak on three occasions: a job failed, nothing has progressed for longer than it should, the batch or a stage of it is complete. A watch that reports every few jobs costs attention and money and trains everyone to ignore it. One that only looks for errors misses the commonest fault, which is silence. Check early and often at the start, when most faults show, and stretch the interval while things stay healthy.

The watch is a program too. It can die on the first surprise, such as a file that does not exist yet, and then the silence it leaves looks like health. Give it a sign of life of its own and look at that when you return. It also has to outlive the session, like the jobs.

Let the watch report a failure and not repair it on the quiet. A loop that resets every failed job hides a fault that repeats, and can run the same broken job for an hour. One retry for a cause known to pass, such as a full queue, is reasonable. A second failure of the same job needs a reader.

When a watch fires, look, repair what is yours to repair, and say what happened. The person should learn of a failure from you, with its cause, and not by asking why nothing has arrived.

## Stopping and changing

A stop has to reach everything that hands out work. With several queues or controllers, a stop in one leaves the others starting new jobs, and a worker that was told to stop does not always wake when the order is withdrawn. After a stop, confirm from the records that nothing new began. Prefer letting running jobs finish over killing them, unless they are wrong and every further hour is wasted.

Workers from an earlier batch that are still waiting will pick up jobs added for a new one, on their machine and with their settings. Before adding jobs or workers, list every worker of yours that is alive and what it listens to.

An input changed by hand for a job that is already queued may be overwritten by the copy the batch made at the start. Change it at the source, and check after the rerun that the job read the new one.

## Starting again

After a crash, a reboot or a lost session, the tempting move is to launch everything that is not marked done. That does finished work again, and worse, it starts a second copy of jobs that are still alive, with both copies writing to the same files.

Sort first, job by job, with the evidence of the section above. Done and sound: leave. Marked running, with a complete result: it finished after the record-keeper died, so record it and leave it. Alive: leave it alone and let it finish. Dead with a partial result, finished but too short, or marked done with a result that is missing or cut: run again, after moving the partial output aside. Not started: run.

Then look for what would stop or mislead the restart. Lock or claim files left by dead workers block their jobs for good, and may be removed only once their owner is known to be gone. Another session of yours may still be driving the same batch, and two drivers undo each other's work. Restart from an explicit list of names that you could show someone, and send the reruns to a place where they cannot collide with a job that is still writing.

Check ten minutes later that the restarted jobs are running and writing, and that the count of running jobs is the one you intended.

## Telling the person

Give the state without being asked: when the batch starts, when something breaks, when a stage ends, and whenever you answer about anything else while it runs. Keep it to a few lines: how many done, running, failed, waiting, on which machines, when it should end and how sure that is, and what you did about anything that went wrong. If you were left alone with it for hours, the first thing they read on return is this, and what you started on your own belongs in it.

When it is finished, say so with the results in hand, not as a bare "done": where they are, that each one was checked for completeness, and the first look at what they show. Add the tally of planned against actual (jobs, hours) and the list of problems met on the way, with what was done about each. Faults that were hit and worked around are what makes the next batch cheaper, and they are forgotten within a day.

## Tools that already do part of this

Use what is installed before writing a queue of your own. A scheduler (Slurm and its kin) keeps the list, the states, the limits and the exit records, and survives your session. GNU parallel with `--joblog`, `--resume` and `--resume-failed` does the same for one machine or a few over ssh. A workflow tool (Make, Snakemake, Nextflow) reruns only what is missing or out of date. `tmux`, `setsid` and `nohup` keep a process alive, `timeout` bounds it, `nice` and `ionice` lower its priority, `flock` keeps two copies from running at once. An experiment tracker shows curves and metrics for runs that report to it. None of them tells you that a result is too short or that a quiet job is dead, which is where the checks above and `scripts/batch_status.py` come in.

## Before you report

- Did you read the state now, and from more than one kind of record?
- For each job you call finished, is there a result, and did you look at its size or its end?
- For each job you call dead, what besides a process listing says so?
- Is the estimate made from measured progress, and does it include what must be rerun?
- Is anything of yours still running that the person does not know about, and anything idle that could be working?

In the reply, say what you opened or ran to learn the state and at what time, give the counts with the names behind the exceptions, and keep apart what you saw and what you infer. If you could not look at the machine itself, say that the picture comes from files only.
