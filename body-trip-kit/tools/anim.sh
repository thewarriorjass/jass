#!/bin/bash
# coarse moving draft of every scene (every 4th frame, small) -> an/<scene>
cd "$(dirname "$0")" || exit 1
source ../venv/bin/activate
mkdir -p an
one() { TH=1 nice -n 5 python "$1.py" "an/$1" "0:$2:4" 0 1 .25 3 > "log/an_$1.log" 2>&1; }
export -f one
printf '%s\n' "p1 92" "p3 60" "p4 56" "p5 88" "p6 40" "p7 62" "p8 54" "p8b 40" "p9 56" "p10 62" "p11 28" "p12 96" "p13 80" "p14 42" "p15 92" "p16 114" | xargs -P 2 -L 1 bash -c 'one $0 $1'
echo DONE > log/an_done
