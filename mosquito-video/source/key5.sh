#!/bin/bash
# one full-size frame of every scene -> fin/<scene>
cd "$(dirname "$0")" || exit 1
source ../venv/bin/activate; eval "$(python tl.py env)"
k() { mkdir -p "fin/$1"; TH=1 nice -n 6 python "$1.py" "fin/$1" "$2:$(($2+1)):1" 0 1 .9 "${3:-5}" > "log/key_$1_$2.log" 2>&1; }
export -f k
printf '%s\n' "p1 40" "p13 2" "p13 14" "p7 34" "p12 44" "p9 34" "p10 48" "p3 58" "p17 26 6" "p15 30" "p15 92" "p2 8" "p16 16" "p16 90" "p14 22" "pe 70" "p18 34" "p5 50" "p8 20" "p6 20" "p11 24" "p4 20" "p1 66" "p2 40" | xargs -P 4 -L 1 bash -c 'k $0 $1 $2'
echo KEYDONE >> log/key_done.txt
