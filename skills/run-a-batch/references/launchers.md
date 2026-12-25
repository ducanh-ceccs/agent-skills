# The same batch under different launchers

`scripts/run_job.py` looks after one job. Handing out the jobs is left to a tool that already exists. In all lines below
`W` stands for `python3 /path/to/run-a-batch/scripts/run_job.py`, and the part after `--` is what one job does.

| Launcher | When | What it brings | Tested here |
|---|---|---|---|
| `templates/launch.sh` (xargs) | one machine, nothing to install | places can be added and taken away while it runs | yes: killed launcher, killed job, killed wrapper, closed terminal, restart |
| GNU parallel | one machine or several over ssh, limits on load or memory | `--memfree`, `--load`, `--sshlogin`, `--nice`, `--eta` | version 20231122, one machine: kill and restart |
| Slurm and its kin | a cluster that has one | the queue, fair shares, memory limits that hold, mail at the end | no |
| Make, Snakemake, Nextflow | stages that depend on each other, inputs that change | reruns only what is missing or older than its input | no |
| task-spooler (`tsp`) | a personal queue you add to by hand | reorder and wait | no |

## xargs

```bash
setsid nohup xargs -a jobs.txt -P 4 -I@ sh -c 'W --id @ --result "out/{id}.csv" --log "logs/{id}.log" \
    --records records --limit 40m -- python3 sim.py {id} --out {out} || true' > batch.log 2>&1 < /dev/null &
```

`setsid` and `nohup` let it outlive the terminal. `< /dev/null` matters as much: a background program that reads from the
terminal, for instance an ssh inside a job, is paused by the system, and then stands there looking alive. `|| true` keeps
xargs going when a job is killed, since it gives up the whole list after a child that died of a signal. `kill -USR1 PID` of
xargs adds a place, `kill -USR2 PID` takes one away once a job ends.

After a launcher was killed, its jobs go on. A new launcher does not know about them and adds its own four. `--places 4` on `run_job.py`
keeps the sum at four, also across two batches that name the same `--places-in` folder. The template uses it, and
`./launch.sh places 6` changes the number while the batch runs.

## GNU parallel

```bash
setsid nohup parallel -a jobs.txt -j 4 --nice 10 --memfree 8G \
    'W --id {} --result "out/{}.csv" --log "logs/{}.log" --records records --limit 40m -- python3 sim.py {} --out {out}' \
    > batch.log 2>&1 < /dev/null &
```

Its own `--joblog` gets a line when a job ends. If parallel is killed, the jobs it had started go on without it and have no
line, and `--resume` starts them again beside the first copy. In the test this happened to three of seven jobs. With the wrapper
the second start left them alone. `--joblog` files of batches that were started without the wrapper can still be read by
`batch_status.py --joblog`.

## Slurm

```bash
sbatch --array=1-60%8 --time=00:40:00 --mem=6G --wrap \
    'id=$(sed -n "${SLURM_ARRAY_TASK_ID}p" jobs.txt); W --id $id --result "out/{id}.csv" --records records -- python3 sim.py {id} --out {out}'
```

Slurm keeps states, limits and exit codes itself (`squeue`, `sacct`), and a time limit in one place is enough. What the
wrapper adds there is the complete-or-absent result, the checksum of code and inputs, and one format for `batch_status.py`. Its lock
works within one machine, and on a cluster two copies of a job may land on two machines, so let Slurm hand out each name once.

## Several machines without a scheduler

Give each machine its own part of the list, by measured speed and not by the number of processors. A slow machine that gets an
equal share decides when the batch ends. `split -n l/3 jobs.txt part_` makes three equal parts.

Start each part on its own machine, with records on its own disk, and collect results and records afterwards. A lock on a
network drive was not tried. A job that another machine's record calls "running" is left alone.

Two things go wrong at the crossing. Links that point to a full path are dangling on the other side, so copy with links
resolved (`rsync -L`). And a copy back from the machine overwrites a file you corrected by hand in the meantime.

## What the records look like

`records/scan07.json`, shortened:

```json
{"id": "scan07", "state": "done", "host": "bench2", "pid": 31877, "started": "2026-03-12 14:02:11", "ended": "2026-03-12 14:14:40",
 "why": "the earlier try died without an end", "seconds": 749.1, "exit": 0, "signal": null, "cpu_s": 731.0, "peak_mb": 2210.4,
 "bytes": 48213, "uses": {"sim.py": "1e73ac2f2417"}, "earlier": [{"state": "running", "started": "2026-03-12 09:40:03"}]}
```

"running" under `earlier` means that no end was ever written: the machine restarted, or job and wrapper were killed together.
