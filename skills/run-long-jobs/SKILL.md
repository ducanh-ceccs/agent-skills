---
name: run-long-jobs
description: Plan, start, watch, stop and hand over computing that takes hours or runs while nobody is looking, on one's own or a shared machine. Use this for batches of simulations, training or data processing, when asked how long something will take or whether it is finished, when a queue has to be paused, reordered, moved or stopped, or when results of many runs are collected. Not for deciding what to run, checking whether the model is right, or making code faster.
---

# Run long jobs

A long batch is started by someone who will not be there when it goes wrong. Most losses are plain. The wrong settings ran all night, the disk filled up at three, somebody stopped more than they meant to, or a third of the runs failed and the average was taken over the rest.

The opposite failure is to spend a day on machinery for a batch that takes twenty minutes. If it is quick to repeat, start it and look.

What follows is what usually helps, with the reason. Rules in the user's own environment about machines, limits and permission take precedence. `references/examples.md` has worked cases.

## Before starting

**Is it allowed, and is there room?** Starting a long run is the user's decision, on their machine or on one that others use. Look at who else is on it, and at processors, memory, disk and licences. The scarcest of these sets the number of parallel jobs, and it is often memory or licences.

**How long will it take?** Time one real case, the heaviest if you can, and do the sum in the open: "24 cases, 40 minutes each, 6 at a time, so a little under three hours". Cases side by side slow each other down, so measure again once they are running together. Say what the estimate rests on.

**What will be useful first?** Order the queue so that an early stop leaves something complete: both sides of one comparison before one side of all of them, the case people are waiting for before the rest. If every repeat has its own seed, a small trial can be the first part of the full run, and nothing is thrown away. See that this is so in your program before you count on it.

**One case through everything.** Send a single case through the same launcher, on the same machine, up to the final table. Most overnight failures sit in the launcher, the paths, the environment or the last step, where a test of the program alone does not look.

## Build the queue so that it can be interrupted

- One job, one output. Mark it as finished by the last thing it does: write to a temporary name and rename at the end. A file that merely exists may be half written.
- On a restart, skip what is finished and do the rest.
- Save next to each output the settings that were actually used: version of the code, inputs, seed, machine. What you meant to use is not enough, because defaults and environment variables get in between.
- A changed setting gets a new folder. Two settings in one folder can never be told apart again.
- Give the queue a way to stop politely, such as a file it looks for before each new job.
- Stop taking jobs before disk or memory runs out. A full disk also hurts everyone else on the machine.
- Retry a failed job once or twice, not for ever, and keep its message.

If several machines share the work, each has its own limits and control files. A routine copy from one machine to the other can carry the wrong limits with it. Run the same case on both and compare before you pool their results.

## Look early, then seldom

Open the first finished output while the rest is running. Check in what was saved that the setting you care about is there, and that the numbers are of the expected size. Ten minutes here save the night.

After that, do not sit and poll. When someone asks how it stands, answer from the machine and not from memory: finished, running, failed, waiting, out of how many; when the last output was written; when the rest should be done; and what can already be read from it. A process that exists may have hung, and a queue that has ended may have ended on an error.

## Stop only what you mean to stop

- Decide first whether to stop taking new jobs, or also to end those that are running. The first loses nothing.
- Look up the process, look at what it is and who started it, and then end that one by its number. Ending everything that matches a piece of text also hits the shell that contains the text, the session around it and the command you are typing. Session names may match by their beginning as well.
- Touch only your own jobs. If somebody else's are in the way, ask them.
- Afterwards, check what is still alive.

If the settings change while the batch runs, say what that means for what is done: still usable, usable for some questions, or superseded. Results from before and after never go into one average. Move the superseded outputs to a folder of their own, with a note saying why, before the queue starts again. Otherwise it finds them, takes them for finished and skips exactly the jobs that have to be repeated.

## When it has ended

Compare the list of planned jobs with the outputs, one by one. Then look at the failures. They are seldom spread evenly, since the largest and hardest cases run out of memory or time first, and an average over the survivors leaves out exactly those. Repeat them, or name them next to the result.

Before you clear up, list what would go and what is needed to repeat the work, and delete only what is yours. On a machine without a backup the user should see the list first.

## Before you hand it over

- How many were planned, how many finished, which failed, and why?
- Which file shows that the intended settings were used?
- Is anything of yours still running or occupying the machine?
- Could someone else continue from here, with the command, the folder and the state?

In the reply, give the state in one line. Then say what can be used now and for what, what is missing, and what you need the user to decide.
