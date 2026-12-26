#!/bin/bash
# final6q.sh <workers> <f|r> : final frames, exact ranges used in the edit; restartable, skips finished frames. r = start from the end of the list
cd "$(dirname "$0")" || exit 1
source ../venv/bin/activate; eval "$(python tl.py env)"
job() { [ -f fin/STOP6 ] && exit 0; mkdir -p "fin/$1"; TH=1 nice -n 12 python "$1.py" "fin/$1" "$2:$3:1" "$4" 4 "$5" "$6" >> "log/fin_$1.log" 2>&1; }
export -f job
L=$(grep -v '^#' final_list6.txt | while read -r s a b sc sp; do for p in 0 1 2 3; do echo "$s $a $b $p $sc $sp"; done; done)
[ "$2" = r ] && L=$(echo "$L" | tac)
echo "$L" | xargs -P "$1" -L 1 bash -c 'job $0 $1 $2 $3 $4 $5'
echo ALLDONE6 >> log/fin_done.txt
