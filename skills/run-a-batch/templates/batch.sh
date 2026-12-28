#!/usr/bin/env bash
# One batch on one machine. Copy this file beside jobs.txt (one job name a line), fill in the block, then:
#   ./batch.sh try       the first job alone: does it work, how long does it take?
#   ./batch.sh start     all others, AT_ONCE at a time; it outlives the terminal and the chat session
#   ./batch.sh status    done, running, failed, died, waiting; the rate; the smallest results
#   ./batch.sh places 6  from now on six at once, or two: takes effect as jobs end
#   ./batch.sh stop      nothing new starts, what runs finishes
# Start again after a crash, a stop or a failure with the same command: finished jobs are skipped, living ones left alone.
# Needs bash, flock, timeout and GNU xargs, which every Linux has (macOS: brew install flock coreutils findutils).

# ---- fill in ---------------------------------------------------------------------------------------------------------
AT_ONCE=4                                     # from the memory and time of "try", and from what is yours on this machine
LIMIT=40m                                     # a few times the normal length of a job
job() {                                       # $1 is the name of the job, $2 the file it must write
    python3 sim.py "$1" --out "$2"            # a program that ends well with a cut file needs a check here: && [ "$(wc -l < "$2")" -eq 201 ]
}
# ----------------------------------------------------------------------------------------------------------------------

cd "$(dirname "$0")" || exit 2
mkdir -p out logs locks
[ -s places ] || echo "$AT_ONCE" > places
export LIMIT
one() {
    exec 9> "locks/$1"
    flock -w 2 9 || exit 0                    # a job that lives holds its lock, also when its launcher is gone
    [ -s "out/$1.csv" ] && exit 0
    until for n in $(seq "$(cat places)"); do exec 8> "locks/.place$n"; flock -n 8 && break; done; do sleep 1; done    # never more than that at once, whoever started them
    [ -e STOP ] && exit 0
    echo "== start $(date '+%F %T')" >> "logs/$1.log"
    timeout "$LIMIT" bash -c 'job "$1" "$2"' _ "$1" "out/.$1.part" >> "logs/$1.log" 2>&1
    s=$?
    [ $s = 0 ] && [ -s "out/.$1.part" ] && mv "out/.$1.part" "out/$1.csv"      # the real name only for a whole result
    echo "== end $(date '+%F %T') status $s" >> "logs/$1.log"                  # 124: over the limit, 137: killed
}
export -f job one

state() {
    while read -r j; do
        last=$(tail -n 1 "logs/$j.log" 2> /dev/null)
        if [ -s "out/$j.csv" ]; then echo "done"
        elif [ -e "locks/$j" ] && ! flock -n "locks/$j" true; then echo "running  $j  log last written $(date -r "logs/$j.log" '+%F %T')"
        elif [ -z "$last" ]; then echo "waiting"
        elif [[ $last == "== end"* ]]; then echo "failed   $j  $last  $(tail -n 2 "logs/$j.log" | head -n 1 | cut -c 1-80)"
        else echo "died     $j  no end in its log: $(cut -c 1-80 <<< "$last")"; fi
    done < jobs.txt | sort | uniq -c
    echo "finished in the last hour: $(find out -name '*.csv' -mmin -60 | wc -l). Smallest results, are they whole?"
    find out -name '*.csv' -printf '%10s  %f\n' | sort -n | head -n 3
}

case "${1:-}" in
    try) time (one "$(head -n 1 jobs.txt)"); state ;;
    start)
        rm -f STOP
        setsid nohup xargs -a jobs.txt -P "$(cat places)" -I{} bash -c 'one "$1"' _ {} >> batch.log 2>&1 < /dev/null &
        echo $! > launcher.pid ;;
    status) state ;;
    places)
        old=$(cat places)
        echo "${2:?how many at once?}" > places
        for ((i = old; i < $2; i++)); do kill -USR1 "$(cat launcher.pid)"; sleep 0.1; done ;;             # xargs takes this as "one more"
    stop) touch STOP ;;
    *) sed -n 2,8p "$0" ;;
esac
