#!/bin/bash
# wind-up shot again, with the fixed nose -> fin/s7b2
cd "$(dirname "$0")" || exit 1
source ../venv/bin/activate
job() { TH=1 nice -n 12 python s7b.py fin/s7b2 "$1:$2:1" "$3" 3 .9 4 >> fin/s7b2.log 2>&1; }
export -f job
printf '%s\n' "61 100 0" "61 100 1" "61 100 2" "31 54 0" "31 54 1" "31 54 2" "0 23 0" "0 23 1" "0 23 2" | xargs -P 3 -L 1 bash -c 'job $0 $1 $2'
echo S7B2DONE >> fin/done.txt
