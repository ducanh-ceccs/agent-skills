# The same batch under different launchers

`./batch.sh one NAME` looks after one job: a lock, a time limit, a whole result or none, and nothing done again that is still made from the present inputs. Its status is 0 when the result stands. Handing out the jobs is left to a tool that already exists.

| Launcher | When | What it brings | Tested here |
|---|---|---|---|
| `templates/batch.sh` (xargs) | one machine, nothing to install | places can be added and taken away while it runs | yes: killed launcher, killed job, hanging job, restart, changed inputs |
| GNU parallel | one machine or several over ssh, limits on load or memory | `--memfree`, `--load`, `--sshlogin`, `--nice`, `--eta`, `--joblog` | version 20261122, one machine: kill and restart, with the lock |
| pueue | one queue for several batches or sessions | pause, reorder, groups, `status`, `log`, restart of what failed | version 4.0.5: kill and restart, with the lock |

## xargs

```bash
setsid nohup xargs -d '\n' -a jobs.txt -P 4 -I{} ./batch.sh one {} > batch.log 2>&1 < /dev/null &
```

`setsid` and `nohup` let it outlive the terminal. `< /dev/null` matters as much: a background program that reads from the
terminal, for instance an ssh inside a job, is paused by the system, and then stands there looking alive. `batch.sh` refuses names
with a blank or a quote, which xargs would split. xargs gives up the whole list after a child that died of a signal, so the job runs one level below
(`batch.sh` does that). `kill -USR1 PID` of xargs adds a place,
`kill -USR2 PID` takes one away once a job ends.

After a launcher was killed, its jobs go on. A new launcher does not know about them and adds its own four. The places in
`batch.sh` are locks as well, so the sum stays at four. They hold under other launchers too: set `./batch.sh places` to the number you give those.

## GNU parallel

```bash
setsid nohup parallel -a jobs.txt -j 4 --nice 10 --memfree 8G --joblog jobs.log ./batch.sh one {} > batch.log 2>&1 < /dev/null &
```

Its `--joblog` gets a line when a job ends. If parallel is killed, the jobs it had started go on without it and have no
line, and `--resume` starts them again beside the first copy. In the test this happened to three of seven jobs. With the lock
the second start left them alone.

## A cluster with a scheduler, stages that depend on each other

Slurm keeps states, limits and exit codes itself (`squeue`, `sacct`), and Snakemake or Nextflow rerun what follows from a changed input. Use them there; neither Slurm nor Nextflow was tried here. After a kill, Snakemake refuses to start at first, which is a good warning, and then ran two living jobs a second time in a trial. `./batch.sh one {wildcards.job}` inside the rule prevents it.

## Several machines without a scheduler

Give each machine its own part of the list, by measured speed and not by the number of processors. A slow machine that gets an
equal share decides when the batch ends. `split -n l/3 jobs.txt part_` makes three equal parts.

Start each part on its own machine, with locks and logs on its own disk, and collect the results afterwards. A lock on a
network drive was not tried.

Two things go wrong at the crossing. Links that point to a full path are dangling on the other side, so copy with links
resolved (`rsync -L`). And a copy back from the machine overwrites a file you corrected by hand in the meantime.
