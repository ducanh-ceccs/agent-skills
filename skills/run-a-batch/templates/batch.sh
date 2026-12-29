#!/usr/bin/env bash
# One batch on one machine. Copy this file beside jobs.txt (one job name a line), fill in the block, then:
#   ./batch.sh try       the first job alone: does it work, how long does it take (a little longer than later: it is watched)?
#   ./batch.sh start     all others, AT_ONCE at a time; it outlives the terminal and the chat session
#   ./batch.sh status    done, running, failed, died, waiting, out of date; the rate; the smallest results
#   ./batch.sh places 6  from now on six at once, or two: takes effect as jobs end
#   ./batch.sh stop      nothing new starts, what runs finishes
#   ./batch.sh one NAME  this job, here and now: what another launcher (GNU parallel, pueue, Snakemake) should call
# Start again after a crash, a stop, a failure or a change of the inputs with the same command: what is finished and still made from
# the present inputs is skipped, living jobs are left alone, the rest is made again (an older result goes to old/).
# Needs bash, flock, timeout and GNU xargs, which every Linux has (macOS: brew install bash flock coreutils findutils).

set -a                                        # what stands in the block, variables and helper functions too, reaches the jobs (arrays cannot)
# ---- fill in ---------------------------------------------------------------------------------------------------------
AT_ONCE=4                                     # from the memory and time of "try", and from what is yours on this machine
LIMIT=40m                                     # a few times the normal length of a job
job() {                                       # $1 is the name of the job, $2 the file it must write. The first step that fails ends it
    python3 sim.py "$1" --out "$2"            # a program that ends well with a cut file needs a check here: && [ "$(wc -l < "$2")" -eq 201 ]
}
made_from() {                                 # every file or folder that job $1 reads, one a line: programs, inputs, settings
    echo sim.py
}
# ----------------------------------------------------------------------------------------------------------------------
set +a

cd "$(dirname "$0")" || exit 2
used=$(declare -f job | grep -oE '\$\{?[A-Za-z_]\w*' | tr -d '${' | sort -u | grep -vxE 'RANDOM|SECONDS|EPOCH.*|PPID|SLURM_.*|TMPDIR|PWD|HOSTNAME')      # variables that job uses
export settings=$(for v in $used; do echo "$(sha256sum <<< "${!v}" | cut -c 1-64)  \$$v"; done)       # as sums, since one may be a password
files() {                                     # what job $1 is made from, and its result; $2 = quick: size and time, $2 = sums: the content
    declare -f job; echo "$settings"
    { made_from "$1" || echo "list of inputs, made_from failed"; [ ! -e "out/$1.csv" ] || echo "out/$1.csv"; } | while read -r f || [ -n "$f" ]; do
        [ -e "$f" ] || { echo "there is no $f"; return 1; }
        find -L "$f" -type f -print0 | sort -z | if [ "$2" = quick ]; then xargs -0 -r stat -L -c '%n %s %.Y %i'; else xargs -0 -r sha256sum; fi || return 1
    done
}
holds() {                                     # is the result of job $1 whole and made from what is there now? The slow look only when size or time differ
    [ -s "out/$1.csv" ] && [ -s "from/$1" ] && { [ "$(files "$1" quick 2>&1)" = "$(cat "from/.$1.quick" 2> /dev/null)" ] || [ "$(files "$1" sums 2>&1)" = "$(cat "from/$1")" ]; }
}
at_once() { cat places 2> /dev/null || echo "$AT_ONCE"; }
one() {
    local part="out/.$1.part" sums quick s end clock=
    exec 9>> "locks/$1"
    flock -w 2 9 || exit 0                    # a job that lives holds its lock, also when its launcher is gone
    : > "locks/$1"                            # empty: it waits for a place
    [ -s "out/$1.csv" ] && { [ ! -s "from/$1" ] || holds "$1"; } && exit 0      # a result without a record is left alone, status names it
    until for n in $(seq "$(at_once)"); do exec 8> "locks/.place$n"; flock -n 8 && break; done; do sleep 1; done    # never more than that at once, whoever started them
    [ -e STOP ] && exit 0
    echo runs >&9
    echo "== start $(date '+%F %T') on $(hostname) $(git log -1 --format='commit %h' 2> /dev/null)" >> "logs/$1.log"
    if sums=$(files "$1" sums 2>&1); then
        rm -rf "$part"                        # what a broken run left behind is not the result of this one
        if [ -e "out/$1.csv" ]; then          # nor is a result made from other inputs
            mkdir -p old && mv "out/$1.csv" "old/$1.$(date -r "out/$1.csv" '+%Y%m%d-%H%M%S').csv"
            sums=$(files "$1" sums 2>&1)
        fi
        [ -x /usr/bin/time ] && clock="/usr/bin/time -a -o logs/$1.log -f \nmemory_%M_kB_seconds_%e"
        [ -n "$watched" ] && clock="strace -ff -y -qq -e trace=open,openat,execve -o logs/.opened $clock"
        timeout -k 1m "$LIMIT" $clock bash -eo pipefail -c 'job "$1" "$2"' _ "$1" "$part" >> "logs/$1.log" 2>&1
        s=$?
        quick=$(files "$1" quick 2>&1)        # before the sums: a change while they are taken is then seen later
        if [ $s != 0 ]; then end="status $s"                                    # 124: over the limit, 137: killed
        elif [ -d "$part" ]; then end="status 0 but it wrote a folder: one job writes one file, so pack several, tar -cf \"\$2\" ..."
        elif [ ! -s "$part" ]; then end="status 0 but it wrote nothing"
        elif [ "$sums" != "$(files "$1" sums 2>&1)" ]; then end="status 0 but an input changed while it ran"
        else end="done"; fi
    else end="not run, ${sums##*$'\n'}"; fi
    if [ "$end" = "done" ]; then
        rm -f "from/$1"; mv "$part" "out/$1.csv"                                # the real name only for a whole result
        { echo "$quick"; stat -L -c '%n %s %.Y %i' "out/$1.csv"; } > "from/.$1.quick"; { echo "$sums"; sha256sum "out/$1.csv"; } > "from/$1"
    fi
    printf '\n== end %s %s\n' "$(date '+%F %T')" "$end" >> "logs/$1.log"
}
export -f files holds at_once one
launchers() {                                 # those of this folder that live. The number of a dead one may belong to another program by now
    for p in $(cat launcher.pid 2> /dev/null); do [ "$(ps -o comm= -p "$p")" = xargs ] && { [ ! -d "/proc/$p" ] || [ "/proc/$p/cwd" -ef . ]; } && echo "$p"; done
}

