#!/usr/bin/env bash
# One batch: try one job, start the rest so that it outlives this session, look, stop, start again.
# Copy this file beside the job list, fill in the block, and run:
#
#   ./launch.sh try            the first job, in the foreground: does it work, how long, how much memory?
#   ./launch.sh start          all jobs that are not done, AT_ONCE at a time, and the watch
#   ./launch.sh status         where it stands
#   ./launch.sh places 6       from now on six at once (or two): takes effect when the next job starts
#   ./launch.sh stop           no new jobs; those that run finish
#   ./launch.sh start          again after a crash, a stop or a failure: done and living jobs are left alone
set -euo pipefail

# ---- fill in ------------------------------------------------------------------------------------------------
SKILL=/path/to/run-a-batch/scripts     # the folder with run_job.py and batch_status.py
AT_ONCE=4                              # from the memory and time that "try" showed, and from what is yours on this machine
LIMIT=40m                              # a few times the normal length of a job
LOOK=5                                 # minutes between two looks of the watch
QUIET=30                               # minutes without a sign after which something is wrong
RESULT='out/{id}.csv'
USES=(sim.py)                          # code and inputs every job reads; work from a copy if others edit them
job() {                                # what one job does; {id} and {out} are filled in; it must write to {out}
    python3 sim.py {id} --out {out}
    # a program that ends well with a cut file needs a check here, for example: && [ "$(wc -l < {out})" -eq 201 ]
}
# -------------------------------------------------------------------------------------------------------------

cd "$(dirname "$0")"
command=$(declare -f job | sed '1,2d;$d')                       # the body of job()
one() {                                                         # "|| true": one failed or killed job must not end the list
    python3 "$SKILL/run_job.py" --id "$1" --result "$RESULT" --log 'logs/{id}.log' --records records --limit "$LIMIT" --places "$AT_ONCE" \
        "${uses[@]}" -- bash -c "$command" || true
}
uses=(); for f in "${USES[@]}"; do uses+=(--uses "$f"); done
state=(python3 "$SKILL/batch_status.py" --jobs jobs.txt --results "$RESULT" --logs 'logs/{id}.log' --records records --alive watch.alive --stall-minutes "$QUIET")
names() { grep -vE '^[[:space:]]*(#|$)' jobs.txt | awk '{print $1}'; }

case "${1:-}" in
    try)
        one "$(names | head -1)"
        "${state[@]}" || true ;;
    start)
        rm -f records/STOP
        mkdir -p records logs
        exec 9> records/launcher.lock
        flock -n 9 || { echo "a launcher of this batch is alive already"; exit 1; }
        setsid nohup "$0" hand-out >> batch.log 2>&1 < /dev/null &
        exec 9>&-
        setsid nohup "${state[@]}" --watch "$LOOK" --places "$AT_ONCE" >> watch.log 2>&1 < /dev/null 9>&- &
        sleep 3
        "${state[@]}" || true
        echo "what happens is written to watch.log; ./launch.sh status at any time" ;;
    hand-out)                                                   # called by start
        echo "$(date '+%F %T') handing out $(names | wc -l) names, $AT_ONCE at a time"
        export SKILL RESULT LIMIT AT_ONCE command; export -f one
        names | nice -n 10 xargs -P "$(cat records/PLACES 2>/dev/null || echo "$AT_ONCE")" -I@ bash -c "$(declare -p uses); one @" 9>&- &
        echo $! > records/launcher.pid
        wait $! || true
        echo "$(date '+%F %T') the list is through" ;;
    status) "${state[@]}" || true ;;
    places)
        old=$(cat records/PLACES 2>/dev/null || echo "$AT_ONCE"); echo "$2" > records/PLACES
        for ((k = old; k < $2; k++)); do kill -USR1 "$(cat records/launcher.pid)" 2>/dev/null || true; done
        echo "$2 at once from now on, before it was $old" ;;
    stop) touch records/STOP; echo "records/STOP written: no launcher starts another job of this batch" ;;
    *) sed -n '2,13p' "$0"; exit 2 ;;
esac
