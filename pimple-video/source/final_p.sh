#!/bin/bash
# final_p.sh <workers> <f|r> : final frames, exact ranges used in the edit; restartable, skips finished frames. r = start from the end of the list
cd "$(dirname "$0")" || exit 1
source ../venv/bin/activate
job() { [ -f fin/STOP ] && exit 0; mkdir -p fin; TH=1 nice -n 12 python "$1.py" "fin/$1" "$2:$3:1" "$4" 4 "$5" "$6" >> "fin/$1.log" 2>&1; }
export -f job
L=$(grep -v '^#' final_list.txt | while read -r s a b sc sp; do for p in 0 1 2 3; do echo "$s $a $b $p $sc $sp"; done; done)
[ "$2" = r ] && L=$(echo "$L" | tac)
echo "$L" | xargs -P "$1" -L 1 bash -c 'job $0 $1 $2 $3 $4 $5'
echo ALLDONE3 >> fin/done.txt
