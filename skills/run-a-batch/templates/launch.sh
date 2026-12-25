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
#
# Needs bash, python3 and xargs, on Linux or macOS. Only GNU xargs hands out more at once than at its start (`places`).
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
    python3 sim.py {id} --out "{out}"
    # a program that ends well with a cut file needs a check here, for example: && [ "$(wc -l < "{out}")" -eq 201 ]
}
# -------------------------------------------------------------------------------------------------------------

cd "$(dirname "$0")"
case "${1:-}" in try | start | hand-out | status)               # stop and places work without the scripts
    [ -f "$SKILL/run_job.py" ] || { echo "launch.sh: there is no run_job.py in $SKILL. Fill in SKILL= at the top of this file: the scripts folder of the skill run-a-batch" >&2; exit 2; } ;;
esac
me=$PWD/$(basename "$0")
command=$(declare -f job | sed '1,2d;$d')                       # the body of job()
one() {                                                         # "|| true": one failed or killed job must not end the list
    python3 "$SKILL/run_job.py" --id "$1" --result "$RESULT" --log 'logs/{id}.log' --records records --limit "$LIMIT" --places "$AT_ONCE" \
        ${uses[@]+"${uses[@]}"} -- bash -c "$command" || true
}
uses=(); for f in ${USES[@]+"${USES[@]}"}; do uses+=(--uses "$f"); done
state=(python3 "$SKILL/batch_status.py" --jobs jobs.txt --results "$RESULT" --logs 'logs/{id}.log' --records records --alive watch.alive --stall-minutes "$QUIET")
names() { "${state[@]}" --list 'done,running,silent,short,failed,not started' || [ $? -eq 1 ]; }      # every name in jobs.txt
free() { python3 -c 'import fcntl; fcntl.flock(9, fcntl.LOCK_EX | fcntl.LOCK_NB)' 2>/dev/null; }      # nobody else holds the lock on file 9
outlive() { exec nohup python3 -c 'import os, sys; os.setsid(); os.execvp(sys.argv[1], sys.argv[1:])' "$@"; }      # with "&": a session of its own

case "${1:-}" in
    try)
        all=$(names)
        one "${all%%$'\n'*}"
        "${state[@]}" || true ;;
    start)
        names > /dev/null                                       # a list that cannot be read ends it here, with the reason
        mkdir -p records logs
        stopped=; if [ -e records/STOP ]; then stopped=yes; rm records/STOP; fi
        exec 9> records/launcher.lock
        # After a stop, the old launcher waits for its running jobs and may have passed over all others. Then a second one is right:
        # it leaves living jobs alone, and `--places` keeps the number at once.
        free || [ "$stopped" ] || { echo "a launcher of this batch is alive already"; exit 1; }
        outlive bash "$me" hand-out >> batch.log 2>&1 < /dev/null &
        exec 9>&-
        outlive "${state[@]}" --watch "$LOOK" --places "$AT_ONCE" >> watch.log 2>&1 < /dev/null &
        sleep 3
        "${state[@]}" || true
        echo "what happens is written to watch.log; ./launch.sh status at any time" ;;
    hand-out)                                                   # called by start
        n=$(cat records/PLACES 2>/dev/null || echo "$AT_ONCE")
        echo "$(date '+%F %T') handing out $(names | wc -l) names, $n at a time"
        export SKILL RESULT LIMIT AT_ONCE command; export -f one
        names | tr '\n' '\0' | nice -n 10 xargs -0 -n 1 -P "$n" bash -c "$(declare -p uses); one \"\$1\"" _ 9>&- &
        echo $! > records/launcher.pid
        wait $! || true
        echo "$(date '+%F %T') the list is through" ;;
    status) "${state[@]}" || true ;;
    places)
        case "${2:-}" in '' | *[!0-9]*) echo "how many? for example: ./launch.sh places 6" >&2; exit 2 ;; esac
        old=$(cat records/PLACES 2>/dev/null || echo "$AT_ONCE")
        mkdir -p records; echo "$2" > records/PLACES.new; mv records/PLACES.new records/PLACES
        pid=$(cat records/launcher.pid 2>/dev/null || echo 0)
        if [ "$(ps -p "$pid" -o comm= 2>/dev/null)" = xargs ] && xargs --version 2>/dev/null | grep -q GNU; then
            for ((k = old; k < $2; k++)); do kill -USR1 "$pid"; done
        fi
        echo "$2 at once from now on, before it was $old" ;;
    stop) mkdir -p records; touch records/STOP; echo "records/STOP written: no launcher starts another job of this batch" ;;
    *) sed -n '2,15p' "$0"; exit 2 ;;
esac
