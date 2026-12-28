#!/bin/bash
# still queue: q8.sh TAG scale spp jobs scene:frame ...  (one process per still, waits for earlier queues through a lock)
cd "$(dirname "$0")" || exit 1
source ../venv/bin/activate; [ -f shots8.json ] && eval "$(python tl.py env 2>/dev/null)"
T=$1; S=$2; P=$3; J=$4; shift 4
exec 9>log/q8.lock; flock 9
one() { s=${4%%:*}; f=${4##*:}; TH=1 python "$s.py" "out/$1/$s" "$f:$((f+1)):1" 0 1 "$2" "$3" > "log/$1_$s_$f.log" 2>&1; }
export -f one
printf '%s\n' "$@" | xargs -P "$J" -L 1 bash -c 'one '"$T $S $P"' $0'
echo "END $T" >> log/q8.done