unnamed() {                                   # after "try": files the job read or ran (seen by strace) that made_from does not name. A change in them would go unseen
    cat logs/.opened.* | sed -n '/O_WRONLY\|O_DIRECTORY/d; s/.* = [0-9]*<\(.*\)>$/\1/p; s/^execve("\([^"]*\)".* = 0$/\1/p' | sort -u | while read -r f; do printf -v f %b "$f"; [ ! -f "$f" ] || realpath "$f"; done |
        sed 's#__pycache__/\([^/.]*\)\.[^/]*pyc$#\1.py#' | sort -u |
        awk -v here="$(pwd -P)/" 'index($0, here) == 1 {if ("/" substr($0, length(here) + 1) !~ /\/(site-packages|__pycache__|node_modules|\.[^\/]*)\//) print; next}
            !/\/(site-packages|__pycache__|node_modules|\.[^\/]*)\/|\/lib\/(python|R|julia)|\.so(\.|$)|^\/(usr|lib|lib64|bin|etc|proc|sys|dev|run|opt|tmp)\//' |
        grep -vxFf <(made_from "$1" | while read -r f; do find -L "$f" -type f -exec realpath {} +; done; realpath -m "out/.$1.part" "out/$1.csv" "logs/$1.log")
}

state() {
    local each
    each=$(while read -r j; do
        last=$(tail -n 1 "logs/$j.log" 2> /dev/null)
        if [ -e "locks/$j" ] && ! flock -n "locks/$j" true; then
            if [ -s "locks/$j" ]; then echo "running  $j  log last written $(date -r "logs/$j.log" '+%F %T' 2> /dev/null)"; else echo "waiting for a place"; fi
        elif [ -s "out/$j.csv" ] && [ ! -s "from/$j" ]; then echo "unknown  $j  out/$j.csv is there and nothing says what it was made from; move it away to have it made"
        elif holds "$j"; then echo "done"
        elif [ -s "out/$j.csv" ]; then echo "old      $j  changed since it was made: $(diff "from/$j" <(files "$j" sums 2>&1) | sed -n 's/^[<>] *\([0-9a-f]\{64\}  \)\?//p' | sort -u | head -n 3 | cut -c 1-60 | paste -sd ' ')"
        elif [ -z "$last" ] || [[ $last == "== end"*" done" ]]; then echo "waiting"      # not begun, or its result was taken away
        elif [[ $last == "== end"* ]]; then echo "failed   $j  $last  $(grep -v '^memory_\|^Command ' "logs/$j.log" | grep . | tail -n 2 | head -n 1 | cut -c 1-80)"
        else echo "died     $j  no end in its log: $(cut -c 1-80 <<< "$last")"; fi
    done < jobs.txt | sort | uniq -c)
    echo "$each"
    if [ -e STOP ]; then echo "STOP is there: nothing new starts before the next ./batch.sh start"
    elif grep -qvxE ' *[0-9]+ done' <<< "$each" && [ -z "$(launchers)" ]; then echo "No launcher lives here: what is not done starts with ./batch.sh start, or when another launcher calls it"; fi
    find out/ -name '*.csv' -printf '%f\n' | sed 's/\.csv$//' | grep -vxFf jobs.txt | sort | awk '{n++; if (n <= 5) s = s " " $0} END {if (n) print n " results of jobs that are not in jobs.txt, take them away before you read out/*.csv:" s}'
    most=$(cat logs/*.log 2> /dev/null | sed -n 's/^memory_\([0-9]*\)_kB.*/\1/p' | sort -n | tail -n 1)
    echo "finished in the last hour: $(find out/ -name '*.csv' -mmin -60 | wc -l)$(find out/ -name '*.csv' -mmin -60 -printf '%T@ , the first at %TH:%TM\n' | sort -n | head -n 1 | cut -d ' ' -f 2-).${most:+ Most memory of one process: $((most / 1024)) MB.} Smallest results, are they whole?"
    find out/ -name '*.csv' -printf '%s %f\n' | sort -n | awk '{s[NR] = $1; f[NR] = $2} END {m = s[int((NR + 1) / 2)] / 2
        for (i = 1; i <= NR && (i <= 3 || s[i] < m); i++) printf "%10s  %s%s\n", s[i], f[i], s[i] < m ? "   less than half the usual size" : ""}'
}

