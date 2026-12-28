# The same batch under different launchers

The function `one` in `templates/batch.sh` looks after one job: a lock, a time limit, a whole result or none. Handing out the jobs is left to a tool that already exists.

| Launcher | When | What it brings | Tested here |
|---|---|---|---|
| `templates/batch.sh` (xargs) | one machine, nothing to install | places can be added and taken away while it runs | yes: killed launcher, killed job, hanging job, restart |
| GNU parallel | one machine or several over ssh, limits on load or memory | `--memfree`, `--load`, `--sshlogin`, `--nice`, `--eta`, `--joblog` | version 20261122, one machine: kill and restart, with `one` |
| pueue | one queue for several batches or sessions | pause, reorder, groups, `status`, `log`, restart of what failed | version 4.0.5: kill and restart, with a script like `one` |

## xargs

```bash
setsid nohup xargs -a jobs.txt -P 4 -I{} bash -c 'one "$1"' _ {} > batch.log 2>&1 < /dev/null &      # after: export -f one
```

`setsid` and `nohup` let it outlive the terminal. `< /dev/null` matters as much: a background program that reads from the
terminal, for instance an ssh inside a job, is paused by the system, and then stands there looking alive. Pass the name as `$1`
and do not write it into the command, or a name with a quote in it becomes code. xargs gives up the whole list after a child
that died of a signal, so the job runs one level below (`timeout` in `one` does that). `kill -USR1 PID` of xargs adds a place,
`kill -USR2 PID` takes one away once a job ends.

After a launcher was killed, its jobs go on. A new launcher does not know about them and adds its own four. The places in
`batch.sh` are locks as well, so the sum stays at four.

## GNU parallel

```bash
setsid nohup parallel -a jobs.txt -j 4 --nice 10 --memfree 8G --joblog jobs.log one {} > batch.log 2>&1 < /dev/null &      # after: export -f one
```

Its `--joblog` gets a line when a job ends. If parallel is killed, the jobs it had started go on without it and have no
line, and `--resume` starts them again beside the first copy. In the test this happened to three of seven jobs. With `one`
the second start left them alone.

## A cluster with a scheduler, stages that depend on each other

Slurm keeps states, limits and exit codes itself (`squeue`, `sacct`), and Snakemake or Nextflow rerun what follows from a changed input. Use them there; neither Slurm nor Nextflow was tried here. After a kill, Snakemake refuses to start at first, which is a good warning, and then ran two living jobs a second time in a trial. A lock inside the rule (the function in `SKILL.md`) prevents it.

## Several machines without a scheduler

Give each machine its own part of the list, by measured speed and not by the number of processors. A slow machine that gets an
equal share decides when the batch ends. `split -n l/3 jobs.txt part_` makes three equal parts.

Start each part on its own machine, with locks and logs on its own disk, and collect the results afterwards. A lock on a
network drive was not tried.

Two things go wrong at the crossing. Links that point to a full path are dangling on the other side, so copy with links
resolved (`rsync -L`). And a copy back from the machine overwrites a file you corrected by hand in the meantime.
