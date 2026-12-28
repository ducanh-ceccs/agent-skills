# run-a-batch

Start many long computations so that you can always say what is done, what is alive, what died and when it ends, and so that starting
again after a crash neither loses nor doubles any work.

## The problem

Sixty simulations run overnight. In the morning 41 results are there. Are the other 19 still running, dead, or never started? One
result is a third of the size of the others. The terminal that started it all was closed at midnight. If you start "everything that
is missing" again, some of those jobs may still be alive, and two copies now write to the same file.

GNU parallel and its kin keep a job log, but write a line only when a job ends. We tried it: seven jobs, three at a time, parallel killed in the
middle and started again with `--resume`. Three jobs that were still alive were started a second time. A lock around each job prevents that. Five lines with `flock`, printed in
`SKILL.md`, are enough for a small batch; the wrapper in this folder adds the reason of a failure, a check on cut results and the version
of the code each job read.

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
cp ~/.claude/skills/run-a-batch/templates/launch.sh .      # beside jobs.txt, one name per line
nano launch.sh                                             # the block at the top: SKILL= the scripts folder of this skill, a time limit,
                                                           # and in job() what one job does: python3 read_scan.py {id} --out {out}
./launch.sh try                                            # one job, alone
./launch.sh start                                          # all the others, and a watch; again after a crash
./launch.sh status
```

From a small batch in which one job fails, one hangs and one writes an empty file, shortened:

```text
batch: 12 jobs, read at 2026-12-25 13:13
  done           9
  running        0
  failed         3   j05 (exit 1)  j06 (over its limit of 6 s)  j07 (the result has 0 bytes, at least 1 are expected)
  not started    0
last words of the failed ones:
  j05: cannot read input of j05
  ...
a finished job took 1.6 s (middle), 2.7 s at most; peak memory up to 18 MB
watch: ended at 13:13, when the batch did

$ cat watch.log
12-25 13:13 watching 12 jobs every 0.02 min: 1 done, 11 not started
12-25 13:13 FAILED j05 (exit 1): cannot read input of j05
12-25 13:13 FAILED j06 (over its limit of 6 s): start j06
12-25 13:13 ENDED. 9 of 12 done, 3 not sound: j05, j06, j07
```

## What is in it

| Part | What it does |
|---|---|
| `templates/launch.sh` | the whole batch on one machine: try, start, status, stop, start again. Uses xargs, which is installed everywhere |
| `scripts/run_job.py` | runs one job: record from the first second, complete-or-absent result, time limit, memory, checksum of the code, a lock that lives as long as the job, and `--places` so that never more than N run at once, whoever started them |
| `scripts/batch_status.py` | sorts all jobs into done, running, silent, short, failed, not started; rate and end. With `--watch 5` it stays and speaks only when something happened. Also reads batches started in another way |
| `references/launchers.md` | the same under GNU parallel, Slurm, several machines |
| `references/examples.md` | five worked cases: the honest estimate, the empty results, the idle machine, the morning after a crash, the slow search |
| `SKILL.md` | the judgement around it: memory, shared machines, dead or alive, why slow, what to tell the person |
| `evals/` | three exercises (in Vietnamese), with a list in English of what a good answer does |

The job has to write to the place it is given (`{out}`). For a program with a fixed output name: `prog && mv fixed.csv {out}`.

Needs: Python 3.9 or newer, and `bash` and `xargs` for the template. No package to install. Made for Linux. On macOS it should work: the
template ran with bash 3.2 and without the tools a Mac lacks, but not yet on a Mac. A paused job is not recognised there, and `places` adds
none to a running launcher, since only GNU `xargs` can do that.

## How far it was tested

`scripts/test_run_job.py` breaks real small batches and looks what is left: a failing job, a hanging one, an empty result, a program that
cannot start, a job killed, a wrapper killed while its job goes on, the launcher killed in the middle, a finished result cut
afterwards, a paused job, twenty starts at once, more places than allowed, other code half-way, a clock that jumps, a list written on
Windows, a stop that is taken back. About a minute, a few short jobs at once. By hand: closing the terminal, GNU parallel 20231122, 1,200
jobs of a twentieth of a second with 24 at once, and 571 random kills of jobs, wrappers and launchers. After those every job was done, none
had run twice at the same time, and no cut result had got its real name.

In model sessions: the status script was used in all four earlier sessions on two invented batches. In one session on a new case (24
jobs, one failing, one that hangs, one that ends well with a cut file) the assistant took the template, tried one job, started the rest detached,
named the three with their causes and left nothing running. Two things it had to add by hand are now in the scripts. Without the skill it gave
the same answer, with a launcher of 81 lines written for the occasion. On a batch of a few minutes, then, the gain is a launcher that has been
tested by breaking it, and not a better answer.

Not tried: Slurm, records on a network drive, batches over days, a real Mac. Peak memory is that of the largest single process.

Beside programs of others, on the same input (28 December 2026, more in [docs/verification.md](../../docs/verification.md)): with the launcher killed in the middle, GNU parallel, pueue, rush and Snakemake started living jobs a second time. `run_job.py` did not, and neither did five lines with `flock`, which an earlier version of this page had denied. A job that ended well after its wrapper was killed used to be computed again; now its result is taken over.

## Make it yours

What a team agrees on, such as machine names, how much of a shared machine one may take, or where results are copied to, belongs in your
own notes or in a file beside the batch, and not in this folder. If you already have a queue you trust, keep it and take only
`run_job.py`, or only the watch.

The cases behind it come from months of simulation batches on shared machines.

MIT licence, (c) 2026 ducanh-ceccs. If you copy this folder alone, keep this line; the full text and the notices of adapted parts are at https://github.com/ducanh-ceccs/agent-skills.
