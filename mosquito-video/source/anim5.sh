#!/bin/bash
# coarse moving draft of every scene (every 4th frame, small) -> an/<scene>   anim5.sh <jobs> [scenes]
cd "$(dirname "$0")" || exit 1
source ../venv/bin/activate; eval "$(python tl.py env)"
mkdir -p an log; J=$1; shift
one() { N=$(python - "$1" <<'P'
import re,sys; print(re.search(r'^N=(\d+)',open(sys.argv[1]+'.py').read(),re.M).group(1))
P
); TH=1 nice -n 6 python "$1.py" "an/$1" "0:$N:4" 0 1 .25 3 > "log/an_$1.log" 2>&1; echo "$1 $(ls an/$1 | wc -l)" >> log/anim5.log; }
export -f one
[ $# -eq 0 ] && set -- p1 p2 p3 p4 p5 p6 p7 p8 p9 p10 p11 p12 p13 p14 pe p15 p16 p17 p18
printf '%s\n' "$@" | xargs -P "$J" -L 1 bash -c 'one $0'
echo DONE >> log/anim5.log
