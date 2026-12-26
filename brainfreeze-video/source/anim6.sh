#!/bin/bash
# coarse moving draft of every scene (every 4th frame, small) -> an/<scene>   anim6.sh <jobs> [scenes]
cd "$(dirname "$0")" || exit 1
source ../venv/bin/activate; eval "$(python tl.py env)"
mkdir -p an log; J=$1; shift
one() { N=$(python - "$1" <<'P'
import re,sys; print(re.search(r'^N=(\d+)',open(sys.argv[1]+'.py').read(),re.M).group(1))
P
); TH=1 nice -n 6 python "$1.py" "an/$1" "0:$N:4" 0 1 .25 3 > "log/an_$1.log" 2>&1; echo "$1 $(ls an/$1 | wc -l)" >> log/anim6.log; }
export -f one
[ $# -eq 0 ] && set -- q1 q2 q3 q4 q5 q6 q7 q8 q9 q10 q11 q12 q13
printf '%s\n' "$@" | xargs -P "$J" -L 1 bash -c 'one $0'
echo DONE >> log/anim6.log