case "${1:-}" in try | one | start | status | places | stop) ;; *) sed -n 2,11p "$0"; exit ;; esac
[ -s jobs.txt ] || { echo "jobs.txt is missing or empty" >&2; exit 2; }
odd=$( (grep -nvxE '[A-Za-z0-9_][A-Za-z0-9._+=,@-]*' jobs.txt; sort jobs.txt | uniq -d) 2>&1; [ -z "$(tail -c 1 jobs.txt)" ] || echo "no end of line after the last name")
[ -z "$odd" ] || { printf 'jobs.txt needs one name a line, each once, of letters, digits and . _ + = , @ -\n%s\n' "$odd" >&2; exit 2; }
[[ $(at_once) =~ ^[1-9][0-9]*$ ]] || { echo "AT_ONCE, or the file places, is no number from 1 up" >&2; exit 2; }
for v in $used; do [[ $(declare -p "$v" 2> /dev/null) != "declare -"[aA]* ]] || { echo "$v is an array, and an array does not reach the jobs: put it inside job()" >&2; exit 2; }; done
mkdir -p out logs locks from
case "$1" in
    try)
        rm -f STOP logs/.opened*
        j=$(head -n 1 jobs.txt)
        ! holds "$j" || echo "$j is finished already, so nothing is run and the time below says nothing"
        time (watched=$(strace -qq -o /dev/null true 2> /dev/null && echo yes) one "$j")
        state
        if [ -n "$(ls logs/.opened.* 2> /dev/null)" ]; then unnamed "$j" | sed 's/^/It also read this, which made_from does not name: /'; rm -f logs/.opened.*
        else echo "Nobody watched what $j reads (no strace, or nothing was run): hold made_from against the program yourself"; fi ;;
    one) [ ! -e STOP ] || echo "STOP is there, so nothing is made; rm STOP" >&2; (one "${2:?which job?}"); holds "$2" ;;                                # its status tells the launcher whether the result stands
    start)
        rm -f STOP
        live=$(launchers)
        setsid nohup xargs -d '\n' -a jobs.txt -P "$(at_once)" -I{} bash -c 'one "$1"' _ {} >> batch.log 2>&1 < /dev/null &
        echo $live $! > launcher.pid
        echo "$(at_once) at once$([ ! -s places ] || echo ", as ./batch.sh places said")" ;;
    status) state ;;
    places)
        [[ ${2:?how many at once?} =~ ^[1-9][0-9]*$ ]] || { echo "a number from 1 up; ./batch.sh stop lets nothing new start" >&2; exit 2; }
        old=$(at_once); echo "$2" > places
        for p in $(launchers); do for ((i = old; i < $2; i++)); do kill -USR1 "$p" 2> /dev/null || break; sleep 0.1; done; done ;;             # xargs takes this as "one more"
    stop) touch STOP ;;
esac
