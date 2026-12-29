# run-a-batch

Start many long computations so that you can always say what is done, what is alive, what died and when it ends, and so that starting
again after a crash neither loses nor doubles any work.

## The problem

Sixty simulations run overnight. In the morning 41 results are there. Are the other 19 still running, dead, or never started? One
result is a third of the size of the others. The terminal that started it all was closed at midnight. If you start "everything that
is missing" again, some of those jobs may still be alive, and two copies now write to the same file.

GNU parallel and its kin keep a job log, but write a line only when a job ends. We tried it: seven jobs, three at a time, parallel killed in the
middle and started again with `--resume`. Three jobs that were still alive were started a second time. A lock around each job prevents that. `templates/batch.sh` has it, together with a time limit and a result that
is there whole or not at all. And when an input has changed since, the result is out of date although it exists; it is then made again.

## When to use it, and when not

For batches of minutes to days, on your own machine or a shared one: starting, watching, "how far is it?", "why so slow?", "is it
dead?", stopping, starting again. For five jobs of two minutes a loop will do. If your cluster has Slurm, or your pipeline has stages
that depend on each other, use Slurm or Snakemake for handing out the work. The parts here still tell you what those do not: a
result that is too short, a job that has gone quiet, results made with another version of the code. Which runs are worth doing is a question for `study-design`.

## Install and call

Copy or link this folder alone to `~/.claude/skills/run-a-batch` or `~/.codex/skills/run-a-batch`. It opens by itself, or with
`/run-a-batch` in Claude Code and `$run-a-batch` in Codex.

## A batch in five lines

```bash
cp ~/.claude/skills/run-a-batch/templates/batch.sh .       # beside jobs.txt, one name per line
nano batch.sh                                              # the block at the top: how many at once, a time limit, and in job() what one job does, in made_from() what it reads
./batch.sh try                                             # one job, alone
./batch.sh start                                           # all the others; again after a crash
./batch.sh status
```

From a small batch in which one job fails, one hangs and one was killed, shortened:

```text
      5 done
      1 failed   j3  == end 2026-12-28 15:16:01 status 1  cannot read the input
      1 failed   j4  == end 2026-12-28 15:16:09 status 124
      1 failed   j7  == end 2026-12-28 15:16:01 status 137
finished in the last hour: 5. Smallest results, are they whole?
```

124 is a job over its time limit, 137 one that was killed.

## What is in it

| Part | What it does |
|---|---|
| `templates/batch.sh` | the whole batch on one machine, 137 lines of bash: try, start, status, places, stop, start again, and `one` for other launchers. Never two copies of a job at once, a whole result or none, a result made again when an input, a setting or the command changed, a time limit, never more at once than you said, also after a crash. `test_batch.py` beside it breaks small batches and looks what is left |
| `references/launchers.md` | the same under GNU parallel, Slurm, several machines |
| `references/examples.md` | five worked cases: the honest estimate, the empty results, the idle machine, the morning after a crash, the slow search |
| `SKILL.md` | the judgement around it: memory, shared machines, dead or alive, why slow, what to tell the person |
| `evals/` | three exercises (in Vietnamese), with a list in English of what a good answer does |

The job has to write to the place it is given. For a program with a fixed output name: `prog && mv fixed.csv "$2"`.

Needs bash, `flock`, `timeout` and GNU `xargs`, which every Linux has. On a Mac they come with `brew install flock coreutils findutils`; not tried there.

## How far it was tested

`templates/test_batch.py` runs eight short jobs, three at once: one fails, one hangs, one is killed, and the launcher is killed with signal 9 while three jobs run and started again beside them. No job ran twice at the same time or was done again, never more ran at once than allowed, no cut result got its real name, and each failure had its cause in the status.

A second part changes things behind the back of a finished batch. A changed input, another command, a result altered by hand: each is shown as out of date with the name of the file and made again. A file that was only touched is not. A job that failed and left half a file, and then ended well without writing, has no result. An input replaced while a job reads it makes the job fail. The first version of `batch.sh` (28 December 2026) got the first and the fourth of these wrong and called the batch done; an outside review found it.

A second attack the same day, 100 rounds of random kills, stops, double starts and changed inputs, left no torn and no stale result. It did find that a job whose first step failed could still count as done, that a changed variable went unseen and that `places 0` opened the gate. So `job()` now stops at its first failing step: a `grep` that finds nothing fails the job, unless you write `|| true` behind it. A result made with an older copy of this file shows as old when `job()` uses a variable.

Until 28 December 2026 this folder held a wrapper, a status program and a launcher, about 960 lines. In the same trial they and the 60 lines ended alike, and in four days of real use they were not called. What went with them and has not come back: processor time, an estimate of the end, records of batches on other machines.

In model sessions on a new case (24 jobs, one failing, one that hangs, one that ends well with a cut file) the assistant took the older template, named the three with their causes and left nothing running. Without the skill it gave the same answer, with a launcher of 81 lines written for the occasion. On a batch of a few minutes, then, the gain is a launcher that has been tested by breaking it, and not a better answer.

Not tried: Slurm, locks on a network drive, batches over days, a Mac.

Beside programs of others, on the same input (28 December 2026): with the launcher killed in the middle, GNU parallel, pueue, rush and Snakemake started living jobs a second time. With the lock inside the job none did.

## Make it yours

What a team agrees on, such as machine names, how much of a shared machine one may take, or where results are copied to, belongs in your
own notes or in a file beside the batch, and not in this folder. If you already have a queue you trust, keep it and let it
call `./batch.sh one NAME`.

The cases behind it come from months of simulation batches on shared machines.

MIT licence, (c) 2026 ducanh-ceccs. If you copy this folder alone, keep this line; the full text and the notices of adapted parts are at https://github.com/ducanh-ceccs/agent-skills.
